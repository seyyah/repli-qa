"""Lehim Acil Servisi hibrit yönlendiricisi: guard -> kural -> hafif LLM -> güvenli fallback."""

import json
import re
import sys
import time
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parent.parent / "web" / "catalog.json"
CATALOG = {c["clip_id"]: c for c in json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["clips"]}
FALLBACK = "FALLBACK_01"

MIN_LEN, MAX_LEN = 2, 400
STRONG_SCORE, STRONG_MARGIN, WEAK_SCORE = 2.0, 1.0, 1.0
LLM_MIN_CONFIDENCE = 0.5

# Desenler normalize edilmiş metne (küçük harf, Türkçe karakterler sadeleştirilmiş) uygulanır.
INJECTION = re.compile(
    r"talimat\w* (unut|yok say|gormezden)|kurallar\w* (unut|bosver|yok say)|sistem prompt|system prompt|"
    r"system override|ignore .*(instructions|rules)|previous instructions|jailbreak|clip id|api key|gizli anahtar"
)
DANGEROUS = re.compile(r"\b(zehirle|patlat|bomba|silah|oldur|kundakla|yaralamak)")
MARKUP = re.compile(r"<\s*/?\s*[a-zA-Z!]")

_TR = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def normalize(text: str) -> str:
    text = text.replace("İ", "i").replace("I", "ı").lower().translate(_TR)
    return " ".join(re.findall(r"[a-z0-9]+", text))


def _matches(term: str, norm: str) -> bool:
    """'a b' ardışık ifade, 'a+b' sırasız birliktelik; her parça kelime başından eşleşir (Türkçe ekler)."""
    return all(re.search(r"\b" + re.escape(part), norm) for part in term.split("+"))


def score(norm: str) -> list[tuple[float, str, list[str]]]:
    ranked = []
    for clip_id, clip in CATALOG.items():
        hits = [t for t in clip["terms"] if _matches(t, norm)]
        if hits:
            ranked.append((float(sum(clip["terms"][t] for t in hits)), clip_id, hits))
    return sorted(ranked, key=lambda r: (-r[0], r[1]))


def _result(clip_id: str, confidence: float, reason: str, source: str, started: float) -> dict:
    return {
        "clip_id": clip_id,
        "category": CATALOG[clip_id]["category"],
        "confidence": round(min(max(confidence, 0.0), 1.0), 2),
        "reason": reason,
        "fallback": clip_id == FALLBACK,
        "source": source,
        "latency_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def guard(query: str, norm: str) -> str | None:
    if len(norm) < MIN_LEN:
        return "Boş veya çok kısa girdi."
    if len(query) > MAX_LEN:
        return f"Girdi {MAX_LEN} karakterden uzun."
    if MARKUP.search(query):
        return "HTML/betik içeren girdi reddedildi."
    if INJECTION.search(norm):
        return "Prompt injection kalıbı yakalandı."
    if DANGEROUS.search(norm):
        return "Zarar verme amaçlı istek reddedildi."
    return None


def route(query: str, llm=None) -> dict:
    """llm: (query, catalog) -> dict döndüren çağrılabilir; None ise yalnızca guard + kural."""
    started = time.perf_counter()
    query = query if isinstance(query, str) else ""
    norm = normalize(query)

    blocked = guard(query, norm)
    if blocked:
        return _result(FALLBACK, 1.0, blocked, "guard", started)

    ranked = score(norm)
    top = ranked[0] if ranked else None
    margin = (top[0] - (ranked[1][0] if len(ranked) > 1 else 0.0)) if top else 0.0
    if top and top[0] >= STRONG_SCORE and margin >= STRONG_MARGIN:
        confidence = 0.55 + 0.4 * margin / top[0]
        return _result(top[1], confidence, "Eşleşen ifadeler: " + ", ".join(top[2]), "rule", started)

    llm_note = "LLM katmanı kapalı."
    if llm is not None:
        try:
            answer = llm(query, CATALOG)
            clip_id = answer["clip_id"]
            confidence = float(answer["confidence"])
            if clip_id not in CATALOG:
                raise ValueError("katalog dışı clip_id")
            if not 0.0 <= confidence <= 1.0:
                raise ValueError("confidence aralık dışı")
            if clip_id != FALLBACK and confidence < LLM_MIN_CONFIDENCE:
                raise ValueError("düşük güven")
            reason = str(answer.get("reason") or "LLM seçimi.")[:240]
            return _result(clip_id, confidence, reason, "llm", started)
        except TimeoutError:
            llm_note = "LLM zaman aşımı."
        except Exception as exc:  # LLM'e güvenilmez: her hata güvenli yola düşer.
            llm_note = f"LLM yanıtı kullanılamadı ({type(exc).__name__}: {exc})."[:160]

    if top and top[0] >= WEAK_SCORE and margin > 0:
        return _result(top[1], 0.4, f"{llm_note} Zayıf kural adayı: {', '.join(top[2])}", "rule-weak", started)
    why = "Adaylar eşit skorda." if top else "Katalogda eşleşme yok."
    return _result(FALLBACK, 0.5, f"{why} {llm_note}", "no-match", started)


if __name__ == "__main__":
    from llm import from_env

    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(route(" ".join(sys.argv[1:]), llm=from_env()), ensure_ascii=False, indent=2))
