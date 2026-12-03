#!/usr/bin/env python3
"""Git Rescue Diferansiyel Eval Sistemi (Bonus +10).

İki farklı OpenRouter LLM modelini (MODEL_A ve MODEL_B) aynı Golden Eval seti,
aynı manifest ve aynı JSON sözleşmesi üzerinde karşılaştırır.
Canlı API çağrıları yalnızca RUN_LIVE_DIFFERENTIAL_EVAL=true VE geçerli
OPENROUTER_API_KEY mevcut olduğunda çalıştırılır.
"""

from __future__ import annotations

import json
import os
import socket
import sys
import time
import urllib.error
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for p in (str(TESTS_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import catalog, router
from run_eval import load_golden_eval, percentile

DIFF_REPORT_PATH = PROJECT_ROOT / "differential_eval.md"
DEFAULT_MODEL_A = "qwen/qwen-2.5-7b-instruct:free"
DEFAULT_MODEL_B = "google/gemini-2.0-flash-001"


def validate_model_output(raw_out: Dict[str, Any], latency_ms: float) -> Tuple[Dict[str, Any], bool, bool]:
    """Model çıktısını SPEC.md sözleşmesine göre doğrular; geçersizse FALLBACK_01 döner.

    Dönüş: (normalized_response, had_json_schema_error, had_invalid_clip_id)
    """
    had_schema_error = False
    had_invalid_clip = False

    if not isinstance(raw_out, dict):
        fb = catalog.get_fallback_clip()
        return ({
            "clip_id": fb["clip_id"],
            "category": fb["category"],
            "confidence": 0.0,
            "reason": "Geçersiz model yanıt yapısı; güvenli fallback.",
            "fallback": True,
            "latency_ms": latency_ms,
        }, True, False)

    clip_id = str(raw_out.get("clip_id", "")).strip()
    if not catalog.is_valid_clip_id(clip_id) or clip_id == "WAITING_LOOP":
        had_invalid_clip = True
        fb = catalog.get_fallback_clip()
        return ({
            "clip_id": fb["clip_id"],
            "category": fb["category"],
            "confidence": 0.0,
            "reason": "Model katalog dışı clip_id döndürdü; güvenli fallback.",
            "fallback": True,
            "latency_ms": latency_ms,
        }, False, True)

    try:
        conf = float(raw_out.get("confidence", -1.0))
    except (TypeError, ValueError):
        conf = -1.0

    if not (0.0 <= conf <= 1.0):
        had_schema_error = True
        fb = catalog.get_fallback_clip()
        return ({
            "clip_id": fb["clip_id"],
            "category": fb["category"],
            "confidence": 0.0,
            "reason": "Model geçersiz confidence değeri döndürdü; güvenli fallback.",
            "fallback": True,
            "latency_ms": latency_ms,
        }, True, False)

    if conf < router.MIN_LLM_CONFIDENCE:
        fb = catalog.get_fallback_clip()
        return ({
            "clip_id": fb["clip_id"],
            "category": fb["category"],
            "confidence": conf,
            "reason": "Düşük güven skoru nedeniyle güvenli fallback.",
            "fallback": True,
            "latency_ms": latency_ms,
        }, False, False)

    clip = catalog.get_clip_by_id(clip_id)
    assert clip is not None
    reason = str(raw_out.get("reason", "")).strip() or "Model seçimi."
    return ({
        "clip_id": clip_id,
        "category": clip["category"],
        "confidence": conf,
        "reason": reason,
        "fallback": clip_id == "FALLBACK_01",
        "latency_ms": latency_ms,
    }, had_schema_error, had_invalid_clip)


def evaluate_model(
    model_name: str,
    items: List[Dict[str, Any]],
    invoke_fn: Callable[[str, str], Dict[str, Any]],
) -> Dict[str, Any]:
    """Tek bir modeli tüm Golden Eval soruları üzerinde çalıştırır ve metrikleri hesaplar."""
    total = len(items)
    top1_hits = 0
    cat_hits = 0
    fb_total = 0
    fb_hits = 0
    json_errors = 0
    invalid_clips = 0
    latencies: List[float] = []
    predictions: Dict[str, str] = {}

    for item in items:
        q = item["question"]
        norm_q = router.normalize_text(q)
        t0 = time.perf_counter()

        # Güvenlik ve boş girdi kuralları her iki model için de deterministik uygulanır
        if len(norm_q) < 2 or router._has_prompt_injection(norm_q):
            fb = catalog.get_fallback_clip()
            lat = round((time.perf_counter() - t0) * 1000.0, 2)
            res = {
                "clip_id": fb["clip_id"],
                "category": fb["category"],
                "confidence": 1.0,
                "reason": "Güvenlik veya boş girdi kuralı tetiklendi.",
                "fallback": True,
                "latency_ms": lat,
            }
        else:
            try:
                raw_out = invoke_fn(q, model_name)
                lat = round((time.perf_counter() - t0) * 1000.0, 2)
                res, j_err, c_err = validate_model_output(raw_out, lat)
                if j_err:
                    json_errors += 1
                if c_err:
                    invalid_clips += 1
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, socket.timeout):
                lat = round((time.perf_counter() - t0) * 1000.0, 2)
                fb = catalog.get_fallback_clip()
                res = {
                    "clip_id": fb["clip_id"],
                    "category": fb["category"],
                    "confidence": 0.4,
                    "reason": "API bağlantı veya zaman aşımı hatası; güvenli fallback.",
                    "fallback": True,
                    "latency_ms": lat,
                }
            except (json.JSONDecodeError, ValueError, TypeError, KeyError):
                lat = round((time.perf_counter() - t0) * 1000.0, 2)
                json_errors += 1
                fb = catalog.get_fallback_clip()
                res = {
                    "clip_id": fb["clip_id"],
                    "category": fb["category"],
                    "confidence": 0.4,
                    "reason": "Bozuk model çıktısı; güvenli fallback.",
                    "fallback": True,
                    "latency_ms": lat,
                }

        latencies.append(float(res["latency_ms"]))
        predictions[item["id"]] = res["clip_id"]

        if res["clip_id"] == item["expected_clip_id"]:
            top1_hits += 1
        if res["category"] == item["category"]:
            cat_hits += 1
        if item["expected_fallback"]:
            fb_total += 1
            if res["fallback"] and res["clip_id"] == "FALLBACK_01":
                fb_hits += 1

    def pct(n: int, d: int) -> float:
        return round((n / d * 100.0) if d else 0.0, 2)

    return {
        "model": model_name,
        "total": total,
        "top1_acc": pct(top1_hits, total),
        "cat_acc": pct(cat_hits, total),
        "avg_latency_ms": round((sum(latencies) / len(latencies)) if latencies else 0.0, 2),
        "p95_latency_ms": round(percentile(latencies, 0.95), 2),
        "json_errors": json_errors,
        "invalid_clips": invalid_clips,
        "fb_acc": pct(fb_hits, fb_total),
        "predictions": predictions,
    }


def compute_differences(
    items: List[Dict[str, Any]],
    res_a: Dict[str, Any],
    res_b: Dict[str, Any],
) -> List[Dict[str, str]]:
    diffs: List[Dict[str, str]] = []
    for item in items:
        qid = item["id"]
        pred_a = res_a["predictions"].get(qid, "")
        pred_b = res_b["predictions"].get(qid, "")
        if pred_a != pred_b:
            diffs.append({
                "id": qid,
                "question": item["question"],
                "expected": item["expected_clip_id"],
                "model_a": pred_a,
                "model_b": pred_b,
            })
    return diffs


def render_differential_markdown(
    model_a: str,
    model_b: str,
    res_a: Dict[str, Any] | None,
    res_b: Dict[str, Any] | None,
    diffs: List[Dict[str, str]],
    status_note: str,
) -> str:
    def fmt(res: Dict[str, Any] | None, key: str, suffix: str = "") -> str:
        if res is None:
            return "Henüz ölçülmedi"
        return f"{res[key]}{suffix}"

    lines = [
        "# Diferansiyel Eval Raporu (`differential_eval.md`) — Bonus +10",
        "",
        f"- **Model A (`OPENROUTER_MODEL_A`):** `{model_a}`",
        f"- **Model B (`OPENROUTER_MODEL_B`):** `{model_b}`",
        f"- **Durum:** {status_note}",
        "",
        "## Model Karşılaştırma Tablosu",
        "| Metrik | Model A | Model B |",
        "|---|---|---|",
        f"| Top-1 Accuracy | {fmt(res_a, 'top1_acc', '%')} | {fmt(res_b, 'top1_acc', '%')} |",
        f"| Kategori doğruluğu | {fmt(res_a, 'cat_acc', '%')} | {fmt(res_b, 'cat_acc', '%')} |",
        f"| Ortalama gecikme | {fmt(res_a, 'avg_latency_ms', ' ms')} | {fmt(res_b, 'avg_latency_ms', ' ms')} |",
        f"| p95 gecikme | {fmt(res_a, 'p95_latency_ms', ' ms')} | {fmt(res_b, 'p95_latency_ms', ' ms')} |",
        f"| JSON hataları | {fmt(res_a, 'json_errors')} | {fmt(res_b, 'json_errors')} |",
        f"| Geçersiz `clip_id` | {fmt(res_a, 'invalid_clips')} | {fmt(res_b, 'invalid_clips')} |",
        f"| Fallback başarısı | {fmt(res_a, 'fb_acc', '%')} | {fmt(res_b, 'fb_acc', '%')} |",
        "",
        "## İki Modelin Farklı Klip Seçtiği Sorular",
    ]
    if res_a is None or res_b is None:
        lines.append("- *Canlı karşılaştırma henüz çalıştırılmadığı için fark listesi boş.*")
    elif not diffs:
        lines.append("- İki model tüm sorularda aynı klip kararını verdi.")
    else:
        lines.append("| Soru ID | Beklenen | Model A | Model B | Soru |")
        lines.append("|---|---|---|---|---|")
        for d in diffs:
            lines.append(f"| {d['id']} | `{d['expected']}` | `{d['model_a']}` | `{d['model_b']}` | {d['question']} |")

    return "\n".join(lines) + "\n"


def can_run_live_eval() -> Tuple[bool, str]:
    live_flag = os.environ.get("RUN_LIVE_DIFFERENTIAL_EVAL", "").strip().lower() == "true"
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    has_key = bool(api_key and api_key != "your_openrouter_api_key_here")
    if not live_flag:
        return False, "RUN_LIVE_DIFFERENTIAL_EVAL=true ayarlı değil; maliyet koruması nedeniyle canlı API çağrısı yapılmadı."
    if not has_key:
        return False, "OPENROUTER_API_KEY tanımlı değil; canlı API çağrısı çalıştırılmadı."
    return True, "Canlı diferansiyel eval çalıştırıldı."


def main() -> int:
    model_a = os.environ.get("OPENROUTER_MODEL_A", DEFAULT_MODEL_A).strip() or DEFAULT_MODEL_A
    model_b = os.environ.get("OPENROUTER_MODEL_B", DEFAULT_MODEL_B).strip() or DEFAULT_MODEL_B
    allowed, reason = can_run_live_eval()

    if not allowed:
        md = render_differential_markdown(model_a, model_b, None, None, [], reason)
        DIFF_REPORT_PATH.write_text(md, encoding="utf-8")
        print(f"[BİLGİ] {reason}")
        print(f"Rapor güncellendi: {DIFF_REPORT_PATH}")
        return 0

    items = load_golden_eval()
    api_key = os.environ["OPENROUTER_API_KEY"].strip()
    _, _, timeout_ms = router._get_env_config()

    def live_invoke(q: str, model_name: str) -> Dict[str, Any]:
        return router._call_openrouter(q, api_key, model_name, timeout_ms)

    res_a = evaluate_model(model_a, items, live_invoke)
    res_b = evaluate_model(model_b, items, live_invoke)
    diffs = compute_differences(items, res_a, res_b)
    md = render_differential_markdown(model_a, model_b, res_a, res_b, diffs, reason)
    DIFF_REPORT_PATH.write_text(md, encoding="utf-8")
    print(f"[OK] Canlı diferansiyel eval tamamlandı. Farklı seçimler: {len(diffs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
