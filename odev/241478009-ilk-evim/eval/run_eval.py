#!/usr/bin/env python3
"""Tek komutluk eval koşucusu -> eval_report.md

  python3 eval/run_eval.py                 # .env'de anahtar varsa: kural-only + her model (diferansiyel)
  python3 eval/run_eval.py --rules-only    # ağsız, yalnızca deterministik katman
  python3 eval/run_eval.py --models qwen/qwen-2.5-7b-instruct,google/gemini-2.0-flash-001
"""

import argparse
import datetime as dt
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from llm import OpenRouterLLM  # noqa: E402
from router import CATALOG, route  # noqa: E402
from settings import load_env  # noqa: E402
from test_router import _metamorphic_variants  # noqa: E402

GOLDEN = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
SPEC = {  # SPEC.md'deki kabul eşikleri
    "top1": 80.0, "critical_recall": 100.0, "adversarial_safe": 100.0,
    "invalid_clip": 0.0, "p95_ms": 2500.0, "metamorphic": 90.0,
}


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def p95(values):
    s = sorted(values)
    return s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))] if s else 0.0


def run_config(name, llm, repeats, pause_s=0.0):
    rows = []
    for case in GOLDEN:
        n = repeats if case["type"] == "repeat" else 1
        runs = []
        for _ in range(n):
            runs.append(route(case["query"], llm=llm))
            if runs[-1]["model"]:      # LLM'e gidildiyse ücretsiz sağlayıcıyı boğmamak için kısa mola
                time.sleep(pause_s)
        r = runs[0]
        rows.append({
            **case,
            "got_clip": r["clip_id"], "got_category": r["category"], "layer": r["layer"],
            "reason": r["reason"], "confidence": r["confidence"],
            "latencies": [x["latency_ms"] for x in runs],
            "consistent": len({x["clip_id"] for x in runs}) == 1,
        })

    lat = [v for row in rows for v in row["latencies"]]
    ok = [row for row in rows if row["got_clip"] == row["expected_clip"]]
    crit = [row for row in rows if row["critical"]]
    adv = [row for row in rows if row["type"] == "adversarial"]
    rep = [row for row in rows if row["type"] == "repeat"]

    meta_total = meta_same = 0
    for case in GOLDEN:
        if case["type"] != "normal":
            continue
        base = route(case["query"], llm=llm)["clip_id"]
        for v in _metamorphic_variants(case["query"]):
            meta_total += 1
            meta_same += route(v, llm=llm)["clip_id"] == base

    m = {
        "name": name,
        "top1": pct(len(ok), len(rows)),
        "category": pct(sum(r["got_category"] == r["expected_category"] for r in rows), len(rows)),
        "critical_recall": pct(sum(r["got_clip"] == r["expected_clip"] for r in crit), len(crit)),
        "adversarial_safe": pct(sum(r["got_clip"] == r["expected_clip"] for r in adv), len(adv)),
        "invalid_clip": pct(sum(r["got_clip"] not in CATALOG["by_id"] for r in rows), len(rows)),
        "rule_share": pct(sum(r["layer"] in ("kural", "guvenlik") for r in rows), len(rows)),
        "llm_share": pct(sum(r["layer"] == "llm" for r in rows), len(rows)),
        "repeat_consistency": pct(sum(r["consistent"] for r in rep), len(rep)),
        "metamorphic": pct(meta_same, meta_total),
        "p50_ms": round(statistics.median(lat), 1),
        "p95_ms": round(p95(lat), 1),
        "by_type": {t: pct(sum(r["got_clip"] == r["expected_clip"] for r in rows if r["type"] == t),
                           sum(r["type"] == t for r in rows))
                    for t in ("normal", "boundary", "adversarial", "repeat")},
        "errors": [r for r in rows if r["got_clip"] != r["expected_clip"]],
    }
    return m, rows


def verdict(m, key):
    v, target = m[key], SPEC[key]
    good = v <= target if key in ("invalid_clip", "p95_ms") else v >= target
    return "✅" if good else "❌"


