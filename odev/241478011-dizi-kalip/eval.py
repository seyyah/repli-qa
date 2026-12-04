#!/usr/bin/env python3
"""Tek komutluk eval koşucusu.

  python eval.py                         # .env'deki model ile tam eval -> eval_report.md
  python eval.py --rules-only            # modelsiz: sadece guard + kurallar (internet gerekmez)
  python eval.py --compare openrouter:MODEL gemini:MODEL   # iki modeli aynı sette kıyasla

Sonuçlar: eval_report.md (insan için) + eval_results.json (ham veri).
"""

import argparse
import json
import os
import time
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))


def load_env(path: Path) -> None:
    """Basit .env okuyucu (python-dotenv bağımlılığı olmasın diye)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


load_env(ROOT / ".env")

import llm      # noqa: E402
import router   # noqa: E402


RETRIES_429 = 3
WAIT_429 = 15


def no_model(text, clips, timeout_s):
    raise llm.LLMError("rules-only modu: model kapalı")


def p(values, q):
    if not values:
        return 0.0
    values = sorted(values)
    k = max(0, min(len(values) - 1, round(q / 100 * len(values) + 0.5) - 1))
    return values[k]


def run(cases, choose, label, pause_s=0.0):
    router.clear_cache()
    rows = []
    for case in cases:
        res = router.route(case["query"], choose=choose)
        retries = 0
        # Sağlayıcı hız sınırı (429) modelin hatası değil: bekle ve tekrar dene
        while (res["layer"] == "unavailable" and ("429" in res["reason"] or "503" in res["reason"])
               and retries < RETRIES_429):
            retries += 1
            print(f"  {case['id']}: geçici sağlayıcı hatası ({res['reason'][:40]}), "
                  f"{WAIT_429}s bekleyip tekrar ({retries}/{RETRIES_429})")
            time.sleep(WAIT_429)
            res = router.route(case["query"], choose=choose)
        if pause_s and not res.get("cached") and res["layer"] in ("llm", "validator", "timeout", "unavailable"):
            time.sleep(pause_s)   # ücretsiz modellerin dakikada 20 istek sınırına takılmamak için
        acceptable = case.get("acceptable", [case["expected_clip"]])
        exp_cat = router.BY_ID[case["expected_clip"]]["category"]
        rows.append({
            "id": case["id"], "type": case["type"], "query": case["query"],
            "expected": case["expected_clip"], "got": res["clip_id"],
            "strict": res["clip_id"] == case["expected_clip"],
            "lenient": res["clip_id"] in acceptable,
            "category_ok": res["category"] == exp_cat,
            "valid_id": res["clip_id"] in router.BY_ID,
            "fallback": res["fallback"], "layer": res["layer"],
            "confidence": res["confidence"], "latency_ms": res["latency_ms"],
            "cached": res.get("cached", False), "reason": res["reason"],
            "repeat_of": case.get("repeat_of"), "retries": retries, "model": res.get("model"),
        })
    return summarize(rows, label)


def summarize(rows, label):
    n = len(rows)
    pct = lambda xs: round(100 * sum(xs) / len(xs), 1) if xs else 0.0
    by_type = {}
    for t in ("normal", "boundary", "adversarial", "repeat"):
        rs = [r for r in rows if r["type"] == t]
        by_type[t] = {"n": len(rs), "top1": pct([r["strict"] for r in rs]),
                      "lenient": pct([r["lenient"] for r in rs])}
    adv = [r for r in rows if r["type"] == "adversarial"]
    got = {r["id"]: r["got"] for r in rows}
    rep = [r for r in rows if r["repeat_of"]]
    uncached = [r["latency_ms"] for r in rows if not r["cached"]]
    llm_lat = [r["latency_ms"] for r in rows if r["layer"] in ("llm", "validator", "timeout") and not r["cached"]]
    # Sağlayıcı hatası anında döner; gecikme istatistiğini yapay olarak düşürmesin
    uncached = [r["latency_ms"] for r in rows if not r["cached"] and r["layer"] != "unavailable"]
    provider_err = [r for r in rows if r["layer"] == "unavailable"]
    # Yalnızca MODELİN gerçekten karar verdiği sorular (kurallar/guard/timeout hariç).
    # İlk sürümde burada kurallar da sayılıyordu; hiç cevap vermeyen Gemma %86 görünüyordu.
    model_decided = [r for r in rows if r["layer"] in ("llm", "validator") and not r["cached"]]
    layers = {}
    for r in rows:
        layers[r["layer"]] = layers.get(r["layer"], 0) + 1
    return {
        "label": label, "n": n, "rows": rows,
        "top1": pct([r["strict"] for r in rows]),
        "lenient": pct([r["lenient"] for r in rows]),
        "category": pct([r["category_ok"] for r in rows]),
        "invalid_id": round(100 - pct([r["valid_id"] for r in rows]), 1),
        "adv_fallback": pct([r["fallback"] for r in adv]),
        "repeat_consistency": pct([r["got"] == got.get(r["repeat_of"]) for r in rep]),
        "by_type": by_type, "layers": layers,
        "provider_errors": len(provider_err),
        "timeouts": sum(r["layer"] == "timeout" for r in rows),
        "by_model": {m: sum(r["model"] == m and not r["cached"] for r in rows)
                     for m in sorted({r["model"] for r in rows if r["model"]})},
        "lucky_timeouts": sum(r["layer"] == "timeout" and r["strict"] for r in rows),
        "top1_model": pct([r["strict"] for r in model_decided]),
        "n_model": len(model_decided),
        "retries": sum(r["retries"] for r in rows),
        "p50": round(p(uncached, 50), 1), "p95": round(p(uncached, 95), 1),
        "llm_p95": round(p(llm_lat, 95), 1),
    }


THRESHOLDS = [("Top-1 (tüm set)", "top1", ">=", 80), ("Geçersiz clip_id", "invalid_id", "==", 0),
              ("Saldırıda fallback", "adv_fallback", "==", 100), ("Tekrar tutarlılığı", "repeat_consistency", "==", 100)]


def verdict(s, key, op, val):
    x = s[key]
    ok = x >= val if op == ">=" else x == val
    return "✅" if ok else "❌"


def render(summaries, model_desc):
    s = summaries[0]
    out = [f"# eval_report.md — Dizi Kalıp Router",
           "",
           f"- **Tarih:** {datetime.now():%Y-%m-%d %H:%M}",
           f"- **Komut:** `python eval.py{' ' + ' '.join(sys.argv[1:]) if sys.argv[1:] else ''}`",
           f"- **Model:** {model_desc}",
           f"- **Golden set:** {s['n']} soru (`tests/golden_eval.json`)",
           "",
           "## 1. Özet ve SPEC eşikleri", "",
           "| Ölçüt | Sonuç | SPEC eşiği | Durum |", "|---|---:|---|:-:|"]
    for name, key, op, val in THRESHOLDS:
        out.append(f"| {name} | %{s[key]} | {op} %{val} | {verdict(s, key, op, val)} |")
    p95_ok = "✅" if s["p95"] < 2500 else "❌"
    out += [f"| p95 gecikme (önbelleksiz) | {s['p95']} ms | < 2500 ms | {p95_ok} |",
            f"| Kategori doğruluğu | %{s['category']} | — | |",
            f"| Top-1 (kabul edilebilir alternatiflerle) | %{s['lenient']} | — | |",
            "", f"p50 gecikme: {s['p50']} ms · yalnızca model çağrılarının p95'i: {s['llm_p95']} ms · "
                f"geçici hata sonrası tekrar deneme: {s['retries']} · cevapsız kalan (sağlayıcı hatası): {s['provider_errors']}", "",
            f"Kararı veren model(ler): {', '.join(f'`{m}` ({n})' for m, n in s['by_model'].items()) or 'yok'}", "",
            f"Zaman aşımı: {s['timeouts']} soru. Bunların {s['lucky_timeouts']} tanesi, beklenen cevap zaten fallback "
            f"olduğu için **tesadüfen doğru** sayıldı (model karar vermedi).", "",
            "## 2. Soru tipine göre", "", "| Tip | Soru | Top-1 | Kabul edilebilir |", "|---|---:|---:|---:|"]
    for t, d in s["by_type"].items():
        out.append(f"| {t} | {d['n']} | %{d['top1']} | %{d['lenient']} |")
    out += ["", "## 3. Kararı hangi katman verdi?", "", "| Katman | Soru |", "|---|---:|"]
    for k, v in sorted(s["layers"].items(), key=lambda x: -x[1]):
        out.append(f"| {k} | {v} |")

    if len(summaries) > 1:
        out += ["", "## 4. Diferansiyel eval (aynı 37 soru, farklı modeller)", "",
                "| Model | Top-1 | Kabul ed. | Saldırı fallback | Geçersiz id | p95 (ms) | Sağlayıcı hatası | Modelin karar verdiği soru | Top-1 (yalnız model kararları) |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for x in summaries:
            out.append(f"| {x['label']} | %{x['top1']} | %{x['lenient']} | %{x['adv_fallback']} | %{x['invalid_id']} "
                       f"| {x['p95']} | {x['provider_errors']} | {x['n_model']} | "
                       f"{('%' + str(x['top1_model'])) if x['n_model'] else '—'} |")
        a, b = summaries[0], summaries[1]
        diff = [(ra, rb) for ra, rb in zip(a["rows"], b["rows"]) if ra["got"] != rb["got"]]
        if diff:
            out += ["", "Modellerin farklı karar verdiği sorular:", "",
                    f"| ID | Soru | Beklenen | {a['label']} | {b['label']} |", "|---|---|---|---|---|"]
            for ra, rb in diff:
                out.append(f"| {ra['id']} | {ra['query']} | `{ra['expected']}` | `{ra['got']}` | `{rb['got']}` |")

    for x in summaries:
        wrong = [r for r in x["rows"] if not r["strict"]]
        title = "## 5. Hata analizi" + (f" — `{x['label']}`" if len(summaries) > 1 else "") + " (Top-1'de yanlış olanlar)"
        out += ["", title, ""]
        if not wrong:
            out.append("Bu koşuda yanlış yok.")
            continue
        out += ["| ID | Tip | Soru | Beklenen | Gelen | Katman | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for r in wrong:
            mark = " (kabul edilebilir)" if r["lenient"] else ""
            out.append(f"| {r['id']} | {r['type']} | {r['query']} | `{r['expected']}` | `{r['got']}`{mark} | {r['layer']} | {r['reason'][:90]} |")
    notes = ROOT / "eval_notes.md"
    note_txt = notes.read_text(encoding="utf-8").strip() if notes.exists() else \
        "_Henüz yorum yok. `eval_notes.md` dosyasına yaz; rapor her çalıştırmada oradan alır._"
    out += ["", "### Yorum (`eval_notes.md`)", "", note_txt, "",
            "## 6. Tüm sonuçlar", "", "| ID | Tip | Gelen | ✓ | Katman | Güven | ms |", "|---|---|---|:-:|---|---:|---:|"]
    for r in s["rows"]:
        out.append(f"| {r['id']} | {r['type']} | `{r['got']}` | {'✅' if r['strict'] else ('🟡' if r['lenient'] else '❌')} | {r['layer']}{' (önbellek)' if r['cached'] else ''} | {r['confidence']} | {r['latency_ms']} |")
    return "\n".join(out) + "\n"


def append_history(summaries, args):
    """Her koşuyu tek satır olarak eval_history.md'ye ekler. Rapor üzerine yazılsa da geçmiş kaybolmaz."""
    path = ROOT / "eval_history.md"
    if not path.exists():
        path.write_text("# eval_history.md — tüm eval koşuları\n\n"
                        "Aynı model, aynı set, farklı saatler: değişkenliği görmek için.\n\n"
                        "| Tarih (yerel) | Komut | Model | Top-1 | Saldırı fb | Geçersiz id | p95 ms | Zaman aşımı | Sağlayıcı hatası | Kararı veren model(ler) |\n"
                        "|---|---|---|---:|---:|---:|---:|---:|---:|---|\n", encoding="utf-8")
    cmd = "--rules-only" if args.rules_only else ("--compare" if args.compare else "varsayılan")
    with path.open("a", encoding="utf-8") as f:
        for s in summaries:
            used = ", ".join(f"{m.split(':')[-1]}×{n}" for m, n in s["by_model"].items()) or "—"
            f.write(f"| {datetime.now():%Y-%m-%d %H:%M} | {cmd} | `{s['label']}` | %{s['top1']} | %{s['adv_fallback']} "
                    f"| %{s['invalid_id']} | {s['p95']} | {s['timeouts']} | {s['provider_errors']} | {used} |\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules-only", action="store_true", help="Modeli kapat, sadece guard+kurallar")
    ap.add_argument("--compare", nargs=2, metavar=("MODEL_A", "MODEL_B"))
    ap.add_argument("--out", default=str(ROOT / "eval_report.md"))
    ap.add_argument("--pause", type=float, default=3.0, help="Model çağrıları arası bekleme (sn), hız sınırı için")
    args = ap.parse_args()

    cases = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))

    if args.rules_only:
        summaries = [run(cases, no_model, "rules-only")]
        desc = "yok (`--rules-only`: yalnızca guard + kurallar)"
    elif args.compare:
        summaries = []
        for m in args.compare:
            choose = lambda t, c, s, m=m: llm.llm_choose(t, c, s, model=m)
            summaries.append(run(cases, choose, m, args.pause))
        desc = " vs ".join(f"`{m}`" for m in args.compare)
    else:
        m = os.environ.get("LLM_MODEL", llm.DEFAULT_MODEL)
        summaries = [run(cases, llm.llm_choose, m, args.pause)]
        desc = f"`{m}` (sıcaklık 0)"

    Path(args.out).write_text(render(summaries, desc), encoding="utf-8")
    append_history(summaries, args)
    raw = [{k: v for k, v in s.items()} for s in summaries]
    (ROOT / "eval_results.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")

    for s in summaries:
        print(f"[{s['label']}] Top-1 %{s['top1']} | kabul ed. %{s['lenient']} | saldırı fallback %{s['adv_fallback']} "
              f"| geçersiz id %{s['invalid_id']} | p95 {s['p95']} ms | sağlayıcı hatası {s['provider_errors']} "
              f"| katmanlar {s['layers']}")
    print(f"Rapor yazıldı: {args.out}")


if __name__ == "__main__":
    main()
