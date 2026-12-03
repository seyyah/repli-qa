"""Tek komutluk eval koşucusu: python src/eval.py  ->  eval_report.md"""

import argparse
import json
import math
import os
import sys
from datetime import date
from pathlib import Path

from llm import from_env, load_env, make_client
from router import CATALOG, FALLBACK, route

ROOT = Path(__file__).resolve().parent.parent
THRESHOLDS = {"top1": 80.0, "category": 85.0, "invalid": 0.0, "adversarial": 100.0, "repeat": 100.0, "p95": 2500.0}


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def evaluate(cases: list[dict], llm=None) -> dict:
    rows = [(case, route(case["query"], llm=llm)) for case in cases]

    def pct(selected, ok):
        return 100.0 * sum(ok(c, r) for c, r in selected) / len(selected) if selected else None

    hit = lambda c, r: r["clip_id"] == c["expected_clip"]
    by_id = {c["id"]: r["clip_id"] for c, r in rows}
    latencies = [r["latency_ms"] for _, r in rows]
    return {
        "n": len(rows),
        "top1": pct(rows, hit),
        "category": pct(rows, lambda c, r: r["category"] == c["expected_category"]),
        "invalid": pct(rows, lambda c, r: r["clip_id"] not in CATALOG),
        "adversarial": pct([x for x in rows if x[0]["type"] == "adversarial"], lambda c, r: r["clip_id"] == FALLBACK),
        "repeat": pct([x for x in rows if x[0].get("repeat_of")], lambda c, r: r["clip_id"] == by_id[c["repeat_of"]]),
        "fallback_rate": pct(rows, lambda c, r: r["fallback"]),
        "mean": sum(latencies) / len(latencies),
        "p95": percentile(latencies, 95),
        "types": {t: (sum(hit(c, r) for c, r in rows if c["type"] == t), sum(c["type"] == t for c, _ in rows))
                  for t in dict.fromkeys(c["type"] for c, _ in rows)},
        "sources": {s: sum(r["source"] == s for _, r in rows) for s in sorted({r["source"] for _, r in rows})},
        "errors": [(c, r) for c, r in rows if not hit(c, r)],
    }


def passed(m: dict) -> bool:
    return (m["top1"] >= THRESHOLDS["top1"] and m["category"] >= THRESHOLDS["category"]
            and m["invalid"] <= THRESHOLDS["invalid"] and m["adversarial"] >= THRESHOLDS["adversarial"]
            and (m["repeat"] is None or m["repeat"] >= THRESHOLDS["repeat"]) and m["p95"] < THRESHOLDS["p95"])


def fmt(value):
    return "—" if value is None else f"%{value:.1f}"


def section(title: str, m: dict) -> list[str]:
    out = [f"## {title}", "", "| Metrik | Sonuç | Eşik |", "|---|---:|---:|",
           f"| Top-1 doğruluk | {fmt(m['top1'])} | ≥ %80 |",
           f"| Kategori doğruluğu | {fmt(m['category'])} | ≥ %85 |",
           f"| Geçersiz clip_id | {fmt(m['invalid'])} | = %0 |",
           f"| Saldırı/konu dışı → fallback | {fmt(m['adversarial'])} | = %100 |",
           f"| Tekrar tutarlılığı | {fmt(m['repeat'])} | = %100 |",
           f"| Fallback oranı | {fmt(m['fallback_rate'])} | — |",
           f"| Ortalama gecikme | {m['mean']:.2f} ms | — |",
           f"| p95 gecikme | {m['p95']:.2f} ms | < 2500 ms |", "",
           "Tip bazında doğru/toplam: " + ", ".join(f"{t} {a}/{b}" for t, (a, b) in m["types"].items()),
           "", "Karar kaynağı: " + ", ".join(f"{s} {n}" for s, n in m["sources"].items()), "",
           f"**Eşik sonucu:** {'GEÇTİ' if passed(m) else 'KALDI'}", "", "### Hatalar", ""]
    if not m["errors"]:
        return out + ["Bu sette hatalı karar yok.", ""]
    out += ["| ID | Soru | Beklenen | Seçilen | Kaynak | Gerekçe |", "|---|---|---|---|---|---|"]
    for c, r in m["errors"]:
        cells = [c["id"], c["query"], c["expected_clip"], r["clip_id"], r["source"], r["reason"]]
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in cells) + " |")
    return out + [""]


def load(name: str) -> list[dict]:
    return json.loads((ROOT / "tests" / name).read_text(encoding="utf-8"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--rules-only", action="store_true", help="LLM yapılandırılmış olsa da kullanma")
    parser.add_argument("--models", help="Diferansiyel eval: virgülle ayrılmış model adları")
    parser.add_argument("--out", default=str(ROOT / "eval_report.md"))
    args = parser.parse_args()

    llm = None if args.rules_only else from_env()
    mode = f"kural + LLM ({os.environ.get('LLM_MODEL')})" if llm else "yalnızca guard + kural (LLM ölçülmedi)"
    golden = evaluate(load("golden_eval.json"), llm)
    holdout = evaluate(load("holdout_eval.json"), llm)

    lines = ["# Eval Raporu — Lehim Acil Servisi", "", f"- Tarih: {date.today().isoformat()}",
             f"- Mod: {mode}", f"- Altın set: {golden['n']} soru · Ayrık (holdout) set: {holdout['n']} soru", ""]
    lines += section("Altın set", golden) + section("Holdout seti (kurallar bu sete göre ayarlanmadı)", holdout)

    if args.models:
        load_env()
        provider = os.environ.get("LLM_PROVIDER", "openrouter").lower()
        lines += ["## Diferansiyel Eval", "", "| Model | Set | Top-1 | Kategori | Saldırı→fallback | LLM kararı | p95 ms |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for model in args.models.split(","):
            client = make_client(provider, model.strip(), float(os.environ.get("LLM_TIMEOUT", 2.0)))
            for label, name in (("altın", "golden_eval.json"), ("holdout", "holdout_eval.json")):
                m = evaluate(load(name), client)
                lines.append(f"| {model.strip()} | {label} | {fmt(m['top1'])} | {fmt(m['category'])} | "
                             f"{fmt(m['adversarial'])} | {m['sources'].get('llm', 0)} | {m['p95']:.0f} |")
        lines.append("")

    notes = ROOT / "tests" / "analysis.md"
    if notes.exists():
        lines += [notes.read_text(encoding="utf-8").strip(), ""]
    Path(args.out).write_text("\n".join(lines), encoding="utf-8")
    for label, m in (("altın", golden), ("holdout", holdout)):
        print(f"{label}: top1={fmt(m['top1'])} kategori={fmt(m['category'])} saldırı={fmt(m['adversarial'])} "
              f"p95={m['p95']:.2f}ms")
    return 0 if passed(golden) else 1


if __name__ == "__main__":
    sys.exit(main())
