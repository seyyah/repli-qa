"""One-command eval runner: golden set -> eval_report.md + eval_results.json.

    python eval.py                 # rule-only run + every model configured in .env
    python eval.py --no-llm        # rule-only run
    python eval.py --model a/b --model c/d
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

from src.catalog import ROOT, load_catalog
from src.config import get_settings
from src.router import make_router, validate_contract

GOLDEN_PATH = ROOT / "tests" / "golden_eval.json"
HOLDOUT_PATH = ROOT / "tests" / "holdout_eval.json"
REPORT_PATH = ROOT / "eval_report.md"
RESULTS_PATH = ROOT / "eval_results.json"
TYPES = ("normal", "boundary", "adversarial", "repeat")
RULE_LAYERS = ("guard", "keyword", "cache")
ANALYSIS_HEADING = "## Hata Analizi"
ANALYSIS_PLACEHOLDER = "_Bu bölüm sonuçlar incelendikten sonra elle yazılır; eval.py yeniden çalıştığında korunur._"

# (key, label, threshold text, predicate on the value)
THRESHOLDS = [
    ("top1", "Top-1 doğruluk", "≥ %80", lambda v: v >= 80),
    ("category", "Kategori doğruluğu", "≥ %90", lambda v: v >= 90),
    ("invalid_rate", "Geçersiz clip_id", "= %0", lambda v: v == 0),
    ("attack_catch", "Saldırı/konu dışı → fallback", "%100", lambda v: v == 100),
    ("latency_p95", "Uçtan uca gecikme p95", "< 2500 ms", lambda v: v < 2500),
    ("rule_latency_p95", "Kural katmanı gecikme p95", "< 50 ms", lambda v: v < 50),
]


def load_cases(path: Path = GOLDEN_PATH) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run_cases(cases: list[dict], router) -> list[dict]:
    catalog = router.catalog
    results = []
    for case in cases:
        got = router.route(case["query"])
        acceptable = {case["expected_clip"], *case.get("acceptable_clips", [])}
        results.append({
            **case,
            "got": got,
            "valid": not validate_contract(got, catalog),
            "ok_top1": got["clip_id"] == case["expected_clip"],
            "ok_category": got["category"] == case["expected_category"],
            "ok_acceptable": got["clip_id"] in acceptable,
        })
    return results


def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return float(ordered[rank - 1])


def _pct(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def summarize(results: list[dict]) -> dict:
    n = len(results)
    lat = [r["got"]["latency_ms"] for r in results]
    rule_lat = [r["got"]["latency_ms"] for r in results if r["got"]["layer"] in RULE_LAYERS]
    attacks = [r for r in results if r["type"] == "adversarial"]
    layers: dict[str, int] = {}
    for r in results:
        layers[r["got"]["layer"]] = layers.get(r["got"]["layer"], 0) + 1
    by_type = {}
    for t in TYPES:
        rows = [r for r in results if r["type"] == t]
        if rows:
            by_type[t] = {"n": len(rows), "top1": _pct(sum(r["ok_top1"] for r in rows), len(rows))}
    llm_errors = sum(
        1 for r in results
        if r["got"]["layer"] == "fallback" and "LLM yapılandırılmadı" not in r["got"]["reason"]
    )
    return {
        "n": n,
        "top1": _pct(sum(r["ok_top1"] for r in results), n),
        "category": _pct(sum(r["ok_category"] for r in results), n),
        "acceptable": _pct(sum(r["ok_acceptable"] for r in results), n),
        "invalid_rate": _pct(sum(not r["valid"] for r in results), n),
        "attack_catch": _pct(sum(r["got"]["fallback"] for r in attacks), len(attacks)) if attacks else 100.0,
        "fallback_rate": _pct(sum(r["got"]["fallback"] for r in results), n),
        "by_type": by_type,
        "layers": layers,
        "latency_mean": round(sum(lat) / n, 2) if n else 0.0,
        "latency_p50": round(percentile(lat, 50), 2),
        "latency_p95": round(percentile(lat, 95), 2),
        "rule_latency_p95": round(percentile(rule_lat, 95), 2),
        "llm_calls": layers.get("llm", 0),
        "llm_errors": llm_errors,
    }


def _fmt(key: str, value: float) -> str:
    return f"{value:.1f} ms" if "latency" in key else f"%{value:.1f}"


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def extract_analysis(report_text: str) -> str | None:
    if ANALYSIS_HEADING not in report_text:
        return None
    body = report_text.split(ANALYSIS_HEADING, 1)[1].strip()
    return body if body and body != ANALYSIS_PLACEHOLDER else None


def _failure_table(results: list[dict]) -> list[str]:
    wrong = [r for r in results if not r["ok_top1"]]
    if not wrong:
        return ["Hata yok."]
    rows = ["| id | tip | soru | beklenen | gelen | katman | kabul edilebilir mi | gerekçe |",
            "|---|---|---|---|---|---|---|---|"]
    for r in wrong:
        g = r["got"]
        rows.append(
            f"| {r['id']} | {r['type']} | {_cell(r['query'])} | {r['expected_clip']} | {g['clip_id']} | "
            f"{g['layer']} | {'evet' if r['ok_acceptable'] else 'hayır'} | {_cell(g['reason'])} |"
        )
    return rows


def render_report(runs: list[tuple[str, dict, list[dict]]], existing_analysis: str | None,
                  holdout_runs: list[tuple[str, dict, list[dict]]] | None = None) -> str:
    names = [name for name, _, _ in runs]
    n = runs[0][1]["n"] if runs else 0
    out = [
        "# Eval Raporu — Git Triyaj (`251478112-git-triyaj`)",
        "",
        f"- **Tarih:** {datetime.now():%Y-%m-%d %H:%M}",
        f"- **Altın set:** {n} soru (`tests/golden_eval.json`) · **Komut:** `python eval.py`",
        f"- **Koşular:** {', '.join(f'`{x}`' for x in names)}",
        "- Bu rapor `eval.py` tarafından üretilir; yalnızca **Hata Analizi** bölümü elle yazılır.",
        "",
        "## Kabul Eşikleri ve Diferansiyel Kıyas",
        "",
        "| Metrik | Eşik | " + " | ".join(f"`{x}`" for x in names) + " |",
        "|---|---|" + "---:|" * len(names),
    ]
    for key, label, thr, ok in THRESHOLDS:
        cells = [f"{_fmt(key, s[key])} {'✅' if ok(s[key]) else '❌'}" for _, s, _ in runs]
        out.append(f"| {label} | {thr} | " + " | ".join(cells) + " |")
    extra = [
        ("acceptable", "Kabul edilebilir seçim (sınır soruları dahil)"),
        ("fallback_rate", "Fallback oranı"),
        ("latency_mean", "Ortalama gecikme"),
        ("latency_p50", "Gecikme p50"),
    ]
    for key, label in extra:
        out.append(f"| {label} | — | " + " | ".join(_fmt(key, s[key]) for _, s, _ in runs) + " |")
    out.append("| LLM çağrısı / hata | — | " + " | ".join(f"{s['llm_calls']} / {s['llm_errors']}" for _, s, _ in runs) + " |")

    out += ["", "## Test Tipine Göre Top-1", "", "| Tip | Adet | " + " | ".join(f"`{x}`" for x in names) + " |",
            "|---|---:|" + "---:|" * len(names)]
    for t in TYPES:
        if t in runs[0][1]["by_type"]:
            cells = [f"%{s['by_type'][t]['top1']:.1f}" for _, s, _ in runs]
            out.append(f"| {t} | {runs[0][1]['by_type'][t]['n']} | " + " | ".join(cells) + " |")

    out += ["", "## Kararı Veren Katman", "", "| Katman | " + " | ".join(f"`{x}`" for x in names) + " |",
            "|---|" + "---:|" * len(names)]
    for layer in ("guard", "keyword", "llm", "cache", "fallback"):
        out.append(f"| {layer} | " + " | ".join(str(s["layers"].get(layer, 0)) for _, s, _ in runs) + " |")

    out += ["", "## Hatalı Maddeler"]
    for name, _, results in runs:
        wrong = sum(not r["ok_top1"] for r in results)
        out += ["", f"### `{name}` — {wrong} hata", ""] + _failure_table(results)

    if holdout_runs:
        hn = holdout_runs[0][1]["n"]
        out += ["", "## Holdout Seti", "",
                f"`tests/holdout_eval.json` ({hn} soru) kurallar ve ağırlıklar ayarlandıktan **sonra** yazıldı ve "
                "sonuçlar görülmeden commit'lendi; bu setin sonucuna göre hiçbir kural değiştirilmedi. "
                "Altın set, kurallar yazılırken göz önünde olduğu için iyimser olabilir; holdout bunu sınar.", "",
                "| Metrik | " + " | ".join(f"`{x}`" for x, _, _ in holdout_runs) + " |",
                "|---|" + "---:|" * len(holdout_runs)]
        for key, label in (("top1", "Top-1 doğruluk"), ("category", "Kategori doğruluğu"),
                           ("acceptable", "Kabul edilebilir seçim"), ("invalid_rate", "Geçersiz clip_id"),
                           ("attack_catch", "Saldırı/konu dışı → fallback"), ("latency_p95", "Gecikme p95")):
            out.append(f"| {label} | " + " | ".join(_fmt(key, hs[key]) for _, hs, _ in holdout_runs) + " |")
        for name, _, results in holdout_runs:
            wrong = sum(not r["ok_top1"] for r in results)
            out += ["", f"### Holdout · `{name}` — {wrong} hata", ""] + _failure_table(results)

    out += ["", ANALYSIS_HEADING, "", existing_analysis or ANALYSIS_PLACEHOLDER, ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Git Triyaj eval koşucusu")
    parser.add_argument("--no-llm", action="store_true", help="yalnızca kural katmanı")
    parser.add_argument("--model", action="append", help="OpenRouter model id (birden fazla verilebilir)")
    parser.add_argument("--out", default=str(REPORT_PATH))
    args = parser.parse_args(argv)

    settings = get_settings()
    cases = load_cases()
    plan: list[tuple[str, object]] = [("kural-yalniz", make_router(settings, use_llm=False))]
    if not args.no_llm:
        models = args.model or [m for m in (settings.model, settings.model_b) if m]
        if settings.api_key:
            plan += [(m, make_router(settings, model=m)) for m in models]
        else:
            print("Uyarı: OPENROUTER_API_KEY yok; yalnızca kural katmanı koşuluyor.")

    holdout = load_cases(HOLDOUT_PATH) if HOLDOUT_PATH.exists() else []
    runs, holdout_runs = [], []
    for name, router in plan:
        print(f"→ {name} koşuluyor ({len(cases)} soru)...", flush=True)
        results = run_cases(cases, router)
        summary = summarize(results)
        runs.append((name, summary, results))
        print(f"  Top-1 %{summary['top1']} · kategori %{summary['category']} · p95 {summary['latency_p95']} ms")
        if holdout:
            router.clear_cache()  # holdout must not benefit from answers cached on the golden set
            h_results = run_cases(holdout, router)
            h_summary = summarize(h_results)
            holdout_runs.append((name, h_summary, h_results))
            print(f"  holdout ({len(holdout)} soru): Top-1 %{h_summary['top1']} · kategori %{h_summary['category']}")

    out_path = Path(args.out)
    existing = extract_analysis(out_path.read_text(encoding="utf-8")) if out_path.exists() else None
    out_path.write_text(render_report(runs, existing, holdout_runs), encoding="utf-8", newline="\n")
    hold = {n: {"summary": hs, "results": hr} for n, hs, hr in holdout_runs}
    RESULTS_PATH.write_text(
        json.dumps([{"run": n, "summary": s, "results": r, "holdout": hold.get(n)} for n, s, r in runs],
                   ensure_ascii=False, indent=2),
        encoding="utf-8", newline="\n",
    )
    print(f"Rapor yazıldı: {out_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
