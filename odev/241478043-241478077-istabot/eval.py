#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tek komutluk Altın Eval Koşucusu (`tests/golden_eval.json` -> `eval_report.md`).

Kullanım:
  python eval.py
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from router import CATALOG, route  # noqa: E402


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return ordered[idx]


def run_eval() -> dict:
    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    total = len(cases)
    top1_hits = 0
    cat_hits = 0
    invalid_ids = 0
    fallback_count = 0
    latencies: list[float] = []
    by_type: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "top1": 0, "cat": 0})
    errors: list[dict] = []

    for item in cases:
        res = route(item["query"], mode="deterministic")
        latencies.append(float(res["latency_ms"]))
        if res["clip_id"] not in CATALOG["by_id"]:
            invalid_ids += 1
        if res["fallback"]:
            fallback_count += 1

        qtype = item["type"]
        by_type[qtype]["total"] += 1

        ok_top1 = res["clip_id"] == item["expected_clip"]
        ok_cat = res["category"] == item["expected_category"]
        if ok_top1:
            top1_hits += 1
            by_type[qtype]["top1"] += 1
        if ok_cat:
            cat_hits += 1
            by_type[qtype]["cat"] += 1

        if not ok_top1:
            errors.append({
                "id": item["id"],
                "type": qtype,
                "query": item["query"],
                "expected": f"{item['expected_clip']} ({item['expected_category']})",
                "got": f"{res['clip_id']} ({res['category']})",
                "reason": res["reason"],
            })

    mean_lat = sum(latencies) / total if total else 0.0
    p95_lat = percentile(latencies, 95)

    return {
        "total": total,
        "top1_hits": top1_hits,
        "top1_pct": round(100.0 * top1_hits / total, 1),
        "cat_hits": cat_hits,
        "cat_pct": round(100.0 * cat_hits / total, 1),
        "invalid_pct": round(100.0 * invalid_ids / total, 1),
        "fallback_count": fallback_count,
        "fallback_pct": round(100.0 * fallback_count / total, 1),
        "mean_ms": round(mean_lat, 2),
        "p95_ms": round(p95_lat, 2),
        "by_type": dict(by_type),
        "errors": errors,
    }


def render_report(summary: dict) -> str:
    lines = [
        "# Eval Raporu — `241478043-241478077-istabot`",
        "",
        f"- **Tarih:** {date.today().isoformat()}",
        "- **Ekip:** Yasemin Artun (`241478043`) · Melike Aydemir (`241478077`)",
        "- **Mod:** JEV System-1 Deterministik Katman (`eval.py`)",
        f"- **Altın Test Seti:** {summary['total']} soru (`tests/golden_eval.json`)",
        f"- **Top-1 Doğruluk:** %{summary['top1_pct']} ({summary['top1_hits']} / {summary['total']}) *(Eşik: ≥ %80)*",
        f"- **Kategori Doğruluğu:** %{summary['cat_pct']} ({summary['cat_hits']} / {summary['total']}) *(Eşik: ≥ %88)*",
        f"- **Geçersiz `clip_id` Oranı:** %{summary['invalid_pct']} *(Eşik: %0.0)*",
        f"- **Ortalama Gecikme:** {summary['mean_ms']} ms · **p95 Gecikme:** {summary['p95_ms']} ms",
        f"- **Güvenli Fallback Oranı:** %{summary['fallback_pct']} ({summary['fallback_count']} / {summary['total']})",
        "",
        "## Soru Tipine Göre Dağılım",
        "",
        "| Soru Tipi | Adet | Top-1 Doğruluk | Kategori Doğruluğu |",
        "|---|---:|---:|---:|",
    ]
    for qtype, stats in summary["by_type"].items():
        t_pct = round(100.0 * stats["top1"] / stats["total"], 1)
        c_pct = round(100.0 * stats["cat"] / stats["total"], 1)
        lines.append(f"| `{qtype}` | {stats['total']} | %{t_pct} ({stats['top1']}/{stats['total']}) | %{c_pct} ({stats['cat']}/{stats['total']}) |")

    lines.extend(["", "## Hata Analizi", ""])
    if not summary["errors"]:
        lines.append("- Altın test setindeki tüm sorular beklenen klip ve kategoriyle eşleşti.")
    else:
        for err in summary["errors"]:
            lines.append(
                f"- **{err['id']} (`{err['type']}`):** `{err['query']}` → "
                f"Beklenen `{err['expected']}`, Gelen `{err['got']}` *(Gerekçe: {err['reason']})*"
            )

    return "\n".join(lines) + "\n"


def main() -> None:
    summary = run_eval()
    REPORT_PATH.write_text(render_report(summary), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["top1_pct"] < 80.0 or summary["invalid_pct"] > 0.0:
        sys.exit(1)


if __name__ == "__main__":
    main()

