#!/usr/bin/env python3
"""Deterministic System-1 router for Pipeline ER (pure Python stdlib)."""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import CATALOG, CATEGORY_CUES, VALID_CLIP_IDS
from src.safety import check_safety

CONFIDENCE_THRESHOLD = 0.45
MIN_RAW_SCORE = 2.0
MAX_LLM_TIMEOUT_SEC = 2.4

_TOKEN_RE = re.compile(r"[a-z0-9_]+")


def _normalize(text: str) -> tuple[str, set[str]]:
    lowered = re.sub(r"\s+", " ", text.lower()).strip()
    tokens = set(_TOKEN_RE.findall(lowered))
    return lowered, tokens


def _word_boundary_match(term: str, text: str) -> bool:
    return re.search(r"(?<![a-z0-9_])" + re.escape(term) + r"(?![a-z0-9_])", text) is not None


def _score_clip(clip: dict, lowered: str, tokens: set[str]) -> tuple[float, list[str]]:
    score = 0.0
    hits: list[str] = []

    for kw in clip["keywords"]:
        kw_l = kw.lower()
        if " " in kw_l or "." in kw_l or ":" in kw_l or "/" in kw_l:
            if kw_l in lowered:
                score += 2.5
                hits.append(kw)
        else:
            if kw_l in tokens or _word_boundary_match(kw_l, lowered):
                score += 1.0
                hits.append(kw)

    for pat in clip["patterns"]:
        if re.search(pat, lowered, flags=re.IGNORECASE):
            score += 2.5
            hits.append(f"pattern:{pat}")

    if score > 0.0:
        cues = CATEGORY_CUES.get(clip["category"], ())
        if any(cue in tokens or _word_boundary_match(cue, lowered) for cue in cues):
            score += 0.75

    return score, hits


def _compute_confidence(top_score: float, second_score: float) -> float:
    if top_score <= 0.0:
        return 0.0
    base = top_score / (top_score + 2.5)
    margin = max(0.0, top_score - second_score)
    margin_bonus = min(0.15, margin * 0.04)
    tie_penalty = 0.12 if (second_score > 0.0 and margin < 0.6) else 0.0
    conf = max(0.05, min(0.98, base + margin_bonus - tie_penalty))
    return round(conf, 2)


def _llm_fallback_enabled() -> bool:
    """Enable OpenRouter fallback only when a real API key is provided in env."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key or api_key == "your_openrouter_api_key_here":
        return False
    flag = os.getenv("ENABLE_LLM_FALLBACK", "").strip().lower()
    if flag in ("false", "0", "off", "no"):
        return False
    return True


def _strip_json_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _parse_timeout_sec() -> float:
    raw = os.getenv("ROUTER_TIMEOUT_MS", "2000").strip()
    try:
        ms = float(raw)
    except ValueError:
        ms = 2000.0
    return min(MAX_LLM_TIMEOUT_SEC, max(0.2, ms / 1000.0))


def _optional_llm_route(query: str) -> dict | None:
    """OpenRouter fallback for low-confidence queries; hard timeout < 2.5s."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct:free").strip()
    timeout_sec = _parse_timeout_sec()

    choices = "\n".join(
        f"- {cid}: [{c['category']}] {c['title']}"
        for cid, c in CATALOG.items()
    )
    prompt = (
        "Select the single best clip_id from the catalog below for this data engineering question, "
        "or FALLBACK_01 if none fit. Reply ONLY with JSON: "
        '{"clip_id":"...","confidence":0.0,"reason":"..."}\n'
        f"Catalog:\n{choices}\nQuestion: {query}"
    )

    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        parsed = json.loads(_strip_json_fences(str(content)))
        if not isinstance(parsed, dict):
            return None
        clip_id = str(parsed.get("clip_id", "")).strip()
        if clip_id not in VALID_CLIP_IDS:
            return None
        clip = CATALOG[clip_id]
        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "confidence": round(min(1.0, max(0.0, float(parsed.get("confidence", 0.6)))), 2),
            "reason": str(parsed.get("reason", "OpenRouter LLM fallback selection."))[:200],
            "fallback": clip_id == "FALLBACK_01",
        }
    except (urllib.error.URLError, OSError, TimeoutError, KeyError, ValueError, TypeError, json.JSONDecodeError):
        return None


def _finalize(result: dict, t0: float) -> dict:
    clip_id = result.get("clip_id", "FALLBACK_01")
    if clip_id not in VALID_CLIP_IDS:
        clip_id = "FALLBACK_01"
        result = {
            "clip_id": "FALLBACK_01",
            "category": "fallback",
            "confidence": 0.0,
            "reason": "Invalid clip_id guard triggered; returned safe fallback.",
            "fallback": True,
        }
    result["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 3)
    return result


def route(query: str) -> dict:
    """Route a data-engineering symptom to a catalog clip using the SPEC JSON contract."""
    t0 = time.perf_counter()

    safety_hit = check_safety(query)
    if safety_hit is not None:
        return _finalize(safety_hit, t0)

    lowered, tokens = _normalize(query)

    scored: list[tuple[float, str, list[str]]] = []
    for clip_id, clip in CATALOG.items():
        if clip_id == "FALLBACK_01":
            continue
        score, hits = _score_clip(clip, lowered, tokens)
        if score > 0.0:
            scored.append((score, clip_id, hits))

    scored.sort(key=lambda item: (-item[0], item[1]))

    if not scored:
        if _llm_fallback_enabled():
            llm_res = _optional_llm_route(query)
            if llm_res is not None:
                return _finalize(llm_res, t0)
        return _finalize(
            {
                "clip_id": "FALLBACK_01",
                "category": "fallback",
                "confidence": 0.25,
                "reason": "No domain symptom match found; returned safe fallback.",
                "fallback": True,
            },
            t0,
        )

    top_score, top_id, top_hits = scored[0]
    second_score = scored[1][0] if len(scored) > 1 else 0.0
    confidence = _compute_confidence(top_score, second_score)

    if top_score < MIN_RAW_SCORE or confidence < CONFIDENCE_THRESHOLD:
        if _llm_fallback_enabled():
            llm_res = _optional_llm_route(query)
            if llm_res is not None:
                return _finalize(llm_res, t0)
        return _finalize(
            {
                "clip_id": "FALLBACK_01",
                "category": "fallback",
                "confidence": confidence,
                "reason": (
                    f"Low confidence ({confidence:.2f}, raw={top_score:.2f}); "
                    "please add tool name or specific error details."
                ),
                "fallback": True,
            },
            t0,
        )

    clip = CATALOG[top_id]
    preview = ", ".join(top_hits[:3])
    return _finalize(
        {
            "clip_id": top_id,
            "category": clip["category"],
            "confidence": confidence,
            "reason": f"Matched {clip['category']} clip {top_id} via: {preview}.",
            "fallback": False,
        },
        t0,
    )


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
