"""Türkçe metin normalizasyonu ve kalıp eşleme (yönlendirici ve plan kartı ortak kullanır)."""

from __future__ import annotations

import re

_FOLD = str.maketrans({
    "İ": "i", "I": "ı", "ı": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
    "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c", "â": "a", "î": "i", "û": "u",
})


def normalize(text: str | None) -> str:
    """'LED'İM HİÇ YANMIYOR 😭' -> 'led im hic yanmiyor'.

    str.lower() 'İ' harfini 'i̇' (i + birleşik nokta) yapar ve eşleşmeyi bozar; bu yüzden
    Türkçe büyük harfler lower()'dan ÖNCE elle katlanır. Emoji ve noktalama boşluğa çevrilir.
    """
    t = (text or "").translate(_FOLD).lower().translate(_FOLD)
    t = re.sub(r"[^a-z0-9_ ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


_cache: dict[str, re.Pattern] = {}


def has(norm: str, pattern: str) -> bool:
    """Kalıp eşleme. 'a+b' -> tüm parçalar geçmeli; her parça kelime başından önek olarak aranır.

    Örn. 'baslayam' -> 'baslayamiyorum' ile eşleşir ama 'yenidenbaslayam' ile eşleşmez.
    """
    for part in pattern.split("+"):
        part = part.strip()
        rx = _cache.get(part)
        if rx is None:
            rx = _cache[part] = re.compile(r"(?<![a-z0-9])" + re.escape(part))
        if not rx.search(norm):
            return False
    return True


def first_hit(norm: str, patterns: list[str]) -> str | None:
    return next((p for p in patterns if has(norm, p)), None)


def surface(raw: str, norm: str, pattern: str) -> str:
    """Eşleşen kalıbın kullanıcının yazdığı haldeki karşılığı ("Neden seçildi?" paneli için).

    'gun kaldi' kalıbı + "3 gün kaldı…" → "gün kaldı". Katlama harf değiştirir ama kelime sayısını korur;
    hizalama bozulursa (nadir Unicode harfleri) güvenli tarafta kalıp kendisi döner.
    """
    low = (raw or "").replace("İ", "i").replace("I", "ı").lower()
    disp = re.sub(r"[^\w]+", " ", low).split()
    toks = norm.split()
    if len(disp) != len(toks):
        return pattern
    words = []
    for part in pattern.split("+"):
        part = part.strip()
        k = part.count(" ") + 1
        for i in range(len(toks) - k + 1):
            if " ".join(toks[i:i + k]).startswith(part):
                words.append(" ".join(disp[i:i + k]))
                break
        else:
            words.append(part)
    return " + ".join(words)
