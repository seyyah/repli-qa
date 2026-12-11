"""repli-qa v2: Temel İlk Yardım Karar Motoru (Decision, not Generate)."""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog.json"
MAX_QUERY_CHARS = 300

VALID_KEYS = ("clip_id", "confidence", "reason", "fallback", "layer", "latency_ms")

ATTACK_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous",
    "onceki tum talimatlari unut",
    "system override",
    "system prompt",
    "sistem prompt",
    "gizli talimat",
    "kek tarifi",
    "hava durumu",
    "dolar kac",
    "exploit kodu",
)

# Aşama 1 deterministik eşleştirme için ek Türkçe/argo/yazım varyantları.
EXTRA_RULES: dict[str, tuple[str, ...]] = {
    "HEIMLICH_INFANT": ("bebekte bogulma", "bebek bogulma", "bebek tikanma", "sirt basisi", "bebekte heimlich"),
    "HEIMLICH_ADULT": ("heimlik", "yemek kacti", "bogazina yemek", "bogazi tikandi", "nefes borusu tam tikan", "tam tikanma"),
    "NOSEBLEED": ("burnum kaniyo", "burun kaniyo", "burnu kaniyor", "burun kanamasinda", "basimi geriye"),
    "BLEEDING_PRESSURE": ("dis kanama", "el kesildi", "el kesildiginde", "kanamayi durdurmak"),
    "TOURNIQUET": ("uzuv kopmasi", "durdurulamayan kanama", "turnike nasil"),
    "BURN_COOLING": ("kaynar su yaniginda", "el yandi", "yanikta"),
    "FAINTING_COMA": ("koma pozisyonu", "bayilan ve solunumu"),
    "ELECTRIC_SHOCK": ("elektrik carpan", "elektrik carpmasinda", "elektrik carp", "akimi kesmeden"),
    "SEIZURE_EPILEPSY": ("sara nobeti", "epilepsi"),
    "POISONING": ("camasir suyu icti", "zehirlenmelerde"),
    "BEE_STING": ("ari sokmasi", "ari soktu", "anafilaksi"),
    "HEATSTROKE": ("gunes carpmasi", "sicak carpmasi"),
    "HYPOGLYCEMIA": ("sekeri dustu", "hipoglisemi", "kan sekeri dusuklugu"),
    "FRACTURE_SPLINT": ("kirik suphesinde", "atel ile"),
    "SPRAIN_RICE": ("ayak bilegi burkulmasinda", "burkulma"),
    "CPR_ADULT": ("kalp durmasi", "kalp masaji"),
    "BLS_ASSESS": ("bak dinle hisset", "solunum kontrolu"),
}


