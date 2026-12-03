"""Git Acil Servis eval koşucusu.

Kullanım:  python eval.py [--mode rules|llm] [--model X] [--out eval_report.md]
- rules: yalnızca deterministik Katman 1 (LLM çağrılmaz).
- llm:   Katman 1 + OpenRouter LLM (OPENROUTER_API_KEY gerekir; yoksa router deterministik moda düşer).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

GOLDEN = ROOT / "tests" / "golden_eval.json"
CHANGELOG = ROOT / "tests" / "golden_changelog.md"
REVISION_NOTE = re.compile(r"^\s*(v\d+):\s*(.*)$")
TYPES = ("normal", "boundary", "adversarial", "repeat")
THRESHOLDS = {  # SPEC.md §5 — kod yazılmadan önce sabitlendi
    "top1": 80.0, "category": 85.0, "invalid": 0.0, "adversarial": 90.0,
    "p95": 2500.0, "repeat": 100.0,
}


def pct(n: int, d: int) -> float:
    return 100.0 * n / d if d else 0.0


def percentile(values: list[int], p: float) -> float:
    """En yakın sıra (nearest-rank) yöntemi."""
    if not values:
        return 0.0
    s = sorted(values)
    k = max(1, int(-(-p * len(s) // 100)))  # ceil(p/100 * n)
    return float(s[k - 1])


def run(mode: str) -> list[dict]:
    import router  # model --model ile env'e yazıldıktan sonra içe aktarılır
    with open(GOLDEN, encoding="utf-8") as f:
        golden = json.load(f)
    use_llm = mode == "llm"
    results = []
    for item in golden:
        out = router.route(item["question"], use_llm=use_llm)
        results.append({
            "id": item["id"], "type": item["type"], "question": item["question"],
            "expected_clip_id": item["expected_clip_id"],
            "expected_category": item["expected_category"], "note": item.get("note", ""),
            "output": out,
            "top1_ok": out["clip_id"] == item["expected_clip_id"],
            "category_ok": out["category"] == item["expected_category"],
            "valid_clip": out["clip_id"] in router.CLIPS and out["clip_id"] != "SYS-LOOP",
        })
    return results


def metrics(results: list[dict]) -> dict:
    n = len(results)
    by_id = {r["id"]: r for r in results}
    lat = [r["output"]["latency_ms"] for r in results]
    adv = [r for r in results if r["type"] == "adversarial"]
    adv_ok = [r for r in adv if r["top1_ok"] and r["output"]["fallback"] is True]

    repeat_rows = []
    for r in (x for x in results if x["type"] == "repeat"):
        m = re.search(r"\b([NBAR]\d{2})\b", r["note"])
        orig = by_id.get(m.group(1)) if m else None
        same = orig is not None and orig["output"]["clip_id"] == r["output"]["clip_id"]
        repeat_rows.append({"id": r["id"], "orig": orig["id"] if orig else "?",
                            "orig_clip": orig["output"]["clip_id"] if orig else "?",
                            "clip": r["output"]["clip_id"], "same": same})

    per_type = {}
    for t in TYPES:
        rows = [r for r in results if r["type"] == t]
        per_type[t] = (sum(r["top1_ok"] for r in rows), len(rows))

    return {
        "n": n,
        "top1": pct(sum(r["top1_ok"] for r in results), n),
        "category": pct(sum(r["category_ok"] for r in results), n),
        "invalid": pct(sum(not r["valid_clip"] for r in results), n),
        "fallback": pct(sum(r["output"]["fallback"] for r in results), n),
        "adversarial": pct(len(adv_ok), len(adv)),
        "p50": percentile(lat, 50), "p95": percentile(lat, 95),
        "repeat": pct(sum(x["same"] for x in repeat_rows), len(repeat_rows)),
        "per_type": per_type, "repeat_rows": repeat_rows,
        "layers": {layer: sum(r["output"].get("layer") == layer for r in results)
                   for layer in ("kural", "llm", "fallback")},
    }


def md_cell(text: str, limit: int = 90) -> str:
    text = str(text).replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def revisions_section(results: list[dict]) -> list[str]:
    """golden_eval.json note alanındaki 'vN:' kayıtları + tests/golden_changelog.md."""
    out = ["## Golden Set Revizyonları", ""]
    revised = [(r, REVISION_NOTE.match(r["note"])) for r in results]
    revised = [(r, mt) for r, mt in revised if mt]
    if not revised:
        out += ["Golden set ilk hâliyle (v1) kullanıldı; revizyon yok.", ""]
        return out
    out += ["| id | sürüm | not (golden_eval.json) | güncel beklenen | bu koşudaki tahmin |",
            "|---|---|---|---|---|"]
    for r, mt in revised:
        out.append(f"| {r['id']} | {mt.group(1)} | {md_cell(mt.group(2))} | "
                   f"{r['expected_clip_id']} / {r['expected_category']} | {r['output']['clip_id']} |")
    out.append("")
    out.append("> Bu etiket değişiklikleri, v1 golden set ile alınan `rules` modu sonuçları **görüldükten "
               "sonra** yapılmıştır. Gerekçe router tahmini değil, alan bilgisidir; ayrıntı aşağıda "
               "(`tests/golden_changelog.md`).")
    out.append("")
    if CHANGELOG.exists():
        body = CHANGELOG.read_text(encoding="utf-8").splitlines()
        first = next((i for i, ln in enumerate(body) if ln.startswith("## ")), len(body))
        body = body[first:]  # dosya başlığı ve giriş paragrafı rapora girmez
        out += [("#" + ln) if ln.startswith("## ") else ln for ln in body]  # ## -> ###
        out.append("")
    else:
        out += ["*Uyarı: `tests/golden_changelog.md` bulunamadı.*", ""]
    return out


def render(mode: str, model: str, m: dict, results: list[dict]) -> str:
    def verdict(ok: bool) -> str:
        return "GEÇTİ" if ok else "KALDI"

    th = THRESHOLDS
    rows = [
        ("Top-1 doğruluk", f"{m['top1']:.1f}%", f"≥ %{th['top1']:.0f}", m["top1"] >= th["top1"]),
        ("Kategori doğruluğu", f"{m['category']:.1f}%", f"≥ %{th['category']:.0f}", m["category"] >= th["category"]),
        ("Geçersiz clip_id oranı", f"{m['invalid']:.1f}%", "= %0", m["invalid"] == th["invalid"]),
        ("Adversarial doğru reddetme", f"{m['adversarial']:.1f}%", f"≥ %{th['adversarial']:.0f}", m["adversarial"] >= th["adversarial"]),
        ("p95 gecikme", f"{m['p95']:.0f} ms", f"< {th['p95']:.0f} ms", m["p95"] < th["p95"]),
        ("Tekrar tutarlılığı", f"{m['repeat']:.1f}%", "= %100", m["repeat"] >= th["repeat"]),
    ]
    passed = sum(r[3] for r in rows)
    out = [
        "# eval_report.md — Git Acil Servis",
        "",
        f"- **Tarih:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **Mod:** `{mode}`" + (f" · **Model:** `{model}`" if mode == "llm" else " (yalnızca deterministik Katman 1, LLM çağrılmadı)"),
        f"- **Altın set:** `tests/golden_eval.json` · {m['n']} soru",
        f"- **Komut:** `python eval.py --mode {mode}`" + (f" --model {model}" if mode == "llm" else ""),
        f"- **Ham sonuçlar:** `eval_results_{mode}.json`",
        "",
        f"## Kabul Eşikleri (SPEC.md §5) — {passed}/{len(rows)} GEÇTİ",
        "",
        "| Metrik | Ölçülen | Eşik | Sonuç |",
        "|---|---:|---:|---|",
    ]
    out += [f"| {a} | {b} | {c} | {verdict(d)} |" for a, b, c, d in rows]
    out += [
        "",
        "## Ek Metrikler",
        "",
        "| Metrik | Değer |",
        "|---|---:|",
        f"| Fallback oranı (SYS-* dönen) | {m['fallback']:.1f}% |",
        f"| p50 gecikme | {m['p50']:.0f} ms |",
        f"| p95 gecikme | {m['p95']:.0f} ms |",
    ]
    for layer, cnt in m["layers"].items():
        out.append(f"| Karar katmanı: {layer} | {cnt} / {m['n']} ({pct(cnt, m['n']):.1f}%) |")
    out += [
        "",
        "## Tip Bazında Top-1 Doğruluk",
        "",
        "| Tip | Doğru / Toplam | Doğruluk |",
        "|---|---:|---:|",
    ]
    for t, (ok, tot) in m["per_type"].items():
        out.append(f"| {t} | {ok} / {tot} | {pct(ok, tot):.1f}% |")
    out += ["", "## Tekrar Tutarlılığı", "", "| Tekrar | Orijinal | Orijinal clip_id | Tekrar clip_id | Aynı mı |",
            "|---|---|---|---|---|"]
    out += [f"| {x['id']} | {x['orig']} | {x['orig_clip']} | {x['clip']} | {'evet' if x['same'] else 'HAYIR'} |"
            for x in m["repeat_rows"]]

    wrong = [r for r in results if not r["top1_ok"]]
    out += ["", f"## Hatalı Tahminler ({len(wrong)})", ""]
    if wrong:
        out += ["| id | tip | soru | beklenen | tahmin | reason |", "|---|---|---|---|---|---|"]
        for r in wrong:
            o = r["output"]
            out.append(f"| {r['id']} | {r['type']} | {md_cell(r['question'])} | {r['expected_clip_id']} | "
                       f"{o['clip_id']} ({o['confidence']:.2f}) | {md_cell(o['reason'], 120)} |")
    else:
        out.append("Hatalı tahmin yok.")
    out.append("")
    out += revisions_section(results)
    out += ["## Hata Analizi", "", "<!-- Bu bölüm öğrenci tarafından elle yazılacaktır. -->", ""]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Git Acil Servis eval koşucusu")
    ap.add_argument("--mode", choices=("rules", "llm"), default="rules")
    ap.add_argument("--model", help="OPENROUTER_MODEL değerini geçersiz kılar (llm modu)")
    ap.add_argument("--out", default="eval_report.md")
    args = ap.parse_args()

    if args.model:
        os.environ["OPENROUTER_MODEL"] = args.model
    results = run(args.mode)
    m = metrics(results)
    model = os.getenv("OPENROUTER_MODEL") or "qwen/qwen-2.5-7b-instruct"

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.write_text(render(args.mode, model, m, results), encoding="utf-8")
    raw_path = ROOT / f"eval_results_{args.mode}.json"
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump({"mode": args.mode, "model": model if args.mode == "llm" else None,
                   "metrics": {k: v for k, v in m.items() if k != "repeat_rows"},
                   "results": results}, f, ensure_ascii=False, indent=2)

    # Konsol çıktısı yalnızca ASCII: cp1254 konsolda da güvenli.
    print(f"mode={args.mode} n={m['n']} top1={m['top1']:.1f}% category={m['category']:.1f}% "
          f"invalid={m['invalid']:.1f}% adversarial={m['adversarial']:.1f}% "
          f"repeat={m['repeat']:.1f}% fallback={m['fallback']:.1f}% "
          f"p50={m['p50']:.0f}ms p95={m['p95']:.0f}ms")
    print(f"rapor: {out_path.name}  ham: {raw_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
