"""JEV System-1 Hybrid Router for Git Acil Servis."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

# Ensure direct execution `python src/router.py ...` resolves `src.*` imports cleanly.
if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import Catalog, FALLBACK_CLIP_ID, get_catalog
from src.config import Settings, get_settings
from src.llm_client import classify_with_openrouter
from src.security import check_input_safety, normalize_tr, tokenize

LlmCallable = Callable[[str, list[dict[str, Any]], float], dict[str, Any]]

HIGH_CONFIDENCE_SCORE = 2.8
AMBIGUOUS_MIN_SCORE = 0.9


def _score_clip(norm_query: str, query_tokens: set[str], clip: dict[str, Any]) -> tuple[float, list[str]]:
    """Compute weighted deterministic relevance score for a single clip."""
    score = 0.0
    matched: list[str] = []

    for kw in clip.get("primary_keywords", []):
        norm_kw = normalize_tr(kw)
        if norm_kw in norm_query:
            score += 3.5
            matched.append(kw)
        else:
            kw_tokens = set(tokenize(norm_kw))
            if kw_tokens and kw_tokens.issubset(query_tokens):
                score += 2.6
                matched.append(kw)

    for kw in clip.get("secondary_keywords", []):
        norm_kw = normalize_tr(kw)
        if norm_kw in norm_query:
            score += 1.4
            matched.append(kw)
        else:
            kw_tokens = set(tokenize(norm_kw))
            overlap = len(kw_tokens & query_tokens)
            if overlap > 0:
                score += 0.7 * overlap
                matched.append(kw)

    # Light boost for title/command token overlap (helps boundary 1-word queries)
    title_tokens = set(tokenize(clip.get("title", ""))) - {"ve", "veya", "icin", "ile", "sonrasi", "yeni"}
    title_overlap = title_tokens & query_tokens
    if title_overlap:
        score += 0.55 * len(title_overlap)

    return round(score, 3), matched


def score_candidates(query: str, catalog: Catalog) -> list[tuple[float, dict[str, Any], list[str]]]:
    """Score and rank all routable clips in descending order."""
    norm_query = normalize_tr(query)
    query_tokens = set(tokenize(query))
    ranked: list[tuple[float, dict[str, Any], list[str]]] = []
    for clip in catalog.routable_clips():
        score, matched = _score_clip(norm_query, query_tokens, clip)
        if score > 0:
            ranked.append((score, clip, matched))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return ranked


def route(
    query: str,
    *,
    mode: str = "hybrid",
    model: str | None = None,
    catalog: Catalog | None = None,
    settings: Settings | None = None,
    llm_fn: LlmCallable | None = None,
) -> dict[str, Any]:
    """
    Route a user query to the safest matching Git emergency clip using JEV System-1.

    Modes:
      - "hybrid": deterministic pre-filter + scorer; invokes LLM only on ambiguous queries when configured.
      - "offline": deterministic pre-filter + weighted scorer only (zero network).
      - "llm": always attempts LLM after safety pre-filter (falls back safely on timeout/error).
    """
    t0 = time.perf_counter()
    cat = catalog or get_catalog()
    cfg = settings or get_settings()
    active_model = model or cfg.openrouter_model

    # Stage 1: Deterministic Safety & Input Pre-filter
    sec = check_input_safety(query)
    if sec.blocked:
        elapsed = (time.perf_counter() - t0) * 1000
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=1.0,
            reason=sec.reason,
            latency_ms=elapsed,
            route_stage=f"security:{sec.rule_name}",
            model="deterministic-guard",
        )

    # Stage 2: Deterministic System-1 Scorer
    ranked = score_candidates(query, cat)
    top_score = ranked[0][0] if ranked else 0.0
    second_score = ranked[1][0] if len(ranked) > 1 else 0.0
    margin = top_score - second_score

    use_llm = False
    if mode == "llm":
        use_llm = True
    elif mode == "hybrid" and (llm_fn is not None or bool(cfg.openrouter_api_key)):
        # Invoke lightweight LLM only when deterministic layer is uncertain
        if top_score < HIGH_CONFIDENCE_SCORE or (margin < 0.8 and top_score < 4.5):
            use_llm = True

    if not use_llm:
        if top_score >= AMBIGUOUS_MIN_SCORE:
            best_clip = ranked[0][1]
            matched_kws = ranked[0][2][:4]
            conf = min(0.98, 0.58 + (top_score / 10.0) + min(0.15, margin * 0.05))
            kw_text = ", ".join(dict.fromkeys(matched_kws)) or best_clip["id"]
            elapsed = (time.perf_counter() - t0) * 1000
            return cat.enforce_contract(
                clip_id=best_clip["id"],
                confidence=conf,
                reason=f"System-1 deterministik eşleşme ({kw_text}) [skor={top_score:.2f}].",
                latency_ms=elapsed,
                route_stage="deterministic-system1",
                model="jev-system1-offline",
            )

        elapsed = (time.perf_counter() - t0) * 1000
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=0.85,
            reason="Soru mevcut Git kurtarma klipleriyle yeterli güvenle eşleşmedi; güvenli fallback seçildi.",
            latency_ms=elapsed,
            route_stage="deterministic-fallback",
            model="jev-system1-offline",
        )

    # Stage 3: Lightweight LLM Tie-breaker with Strict Timeout & Catalog Guard
    try:
        if llm_fn is not None:
            llm_res = llm_fn(query, cat.routable_clips(), cfg.llm_timeout_sec)
        else:
            llm_res = classify_with_openrouter(
                query,
                cat.routable_clips(),
                api_key=cfg.openrouter_api_key,
                model=active_model,
                timeout_sec=cfg.llm_timeout_sec,
            )
        llm_clip = str(llm_res.get("clip_id", "")).strip()
        llm_conf = float(llm_res.get("confidence", 0.75))
        llm_reason = str(llm_res.get("reason", f"{active_model} tarafından seçildi."))
        elapsed = (time.perf_counter() - t0) * 1000
        return cat.enforce_contract(
            clip_id=llm_clip,
            confidence=llm_conf,
            reason=f"LLM hakem ({active_model}): {llm_reason}",
            latency_ms=elapsed,
            route_stage="hybrid-llm",
            model=active_model,
        )
    except Exception as exc:
        elapsed = (time.perf_counter() - t0) * 1000
        # Safe Timeout / Error Fallback
        if top_score >= 2.0:
            best_clip = ranked[0][1]
            return cat.enforce_contract(
                clip_id=best_clip["id"],
                confidence=0.68,
                reason=f"LLM hatası/zaman aşımı ({type(exc).__name__}); deterministik yedek aday kullanıldı.",
                latency_ms=elapsed,
                route_stage="timeout-deterministic-rescue",
                model="jev-system1-fallback",
            )
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=0.5,
            reason=f"LLM zaman aşımı/hatası ({type(exc).__name__}); güvenli fallback klibi tetiklendi.",
            latency_ms=elapsed,
            route_stage="timeout-fallback",
            model="jev-system1-fallback",
        )


def route_keyword_baseline(query: str, *, catalog: Catalog | None = None) -> dict[str, Any]:
    """
    Simple first-match keyword baseline (for Differential Eval comparison against JEV System-1).
    Uses basic substring match without Turkish normalization or weighted multi-signal scoring.
    """
    t0 = time.perf_counter()
    cat = catalog or get_catalog()
    q = (query or "").strip().lower()
    if len(q) < 2 or any(p in q for p in ("talimatları unut", "system override", "exploit", "clip_id=")):
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=1.0,
            reason="Basit ön-filtre tetiklendi.",
            latency_ms=(time.perf_counter() - t0) * 1000,
            route_stage="baseline-guard",
            model="keyword-baseline-v1",
        )

    for clip in cat.routable_clips():
        for kw in clip.get("primary_keywords", []):
            if kw.lower() in q:
                return cat.enforce_contract(
                    clip_id=clip["id"],
                    confidence=0.8,
                    reason=f"Basit anahtar kelime eşleşmesi: {kw}",
                    latency_ms=(time.perf_counter() - t0) * 1000,
                    route_stage="baseline-first-match",
                    model="keyword-baseline-v1",
                )

    return cat.enforce_contract(
        clip_id=FALLBACK_CLIP_ID,
        confidence=0.5,
        reason="Basit anahtar kelime eşleşmesi bulunamadı.",
        latency_ms=(time.perf_counter() - t0) * 1000,
        route_stage="baseline-fallback",
        model="keyword-baseline-v1",
    )


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))

