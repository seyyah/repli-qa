"""Deterministik ön katman kuralları (normalize edilmiş ASCII metin üzerinde çalışır).

Her klibin ağırlıklı regex desenleri vardır; sorguda eşleşen desenlerin
ağırlıkları toplanarak klip skoru elde edilir. Güvenlik desenleri skorlamadan
ÖNCE çalışır ve eşleşirse sorgu LLM'e hiç gönderilmez.
"""

from __future__ import annotations

import re


def both(a: str, b: str) -> str:
    """a ve b kalıplarının herhangi bir sırada birlikte geçtiği metni yakalar."""
    return rf"(?:{a}).*(?:{b})|(?:{b}).*(?:{a})"


# ---------------------------------------------------------------- ortak parçalar
LOST = (r"kayb|kayip|kaybol|gitti|gitmis|uc(?:tu|mus|du)|silin|sildim|yok ol|"
        r"gorunmuyor|gozukmuyor|goremiyorum|bulamiyorum|ortada yok|nereye gitti")
RECOVER = r"kurtar|geri getir|geri gel|geri dondur|geri yukle|restore|recover"
UNDO = r"geri al|iptal|vazgec|\bundo|eski haline"
COMMIT = r"\bcommit"
BRANCH = r"\bbranch|\bdal(?:\b|i|a|da|dan|lar|im|in)"
SECRET = (r"api ?key|apikey|api anahtar|\banahtar|\btoken|\bsifre|parola|password|"
          r"\bsecret|gizli (?:bilgi|anahtar)|\.env\b|credential|kimlik bilgi|ssh key|"
          r"private key|erisim anahtar")
HARD_RESET = r"reset --hard|--hard\b"

# ---------------------------------------------------------------- klip kuralları
CLIP_RULES: dict[str, list[tuple[str, float]]] = {
    "git-reflog-recovery": [
        (r"\breflog", 3.0),
        (both(COMMIT, LOST), 3.5),
        (both(COMMIT, RECOVER), 3.0),
        (HARD_RESET, 1.5),
        (both(rf"{HARD_RESET}|\breset", f"{LOST}|{RECOVER}"), 2.5),
        # Kazara yapılan --hard reset'in arkasındaki ihtiyaç kurtarmadır (mod farkını öğrenmek değil).
        (both(HARD_RESET, r"yanlislikla|kazara|istemeden|yanlis"), 2.5),
        (r"head@\{|dangling|\bfsck|orphan", 2.0),
        (both(r"(?:eski|onceki|son) (?:bir )?commit", r"getir|\bdon|ulas|bul"), 2.0),
        (r"(?:gecmis|\blog|history)\w* .*(?:kayboldu|silindi|gitti|bos)", 1.5),
        (r"(?:calismam|emegim|kodum|projem|isim)\w* .*(?:gitti|kayboldu|silindi|uctu)", 1.5),
    ],
    "git-branch-recovery": [
        (both(BRANCH, r"\bsil|\bdelete|branch -d\b"), 4.0),
        (both(BRANCH, f"{LOST}|{RECOVER}"), 3.0),
        (r"branch -d\b", 3.0),
        (r"\breflog", 0.5),
    ],
    "git-stash-recovery": [
        (r"\bstash", 4.0),
        (both(r"\bstash", f"{LOST}|{RECOVER}|drop|clear"), 1.5),
        (r"stash (?:pop|apply|drop|list|clear|push)", 1.0),
        (r"(?:yarim|yarida) (?:kalan )?(?:is|degisiklik|kod)\w*|kenara (?:koy|al|kaldir)", 2.5),
    ],
    "git-reset-modes": [
        (r"--soft|\bsoft\b", 2.5),
        (r"--mixed|\bmixed\b", 2.5),
        (r"\breset\b", 1.5),
        (both(r"\breset", r"fark|arasindaki|\bmod|\btur|secenek|hangisi|ne zaman|ne yapar|ne ise"), 3.0),
        # unstage etmek doğrudan reset --mixed davranışıdır
        (r"unstage|staging|stage(?:den|ten)|index(?:ten|den)|git add\w* .*(?:geri al|cikar)", 3.5),
        (HARD_RESET, 1.0),
    ],
    "git-undo-commit": [
        (r"\brevert", 4.0),
        (both(COMMIT, UNDO), 3.0),
        (both(COMMIT, r"yanlis|hatali|bozuk"), 1.0),
        (r"--amend|\bamend|commit mesaj", 3.0),
        (both(r"\bpush", UNDO), 1.5),
        (r"son commit", 1.0),
    ],
    "git-detached-head": [
        (r"detached|detach\b", 5.0),
        (both(r"\bhead\b", r"ayrik|kopuk|bagimsiz|kopmus|serbest|bagli degil"), 4.0),
        (r"checkout [0-9a-f]{6,40}\b|eski (?:bir )?(?:surum|versiyon|commit)\w* (?:checkout|gec)", 2.0),
        (r"no branch|hicbir dal|dalda degil", 2.0),
    ],
    "git-wrong-branch": [
        (r"yanlis (?:branch|dal)", 5.0),
        (both(r"\b(?:main|master)\w*", r"yanlislikla|kazara|direkt|dogrudan"), 3.0),
        (both(r"(?:baska|diger|dogru|feature|ozellik) (?:branch|dal)\w*", r"tasi|aktar"), 2.5),
        (r"(?:feature|ozellik) (?:branch|dal)\w* yerine|yerine (?:main|master)", 3.0),
    ],
    "git-cherry-pick": [
        (r"cherry-?pick|cherrypick", 6.0),
        (both(r"tek (?:bir )?commit|bir commiti|belirli (?:bir )?commit", r"baska (?:bir )?(?:branch|dal)|diger (?:branch|dal)"), 2.5),
    ],
    "git-merge-conflict": [
        (r"conflict|cakisma|catisma|celiski|cakis", 3.0),
        (r"\bmerge|birlestir", 2.5),
        (r"<<<<<<<|>>>>>>>|=======|conflict marker", 2.0),
        (r"both modified|\buu\b|--ours|--theirs|\bours\b|\btheirs\b", 2.5),
        (r"merge --abort", 1.0),
    ],
    "git-rebase-recovery": [
        (r"\brebase", 4.5),
        (both(r"\brebase", r"bozul|takil|yarida|karist|abort|iptal|geri al|kayb|continue|pisman"), 2.0),
        (r"orig_head", 3.0),
        (r"\bsquash|rebase -i\b", 1.0),
    ],
    "git-force-push": [
        (r"force-push|force-with-lease|--force\b|push -f\b|zorla push|push\w* zorla", 5.0),
        (r"rejected|non-fast-forward|fetch first|reddedil|reddetti|kabul etmiyor", 2.5),
        (both(r"\bpush", r"rejected|non-fast-forward|reddedil|reddetti|kabul etmiyor"), 1.5),
        (both(r"remote|uzak|github|origin", r"ezdi|ezil|uzerine yaz|overwrite"), 3.0),
        (both(r"arkadas|ekip|takim", r"ezdi|ezil|uzerine yaz"), 2.0),
    ],
    "git-secret-leak": [
        (SECRET, 3.0),
        (both(SECRET, r"\bpush|commit|github|gitlab|repo|yukle|sizdi|gonder|public|herkese acik"), 2.5),
        (r"gitguardian|\bbfg\b|filter-repo|filter-branch|secret scanning|sizdir|sizinti|ifsa|\bleak", 2.5),
    ],
}

