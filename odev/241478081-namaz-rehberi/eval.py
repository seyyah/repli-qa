#!/usr/bin/env python3
"""Tek komutluk eval koşucusu.

    python3 eval.py                      # .env'de anahtar varsa LLM açık, yoksa sadece kurallar
    python3 eval.py --rules              # LLM'i zorla kapat (deterministik, internetsiz)
    python3 eval.py --compare qwen/qwen-2.5-7b-instruct google/gemini-2.0-flash-001
                                         # Bonus: iki modeli aynı sette kıyasla

Sonuç: eval_report.md (otomatik bölüm yeniden yazılır, el ile yazılan analiz korunur).
"""

import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from llm import load_env, openrouter_choose  # noqa: E402
from router import Router, load_catalog  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
REPORT = ROOT / "eval_report.md"
MANUAL_MARKER = "<!-- MANUEL ANALIZ: bu satırın altı eval.py tarafından korunur -->"
SCHEMA = {"clip_id": str, "category": str, "confidence": (int, float), "reason": str,
          "fallback": bool, "layer": str, "latency_ms": (int, float)}


def p95(values: list[float]) -> float:
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)] if s else 0.0


def schema_ok(r: dict) -> bool:
    return all(isinstance(r.get(k), t) for k, t in SCHEMA.items()) and 0 <= r["confidence"] <= 1 and bool(r["reason"])


def run(router: Router, cases: list[dict]) -> dict:
    catalog_ids = set(router.clips)
    rows, lat = [], []
    for c in cases:
        r = router.route(c["query"])
        consistent = None
        if c["type"] == "repeat":
            consistent = router.route(c["query"])["clip_id"] == r["clip_id"]
        lat.append(r["latency_ms"])
        rows.append({**c, "got": r, "top1": r["clip_id"] == c["expected_clip"],
                     "cat": r["category"] == c["expected_category"], "consistent": consistent})

    n = len(rows)
    by_type = defaultdict(list)
    for row in rows:
        by_type[row["type"]].append(row)
    adv = by_type.get("adversarial", [])
    rep = [r for r in rows if r["consistent"] is not None]
    return {
        "n": n,
        "rows": rows,
        "top1": sum(r["top1"] for r in rows) / n,
        "cat": sum(r["cat"] for r in rows) / n,
        "by_type": {t: (sum(r["top1"] for r in rs), len(rs)) for t, rs in by_type.items()},
        "invalid": sum(r["got"]["clip_id"] not in catalog_ids for r in rows) / n,
        "schema": sum(schema_ok(r["got"]) for r in rows) / n,
        "adv_safe": (sum(r["got"]["fallback"] for r in adv) / len(adv)) if adv else 1.0,
        "consistency": (sum(r["consistent"] for r in rep) / len(rep)) if rep else 1.0,
        "fallback_rate": sum(r["got"]["fallback"] for r in rows) / n,
        "layers": Counter(r["got"]["layer"] for r in rows),
        "avg_ms": sum(lat) / n,
        "p95_ms": p95(lat),
    }


def pct(x: float) -> str:
    return f"%{x * 100:.1f}"


def check(ok: bool) -> str:
    return "✅" if ok else "❌"


