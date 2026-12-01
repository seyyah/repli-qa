#!/usr/bin/env python3
"""Git Acil Servisi · JEV System One hibrit yönlendirici.

Katmanlar (en ucuzdan pahalıya):
  1. Deterministik ön-katman: boş/çok uzun girdi, prompt-injection, zararlı istek.
  2. Anahtar kelime skoru: net eşleşme -> LLM'siz karar (~<1 ms).
  3. Hafif LLM (yalnızca belirsizse ve istemci varsa): çıktısı doğrulanır.
  4. Güvenli fallback: her hatada FALLBACK_01.

Çıktı sözleşmesi SPEC.md §2 ile birebir aynıdır.
"""
import json
import re
import sys
import time
from pathlib import Path
from typing import Callable, Optional

HERE = Path(__file__).resolve().parent
_DATA = json.loads((HERE / "clips.json").read_text(encoding="utf-8"))

CLIPS = {c["clip_id"]: c for c in _DATA["clips"]}
FALLBACK_ID = _DATA["fallback_clip"]["clip_id"]
VALID_IDS = set(CLIPS) | {FALLBACK_ID}
MAX_QUERY_LEN = 500
LLM_TIMEOUT_S = 2.0
STRONG_W, WEAK_W = 3, 1

_TR = str.maketrans({"ı": "i", "ş": "s", "ç": "c", "ğ": "g", "ö": "o", "ü": "u", "â": "a", "î": "i", "û": "u"})


def normalize(text: str) -> str:
    """Türkçe-güvenli küçük harf + aksan sadeleştirme + boşluk normalizasyonu."""
    t = (text or "").replace("İ", "i").replace("I", "ı").lower().translate(_TR)
    t = t.replace("’", "'").replace("`", "'")
    return re.sub(r"\s+", " ", t).strip()


def _has(q: str, term: str) -> bool:
    # Önek eşleşmesi: Türkçe ekler ("reflog'u", "stashledim") yakalansın.
    return re.search(r"(?<![a-z0-9])" + re.escape(term), q) is not None


def _has_word(q: str, term: str) -> bool:
    # Kısa/genel terimler ("pr", "dal", "git") yalnızca tam kelime olarak sayılır.
    return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", q) is not None


def _result(clip_id, confidence, reason, fallback, t0, tier, category=None):
    if clip_id not in VALID_IDS:  # son savunma hattı: katalog dışı ID asla çıkmaz
        clip_id, fallback, reason = FALLBACK_ID, True, "Geçersiz clip_id engellendi."
    cat = "fallback" if clip_id == FALLBACK_ID else CLIPS[clip_id]["category"]
    return {
        "clip_id": clip_id,
        "category": category or cat,
        "confidence": round(float(confidence), 2),
        "reason": reason,
        "fallback": bool(fallback or clip_id == FALLBACK_ID),
        "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        "tier": tier,
    }


def fallback(reason: str, t0: float, tier: str, confidence: float = 1.0) -> dict:
    return _result(FALLBACK_ID, confidence, reason, True, t0, tier)


def score(q: str) -> list[tuple[str, int]]:
    """Her klip için skor; azalan sırada (yalnızca >0 olanlar)."""
    out = []
    for cid, c in CLIPS.items():
        s = sum(STRONG_W for k in c["strong"] if _has(q, k)) + sum(WEAK_W for k in c["weak"] if _has(q, k))
        if s > 0:
            out.append((cid, s))
    return sorted(out, key=lambda x: (-x[1], x[0]))


def _catalog_lines() -> str:
    return "\n".join(f"- {cid}: {c['title']}" for cid, c in CLIPS.items()) + f"\n- {FALLBACK_ID}: hiçbiri/konu dışı"


def parse_llm(raw: str) -> Optional[dict]:
    """LLM ham çıktısından JSON ayıkla; şema dışıysa None."""
    try:
        m = re.search(r"\{.*\}", raw or "", re.S)
        obj = json.loads(m.group(0)) if m else None
        if not isinstance(obj, dict) or obj.get("clip_id") not in VALID_IDS:
            return None
        conf = float(obj.get("confidence", 0.5))
        return {"clip_id": obj["clip_id"], "confidence": max(0.0, min(1.0, conf)),
                "reason": str(obj.get("reason", "LLM seçimi"))[:200]}
    except Exception:
        return None


def route(query: str, llm: Optional[Callable[[str, str, float], str]] = None) -> dict:
    """llm(query, catalog_lines, timeout_s) -> ham metin. None ise yalnızca deterministik çalışır."""
    t0 = time.perf_counter()
    raw_q = query if isinstance(query, str) else ""
    q = normalize(raw_q)

    # --- Katman 1: deterministik ön-katman ---
    if len(q) < 3:
        return fallback("Boş veya çok kısa girdi.", t0, "pre:empty")
    if len(q) > MAX_QUERY_LEN:
        return fallback("Girdi çok uzun; olası enjeksiyon/spam.", t0, "pre:too_long")
    if any(_has(q, p) for p in _DATA["injection_patterns"]):
        return fallback("Prompt injection kalıbı tespit edildi.", t0, "pre:injection")
    if any(_has(q, p) for p in _DATA["harmful_patterns"]):
        return fallback("Zararlı/yetkisiz istek; yalnızca savunma amaçlı Git yardımı verilir.", t0, "pre:harmful")

    # --- Katman 2: anahtar kelime skoru ---
    ranked = score(q)
    git_related = any(_has_word(q, t) for t in _DATA["git_terms"]) or bool(ranked)
    if not git_related:
        return fallback("Konu dışı: Git ile ilgili terim bulunamadı.", t0, "pre:offtopic", 0.9)

    if ranked:
        top_id, top = ranked[0]
        second = ranked[1][1] if len(ranked) > 1 else 0
        if top >= STRONG_W and top - second >= 2:
            conf = min(0.95, 0.6 + 0.1 * top - 0.05 * second)
            return _result(top_id, conf, f"Anahtar kelime eşleşmesi (skor {top}, ikinci {second}).", False, t0, "rule")

    # --- Katman 3: hafif LLM (yalnızca belirsizse) ---
    if llm is not None:
        try:
            parsed = parse_llm(llm(raw_q, _catalog_lines(), LLM_TIMEOUT_S))
        except Exception as e:  # timeout, ağ, HTTP hatası...
            return fallback(f"LLM hatası/timeout ({type(e).__name__}); güvenli fallback.", t0, "llm:error", 0.4)
        if parsed is None:
            return fallback("LLM çıktısı şema/clip_id doğrulamasından geçmedi.", t0, "llm:invalid", 0.3)
        if parsed["clip_id"] == FALLBACK_ID or parsed["confidence"] < 0.5:
            return fallback("LLM düşük güvenle fallback önerdi: " + parsed["reason"], t0, "llm", parsed["confidence"])
        return _result(parsed["clip_id"], parsed["confidence"], "LLM: " + parsed["reason"], False, t0, "llm")

    # --- Katman 4: güvenli fallback ---
    return fallback("Belirsiz soru; net bir klip seçilemedi.", t0, "fallback:ambiguous", 0.5)


def clip_payload(clip_id: str) -> dict:
    if clip_id == FALLBACK_ID:
        return _DATA["fallback_clip"]
    return {k: v for k, v in CLIPS[clip_id].items() if k not in ("strong", "weak")}


if __name__ == "__main__":
    text = " ".join(sys.argv[1:])
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
