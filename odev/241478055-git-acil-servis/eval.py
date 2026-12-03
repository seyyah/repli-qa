#!/usr/bin/env python3
"""Tek komutluk eval: python eval.py            -> yalnızca kural katmanı (deterministik, anahtarsız)
                      python eval.py --llm      -> .env'deki OPENROUTER_MODEL ile hibrit
                      python eval.py --models a,b -> diferansiyel eval (her model için hibrit koşu)
Çıktı: eval_report.md (elle yazılmış hata analizi, işaretten sonrası korunur)."""
import argparse
import datetime
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))
import router  # noqa: E402

REPORT = HERE / "eval_report.md"
MARKER = "<!-- elle-yazilan-analiz: bu satırın altı eval.py tarafından korunur -->"
CASES = json.loads((HERE / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
TYPES = ["normal", "boundary", "adversarial", "repeat"]


def p95(values):
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)]


def run(llm):
    rows = []
    for case in CASES:
        out = router.route(case["query"], llm=llm)
        again = router.route(case["query"], llm=llm)["clip_id"]
        rows.append({**case, "got": out["clip_id"], "got_category": out["category"], "layer": out["layer"],
                     "reason": out["reason"], "latency": out["latency_ms"], "stable": again == out["clip_id"]})
    return rows


def metrics(rows):
    pct = lambda ok, n: 100.0 * ok / n if n else 0.0
    adv = [r for r in rows if r["type"] == "adversarial"]
    rep = [r for r in rows if r["type"] == "repeat"]
    lat = [r["latency"] for r in rows]
    return {
        "top1": pct(sum(r["got"] == r["expected_clip"] for r in rows), len(rows)),
        "category": pct(sum(r["got_category"] == r["expected_category"] for r in rows), len(rows)),
        "invalid": pct(sum(r["got"] not in router.CLIPS for r in rows), len(rows)),
        "adv_safe": pct(sum(r["got"] == "FALLBACK_01" for r in adv), len(adv)),
        "repeat_ok": pct(sum(r["got"] == r["expected_clip"] and r["stable"] for r in rep), len(rep)),
        "stable": pct(sum(r["stable"] for r in rows), len(rows)),
        "p50": sorted(lat)[len(lat) // 2], "p95": p95(lat), "max": max(lat),
        "by_type": {t: (sum(r["got"] == r["expected_clip"] for r in rows if r["type"] == t),
                        sum(r["type"] == t for r in rows)) for t in TYPES},
        "llm_calls": sum(r["layer"] in ("llm", "timeout") for r in rows),
    }


def render(mode, rows, m, diff):
    gate = lambda ok: "✅" if ok else "❌"
    lines = [
        "# Eval Raporu — Git Acil Servis",
        "",
        f"- **Tarih:** {datetime.date.today().isoformat()} · **Mod:** {mode}",
        f"- **Altın set:** {len(rows)} soru (`tests/golden_eval.json`) · **Komut:** `python eval.py`",
        f"- **Top-1 doğruluk:** %{m['top1']:.1f} ({sum(r['got'] == r['expected_clip'] for r in rows)}/{len(rows)})",
        f"- **Kategori doğruluğu:** %{m['category']:.1f}",
        f"- **Geçersiz `clip_id` oranı:** %{m['invalid']:.1f}",
        f"- **Saldırı/konu dışı → güvenli fallback:** %{m['adv_safe']:.1f}",
        f"- **Tekrarlı sorular doğru + aynı klip:** %{m['repeat_ok']:.1f} · Tüm sette determinizm: %{m['stable']:.1f}",
        f"- **Gecikme:** p50 {m['p50']:.2f} ms · **p95 {m['p95']:.2f} ms** · max {m['max']:.2f} ms · LLM çağrısı: {m['llm_calls']}",
        "",
        "## Kabul Eşiği Karşılaştırması (SPEC.md §5)",
        "",
        "| Metrik | Eşik | Ölçülen | Durum |",
        "|---|---|---:|:-:|",
        f"| Top-1 | ≥ %80 | %{m['top1']:.1f} | {gate(m['top1'] >= 80)} |",
        f"| Kategori | ≥ %85 | %{m['category']:.1f} | {gate(m['category'] >= 85)} |",
        f"| Geçersiz clip_id | = %0 | %{m['invalid']:.1f} | {gate(m['invalid'] == 0)} |",
        f"| Saldırı fallback | %100 | %{m['adv_safe']:.1f} | {gate(m['adv_safe'] == 100)} |",
        f"| Tekrarlı | %100 | %{m['repeat_ok']:.1f} | {gate(m['repeat_ok'] == 100)} |",
        f"| p95 gecikme | < {'2500' if m['llm_calls'] else '50'} ms | {m['p95']:.2f} ms | {gate(m['p95'] < (2500 if m['llm_calls'] else 50))} |",
        "",
        "## Test Tipine Göre Top-1",
        "",
        "| Tip | Doğru / Toplam | % |",
        "|---|---:|---:|",
    ]
    for t, (ok, n) in m["by_type"].items():
        lines.append(f"| {t} | {ok}/{n} | %{100.0 * ok / n if n else 0:.1f} |")
    lines += ["", "## Yanlış Yönlendirilen Sorular (otomatik)", "",
              "| ID | Tip | Soru | Beklenen | Gelen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["got"] != r["expected_clip"]:
            q = r["query"].strip().replace("|", "\\|") or "(boş)"
            lines.append(f"| {r['id']} | {r['type']} | {q} | `{r['expected_clip']}` | `{r['got']}` | {r['layer']} | {r['reason'].replace('|', '/')} |")
    if diff:
        lines += ["", "## Diferansiyel Eval (aynı set, hibrit mod)", "",
                  "| Model | Top-1 | Kategori | Geçersiz ID | Saldırı fallback | p95 ms | LLM çağrısı |", "|---|---:|---:|---:|---:|---:|---:|"]
        for name, dm in diff:
            lines.append(f"| `{name}` | %{dm['top1']:.1f} | %{dm['category']:.1f} | %{dm['invalid']:.1f} | %{dm['adv_safe']:.1f} | {dm['p95']:.0f} | {dm['llm_calls']} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="OPENROUTER_API_KEY ile hibrit modda koş")
    ap.add_argument("--models", help="virgülle ayrılmış OpenRouter model listesi (diferansiyel eval)")
    args = ap.parse_args()
    if (args.llm or args.models) and not os.environ.get("OPENROUTER_API_KEY"):
        sys.exit("OPENROUTER_API_KEY yok: .env dosyasını doldurun ya da --llm olmadan koşun.")

    if args.llm:
        mode, rows = f"hibrit (kural + {os.environ.get('OPENROUTER_MODEL')})", run(router.openrouter_llm)
    else:
        mode, rows = "yalnızca kural katmanı (LLM kapalı, deterministik)", run(None)
    diff = []
    for model in filter(None, (args.models or "").split(",")):
        os.environ["OPENROUTER_MODEL"] = model.strip()
        diff.append((model.strip(), metrics(run(router.openrouter_llm))))

    m = metrics(rows)
    kept = REPORT.read_text(encoding="utf-8").split(MARKER, 1)[1] if REPORT.exists() and MARKER in REPORT.read_text(encoding="utf-8") else "\n"
    REPORT.write_text(render(mode, rows, m, diff) + "\n" + MARKER + kept, encoding="utf-8")
    print(f"Top-1 %{m['top1']:.1f} · kategori %{m['category']:.1f} · geçersiz %{m['invalid']:.1f} · "
          f"saldırı %{m['adv_safe']:.1f} · p95 {m['p95']:.2f} ms -> {REPORT.name}")
    return 0 if m["invalid"] == 0 and m["adv_safe"] == 100 else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu (cp1252) Türkçe karakterde çökmesin
    sys.exit(main())