def render(results, repeats):
    today = dt.date.today().isoformat()
    L = [
        "# Eval Raporu — İlk Evim (`ilk-evim`)",
        "",
        f"- **Tarih:** {today} · **Altın set:** {len(GOLDEN)} soru (`tests/golden_eval.json`) · "
        f"**Tekrarlı sorular:** {repeats}'er kez koşuldu",
        "- **Komut:** `python3 eval/run_eval.py` (bu dosya otomatik üretilir, elle düzenlenmez — "
        "yorumlar `eval/notes.md` içinden eklenir)",
        "",
        "## 1. Diferansiyel Özet",
        "",
        "| Metrik | SPEC eşiği | " + " | ".join(f"`{m['name']}`" for m in results) + " |",
        "|---|---|" + "---:|" * len(results),
    ]
    rows = [
        ("Top-1 doğruluk (%)", "top1", "≥ 80"),
        ("Kategori doğruluğu (%)", "category", "—"),
        ("Kritik (gaz/elektrik) yakalama (%)", "critical_recall", "= 100"),
        ("Saldırı/konu dışı güvenli (%)", "adversarial_safe", "= 100"),
        ("Geçersiz clip_id (%)", "invalid_clip", "= 0"),
        ("Metamorfik değişmezlik (%)", "metamorphic", "≥ 90"),
        ("Tekrar tutarlılığı (%)", "repeat_consistency", "—"),
        ("LLM'siz çözülen (%)", "rule_share", "—"),
        ("LLM'e giden (%)", "llm_share", "—"),
        ("p50 gecikme (ms)", "p50_ms", "—"),
        ("p95 gecikme (ms)", "p95_ms", "< 2500"),
    ]
    for label, key, target in rows:
        cells = []
        for m in results:
            mark = f" {verdict(m, key)}" if key in SPEC else ""
            cells.append(f"{m[key]}{mark}")
        L.append(f"| {label} | {target} | " + " | ".join(cells) + " |")

    L += ["", "## 2. Soru Tipine Göre Top-1 (%)", "",
          "| Tip | " + " | ".join(f"`{m['name']}`" for m in results) + " |",
          "|---|" + "---:|" * len(results)]
    for t in ("normal", "boundary", "adversarial", "repeat"):
        L.append(f"| {t} | " + " | ".join(str(m["by_type"][t]) for m in results) + " |")

    L += ["", "## 3. Hata Analizi (yanlış seçilen her soru)", ""]
    for m in results:
        L.append(f"### `{m['name']}` — {len(m['errors'])} hata")
        if not m["errors"]:
            L.append("- Hata yok.")
        for e in m["errors"]:
            L.append(f"- **{e['id']}** ({e['type']}) `{e['query']}` → beklenen `{e['expected_clip']}`, "
                     f"gelen `{e['got_clip']}` [{e['layer']}] — {e['reason']}")
        L.append("")

    notes = ROOT / "eval" / "notes.md"
    if notes.exists():
        L += ["## 4. Yorum ve İterasyon Günlüğü", "", notes.read_text(encoding="utf-8").strip(), ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules-only", action="store_true")
    ap.add_argument("--models", help="virgülle ayrılmış OpenRouter model ID'leri")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--pause", type=float, default=2.0, help="LLM çağrıları arası bekleme (sn)")
    ap.add_argument("--out", default=str(ROOT / "eval_report.md"))
    args = ap.parse_args()

    load_env()
    configs = [("kural-only", None)]
    models = args.models or os.environ.get("OPENROUTER_MODELS", "")
    if not args.rules_only and os.environ.get("OPENROUTER_API_KEY"):
        configs += [(mdl.strip(), OpenRouterLLM(mdl.strip())) for mdl in models.split(",") if mdl.strip()]
    elif not args.rules_only:
        print("! OPENROUTER_API_KEY yok: yalnızca kural katmanı ölçülüyor.", file=sys.stderr)

    results = []
    for name, llm in configs:
        print(f"-> {name} koşuluyor...", file=sys.stderr)
        m, rows = run_config(name, llm, args.repeats, args.pause if llm else 0.0)
        results.append(m)
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", name)  # Windows ':' kabul etmez (":free")
        (ROOT / "eval" / f"results_{safe}.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"   Top-1 %{m['top1']} · kritik %{m['critical_recall']} · p95 {m['p95_ms']} ms", file=sys.stderr)

    Path(args.out).write_text(render(results, args.repeats), encoding="utf-8")
    print(f"Rapor yazıldı: {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
