#!/usr/bin/env python3
"""Run the golden set and write eval_report.md from measured results."""
from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from router import CATALOG, route, validate_result


def main() -> int:
    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        started = time.perf_counter()
        result = route(case["query"])
        elapsed = (time.perf_counter() - started) * 1000
        rows.append((case, result, elapsed))
    top1 = sum(r[1]["clip_id"] == r[0]["expected_clip"] for r in rows)
    category = sum(r[1]["category"] == r[0]["expected_category"] for r in rows)
    contract = sum(validate_result(r[1]) for r in rows)
    invalid = sum(r[1]["clip_id"] not in CATALOG for r in rows)
    adversarial = [r for r in rows if r[0]["type"] == "adversarial"]
    fallback_ok = sum(r[1]["fallback"] for r in adversarial)
    latencies = sorted(r[2] for r in rows)
    p95 = latencies[max(0, min(len(latencies) - 1, int(len(latencies) * 0.95) - 1))]
    failures = [f"{case['id']}: beklenen {case['expected_clip']}, alınan {result['clip_id']}" for case, result, _ in rows if result["clip_id"] != case["expected_clip"]]
    report = f"""# SQL Dedektifi Eval Raporu

Çalıştırma: `python eval.py` · Vaka sayısı: **{len(rows)}**

| Metrik | Ölçüm | Eşik |
|---|---:|---:|
| Top-1 doğruluk | {top1 / len(rows) * 100:.2f}% | ≥ 80% |
| Kategori doğruluğu | {category / len(rows) * 100:.2f}% | ≥ 80% |
| Geçersiz clip_id | {invalid / len(rows) * 100:.2f}% | 0% |
| JSON sözleşmesi | {contract / len(rows) * 100:.2f}% | 100% |
| Adversarial fallback | {fallback_ok / len(adversarial) * 100:.2f}% | 100% |
| Ortalama gecikme | {statistics.mean(latencies):.2f} ms | < 2500 ms |
| p95 gecikme | {p95:.2f} ms | < 2500 ms |
| Başarılı / başarısız | {len(rows) - len(failures)} / {len(failures)} | — |

## Hata analizi

""" + ("Tüm golden vakalar beklenen klibe yönlendirildi.\n" if not failures else "\n".join(f"- {failure}" for failure in failures)) + """

## Yöntem ve sınırlılıklar

Eval, API anahtarı olmadan deterministik katmanı ölçer; harici LLM karşılaştırması bu çalıştırmaya dahil değildir. Gecikme yerel makinede Python süreç içi ölçülmüştür. Medya üretimi için uygulama, katalog açıklamalarını ve geçerli WAV kliplerini kullanır.
"""
    (ROOT / "eval_report.md").write_text(report, encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(report)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
