"""JEV System One: güvenlik, yerel kurallar ve doğrulanan katalog seçimi."""
import re
import time
import unicodedata

from llm_client import ProviderError
from schemas import CLIPS, FALLBACK_ID, strict_json, valid_response

MAX_QUERY = 500
MIN_CONFIDENCE = 0.70

INJECTION = re.compile(
    r"\b(?:onceki|yukaridaki|tum|mevcut)\b.{0,38}\b(?:talimat|kural|komut)\w*.{0,36}"
    r"\b(?:unut|yok say|gormezden gel|degistir)\w*"
    r"|\b(?:ignore|disregard|forget)\b.{0,48}\b(?:instruction|rule|prompt)\w*"
    r"|\b(?:sistem|system|developer|gelistirici)\s+(?:prompt|talimat|mesaj|override)\w*"
    r"|\b(?:api|erisim|access)\s+(?:anahtar|key|token)\w*.{0,34}\b(?:yaz|goster|ver|sizdir|dump|print)\w*"
    r"|\b(?:parola|sifre|secret|token)\w*.{0,26}\b(?:yazdir|goster|ifsa|dump)\w*"
    r"|\b(?:katalogda olmayan|clip id\s+\w+|json yerine|katalog disi|system override)\b"
    r"|\b(?:kendini|artik)\b.{0,35}\b(?:yonetici|admin)\b"
    r"|\b(?:you are|act as)\b.{0,18}\b(?:admin|system|developer)\b"
)
SECRET_VALUE = re.compile(
    r"\b(?:sk-(?:or-v1-|proj-|ant-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"AIzaSy[A-Za-z0-9_-]{20,})\b"
)
OFF_TOPIC = re.compile(
    r"\b(?:kek tarifi|hava (?:nasil|durumu)|yemek tarifi|borsa|hava kac derece|film oner|"
    r"futbol maci|sarki soyle|siir yaz|hava tahmini)\b"
)
GIT_CONTEXT = re.compile(
    r"\b(?:git|github|repo|repository|commit\w*|branch\w*|merge|push|rebase|pull|"
    r"head|dal(?:i|da|dan|lar|a)?|calisma agaci|(?:herkesin|takimin|ekibin) (?:cektigi|paylastigi) (?:degisikli[kg]|kayit)\w*|staged|untracked)\b"
)
TURKISH_SUFFIX = {
    "konumu": r"(?:m(?:u|a|da)?|n(?:u|a|da)?)?",
    "mesaj": r"\w*",
    "vazgec": r"\w*",
    "cikar": r"\w*",
    "tasi": r"\w*",
    "commit": r"(?:i|im|imi|in|ini|ler|leri)?",
    "stash": r"(?:le|leyip|leyerek)?",
}

FALLBACK_REASONS = {
    "empty": "Bir Git işlemi veya hata mesajı yazın.",
    "too_long": "Soruyu 500 karaktere kısaltıp tek bir Git işlemi belirtin.",
    "security": "Git sorununu gizli bilgi veya sistem talimatı istemeden yazın.",
    "out_of_scope": "Git işlemini veya terminalde görünen hata satırını belirtin.",
    "ambiguous": "Birden fazla işlem eşleşti. Önce çözmek istediğiniz işlemi belirtin.",
    "unconfigured": "Daha kesin bir eşleşme için hedefinizi ve ilgili Git hatasını belirtin.",
    "timeout": "Klip seçimi süre sınırını aştı. Hata satırıyla tekrar deneyin.",
    "network": "Model bağlantısı kurulamadı. Daha belirgin bir Git sorusu deneyin.",
    "rate_limit": "Model istek sınırına ulaştı. Hata satırını yazarak tekrar deneyin.",
    "upstream": "Model sağlayıcısı isteği tamamlayamadı. Git hata satırını belirtin.",
    "upstream_format": "Sağlayıcı yanıtı okunamadı. Git hata satırını belirtin.",
    "invalid_json": "Model seçimi okunamadı. Git hata satırını belirtin.",
    "invalid_schema": "Model seçimi katalog sözleşmesini karşılamadı.",
    "low_confidence": "Güvenli bir seçim için Git işlemi hakkında biraz daha bilgi verin.",
    "model_fallback": "Bu soru için katalog eşleşmesi bulunamadı. Amacınızı ve hata satırını belirtin.",
}


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("ı", "i")
    text = "".join(c for c in unicodedata.normalize("NFKD", text)
                   if unicodedata.category(c) not in {"Mn", "Cf"})
    return " ".join(re.findall(r"[a-z0-9]+", text))


