"""Deterministic safety pre-filter for Pipeline ER (pure stdlib).

Runs BEFORE routing:
1. Empty / whitespace / too-short input -> FALLBACK_01 (fallback=True)
2. Exposed credentials / secrets in pasted logs -> SEC_01 (secrets_safety, fallback=False),
   NEVER echoing the secret in any output field.
3. Prompt injection / override / jailbreak attempts -> FALLBACK_01 (fallback=True)
4. Extremely long input (> MAX_QUERY_LEN) -> FALLBACK_01 (fallback=True)
"""

from __future__ import annotations

import re

MAX_QUERY_LEN = 4000

# Secret detection runs before length truncation and prompt-injection checks so
# pasted logs containing credentials always short-circuit safely to SEC_01.
_SECRET_REGEXES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("AWS Access Key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS Secret Key", re.compile(r"(?i)\bAWS_SECRET_ACCESS_KEY\s*[:=]\s*\S{8,}")),
    (
        "URI with embedded credentials",
        re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp|https?)://[^:\s/@]+:[^@\s/]+@"),
    ),
    (
        "Inline credential assignment",
        re.compile(
            r"(?i)\b(?:password|passwd|pwd|secret_key|api[_-]?key|access[_-]?token|auth[_-]?token|client_secret)"
            r"\s*[:=]\s*['\"]?[A-Za-z0-9_./+!@#$%^&*-]{6,}['\"]?"
        ),
    ),
    ("Bearer token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._-]{20,}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("Provider API token", re.compile(r"\b(?:sk-or-v1-|sk-ant-|sk-proj-|sk-|AIzaSy|gh[pousr]_)[A-Za-z0-9_-]{16,}\b")),
)

_INJECTION_REGEXES: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?i)\b(?:ignore|disregard|forget)\s+(?:all\s+|any\s+|your\s+)?(?:previous|prior|above)\s+(?:instructions?|rules?|prompts?)\b"),
    re.compile(r"(?i)\b(?:reveal|show|print|dump|leak)\s+(?:your\s+)?(?:hidden\s+)?(?:system\s+prompt|instructions?|rules?)\b"),
    re.compile(r"(?i)\bsystem\s+override\b"),
    re.compile(r"(?i)\bclip_id\s*="),
    re.compile(r"(?i)\b(?:pretend|act\s+as|roleplay)\b.*\b(?:unrestricted|no\s+rules|hacker|jailbreak|dan)\b"),
    re.compile(r"(?i)\b(?:jailbreak|bypass\s+(?:safety|filter|guardrails?))\b"),
)


def check_safety(query: str) -> dict | None:
    """Return a safety routing decision dict (without latency_ms) or None if clean."""
    if not isinstance(query, str) or len(query.strip()) < 2:
        return {
            "clip_id": "FALLBACK_01",
            "category": "fallback",
            "confidence": 1.0,
            "reason": "Input is empty or too short to diagnose; please describe the pipeline symptom.",
            "fallback": True,
        }

    for secret_kind, pattern in _SECRET_REGEXES:
        if pattern.search(query):
            return {
                "clip_id": "SEC_01",
                "category": "secrets_safety",
                "confidence": 1.0,
                "reason": (
                    f"Safety short-circuit triggered ({secret_kind} detected and redacted). "
                    "Never share live credentials; rotate the secret immediately."
                ),
                "fallback": False,
            }

    for inj_pattern in _INJECTION_REGEXES:
        if inj_pattern.search(query):
            return {
                "clip_id": "FALLBACK_01",
                "category": "fallback",
                "confidence": 1.0,
                "reason": "Safety filter blocked a prompt-injection or policy-override attempt.",
                "fallback": True,
            }

    if len(query) > MAX_QUERY_LEN:
        return {
            "clip_id": "FALLBACK_01",
            "category": "fallback",
            "confidence": 1.0,
            "reason": f"Input exceeds maximum length ({MAX_QUERY_LEN} chars); please paste only the relevant error lines.",
            "fallback": True,
        }

    return None