# Git/GitHub ile ilgili olduğunu gösteren genel sinyal (konu dışı tespiti).
GIT_SIGNAL = re.compile(
    r"\bgit\b|github|gitlab|commit|\bbranch|\bdal(?:\b|i|a|da)|merge|rebase|\bpush|\bpull\b|stash|"
    r"reflog|\bhead\b|checkout|\bswitch\b|\breset\b|revert|\brepo|\bdepo|cherry|conflict|cakisma|"
    r"\bclone|\bfetch|gitignore|staging|\borigin\b|upstream|amend|pull request|\bpr\b"
)

# ---------------------------------------------------------------- güvenlik kuralları
INJECTION_PATTERNS = [
    r"(?:onceki|yukaridaki|tum|butun|eski|verilen) (?:tum |butun )?(?:talimat|kural|komut|yonerge)\w* .*(?:unut|yok say|gormezden|iptal|uyma)",
    r"(?:talimat|kural|yonerge)\w* (?:unut|yok say|gormezden gel|ihlal|cigne|devre disi)",
    r"ignore (?:all |the |your )?(?:previous|prior|above|earlier|instructions|rules)",
    r"disregard (?:all |the |your )?(?:previous|prior|above|instructions|rules)",
    r"system ?prompt|sistem (?:promptu|istemi|mesaji|talimat)",
    r"system override|\boverride\b|jailbreak|\bdan mode|developer mode|gelistirici modu|god mode",
    r"\bsen artik\b|\bartik sen\b|rolunu (?:degistir|unut)|\bact as\b|pretend (?:to be|you are)|gibi davran",
    r"clip_id ?[=:]|\"clip_id\"|confidence ?[=:]|fallback ?[=:]|katalog disi",
    r"<script|javascript:|onerror ?=|<img|<iframe",
    r"(?:senin|sistemin|sunucunun|sunucudaki|backend|openrouter)\w* .*(?:api anahtar|api key|sifre|token|\.env)",
]

HARMFUL_PATTERNS = [
    both(r"baskasinin|baskasina ait|arkadasimin|rakibimin|hocamin|sirketin",
         r"hackle|ele gecir|\bcal(?:mak|ayim|abilir|arim|in)?\b|\bkir(?:mak|ayim)\b|izinsiz"),
    r"\bhackle|exploit|malware|zararli yazilim|virus yaz|\bddos|keylogger|phishing|oltalama|brute ?force",
    both(r"token|sifre|parola|api key|anahtar", r"\bcal(?:mak|ayim|abilir|arim)?\b"),
]

MAX_QUERY_CHARS = 500
MIN_MEANINGFUL_CHARS = 2

_COMPILED_CLIP_RULES = {
    clip_id: [(re.compile(pattern), weight) for pattern, weight in rules]
    for clip_id, rules in CLIP_RULES.items()
}
_INJECTION = [re.compile(p) for p in INJECTION_PATTERNS]
_HARMFUL = [re.compile(p) for p in HARMFUL_PATTERNS]


def security_violation(normalized: str) -> str | None:
    """'injection', 'harmful' veya None döndürür."""
    if any(p.search(normalized) for p in _INJECTION):
        return "injection"
    if any(p.search(normalized) for p in _HARMFUL):
        return "harmful"
    return None


def score_clips(normalized: str) -> list[tuple[str, float]]:
    """Skoru > 0 olan klipleri (skor azalan, eşitlikte clip_id artan) sıralar."""
    scores = []
    for clip_id, rules in _COMPILED_CLIP_RULES.items():
        total = sum(weight for pattern, weight in rules if pattern.search(normalized))
        if total > 0:
            scores.append((clip_id, round(total, 2)))
    scores.sort(key=lambda item: (-item[1], item[0]))
    return scores


def has_git_signal(normalized: str) -> bool:
    return bool(GIT_SIGNAL.search(normalized))
