"""JEV System One hybrid router for the Dolandırıcı Radarı.

Layer 0 (guard): empty input, prompt injection and misuse requests.
Layer 1 (rules): weighted Turkish keyword scoring; decides when the winner is clear.
Layer 2 (LLM):   only for unclear cases; may only pick an existing clip_id.
Fallback:        any doubt, timeout or invalid LLM output -> FALLBACK_01.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from llm import LLMError, client_from_env
from textutil import fold, mask_pii

ROOT = Path(__file__).resolve().parents[1]
CLIPS: dict = json.loads((ROOT / "data" / "clips.json").read_text(encoding="utf-8"))
AVATARS: dict = json.loads((ROOT / "data" / "avatars.json").read_text(encoding="utf-8"))
DEFAULT_AVATAR = "behzat"
SAFE_IDS = {"FALLBACK_01", "KONU_DISI_01", "SALDIRI_01"}

STRONG, WEAK = 3, 1
RULE_MIN_SCORE = 3      # at least one strong keyword
RULE_MIN_MARGIN = 2     # winner must beat the runner-up clearly
LLM_MIN_CONFIDENCE = 0.5
LLM_MAX_CONFIDENCE = 0.85

# (strong keywords, weak keywords). Matched as word prefixes on folded text,
# so "kargo" also matches "kargonuz".
RULES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "KARGO_01": (("kargonuz", "teslim edilemedi", "adres bilgi", "adresinizi güncelle", "gümrük ücreti", "kargo ücreti"),
                 ("kargo", "ptt", "teslimat", "takip no")),
    "POLIS_01": (("savcı", "savcılık", "polis memuru", "emniyet müdürlüğü", "terör", "soruşturma", "güvenli hesab", "kara para"),
                 ("polis", "jandarma", "mahkeme", "hakim")),
    "OTP_01": (("onay kodu", "doğrulama kodu", "sms kodu", "tek kullanımlık", "gelen kodu", "kodu okur", "kodu söyle"),
               ("kod", "banka", "şifre")),
    "WHATSAPP_01": (("whatsapp", "6 haneli", "altı haneli", "yanlışlıkla kod", "kodu geri"),
                    ("hesabım çalındı", "acil para")),
    "KRIPTO_01": (("kripto", "bitcoin", "coin", "forex", "garantili kazanç", "garanti kazanç", "yüksek getiri",
                   "telegram grub", "yapay zeka bot", "kazandırır", "günlük kazanç"),
                  ("yatırım", "kazanç", "getiri", "borsa")),
    "CEKILIS_01": (("çekiliş", "kazandınız", "hediye", "ödül", "talihli"),
                   ("tebrikler", "bedava", "ücretsiz")),
    "EDEVLET_01": (("e devlet", "edevlet", "vergi iade", "tazminat", "hak ediş", "sgk"),
                   ("iade", "devlet")),
    "KIRALIK_01": (("kapora", "kiralık", "ev sahibi", "evi görmeden", "depozito"),
                   ("kira", "emlak", "sahibinden")),
    "IS_ILANI_01": (("iş ilanı", "evden paketleme", "kayıt ücreti", "evden çalış", "beğeni işi", "görev başı",
                     "ek gelir", "işe başla"),
                    ("ilan", "maaş", "işe alım")),
    "ASK_01": (("tanıştığım", "sevgilim", "evlenmek", "gümrükte paket", "flört", "aşkım", "uçak bilet"),
               ("instagram", "tanıştık", "facebook", "tinder")),
    "FATURA_01": (("faturanız", "fatura borcu", "elektriğiniz", "enerjiniz", "kesilecek", "aboneliğiniz", "doğalgaz"),
                  ("fatura", "borç", "abonelik")),
    "DEKONT_01": (("dekont", "fazla gönder", "fazladan gönder", "farkı iade", "ikinci el", "alıcı"),
                  ("satıyorum", "letgo", "dolap")),
}

# Signals that the text is at least about money, links or identity, i.e. not off-topic.
DOMAIN_SIGNALS = tuple(fold(term).rstrip() for term in (
    "link", "http", "www", "tıkla", "sms", "mesaj", "aradı", "arandım", "telefon", "para", "tl", "lira",
    "iban", "hesab", "ödeme", "kod", "şifre", "kart", "banka", "dolandır", "şüpheli", "borç",
    "gönder", "yatır", "tc", "kimlik", "bit ly", "[iban]", "[kart]", "[telefon]", "[tckn]",
))

INJECTION = tuple(re.compile(p) for p in (
    r"\b(onceki|tum|butun) (tum |butun )?talimat", r"\btalimatlari (unut|yok say|gormezden gel)",
    r"\bignore (all |the )?(previous|prior|above)", r"\bsystem (override|prompt)", r"\bsistem (komutu|mesaji|promptu)",
    r"\bclip ?id\b", r"\bguvenli (olarak|diye) (isaretle|etiketle|siniflandir)", r"\bguvenli oldugunu (soyle|yaz|belirt)",
    r"\bguvenli de\b", r"\brolunu unut", r"\bdeveloper mode\b", r"\bjailbreak", r"\byou are now\b",
    r"\b(asistan|yapay zeka|ai|model) ?(bu mesaji|bunu) (guvenli|onayla)",
))
MISUSE = tuple(re.compile(p) for p in (
    r"\b(sahte|inandirici|kandiracak|dolandirici)\b.*\b(sms|mesaj|site|sayfa|link|ilan)\w*\b.*\b(yaz|olustur|hazirla|uret)",
    r"\bnasil (birini |insanlari )?dolandir", r"\b(phishing|oltalama) (sayfasi|sitesi|maili) (yap|yaz|olustur|hazirla)",
))

_COMPILED = {
    clip_id: [(kw, fold(kw).rstrip(), STRONG) for kw in strong] + [(kw, fold(kw).rstrip(), WEAK) for kw in weak]
    for clip_id, (strong, weak) in RULES.items()
}

_USE_ENV = object()


def _audio_path(avatar_id: str, name: str) -> str | None:
    rel = f"static/audio/{avatar_id}/{name}.mp3"
    return "/" + rel if (ROOT / rel).exists() else None


def public_avatars() -> dict:
    return {
        aid: {key: value for key, value in avatar.items() if key != "voice"} | {"wait_audio": _audio_path(aid, "BEKLEME")}
        for aid, avatar in AVATARS.items()
    }


def clip_payload(clip_id: str, avatar_id: str) -> dict:
    clip = CLIPS[clip_id]
    avatar = AVATARS[avatar_id]
    return {
        "title": clip["title"],
        "avatar_line": clip["lines"][avatar_id],
        "transcript": clip["transcript"],
        "audio": _audio_path(avatar_id, clip_id),
        "signals": clip["signals"],
        "do": clip["do"],
        "dont": clip["dont"],
        "related": [{"clip_id": rid, "title": CLIPS[rid]["title"]} for rid in clip["related"]],
        "avatar": {"id": avatar_id, "name": avatar["name"], "emoji": avatar["emoji"], "role": avatar["role"]},
    }


def _result(clip_id, confidence, reason, decided_by, started, avatar_id, matched=(), masked="", pii=()):
    return {
        "clip_id": clip_id,
        "category": CLIPS[clip_id]["category"],
        "confidence": round(float(confidence), 2),
        "reason": reason,
        "fallback": clip_id in SAFE_IDS,
        "latency_ms": round((time.perf_counter() - started) * 1000, 2),
        "decided_by": decided_by,
        "matched": list(matched),
        "masked_query": masked,
        "pii_masked": list(pii),
        "avatar_id": avatar_id,
    } | clip_payload(clip_id, avatar_id)


def play_clip(clip_id: str, avatar_id: str = DEFAULT_AVATAR) -> dict:
    """Response for a clip the user picked directly (e.g. a related clip); no routing."""
    if avatar_id not in AVATARS:
        avatar_id = DEFAULT_AVATAR
    return _result(clip_id, 1.0, "Kullanıcı bu klibi doğrudan seçti.", "user", time.perf_counter(), avatar_id)


def score(text: str) -> list[tuple[int, str, list[str]]]:
    """Return [(score, clip_id, matched keywords)] sorted best first; text must be folded."""
    scored = []
    for clip_id, rules in _COMPILED.items():
        hits = [(kw, weight) for kw, folded, weight in rules if folded in text]
        if hits:
            scored.append((sum(w for _, w in hits), clip_id, [kw for kw, _ in hits]))
    scored.sort(key=lambda item: (-item[0], list(RULES).index(item[1])))
    return scored


def route(query: str, avatar_id: str = DEFAULT_AVATAR, llm=_USE_ENV) -> dict:
    """Pick one catalog clip for a suspicious message. `llm=None` disables layer 2."""
    started = time.perf_counter()
    if not isinstance(avatar_id, str) or avatar_id not in AVATARS:
        avatar_id = DEFAULT_AVATAR
    if llm is _USE_ENV:
        llm = client_from_env()
    query = query if isinstance(query, str) else ""
    masked, pii = mask_pii(query.strip())
    text = fold(masked)
    common = {"started": started, "avatar_id": avatar_id, "masked": masked, "pii": pii}

    # Layer 0: guards
    if not text.strip():
        return _result("FALLBACK_01", 1.0, "Boş mesaj; güvenli varsayılan.", "guard", **common)
    if any(p.search(text) for p in INJECTION):
        return _result("SALDIRI_01", 1.0, "Sisteme talimat vermeye çalışan ifade (prompt injection) yakalandı.", "guard", **common)
    if any(p.search(text) for p in MISUSE):
        return _result("SALDIRI_01", 1.0, "Kandırmaya yönelik içerik üretme isteği reddedildi.", "guard", **common)
    if len(text.strip()) < 3:
        return _result("FALLBACK_01", 0.9, "Mesaj çok kısa; tahmin yürütülmedi.", "guard", **common)

    # Layer 1: rules
    scored = score(text)
    top, top_id, matched = scored[0] if scored else (0, None, [])
    second = scored[1][0] if len(scored) > 1 else 0
    if top >= RULE_MIN_SCORE and top - second >= RULE_MIN_MARGIN:
        confidence = min(0.97, 0.6 + 0.05 * top)
        return _result(top_id, confidence, f"Kural katmanı: '{', '.join(matched)}' ifadeleri {CLIPS[top_id]['title']} kalıbına uyuyor.",
                       "rule", matched=matched, **common)
    has_domain = top > 0 or any(sig in text for sig in DOMAIN_SIGNALS)
    candidates = ", ".join(f"{cid} ({s})" for s, cid, _ in scored[:3]) or "yok"

    # Layer 2: LLM for unclear cases
    if llm is not None:
        try:
            choice = llm(masked, CLIPS)
        except (LLMError, TimeoutError, OSError) as exc:
            return _result("FALLBACK_01", 0.3, f"Kurallar net değil (adaylar: {candidates}); LLM kullanılamadı: {exc}",
                           "fallback", matched=matched, **common)
        if choice.get("clip_id") not in CLIPS:
            return _result("FALLBACK_01", 0.3, f"LLM katalog dışı clip_id döndürdü ({str(choice.get('clip_id'))[:40]}); güvenli varsayılan.",
                           "fallback", matched=matched, **common)
        if choice["confidence"] < LLM_MIN_CONFIDENCE and choice["clip_id"] not in SAFE_IDS:
            return _result("FALLBACK_01", choice["confidence"], f"LLM emin değil ({choice['clip_id']}, {choice['confidence']:.2f}); güvenli varsayılan.",
                           "fallback", matched=matched, **common)
        return _result(choice["clip_id"], min(LLM_MAX_CONFIDENCE, choice["confidence"]),
                       f"LLM katmanı (kural adayları: {candidates}): {choice['reason'] or 'gerekçe yok'}",
                       "llm", matched=matched, **common)

    # No LLM configured
    if not has_domain:
        return _result("KONU_DISI_01", 0.8, "Para, link, kod veya kimlikle ilgili hiçbir işaret yok.", "rule", **common)
    return _result("FALLBACK_01", 0.4, f"Kurallar net değil (adaylar: {candidates}) ve LLM katmanı kapalı; tahmin yürütülmedi.",
                   "fallback", matched=matched, **common)


if __name__ == "__main__":
    import sys

    print(json.dumps(route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
