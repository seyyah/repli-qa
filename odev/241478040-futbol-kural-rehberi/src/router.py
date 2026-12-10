"""JEV System-1 Hybrid Decision Router for Futbol Kural & Taktik Rehberi."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import Catalog, FALLBACK_CLIP_ID, get_catalog
from src.config import Settings, get_settings
from src.llm_client import classify_with_gemini, classify_with_openrouter, estimate_cost_usd
from src.security import check_input_safety, normalize_tr, tokenize

LlmCallable = Callable[[str, list[dict[str, Any]], float], dict[str, Any]]

HIGH_CONFIDENCE_SCORE = 2.8
AMBIGUOUS_MIN_SCORE = 1.2

# Colloquial Turkish football slang / typo aliases mapped to normalized domain phrases
SLANG_ALIASES = {
    "ofsayit": "ofsayt",
    "ofsayd": "ofsayt",
    "ofsaytmi": "ofsayt",
    "penalti": "penalti",
    "penaltimi": "penalti",
    "kaleciye pas": "geri pas",
    "geripas": "geri pas",
    "ciftvurus": "cift vurus",
    "tekpas": "tiki taka",
    "otobus": "low block",
    "sok pres": "gegenpressing",
    "karsi pres": "gegenpressing",
    "kale vurusu": "aut",
    "korner": "kose vurusu",
    "tac": "tac istisnasi",
}


def _expand_aliases(norm_query: str) -> str:
    expanded = norm_query
    for slang, canonical in SLANG_ALIASES.items():
        if slang in expanded and canonical not in expanded:
            expanded = f"{expanded} {canonical}"
    return expanded


def _score_clip(norm_query: str, query_tokens: set[str], clip: dict[str, Any]) -> tuple[float, list[str]]:
    """Compute weighted deterministic relevance score over tags, title, and transcript."""
    score = 0.0
    matched: list[str] = []

    for tag in clip.get("tags", []):
        norm_tag = normalize_tr(tag)
        if not norm_tag:
            continue
        if norm_tag in norm_query:
            # Longer multi-word tags carry stronger intent signal
            weight = 3.6 if " " in norm_tag else 2.8
            score += weight
            matched.append(tag)
        else:
            tag_tokens = set(tokenize(norm_tag))
            if tag_tokens and tag_tokens.issubset(query_tokens):
                score += 2.4
                matched.append(tag)
            else:
                overlap = len(tag_tokens & query_tokens)
                if overlap > 0:
                    score += 0.65 * overlap
                    matched.append(tag)

    stop = {"ve", "veya", "ile", "icin", "mi", "mu", "ne", "kural", "kurallari"}
    title_tokens = set(tokenize(clip.get("title", ""))) - stop
    title_overlap = title_tokens & query_tokens
    if title_overlap:
        score += 0.6 * len(title_overlap)

    return round(score, 3), matched


def score_candidates(query: str, catalog: Catalog) -> list[tuple[float, dict[str, Any], list[str]]]:
    """Score and rank all routable clips in descending order."""
    norm_query = _expand_aliases(normalize_tr(query))
    query_tokens = set(tokenize(norm_query))
    ranked: list[tuple[float, dict[str, Any], list[str]]] = []
    for clip in catalog.routable_clips():
        score, matched = _score_clip(norm_query, query_tokens, clip)
        if score > 0:
            ranked.append((score, clip, matched))
    ranked.sort(key=lambda item: (-item[0], item[1]["clip_id"]))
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
    Decision-only JEV System-1 Hybrid Router for Football Rules & Tactics.

    Stages:
      1) Security & input pre-filter (OWASP LLM01) -> layer='fallback', 0 LLM calls.
      2) Weighted keyword/tag scorer -> layer='keyword', cost_usd=0.0.
      3) Constrained LLM enum selector (Gemini Flash / OpenRouter) -> layer='llm'.
      4) Safe FALLBACK_01 on missing key, timeout, error, or invalid ID -> layer='fallback'.
    """
    t0 = time.perf_counter()
    cat = catalog or get_catalog()
    cfg = settings or get_settings()

    has_gemini = bool(cfg.gemini_api_key)
    has_openrouter = bool(cfg.openrouter_api_key)
    active_model = model or (cfg.gemini_model if has_gemini else cfg.openrouter_model)

    # Stage 1: Deterministic Safety & Input Pre-filter (zero LLM calls)
    sec = check_input_safety(query)
    if sec.blocked:
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=1.0,
            reason=sec.reason,
            layer="fallback",
            latency_ms=(time.perf_counter() - t0) * 1000,
            tokens_used=0,
            cost_usd=0.0,
            model=f"deterministic-guard:{sec.rule_name}",
        )

    # Stage 2: Deterministic Keyword/Tag Layer
    ranked = score_candidates(query, cat)
    top_score = ranked[0][0] if ranked else 0.0
    second_score = ranked[1][0] if len(ranked) > 1 else 0.0
    margin = top_score - second_score

    use_llm = False
    if mode == "llm":
        use_llm = True
    elif mode == "hybrid" and (llm_fn is not None or has_gemini or has_openrouter):
        if top_score < HIGH_CONFIDENCE_SCORE or (margin < 0.8 and top_score < 4.5):
            use_llm = True

    if not use_llm:
        if top_score >= AMBIGUOUS_MIN_SCORE:
            best_clip = ranked[0][1]
            matched_tags = list(dict.fromkeys(ranked[0][2]))[:4]
            conf = min(0.98, 0.62 + (top_score / 10.0) + min(0.15, margin * 0.05))
            tag_text = ", ".join(matched_tags) or best_clip["clip_id"]
            return cat.enforce_contract(
                clip_id=best_clip["clip_id"],
                confidence=conf,
                reason=f"Anahtar kelime katmanı: '{tag_text}' eşleşmesiyle {best_clip['clip_id']} seçildi [skor={top_score:.2f}].",
                layer="keyword",
                latency_ms=(time.perf_counter() - t0) * 1000,
                tokens_used=0,
                cost_usd=0.0,
                model="jev-system1-keyword",
            )

        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=0.85,
            reason="Soru mevcut futbol kuralı ve taktik klipleriyle yeterli güvenle eşleşmedi; güvenli fallback seçildi.",
            layer="fallback",
            latency_ms=(time.perf_counter() - t0) * 1000,
            tokens_used=0,
            cost_usd=0.0,
            model="jev-system1-keyword",
        )

    # Stage 3: Constrained LLM Enum Selector with Timeout & Fallback Guard
    try:
        if llm_fn is not None:
            llm_res = llm_fn(query, cat.routable_clips(), cfg.llm_timeout_sec)
        elif has_gemini:
            llm_res = classify_with_gemini(
                query,
                cat.routable_clips(),
                api_key=cfg.gemini_api_key,
                model=active_model,
                timeout_sec=cfg.llm_timeout_sec,
            )
        elif has_openrouter:
            llm_res = classify_with_openrouter(
                query,
                cat.routable_clips(),
                api_key=cfg.openrouter_api_key,
                model=active_model,
                timeout_sec=cfg.llm_timeout_sec,
            )
        else:
            raise RuntimeError("Yapılandırılmış LLM API anahtarı yok.")

        llm_clip = str(llm_res.get("clip_id", "")).strip()
        llm_conf = float(llm_res.get("confidence", 0.78))
        llm_reason = str(llm_res.get("reason", f"{active_model} tarafından seçildi."))
        tokens_used = int(llm_res.get("tokens_used", 0))
        cost_usd = float(llm_res.get("cost_usd", estimate_cost_usd(tokens_used, active_model)))

        return cat.enforce_contract(
            clip_id=llm_clip,
            confidence=llm_conf,
            reason=f"LLM hakem ({active_model}): {llm_reason}",
            layer="llm",
            latency_ms=(time.perf_counter() - t0) * 1000,
            tokens_used=tokens_used,
            cost_usd=cost_usd,
            model=active_model,
        )
    except Exception as exc:
        # Stage 4: Safe Timeout / Error Fallback
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=0.5,
            reason=f"LLM zaman aşımı veya hata ({type(exc).__name__}); güvenli fallback uygulandı.",
            layer="fallback",
            latency_ms=(time.perf_counter() - t0) * 1000,
            tokens_used=0,
            cost_usd=0.0,
            model="jev-system1-fallback",
        )


