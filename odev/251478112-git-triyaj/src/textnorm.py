"""Text normalisation shared by the guard, keyword scorer and catalog keywords."""

from __future__ import annotations

import re
import unicodedata

_FOLD = str.maketrans({
    "ı": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c",
    "â": "a", "î": "i", "û": "u",
})
_APOSTROPHES = re.compile(r"['’‘`´]")
# Keep characters that carry meaning inside git commands: - . ~ @ { } _
_PUNCT = re.compile(r"[^\w\s\-.~@{}]", re.UNICODE)
_SPACES = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lower-case with Turkish rules, fold diacritics to ASCII, drop apostrophes,
    turn other punctuation into spaces and collapse whitespace."""
    text = unicodedata.normalize("NFC", text or "")
    text = text.replace("İ", "i").replace("I", "ı").lower()
    text = text.translate(_FOLD)
    text = _APOSTROPHES.sub("", text)
    text = _PUNCT.sub(" ", text)
    return _SPACES.sub(" ", text).strip()


def letter_count(norm: str) -> int:
    return sum(ch.isalpha() for ch in norm)
