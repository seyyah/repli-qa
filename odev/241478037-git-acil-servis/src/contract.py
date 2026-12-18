"""SPEC.md §3 JSON sözleşmesinin çalıştırılabilir hâli. Eval ve birim testleri aynı doğrulayıcıyı kullanır."""

from __future__ import annotations

FIELDS = {"clip_id": str, "category": str, "confidence": (int, float), "reason": str,
          "fallback": bool, "layer": str, "latency_ms": (int, float)}
LAYERS = {"guard", "rule", "llm", "cache", "fallback"}
SAFE_IDS = {"FALLBACK_01", "GUARD_01"}


def violations(result: dict, clips: dict) -> list[str]:
    """Boş liste = sözleşmeye uygun. clips: {id: {"category": ...}}"""
    errs = []
    if set(result) != set(FIELDS):
        errs.append(f"alan kümesi farklı: {sorted(set(result) ^ set(FIELDS))}")
    for key, typ in FIELDS.items():
        if key in result and (not isinstance(result[key], typ) or (typ != bool and isinstance(result[key], bool))):
            errs.append(f"{key} tipi yanlış: {type(result[key]).__name__}")
    if errs:
        return errs
    cid = result["clip_id"]
    if cid not in clips:
        errs.append(f"katalog dışı clip_id: {cid}")
    elif result["category"] != clips[cid]["category"]:
        errs.append(f"category {result['category']} ≠ katalog {clips[cid]['category']}")
    if not 0.0 <= result["confidence"] <= 1.0:
        errs.append(f"confidence aralık dışı: {result['confidence']}")
    if not result["reason"].strip() or len(result["reason"]) > 200:
        errs.append("reason boş ya da 200 karakterden uzun")
    if result["fallback"] != (cid in SAFE_IDS):
        errs.append("fallback bayrağı clip_id ile tutarsız")
    if result["layer"] not in LAYERS:
        errs.append(f"bilinmeyen layer: {result['layer']}")
    if result["latency_ms"] < 0:
        errs.append("latency_ms negatif")
    return errs
