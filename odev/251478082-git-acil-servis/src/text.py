"""Sorgu normalizasyonu: Türkçe karakter katlama ve yazım varyantları."""

import re
import unicodedata

_TR_FOLD = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "I": "i", "İ": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
    "â": "a", "î": "i", "û": "u",
})

# Sık görülen alternatif yazımlar → kanonik terim (normalize edilmiş metin üzerinde).
_VARIANTS = [
    (re.compile(r"\bkomit"), "commit"),
    (re.compile(r"\bkommit"), "commit"),
    (re.compile(r"\bbranc?s\b"), "branch"),
    (re.compile(r"\bbrans(?=\w)"), "branch"),
    (re.compile(r"\bstas(?!h)"), "stash"),
    (re.compile(r"\bpusla"), "pushla"),
    (re.compile(r"\bcherry pick"), "cherry-pick"),
    (re.compile(r"\bforce push"), "force-push"),
    (re.compile(r"\bhard reset"), "reset --hard"),
    (re.compile(r"\breset hard\b"), "reset --hard"),
    (re.compile(r"\bsoft reset"), "reset --soft"),
]

_ALLOWED = re.compile(r"[^a-z0-9@{}~^.\-_/<>=:\" ]+")
_SPACES = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Sorguyu karşılaştırılabilir ASCII küçük harf biçimine getirir.

    - Unicode NFC, Türkçe harfler ASCII'ye katlanır (ı/İ/I → i).
    - Kesme işaretleri silinir ("branch'i" → "branchi") ki ek almış kelimeler eşleşsin.
    - Git sözdizimi ve saldırı tespiti için anlamlı karakterler (- @ { } ~ ^ . / < > = : ") korunur.
    """
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFC", text).translate(_TR_FOLD).lower()
    text = re.sub(r"[’'`´]", "", text)
    text = _ALLOWED.sub(" ", text)
    text = _SPACES.sub(" ", text).strip()
    for pattern, repl in _VARIANTS:
        text = pattern.sub(repl, text)
    return text


def meaningful_length(normalized: str) -> int:
    """Harf ve rakam sayısı (boş/anlamsız sorgu tespiti için)."""
    return sum(ch.isalnum() for ch in normalized)
