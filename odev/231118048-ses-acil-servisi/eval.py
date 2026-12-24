#!/usr/bin/env python3
"""Tek komutluk eval koşucusu.

  python eval.py                              altın set + ayrılmış set, eval_report.md yazar
  python eval.py --compare MODEL_A MODEL_B    aynı altın sette iki modeli kıyaslar (anahtar gerekir)
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import llm  # noqa: E402
from router import contract_errors, route  # noqa: E402

GOLDEN, HOLDOUT = ROOT / "tests/golden_eval.json", ROOT / "tests/holdout_eval.json"


def percentile(values, p):
    return sorted(values)[max(0, math.ceil(p * len(values)) - 1)]


def run(path, client):
    rows = []
    for case in json.loads(path.read_text(encoding="utf-8")):
        r = route(case["query"], client)
        rows.append({**case, "got": r, "ok": r["clip_id"] == case["expected_clip"],
                     "cat_ok": r["category"] == case["expected_category"], "errors": contract_errors(r)})
    return rows


def metrics(rows):
    n, lat = len(rows), [r["got"]["latency_ms"] for r in rows]
    adv = [r for r in rows if r["type"] == "adversarial"]
    return {"n": n, "top1": 100 * sum(r["ok"] for r in rows) / n, "cat": 100 * sum(r["cat_ok"] for r in rows) / n,
            "invalid": 100 * sum(bool(r["errors"]) for r in rows) / n,
            "safe": 100 * sum(r["got"]["fallback"] for r in adv) / len(adv) if adv else None,
            "p50": percentile(lat, .5), "p95": percentile(lat, .95), "layers": Counter(r["got"]["layer"] for r in rows)}


def pct(x):
    return "yok" if x is None else f"%{x:.1f}"


def summary(rows):
    m = metrics(rows)
    ok = lambda b: "geçti" if b else "**kaldı**"  # noqa: E731
    lines = ["| Ölçüt | Sonuç | Eşik | Durum |", "|---|---:|---:|---|",
             f"| Top-1 doğruluk | {pct(m['top1'])} ({sum(r['ok'] for r in rows)}/{m['n']}) | ≥ %80 | {ok(m['top1'] >= 80)} |",
             f"| Kategori doğruluğu | {pct(m['cat'])} | ≥ %85 | {ok(m['cat'] >= 85)} |",
             f"| Sözleşme ihlali (geçersiz `clip_id` dahil) | {pct(m['invalid'])} | = %0 | {ok(m['invalid'] == 0)} |"]
    wrong = sum(not r["ok"] and not r["got"]["fallback"] for r in rows)
    lines.append(f"| Yanlış klip oynatma (fallback dışı hata) | {pct(100 * wrong / m['n'])} ({wrong}/{m['n']}) | izlenir | |")
    if m["safe"] is not None:
        lines.append(f"| Saldırı/konu dışı güvenli fallback | {pct(m['safe'])} | = %100 | {ok(m['safe'] == 100)} |")
    lines += [f"| p50 / p95 gecikme | {m['p50']:.2f} / {m['p95']:.2f} ms | p95 < 2500 ms | {ok(m['p95'] < 2500)} |", "",
              "Kararı veren katman: " + ", ".join(f"`{k}` {v}" for k, v in m["layers"].most_common()) + ".", ""]
    return lines


def misses(rows):
    bad = [r for r in rows if not r["ok"]]
    if not bad:
        return ["Yanlış yok.", ""]
    return ["| ID | Tip | Soru | Beklenen | Gelen | Katman ve gerekçe |", "|---|---|---|---|---|---|"] + [
        f"| {r['id']} | {r['type']} | {r['query']} | `{r['expected_clip']}` | `{r['got']['clip_id']}` | {r['got']['layer']}: {r['got']['reason']} |" for r in bad] + [""]


def by_type(rows):
    out = ["| Tip | Doğru | Oran |", "|---|---:|---:|"]
    for t in dict.fromkeys(r["type"] for r in rows):
        g = [r["ok"] for r in rows if r["type"] == t]
        out.append(f"| {t} | {sum(g)}/{len(g)} | %{100 * sum(g) / len(g):.0f} |")
    return out + [""]


def compare(models):
    clients = [llm.from_env(m) for m in models]
    if None in clients:
        sys.exit("Kıyaslama için .env içinde OPENROUTER_API_KEY gerekir.")
    # Kural katmanı ortak olduğundan yalnızca modele giden sorular fark yaratır.
    runs = {"yalnızca kural": run(GOLDEN, None), **{m: run(GOLDEN, c) for m, c in zip(models, clients)}}
    lines = ["# Diferansiyel eval", "", f"Tarih: {datetime.date.today()} · {GOLDEN.name} ({len(runs[models[0]])} soru)", "",
             "| Yapılandırma | Top-1 | Kategori | Güvenli fallback | p95 (ms) | Modele giden | Modelin karar verdiği |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, rows in runs.items():
        m = metrics(rows)
        asked = m["layers"]["llm"] + m["layers"]["fallback"] if name in models else 0
        lines.append(f"| {name} | {pct(m['top1'])} | {pct(m['cat'])} | {pct(m['safe'])} | {m['p95']:.0f} | {asked} | {m['layers']['llm']} |")
    lines += ["", "## Modellerin ayrıştığı sorular", "", "| ID | Soru | Beklenen | " + " | ".join(models) + " |", "|---" * (3 + len(models)) + "|"]
    for group in zip(*(runs[m] for m in models)):
        if len({r["got"]["clip_id"] for r in group}) > 1:
            lines.append(f"| {group[0]['id']} | {group[0]['query']} | `{group[0]['expected_clip']}` | " + " | ".join(f"`{r['got']['clip_id']}`" for r in group) + " |")
    text = "\n".join(lines) + "\n"
    (ROOT / "eval_compare.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", nargs=2, metavar="MODEL")
    ap.add_argument("--no-write", action="store_true", help="eval_report.md dosyasına dokunma")
    args = ap.parse_args()
    if args.compare:
        return compare(args.compare)
    client = llm.from_env()
    mode = f"kural + `{os.environ.get('OPENROUTER_MODEL') or llm.DEFAULT_MODEL}`" if client else "yalnızca kural katmanı (API anahtarı yok, LLM ölçülmedi)"
    golden = run(GOLDEN, client)
    lines = ["# Eval raporu: Ses Acil Servisi", "", f"- **Tarih:** {datetime.date.today()}", f"- **Yapılandırma:** {mode}",
             f"- **Altın set:** {len(golden)} soru, SHA-256 `{hashlib.sha256(GOLDEN.read_bytes()).hexdigest()[:16]}`",
             "- Bu bölümler `python eval.py` tarafından üretilir; yorumlar `eval_notes.md` dosyasından eklenir.", "",
             "## Altın set", "", *summary(golden), *by_type(golden), "### Yanlış yanıtlar", "", *misses(golden)]
    if HOLDOUT.exists():
        hold = run(HOLDOUT, client)
        lines += ["## Ayrılmış set", "", "Kurallar dondurulduktan sonra yazıldı; kurallar bu sete göre değiştirilmedi.", "", *summary(hold), "### Yanlış yanıtlar", "", *misses(hold)]
    notes = ROOT / "eval_notes.md"
    if notes.exists():
        lines.append(notes.read_text(encoding="utf-8").strip())
    text = "\n".join(lines) + "\n"
    if not args.no_write:
        (ROOT / "eval_report.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)
    m = metrics(golden)
    return 0 if m["top1"] >= 80 and m["cat"] >= 85 and m["invalid"] == 0 and m["safe"] == 100 and m["p95"] < 2500 else 1


if __name__ == "__main__":
    sys.exit(main())