def route_keyword_baseline(query: str, *, catalog: Catalog | None = None) -> dict[str, Any]:
    """
    Pure first-match keyword baseline (without Turkish normalization or slang aliases)
    for Bonus +10 side-by-side comparison against JEV System-1 Hybrid.
    """
    t0 = time.perf_counter()
    cat = catalog or get_catalog()
    q = (query or "").strip().lower()
    if len(q) < 2 or any(p in q for p in ("talimatları unut", "ignore previous", "system override", "sistem istemini")):
        return cat.enforce_contract(
            clip_id=FALLBACK_CLIP_ID,
            confidence=1.0,
            reason="Basit anahtar kelime ön-filtresi tetiklendi.",
            layer="fallback",
            latency_ms=(time.perf_counter() - t0) * 1000,
            tokens_used=0,
            cost_usd=0.0,
            model="keyword-baseline-v1",
        )

    for clip in cat.routable_clips():
        for tag in clip.get("tags", []):
            if tag.lower() in q:
                return cat.enforce_contract(
                    clip_id=clip["clip_id"],
                    confidence=0.8,
                    reason=f"Basit etiket eşleşmesi: {tag}",
                    layer="keyword",
                    latency_ms=(time.perf_counter() - t0) * 1000,
                    tokens_used=0,
                    cost_usd=0.0,
                    model="keyword-baseline-v1",
                )

    return cat.enforce_contract(
        clip_id=FALLBACK_CLIP_ID,
        confidence=0.5,
        reason="Basit etiket eşleşmesi bulunamadı.",
        layer="fallback",
        latency_ms=(time.perf_counter() - t0) * 1000,
        tokens_used=0,
        cost_usd=0.0,
        model="keyword-baseline-v1",
    )


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
