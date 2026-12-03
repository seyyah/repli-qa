"""Turkish-aware text normalization and personal-data masking."""

from __future__ import annotations

import re

_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")

# Order matters: IBAN before card/TC so its digits are not split into other tokens.
_MASKS = (
    ("[IBAN]", re.compile(r"\bTR(?:\s?\d){24}\b", re.IGNORECASE)),
    ("[KART]", re.compile(r"\b\d{4}(?:[ -]?\d{4}){3}\b")),
    ("[TELEFON]", re.compile(r"(?<!\d)(?:\+90[\s-]?|0)?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)")),
    ("[TCKN]", re.compile(r"\b[1-9]\d{10}\b")),
    ("[EPOSTA]", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
)
_CODE = re.compile(r"(\b(?:kod|kodu|kodum|şifre|sifre|parola)\w*\s*[:=]?\s*)\d{4,8}\b", re.IGNORECASE)


def fold(text: str) -> str:
    """Lowercase with Turkish rules, strip diacritics and punctuation, collapse spaces."""
    text = (text or "").replace("İ", "i").replace("I", "ı").lower()
    text = text.translate(_FOLD)
    text = re.sub(r"[^a-z0-9%]+", " ", text)
    return " " + " ".join(text.split()) + " "


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Replace IBAN, card, phone, national ID, e-mail and one-time codes with tokens."""
    found: list[str] = []
    for token, pattern in _MASKS:
        text, count = pattern.subn(token, text)
        if count:
            found.append(token)
    text, count = _CODE.subn(r"\1[KOD]", text)
    if count:
        found.append("[KOD]")
    return text, found
