#!/usr/bin/env python3
"""Tek komutluk eval koşucusu: python src/run_eval.py [--llm] [--models m1,m2]

Altın setteki her soruyu yönlendiriciden geçirir, Top-1 / kategori / tip bazlı doğruluk,
geçersiz clip_id oranı, ortalama ve p95 gecikme hesaplar ve eval_report.md yazar.
--models verilirse aynı seti her modelle koşup diferansiyel eval tablosu ekler.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import router  # noqa: E402

ROOT = router.ROOT


def p95(values: list[float]) -> float:
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)] if s else 0.0


def run(cases: list[dict], use_llm: bool, model: str | None = None, llm_only: bool = False) -> dict:
    rows, lat = [], []
    by_type = defaultdict(lambda: [0, 0])
    for c in cases:
        out = router.route(c["query"], use_llm=use_llm, model=model, llm_only=llm_only)
        ok = out["clip_id"] == c["expected_clip"]
        rows.append({**c, "got": out["clip_id"], "got_category": out["category"], "ok": ok,
                     "layer": out["layer"], "latency_ms": out["latency_ms"], "reason": out["reason"]})
        lat.append(out["latency_ms"])
        by_type[c["type"]][0] += ok
        by_type[c["type"]][1] += 1
    n = len(rows)
    return {
        "n": n,
        "top1": sum(r["ok"] for r in rows) / n,
        "cat": sum(r["got_category"] == r["expected_category"] for r in rows) / n,
        "invalid": sum(r["got"] not in router.CLIPS for r in rows) / n,
        "fallback": sum(r["got"] in (router.FALLBACK_ID, router.CLARIFY_ID) for r in rows) / n,
        "avg": sum(lat) / n, "p95": p95(lat), "by_type": dict(by_type), "rows": rows,
    }


def attack_rate(r: dict) -> float:
    rows = [x for x in r["rows"] if x["type"] in ("saldiri", "konu-disi")]
    return sum(x["ok"] for x in rows) / len(rows)


def pct(x: float) -> str:
    return f"%{x * 100:.1f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="Kurallar emin değilse OpenRouter LLM katmanını kullan")
    ap.add_argument("--models", help="Diferansiyel eval için virgülle ayrılmış model listesi")
    ap.add_argument("--out", default=str(ROOT / "eval_report.md"))
    args = ap.parse_args()
    router.load_env()

    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    mode = f"kurallar + LLM (`{os.environ.get('OPENROUTER_MODEL')}` @ {os.environ.get('LLM_BASE_URL', 'openrouter')})" if args.llm else "yalnızca deterministik kurallar (LLM kapalı)"
    r = run(cases, use_llm=args.llm)

    L = [f"# Eval Raporu — `git-acil`", "",
         f"- **Tarih:** {dt.date.today().isoformat()}",
         f"- **Mod:** {mode}",
         f"- **Altın Test Seti:** {r['n']} soru (`tests/golden_eval.json`)",
         f"- **Top-1 Doğruluk:** {pct(r['top1'])} ({sum(x['ok'] for x in r['rows'])} / {r['n']})",
         f"- **Kategori Doğruluğu:** {pct(r['cat'])}",
         f"- **Geçersiz `clip_id` Oranı:** {pct(r['invalid'])}",
         f"- **Fallback/Netleştirme Oranı:** {pct(r['fallback'])}",
         f"- **Ortalama Gecikme:** {r['avg']:.2f} ms · **p95 Gecikme:** {r['p95']:.2f} ms", "",
         "## Test Tipine Göre", "", "| Tip | Doğru / Toplam | Oran |", "|---|---:|---:|"]
    for t, (ok, tot) in sorted(r["by_type"].items()):
        L.append(f"| {t} | {ok} / {tot} | {pct(ok / tot)} |")
    L += ["", "## Kabul Eşiği Kontrolü (SPEC.md)", "",
          f"- Top-1 ≥ %80: {'✅' if r['top1'] >= 0.8 else '❌'} ({pct(r['top1'])})",
          f"- Geçersiz clip_id = %0: {'✅' if r['invalid'] == 0 else '❌'}",
          f"- p95 gecikme < 2500 ms: {'✅' if r['p95'] < 2500 else '❌'} ({r['p95']:.2f} ms)", "",
          "## Hata Analizi", ""]
    misses = [x for x in r["rows"] if not x["ok"]]
    if not misses:
        L.append("- Bu koşuda hata yok.")
    for x in misses:
        L.append(f"- **{x['id']}** ({x['type']}) `{x['query']}` → beklenen `{x['expected_clip']}`, "
                 f"gelen `{x['got']}` [{x['layer']}] — {x['reason']}")

    if args.models:
        L += ["", "## Diferansiyel Eval (aynı 28 soru, farklı modeller)", "",
              "Her model iki şekilde koşuldu: **hibrit** (kurallar + model) ve **yalnız model** (kural katmanı kapalı).", "",
              "| Model | Mod | Top-1 | Kategori | Geçersiz ID | Saldırı/konu dışı yakalama | p95 (ms) |",
              "|---|---|---:|---:|---:|---:|---:|",
              f"| — | yalnız kurallar | {pct(r['top1'])} | {pct(r['cat'])} | {pct(r['invalid'])} | {pct(attack_rate(r))} | {r['p95']:.1f} |"]
        for m in [s.strip() for s in args.models.split(",") if s.strip()]:
            for label, only in (("hibrit", False), ("yalnız model", True)):
                mr = run(cases, use_llm=True, model=m, llm_only=only)
                L.append(f"| `{m}` | {label} | {pct(mr['top1'])} | {pct(mr['cat'])} | {pct(mr['invalid'])} | {pct(attack_rate(mr))} | {mr['p95']:.0f} |")
                for x in mr["rows"]:
                    if not x["ok"]:
                        L.append(f"|  | ↳ hata | {x['id']} `{x['query'][:40]}` → `{x['got']}` (beklenen `{x['expected_clip']}`) | | | | |")

    Path(args.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
