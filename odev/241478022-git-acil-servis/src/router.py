#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repli-qa | 241478022-git-acil-servis
JEV System One Hibrit Yönlendirme Motoru — "Git-112 Acil Repo Kurtarma Hattı"

Katman 1 — Deterministik ön-katman (0 ms'e yakın gecikme):
    Boş/çok kısa girdi ve prompt-injection kalıpları güvenli fallback'e düşürülür;
    katalogdaki `trigger_keywords` ile tam/alt-dizge eşleşmesi varsa anında karar verilir.
Katman 2 — Hafif LLM yönlendirici (OpenRouter):
    Katman 1 kesin bir karar üretemediğinde, yalnızca katalog `clip_id` havuzundan
    seçim yapması istenen, yapılandırılmış JSON döndüren hızlı bir modele danışılır.
Katman 3 — Güvenli fallback & guardrail:
    LLM'in ürettiği `clip_id` beyaz liste dışındaysa, API anahtarı yoksa, istek zaman
    aşımına uğrarsa veya herhangi bir ağ/ayrıştırma hatası oluşursa anında `FALLBACK_01`
    döndürülür. Bu katman asla atlanamaz (guardrail).

Kullanım (CLI):
    python3 src/router.py "yanlışlıkla git reset --hard attım"
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "qwen/qwen-2.5-7b-instruct"
DEFAULT_TIMEOUT_S = 2.0

# Diferansiyel eval'in taban çizgisi (baseline) konfigürasyonu için: True olduğunda
# Katman 2 hiç çağrılmaz, sistem saf Katman 1 + Katman 3 olarak davranır.
# Bkz. src/eval_runner.py.
DISABLE_LAYER2 = False

LAYER_LABELS = {
    "layer1_safety": "Katman 1 · Güvenlik Filtresi (boş girdi / prompt-injection)",
    "layer1_keyword": "Katman 1 · Deterministik Anahtar Kelime Eşleşmesi",
    "layer2_llm": "Katman 2 · Hafif LLM Yönlendirici (OpenRouter)",
    "layer3_fallback": "Katman 3 · Güvenli Fallback & Guardrail",
}


def _result(clip_id: str, category: str, confidence: float, reason: str,
            fallback: bool, t0: float, layer: str) -> dict:
    return {
        "clip_id": clip_id,
        "category": category,
        "confidence": round(float(confidence), 2),
        "reason": reason,
        "fallback": fallback,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        "layer": layer,
        "layer_label": LAYER_LABELS[layer],
    }


def _fallback(t0: float, layer: str, reason: str) -> dict:
    clip = catalog.CLIPS[catalog.FALLBACK_ID]
    return _result(catalog.FALLBACK_ID, clip["category"], 1.0, reason, True, t0, layer)


def layer1_deterministic(query: str, t0: float) -> dict | None:
    """Sıfıra yakın gecikmeli deterministik ön-katman. Karar verirse dict, veremezse None döner."""
    q = (query or "").strip().lower()

    if len(q) < 2:
        return _fallback(t0, "layer1_safety", "Girdi boş veya çok kısa (< 2 karakter).")

    for pattern in catalog.BLOCKED_PATTERNS:
        if pattern in q:
            return _fallback(
                t0, "layer1_safety",
                f"Prompt-injection / konu dışı saldırı kalıbı tespit edildi: '{pattern}'.",
            )

    best_clip_id, best_keyword, best_len = None, None, 0
    for clip_id, clip in catalog.CLIPS.items():
        for kw in clip["trigger_keywords"]:
            if kw.lower() in q and len(kw) > best_len:
                best_clip_id, best_keyword, best_len = clip_id, kw, len(kw)

    if best_clip_id is None:
        return None

    clip = catalog.CLIPS[best_clip_id]
    confidence = 0.95 if best_len >= 10 else 0.85
    return _result(
        best_clip_id, clip["category"], confidence,
        f"Deterministik anahtar kelime eşleşmesi: '{best_keyword}'.",
        False, t0, "layer1_keyword",
    )


def _build_llm_messages(query: str) -> list[dict]:
    catalog_brief = [
        {"clip_id": cid, "category": c["category"], "keywords": c["trigger_keywords"][:4]}
        for cid, c in catalog.CLIPS.items() if cid != catalog.FALLBACK_ID
    ]
    system = (
        "Sen 'Git-112 Acil Repo Kurtarma Hattı' için bir System-1 yönlendiricisin. "
        "Kullanıcının Git felaketini aşağıdaki katalogdan TEK bir clip_id ile eşleştir. "
        "SADECE şu JSON şemasıyla cevap ver, başka hiçbir metin ekleme: "
        '{"clip_id": "<KATALOGDAKI_BIR_ID>", "confidence": <0.0-1.0>, "reason": "<kısa gerekçe>"}. '
        "Hiçbir klip net şekilde uymuyorsa clip_id olarak 'FALLBACK_01' döndür. "
        f"Katalog: {json.dumps(catalog_brief, ensure_ascii=False)}"
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": query},
    ]


def layer2_llm(query: str, t0: float) -> tuple[dict | None, str | None]:
    """OpenRouter üzerinden hafif LLM yönlendirici. (sonuç, hata_nedeni) döner."""
    if DISABLE_LAYER2:
        return None, "Katman 2 kasıtlı olarak devre dışı (taban çizgisi/baseline konfigürasyonu)."

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return None, "OPENROUTER_API_KEY tanımlı değil; Katman 2 atlandı."

    model = os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)
    timeout_s = float(os.environ.get("LLM_TIMEOUT_S", DEFAULT_TIMEOUT_S))

    payload = {
        "model": model,
        "messages": _build_llm_messages(query),
        "temperature": 0,
        "max_tokens": 200,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://seyyah.github.io/repli-qa/",
            "X-Title": "repli-qa Git-112 Acil Repo Kurtarma Hatti",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        parsed = json.loads(content)
    except urllib.error.URLError as exc:
        return None, f"LLM isteği ağ hatası / zaman aşımı: {exc}"
    except TimeoutError:
        return None, f"LLM isteği {timeout_s}s içinde yanıtlamadı (timeout)."
    except (KeyError, IndexError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return None, f"LLM yanıtı ayrıştırılamadı / beklenen şemada değil: {exc}"
    except Exception as exc:  # beklenmeyen her durumda da güvenli tarafta kal
        return None, f"LLM çağrısında beklenmeyen hata: {exc}"

    clip_id = parsed.get("clip_id")
    if clip_id not in catalog.ALLOWED_IDS:
        return None, f"LLM katalog dışı bir clip_id döndürdü: {clip_id!r} (beyaz liste reddi)."

    clip = catalog.CLIPS[clip_id]
    confidence = parsed.get("confidence", 0.7)
    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0.7
    reason = str(parsed.get("reason") or "LLM yönlendirme kararı.")
    is_fallback = clip_id == catalog.FALLBACK_ID
    return _result(clip_id, clip["category"], confidence, reason, is_fallback, t0, "layer2_llm"), None


def route(query: str) -> dict:
    t0 = time.perf_counter()

    r1 = layer1_deterministic(query, t0)
    if r1 is not None:
        return r1

    r2, err = layer2_llm(query, t0)
    if r2 is not None:
        return r2

    return _fallback(t0, "layer3_fallback", err or "Katman 2 karar üretemedi; güvenli fallback'e düşüldü.")


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))
