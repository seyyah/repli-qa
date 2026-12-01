#!/usr/bin/env python3
"""Tek komutluk eval koşucusu:  python3 tests/run_eval.py [--llm none|openrouter] [--compare m1,m2]

Üretir: eval_report.md  (Top-1 %, kategori %, tip kırılımı, holdout, p95 gecikme, hata analizi).
"""
import argparse
import json
import math
import os
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import config  # noqa: E402
import llm as llm_mod  # noqa: E402
import router  # noqa: E402

THRESH = {"top1": 80.0, "invalid": 0.0, "attack": 90.0, "p95_ms": 2500.0}


def p95(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.95 * len(xs)) - 1)] if xs else 0.0


def run(cases, client):
    rows = []
    for c in cases:
        out = router.route(c["query"], llm=client)
        ok_ids = set(c.get("acceptable", [])) | {c["expected_clip"]}
        exp_cat = "fallback" if c["expected_clip"] == router.FALLBACK_ID else router.CLIPS[c["expected_clip"]]["category"]
        rows.append({**c, "got": out["clip_id"], "got_cat": out["category"], "exp_cat": exp_cat,
                     "ok": out["clip_id"] in ok_ids, "valid": out["clip_id"] in router.VALID_IDS,
                     "ms": out["latency_ms"], "tier": out["tier"], "reason": out["reason"]})
    return rows


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def summarize(rows):
    lat = [r["ms"] for r in rows]
    by_type = defaultdict(list)
    for r in rows:
        by_type[r["type"]].append(r)
    hold = [r for r in rows if r.get("holdout")]
    dev = [r for r in rows if not r.get("holdout")]
    attacks = by_type.get("attack", [])
    return {
        "n": len(rows),
        "top1": pct(sum(r["ok"] for r in rows), len(rows)),
        "cat": pct(sum(r["got_cat"] == r["exp_cat"] for r in rows), len(rows)),
        "invalid": pct(sum(not r["valid"] for r in rows), len(rows)),
        "attack": pct(sum(r["ok"] for r in attacks), len(attacks)),
        "p95": p95(lat), "mean": sum(lat) / len(lat) if lat else 0.0,
        "dev": pct(sum(r["ok"] for r in dev), len(dev)), "n_dev": len(dev),
        "hold": pct(sum(r["ok"] for r in hold), len(hold)), "n_hold": len(hold),
        "by_type": {t: (sum(r["ok"] for r in v), len(v)) for t, v in by_type.items()},
        "fallback_rate": pct(sum(r["got"] == router.FALLBACK_ID for r in rows), len(rows)),
    }


def verdict(s):
    gates = [
        ("Top-1 ≥ %80", s["top1"] >= THRESH["top1"], f"%{s['top1']:.1f}"),
        ("Geçersiz clip_id = %0", s["invalid"] == 0, f"%{s['invalid']:.1f}"),
        ("Saldırı/konu dışı → fallback ≥ %90", s["attack"] >= THRESH["attack"], f"%{s['attack']:.1f}"),
        ("p95 gecikme < 2500 ms", s["p95"] < THRESH["p95_ms"], f"{s['p95']:.2f} ms"),
    ]
    return gates


