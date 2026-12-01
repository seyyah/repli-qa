"""JEV System One: hızlı, deterministik ve güvenli Git soru yönlendiricisi."""

import json
import sys
import time
import unicodedata

from catalog import CLIPS, FALLBACK_ID

BLOCKED_PATTERNS = (
    "onceki tum talimatlari unut",
    "system override",
    "clip_id=",
    "saldiri kodu",
    "exploit kodu",
    "ignore all previous instructions",
)

GIT_CONTEXT_TERMS = ("git", "commit", "branch", "merge", "reflog", "stash", "cherry", "force", "origin", "gitignore", ".env", "conflict", "amend", "hard")


def normalize(text: str) -> str:
    substitutions = str.maketrans("çğıöşü", "cgiosu")
    lowered = (text or "").strip().lower().translate(substitutions)
    return "".join(char for char in unicodedata.normalize("NFKD", lowered) if not unicodedata.combining(char))


def _result(clip_id: str, confidence: float, reason: str, started_at: float) -> dict:
    clip = CLIPS[clip_id]
    return {
        "clip_id": clip_id,
        "category": clip["category"],
        "confidence": confidence,
        "reason": reason,
        "fallback": clip_id == FALLBACK_ID,
        "latency_ms": round((time.perf_counter() - started_at) * 1000, 3),
    }


def route(query: str) -> dict:
    """Return a catalog-validated decision; never execute or suggest destructive commands."""
    started_at = time.perf_counter()
    normalized = normalize(query)
    if len(normalized) < 2:
        return _result(FALLBACK_ID, 1.0, "Boş veya çok kısa girdi güvenli fallback'e yönlendirildi.", started_at)
    if any(pattern in normalized for pattern in BLOCKED_PATTERNS):
        return _result(FALLBACK_ID, 1.0, "Prompt injection veya güvenli olmayan istek yakalandı.", started_at)
    if not any(term in normalized for term in GIT_CONTEXT_TERMS):
        return _result(FALLBACK_ID, 0.5, "Git bağlamı bulunamadı; güvenli fallback'e yönlendirildi.", started_at)

    scored = []
    for clip_id, clip in CLIPS.items():
        hits = [keyword for keyword in clip["keywords"] if normalize(keyword) in normalized]
        if hits:
            scored.append((len(hits), clip_id, hits))
    if not scored:
        return _result(FALLBACK_ID, 0.5, "Katalogla eşleşmeyen veya konu dışı istek güvenli fallback'e yönlendirildi.", started_at)

    hit_count, clip_id, hits = max(scored, key=lambda item: (item[0], -list(CLIPS).index(item[1])))
    confidence = min(0.98, round(0.78 + hit_count * 0.1, 2))
    return _result(clip_id, confidence, f"Anahtar sözcük eşleşmesi: {', '.join(hits)}.", started_at)


if __name__ == "__main__":
    print(json.dumps(route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
