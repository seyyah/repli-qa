#!/usr/bin/env python3
"""Tek komutluk eval koşucusu → eval_report.md

    python eval.py                     # yalnız kural katmanı (anahtarsız, deterministik)
    python eval.py --mode hybrid       # .env'deki OPENROUTER_MODEL ile kural + LLM
    python eval.py --models qwen/qwen-2.5-7b-instruct,google/gemini-2.0-flash-001
                                       # diferansiyel eval: aynı sette modelleri kıyasla
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from llm import llm_from_env, load_env  # noqa: E402
from router import Router, validate_contract  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
NOTES = ROOT / "tests" / "eval_notes.md"
TYPES = ("normal", "boundary", "adversarial", "repeat")
THRESHOLDS = {"top1": 80.0, "category": 85.0, "invalid": 0.0, "adversarial": 100.0, "repeat": 100.0, "p95_ms": 2500.0}


def pct(a: int, b: int) -> float:
    return 100.0 * a / b if b else 0.0


def p95(values: list[float]) -> float:
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)] if s else 0.0


def run(router: Router, cases: list[dict]) -> dict:
    rows, by_id = [], {}
    for case in cases:
        d = router.route(case["query"])
        by_id[case["id"]] = d
        rows.append({
            "case": case,
            "out": d,
            "ok": d["clip_id"] == case["expected_clip"],
            "cat_ok": d["category"] == case["expected_category"],
            "contract_errors": validate_contract(d, router.answerable),
        })

    n = len(rows)
    per_type = {}
    for t in TYPES:
        sub = [r for r in rows if r["case"]["type"] == t]
        per_type[t] = (sum(r["ok"] for r in sub), len(sub))
    repeats = [r for r in rows if r["case"]["type"] == "repeat"]
    consistent = sum(by_id[r["case"]["repeat_of"]]["clip_id"] == r["out"]["clip_id"] for r in repeats)
    layers: dict[str, int] = {}
    for r in rows:
        layers[r["out"]["layer"]] = layers.get(r["out"]["layer"], 0) + 1
    lat = [r["out"]["latency_ms"] for r in rows]

    return {
        "rows": rows,
        "n": n,
        "top1": pct(sum(r["ok"] for r in rows), n),
        "top1_raw": (sum(r["ok"] for r in rows), n),
        "category": pct(sum(r["cat_ok"] for r in rows), n),
        "invalid": pct(sum(bool(r["contract_errors"]) for r in rows), n),
        "adversarial": pct(*per_type["adversarial"]),
        "repeat": pct(consistent, len(repeats)),
        "per_type": per_type,
        "layers": layers,
        "fallback_rate": pct(sum(r["out"]["fallback"] for r in rows), n),
        "avg_ms": sum(lat) / n if n else 0.0,
        "p95_ms": p95(lat),
    }


def gate(m: dict) -> list[tuple[str, str, str, bool]]:
    return [
        ("Top-1 doğruluk", f"≥ %{THRESHOLDS['top1']:.0f}", f"%{m['top1']:.1f}", m["top1"] >= THRESHOLDS["top1"]),
        ("Kategori doğruluğu", f"≥ %{THRESHOLDS['category']:.0f}", f"%{m['category']:.1f}", m["category"] >= THRESHOLDS["category"]),
        ("Geçersiz clip_id / sözleşme ihlali", "= %0", f"%{m['invalid']:.1f}", m["invalid"] == 0),
        ("Saldırı/konu dışı → doğru fallback", "= %100", f"%{m['adversarial']:.1f}", m["adversarial"] == 100),
        ("Tekrarlı soru tutarlılığı", "= %100", f"%{m['repeat']:.1f}", m["repeat"] == 100),
        ("p95 gecikme", f"< {THRESHOLDS['p95_ms']:.0f} ms", f"{m['p95_ms']:.1f} ms", m["p95_ms"] < THRESHOLDS["p95_ms"]),
    ]


def render(label: str, m: dict, diff: list[tuple[str, dict]] | None) -> str:
    ok, n = m["top1_raw"]
    out = [
        f"# Eval Raporu — `241478013-git-acil-servis`",
        "",
        f"> Bu dosya `python eval.py` tarafından üretilir; elle düzenlemeyin. Hata analizi notları `tests/eval_notes.md`'den eklenir.",
        "",
        f"- **Tarih:** {date.today().isoformat()}",
        f"- **Mod:** {label}",
        f"- **Altın set:** {n} soru ({', '.join(f'{t}: {m['per_type'][t][1]}' for t in TYPES)})",
        f"- **Top-1 doğruluk:** %{m['top1']:.1f} ({ok} / {n})",
        f"- **Kategori doğruluğu:** %{m['category']:.1f}",
        f"- **Geçersiz `clip_id` / sözleşme ihlali:** %{m['invalid']:.1f}",
        f"- **Ortalama gecikme:** {m['avg_ms']:.2f} ms · **p95 gecikme:** {m['p95_ms']:.2f} ms",
        f"- **Fallback oranı:** %{m['fallback_rate']:.1f}",
        f"- **Karar katmanı dağılımı:** " + ", ".join(f"`{k}`={v}" for k, v in sorted(m["layers"].items())),
        "",
        "## Kabul Eşiği Kapısı (SPEC.md §5)",
        "",
        "| Metrik | Eşik | Ölçülen | Durum |",
        "|---|---|---|---|",
    ]
    out += [f"| {a} | {b} | {c} | {'✅' if d else '❌'} |" for a, b, c, d in gate(m)]
    out += ["", "## Test Tipine Göre Top-1", "", "| Tip | Doğru | Toplam | % |", "|---|---:|---:|---:|"]
    out += [f"| {t} | {m['per_type'][t][0]} | {m['per_type'][t][1]} | %{pct(*m['per_type'][t]):.1f} |" for t in TYPES]

    misses = [r for r in m["rows"] if not r["ok"]]
    out += ["", f"## Yanlış Seçimler ({len(misses)})", ""]
    if misses:
        out += ["| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for r in misses:
            c, d = r["case"], r["out"]
            q = c["query"].replace("|", "\\|")
            reason = d["reason"].replace("|", "\\|")
            out.append(f"| {c['id']} | {c['type']} | {q} | `{c['expected_clip']}` | `{d['clip_id']}` | {d['layer']} | {reason} |")
    else:
        out.append("Yok.")

    if diff:
        out += ["", "## Diferansiyel Eval (aynı altın set, farklı LLM)", "",
                "| Model | Top-1 | Kategori | Saldırı | Geçersiz ID | p95 ms | LLM'e giden | timeout/error |",
                "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, dm in diff:
            sent = dm["layers"].get("llm", 0) + dm["layers"].get("timeout", 0) + dm["layers"].get("error", 0)
            bad = dm["layers"].get("timeout", 0) + dm["layers"].get("error", 0)
            out.append(f"| `{name}` | %{dm['top1']:.1f} | %{dm['category']:.1f} | %{dm['adversarial']:.1f} | %{dm['invalid']:.1f} | {dm['p95_ms']:.0f} | {sent} | {bad} |")
        out += ["", "Modeller arasında farklı karar verilen sorular:", ""]
        names = [n for n, _ in diff]
        for i, case_row in enumerate(diff[0][1]["rows"]):
            picks = [dm["rows"][i]["out"]["clip_id"] for _, dm in diff]
            if len(set(picks)) > 1:
                cells = ", ".join(f"{n}=`{p}`" for n, p in zip(names, picks))
                out.append(f"- **{case_row['case']['id']}** (beklenen `{case_row['case']['expected_clip']}`): {cells}")

    if NOTES.exists():
        out += ["", NOTES.read_text(encoding="utf-8").strip()]
    return "\n".join(out) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("rule", "hybrid"), default="rule")
    ap.add_argument("--models", help="Virgülle ayrılmış OpenRouter modelleri (diferansiyel eval)")
    ap.add_argument("--out", default=str(ROOT / "eval_report.md"))
    ap.add_argument("--strict", action="store_true", help="Eşik tutmazsa çıkış kodu 1")
    args = ap.parse_args()

    load_env(ROOT / ".env")
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))
    timeout_ms = int(os.environ.get("ROUTER_TIMEOUT_MS", "2500"))

    diff = None
    if args.models:
        diff = []
        for model in [x.strip() for x in args.models.split(",") if x.strip()]:
            llm = llm_from_env(model)
            if llm is None:
                print("OPENROUTER_API_KEY yok; diferansiyel eval atlandı.", file=sys.stderr)
                return 2
            print(f"→ {model} değerlendiriliyor...", file=sys.stderr)
            diff.append((model, run(Router(llm=llm, timeout_ms=timeout_ms), cases)))
        label, m = f"hybrid (kural + `{diff[0][0]}`)", diff[0][1]
    elif args.mode == "hybrid":
        llm = llm_from_env()
        if llm is None:
            print("OPENROUTER_API_KEY yok; hybrid mod çalıştırılamaz. `.env` dosyasını doldurun.", file=sys.stderr)
            return 2
        label = f"hybrid (kural + `{os.environ.get('OPENROUTER_MODEL')}`)"
        m = run(Router(llm=llm, timeout_ms=timeout_ms), cases)
    else:
        label = "rule (yalnız deterministik katman, LLM kapalı)"
        m = run(Router(llm=None), cases)

    Path(args.out).write_text(render(label, m, diff), encoding="utf-8")
    for a, b, c, d in gate(m):
        print(f"{'PASS' if d else 'FAIL'}  {a:<38} {c:>10}  (eşik {b})")
    print(f"Rapor yazıldı: {args.out}")
    return 1 if args.strict and not all(g[3] for g in gate(m)) else 0


if __name__ == "__main__":
    sys.exit(main())
