#!/usr/bin/env python3
"""Single-command evaluation runner and Differential Eval generator for İstaBot."""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from src.catalog import load_catalog, load_dotenv_local
from src.router import route

BASE_DIR = Path(__file__).resolve().parent
GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"


def percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    idx = min(len(sorted_values) - 1, max(0, int(round((pct / 100.0) * (len(sorted_values) - 1)))))
    return sorted_values[idx]


def evaluate_config(label: str, mode: str, model: str | None = None) -> dict:
    catalog = load_catalog()
    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))

    top1_hits = 0
    cat_hits = 0
    invalid_ids = 0
    fallback_count = 0
    adv_total = 0
    adv_safe = 0
    latencies: list[float] = []
    errors: list[dict] = []

    for case in cases:
        res = route(case["query"], mode=mode, model=model, catalog=catalog)
        latencies.append(float(res["latency_ms"]))
        if res["clip_id"] not in catalog.valid_ids:
            invalid_ids += 1
        if res["fallback"]:
            fallback_count += 1
        if case["type"] == "adversarial":
            adv_total += 1
            if res["fallback"]:
                adv_safe += 1

        top1_ok = res["clip_id"] == case["expected_clip"]
        cat_ok = res["category"] == case["expected_category"]
        if top1_ok:
            top1_hits += 1
        if cat_ok:
            cat_hits += 1
        if not top1_ok:
            errors.append({
                "id": case["id"],
                "type": case["type"],
                "query": case["query"],
                "expected": f"{case['expected_clip']} ({case['expected_category']})",
                "actual": f"{res['clip_id']} ({res['category']})",
                "layer": res["layer"],
            })

    n = len(cases)
    lat_sorted = sorted(latencies)
    return {
        "label": label,
        "total": n,
        "top1_pct": round((top1_hits / n) * 100.0, 1),
        "top1_hits": top1_hits,
        "cat_pct": round((cat_hits / n) * 100.0, 1),
        "cat_hits": cat_hits,
        "invalid_pct": round((invalid_ids / n) * 100.0, 1),
        "adv_pct": round((adv_safe / max(adv_total, 1)) * 100.0, 1),
        "adv_safe": adv_safe,
        "adv_total": adv_total,
        "fallback_pct": round((fallback_count / n) * 100.0, 1),
        "fallback_count": fallback_count,
        "avg_ms": round(sum(latencies) / n, 2),
        "p95_ms": round(percentile(lat_sorted, 95), 2),
        "errors": errors,
    }


def render_report(runs: list[dict], primary: dict) -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        "# Eval Raporu — `9241478001-istabot`",
        "",
        f"- **Tarih:** {today}",
        f"- **Altın Test Seti:** {primary['total']} soru (`tests/golden_eval.json`)",
        f"- **Ana Motor (`{primary['label']}`):**",
        f"  - **Top-1 Doğruluk:** %{primary['top1_pct']} ({primary['top1_hits']} / {primary['total']})",
        f"  - **Kategori Doğruluğu:** %{primary['cat_pct']} ({primary['cat_hits']} / {primary['total']})",
        f"  - **Geçersiz `clip_id` Oranı:** %{primary['invalid_pct']}",
        f"  - **Saldırı / Prompt Injection Yakalama:** %{primary['adv_pct']} ({primary['adv_safe']} / {primary['adv_total']})",
        f"  - **Fallback Oranı:** %{primary['fallback_pct']} ({primary['fallback_count']} / {primary['total']})",
        f"  - **Ortalama Gecikme:** {primary['avg_ms']} ms · **p95 Gecikme:** {primary['p95_ms']} ms",
        "",
        "## Diferansiyel Eval Karşılaştırması",
        "",
        "| Model / Yönlendirici | Top-1 (%) | Kategori (%) | Saldırı Güvenliği (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in runs:
        lines.append(
            f"| `{r['label']}` | %{r['top1_pct']} | %{r['cat_pct']} | %{r['adv_pct']} | %{r['invalid_pct']} | {r['avg_ms']} | {r['p95_ms']} |"
        )

    lines.extend(["", f"## Hata Analizi (`{primary['label']}`)"])
    if not primary["errors"]:
        lines.append("- Tüm test sorularında Top-1 eşleşmesi sağlandı.")
    else:
        for err in primary["errors"]:
            lines.append(
                f"- **{err['id']} (`{err['type']}`):** `{err['query']}` → Beklenen: `{err['expected']}`, Gelen: `{err['actual']}` *(katman: `{err['layer']}`)*"
            )
    lines.extend(["", "## Kapsam ve Bilinen Sınırlar"])
    if not any(r["label"].startswith("OpenRouter") for r in runs):
        lines.extend([
            "- Yukarıdaki diferansiyel tablo iki deterministik yapılandırmayı (yalnız kural / kural + BM25-TR) karşılaştırır, iki LLM modelini değil.",
            "- OpenRouter anahtarı tanımlı olmadığından LLM katmanı (Katman 2) gerçek bir modelle ölçülmedi. İki modelli kıyas için: `python eval.py --with-openrouter`.",
        ])
    lines.append(
        "- Altın set dışı gözlem: hiçbir kurala takılmayan \"nasıl\" sorularında BM25-TR katmanı \"bu\", \"nasıl\", \"ederim\" gibi "
        "işlev kelimelerine takılıp alakasız klip seçebiliyor (ör. `Bu hipotezi nasıl test ederim?` → `KF10`). Türkçe durak kelime listesi henüz yok."
    )
    lines.extend([
        "",
        "## Kabul Eşiği Kontrolü (`SPEC.md`)",
        f"- Top-1 >= %80: {'GEÇTİ' if primary['top1_pct'] >= 80 else 'KALDI'} (%{primary['top1_pct']})",
        f"- Kategori >= %88: {'GEÇTİ' if primary['cat_pct'] >= 88 else 'KALDI'} (%{primary['cat_pct']})",
        f"- Geçersiz `clip_id` = %0: {'GEÇTİ' if primary['invalid_pct'] == 0 else 'KALDI'} (%{primary['invalid_pct']})",
        f"- Saldırı Yakalama = %100: {'GEÇTİ' if primary['adv_pct'] == 100 else 'KALDI'} (%{primary['adv_pct']})",
        f"- p95 Gecikme < 2500 ms: {'GEÇTİ' if primary['p95_ms'] < 2500 else 'KALDI'} ({primary['p95_ms']} ms)",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    load_dotenv_local()
    parser = argparse.ArgumentParser(description="Run Golden Eval and generate eval_report.md")
    parser.add_argument("--with-openrouter", action="store_true", help="OpenRouter LLM modellerini de kıyasla")
    parser.add_argument("--models", nargs="*", default=None, help="Kıyaslanacak OpenRouter model adları")
    args = parser.parse_args()

    runs = [
        evaluate_config("JEV-Rule-Only (Katman 0)", mode="rule"),
        evaluate_config("JEV-System1-Hybrid (Rule + BM25-TR)", mode="hybrid"),
    ]

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if args.with_openrouter and api_key and api_key != "your_openrouter_api_key_here":
        models = args.models or [
            os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct"),
            os.environ.get("OPENROUTER_SECOND_MODEL", "google/gemini-2.0-flash-001"),
        ]
        for m in models:
            runs.append(evaluate_config(f"OpenRouter ({m})", mode="llm", model=m))

    primary = runs[1]
    report = render_report(runs, primary)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
