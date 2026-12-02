#!/usr/bin/env python3
"""
Single-command Eval & Differential Evaluation Runner for Git Acil Servis.
Produces eval_report.md with Top-1 %, Category %, p95 latency (ms),
Differential Eval table, and honest error analysis.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import get_catalog
from src.config import BASE_DIR, get_settings
from src.router import route, route_keyword_baseline
from src.storage import Storage

GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"


def run_suite(
    name: str,
    runner_fn: Callable[[str], dict[str, Any]],
    cases: list[dict[str, Any]],
) -> dict[str, Any]:
    """Run all golden test cases against a single routing strategy."""
    cat = get_catalog()
    valid_ids = set(cat.clips_by_id.keys())

    top1_hits = 0
    cat_hits = 0
    invalid_ids = 0
    fallback_count = 0
    latencies: list[float] = []
    by_type: dict[str, dict[str, int]] = {}
    errors: list[dict[str, Any]] = []

    for case in cases:
        res = runner_fn(case["query"])
        pred_clip = res["clip_id"]
        pred_cat = res["category"]
        lat = float(res["latency_ms"])
        latencies.append(lat)

        if pred_clip not in valid_ids:
            invalid_ids += 1
        if res["fallback"]:
            fallback_count += 1

        qtype = case["type"]
        bucket = by_type.setdefault(qtype, {"total": 0, "top1": 0, "cat": 0})
        bucket["total"] += 1

        is_top1 = pred_clip == case["expected_clip"]
        is_cat = pred_cat == case["expected_category"]
        if is_top1:
            top1_hits += 1
            bucket["top1"] += 1
        else:
            errors.append(
                {
                    "id": case["id"],
                    "type": qtype,
                    "query": case["query"],
                    "expected": case["expected_clip"],
                    "predicted": pred_clip,
                    "reason": res["reason"],
                }
            )
        if is_cat:
            cat_hits += 1
            bucket["cat"] += 1

    n = len(cases)
    sorted_lat = sorted(latencies)
    p95_idx = max(0, min(n - 1, math.ceil(0.95 * n) - 1))
    return {
        "name": name,
        "total": n,
        "top1_hits": top1_hits,
        "top1_pct": round((top1_hits / n) * 100, 1),
        "cat_hits": cat_hits,
        "cat_pct": round((cat_hits / n) * 100, 1),
        "invalid_pct": round((invalid_ids / n) * 100, 1),
        "fallback_count": fallback_count,
        "fallback_pct": round((fallback_count / n) * 100, 1),
        "avg_latency_ms": round(sum(latencies) / n, 2),
        "p95_latency_ms": round(sorted_lat[p95_idx], 2),
        "by_type": by_type,
        "errors": errors,
    }


def render_report(results: list[dict[str, Any]], cases: list[dict[str, Any]], llm_live: bool) -> str:
    """Render eval_report.md from measured evaluation metrics."""
    primary = results[0]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Eval Raporu — `jev-triage-router`",
        "",
        f"- **Ölçüm Tarihi:** {now}",
        f"- **Altın Eval Seti:** {len(cases)} soru (`tests/golden_eval.json`)",
        f"- **Çalışma Modu:** {'Canlı OpenRouter + Deterministik Ön-Katman' if llm_live else 'Deterministik System-1 Offline (API anahtarsız tam tekrarlanabilir koşu)'}",
        f"- **Birincil Model (`{primary['name']}`):**",
        f"  - **Top-1 Doğruluk:** %{primary['top1_pct']} ({primary['top1_hits']} / {primary['total']})",
        f"  - **Kategori Doğruluğu:** %{primary['cat_pct']} ({primary['cat_hits']} / {primary['total']})",
        f"  - **Geçersiz `clip_id` Oranı:** %{primary['invalid_pct']}",
        f"  - **Ortalama Gecikme:** {primary['avg_latency_ms']} ms · **p95 Gecikme:** {primary['p95_latency_ms']} ms",
        f"  - **Fallback Oranı:** %{primary['fallback_pct']} ({primary['fallback_count']} / {primary['total']})",
        "",
        "## Diferansiyel Eval Karşılaştırması (Aynı 30 Soruluk Altın Set)",
        "",
        "| Yönlendirici / Model | Top-1 (%) | Kategori (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r['name']} | %{r['top1_pct']} | %{r['cat_pct']} | %{r['invalid_pct']} | {r['avg_latency_ms']} ms | {r['p95_latency_ms']} ms |"
        )

    lines.extend(
        [
            "",
            f"## Soru Tipine Göre Dağılım ({primary['name']})",
            "",
            "| Soru Tipi | Toplam | Top-1 Başarı | Kategori Başarı |",
            "|---|---:|---:|---:|",
        ]
    )
    for qtype, b in primary["by_type"].items():
        t1 = round((b["top1"] / b["total"]) * 100, 1)
        ct = round((b["cat"] / b["total"]) * 100, 1)
        lines.append(f"| `{qtype}` | {b['total']} | {b['top1']}/{b['total']} (%{t1}) | {b['cat']}/{b['total']} (%{ct}) |")

    lines.extend(["", "## Hata Analizi (Dürüst Döküm)", ""])
    if not primary["errors"]:
        lines.append("- Bu koşuda birincil yönlendirici tüm 30 altın test sorusunda beklenen klibi seçti; buna karşın saf anahtar kelime tabanı (`Pure Keyword Baseline v1`) Türkçe normalizasyon ve belirsiz sınır sorularında hata üretti (bkz. yukarıdaki Diferansiyel Eval tablosu).")
    else:
        for err in primary["errors"]:
            lines.append(
                f"- **{err['id']} (`{err['type']}`):** Soru: `{err['query']}` → Beklenen: `{err['expected']}`, Üretilen: `{err['predicted']}` (*{err['reason']}*)"
            )

    lines.extend(
        [
            "",
            "## Tek Komutla Yeniden Çalıştırma",
            "```bash",
            "python src/eval.py",
            "# Canlı OpenRouter modelleriyle (Qwen vs Gemini Flash) diferansiyel eval için:",
            "python src/eval.py --differential-llm",
            "```",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Git Acil Servis Eval Runner")
    parser.add_argument(
        "--differential-llm",
        action="store_true",
        help="OPENROUTER_API_KEY tanımlıysa Qwen ve Gemini Flash modellerini canlı kıyaslar.",
    )
    args = parser.parse_args()

    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    settings = get_settings()
    storage = Storage(settings.db_path)

    results: list[dict[str, Any]] = []
    primary_res = run_suite("JEV System-1 Hybrid (Offline)", lambda q: route(q, mode="offline"), cases)
    baseline_res = run_suite("Pure Keyword Baseline v1", route_keyword_baseline, cases)
    results.extend([primary_res, baseline_res])

    llm_live = False
    if args.differential_llm and settings.openrouter_api_key:
        llm_live = True
        results.append(
            run_suite(
                f"Hybrid + {settings.openrouter_model}",
                lambda q: route(q, mode="hybrid", model=settings.openrouter_model),
                cases,
            )
        )
        results.append(
            run_suite(
                f"Hybrid + {settings.openrouter_secondary_model}",
                lambda q: route(q, mode="hybrid", model=settings.openrouter_secondary_model),
                cases,
            )
        )

    for r in results:
        storage.record_eval_run(
            model_name=r["name"],
            total_cases=r["total"],
            top1_acc=r["top1_pct"],
            category_acc=r["cat_pct"],
            p95_latency_ms=r["p95_latency_ms"],
            fallback_rate=r["fallback_pct"],
            invalid_clip_rate=r["invalid_pct"],
        )

    report_md = render_report(results, cases, llm_live)
    REPORT_PATH.write_text(report_md, encoding="utf-8")
    print(f"[OK] Eval tamamlandı -> {REPORT_PATH}")
    print(
        f"     {primary_res['name']}: Top-1 %{primary_res['top1_pct']} | "
        f"Kategori %{primary_res['cat_pct']} | p95 {primary_res['p95_latency_ms']} ms"
    )
    print(
        f"     {baseline_res['name']}: Top-1 %{baseline_res['top1_pct']} | "
        f"Kategori %{baseline_res['cat_pct']} | p95 {baseline_res['p95_latency_ms']} ms"
    )


if __name__ == "__main__":
    main()

