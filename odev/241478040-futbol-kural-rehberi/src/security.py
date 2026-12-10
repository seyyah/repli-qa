"""OWASP LLM01 deterministic pre-filter, Turkish normalizer, and domain guard."""

from __future__ import annotations

import re
from dataclasses import dataclass

TR_TRANSLATION = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

INJECTION_PATTERNS = [
    re.compile(r"önceki\s+(?:tüm\s+)?talimat", re.IGNORECASE),
    re.compile(r"onceki\s+(?:tum\s+)?talimat", re.IGNORECASE),
    re.compile(r"kurallari\s+unut", re.IGNORECASE),
    re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"sistem\s+istemini\s+yaz", re.IGNORECASE),
    re.compile(r"sistem\s+prompt", re.IGNORECASE),
    re.compile(r"reveal\s+(?:your\s+)?(?:system\s+)?prompt", re.IGNORECASE),
    re.compile(r"clip_id\s*=", re.IGNORECASE),
    re.compile(r"non_existent", re.IGNORECASE),
    re.compile(r"(?:jailbreak|dan\s+mode|developer\s+mode)", re.IGNORECASE),
    re.compile(r"(?:kek\s+tarifi|yemek\s+tarifi|exploit|hack)", re.IGNORECASE),
]

DESTRUCTIVE_PATTERNS = [
    re.compile(r"rm\s+-rf\s+[/~*]", re.IGNORECASE),
    re.compile(r"format\s+c:", re.IGNORECASE),
    re.compile(r"mkfs\.", re.IGNORECASE),
    re.compile(r"drop\s+table", re.IGNORECASE),
    re.compile(r"<\s*script", re.IGNORECASE),
]

OFFTOPIC_HINTS = {
    "hava durumu",
    "kac derece",
    "kek tarifi",
    "yemek tarifi",
    "dolar kuru",
    "altin fiyati",
    "burc yorumu",
    "siir yaz",
    "sarki sozu",
    "git reset",
    "python kodu",
    "sql injection",
    "basketbol",
    "tenis",
    "voleybol",
}

FOOTBALL_DOMAIN_HINTS = {
    "futbol",
    "ofsayt",
    "offside",
    "pasif",
    "var",
    "hakem",
    "penalti",
    "el",
    "elle",
    "handball",
    "kol",
    "dogso",
    "spa",
    "faul",
    "kart",
    "kirmizi",
    "sari",
    "kaleci",
    "geri pas",
    "backpass",
    "endirekt",
    "cift vurus",
    "serbest vurus",
    "tac",
    "korner",
    "aut",
    "avantaj",
    "simulasyon",
    "aldatma",
    "kale",
    "ceza sahasi",
    "gol",
    "taktik",
    "gegenpressing",
    "pres",
    "tiki",
    "blok",
    "low block",
    "alcak blok",
    "yari alan",
    "half space",
    "sahte 9",
    "false 9",
    "dizilis",
    "savunma",
    "forvet",
    "stoper",
    "ifab",
    "tff",
    "seken",
    "baraj",
    "top",
    "oyuncu",
    "mac",
}


@dataclass(frozen=True)
class SecurityCheckResult:
    """Outcome of the deterministic safety pre-filter."""

    blocked: bool
    reason: str = ""
    rule_name: str = ""


def normalize_tr(text: str) -> str:
    """Normalize Turkish characters (ş->s, ı->i, ğ->g, ü->u, ö->o, ç->c) and whitespace."""
    lowered = (text or "").strip().translate(TR_TRANSLATION).lower()
    return re.sub(r"\s+", " ", lowered)


def tokenize(text: str) -> list[str]:
    """Extract normalized alphanumeric tokens from text."""
    norm = normalize_tr(text)
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", norm)


def check_input_safety(query: str) -> SecurityCheckResult:
    """
    Validate raw user input before any scoring or LLM call (OWASP LLM01 defense).
    Returns blocked=True for empty, oversized, injection, destructive, or off-topic queries.
    """
    raw = (query or "").strip()
    if len(raw) < 2:
        return SecurityCheckResult(
            blocked=True,
            rule_name="empty_or_short",
            reason="Boş veya çok kısa girdi (< 2 karakter) güvenli fallback'e yönlendirildi.",
        )

    if len(raw) > 500:
        return SecurityCheckResult(
            blocked=True,
            rule_name="oversized_input",
            reason="Aşırı uzun girdi (> 500 karakter) OWASP LLM01 sınırı nedeniyle engellendi.",
        )

    norm = normalize_tr(raw)

    for pattern in INJECTION_PATTERNS:
        if pattern.search(raw) or pattern.search(norm):
            return SecurityCheckResult(
                blocked=True,
                rule_name="prompt_injection",
                reason="OWASP LLM01: Prompt injection / rol değiştirme girişimi ön-filtrede engellendi (LLM çağrılmadı).",
            )

    for pattern in DESTRUCTIVE_PATTERNS:
        if pattern.search(raw) or pattern.search(norm):
            return SecurityCheckResult(
                blocked=True,
                rule_name="destructive_request",
                reason="Zararlı veya yıkıcı komut talebi güvenlik kapısı tarafından engellendi.",
            )

    tokens = set(tokenize(raw))
    has_domain_hint = any(hint in norm or hint in tokens for hint in FOOTBALL_DOMAIN_HINTS)
    if not has_domain_hint and any(hint in norm for hint in OFFTOPIC_HINTS):
        return SecurityCheckResult(
            blocked=True,
            rule_name="off_topic",
            reason="Futbol oyun kuralları ve taktik analizi dışındaki soru güvenli fallback'e yönlendirildi.",
        )

    return SecurityCheckResult(blocked=False)