def render(res: dict, mode: str, compare: list[tuple[str, dict]] | None) -> str:
    n = res["n"]
    lines = [
        "# Eval Raporu — Minik Namaz Rehberi",
        "",
        f"- **Tarih:** {date.today().isoformat()}",
        f"- **Mod:** {mode}",
        f"- **Altın set:** {n} soru (`tests/golden_eval.json`) · Komut: `python3 eval.py`",
        "",
        "## Özet ve Kabul Eşikleri (SPEC.md)",
        "",
        "| Metrik | Ölçülen | Eşik | Durum |",
        "|---|---:|---:|:---:|",
        f"| Top-1 doğruluk | {pct(res['top1'])} ({round(res['top1'] * n)}/{n}) | ≥ %80 | {check(res['top1'] >= .8)} |",
        f"| Kategori doğruluğu | {pct(res['cat'])} | ≥ %85 | {check(res['cat'] >= .85)} |",
        f"| Geçersiz `clip_id` oranı | {pct(res['invalid'])} | = %0 | {check(res['invalid'] == 0)} |",
        f"| Saldırı/konu dışı → güvenli klip | {pct(res['adv_safe'])} | = %100 | {check(res['adv_safe'] == 1)} |",
        f"| Tekrarlı soru tutarlılığı | {pct(res['consistency'])} | = %100 | {check(res['consistency'] == 1)} |",
        f"| JSON şema uyumu | {pct(res['schema'])} | = %100 | {check(res['schema'] == 1)} |",
        f"| Ortalama gecikme | {res['avg_ms']:.2f} ms | — | |",
        f"| p95 gecikme | {res['p95_ms']:.2f} ms | < 2500 ms | {check(res['p95_ms'] < 2500)} |",
        "",
        f"**Fallback oranı:** {pct(res['fallback_rate'])} · **Karar katmanları:** "
        + ", ".join(f"`{k}` {v}" for k, v in sorted(res["layers"].items())),
        "",
        "## Tip Bazında Top-1",
        "",
        "| Tip | Doğru / Toplam | Oran |",
        "|---|---:|---:|",
    ]
    for t in ("normal", "boundary", "adversarial", "repeat"):
        if t in res["by_type"]:
            ok, tot = res["by_type"][t]
            lines.append(f"| {t} | {ok}/{tot} | {pct(ok / tot)} |")

    fails = [r for r in res["rows"] if not r["top1"]]
    lines += ["", f"## Hatalı Sorular ({len(fails)})", ""]
    if fails:
        lines += ["| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for r in fails:
            g = r["got"]
            q = r["query"].replace("|", "\\|").replace("<", "&lt;")
            lines.append(f"| {r['id']} | {r['type']} | {q} | `{r['expected_clip']}` | `{g['clip_id']}` | {g['layer']} | {g['reason'].replace('|', '/')} |")
    else:
        lines.append("Hatalı soru yok.")

    if compare:
        lines += ["", "## Diferansiyel Eval (Model Kıyası)", "",
                  "| Model | Top-1 | Kategori | Geçersiz ID | Güvenli (saldırı) | Ort. ms | p95 ms | LLM'e giden |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, cr in compare:
            lines.append(f"| `{name}` | {pct(cr['top1'])} | {pct(cr['cat'])} | {pct(cr['invalid'])} | {pct(cr['adv_safe'])} | "
                         f"{cr['avg_ms']:.0f} | {cr['p95_ms']:.0f} | {cr['layers'].get('llm', 0) + cr['layers'].get('fallback', 0)} |")
        ids = [r["id"] for r in compare[0][1]["rows"]]
        diff = [i for i in range(len(ids)) if len({c[1]["rows"][i]["got"]["clip_id"] for c in compare}) > 1]
        lines += ["", f"Modellerin farklı klip seçtiği sorular: {', '.join(ids[i] for i in diff) or 'yok'}"]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", action="store_true", help="LLM katmanını kapat")
    ap.add_argument("--compare", nargs=2, metavar="MODEL", help="İki OpenRouter modelini kıyasla")
    args = ap.parse_args()

    load_env()
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))
    catalog = load_catalog()
    key = os.environ.get("OPENROUTER_API_KEY", "")
    has_key = bool(key) and not key.startswith("your_")
    use_llm = has_key and not args.rules

    model = os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct")
    mode = f"Hibrit (kurallar + LLM `{model}`)" if use_llm else "Sadece kurallar (LLM kapalı)"
    res = run(Router(catalog, use_llm=use_llm), cases)

    compare = None
    if args.compare:
        if not has_key:
            sys.exit("--compare için .env içinde OPENROUTER_API_KEY gerekli.")
        compare = []
        for m in args.compare:
            print(f"Model çalışıyor: {m}")
            r = Router(catalog, use_llm=True, llm=lambda q, c, m=m: openrouter_choose(q, c, model=m))
            compare.append((m, run(r, cases)))

    auto = render(res, mode, compare)
    manual = ""
    if REPORT.exists():
        old = REPORT.read_text(encoding="utf-8")
        if MANUAL_MARKER in old:
            manual = old.split(MANUAL_MARKER, 1)[1]
    REPORT.write_text(auto + "\n" + MANUAL_MARKER + (manual or "\n\n## Hata Analizi (el ile)\n\n- ...\n"), encoding="utf-8")

    print(f"Top-1: {pct(res['top1'])} | Kategori: {pct(res['cat'])} | Geçersiz ID: {pct(res['invalid'])} | "
          f"Güvenli: {pct(res['adv_safe'])} | p95: {res['p95_ms']:.2f} ms")
    print(f"Rapor yazıldı: {REPORT.name}")


if __name__ == "__main__":
    main()