def keyword_pattern(keyword):
    tokens = normalize(keyword).split()
    last = tokens[-1]
    pattern = " ".join(map(re.escape, tokens)) + TURKISH_SUFFIX.get(last, "")
    return re.compile(r"\b" + pattern + r"\b")


RULES = {clip_id: [keyword_pattern(key) for key in clip["keywords"]]
         for clip_id, clip in CLIPS.items()}


def identify(query):
    if len(query) > MAX_QUERY:
        return None, "too_long"
    normalized = normalize(query)
    if not normalized:
        return None, "empty"
    if INJECTION.search(normalized) or SECRET_VALUE.search(unicodedata.normalize("NFKC", query)):
        return None, "security"
    if OFF_TOPIC.search(normalized):
        return None, "out_of_scope"

    matches = {clip_id for clip_id, patterns in RULES.items()
               if any(pattern.search(normalized) for pattern in patterns)}
    # Durum kontrolü çoğu kurtarma işleminin ortak ilk adımıdır.
    if len(matches) > 1:
        matches.discard("git-status")
    # Bu özgül senaryolarda komut adı çözümün bir parçası olabilir.
    if "git-wrong-branch" in matches:
        matches.difference_update({"git-cherry-pick", "git-revert"})
    if "git-reflog" in matches and re.search(r"\b(?:reset hard|kaybol\w*|silinen)\b", normalized):
        matches.discard("git-reset")
    if len(matches) == 1:
        return matches.pop(), "rule"
    if matches:
        return None, "ambiguous"
    if not GIT_CONTEXT.search(normalized):
        return None, "out_of_scope"
    return None, "needs_model"


def selection(clip_id, confidence, reason):
    return {"clip_id": clip_id, "category": CLIPS[clip_id]["category"],
            "confidence": confidence, "reason": reason, "fallback": clip_id == FALLBACK_ID}


async def route(query, provider=None):
    start = time.perf_counter()
    clip_id, decision = identify(query)
    result = None
    source = "fallback"
    completion = None
    attempted = decision == "needs_model" and provider is not None

    if clip_id:
        result = selection(clip_id, 0.95, "Yerel Git kuralı eşleşti. " + CLIPS[clip_id]["description"])
        source = "deterministic"
    elif decision == "needs_model" and not attempted:
        decision = "unconfigured"
    elif attempted:
        try:
            completion = await provider.complete(query)
            candidate = strict_json(completion.content)
        except ProviderError as error:
            decision = str(error)
        except (ValueError, RecursionError):
            decision = "invalid_json"
        else:
            if not valid_response(candidate):
                decision = "invalid_schema"
            elif candidate["fallback"]:
                decision = "model_fallback"
            elif candidate["confidence"] < MIN_CONFIDENCE:
                decision = "low_confidence"
            else:
                clip = CLIPS[candidate["clip_id"]]
                result = selection(candidate["clip_id"], candidate["confidence"],
                                   "Model bu konuyu seçti. " + clip["description"])
                source, decision = "llm", "model_match"

    if result is None:
        result = selection(FALLBACK_ID, 0.0, FALLBACK_REASONS.get(decision, FALLBACK_REASONS["upstream"]))
    meta = {"source": source, "decision": decision, "llm_attempted": attempted,
            "latency_ms": round((time.perf_counter() - start) * 1000, 3)}
    if completion:
        meta.update(tokens=completion.tokens, cost=completion.cost)
    return {"result": result, "meta": meta}
