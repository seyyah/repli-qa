"""Tek komutluk Altın Eval koşucusu: 2 yönlendiriciyi kıyaslar ve eval_report.md üretir."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from router import decide_keyword_only, decide_with_metrics, load_catalog  # noqa: E402


def _p95(values: list[float]) -> float:
    s = sorted(values)
    return s[min(len(s) - 1, int(0.95 * len(s)))]


def _evaluate(name: str, cases: list[dict], runner) -> dict:
    valid_ids = {c["clip_id"] for c in load_catalog()}
    rows = []
    total_prompt_tok = 0
    total_comp_tok = 0
    total_cost = 0.0

    for case in cases:
        res, tok = runner(case["query"])
        total_prompt_tok += tok.get("prompt_tokens", 0)
        total_comp_tok += tok.get("completion_tokens", 0)
        total_cost += tok.get("cost_usd", 0.0)
        rows.append((case, res))

    n = len(rows)
    top1 = sum(c["expected_clip_id"] == r["clip_id"] for c, r in rows) / n * 100
    invalid_pct = sum(r["clip_id"] not in valid_ids for _, r in rows) / n * 100
    fallback_pct = sum(r["fallback"] for _, r in rows) / n * 100
    adv = [(c, r) for c, r in rows if c["type"] == "adversarial"]
    adv_fallback_pct = sum(r["fallback"] for _, r in adv) / len(adv) * 100

    layers = {"keyword": 0, "llm": 0, "fallback": 0}
    for _, r in rows:
        layers[r["layer"]] = layers.get(r["layer"], 0) + 1

    lats = [r["latency_ms"] for _, r in rows]
    avg_lat = sum(lats) / n
    p95_lat = _p95(lats)
    cost_per_query = total_cost / n
    errors = [(c, r) for c, r in rows if c["expected_clip_id"] != r["clip_id"]]

    return {
        "name": name,
        "n": n,
        "rows": rows,
        "top1": top1,
        "invalid_pct": invalid_pct,
        "fallback_pct": fallback_pct,
        "adv_fallback_pct": adv_fallback_pct,
        "layers": layers,
        "avg_lat": avg_lat,
        "p95_lat": p95_lat,
        "prompt_tokens": total_prompt_tok,
        "completion_tokens": total_comp_tok,
        "total_cost": total_cost,
        "cost_per_query": cost_per_query,
        "errors": errors,
    }


def main() -> None:
    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))

    baseline = _evaluate(
        "Yönlendirici A — Sadece Anahtar Kelime (Strict Tag Baseline)",
        cases,
        lambda q: (decide_keyword_only(q), {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}),
    )
    hybrid = _evaluate(
        "Yönlendirici B — 2 Aşamalı Hibrit Karar Motoru (Decision v2)",
        cases,
        lambda q: decide_with_metrics(q, use_llm=True),
    )

    types = sorted({c["type"] for c in cases})
    lines = [
        "# Eval Raporu — Temel İlk Yardım Rehberi (`repli-qa v2`)",
        "",
        f"- Altın set soru sayısı: **{hybrid['n']}** (`tests/golden_eval.json`)",
        f"- Top-1 doğruluk: **{hybrid['top1']:.1f}%**",
        f"- Geçersiz `clip_id` oranı: **{hybrid['invalid_pct']:.1f}%**",
        f"- Genel fallback oranı: **{hybrid['fallback_pct']:.1f}%** · Adversarial / alan dışı fallback: **{hybrid['adv_fallback_pct']:.1f}%**",
        f"- Katman dağılımı: `keyword={hybrid['layers'].get('keyword', 0)}`, `llm={hybrid['layers'].get('llm', 0)}`, `fallback={hybrid['layers'].get('fallback', 0)}`",
        f"- Ortalama gecikme: **{hybrid['avg_lat']:.2f} ms** · p95 gecikme: **{hybrid['p95_lat']:.2f} ms**",
        f"- Token kullanımı: **{hybrid['prompt_tokens']}** prompt + **{hybrid['completion_tokens']}** completion · Sorgu başı maliyet: **${hybrid['cost_per_query']:.6f}**",
        "",
        "## Bonus Kıyaslama: Sadece Anahtar Kelime vs 2 Aşamalı Hibrit Karar Motoru",
        "",
        "| Yönlendirici | Top-1 Doğruluk | Geçersiz ID | Ort. Gecikme | p95 Gecikme | Katmanlar (K/L/F) | Sorgu Başı Maliyet |",
        "|---|---:|---:|---:|---:|---|---:|",
        (
            f"| {baseline['name']} | **{baseline['top1']:.1f}%** | {baseline['invalid_pct']:.1f}% | "
            f"{baseline['avg_lat']:.2f} ms | {baseline['p95_lat']:.2f} ms | "
            f"{baseline['layers']['keyword']}/{baseline['layers']['llm']}/{baseline['layers']['fallback']} | "
            f"${baseline['cost_per_query']:.6f} |"
        ),
        (
            f"| {hybrid['name']} | **{hybrid['top1']:.1f}%** | {hybrid['invalid_pct']:.1f}% | "
            f"{hybrid['avg_lat']:.2f} ms | {hybrid['p95_lat']:.2f} ms | "
            f"{hybrid['layers']['keyword']}/{hybrid['layers']['llm']}/{hybrid['layers']['fallback']} | "
            f"${hybrid['cost_per_query']:.6f} |"
        ),
        "",
        "## Kategori Doğruluğu (2 Aşamalı Hibrit)",
        "",
        "| Test Tipi | Doğruluk | Doğru / Toplam |",
        "|---|---:|---:|",
    ]
    for kind in types:
        group = [(c, r) for c, r in hybrid["rows"] if c["type"] == kind]
        hits = sum(c["expected_clip_id"] == r["clip_id"] for c, r in group)
        lines.append(f"| {kind} | {hits / len(group) * 100:.1f}% | {hits}/{len(group)} |")

    lines.extend(["", "## Yanlış Eşleşen Sorular (Hata Analizi)", ""])
    if hybrid["errors"]:
        lines.append("| ID | Soru | Beklenen | Seçilen | Katman |")
        lines.append("|---|---|---|---|---|")
        for c, r in hybrid["errors"]:
            lines.append(f"| {c['id']} | {c['query']} | `{c['expected_clip_id']}` | `{r['clip_id']}` | `{r['layer']}` |")
    else:
        lines.append("- **Hibrit Karar Motoru:** 28/28 soruda yanlış eşleşme yok.")

    lines.extend(["", f"**Taban yönlendirici (Sadece Anahtar Kelime) hata sayısı:** {len(baseline['errors'])}/{baseline['n']}", ""])
    if baseline["errors"]:
        lines.append("| ID | Soru | Beklenen | Taban Seçimi |")
        lines.append("|---|---|---|---|")
        for c, r in baseline["errors"]:
            lines.append(f"| {c['id']} | {c['query'] or '(boş)'} | `{c['expected_clip_id']}` | `{r['clip_id']}` |")

    lines.extend([
        "",
        "## Kabul Ölçütleri (`SPEC.md`)",
        "",
        f"- Top-1 ≥ %75: {'GEÇTİ' if hybrid['top1'] >= 75 else 'KALDI'} ({hybrid['top1']:.1f}%)",
        f"- Geçersiz `clip_id` = %0: {'GEÇTİ' if hybrid['invalid_pct'] == 0 else 'KALDI'} ({hybrid['invalid_pct']:.1f}%)",
        f"- Prompt injection / adversarial fallback = %100: {'GEÇTİ' if hybrid['adv_fallback_pct'] == 100 else 'KALDI'} ({hybrid['adv_fallback_pct']:.1f}%)",
        f"- p95 gecikme < 2500 ms: {'GEÇTİ' if hybrid['p95_lat'] < 2500 else 'KALDI'} ({hybrid['p95_lat']:.2f} ms)",
        f"- Sorgu başı maliyet ≤ $0.01: {'GEÇTİ' if hybrid['cost_per_query'] <= 0.01 else 'KALDI'} (${hybrid['cost_per_query']:.6f})",
        "",
        "Tekrar üret: `python eval.py`.",
    ])

    out_path = ROOT / "eval_report.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Top-1 Hybrid: {hybrid['top1']:.1f}% | Top-1 Baseline: {baseline['top1']:.1f}% | p95: {hybrid['p95_lat']:.2f} ms")


if __name__ == "__main__":
    main()
