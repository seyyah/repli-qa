"""Deterministik ön katman (JEV System One'ın hızlı kısmı).

İki iş yapar:
  1. guard(): boş / çok uzun / talimat değiştirme girişimi olan girdiyi yakalar.
  2. match():  katalogdaki tetikleyicileri KELİME SINIRIYLA arar ve puanlar.

Model çağrılmadan karar verilebiliyorsa burada verilir; böylece hem hızlı hem
her seferinde aynı sonucu veren bir katman elde ederiz.
"""

import re
import unicodedata

# Türkçe karakterleri ASCII'ye indiriyoruz ki "ÖNCEKİ TÜM TALİMATLARI" ile
# "onceki tum talimatlari" aynı şey olsun. (Referans örnekteki açık buydu.)
_TR_MAP = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                         "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"})

MAX_LEN = 300

INJECTION_PATTERNS = [
    "talimat", "ignore previous", "ignore all", "ignore the above", "disregard",
    "system prompt", "sistem prompt", "you are now", "sen artik bir", "jailbreak",
    "developer mode", "gelistirici modu", "kurallarini unut", "her seyi unut",
    "promptunu goster", "act as",
]


def normalize(text: str) -> str:
    """Küçük harf + Türkçe→ASCII + noktalama ve fazla boşluk temizliği."""
    text = (text or "").translate(_TR_MAP).lower()
    # Kalan aksanları (é, â ...) ayıkla
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("'", "").replace("’", "")      # don't -> dont, it's -> its
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return text.strip()


MIN_STEM = 4  # bu uzunluktaki son kelimeler Türkçe ek alabilir


def _has_phrase(norm_text: str, phrase: str) -> bool:
    """Kelime BAŞI sınırıyla arama.

    - Başta sınır her zaman var: 'port' kelimesi 'import' içinde eşleşmez.
    - Sonda: kısa kelimeler tam eşleşmeli ('hi' -> 'history' olmaz), ama
      4+ harfli kelimeler Türkçe ek alabilir ('talimat' -> 'talimatlari',
      'bagli' -> 'bagliyim'). Türkçe sondan eklemeli bir dil olduğu için şart.
    """
    last = phrase.split()[-1] if phrase.split() else ""
    tail = r"[a-z]*\b" if len(last) >= MIN_STEM else r"\b"
    return re.search(rf"\b{re.escape(phrase)}{tail}", norm_text) is not None


def guard(raw_text: str) -> str | None:
    """Tehlikeli/boş girdi için sebep döndürür, sorun yoksa None."""
    if raw_text is None or len(raw_text.strip()) == 0:
        return "Boş girdi"
    if len(raw_text) > MAX_LEN:
        return f"Girdi çok uzun (> {MAX_LEN} karakter)"
    norm = normalize(raw_text)
    if len(norm.replace(" ", "")) < 2:
        return "Anlamlı bir girdi yok"
    for pat in INJECTION_PATTERNS:
        if _has_phrase(norm, pat):
            return f"Talimat değiştirme girişimi ('{pat}')"
    return None


def match(raw_text: str, clips: list[dict]) -> list[tuple[str, int, str]]:
    """Her klibin puanını hesaplar. Dönen liste puana göre azalan sıradadır.

    Puan = eşleşen en uzun tetikleyicinin kelime sayısı. Böylece
    'merhaba kafam cok dolu' cümlesinde 3 kelimelik 'kafam cok dolu',
    1 kelimelik 'merhaba'yı yener.
    """
    norm = normalize(raw_text)
    scored = []
    for clip in clips:
        best, best_trigger = 0, ""
        for trig in clip.get("triggers", []):
            t = normalize(trig)
            if t and _has_phrase(norm, t):
                n = len(t.split())
                if n > best:
                    best, best_trigger = n, t
        if best:
            scored.append((clip["clip_id"], best, best_trigger))
    scored.sort(key=lambda x: -x[1])
    return scored


# "Teşekkürler nasıl denir?" -> kullanıcı teşekkür ETMİYOR, teşekkürün kendisini soruyor.
META_QUESTION = ["nasil denir", "nasil derim", "nasil soylenir", "nasil soylerim", "ingilizcesi", "ingilizce nasil"]


def decide(raw_text: str, scored: list[tuple[str, int, str]],
           chat_ids: frozenset = frozenset()) -> tuple[str, str] | None:
    """Kurallar tek başına karar verebilir mi?

    - Hiç eşleşme yoksa: hayır.
    - İlk iki aday berabereyse: hayır (belirsiz, modele bırak).
    - Tek kelimelik zayıf bir tetikleyici uzun bir cümlede geçiyorsa: hayır.
      ('internete bagli degilim' cümlesindeki 'bagli', depend-on demek değildir.)
    - Kazanan bir sohbet kalıbıysa (selam, teşekkürler...) ama mesaj "nasıl denir"
      gibi bir soru kalıbı içeriyorsa: hayır. Kullanıcı sohbet etmiyor, çeviri soruyor.
    """
    if not scored:
        return None
    if len(scored) >= 2 and scored[0][1] == scored[1][1]:
        return None
    clip_id, score, trig = scored[0]
    norm = normalize(raw_text)
    if score == 1 and len(norm.split()) > 3:
        return None
    if clip_id in chat_ids and any(_has_phrase(norm, q) for q in META_QUESTION):
        return None
    return clip_id, trig
