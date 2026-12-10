"""Lightweight Gemini Flash / OpenRouter enum-constrained clip selector with cost tracking."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Any

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
GEMINI_URL_TMPL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

# Blended token price per 1M tokens (USD) for lightweight Flash / 7B class models
MODEL_PRICE_PER_1M_USD = {
    "gemini-2.0-flash": 0.15,
    "google/gemini-2.0-flash-001": 0.15,
    "qwen/qwen-2.5-7b-instruct": 0.12,
}


def estimate_cost_usd(tokens_used: int, model: str) -> float:
    """Estimate USD cost for a single lightweight LLM call."""
    rate = MODEL_PRICE_PER_1M_USD.get(model, 0.15)
    return round((max(0, int(tokens_used)) / 1_000_000.0) * rate, 6)


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Extract JSON object from plain or markdown-fenced LLM output."""
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    else:
        brace = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace:
            cleaned = brace.group(0)
    data = json.loads(cleaned)
    if not isinstance(data, dict):
        raise ValueError("LLM çıktısı JSON nesnesi değil.")
    return data


def _build_distilled_prompt(query: str, clips: list[dict[str, Any]]) -> tuple[str, str]:
    """Build compact prompt containing ONLY question + clip_id + title + tags."""
    catalog_lines = "\n".join(
        f"- {c['clip_id']} | {c['title']} | tags: {', '.join(c.get('tags', [])[:6])}"
        for c in clips
    )
    system_prompt = (
        "Sen Futbol Oyun Kuralları ve Taktik Analiz Rehberi için karar yönlendiricisisin (Decision, not Generate). "
        "Serbest cevap üretme; YALNIZCA verilen katalogdaki clip_id değerlerinden birini veya alan dışıysa FALLBACK_01 seç."
    )
    user_prompt = (
        f"Katalog:\n{catalog_lines}\n- FALLBACK_01 | Kapsam dışı / belirsiz\n\n"
        f"Soru: {query}"
    )
    return system_prompt, user_prompt


def classify_with_gemini(
    query: str,
    clips: list[dict[str, Any]],
    *,
    api_key: str,
    model: str = "gemini-2.0-flash",
    timeout_sec: float = 1.8,
) -> dict[str, Any]:
    """Call Gemini Flash with strict JSON Schema enum constraint over catalog clip_ids."""
    if not api_key:
        raise ValueError("GEMINI_API_KEY tanımlı değil.")

    enum_ids = [c["clip_id"] for c in clips] + ["FALLBACK_01"]
    system_prompt, user_prompt = _build_distilled_prompt(query, clips)

    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.0,
            "maxOutputTokens": 120,
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "clip_id": {"type": "STRING", "enum": enum_ids},
                    "confidence": {"type": "NUMBER"},
                    "reason": {"type": "STRING"},
                },
                "required": ["clip_id", "confidence", "reason"],
            },
        },
    }

    url = GEMINI_URL_TMPL.format(model=model, api_key=api_key)
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except TimeoutError as exc:
        raise TimeoutError(f"Gemini zaman aşımı ({timeout_sec}s)") from exc
    except urllib.error.URLError as exc:
        if isinstance(getattr(exc, "reason", None), TimeoutError):
            raise TimeoutError(f"Gemini ağ zaman aşımı ({timeout_sec}s)") from exc
        raise

    raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
    parsed = _extract_json_object(raw_text)
    usage = body.get("usageMetadata", {})
    tokens = int(usage.get("totalTokenCount", 0))
    parsed["tokens_used"] = tokens
    parsed["cost_usd"] = estimate_cost_usd(tokens, model)
    return parsed


def classify_with_openrouter(
    query: str,
    clips: list[dict[str, Any]],
    *,
    api_key: str,
    model: str = "qwen/qwen-2.5-7b-instruct",
    timeout_sec: float = 1.8,
) -> dict[str, Any]:
    """Call OpenRouter chat completions API with enum-constrained JSON output."""
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY tanımlı değil.")

    enum_ids = [c["clip_id"] for c in clips] + ["FALLBACK_01"]
    system_prompt, user_prompt = _build_distilled_prompt(query, clips)

    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 120,
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "clip_decision",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "clip_id": {"type": "string", "enum": enum_ids},
                        "confidence": {"type": "number"},
                        "reason": {"type": "string"},
                    },
                    "required": ["clip_id", "confidence", "reason"],
                    "additionalProperties": False,
                },
            },
        },
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    req = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/19ceng/repli-qa-v2",
            "X-Title": "futbol-kural-rehberi",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except TimeoutError as exc:
        raise TimeoutError(f"OpenRouter zaman aşımı ({timeout_sec}s)") from exc
    except urllib.error.URLError as exc:
        if isinstance(getattr(exc, "reason", None), TimeoutError):
            raise TimeoutError(f"OpenRouter ağ zaman aşımı ({timeout_sec}s)") from exc
        raise

    content = body["choices"][0]["message"]["content"]
    parsed = _extract_json_object(content)
    usage = body.get("usage", {})
    tokens = int(usage.get("total_tokens", 0))
    parsed["tokens_used"] = tokens
    parsed["cost_usd"] = estimate_cost_usd(tokens, model)
    return parsed
