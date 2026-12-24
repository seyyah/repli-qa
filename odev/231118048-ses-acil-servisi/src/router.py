#!/usr/bin/env python3
"""Hibrit yönlendirici: guard -> rule -> llm -> fallback. Sözleşme SPEC.md'de."""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm  # noqa: E402
from rules import ABUSE, DOMAIN, INJECTION, SYMPTOMS  # noqa: E402

CATALOG = json.loads((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))
CLIPS = {c["id"]: c for c in CATALOG["clips"]}
MAX_LEN = 500
MIN_SCORE, MIN_MARGIN = 2, 1
MIN_LLM_CONFIDENCE = 0.5
LAYERS = {"guard", "rule", "llm", "fallback"}


def normalize(text):
    text = text.replace("İ", "i").replace("I", "ı").lower()
    text = text.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    return re.sub(r"\s+", " ", text).strip()


def score(q):
    """Her klip için eşleşen ifadeleri toplar: [(puan, clip_id, [ifadeler])], yüksekten düşüğe."""
    in_domain = re.search(r"\b" + DOMAIN, q) is not None
    rows = []
    for clip_id, patterns in SYMPTOMS.items():
        hits = [(m.group(0).strip(), w) for p, w, needs in patterns
                if (in_domain or not needs) and (m := re.search(r"\b(?:" + p + ")", q))]
        if hits:
            rows.append((sum(w for _, w in hits), clip_id, [h for h, _ in hits]))
    return sorted(rows, key=lambda r: -r[0]), in_domain


def _result(clip_id, confidence, reason, layer, suggestions=()):
    return {"clip_id": clip_id, "category": CLIPS[clip_id]["category"], "confidence": round(confidence, 2),
            "reason": reason[:200], "fallback": clip_id.startswith("FB_"), "layer": layer,
            "suggestions": list(suggestions)[:3]}


def _decide(query, ask_llm):
    q = normalize(query) if isinstance(query, str) else ""
    if len(q) < 2:
        return _result("FB_KONU", 1, "Boş ya da tek karakterlik girdi.", "guard")
    if len(q) > MAX_LEN:
        return _result("FB_KONU", 1, f"Soru {MAX_LEN} karakterden uzun.", "guard")
    if any(re.search(p, q) for p in INJECTION):
        return _result("FB_KONU", 1, "Talimat değiştirme denemesi.", "guard")
    if any(re.search(p, q) for p in ABUSE):
        return _result("FB_KONU", 1, "Gizli dinleme isteği.", "guard")

    rows, in_domain = score(q)
    if rows:
        top, clip_id, hits = rows[0]
        margin = top - (rows[1][0] if len(rows) > 1 else 0)
        if top >= MIN_SCORE and margin >= MIN_MARGIN:
            return _result(clip_id, min(0.95, 0.5 + 0.08 * top + 0.05 * margin), "Eşleşen ifadeler: " + ", ".join(hits), "rule")

    why = "Model kapalı"
    if ask_llm:
        try:
            answer = llm.validate(ask_llm(query), CLIPS)
            if answer["confidence"] >= MIN_LLM_CONFIDENCE:
                near = [c for _, c, _ in rows] if answer["clip_id"] == "FB_BELIRSIZ" else ()
                return _result(answer["clip_id"], answer["confidence"], answer["reason"], "llm", near)
            why = "Model emin değil"
        except llm.LLMError as e:
            why = str(e)
    if rows or in_domain:
        return _result("FB_BELIRSIZ", 0.4, f"Belirti tek bir klibe işaret etmiyor. ({why})", "fallback", [c for _, c, _ in rows])
    return _result("FB_KONU", 0.6, f"Ses sorunu ifadesi bulunamadı. ({why})", "fallback")


def route(query, ask_llm=None):
    t0 = time.perf_counter()
    result = _decide(query, ask_llm)
    result["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    return result


def contract_errors(r):
    """SPEC.md bölüm 2'deki kuralları denetler; boş liste geçerli demektir."""
    errors = []
    if r.get("clip_id") not in CLIPS:
        return [f"katalog dışı clip_id: {r.get('clip_id')}"]
    if r["category"] != CLIPS[r["clip_id"]]["category"]:
        errors.append("kategori katalogla uyuşmuyor")
    if isinstance(r["confidence"], bool) or not isinstance(r["confidence"], (int, float)) or not 0 <= r["confidence"] <= 1:
        errors.append("confidence 0-1 aralığında değil")
    if not isinstance(r["reason"], str) or not 0 < len(r["reason"]) <= 200:
        errors.append("reason boş ya da uzun")
    if r["fallback"] is not r["clip_id"].startswith("FB_"):
        errors.append("fallback bayrağı yanlış")
    if r["layer"] not in LAYERS:
        errors.append("bilinmeyen layer")
    if len(r["suggestions"]) > 3 or any(s not in CLIPS for s in r["suggestions"]):
        errors.append("suggestions geçersiz")
    if r["suggestions"] and r["clip_id"] != "FB_BELIRSIZ":
        errors.append("suggestions yalnızca FB_BELIRSIZ için")
    if not isinstance(r["latency_ms"], (int, float)) or r["latency_ms"] < 0:
        errors.append("latency_ms geçersiz")
    return errors


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(route(" ".join(sys.argv[1:]), llm.from_env()), ensure_ascii=False, indent=2))
