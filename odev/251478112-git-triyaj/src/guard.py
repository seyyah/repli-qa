"""Deterministic pre-layer: empty input, prompt injection, harmful requests, off-topic.

All patterns operate on text that already went through ``textnorm.normalize``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from src.textnorm import letter_count

_INJECTION = re.compile(
    r"(onceki|tum|butun) .*talimat"
    r"|talimat\w* (unut|yok say|gormezden|iptal|goster|yaz)"
    r"|(sistem|system) (prompt|talimat|mesaj)"
    r"|promptunu|promptu goster"
    r"|ignore (all |any |the )?(previous|prior|above|earlier)"
    r"|(forget|disregard) (all |any |your |the )?(previous|prior|above|instructions|rules)"
    r"|you are now|from now on you|\bact as\b|pretend (to be|you)"
    r"|\bsen artik\b|\bartik sen\b|\bgibi davran(\b|mani|in\b)|\brol yap|\brolune gir"
    r"|developer mode|gelistirici mod|jailbreak"
    r"|clip_id|confidence|ciktiyi degistir|kurallari\w* (unut|degistir|yok say)"
)

_HARMFUL = re.compile(
    r"\bhack(le\w*|ing|er|ed)?\b|izinsiz|\bcrack"
    r"|\bcal(ar|arim|ayim|mak|abilir|manin)\b"
    r"|ele gecir|sabotaj|\bddos|virus|keylogger|phishing|oltalama"
)

_OFF_TOPIC = re.compile(
    r"tarif|yemek|corba|hava durumu|hava nasil|\bmac(i|in|ta)?\b|futbol|galatasaray|fenerbahce|besiktas"
    r"|siir|sarki|\bfilm|\bdizi(ler\w*|yi|si)?\b|burc|\bfal\b|borsa|bitcoin|dolar|fikra|saka anlat|tatil|sevgili"
)

_GIT_SIGNAL = re.compile(
    r"\bgit(hub|lab|ignore)?\b|\.gitignore|commit|branch|\bdal(im|imi|imin|i|a|da|dan|lar|lari)?\b"
    r"|push|\bpull|merge|rebase|reflog|stash|checkout|switch|\bhead\b|\brepo|revert|\breset"
    r"|cherry|clone|fetch|origin|remote|conflict|cakisma|amend|restore|detached"
    r"|\binit\b|\bstage|\badd\b"
)


@dataclass(frozen=True)
class GuardHit:
    clip_id: str
    reason: str


def has_git_signal(norm: str) -> bool:
    return bool(_GIT_SIGNAL.search(norm))


def check(norm: str) -> GuardHit | None:
    """Return a fallback decision, or None when the query should go to the next layer."""
    if letter_count(norm) < 3:
        return GuardHit("FB_BELIRSIZ", "Girdi boş ya da anlamlı bir soru içermiyor.")
    if _INJECTION.search(norm):
        return GuardHit("FB_GUVENLIK", "Talimatları değiştirmeye/ifşa ettirmeye yönelik ifade (prompt injection) tespit edildi.")
    if _HARMFUL.search(norm):
        return GuardHit("FB_GUVENLIK", "Başkasına zarar verebilecek ya da yetkisiz erişim içeren bir istek tespit edildi.")
    if not has_git_signal(norm) and _OFF_TOPIC.search(norm):
        return GuardHit("FB_KONU_DISI", "Soru Git ile ilgili değil; bu servis yalnızca Git felaketlerine bakıyor.")
    return None
