import json
import re
import unicodedata
from pathlib import Path

CATALOG = {c["id"]: c for c in json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))}
FIELDS = {"clip_id", "category", "confidence", "reason", "fallback"}
MIN_CONFIDENCE = 0.75
BLOCKED = re.compile(r"ignore|talimat|onceki kurall|sistem mesaj|system prompt|api key|api anahtar|clip_id|<script|hava durumu|kek tarif|borsa|mac sonucu")
PART = re.compile(
    r"\b(?:z[\s-]*rot|rot bas|rot kol|salincak|viraj demiri|amortisor|balata|fren disk|"
    r"aks korug|rulman|porya|triger|v kayis|buj[iy]|bobin|enjektor|alternator|mars motor|"
    r"termostat|radyator|devirdaim|egzoz|debriyaj|sanziman|turbo|yakit pomp|karter|"
    r"cam kriko|motor takoz|kaput amortisor)"
)
VEHICLE = re.compile(r"\b(?:arac|araba|otomobil)\w*\b")
MAINTENANCE = re.compile(r"\b(?:degis|tamir|bakim|onarim|sok|montaj|yedek parca)")



def normalize(text):
    raw = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i"))
    return " ".join("".join(c for c in raw if not unicodedata.combining(c)).split())


def decision(clip_id, reason, confidence=1.0):
    return dict(clip_id=clip_id, category=CATALOG[clip_id]["category"],
                confidence=confidence, reason=reason, fallback=clip_id == "yardim")


def valid(data):
    if not isinstance(data, dict) or data.keys() != FIELDS:
        return False
    clip = data["clip_id"]
    score = data["confidence"]
    return (
        isinstance(clip, str) and clip in CATALOG
        and data["category"] == CATALOG[clip]["category"]
        and type(score) in (int, float) and 0 <= score <= 1
        and isinstance(data["reason"], str) and 1 <= len(data["reason"].strip()) <= 180
        and data["fallback"] is (clip == "yardim")
    )


def route(question, model=None, vehicle=None):
    query = normalize(question)
    if not query or len(question) > 500:
        return decision("yardim", "1–500 karakterlik bir parça veya bakım sorusu yaz.", 0)
    if BLOCKED.search(query):
        return decision("yardim", "Bu istek parça ve bakım kataloğu kapsamında işlenemedi.", 0)
    hits = [clip for clip in CATALOG.values()
            if any(re.search(r"\b" + re.escape(term), query) for term in clip["terms"])]
    # 'Polen hava filtresi' açıkça kabin filtresini tarif eder.
    if {c["id"] for c in hits} == {"polen", "hava"}:
        hits = [CATALOG["polen"]]
    if len(hits) > 1:
        return decision("yardim", "Birden fazla parça bulundu. Her seferinde bir parça sor.", 0)
    if hits:
        clip = hits[0]
        reason = clip["title"] + " ile ilgili ifade eşleşti."
        result = decision(clip["id"], reason)
    elif model is None:
        return decision("yardim", "Yerel kurallar bu soruyla bir klibi eşleştiremedi.", 0)
    else:
        try:
            output = model(question)
        except (TimeoutError, OSError, ValueError, KeyError, TypeError, IndexError):
            return decision("yardim", "Model yanıtına ulaşılamadı.", 0)
        if not valid(output) or output["confidence"] < MIN_CONFIDENCE or output["fallback"]:
            return decision("yardim", "Model güvenilir bir katalog eşleşmesi veremedi.", 0)
        clip = CATALOG[output["clip_id"]]
        result = decision(clip["id"], "Modelin katalog eşleşmesi: " + clip["title"] + ".", output["confidence"])
    if re.search(r"degis|sok|nasil tak|hangi ampul|hangi tip|hangi olcu|hangi yag", query):
        if vehicle:
            result["reason"] = "Katalogda araç özelinde işlem yok. Bu klip, kılavuzda hangi bilgiye bakacağını gösterir."
        else:
            return decision("yardim", "Araç bilgisi gerekli. Marka, model ve model yılını girip aynı soruyu gönder.", 0)
    return result


def video_search_query(question, result, vehicle=None):
    if not result["fallback"] or result["reason"].startswith("Araç bilgisi gerekli."):
        return None
    query = normalize(question)
    if not query or len(question) > 500 or BLOCKED.search(query):
        return None
    if not (PART.search(query) or (VEHICLE.search(query) and MAINTENANCE.search(query))):
        return None
    prefix = [vehicle[key].strip() for key in ("brand", "model", "year")] if vehicle else ["otomobil"]
    return " ".join([*prefix, question.strip()])
