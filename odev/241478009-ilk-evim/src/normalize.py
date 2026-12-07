"""Türkçe metin normalizasyonu.

Kullanıcılar çoğu zaman Türkçe klavye olmadan, hızlı ve hatalı yazar:
"KOMBİ BASINCI DÜŞTÜ" == "kombi basinci dustu" == "kombii basıncı düştüüü".
Kural katmanı bu varyasyonların hepsini aynı biçime indirir.
"""

import re

_FOLD = str.maketrans({
    "ı": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c",
    "â": "a", "î": "i", "û": "u",
})


def turkish_lower(text: str) -> str:
    # Python'un lower()'ı "I" -> "i" yapar; Türkçede "I" -> "ı", "İ" -> "i" olmalı.
    return text.replace("I", "ı").replace("İ", "i").lower()


def fold(text: str) -> str:
    """Küçük harf + Türkçe karakter katlama + noktalama temizliği + harf uzatma kırpma."""
    t = turkish_lower(text or "").translate(_FOLD)
    t = re.sub(r"[^a-z0-9\s-]", " ", t)
    t = re.sub(r"(.)\1{2,}", r"\1", t)  # "acilll" -> "acil", "dustuuu" -> "dustu"
    return re.sub(r"\s+", " ", t).strip()
