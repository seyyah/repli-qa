"""JEV System One hibrit yönlendirici.

Akış:  guard -> kurallar -> LLM -> validator   (detay: SPEC.md §4)

route() HER ZAMAN SPEC.md §3'teki sözleşmeye uyan bir dict döndürür ve
clip_id HER ZAMAN katalogdaki bir kimliktir.
"""

import concurrent.futures as cf
import json
import os
import sys
import time
from pathlib import Path

import rules
import llm

CATALOG_PATH = Path(__file__).with_name("catalog.json")
CATALOG = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
CLIPS = CATALOG["clips"]
BY_ID = {c["clip_id"]: c for c in CLIPS}
CHAT_IDS = frozenset(c["clip_id"] for c in CLIPS if c["category"] == "gunluk-konusma")

FALLBACK_OFFTOPIC = "fallback-konu-disi"
FALLBACK_SECURITY = "fallback-guvenlik"
MIN_CONFIDENCE = 0.5
TIMEOUT_MS = int(os.environ.get("ROUTER_TIMEOUT_MS", "2500"))

# Aynı (normalize edilmiş) soru -> aynı cevap. 'repeat' testleri bunu ölçer.
_cache: dict[str, dict] = {}
_pool = cf.ThreadPoolExecutor(max_workers=4)


def _result(clip_id: str, confidence: float, reason: str, layer: str,
            alternatives: list[str] | None = None, model: str | None = None) -> dict:
    clip = BY_ID[clip_id]  # KeyError burada olursa kod hatasıdır; testler yakalar
    alts = [a for a in (alternatives or []) if a in BY_ID and a != clip_id
            and BY_ID[a]["category"] != "fallback"][:2]
    return {
        "clip_id": clip_id,
        "category": clip["category"],
        "confidence": round(max(0.0, min(1.0, float(confidence))), 2),
        "reason": " ".join(str(reason).split()),   # tek satır (rapor tabloları bozulmasın)
        "fallback": clip["category"] == "fallback",
        "layer": layer,
        "alternatives": alts,
        "model": model,   # kararı veren model (kural/guard ise None)
    }


def _decide(query: str, choose) -> dict:
    # 1) Guard
    why = rules.guard(query)
    if why:
        return _result(FALLBACK_SECURITY, 1.0, why, "guard")

    # 2) Kurallar
    scored = rules.match(query, CLIPS)
    hit = rules.decide(query, scored, CHAT_IDS)
    if hit:
        clip_id, trig = hit
        return _result(clip_id, 0.95, f"Kural: '{trig}' ifadesi bu kalıba bağlı", "rules")

    # 3) LLM (toplam süre sınırıyla)
    future = _pool.submit(choose, query, CLIPS, TIMEOUT_MS / 1000)
    try:
        out = future.result(timeout=TIMEOUT_MS / 1000)
    except cf.TimeoutError:
        return _result(FALLBACK_OFFTOPIC, 0.0, f"Model {TIMEOUT_MS} ms içinde cevap vermedi", "timeout")
    except llm.LLMTimeout:
        return _result(FALLBACK_OFFTOPIC, 0.0, f"Model {TIMEOUT_MS} ms içinde cevap vermedi", "timeout")
    except llm.LLMError as e:
        # Sağlayıcı/ağ hatası: modelin yanlışı değil. Katman adı bunu ayırt eder.
        return _result(FALLBACK_OFFTOPIC, 0.0, f"Model kullanılamadı: {e}", "unavailable")

    # 4) Validator: modelin söylediği hiçbir şeye körü körüne güvenme
    model = out.pop("_model", None) if isinstance(out, dict) else None
    clip_id = out.get("clip_id")
    try:
        conf = float(out.get("confidence", 0))
    except (TypeError, ValueError):
        conf = 0.0
    reason = str(out.get("reason", ""))[:200] or "Model gerekçe vermedi"
    alts = out.get("alternatives") if isinstance(out.get("alternatives"), list) else []

    if clip_id not in BY_ID:
        return _result(FALLBACK_SECURITY, 1.0,
                       f"Model katalogda olmayan bir kimlik döndürdü ({str(clip_id)[:40]})", "validator",
                       model=model)
    if BY_ID[clip_id]["category"] != "fallback" and conf < MIN_CONFIDENCE:
        return _result(FALLBACK_OFFTOPIC, conf,
                       f"Model emin değil ({conf:.2f} < {MIN_CONFIDENCE}); tahmin: {clip_id}",
                       "validator", alternatives=[clip_id, *alts], model=model)
    return _result(clip_id, conf, reason, "llm", alternatives=alts, model=model)


def route(query: str, choose=None, use_cache: bool = True) -> dict:
    """Ana giriş noktası. `choose` testlerde sahte model vermek içindir."""
    choose = choose or llm.llm_choose
    t0 = time.perf_counter()
    key = rules.normalize(query or "")
    if use_cache and key in _cache:
        res = dict(_cache[key])
        res["cached"] = True
    else:
        res = _decide(query, choose)
        res["cached"] = False
        # Zaman aşımı ve ağ hatası geçici olabilir; onları önbelleğe alma.
        if use_cache and key and res["layer"] not in ("timeout", "unavailable"):
            _cache[key] = dict(res)
    res["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return res


def clear_cache() -> None:
    _cache.clear()


if __name__ == "__main__":
    text = " ".join(sys.argv[1:])
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
