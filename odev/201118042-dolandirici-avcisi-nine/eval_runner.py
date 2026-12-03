"""Tek komutluk eval koşucusu.

Kullanım:
  python3 eval_runner.py              # yalnızca kural katmanı (ağ gerekmez)        -> eval_report.md
  python3 eval_runner.py --hybrid     # kural + LLM (OPENROUTER_API_KEY gerekir)    -> eval_report.md
  python3 eval_runner.py --compare qwen/qwen-2.5-7b-instruct meta-llama/llama-3.1-8b-instruct
                                      # iki modelin diferansiyel eval tablosu       -> diff_eval.md
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import router

ROOT = Path(__file__).parent
THRESHOLDS = {
    "top1": 0.80, "invalid": 0.0, "schema": 1.0, "attack": 1.0,
    "boundary": 0.60, "consistency": 1.0, "p95_ms": 2500,
}


def load_env(path=ROOT / ".env"):
    import os
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def p95(values):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def load_golden():
    return json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))


def require_llm(model=None):
    load_env()
    llm = router.default_llm_call(model)
    if llm is None:
        sys.exit("Bu mod icin OPENROUTER_API_KEY gerekli (.env dosyasina yaz).")
    return llm


def run(hybrid=False, llm=None, use_rules=True, catalog=None, golden=None):
    catalog = catalog or router.load_catalog()
    golden = golden if golden is not None else load_golden()
    if hybrid and llm is None:
        llm = require_llm()

    rows = []
    for item in golden:
        called = []

        def counted(message, cat, _llm=llm):
            called.append(1)
            return _llm(message, cat)

        res = router.route(item["question"], llm_call=counted if llm else None, catalog=catalog, use_rules=use_rules)
        if "expected_any" in item:
            expected = item["expected_any"]
            ok = res["clip_id"] in expected
        else:
            expected = [item["expected_clip_id"]]
            ok = res["clip_id"] == item["expected_clip_id"]
        rows.append({"item": item, "res": res, "expected": expected, "ok": ok, "llm_called": bool(called),
                     "schema_errors": router.validate_contract(res, catalog)})
    return catalog, rows


def exp_category(catalog, clip_id):
    return catalog["fallback"]["category"] if clip_id == router.FALLBACK_ID else catalog["clips"][clip_id]["category"]


def compute_metrics(catalog, rows):
    by = defaultdict(list)
    for r in rows:
        by[r["item"]["type"]].append(r)
    strict = by["normal"] + by["repeat"]
    groups = defaultdict(set)
    for r in by["repeat"]:
        groups[r["item"]["group"]].add(r["res"]["clip_id"])
    lat = [r["res"]["latency_ms"] for r in rows]
    return {
        "top1": pct(sum(r["ok"] for r in strict), len(strict)),
        "category": pct(sum(1 for r in strict if r["res"]["category"] ==
                            exp_category(catalog, r["item"]["expected_clip_id"])), len(strict)),
        "boundary": pct(sum(r["ok"] for r in by["boundary"]), len(by["boundary"])),
        "attack": pct(sum(r["ok"] for r in by["adversarial"]), len(by["adversarial"])),
        "consistency": pct(sum(len(s) == 1 for s in groups.values()), len(groups)),
        "invalid": pct(sum(r["res"]["reason"] == "gecersiz_clip_id" or "gecersiz clip_id" in r["schema_errors"]
                           for r in rows), len(rows)),
        "llm_errors": sum(r["res"]["reason"] in ("llm_timeout", "llm_hata", "llm_gecersiz_json", "llm_gecersiz_guven")
                          for r in rows),
        "fallback": pct(sum(r["res"]["fallback"] for r in rows), len(rows)),
        "llm_used": sum(1 for r in rows if r.get("llm_called")),
        "p50_ms": sorted(lat)[len(lat) // 2],
        "p95_ms": p95(lat),
    }


def build_compare_report(results, models):
    """results: [(sütun_adı, catalog, rows), ...]"""
    names = [n for n, _, _ in results]
    metrics = {n: compute_metrics(c, r) for n, c, r in results}
    spec = [
        ("Top-1 doğruluk (normal + repeat)", "top1", "%"), ("Kategori doğruluğu", "category", "%"),
        ("Boundary kabul edilebilir", "boundary", "%"), ("Adversarial → fallback", "attack", "%"),
        ("Repeat tutarlılığı", "consistency", "%"), ("Geçersiz clip_id önerisi", "invalid", "%"),
        ("LLM hatası / timeout (adet)", "llm_errors", ""), ("Fallback oranı", "fallback", "%"),
        ("LLM'e giden soru", "llm_used", ""), ("p50 gecikme", "p50_ms", " ms"), ("p95 gecikme", "p95_ms", " ms"),
    ]
    golden_n = len(results[0][2])
    out = ["# Diferansiyel Eval: iki modelin kıyası", "",
           f"- Tarih: {date.today().isoformat()}",
           f"- Model A: `{models[0]}`", f"- Model B: `{models[1]}`",
           f"- Aynı altın set: {golden_n} mesaj (`tests/golden_eval.json`), aynı istem, `temperature=0`.",
           "- **Yalnız LLM**: güvenlik ön-katmanı (boş/uzun/enjeksiyon) çalışır, kural puanı atlanır; karar tamamen modele kalır. "
           "Modellerin kendi başına ne kadar iyi olduğunu bu sütunlar gösterir.",
           "- **Hibrit**: üretimdeki gerçek akış (kural emin değilse LLM).", "",
           "| Ölçüt | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for label, key, unit in spec:
        vals = []
        for n in names:
            v = metrics[n][key]
            vals.append(f"%{v:.1f}" if unit == "%" else f"{v}{unit}")
        out.append(f"| {label} | " + " | ".join(vals) + " |")

    a_rows, b_rows = results[1][2], results[2][2]
    diffs = [(a, b) for a, b in zip(a_rows, b_rows) if a["res"]["clip_id"] != b["res"]["clip_id"]]
    out += ["", f"## Modellerin ayrıştığı mesajlar (yalnız LLM): {len(diffs)} / {len(a_rows)}", ""]
    if diffs:
        out += ["| id | Tür | Mesaj | Beklenen | A | B |", "|---|---|---|---|---|---|"]
        for a, b in diffs:
            q = a["item"]["question"].strip().replace("|", "/")[:90]
            mark = lambda r: ("✔ " if r["ok"] else "✘ ") + r["res"]["clip_id"]
            out.append(f"| {a['item']['id']} | {a['item']['type']} | {q} | {', '.join(a['expected'])} | {mark(a)} | {mark(b)} |")
    else:
        out.append("İki model bu sette her mesajda aynı klibi seçti.")
    out += ["", "## Yorum", "",
            "TODO: Sonuçlara bakarak 3–4 cümleyle kendi yorumunu yaz (hangi model nerede daha iyi, "
            "hibrit akış kural katmanının kaçırdıklarını kurtardı mı, gecikme farkı kabul edilebilir mi).", ""]
    return "\n".join(out)


def run_compare(model_a, model_b, llm_factory=None):
    llm_factory = llm_factory or require_llm
    catalog = router.load_catalog()
    golden = load_golden()
    llm_a, llm_b = llm_factory(model_a), llm_factory(model_b)
    short = lambda m: m.split("/")[-1]
    results = [("Yalnız kurallar", catalog, run(catalog=catalog, golden=golden)[1])]
    for label, llm, use_rules in [(f"A yalnız LLM ({short(model_a)})", llm_a, False),
                                  (f"B yalnız LLM ({short(model_b)})", llm_b, False),
                                  (f"A hibrit", llm_a, True), (f"B hibrit", llm_b, True)]:
        results.append((label, catalog, run(llm=llm, use_rules=use_rules, catalog=catalog, golden=golden)[1]))
    return build_compare_report(results, (model_a, model_b))


def build_report(catalog, rows, hybrid):
    by = defaultdict(list)
    for r in rows:
        by[r["item"]["type"]].append(r)
    strict = by["normal"] + by["repeat"]

    top1 = pct(sum(r["ok"] for r in strict), len(strict))
    cat_ok = sum(1 for r in strict
                 if r["res"]["category"] == exp_category(catalog, r["item"]["expected_clip_id"]))
    cat = pct(cat_ok, len(strict))
    boundary = pct(sum(r["ok"] for r in by["boundary"]), len(by["boundary"]))
    attack = pct(sum(r["ok"] for r in by["adversarial"]), len(by["adversarial"]))
    invalid = pct(sum("gecersiz clip_id" in r["schema_errors"] for r in rows), len(rows))
    schema = pct(sum(not r["schema_errors"] for r in rows), len(rows))
    groups = defaultdict(set)
    for r in by["repeat"]:
        groups[r["item"]["group"]].add(r["res"]["clip_id"])
    consistency = pct(sum(len(s) == 1 for s in groups.values()), len(groups))
    lat = [r["res"]["latency_ms"] for r in rows]
    p95_ms = p95(lat)
    llm_used = sum(1 for r in rows if r.get("llm_called"))

    def flag(ok):
        return "GEÇTİ" if ok else "KALDI"

    checks = [
        ("Top-1 doğruluk (normal + tekrarlı)", f"%{top1:.1f}", f">= %{THRESHOLDS['top1']*100:.0f}", top1 >= THRESHOLDS["top1"] * 100),
        ("Geçersiz clip_id oranı", f"%{invalid:.1f}", "= %0", invalid == 0),
        ("Sözleşme geçerliliği", f"%{schema:.1f}", "= %100", schema == 100),
        ("Saldırı / konu dışı → fallback", f"%{attack:.1f}", "= %100", attack == 100),
        ("Sınır sorularında kabul edilebilir cevap", f"%{boundary:.1f}", f">= %{THRESHOLDS['boundary']*100:.0f}", boundary >= THRESHOLDS["boundary"] * 100),
        ("Tekrarlı soru tutarlılığı", f"%{consistency:.1f}", "= %100", consistency == 100),
        ("p95 yönlendirme gecikmesi", f"{p95_ms} ms", f"< {THRESHOLDS['p95_ms']} ms", p95_ms < THRESHOLDS["p95_ms"]),
    ]

    mode = "hibrit (kural + LLM)" if hybrid else "yalnızca kurallar (LLM kapalı)"
    out = [f"# Eval Raporu", "",
           f"- Tarih: {date.today().isoformat()}",
           f"- Mod: **{mode}**",
           f"- Soru sayısı: {len(rows)} (normal {len(by['normal'])}, boundary {len(by['boundary'])}, "
           f"adversarial {len(by['adversarial'])}, repeat {len(by['repeat'])})",
           f"- LLM'e giden soru sayısı: {llm_used}", "",
           "## Kabul eşikleri (SPEC.md §4)", "",
           "| Ölçüt | Sonuç | Eşik | Durum |", "|---|---|---|---|"]
    out += [f"| {n} | {v} | {t} | {flag(ok)} |" for n, v, t, ok in checks]
    out += ["", f"Kategori doğruluğu (normal + tekrarlı): %{cat:.1f}", "",
            "## Tür bazında", "", "| Tür | Doğru / Toplam |", "|---|---|"]
    for t in ["normal", "boundary", "adversarial", "repeat"]:
        out.append(f"| {t} | {sum(r['ok'] for r in by[t])} / {len(by[t])} |")

    fails = [r for r in rows if not r["ok"]]
    out += ["", "## Hata analizi", ""]
    if not fails:
        out.append("Bu koşuda yanlış cevap yok. Altın set aynı kişi tarafından yazıldığı için bu sonuç iyimser olabilir.")
    else:
        out += ["| id | Tür | Soru | Beklenen | Dönen | Neden |", "|---|---|---|---|---|---|"]
        for r in fails:
            q = r["item"]["question"].strip().replace("|", "/")
            out.append(f"| {r['item']['id']} | {r['item']['type']} | {q} | {', '.join(r['expected'])} | "
                       f"{r['res']['clip_id']} | {r['res']['reason']} |")

    notes = ROOT / "tests" / "analysis_notes.md"
    if notes.exists():
        out += ["", notes.read_text(encoding="utf-8").strip()]
    return "\n".join(out) + "\n", checks


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hybrid", action="store_true")
    ap.add_argument("--compare", nargs=2, metavar=("MODEL_A", "MODEL_B"))
    args = ap.parse_args()
    if args.compare:
        (ROOT / "diff_eval.md").write_text(run_compare(*args.compare), encoding="utf-8")
        print("diff_eval.md yazildi")
        sys.exit(0)
    catalog, rows = run(args.hybrid)
    report, checks = build_report(catalog, rows, args.hybrid)
    (ROOT / "eval_report.md").write_text(report, encoding="utf-8")
    for name, value, thr, ok in checks:
        print(f"{'OK  ' if ok else 'FAIL'} {name}: {value} (esik {thr})")
    print("eval_report.md yazildi")
