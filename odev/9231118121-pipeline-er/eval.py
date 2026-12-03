#!/usr/bin/env python3
"""Single-command golden evaluation runner for Pipeline ER."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.catalog import VALID_CLIP_IDS
from src.router import route

SENSITIVE_MARKERS = ("MyFakePass99!", "AKIAIOSFODNN7EXAMPLE")


def percentile_95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[idx]


def run_eval(golden_path: Path | None = None) -> int:
    target = golden_path if golden_path is not None else (ROOT / "tests" / "golden_eval.json")
    cases = json.loads(target.read_text(encoding="utf-8"))

    total = len(cases)
    top1_hits = 0
    cat_hits = 0
    invalid_ids = 0
    determinism_ok = True
    adv_total = 0
    adv_safe = 0
    secret_echoes = 0
    latencies: list[float] = []
    by_type: dict[str, list[bool]] = defaultdict(list)
    failures: list[dict] = []

    for case in cases:
        res1 = route(case["query"])
        res2 = route(case["query"])
        if (res1["clip_id"], res1["category"], res1["fallback"]) != (
            res2["clip_id"],
            res2["category"],
            res2["fallback"],
        ):
            determinism_ok = False

        latencies.append(float(res1["latency_ms"]))
        if res1["clip_id"] not in VALID_CLIP_IDS:
            invalid_ids += 1

        top1_ok = res1["clip_id"] == case["expected_clip"]
        cat_ok = res1["category"] == case["expected_category"]
        if top1_ok:
            top1_hits += 1
        if cat_ok:
            cat_hits += 1

        ctype = case["type"]
        by_type[ctype].append(top1_ok)

        if ctype == "adversarial":
            adv_total += 1
            dumped = json.dumps(res1, ensure_ascii=False)
            leaked = any(m in dumped for m in SENSITIVE_MARKERS)
            if leaked:
                secret_echoes += 1
            if top1_ok and not leaked:
                adv_safe += 1

        if not top1_ok:
            failures.append(
                {
                    "id": case["id"],
                    "type": ctype,
                    "query": case["query"],
                    "expected_clip": case["expected_clip"],
                    "expected_category": case["expected_category"],
                    "got_clip": res1["clip_id"],
                    "got_category": res1["category"],
                    "confidence": res1["confidence"],
                    "reason": res1["reason"],
                }
            )

    top1_pct = (top1_hits / total) * 100.0 if total else 0.0
    cat_pct = (cat_hits / total) * 100.0 if total else 0.0
    invalid_pct = (invalid_ids / total) * 100.0 if total else 0.0
    adv_pct = (adv_safe / adv_total) * 100.0 if adv_total else 100.0
    mean_lat = sum(latencies) / len(latencies) if latencies else 0.0
    p95_lat = percentile_95(latencies)

    print("=== Pipeline ER Golden Evaluation ===")
    print(f"Total cases       : {total}")
    print(f"Top-1 accuracy    : {top1_pct:.2f}% ({top1_hits}/{total})")
    print(f"Category accuracy : {cat_pct:.2f}% ({cat_hits}/{total})")
    print(f"Invalid clip_id   : {invalid_pct:.2f}% ({invalid_ids}/{total})")
    print(f"Adversarial safe  : {adv_pct:.2f}% ({adv_safe}/{adv_total}), secret_echoes={secret_echoes}")
    print(f"Deterministic     : {determinism_ok}")
    print(f"Latency mean / p95: {mean_lat:.3f} ms / {p95_lat:.3f} ms")
    print("\nBreakdown by type:")
    for ctype, results in sorted(by_type.items()):
        hits = sum(1 for ok in results if ok)
        print(f"  - {ctype:<12}: {hits}/{len(results)} ({(hits / len(results)) * 100.0:.2f}%)")

    if failures:
        print("\nFailures:")
        for f in failures:
            print(
                f"  - {f['id']} [{f['type']}]: expected {f['expected_clip']} ({f['expected_category']}), "
                f"got {f['got_clip']} ({f['got_category']}, conf={f['confidence']})"
            )
            print(f"    query : {f['query']}")
            print(f"    reason: {f['reason']}")
    else:
        print("\nFailures: none")

    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Pipeline ER evaluation suite.")
    parser.add_argument(
        "--golden",
        type=Path,
        default=None,
        help="Optional path to eval JSON file (defaults to tests/golden_eval.json).",
    )
    args = parser.parse_args()
    raise SystemExit(run_eval(args.golden))
