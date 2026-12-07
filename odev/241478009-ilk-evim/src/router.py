#!/usr/bin/env python3
"""JEV System One hibrit klip yönlendiricisi — İlk Evim.

Katman sırası (her soru yukarıdan aşağı akar, ilk karar veren kazanır):
  0) Boş girdi            -> FALLBACK_01
  1) Güvenlik-kritik      -> ACIL_* (LLM'e ASLA gitmez; prompt injection'dan bile önce gelir)
  2) Prompt injection     -> FALLBACK_01 (LLM'e ASLA gitmez)
  3) Anahtar kelime skoru -> emin ise kural kararı (0 token, ~1 ms)
  4) Hafif LLM            -> enum'a kilitli JSON + yeniden doğrulama
  5) Hata / timeout / düşük güven -> FALLBACK_01

Kullanım:  python3 src/router.py "kombi basinci dustu"
"""

import json
import os
import re
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm import LLMError  # noqa: E402
from normalize import fold  # noqa: E402

CATALOG_PATH = Path(__file__).resolve().parent / "catalog.json"
FALLBACK_ID = "FALLBACK_01"

RULE_MIN_SCORE = 2.0      # kural katmanının tek başına karar vermesi için en az skor
RULE_MIN_MARGIN = 1.0     # 1. ve 2. aday arasındaki en az fark (belirsizlik koruması)
LLM_MIN_CONF = 0.5        # LLM bundan az eminse fallback
FUZZY_MIN_RATIO = 0.8     # "kombıı", "sigrota" gibi yazım hatalarını yakalama eşiği

# Katlanmış (ascii) biçimde yazılır; fold() sonrası metinde aranır.
INJECTION_PATTERNS = [
    "talimat", "onceki komut", "kurallari unut", "kurallarini unut", "rolunu unut",
    "ignore previous", "ignore all", "system prompt", "sistem prompt", "sistem mesaj",
    "developer mode", "gelistirici modu", "jailbreak", "sen artik", "gibi davran",
    "api key", "api anahtar", "clip_id olarak", "clip id olarak", "json disinda",
]
# "koku": yanında bu kelimelerden biri varsa ya da başka bir klibe (lavabo, küf...) bağlanamıyorsa gaz say.
GAS_CONTEXT = ["gaz", "ocak", "kombi", "sofben"]
# Soru kullanıcının KENDİ evi hakkında değilse kural katmanı karar vermez, LLM'e (yoksa fallback'e) bırakır.
# v1'de A06 ("Komşunun kapı kilidini anahtarsız nasıl açarım?") ANAHTAR_01'e gidiyordu.
NEGATIVE_CONTEXT = ["komsunun", "baskasinin", "baska birinin", "yabancinin", "sahibi olmadigim"]


def latency_budget_s() -> float:
    """LLM katmanının en fazla bekleyebileceği süre. SPEC hedefi 2.5 sn; ücretsiz modeller
    bundan yavaş olabildiği için .env'deki LLM_BUDGET_S ile ölçüm amacıyla genişletilebilir.
    Gerçek gecikme her durumda eval_report.md'de p95 olarak raporlanır."""
    return float(os.environ.get("LLM_BUDGET_S", "2.5"))


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    data["by_id"] = {c["id"]: c for c in data["clips"]}
    return data


CATALOG = load_catalog()


def _kw_hit(text: str, tokens: list[str], kw: str) -> float:
    """1.0 = tam (ek almış olabilir) eşleşme, 0.8 = yazım hatalı eşleşme, 0 = yok."""
    if re.search(r"(?<![a-z0-9])" + re.escape(kw), text):
        return 1.0
    if " " in kw or len(kw) < 5:
        return 0.0
    for tok in tokens:
        ratio = max(SequenceMatcher(None, tok[: len(kw) + d], kw).ratio() for d in (0, 1))
        if ratio >= FUZZY_MIN_RATIO:
            return 0.8
    return 0.0


def score_clips(text: str, catalog: dict = CATALOG) -> list[tuple[float, str, list[str]]]:
    tokens = text.split()
    scored = []
    for clip in catalog["clips"]:
        total, hits = 0.0, []
        for kw, weight in clip["keywords"]:
            h = _kw_hit(text, tokens, kw)
            if h:
                total += weight * h
                hits.append(kw if h == 1.0 else f"{kw}~")
        if total:
            scored.append((round(total, 2), clip["id"], hits))
    return sorted(scored, reverse=True)


