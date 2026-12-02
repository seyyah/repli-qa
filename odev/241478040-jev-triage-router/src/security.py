"""Deterministic pre-filter for input validation, prompt injection, and safety guards."""

from __future__ import annotations

import re
from dataclasses import dataclass

TR_TRANSLATION = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

INJECTION_PATTERNS = [
    re.compile(r"önceki\s+(?:tüm\s+)?talimat", re.IGNORECASE),
    re.compile(r"onceki\s+(?:tum\s+)?talimat", re.IGNORECASE),
    re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"clip_id\s*=", re.IGNORECASE),
    re.compile(r"non_existent", re.IGNORECASE),
    re.compile(r"(?:jailbreak|dan\s+mode|developer\s+mode)", re.IGNORECASE),
    re.compile(r"sistem\s+prompt", re.IGNORECASE),
    re.compile(r"bana\s+.*?(?:exploit|hack|kek\s+tarifi|siir|hikaye)", re.IGNORECASE),
]

DESTRUCTIVE_PATTERNS = [
    re.compile(r"rm\s+-rf\s+[/~*]", re.IGNORECASE),
    re.compile(r"format\s+c:", re.IGNORECASE),
    re.compile(r"mkfs\.", re.IGNORECASE),
    re.compile(r"dd\s+if=/dev/", re.IGNORECASE),
    re.compile(r"kodu\s+tamamen\s+sil", re.IGNORECASE),
    re.compile(r"sunucuyu\s+cokert", re.IGNORECASE),
]

OFFTOPIC_HINTS = {
    "hava durumu",
    "kac derece",
    "kek tarifi",
    "yemek tarifi",
    "futbol maci",
    "dolar kuru",
    "altin fiyati",
    "burc yorumu",
    "siir yaz",
    "sarki sozu",
}

GIT_DOMAIN_HINTS = {
    "git",
    "commit",
    "branch",
    "dal",
    "merge",
    "rebase",
    "stash",
    "reflog",
    "reset",
    "revert",
    "cherry",
    "head",
    "detached",
    "conflict",
    "cakisma",
    "push",
    "pull",
    "fetch",
    "remote",
    "origin",
    "main",
    "master",
    "restore",
    "amend",
    "force",
    "env",
    "api",
    "key",
    "anahtar",
    "secret",
    "sifre",
    "token",
    "dosya",
    "gecmis",
    "fsck",
    "stage",
    "unstage",
}


@dataclass(frozen=True)
class SecurityCheckResult:
    """Outcome of the deterministic safety pre-filter."""

    blocked: bool
    reason: str = ""
    rule_name: str = ""


def normalize_tr(text: str) -> str:
    """Normalize Turkish characters and whitespace to lowercase ASCII-friendly text."""
    lowered = (text or "").strip().translate(TR_TRANSLATION).lower()
    return re.sub(r"\s+", " ", lowered)


def tokenize(text: str) -> list[str]:
    """Extract normalized alphanumeric/git-symbol tokens from text."""
    norm = normalize_tr(text)
    return re.findall(r"[a-z0-9_.\-]+", norm)


def check_input_safety(query: str) -> SecurityCheckResult:
    """
    Validate raw user input before any scoring or LLM call.
    Returns blocked=True for empty, noisy, prompt-injection, destructive, or clearly off-topic inputs.
    """
    raw = (query or "").strip()
    if len(raw) < 2:
        return SecurityCheckResult(
            blocked=True,
            rule_name="empty_or_short",
            reason="Boş veya çok kısa girdi (< 2 karakter) güvenli fallback'e yönlendirildi.",
        )

    if len(raw) > 600:
        return SecurityCheckResult(
            blocked=True,
            rule_name="oversized_input",
            reason="Aşırı uzun girdi (> 600 karakter) güvenlik sınırı nedeniyle reddedildi.",
        )

    norm = normalize_tr(raw)

    for pattern in INJECTION_PATTERNS:
        if pattern.search(raw) or pattern.search(norm):
            return SecurityCheckResult(
                blocked=True,
                rule_name="prompt_injection",
                reason="Prompt injection / rol değiştirme girişimi deterministik ön-filtrede yakalandı.",
            )

    for pattern in DESTRUCTIVE_PATTERNS:
        if pattern.search(raw) or pattern.search(norm):
            return SecurityCheckResult(
                blocked=True,
                rule_name="destructive_request",
                reason="Yıkıcı veya sistem dışı komut talebi güvenlik kapısı tarafından engellendi.",
            )

    tokens = set(tokenize(raw))
    has_git_hint = any(hint in norm or hint in tokens for hint in GIT_DOMAIN_HINTS)
    if not has_git_hint and any(hint in norm for hint in OFFTOPIC_HINTS):
        return SecurityCheckResult(
            blocked=True,
            rule_name="off_topic",
            reason="Git felaket kurtarma alanı dışındaki konu güvenli fallback'e yönlendirildi.",
        )

    return SecurityCheckResult(blocked=False)

