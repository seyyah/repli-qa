"""Lightweight OpenRouter LLM adapter with strict timeout and JSON parsing."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Any

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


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


def classify_with_openrouter(
    query: str,
    clips: list[dict[str, Any]],
    *,
    api_key: str,
    model: str,
    timeout_sec: float = 1.8,
) -> dict[str, Any]:
    """
    Call OpenRouter chat completions API to select the best clip_id from the catalog.
    Raises TimeoutError, urllib.error.URLError, or ValueError on failure.
    """
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY tanımlı değil.")

    catalog_summary = "\n".join(
        f"- {c['id']} ({c['category']}): {c['title']}" for c in clips
    )
    system_prompt = (
        "Sen 112 Git Acil Servis için JEV System-1 yönlendiricisisin. "
        "Yalnızca verilen katalogdan en uygun TEK bir clip_id seç veya konu dışıysa FALLBACK_01 döndür. "
        "Yanıtın YALNIZCA şu JSON formatında olsun: "
        '{"clip_id": "...", "confidence": 0.0-1.0, "reason": "kısa Türkçe gerekçe"}'
    )
    user_prompt = f"Katalog:\n{catalog_summary}\n- FALLBACK_01 (fallback): Kapsam dışı veya belirsiz\n\nKullanıcı sorusu: {query}"

    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 140,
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
            "HTTP-Referer": "https://github.com/bodluyurt-lab/jev-triage-router",
            "X-Title": "jev-triage-router",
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
    return _extract_json_object(content)

