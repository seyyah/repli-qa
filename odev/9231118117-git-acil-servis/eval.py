"""Altın eval setini deterministik router üzerinde çalıştırır."""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from router import route
from catalog import CLIPS


def percentile_95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[math.ceil(len(ordered) * 0.95) - 1]


def evaluate(cases: list[dict]) -> dict:
    results = []
    categories = defaultdict(lambda: [0, 0])
    for case in cases:
        decision = route(case["query"])
        correct = decision["clip_id"] == case["expected_clip"]
        categories[case["expected_category"]][0] += int(decision["category"] == case["expected_category"])
        categories[case["expected_category"]][1] += 1
        results.append({"id": case["id"], "correct": correct, "expected": case["expected_clip"], "actual": decision["clip_id"], "latency_ms": decision["latency_ms"]})
    return {
        "total": len(results),
        "correct": sum(item["correct"] for item in results),
        "top1_percent": round(100 * sum(item["correct"] for item in results) / len(results), 2),
        "p95_latency_ms": percentile_95([item["latency_ms"] for item in results]),
        "categories": {name: round(100 * won / total, 2) for name, (won, total) in categories.items()},
        "errors": [item for item in results if not item["correct"]],
        "invalid_clip_percent": round(100 * sum(item["actual"] not in CLIPS for item in results) / len(results), 2),
    }


def render_report(metrics: dict) -> str:
    category_rows = "\n".join(f"| {name} | %{score:.2f} |" for name, score in metrics["categories"].items())
    errors = "Yok." if not metrics["errors"] else "\n".join(f"- {item['id']}: beklenen `{item['expected']}`, gelen `{item['actual']}`" for item in metrics["errors"])
    return f"""# Git Acil Servisi Eval Raporu

- Tarihsel veri yerine yerel, deterministik router ölçüldü.
- Top-1 doğruluk: **%{metrics['top1_percent']:.2f}** ({metrics['correct']}/{metrics['total']})
- p95 gecikme: **{metrics['p95_latency_ms']:.3f} ms**
- Geçersiz clip_id: **%{metrics['invalid_clip_percent']:.2f}**

| Kategori | Doğruluk |
|---|---:|
{category_rows}

## Hata analizi

{errors}
"""


if __name__ == "__main__":
    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    metrics = evaluate(cases)
    (ROOT / "eval_report.md").write_text(render_report(metrics), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