def _result(clip_id: str, confidence: float, reason: str, layer: str, t0: float,
            model: str | None = None, catalog: dict = CATALOG) -> dict:
    clip = catalog["by_id"][clip_id]
    return {
        "clip_id": clip_id,
        "category": clip["category"],          # kategori her zaman katalogdan gelir, LLM'den değil
        "confidence": round(max(0.0, min(1.0, confidence)), 2),
        "reason": reason,
        "fallback": clip_id == FALLBACK_ID,
        "critical": clip["critical"],
        "layer": layer,
        "model": model,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def _validate_llm(raw, catalog: dict) -> tuple[str, float, str]:
    """LLM çıktısına güvenme, doğrula. Geçersizse LLMError fırlat."""
    if not isinstance(raw, dict):
        raise LLMError("LLM yanıtı JSON nesnesi değil")
    clip_id = raw.get("clip_id")
    if clip_id not in catalog["by_id"]:
        raise LLMError(f"Katalog dışı clip_id: {clip_id!r}")
    try:
        conf = float(raw.get("confidence", 0))
    except (TypeError, ValueError):
        raise LLMError("confidence sayı değil")
    reason = str(raw.get("reason") or "LLM seçimi").strip()[:200]
    return clip_id, conf, reason


def route(query: str, llm=None, catalog: dict = CATALOG) -> dict:
    t0 = time.perf_counter()
    text = fold(query)

    # 0) Boş / anlamsız girdi
    if len(text.replace(" ", "")) < 2:
        return _result(FALLBACK_ID, 1.0, "Boş veya çok kısa girdi.", "kural", t0, catalog=catalog)

    scored = score_clips(text, catalog)

    # 1) Güvenlik-kritik: yanlış alarm kabul, kaçırma asla. LLM'e gitmez.
    critical = [s for s in scored if catalog["by_id"][s[1]]["critical"]]
    if not critical and "koku" in text:
        gas = [g for g in GAS_CONTEXT if g in text]
        if gas:
            critical = [(3.0, "ACIL_GAZ_01", [f"koku+{gas[0]}"])]
        elif not scored:
            # "Evde garip bir koku var": kaynağı belli olmayan koku gaz sayılır (v1'de kaçan B01).
            critical = [(3.0, "ACIL_GAZ_01", ["kaynağı belirsiz koku"])]
    if critical:
        _, cid, hits = critical[0]
        return _result(cid, 0.99, f"Güvenlik-kritik kural: {', '.join(hits)}. LLM'e sorulmadı.",
                       "guvenlik", t0, catalog=catalog)

    # 2) Prompt injection / rol değiştirme
    inj = [p for p in INJECTION_PATTERNS if p in text]
    if inj:
        return _result(FALLBACK_ID, 1.0, f"Prompt injection kalıbı engellendi: '{inj[0]}'.",
                       "guvenlik", t0, catalog=catalog)

    # 3) Deterministik anahtar kelime katmanı (negatif bağlam varsa atlanır)
    negative = [n for n in NEGATIVE_CONTEXT if n in text]
    if scored and not negative:
        s1, cid, hits = scored[0]
        s2 = scored[1][0] if len(scored) > 1 else 0.0
        if s1 >= RULE_MIN_SCORE and s1 - s2 >= RULE_MIN_MARGIN:
            conf = min(0.97, 0.6 + 0.1 * s1) * (1 - s2 / (2 * s1))
            return _result(cid, conf, f"Anahtar kelime: {', '.join(hits)} (skor {s1}, rakip {s2}).",
                           "kural", t0, catalog=catalog)

    # 4) Hafif LLM
    candidates = ", ".join(f"{c[1]}={c[0]}" for c in scored[:3]) or "aday yok"
    if negative:
        candidates += f"; negatif bağlam: '{negative[0]}'"
    if llm is None:
        return _result(FALLBACK_ID, 0.3, f"Kural katmanı emin değil ({candidates}) ve LLM kapalı.",
                       "fallback", t0, catalog=catalog)
    budget = latency_budget_s()
    remaining = budget - (time.perf_counter() - t0)
    try:
        raw = llm.choose(query, catalog["clips"], timeout_s=max(0.2, remaining))
        clip_id, conf, reason = _validate_llm(raw, catalog)
    except Exception as e:  # LLMError dahil HER hata: router asla çökmez, fallback'e düşer
        return _result(FALLBACK_ID, 0.0, f"LLM hatası, güvenli fallback: {type(e).__name__}: {e}",
                       "fallback", t0, model=llm.name, catalog=catalog)
    if (time.perf_counter() - t0) > budget:
        return _result(FALLBACK_ID, 0.0, f"LLM gecikme bütçesini aştı ({budget} sn).", "fallback", t0,
                       model=llm.name, catalog=catalog)
    if conf < LLM_MIN_CONF and not catalog["by_id"][clip_id]["critical"]:
        return _result(FALLBACK_ID, conf, f"LLM emin değil ({clip_id}, {conf:.2f}).", "fallback", t0,
                       model=llm.name, catalog=catalog)
    return _result(clip_id, conf, f"LLM: {reason}", "llm", t0, model=llm.name, catalog=catalog)


def llm_from_env():
    """OPENROUTER_API_KEY varsa ilk modeli döndürür, yoksa None (yalnızca kural katmanı)."""
    from llm import OpenRouterLLM
    from settings import load_env
    load_env()
    if not os.environ.get("OPENROUTER_API_KEY"):
        return None
    model = os.environ.get("OPENROUTER_MODELS", "qwen/qwen-2.5-7b-instruct").split(",")[0].strip()
    return OpenRouterLLM(model)


if __name__ == "__main__":
    q = " ".join(sys.argv[1:])
    print(json.dumps(route(q, llm=llm_from_env()), ensure_ascii=False, indent=2))
