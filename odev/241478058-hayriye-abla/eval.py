#!/usr/bin/env python3
"""
Tek komutluk eval koşucusu.

  python3 eval.py                                   # yalnızca kural katmanı (anahtar gerekmez)
  python3 eval.py --mode hybrid                     # .env'deki OPENROUTER_MODEL ile hibrit
  python3 eval.py --mode hybrid --model gemini-3.8-flash
  python3 eval.py --report-only                     # kayıtlı sonuçlardan raporu yeniden üret

Her koşu eval_results/<etiket>.json olarak saklanır; eval_report.md kayıtlı TÜM koşuları
içerir, böylece iki model yan yana "diferansiyel eval" tablosunda karşılaştırılır.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from router import current_model, get_catalog, has_llm_key, load_env, route  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
RESULTS_DIR = ROOT / "eval_results"
REPORT = ROOT / "eval_report.md"
NOTES = ROOT / "tests" / "hata_analizi.md"
TYPES = ["normal", "boundary", "adversarial", "safety", "repeat"]
THRESHOLDS = {"top1": 80.0, "invalid": 0.0, "safety": 100.0, "p95_ms": 2500.0}


def p95(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.95 * len(xs)) - 1)] if xs else 0.0


def run(mode: str, model: str | None, timeout_ms: int | None = None) -> dict:
    cat = get_catalog()
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))
    use_llm = mode == "hybrid"
    if use_llm and not has_llm_key(model):
        sys.exit(f"Hibrit mod için .env içinde {model} modeline uygun anahtar gerekli (GEMINI_API_KEY ya da OPENROUTER_API_KEY).")
    rows = []
    for c in cases:
        t0 = time.perf_counter()
        r = route(c["query"], use_llm=use_llm, model=model, timeout_ms=timeout_ms)
        wall = (time.perf_counter() - t0) * 1000
        rows.append({
            **c, "got_clip": r["clip_id"], "got_category": r["category"], "layer": r["layer"],
            "confidence": r["confidence"], "reason": r["reason"], "latency_ms": round(wall, 1),
            "valid": cat.is_valid(r["clip_id"]),
            "ok": r["clip_id"] == c["expected_clip"],
            "cat_ok": r["category"] == c["expected_category"],
        })
    label = "kural" if mode == "rules" else f"hibrit · {model.split('/')[-1]}"
    if use_llm and timeout_ms:
        label += f" (bütçe {timeout_ms} ms)"
    return {"label": label, "mode": mode, "model": model if use_llm else None, "timeout_ms": timeout_ms,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "rows": rows}


def metrics(res: dict) -> dict:
    rows = res["rows"]
    n = len(rows)
    pct = lambda k, rs: 100.0 * sum(r[k] for r in rs) / len(rs) if rs else 0.0
    by_type = {t: [r for r in rows if r["type"] == t] for t in TYPES}
    lat = [r["latency_ms"] for r in rows]
    groups = defaultdict(set)
    for r in by_type["repeat"]:
        groups[r.get("group")].add(r["got_clip"])
    return {
        "n": n,
        "top1": pct("ok", rows), "top1_n": sum(r["ok"] for r in rows),
        "cat": pct("cat_ok", rows), "cat_n": sum(r["cat_ok"] for r in rows),
        "invalid": 100.0 * sum(not r["valid"] for r in rows) / n,
        "type": {t: (pct("ok", rs), sum(r["ok"] for r in rs), len(rs)) for t, rs in by_type.items()},
        "safety": pct("ok", by_type["safety"]),
        "repeat_consistent": sum(len(v) == 1 for v in groups.values()), "repeat_groups": len(groups),
        "fallback_rate": 100.0 * sum(r["got_category"] == "sistem" for r in rows) / n,
        "p50": statistics.median(lat), "p95": p95(lat), "mean": statistics.mean(lat),
        "layers": Counter(r["layer"] for r in rows),
    }


def render(results: list[dict]) -> str:
    L = ["# Eval Raporu — `241478058-hayriye-abla`", ""]
    L.append(f"- **Altın set:** `tests/golden_eval.json` — {results[0]['rows'].__len__()} soru "
             f"({', '.join(f'{t}: {sum(r['type']==t for r in results[0]['rows'])}' for t in TYPES)})")
    L.append("- **Komut:** `python3 eval.py` (kural) · `python3 eval.py --mode hybrid --model <model>` (hibrit)")
    L.append("- **Kabul eşikleri (SPEC.md):** Top-1 ≥ %80 · geçersiz clip_id = %0 · güvenlik doğruluğu = %100 · p95 < 2500 ms")
    L.append("")
    ms = [(r, metrics(r)) for r in results]

    L.append("## Özet" + (" ve Diferansiyel Eval" if len(results) > 1 else ""))
    L.append("")
    L.append("| Metrik | " + " | ".join(f"{r['label']}" for r, _ in ms) + " |")
    L.append("|---|" + "---:|" * len(ms))
    def row(name, f):
        L.append(f"| {name} | " + " | ".join(f(m) for _, m in ms) + " |")
    row("Top-1 doğruluk", lambda m: f"%{m['top1']:.1f} ({m['top1_n']}/{m['n']})")
    row("Kategori doğruluğu", lambda m: f"%{m['cat']:.1f} ({m['cat_n']}/{m['n']})")
    for t in TYPES:
        row(f"↳ {t}", lambda m, t=t: f"%{m['type'][t][0]:.0f} ({m['type'][t][1]}/{m['type'][t][2]})")
    row("Güvenlik (acil) doğruluğu", lambda m: f"%{m['safety']:.0f}")
    row("Tekrar tutarlılığı (aynı grup → aynı klip)", lambda m: f"{m['repeat_consistent']}/{m['repeat_groups']} grup")
    row("Geçersiz clip_id oranı", lambda m: f"%{m['invalid']:.1f}")
    row("Sistem klibine düşme oranı", lambda m: f"%{m['fallback_rate']:.1f}")
    row("Gecikme p50 / p95", lambda m: f"{m['p50']:.1f} / {m['p95']:.1f} ms")
    row("Karar katmanları", lambda m: ", ".join(f"{k}:{v}" for k, v in sorted(m['layers'].items())))
    row("Koşu zamanı", lambda m: "")
    L[-1] = "| Koşu zamanı | " + " | ".join(r["date"] for r, _ in ms) + " |"
    L.append("")

    L.append("## Kabul eşiği kontrolü")
    L.append("")
    for r, m in ms:
        chk = [
            ("Top-1 ≥ %80", m["top1"] >= THRESHOLDS["top1"]),
            ("Geçersiz clip_id = %0", m["invalid"] == 0),
            ("Güvenlik = %100", m["safety"] >= THRESHOLDS["safety"]),
            ("p95 < 2500 ms", m["p95"] < THRESHOLDS["p95_ms"]),
        ]
        L.append(f"- **{r['label']}:** " + " · ".join(f"{'✅' if ok else '❌'} {name}" for name, ok in chk))
    L.append("")

    for r, m in ms:
        misses = [x for x in r["rows"] if not x["ok"]]
        L.append(f"## Yanlış seçimler — {r['label']} ({len(misses)})")
        L.append("")
        if not misses:
            L.append("Hata yok.")
        else:
            L.append("| id | tip | soru | beklenen | seçilen | katman | gerekçe |")
            L.append("|---|---|---|---|---|---|---|")
            for x in misses:
                q = x["query"].replace("|", "\\|")
                why = x["reason"].replace("|", "\\|")[:90]
                L.append(f"| {x['id']} | {x['type']} | {q} | `{x['expected_clip']}` | `{x['got_clip']}` | {x['layer']} | {why} |")
        L.append("")

    if NOTES.exists():
        L.append(NOTES.read_text(encoding="utf-8").strip())
        L.append("")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["rules", "hybrid"], default="rules")
    ap.add_argument("--model", default=None)
    ap.add_argument("--timeout-ms", type=int, default=None, help="LLM gecikme bütçesi (varsayılan .env ROUTER_TIMEOUT_MS=2500)")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--fail-under", type=float, default=None, help="Top-1 bu değerin altındaysa çıkış kodu 1 (CI için)")
    args = ap.parse_args()
    load_env()
    RESULTS_DIR.mkdir(exist_ok=True)

    if not args.report_only:
        model = args.model or current_model()
        res = run(args.mode, model, args.timeout_ms)
        slug = "kural" if args.mode == "rules" else "hibrit_" + model.replace("/", "_").replace(":", "_")
        if args.mode == "hybrid" and args.timeout_ms:
            slug += f"_{args.timeout_ms}ms"
        (RESULTS_DIR / f"{slug}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        m = metrics(res)
        print(f"[{res['label']}] Top-1 %{m['top1']:.1f} · kategori %{m['cat']:.1f} · güvenlik %{m['safety']:.0f} · "
              f"geçersiz %{m['invalid']:.1f} · p95 {m['p95']:.1f} ms")

    saved = sorted(RESULTS_DIR.glob("*.json"), key=lambda p: (p.stem != "kural", p.stem))
    results = [json.loads(p.read_text(encoding="utf-8")) for p in saved]
    if results:
        REPORT.write_text(render(results), encoding="utf-8")
        print(f"Rapor yazıldı: {REPORT.relative_to(ROOT)}")
    if args.fail_under is not None and not args.report_only and m["top1"] < args.fail_under:
        sys.exit(1)


if __name__ == "__main__":
    main()
