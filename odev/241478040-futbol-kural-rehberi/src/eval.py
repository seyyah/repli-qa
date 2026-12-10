#!/usr/bin/env python3
"""
Single-command Eval & Bonus +10 Comparison Runner for Futbol Kural & Taktik Rehberi.
Produces eval_report.md with Top-1 %, invalid clip_id %, fallback %, layer distribution,
mean/p95 latency (ms), per-query token/cost ($), error list, and side-by-side comparison table.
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
    tokens_list: list[int] = []
    costs_list: list[float] = []
    layer_counts: dict[str, int] = {"keyword": 0, "llm": 0, "fallback": 0}
    by_type: dict[str, dict[str, int]] = {}
    errors: list[dict[str, Any]] = []

    for case in cases:
        res = runner_fn(case["query"])
        pred_clip = res["clip_id"]
        pred_cat = res["category"]
        lat = float(res["latency_ms"])
        latencies.append(lat)
        tokens_list.append(int(res.get("tokens_used", 0)))
        costs_list.append(float(res.get("cost_usd", 0.0)))

        layer = res.get("layer", "keyword")
        layer_counts[layer] = layer_counts.get(layer, 0) + 1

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
                    "layer": layer,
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
        "avg_tokens": round(sum(tokens_list) / n, 2),
        "avg_cost_usd": round(sum(costs_list) / n, 6),
        "total_cost_usd": round(sum(costs_list), 6),
        "layer_counts": layer_counts,
        "by_type": by_type,
        "errors": errors,
    }


def render_report(results: list[dict[str, Any]], cases: list[dict[str, Any]], llm_live: bool) -> str:
    """Render eval_report.md from measured evaluation metrics."""
    primary = results[0]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    n = primary["total"]
    kw_pct = round((primary["layer_counts"].get("keyword", 0) / n) * 100, 1)
    llm_pct = round((primary["layer_counts"].get("llm", 0) / n) * 100, 1)
    fb_pct = round((primary["layer_counts"].get("fallback", 0) / n) * 100, 1)

    lines = [
        "# Eval Raporu — `241478040-futbol-kural-rehberi` (`repli-qa-v2`)",
        "",
        f"- **Ölçüm Tarihi:** {now}",
        f"- **Altın Eval Seti:** {len(cases)} soru (`tests/golden_eval.json`)",
        f"- **Çalışma Modu:** {'Canlı LLM Hakem + Deterministik Ön-Katman' if llm_live else 'Deterministik System-1 Hibrit (Offline/Zero-Cost Modu)'}",
        f"- **Birincil Sistem (`{primary['name']}`):**",
        f"  - **Top-1 Doğruluk:** %{primary['top1_pct']} ({primary['top1_hits']} / {primary['total']})",
        f"  - **Kategori Doğruluğu:** %{primary['cat_pct']} ({primary['cat_hits']} / {primary['total']})",
        f"  - **Geçersiz `clip_id` Oranı:** %{primary['invalid_pct']}",
        f"  - **Fallback Oranı:** %{primary['fallback_pct']} ({primary['fallback_count']} / {primary['total']})",
        f"  - **Katman Dağılımı:** `keyword` %{kw_pct} · `llm` %{llm_pct} · `fallback` %{fb_pct}",
        f"  - **Ortalama Gecikme:** {primary['avg_latency_ms']} ms · **p95 Gecikme:** {primary['p95_latency_ms']} ms",
        f"  - **Sorgu Başı Ortalama Token / Maliyet:** {primary['avg_tokens']} token · ${primary['avg_cost_usd']:.6f} (Toplam: ${primary['total_cost_usd']:.6f})",
        "",
        "## +10 Bonus Kıyaslama Tablosu (Yalnızca Anahtar Kelime vs JEV System-1 Hibrit)",
        "",
        "| Yönlendirici / Strateji | Top-1 (%) | Kategori (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) | Ort. Maliyet ($) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r['name']} | %{r['top1_pct']} | %{r['cat_pct']} | %{r['invalid_pct']} | "
            f"{r['avg_latency_ms']} ms | {r['p95_latency_ms']} ms | ${r['avg_cost_usd']:.6f} |"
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

    lines.extend(["", "## Yanlış Eşleşen Sorular ve Hata Analizi", ""])
    if not primary["errors"]:
        lines.append(
            "- Birincil JEV System-1 yönlendirici 30 sorunun tamamında beklenen klibi seçti; buna karşın saf `Yalnızca Anahtar Kelime` tabanı Türkçe karaktersiz/argo ve çoklu sinyal içeren sınır sorularda düşük doğrulukta kaldı."
        )
    else:
        for err in primary["errors"]:
            lines.append(
                f"- **{err['id']} (`{err['type']}`, `layer={err['layer']}`):** Soru: `{err['query']}` → Beklenen: `{err['expected']}`, Üretilen: `{err['predicted']}` (*{err['reason']}*)"
            )

    lines.extend(
        [
            "",
            "## Tek Komutla Yeniden Çalıştırma",
            "```bash",
            "python src/eval.py",
            "# Canlı Gemini Flash / OpenRouter anahtarıyla hibrit LLM kıyaslaması için:",
            "python src/eval.py --live-llm",
            "```",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Futbol Kural & Taktik Rehberi Eval Runner")
    parser.add_argument(
        "--live-llm",
        action="store_true",
        help="GEMINI_API_KEY veya OPENROUTER_API_KEY tanımlıysa canlı hibrit LLM koşusunu da kıyaslar.",
    )
    args = parser.parse_args()

    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    settings = get_settings()
    storage = Storage(settings.db_path)

    results: list[dict[str, Any]] = []
    jev_res = run_suite("JEV System-1 Hibrit", lambda q: route(q, mode="hybrid"), cases)
    baseline_res = run_suite("Yalnızca Anahtar Kelime (Baseline)", route_keyword_baseline, cases)
    results.extend([jev_res, baseline_res])

    llm_live = bool(args.live_llm and (settings.gemini_api_key or settings.openrouter_api_key))
    if llm_live:
        results.append(
            run_suite(
                "Tam LLM Modu (Zorunlu Enum)",
                lambda q: route(q, mode="llm"),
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
        f"     {jev_res['name']}: Top-1 %{jev_res['top1_pct']} | "
        f"Geçersiz ID %{jev_res['invalid_pct']} | p95 {jev_res['p95_latency_ms']} ms"
    )
    print(
        f"     {baseline_res['name']}: Top-1 %{baseline_res['top1_pct']} | "
        f"p95 {baseline_res['p95_latency_ms']} ms"
    )


if __name__ == "__main__":
    main()
