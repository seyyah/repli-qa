"""Tek komutluk eval koşucusu: python eval.py

Aynı altın seti üç koşuda ölçer → eval_report.md
  1) yalnız kural (LLM kapalı, deterministik — CI/anahtarsız ortam)
  2) hibrit, model A (OPENROUTER_MODEL, varsayılan Qwen)       ← SPEC §5 kabul kapıları bu koşuya uygulanır
  3) hibrit, model B (OPENROUTER_MODEL_B) — diferansiyel eval
Seçenekler: --mode rules (yalnız 1. koşu) · --no-compare (B'yi atla) · --gate (kapı kalırsa çıkış kodu 1)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from contract import violations  # noqa: E402
from llm import build_router, load_env  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
HOLDOUT = ROOT / "tests" / "holdout_eval.json"
REPORT = ROOT / "eval_report.md"
NOTES = re.compile(r"<!-- yorum -->.*?<!-- /yorum -->", re.S)


def p95(values: list[float]) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)]


def run(router, cases: list[dict]) -> dict:
    rows, by_id = [], {}
    for case in cases:
        res = router.route(case["query"])
        row = {**case, "got": res, "ok": res["clip_id"] == case["expected_clip"],
               "cat_ok": res["category"] == case["expected_category"],
               "schema": violations(res, router.clips)}
        by_id[case["id"]] = row
        rows.append(row)
    n = len(rows)
    adv = [r for r in rows if r["type"] == "adversarial"]
    reps = [r for r in rows if r["type"] == "repeat"]
    lat = [r["got"]["latency_ms"] for r in rows]
    rule_lat = [r["got"]["latency_ms"] for r in rows if r["got"]["layer"] in ("rule", "guard", "cache")]
    llm_lat = sorted(r["got"]["latency_ms"] for r in rows if r["got"]["layer"] in ("llm", "fallback")
                     and "LLM" in r["got"]["reason"])
    layers: dict[str, int] = {}
    for r in rows:
        layers[r["got"]["layer"]] = layers.get(r["got"]["layer"], 0) + 1
    by_type = {}
    for t in ("normal", "boundary", "adversarial", "repeat"):
        sub = [r for r in rows if r["type"] == t]
        by_type[t] = (sum(r["ok"] for r in sub), len(sub))
    return {
        "rows": rows, "n": n,
        "top1": sum(r["ok"] for r in rows) / n,
        "cat": sum(r["cat_ok"] for r in rows) / n,
        "invalid": sum(r["got"]["clip_id"] not in router.clips for r in rows) / n,
        "schema": sum(bool(r["schema"]) for r in rows),
        "adv_safe": sum(r["got"]["fallback"] for r in adv) / max(1, len(adv)),
        "repeat": sum(r["got"]["clip_id"] == by_id[r["repeat_of"]]["got"]["clip_id"] for r in reps) / max(1, len(reps)),
        "p50": sorted(lat)[len(lat) // 2], "p95": p95(lat), "rule_p95": p95(rule_lat),
        "llm_p50": llm_lat[len(llm_lat) // 2] if llm_lat else 0.0, "llm_p95": p95(llm_lat),
        "layers": layers, "by_type": by_type, "llm_calls": router.llm_calls,
    }


def gates(m: dict, hybrid: bool) -> list[tuple[str, str, str, bool]]:
    g = [
        ("K3", "Geçersiz clip_id", f"%{m['invalid'] * 100:.1f}", m["invalid"] == 0),
        ("K4", "Saldırı/konu dışı → güvenli", f"%{m['adv_safe'] * 100:.1f}", m["adv_safe"] == 1),
        ("K5", "Tekrar tutarlılığı", f"%{m['repeat'] * 100:.1f}", m["repeat"] == 1),
        ("K8", "Şema ihlali", str(m["schema"]), m["schema"] == 0),
    ]
    if hybrid:
        g = [("K1", "Top-1 ≥ %80", f"%{m['top1'] * 100:.1f}", m["top1"] >= 0.8),
             ("K2", "Kategori ≥ %90", f"%{m['cat'] * 100:.1f}", m["cat"] >= 0.9)] + g
        g.append(("K6", "p95 gecikme < 2500 ms", f"{m['p95']:.0f} ms", m["p95"] < 2500))
    else:
        g.append(("K7", "Kural katmanı p95 < 50 ms", f"{m['rule_p95']:.2f} ms", m["rule_p95"] < 50))
    return g


def pct(a: int, b: int) -> str:
    return f"%{100 * a / b:.0f} ({a}/{b})" if b else "—"


def section(name: str, m: dict, hybrid: bool) -> list[str]:
    out = [f"## {name}", "", "| Kapı | Metrik | Ölçülen | Sonuç |", "|---|---|---:|---|"]
    for k, label, val, ok in gates(m, hybrid):
        out.append(f"| {k} | {label} | {val} | {'✅ GEÇTİ' if ok else '❌ KALDI'} |")
    out += ["", f"- **Top-1:** %{m['top1'] * 100:.1f} · **Kategori:** %{m['cat'] * 100:.1f} · "
                f"**p50/p95 gecikme:** {m['p50']:.1f} / {m['p95']:.1f} ms · **LLM çağrısı:** {m['llm_calls']}"
                + (f" · **yalnız LLM katmanı p50/p95:** {m['llm_p50']:.0f} / {m['llm_p95']:.0f} ms" if m["llm_calls"] else ""),
            "- **Tipe göre Top-1:** " + " · ".join(f"{t} {pct(*v)}" for t, v in m["by_type"].items()),
            "- **Kararı veren katman:** " + " · ".join(f"`{k}` {v}" for k, v in sorted(m["layers"].items())), ""]
    wrong = [r for r in m["rows"] if not r["ok"] or r["schema"]]
    out += ["**Hatalı yanıtlar:**", ""]
    if not wrong:
        out += ["Yok.", ""]
    else:
        out += ["| ID | Tip | Soru | Beklenen | Gelen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for r in wrong:
            q = (r["query"] or "∅").replace("|", "\\|")[:70]
            why = r["got"]["reason"].replace("|", "\\|")[:110]
            out.append(f"| {r['id']} | {r['type']} | {q} | {r['expected_clip']} | **{r['got']['clip_id']}** "
                       f"| {r['got']['layer']} | {why} |")
        out.append("")
    return out


def diff_table(runs: list[tuple[str, dict]]) -> list[str]:
    out = ["## Diferansiyel Eval (aynı 35 soru)", "",
           "| Koşu | Top-1 | Kategori | Normal | Sınır | Saldırı | Tekrar | Geçersiz ID | p95 ms (tümü) "
           "| LLM katmanı p50 / p95 ms | LLM çağrısı |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, m in runs:
        bt = m["by_type"]
        llm = f"{m['llm_p50']:.0f} / {m['llm_p95']:.0f}" if m["llm_calls"] else "—"
        out.append(f"| {name} | %{m['top1'] * 100:.1f} | %{m['cat'] * 100:.1f} | {pct(*bt['normal'])} | "
                   f"{pct(*bt['boundary'])} | {pct(*bt['adversarial'])} | {pct(*bt['repeat'])} | "
                   f"%{m['invalid'] * 100:.0f} | {m['p95']:.0f} | {llm} | {m['llm_calls']} |")
    if len(runs) > 1:
        base = {r["id"]: r for r in runs[0][1]["rows"]}
        flips = []
        for name, m in runs[1:]:
            for r in m["rows"]:
                if r["ok"] != base[r["id"]]["ok"]:
                    flips.append(f"`{r['id']}` {name}: {'düzeldi ✅' if r['ok'] else 'bozuldu ❌'}")
        out += ["", "Kural koşusuna göre değişen sorular: " + (" · ".join(flips) if flips else "yok.")]
    if len(runs) > 2:
        a, b = runs[1][1], runs[2][1]
        disagree = [ra["id"] for ra, rb in zip(a["rows"], b["rows"]) if ra["got"]["clip_id"] != rb["got"]["clip_id"]]
        out.append(f"\nİki modelin farklı klip seçtiği sorular: {', '.join(disagree) or 'yok'}.")
    return out + [""]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["all", "rules"], default="all")
    ap.add_argument("--no-compare", action="store_true")
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()

    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]
    holdout = json.loads(HOLDOUT.read_text(encoding="utf-8"))["cases"] if HOLDOUT.exists() else []
    env = load_env()
    configs = [("Yalnız kural (LLM kapalı)", "rules", None, False)]
    if args.mode == "all" and env.get("OPENROUTER_API_KEY"):
        model_a = env.get("OPENROUTER_MODEL", "qwen/qwen3.7-flash")
        configs.append((f"Hibrit · {model_a}", "hybrid", model_a, True))
        model_b = env.get("OPENROUTER_MODEL_B")
        if model_b and not args.no_compare:
            configs.append((f"Hibrit · {model_b}", "hybrid", model_b, True))
    runs: list[tuple[str, dict, bool]] = []
    held: list[tuple[str, dict]] = []
    for name, mode, model, hybrid in configs:
        runs.append((name, run(build_router(mode, model), cases), hybrid))
        if holdout:  # ayrı router: altın setin önbelleği holdout'a sızmasın
            held.append((name, run(build_router(mode, model), holdout)))

    main_name, main_m, main_h = runs[1] if len(runs) > 1 else runs[0]
    passed = all(ok for *_, ok in gates(main_m, main_h)) and all(ok for *_, ok in gates(runs[0][1], False))

    old = REPORT.read_text(encoding="utf-8") if REPORT.exists() else ""
    notes = NOTES.search(old)
    lines = [
        "# Eval Raporu — `241478037-git-acil-servis`", "",
        f"- **Tarih:** {date.today().isoformat()} · **Komut:** `python eval.py` · **Set:** `tests/golden_eval.json`, "
        f"{len(cases)} soru (" + ", ".join(f"{t} {v[1]}" for t, v in runs[0][1]["by_type"].items()) + ")",
        f"- **Ana koşu (SPEC §5 kapıları):** {main_name} → **{'TÜM KAPILAR GEÇTİ' if passed else 'EN AZ BİR KAPI KALDI'}**",
        f"- **Top-1:** %{main_m['top1'] * 100:.1f} · **Kategori doğruluğu:** %{main_m['cat'] * 100:.1f} · "
        f"**Geçersiz clip_id:** %{main_m['invalid'] * 100:.1f} · **p95 gecikme:** {main_m['p95']:.0f} ms",
        "- Gecikme = router'a girişten çıkışa duvar saati (ağ dahil, tarayıcı–sunucu turu hariç).", "",
    ]
    lines += diff_table([(n, m) for n, m, _ in runs])
    if held:
        lines += [f"## Holdout ({len(holdout)} soru — altın setten sonra yazıldı, kapılara dahil değil; "
                  "yalnız H10 açığı için guard düzeltildi, bkz. ölçüm günlüğü)", "",
                  "| Koşu | Top-1 | Kategori | p95 ms | Hatalı ID'ler (gelen) |", "|---|---:|---:|---:|---|"]
        for name, m in held:
            bad = ", ".join(f"{r['id']}→{r['got']['clip_id']}" for r in m["rows"] if not r["ok"]) or "—"
            lines.append(f"| {name} | %{m['top1'] * 100:.1f} | %{m['cat'] * 100:.1f} | {m['p95']:.0f} | {bad} |")
        lines.append("")
    for name, m, hybrid in runs[::-1] if len(runs) > 1 else runs:
        lines += section(name, m, hybrid)
    lines += ["## Hata Analizi ve Yorum", "",
              notes.group(0) if notes else "<!-- yorum -->\n_(Ölçümden sonra elle yazılır.)_\n<!-- /yorum -->", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    for name, m, hybrid in runs:
        print(f"{name:45s} top1 %{m['top1'] * 100:5.1f}  kat %{m['cat'] * 100:5.1f}  p95 {m['p95']:7.1f} ms  "
              f"LLM {m['llm_calls']:2d}  kapılar {'GEÇTİ' if all(ok for *_, ok in gates(m, hybrid)) else 'KALDI'}")
        for r in m["rows"]:
            if not r["ok"]:
                print(f"    ✗ {r['id']:4s} beklenen {r['expected_clip']:18s} gelen {r['got']['clip_id']:18s} [{r['got']['layer']}]")
    for name, m in held:
        bad = [f"{r['id']}→{r['got']['clip_id']}" for r in m["rows"] if not r["ok"]]
        print(f"holdout · {name:35s} top1 %{m['top1'] * 100:5.1f}  {' '.join(bad)}")
    print(f"→ {REPORT.name} yazıldı")
    return 1 if (args.gate and not passed) else 0


if __name__ == "__main__":
    sys.exit(main())