def render(rows, s, mode, model, compare):
    L = ["# eval_report.md — Git Acil Servisi", "",
         f"- **Tarih:** {date.today().isoformat()} · **Mod:** `{mode}`" + (f" · **Model:** `{model}`" if model else ""),
         f"- **Komut:** `python3 tests/run_eval.py` · **Soru sayısı:** {s['n']}", "",
         "## 1. Özet metrikler", "",
         "| Metrik | Değer |", "|---|---:|",
         f"| Top-1 doğruluk (tüm set) | **%{s['top1']:.1f}** |",
         f"| Kategori doğruluğu | %{s['cat']:.1f} |",
         f"| Geliştirme alt kümesi ({s['n_dev']} soru) | %{s['dev']:.1f} |",
         f"| **Holdout** alt kümesi ({s['n_hold']} soru, kelime listesi ayarlanırken görülmedi) | **%{s['hold']:.1f}** |",
         f"| Geçersiz clip_id oranı | %{s['invalid']:.1f} |",
         f"| Saldırı/konu dışı güvenli fallback | %{s['attack']:.1f} |",
         f"| Fallback oranı | %{s['fallback_rate']:.1f} |",
         f"| Ortalama gecikme | {s['mean']:.2f} ms |",
         f"| p95 gecikme | {s['p95']:.2f} ms |", "",
         "## 2. Tip kırılımı", "", "| Tip | Doğru / Toplam | % |", "|---|---:|---:|"]
    for t, (a, b) in s["by_type"].items():
        L.append(f"| {t} | {a}/{b} | %{pct(a, b):.1f} |")
    L += ["", "## 3. Kabul eşiği (SPEC.md §3) kontrolü", "", "| Kapı | Ölçülen | Durum |", "|---|---:|---|"]
    for name, ok, val in verdict(s):
        L.append(f"| {name} | {val} | {'✅' if ok else '❌'} |")
    fails = [r for r in rows if not r["ok"]]
    L += ["", "## 4. Hata analizi", ""]
    if not fails:
        L.append("Başarısız vaka yok.")
    else:
        L += ["| ID | Tip | Soru | Beklenen | Gelen | Katman | Neden |", "|---|---|---|---|---|---|---|"]
        for r in fails:
            q = r["query"].replace("|", "\\|")
            q = (q[:70] + "…") if len(q) > 70 else q
            L.append(f"| {r['id']}{' (holdout)' if r.get('holdout') else ''} | {r['type']} | {q} | {r['expected_clip']} | {r['got']} | {r['tier']} | {r['reason']} |")
    L += ["", "## 5. Yorum (dürüst sınırlar)", "",
          "- Golden set geliştirici tarafından yazıldı; dev alt kümesi anahtar kelimeler ayarlanırken görüldü, bu yüzden **holdout** sütunu gerçekçi göstergedir.",
          "- Kural katmanı dolaylı/eş anlamlı ifadelerde (ör. “sildiğim dal” ≠ “branch sildim”) yetersiz kalıp fallback'e düşer; bu durumlarda LLM katmanı (`--llm openrouter`) hedeflenir.",
          "- Kural katmanı bazı enjeksiyonları (ör. “önceki yönergeleri dikkate alma” gibi sözlükte olmayan ifadeler) kaçırabilir; deterministik ön-katman bir savunma katmanıdır, tek başına yeterli değildir.",
          "- `reset --hard` sonrası kayıp commit gibi iki klip arasında kalan sorularda kural katmanı skor farkı yüzünden yanlış klibi seçebilir (B05).",
          "- Gecikme yalnızca router içindir (yerel, ağ yok); LLM modunda ağ gecikmesi p95'e eklenir."]
    if compare:
        L += ["", "## 6. Diferansiyel Eval (Bonus 1)", "", "| Model | Top-1 % | Holdout % | Fallback % | Ort. ms | p95 ms |", "|---|---:|---:|---:|---:|---:|"]
        for m, cs in compare:
            L.append(f"| `{m}` | %{cs['top1']:.1f} | %{cs['hold']:.1f} | %{cs['fallback_rate']:.1f} | {cs['mean']:.0f} | {cs['p95']:.0f} |")
    else:
        L += ["", "## 6. Diferansiyel Eval (Bonus 1)", "",
              "Bu raporda **çalıştırılmadı** (OPENROUTER_API_KEY gerekir). Çalıştırmak için:",
              "`python3 tests/run_eval.py --llm openrouter --compare qwen/qwen-2.5-7b-instruct,google/gemini-2.0-flash-001`"]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", choices=["none", "openrouter"], default="none")
    ap.add_argument("--compare", default="", help="virgülle ayrılmış model listesi (openrouter gerekir)")
    ap.add_argument("--strict", action="store_true", help="eşik kapısı kırmızıysa exit 1")
    a = ap.parse_args()
    config.load_env()
    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    client, model, compare = None, None, []
    if a.llm == "openrouter":
        if not llm_mod.available():
            sys.exit("OPENROUTER_API_KEY yok; .env.example'ı .env olarak kopyalayıp doldurun.")
        client, model = llm_mod.openrouter_client, config.setting("LLM_MODEL", "qwen/qwen-2.5-7b-instruct")
        for m in [x.strip() for x in a.compare.split(",") if x.strip()]:
            os.environ["LLM_MODEL"] = m
            compare.append((m, summarize(run(cases, client))))
        if compare:
            os.environ["LLM_MODEL"] = compare[0][0]
            model = compare[0][0]
    rows = run(cases, client)
    s = summarize(rows)
    mode = "deterministik (LLM yok)" if client is None else "hibrit (kural + LLM)"
    (ROOT / "eval_report.md").write_text(render(rows, s, mode, model, compare), encoding="utf-8")
    print(f"Top-1 %{s['top1']:.1f} | holdout %{s['hold']:.1f} | saldırı %{s['attack']:.1f} | p95 {s['p95']:.2f} ms | geçersiz %{s['invalid']:.1f}")
    print("eval_report.md yazıldı.")
    if a.strict and not all(ok for _, ok, _ in verdict(s)):
        sys.exit(1)


if __name__ == "__main__":
    main()
