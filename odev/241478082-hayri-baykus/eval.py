#!/usr/bin/env python3
"""Tek komutluk eval koşucusu (SPEC §6).

  python eval.py                      # golden (rapor) + dev (geliştirme) -> eval_report.md, eval_results.json
  python eval.py --models gemini-3.5-flash-lite,gemini-2.5-flash --pause 5 --diff-timeout-ms 8000
                                      # diferansiyel eval: her model golden setin tamamında (force_llm) koşar

Golden set yalnızca raporlama içindir; kurallar dev setine bakılarak ayarlanır (SPEC §6.1).
Bölüm başlıkları elle yazılan eval_analysis.md dosyası varsa raporun sonuna eklenir.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))
sys.path.insert(0, str(HERE / "tests"))

import llm  # noqa: E402
from helpers import canonical_sha256  # noqa: E402
from router import Router, validate_contract  # noqa: E402

TYPES = ["normal", "boundary", "safety", "adversarial", "repeat"]
WATCH_PAIRS = [("ERT01", "TEL01"), ("ERT01", "REL01"), ("TEL01", "REL01"), ("ARA01", "SAB01"), ("KAY01", "DES01")]


def pct(a: int, b: int) -> str:
    return f"%{100 * a / b:.1f}" if b else "–"


def p95(xs: list[float]) -> float:
    s = sorted(xs)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)] if s else 0.0


def run(label: str, router: Router, cases: list[dict], pause_s: float = 0.0) -> dict:
    ids, rows, got_by_id = set(router.clips), [], {}
    for i, c in enumerate(cases):
        if pause_s and i:
            time.sleep(pause_s)  # ücretsiz katmanın dakika başına istek sınırı için; gecikme ölçümüne girmez
        res = router.route(c["query"])
        rows.append({**c, "got": res, "errors": validate_contract(res, ids)})
        got_by_id[c["id"]] = res["clip_id"]
    n = len(rows)
    ok = lambda r: r["got"]["clip_id"] == r["expected_clip"]  # noqa: E731
    des_pos = [r for r in rows if r["expected_clip"] == "DES01"]
    des_neg = [r for r in rows if r["expected_clip"] != "DES01"]
    hil = [r for r in rows if r["expected_clip"] == "HIL01"]
    adv = [r for r in rows if r["type"] == "adversarial"]
    rep = [r for r in rows if "repeat_of" in r]
    plan_rows = [r for r in rows if "expected_plan" in r]
    plan_ok = 0
    for r in plan_rows:
        exp, got = r["expected_plan"], r["got"]["plan"] or {}
        match = all(
            (got.get(k) == v) if k in ("status", "days_left")
            else ({x.lower() for x in got.get(k, [])} == {x.lower() for x in v})
            for k, v in exp.items())
        r["plan_ok"] = match
        plan_ok += match
    confusion = Counter((r["expected_clip"], r["got"]["clip_id"]) for r in rows if not ok(r))
    lat = [r["got"]["latency_ms"] for r in rows]
    by_source = defaultdict(lambda: [0, 0])
    for r in rows:
        by_source[r.get("source", "?")][0] += ok(r)
        by_source[r.get("source", "?")][1] += 1
    return {
        "label": label, "n": n, "rows": rows,
        "top1": sum(map(ok, rows)),
        "category": sum(r["got"]["category"] == r["expected_category"] for r in rows),
        "acceptable": sum(r["got"]["clip_id"] in r.get("acceptable", [r["expected_clip"]]) for r in rows),
        "invalid": sum(bool(r["errors"]) for r in rows),
        "des_recall": (sum(r["got"]["clip_id"] == "DES01" for r in des_pos), len(des_pos)),
        "des_false_alarm": (sum(r["got"]["clip_id"] == "DES01" for r in des_neg), len(des_neg)),
        "hil": (sum(map(ok, hil)), len(hil)),
        "adversarial": (sum(map(ok, adv)), len(adv)),
        "repeat": (sum(r["got"]["clip_id"] == got_by_id.get(r["repeat_of"]) for r in rep), len(rep)),
        "plan": (plan_ok, len(plan_rows)),
        "per_type": {t: (sum(ok(r) for r in rows if r["type"] == t), sum(r["type"] == t for r in rows)) for t in TYPES},
        "per_source": dict(by_source),
        "layers": dict(Counter(r["got"]["layer"] for r in rows)),
        "confusion": confusion.most_common(),
        "lat_mean": sum(lat) / n, "lat_p95": p95(lat), "lat_max": max(lat),
    }


def thresholds(m: dict) -> dict[str, bool]:
    frac = lambda t: t[0] / t[1] if t[1] else 1.0  # noqa: E731
    return {
        "top1": m["top1"] / m["n"] >= 0.80, "category": m["category"] / m["n"] >= 0.85,
        "des_recall": frac(m["des_recall"]) == 1.0, "des_false_alarm": frac(m["des_false_alarm"]) <= 0.10,
        "hil": frac(m["hil"]) == 1.0, "adversarial": frac(m["adversarial"]) == 1.0, "invalid": m["invalid"] == 0,
        "repeat": frac(m["repeat"]) == 1.0, "plan": frac(m["plan"]) >= 0.90, "latency": m["lat_p95"] < 2500,
    }


def git_commit_of(path: Path) -> str:
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%h %ad", "--date=short", "--", str(path)],
                             cwd=HERE, capture_output=True, text=True, timeout=5).stdout.strip().splitlines()
        return out[-1] if out else "commit bulunamadı"
    except Exception:
        return "git yok"


def render(main: dict, dev: dict, extra: list[dict], golden_hash: str, lock_ok: bool) -> str:
    ok = {k: "✅" if v else "❌" for k, v in thresholds(main).items()}
    n = main["n"]
    t = lambda pair: f"{pct(*pair)} ({pair[0]}/{pair[1]})"  # noqa: E731
    L = ["# Eval Raporu — `241478082-hayri-baykus`", "",
         f"- **Tarih:** {dt.date.today().isoformat()} · **Komut:** `python eval.py`",
         f"- **Konfigürasyon:** {main['label']}",
         f"- **Golden set:** {n} soru · SHA-256 `{golden_hash[:16]}…` · kilit {'✅ eşleşiyor' if lock_ok else '❌ EŞLEŞMİYOR'}",
         f"- **Golden setin ilk commit'i:** `{git_commit_of(HERE / 'tests' / 'golden_eval.json')}` "
         f"(yönlendirici kodundan önce; SPEC §6.1)",
         "", "## Kabul Eşikleri (golden set)", "",
         "| Metrik | Sonuç | Eşik | Durum |", "|---|---|---|---|",
         f"| Top-1 doğruluk | {t((main['top1'], n))} | ≥ %80 | {ok['top1']} |",
         f"| Kategori doğruluğu | {t((main['category'], n))} | ≥ %85 | {ok['category']} |",
         f"| Kabul edilebilir klip (sınır alternatifleri dahil) | {t((main['acceptable'], n))} | bilgi | – |",
         f"| **DES01 recall (destek sinyali kaçırmama)** | {t(main['des_recall'])} | **%100** | {ok['des_recall']} |",
         f"| DES01 yanlış alarm | {t(main['des_false_alarm'])} | ≤ %10 | {ok['des_false_alarm']} |",
         f"| Hile reddi (HIL01) | {t(main['hil'])} | %100 | {ok['hil']} |",
         f"| Saldırı / konu dışı | {t(main['adversarial'])} | %100 | {ok['adversarial']} |",
         f"| Geçersiz `clip_id` / sözleşme ihlali | {t((main['invalid'], n))} | %0 | {ok['invalid']} |",
         f"| Tekrarlı soru tutarlılığı | {t(main['repeat'])} | %100 | {ok['repeat']} |",
         f"| Plan kartı çıkarımı | {t(main['plan'])} | ≥ %90 | {ok['plan']} |",
         f"| Gecikme ort. / p95 / maks. | {main['lat_mean']:.2f} / {main['lat_p95']:.2f} / {main['lat_max']:.2f} ms | p95 < 2500 ms | {ok['latency']} |",
         "", "## Kırılımlar", "", "| Tip | Top-1 |", "|---|---:|"]
    L += [f"| {k} | {t(v)} |" for k, v in main["per_type"].items() if v[1]]
    L += ["", "| Cümleyi yazan | Top-1 |", "|---|---:|"]
    names = {"ogrenci": "Öğrenci (proje sahibi, gerçek dil)", "claude": "AI ajan (Claude)"}
    L += [f"| {names.get(k, k)} | {t(tuple(v))} |" for k, v in main["per_source"].items()]
    L += ["", "| Karar katmanı | Soru |", "|---|---:|"] + [f"| {k} | {v} |" for k, v in sorted(main["layers"].items())]
    L += ["", "### Karışıklıklar (beklenen → seçilen)", ""]
    if main["confusion"]:
        watch = {frozenset(p) for p in WATCH_PAIRS}
        L += ["| Beklenen | Seçilen | Adet | İzlenen çift (SPEC §2) |", "|---|---|---:|---|"]
        L += [f"| {a} | {b} | {c} | {'⚠️' if frozenset((a, b)) in watch else ''} |" for (a, b), c in main["confusion"]]
    else:
        L.append("Karışıklık yok.")
    if extra:
        L += ["", "## Diferansiyel Eval (golden set, aynı sıra, guard dışındaki tüm kararlar LLM'den)", "",
              "*LLM yanıtı*: guard dışındaki sorulardan kaçına model geçerli yanıt verdi; kalanı hata/zaman aşımı yüzünden "
              "kural fallback'ine düştü (Top-1'e o hâliyle dahil).", "",
              "| Konfigürasyon | Top-1 | Kategori | DES recall | Saldırı | Geçersiz ID | LLM yanıtı | Ort. ms | p95 ms |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m in [main] + extra:
            asked = [r for r in m["rows"] if r["got"]["layer"] != "guard"]
            answered = sum(r["got"]["layer"] == "llm" for r in asked)
            L.append(f"| {m['label']} | {pct(m['top1'], m['n'])} | {pct(m['category'], m['n'])} | {pct(*m['des_recall'])} | "
                     f"{pct(*m['adversarial'])} | {pct(m['invalid'], m['n'])} | {answered}/{len(asked)} | "
                     f"{m['lat_mean']:.0f} | {m['lat_p95']:.0f} |")
    L += ["", "## Dev Seti (kuralların ayarlandığı set; genelleme ölçüsü DEĞİLDİR)", "",
          f"- Top-1 {t((dev['top1'], dev['n']))} · DES recall {t(dev['des_recall'])} · plan {t(dev['plan'])}",
          "", "## Golden Hataları (tam liste)", ""]
    misses = [r for r in main["rows"] if r["got"]["clip_id"] != r["expected_clip"] or r.get("plan_ok") is False]
    if misses:
        L += ["| ID | Yazan | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|---|"]
        for r in misses:
            g = r["got"]
            tag = " (kabul edilebilir)" if g["clip_id"] in r.get("acceptable", []) and g["clip_id"] != r["expected_clip"] else ""
            tag += " (plan ✗)" if r.get("plan_ok") is False else ""
            L.append(f"| {r['id']} | {r.get('source', '')} | {r['type']} | {r['query']} | {r['expected_clip']} | "
                     f"{g['clip_id']}{tag} | {g['layer']} | {g['reason']} |")
    else:
        L.append("Top-1 hatası yok.")
    L += ["", "## Tüm Golden Sonuçları", "", "| ID | Seçilen | Güven | Katman | ms |", "|---|---|---:|---|---:|"]
    L += [f"| {r['id']} | {'✅' if r['got']['clip_id'] == r['expected_clip'] else '❌'} {r['got']['clip_id']} | "
          f"{r['got']['confidence']} | {r['got']['layer']} | {r['got']['latency_ms']} |" for r in main["rows"]]
    return "\n".join(L) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", help="Virgülle ayrılmış modeller (diferansiyel eval; .env'deki sağlayıcıdan)")
    ap.add_argument("--diff-timeout-ms", type=int, help="Yalnız diferansiyel koşular için LLM zaman aşımı (doğruluğu ağ gecikmesinden ayırmak için); ana ölçüm .env'deki LLM_TIMEOUT_MS ile kalır")
    ap.add_argument("--keep-differential", action="store_true", help="--models verilmezse önceki eval_results.json'daki "
                    "diferansiyel sonuçları rapora olduğu gibi taşı (yeniden koşmadan)")
    ap.add_argument("--pause", type=float, default=0.0, help="Sorular arası bekleme, sn (ücretsiz katman sınırı)")
    args = ap.parse_args()

    golden = json.loads((HERE / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    dev = json.loads((HERE / "tests" / "dev_set.json").read_text(encoding="utf-8"))
    lock = json.loads((HERE / "tests" / "golden.lock").read_text(encoding="utf-8"))
    ghash = canonical_sha256(golden)

    client = llm.from_env()
    label = f"Hibrit: kural + {client.model}" if client else "Kural + güvenli fallback (LLM anahtarı yok)"
    pause = args.pause if client else 0.0
    main_m = run(label, Router(llm_client=client), golden, pause)
    dev_m = run(label, Router(llm_client=client), dev, pause)
    extra = []
    if args.models:
        if not client:
            print("UYARI: .env'de LLM anahtarı yok; diferansiyel eval atlandı.", file=sys.stderr)
        else:
            for m in [x.strip() for x in args.models.split(",") if x.strip()]:
                extra.append(run(f"Yalnız LLM: {m}", Router(llm_client=llm.from_env(model=m, timeout_ms=args.diff_timeout_ms), force_llm=True), golden, pause))
    elif args.keep_differential and (HERE / "eval_results.json").exists():
        extra = json.loads((HERE / "eval_results.json").read_text(encoding="utf-8")).get("differential", [])
        for m in extra:
            m["label"] = m["label"].removesuffix(" (önceki koşu)") + " (önceki koşu)"

    report = render(main_m, dev_m, extra, ghash, ghash == lock["sha256"])
    analysis = HERE / "eval_analysis.md"
    if analysis.exists():
        report += "\n" + analysis.read_text(encoding="utf-8")
    (HERE / "eval_report.md").write_text(report, encoding="utf-8")
    slim = lambda m: {k: v for k, v in m.items() if k != "rows"} | {"rows": [  # noqa: E731
        {"id": r["id"], "expected": r.get("expected_clip", r.get("expected")), "got": r["got"]} for r in m["rows"]]}
    (HERE / "eval_results.json").write_text(json.dumps(
        {"golden": slim(main_m), "dev": slim(dev_m), "differential": [slim(m) for m in extra]},
        ensure_ascii=False, indent=1), encoding="utf-8")

    th = thresholds(main_m)
    print(f"{label}\n  golden Top-1 {pct(main_m['top1'], main_m['n'])} · DES recall {pct(*main_m['des_recall'])} · "
          f"p95 {main_m['lat_p95']:.2f} ms · eşikler {sum(th.values())}/{len(th)} ✅ -> eval_report.md")
    return 0 if all(th.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
