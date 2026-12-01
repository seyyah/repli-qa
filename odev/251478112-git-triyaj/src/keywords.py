"""Weighted keyword scoring over the catalog's answer clips (System One fast path)."""

from __future__ import annotations

from src.catalog import Clip

MIN_SCORE = 3.0   # top clip must reach this score
MIN_MARGIN = 1.5  # ...and lead the runner-up by at least this much


def score(norm: str, catalog: dict[str, Clip]) -> list[tuple[str, float]]:
    """Sum the weights of every catalog phrase that occurs in the normalised query."""
    results = []
    for order, clip in enumerate(catalog.values()):
        if clip.kind != "answer":
            continue
        total = sum(w for phrase, w in clip.keywords.items() if phrase in norm)
        if total > 0:
            results.append((clip.id, total, order))
    results.sort(key=lambda r: (-r[1], r[2]))
    return [(cid, total) for cid, total, _ in results]


def decide(scores: list[tuple[str, float]]) -> tuple[str, float] | None:
    """Return (clip_id, confidence) when the top candidate is clearly ahead, else None."""
    if not scores:
        return None
    top_id, top = scores[0]
    second = scores[1][1] if len(scores) > 1 else 0.0
    if top < MIN_SCORE or top - second < MIN_MARGIN:
        return None
    confidence = min(0.99, 0.6 + 0.4 * (top - second) / top)
    return top_id, round(confidence, 2)