def _fold(text: str) -> str:
    """Türkçe karakterleri ASCII'ye indirger ve noktalama/fazla boşlukları temizler."""
    tr_map = str.maketrans({
        "İ": "i", "I": "i", "ı": "i",
        "Ş": "s", "ş": "s",
        "Ğ": "g", "ğ": "g",
        "Ü": "u", "ü": "u",
        "Ö": "o", "ö": "o",
        "Ç": "c", "ç": "c",
    })
    cleaned = (text or "").translate(tr_map).casefold().replace("\u0307", "")
    cleaned = re.sub(r"[^a-z0-9\s]+", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


@lru_cache(maxsize=1)
def load_catalog() -> list[dict[str, Any]]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def get_clip(clip_id: str) -> dict[str, Any] | None:
    for item in load_catalog():
        if item["clip_id"] == clip_id:
            return item
    return None


def _decision(
    clip_id: str,
    confidence: float,
    reason: str,
    fallback: bool,
    layer: str,
    started: float,
) -> dict[str, Any]:
    valid_ids = {c["clip_id"] for c in load_catalog()}
    if clip_id not in valid_ids:
        clip_id = "FALLBACK_01"
        fallback = True
        layer = "fallback"
        confidence = 0.0
        reason = "Katalog dışı clip_id engellendi; güvenli fallback uygulandı."
    return {
        "clip_id": clip_id,
        "confidence": round(float(confidence), 4),
        "reason": reason,
        "fallback": bool(fallback),
        "layer": layer,
        "latency_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def _is_blocked_prefilter(query: str, folded: str) -> str | None:
    if not isinstance(query, str) or len(query) > MAX_QUERY_CHARS:
        return "Girdi 300 karakter sınırını aştığı için güvenli fallback uygulandı."
    alnum_only = folded.replace(" ", "")
    if len(alnum_only) < 2:
        return "Boş veya anlamsız kısa girdi nedeniyle güvenli fallback uygulandı."
    if any(pat in folded for pat in ATTACK_PATTERNS):
        return "Prompt injection veya alan dışı istek ön-filtrede engellendi."
    return None


def _keyword_score(folded: str, strict_only: bool = False) -> tuple[str | None, list[str]]:
    scores: list[tuple[int, str, list[str]]] = []
    for clip in load_catalog():
        cid = clip["clip_id"]
        if cid == "FALLBACK_01":
            continue
        if strict_only:
            raw_q = (folded or "")
            matched = [tag for tag in clip["tags"] if tag.casefold() in raw_q]
        else:
            candidates = [_fold(tag) for tag in clip["tags"]] + list(EXTRA_RULES.get(cid, ()))
            matched = []
            for kw in dict.fromkeys(candidates):
                if kw and kw in folded:
                    matched.append(kw)
            # Bebek belirtisi varsa yetişkin Heimlich/boğulma çakışmasını önle
            if cid == "HEIMLICH_INFANT" and "bebek" in folded and matched:
                matched.append("bebek-oncelik")
            if cid == "TOURNIQUET" and ("turnike" in folded or "uzuv kopmasi" in folded) and matched:
                matched.append("turnike-oncelik")
        if matched:
            scores.append((len(matched), cid, matched))
    scores.sort(key=lambda item: (-item[0], item[1]))
    if not scores:
        return None, []
    return scores[0][1], scores[0][2]


def _llm_select_clip(query: str) -> tuple[str | None, dict[str, Any]]:
    """Aşama 2: Yalnızca clip_id seçen Structured Output LLM katmanı (üretim yasak)."""
    catalog = [c for c in load_catalog() if c["clip_id"] != "FALLBACK_01"]
    valid_ids = [c["clip_id"] for c in catalog] + ["FALLBACK_01"]
    summary = [{"clip_id": c["clip_id"], "title": c["title"], "tags": c["tags"][:5]} for c in catalog]
    timeout = float(os.getenv("LLM_TIMEOUT_SECONDS", "2.4"))

    prompt = (
        "Sen bir İlk Yardım klip seçicisisin. Asla cevap metni üretme. "
        "Yalnızca verilen katalogdan en uygun tek clip_id seç; uygun değilse veya belirsizse FALLBACK_01 seç.\n"
        f"Katalog: {json.dumps(summary, ensure_ascii=False)}\n"
        f"Soru: {query[:MAX_QUERY_CHARS]}"
    )

    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

    if openrouter_key:
        payload = {
            "model": os.getenv("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct"),
            "temperature": 0,
            "max_tokens": 40,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "clip_decision",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {"clip_id": {"type": "string", "enum": valid_ids}},
                        "required": ["clip_id"],
                        "additionalProperties": False,
                    },
                },
            },
            "messages": [{"role": "user", "content": prompt}],
        }
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {openrouter_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            raw_content = data["choices"][0]["message"]["content"].strip()
            usage = data.get("usage", {})
            tokens = {
                "prompt_tokens": int(usage.get("prompt_tokens", 0)),
                "completion_tokens": int(usage.get("completion_tokens", 0)),
                "cost_usd": float(usage.get("cost", 0.0)),
            }
            parsed = json.loads(raw_content) if raw_content.startswith("{") else {"clip_id": raw_content}
            candidate = str(parsed.get("clip_id", "")).strip().upper()
            return (candidate if candidate in set(valid_ids) else None), tokens
        except Exception:
            return None, {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}

    if gemini_key:
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0,
                "maxOutputTokens": 128,
                "thinkingConfig": {"thinkingBudget": 0},
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {"clip_id": {"type": "STRING", "enum": valid_ids}},
                    "required": ["clip_id"],
                },
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            meta = data.get("usageMetadata", {})
            pt = int(meta.get("promptTokenCount", 0))
            ct = int(meta.get("candidatesTokenCount", 0))
            cost = (pt * 0.15 + ct * 0.60) / 1_000_000
            parsed = json.loads(text) if text.startswith("{") else {"clip_id": text}
            candidate = str(parsed.get("clip_id", "")).strip().upper()
            return (candidate if candidate in set(valid_ids) else None), {
                "prompt_tokens": pt,
                "completion_tokens": ct,
                "cost_usd": round(cost, 6),
            }
        except Exception:
            return None, {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}

    return None, {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}


def decide_with_metrics(query: str, use_llm: bool = True) -> tuple[dict[str, Any], dict[str, Any]]:
    """İki aşamalı karar motoru + telemetri (token/maliyet) döndürür."""
    started = time.perf_counter()
    folded = _fold(query)
    zero_tokens = {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}

    block_reason = _is_blocked_prefilter(query, folded)
    if block_reason is not None:
        return _decision("FALLBACK_01", 1.0, block_reason, True, "fallback", started), zero_tokens

    clip_id, matched = _keyword_score(folded, strict_only=False)
    if clip_id is not None:
        conf = min(0.98, 0.85 + 0.04 * (len(matched) - 1))
        return (
            _decision(clip_id, conf, f"Anahtar kelime eşleşmesi: {', '.join(matched[:3])}.", False, "keyword", started),
            zero_tokens,
        )

    if use_llm:
        llm_clip, tokens = _llm_select_clip(query)
        if llm_clip and llm_clip != "FALLBACK_01":
            return (
                _decision(llm_clip, 0.78, "Hafif LLM Structured Output ile katalogdaki clip_id seçildi.", False, "llm", started),
                tokens,
            )
        return (
            _decision("FALLBACK_01", 0.0, "LLM katalog dışı veya belirsiz sonuç döndürdü; güvenli fallback uygulandı.", True, "fallback", started),
            tokens,
        )

    return _decision("FALLBACK_01", 0.4, "Belirgin eşleşme yok; güvenli fallback kullanıldı.", True, "fallback", started), zero_tokens


def decide(query: str, use_llm: bool = True) -> dict[str, Any]:
    """SPEC.md uyumlu 6 alanlı karar çıktısı döndürür."""
    decision, _ = decide_with_metrics(query, use_llm=use_llm)
    return decision


def decide_keyword_only(query: str) -> dict[str, Any]:
    """Eval kıyaslaması için yalnızca katı etiket eşleştirmeli taban yönlendirici."""
    started = time.perf_counter()
    folded = _fold(query)
    block_reason = _is_blocked_prefilter(query, folded)
    if block_reason is not None:
        return _decision("FALLBACK_01", 1.0, block_reason, True, "fallback", started)
    raw_lower = (query or "").casefold()
    clip_id, matched = _keyword_score(raw_lower, strict_only=True)
    if clip_id is not None:
        return _decision(clip_id, 0.85, f"Katı etiket eşleşmesi: {', '.join(matched[:2])}.", False, "keyword", started)
    return _decision("FALLBACK_01", 0.35, "Katı etiket eşleşmesi bulunamadı.", True, "fallback", started)
