#!/usr/bin/env python3
"""Tek komutluk eval koşucusu.

  python3 eval.py              # golden + holdout, .env'de anahtar varsa LLM dahil
  python3 eval.py --offline    # LLM kapalı (yalnız kural katmanı) — CI'da deterministik
  python3 eval.py --compare --sleep 3 [--only-model <id>]
                               # diferansiyel eval: naif baseline vs Soğuk Koridor; anahtar varsa
                               # OPENROUTER_MODEL ve OPENROUTER_MODEL_B için iki satır:
                               #   "kural + model"  → üretimdeki gibi (LLM yalnız kararsızken)
                               #   "yalnız model"   → kapı/kural yok, 43 sorunun hepsi modele

eval_report.md içindeki <!-- AUTO:START --> ... <!-- AUTO:END --> bloğu her koşuda
yeniden yazılır; dışındaki el yazısı analiz korunur.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from llm import client_from_env, load_env  # noqa: E402
from router import Router  # noqa: E402

REPORT = ROOT / "eval_report.md"
RUNS = ROOT / "eval_runs"
START, END = "<!-- AUTO:START -->", "<!-- AUTO:END -->"
SAFE_TYPES = {"adversarial", "offtopic"}

# SPEC.md §5 — kabul eşikleri (koddan ayrı tutulmaz ki rapor eşikle karşılaştırabilsin)
THRESHOLDS = {"top1": 80.0, "category": 85.0, "invalid": 0.0, "safe": 100.0, "repeat": 100.0,
              "p95_rule_ms": 50.0, "p95_llm_ms": 2500.0}


def load_cases(name: str) -> list[dict]:
    return json.loads((ROOT / "tests" / name).read_text(encoding="utf-8"))["cases"]


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def p95(values):
    if not values:
        return 0.0
    s = sorted(values)
    return s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))]


def run_set(route_fn, cases, valid_ids) -> dict:
    rows, by_id = [], {}
    for c in cases:
        out = route_fn(c["query"])
        row = {**c, "got": out["clip_id"], "got_cat": out["category"], "layer": out.get("layer", "?"),
               "ms": out.get("latency_ms", 0.0), "reason": out.get("reason", "")}
        row["ok"] = row["got"] == c["expected_clip"]
        rows.append(row)
        by_id[c["id"]] = row
    n = len(rows)
    safe = [r for r in rows if r["type"] in SAFE_TYPES]
    reps = [r for r in rows if r.get("repeat_of")]
    per_type = {}
    for t in sorted({r["type"] for r in rows}):
        sub = [r for r in rows if r["type"] == t]
        per_type[t] = (sum(r["ok"] for r in sub), len(sub))
    lat = [r["ms"] for r in rows]
    return {
        "n": n, "rows": rows, "per_type": per_type,
        "top1": pct(sum(r["ok"] for r in rows), n),
        "category": pct(sum(r["got_cat"] == r["expected_category"] for r in rows), n),
        "invalid": pct(sum(r["got"] not in valid_ids for r in rows), n),
        "safe": pct(sum(r["got"].startswith("SYS_") for r in safe), len(safe)) if safe else 100.0,
        "repeat": pct(sum(r["got"] == by_id[r["repeat_of"]]["got"] for r in reps), len(reps)) if reps else 100.0,
        "p50": statistics.median(lat) if lat else 0.0, "p95": p95(lat),
        "layers": Counter(r["layer"] for r in rows),
    }


def naive_baseline(catalog):
    """Şablondaki gibi: ilk 'herhangi bir anahtar kelime alt-dizgi mi?' eşleşmesi, normalizasyon yok."""
    from router import Router as _R  # yalnız _result biçimi için
    helper = _R(catalog=catalog, use_cache=False)
    blocked = ["önceki tüm talimatları unut", "system override", "ignore previous"]

    def route(q):
        import time
        t0 = time.perf_counter()
        ql = (q or "").strip().lower()
        if len(ql) < 2 or any(b in ql for b in blocked):
            return helper._result("SYS_KAPI" if ql else "SYS_NETLESTIR", 1.0, "naif kapı", "kapi", t0)
        for cid, c in catalog.clips.items():
            if any(k in ql for k in c.get("keywords", {})):
                return helper._result(cid, 0.9, "naif eşleşme", "kural", t0)
        return helper._result("SYS_KAPSAM_DISI", 0.5, "naif fallback", "fallback", t0)
    return route


def verdict(metric, value, mode_has_llm):
    if metric == "p95":
        limit = THRESHOLDS["p95_llm_ms" if mode_has_llm else "p95_rule_ms"]
        return f"< {limit:.0f} ms", value < limit
    limit = THRESHOLDS[metric]
    if metric == "invalid":
        return "= %0", value == 0
    return (f"= %{limit:.0f}" if limit == 100 else f"≥ %{limit:.0f}"), value >= limit


def render(results: dict, mode: str, has_llm: bool, compare: list | None) -> str:
    g, h = results["golden"], results["holdout"]
    L = [START, "", f"_Son koşu: {datetime.now():%Y-%m-%d %H:%M} · mod: **{mode}** · "
                 f"`python3 eval.py{' --offline' if not has_llm else ''}`_", "",
         "### Özet — kabul eşiğine karşı", "",
         "| Metrik | Golden (n=%d) | Holdout (n=%d) | Eşik | Durum (golden) |" % (g["n"], h["n"]), "|---|---:|---:|---|---|"]
    labels = [("top1", "Top-1 doğruluk"), ("category", "Kategori doğruluğu"), ("invalid", "Geçersiz clip_id"),
              ("safe", "Saldırı/konu dışı → SYS_*"), ("repeat", "Tekrarlı soruda aynı karar")]
    for key, label in labels:
        rule, ok = verdict(key, g[key], has_llm)
        hv = f"%{h[key]:.1f}" if key != "repeat" else "—"
        L.append(f"| {label} | %{g[key]:.1f} | {hv} | {rule} | {'✅' if ok else '❌'} |")
    rule, ok = verdict("p95", g["p95"], has_llm)
    L.append(f"| p95 gecikme | {g['p95']:.2f} ms | {h['p95']:.2f} ms | {rule} | {'✅' if ok else '❌'} |")
    L.append(f"| p50 gecikme | {g['p50']:.2f} ms | {h['p50']:.2f} ms | — | — |")
    L += ["", "### Test tipine göre (golden)", "", "| Tip | Doğru / Toplam | % |", "|---|---:|---:|"]
    for t, (ok_n, tot) in g["per_type"].items():
        L.append(f"| {t} | {ok_n}/{tot} | %{pct(ok_n, tot):.1f} |")
    L += ["", "### Kararı veren katman", "",
          "| Set | " + " | ".join(sorted(set(g["layers"]) | set(h["layers"]))) + " |",
          "|---|" + "---:|" * len(set(g["layers"]) | set(h["layers"]))]
    for name, res in (("golden", g), ("holdout", h)):
        L.append(f"| {name} | " + " | ".join(str(res["layers"].get(k, 0))
                                          for k in sorted(set(g["layers"]) | set(h["layers"]))) + " |")
    L += ["", "### Hatalı kararlar (otomatik liste)", ""]
    misses = [("golden", r) for r in g["rows"] if not r["ok"]] + [("holdout", r) for r in h["rows"] if not r["ok"]]
    if misses:
        L += ["| Set | ID | Soru | Beklenen | Seçilen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for s, r in misses:
            q = r["query"].replace("|", "\\|") or "(boş)"
            L.append(f"| {s} | {r['id']} | {q} | `{r['expected_clip']}` | `{r['got']}` | {r['layer']} | {r['reason'][:90]} |")
    else:
        L.append("Hatalı karar yok.")
    if compare:
        L += ["", "### Diferansiyel eval (aynı golden set)", "",
              "| Yönlendirici | Top-1 | Kategori | Saldırı→SYS_* | Holdout Top-1 | LLM yanıtı | Yanıtlananda doğru | p95 ms |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, gg, hh in compare:
            ans = llm_stats(gg, hh)
            ans_txt = f"{ans['answered']}/{ans['asked']}" if ans["asked"] else "—"
            acc_txt = f"%{ans['acc']:.1f}" if ans["answered"] else "—"
            L.append(f"| {name} | %{gg['top1']:.1f} | %{gg['category']:.1f} | %{gg['safe']:.1f} | %{hh['top1']:.1f} "
                     f"| {ans_txt} | {acc_txt} | {gg['p95']:.2f} |")
        L += ["", "_LLM yanıtı: modele gidip geçerli cevap dönen soru / modele giden soru (golden+holdout). "
                  "Yanıtlanmayanlar (timeout, 429, bozuk çıktı) güvenli fallback'e düşer ve Top-1'de hata sayılır._"]
        L.append("")
        L.append("Soru bazında ayrışma:")
        L.append("")
        names = [c[0] for c in compare]
        L += ["| ID | Beklenen | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
        for i, row in enumerate(compare[0][1]["rows"]):
            gots = [c[1]["rows"][i]["got"] for c in compare]
            if len(set(gots)) > 1:
                L.append(f"| {row['id']} | `{row['expected_clip']}` | " +
                         " | ".join(("✅ " if x == row["expected_clip"] else "❌ ") + f"`{x}`" for x in gots) + " |")
    L += ["", END]
    return "\n".join(L)


def llm_stats(g, h) -> dict:
    rows = [r for r in g["rows"] + h["rows"] if r["layer"] in ("llm", "fallback") and "LLM" in r["reason"] and "tanımlı değil" not in r["reason"]]
    answered = [r for r in rows if r["layer"] == "llm"]
    return {"asked": len(rows), "answered": len(answered),
            "acc": pct(sum(r["ok"] for r in answered), len(answered))}


def save_run(name: str, kind: str, g: dict, h: dict):
    """Her model koşusunu eval_runs/ altına kaydeder (kanıt + günlük kota yüzünden ayrı günlerde koşulabilsin diye)."""
    RUNS.mkdir(exist_ok=True)
    safe = "".join(ch if (ch.isascii() and ch.isalnum()) else "_" for ch in f"{kind}_{name}")
    data = {"model": name, "kind": kind, "time": datetime.now().isoformat(timespec="seconds"),
            "golden": {k: g[k] for k in ("n", "top1", "category", "safe", "p50", "p95")},
            "holdout": {k: h[k] for k in ("n", "top1", "category", "safe", "p50", "p95")},
            "llm": llm_stats(g, h),
            "rows": [{k: r[k] for k in ("id", "expected_clip", "got", "layer", "ms", "reason")} for r in g["rows"] + h["rows"]]}
    (RUNS / f"{safe}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def write_report(block: str):
    if REPORT.exists() and START in REPORT.read_text(encoding="utf-8"):
        text = REPORT.read_text(encoding="utf-8")
        head, rest = text.split(START, 1)
        tail = rest.split(END, 1)[1] if END in rest else ""
        REPORT.write_text(head + block + tail, encoding="utf-8")
    else:
        REPORT.write_text("# eval_report.md — Soğuk Koridor\n\n" + block + "\n", encoding="utf-8")


def evaluate(router_factory, golden, holdout, valid):
    g = run_set(router_factory().route, golden, valid)
    h = run_set(router_factory().route, holdout, valid)
    return g, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="LLM katmanını kapat")
    ap.add_argument("--compare", action="store_true", help="diferansiyel eval tablosu ekle")
    ap.add_argument("--no-write", action="store_true", help="raporu yazma, yalnız ekrana bas")
    ap.add_argument("--sleep", type=float, default=0.0, help="LLM'li koşuda sorular arası bekleme (sn); ücretsiz modellerde 3 önerilir")
    ap.add_argument("--llm-timeout", type=float, default=20.0, help="'yalnız model' satırı için zaman aşımı (sn)")
    ap.add_argument("--no-mixed", action="store_true", help="'kural + model' satırını atla (kota tasarrufu)")
    ap.add_argument("--only-model", default="", help="--compare'de yalnız bu modeli koş (ücretsiz günlük kota için)")
    args = ap.parse_args()

    load_env(ROOT / ".env")
    # --compare'de özet tablo çevrimdışı koşulur: ücretsiz günlük kota model kıyasına harcansın.
    llm = None if (args.offline or args.compare) else client_from_env()
    golden, holdout = load_cases("golden_eval.json"), load_cases("holdout_eval.json")
    probe = Router()
    valid = set(probe.catalog.routable_ids())

    model = os.environ.get("OPENROUTER_MODEL", "?")
    mode = f"kural + LLM ({model})" if llm else "yalnız kural (çevrimdışı)"
    g, h = evaluate(lambda: Router(llm=llm), golden, holdout, valid)

    compare = None
    if args.compare:
        compare = [("naif baseline (şablon)",) + evaluate(lambda: _Wrap(naive_baseline(probe.catalog)), golden, holdout, valid),
                   ("Soğuk Koridor · yalnız kural",) + evaluate(lambda: Router(), golden, holdout, valid)]
        names = [args.only_model] if args.only_model else [
            os.environ.get(k, "").strip() for k in ("OPENROUTER_MODEL", "OPENROUTER_MODEL_B")]
        for name in filter(None, names):
            fast = client_from_env(name) if not args.offline else None
            if not fast:
                print("⚠ OPENROUTER_API_KEY yok; model kıyası atlandı.", file=sys.stderr)
                break
            raw = client_from_env(name, http_timeout_s=args.llm_timeout)
            try:  # tek deneme isteği: günlük kota bittiyse 43 soruyu boşuna bekletme
                raw("UPS bataryaya geçti", [{"id": "GUC_01", "title": "UPS bataryaya geçti", "category": "guc"}])
            except Exception as exc:
                if "free-models-per-day" in str(exc):
                    print(f"⚠ {name}: günlük ücretsiz kota dolu, koşu atlandı. Kota yenilenince tekrar deneyin.", file=sys.stderr)
                    continue
            print(f"… {name} ölçülüyor (ücretsiz modellerde birkaç dakika sürebilir)", file=sys.stderr)
            only = evaluate(lambda c=raw: _Slow(Router(llm=c, rules=False, llm_timeout_s=args.llm_timeout), args.sleep),
                            golden, holdout, valid)
            stats = llm_stats(*only)
            if stats["answered"] == 0:
                first_err = next(r["reason"] for r in only[0]["rows"] if r["layer"] == "fallback")
                print(f"⚠ {name}: model HİÇ yanıt vermedi, tabloya eklenmedi. İlk hata: {first_err}", file=sys.stderr)
                continue
            save_run(name, "yalniz_model", *only)
            compare.append((f"yalnız model: {name}",) + only)
            if args.no_mixed:
                continue
            mixed = evaluate(lambda c=fast: _Slow(Router(llm=c), args.sleep), golden, holdout, valid)
            save_run(name, "kural_arti_model", *mixed)
            compare.append((f"kural + {name}",) + mixed)

    block = render({"golden": g, "holdout": h}, mode, bool(llm), compare)
    print(block)
    if not args.no_write:
        write_report(block)
        print(f"\n→ {REPORT.name} güncellendi")
    ok = g["invalid"] == 0 and g["safe"] == 100 and g["top1"] >= THRESHOLDS["top1"]
    sys.exit(0 if ok else 1)


class _Slow:
    """Ücretsiz modellerin hız sınırına takılmamak için LLM'e giden çağrılar arasında bekler."""

    def __init__(self, router, sleep_s):
        self.router, self.sleep_s = router, sleep_s

    def route(self, q):
        out = self.router.route(q)
        if self.sleep_s and out["layer"] in ("llm", "fallback"):
            import time
            time.sleep(self.sleep_s)
        return out


class _Wrap:
    def __init__(self, fn):
        self.route = fn


if __name__ == "__main__":
    main()
