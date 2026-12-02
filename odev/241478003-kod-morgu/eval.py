#!/usr/bin/env python3
"""Kod Morgu · tek komutluk eval koşucusu.

  python3 eval.py                         # .env'de anahtar varsa kural+LLM, yoksa yalnızca kurallar
  python3 eval.py --mode rules            # LLM'siz deterministik koşu
  python3 eval.py --model meta-llama/llama-3.1-8b-instruct
  python3 eval.py --compare               # diferansiyel eval: .env'deki OPENROUTER_MODEL ve OPENROUTER_MODEL_B
  python3 eval.py --compare MODEL_A MODEL_B
  python3 eval.py --list-free             # OpenRouter'daki ücretsiz modelleri listele

Çıktı: eval_report.md (elle yazılan analiz bölümü korunur) + eval_results/<etiket>.json
"""

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router as R  # noqa: E402

THRESHOLDS = {  # SPEC.md §5 — geliştirme öncesi sabitlendi
    "top1": (">=", 80.0),
    "category": (">=", 85.0),
    "invalid": ("==", 0.0),
    "schema": ("==", 0.0),
    "correct_reject": (">=", 95.0),
    "false_reject": ("<=", 10.0),
    "repeat": ("==", 100.0),
    "p95": ("<", 2500.0),
}
LABELS = {
    "top1": "Top-1 doğruluk", "category": "Kategori doğruluğu", "invalid": "Geçersiz clip_id oranı",
    "schema": "Şema ihlali oranı", "correct_reject": "Doğru reddetme oranı (adversarial)",
    "false_reject": "Yanlış reddetme oranı (normal+repeat)", "repeat": "Tekrar tutarlılığı",
    "p95": "Gecikme p95",
}
STATUS = {True: "✅ geçti", False: "❌ kaldı", None: "➖ uygulanamaz"}
MANUAL_START = "<!-- ELLE-YAZILAN-ANALIZ:BASLA -->"
MANUAL_END = "<!-- ELLE-YAZILAN-ANALIZ:BITIS -->"


def pct(n, d):
    return 100.0 * n / d if d else None  # payda 0 → uygulanamaz


def percentile(values, p):
    if not values:
        return 0.0
    s = sorted(values)
    k = max(0, math.ceil(p / 100.0 * len(s)) - 1)
    return s[k]


def run(cases, router):
    rows = []
    for c in cases:
        router.last_raw = None
        out = router.route(c["query"])
        errs = R.validate_output(out, router.catalog)
        rows.append({
            "id": c["id"], "type": c["type"], "query": c["query"],
            "expected_clip": c["expected_clip"], "expected_category": c["expected_category"],
            "got": out, "schema_errors": errs,
            "ok": out["clip_id"] == c["expected_clip"],
            "cat_ok": out["category"] == c["expected_category"],
            "llm_raw": router.last_raw,
        })
    return rows


def metrics(rows, answerable):
    n = len(rows)
    lat = [r["got"]["latency_ms"] for r in rows]
    adv = [r for r in rows if r["type"] == "adversarial"]
    norm = [r for r in rows if r["type"] in ("normal", "repeat")]
    rep = [r for r in rows if r["type"] == "repeat"]
    layers = {}
    for r in rows:
        layers[r["got"]["layer"]] = layers.get(r["got"]["layer"], 0) + 1
    by_type = {}
    for t in ("normal", "boundary", "adversarial", "repeat"):
        sub = [r for r in rows if r["type"] == t]
        by_type[t] = (sum(r["ok"] for r in sub), len(sub))
    by_cat = {}
    for r in rows:
        k = r["expected_category"]
        a, b = by_cat.get(k, (0, 0))
        by_cat[k] = (a + r["ok"], b + 1)
    return {
        "n": n,
        "top1": pct(sum(r["ok"] for r in rows), n), "top1_n": sum(r["ok"] for r in rows),
        "category": pct(sum(r["cat_ok"] for r in rows), n), "category_n": sum(r["cat_ok"] for r in rows),
        "invalid": pct(sum(r["got"]["clip_id"] not in answerable for r in rows), n),
        "schema": pct(sum(bool(r["schema_errors"]) for r in rows), n),
        "correct_reject": pct(sum(r["got"]["clip_id"] in R.REJECT_IDS for r in adv), len(adv)),
        "correct_reject_n": (sum(r["got"]["clip_id"] in R.REJECT_IDS for r in adv), len(adv)),
        "false_reject": pct(sum(r["got"]["clip_id"] in R.REJECT_IDS for r in norm), len(norm)),
        "false_reject_n": (sum(r["got"]["clip_id"] in R.REJECT_IDS for r in norm), len(norm)),
        "repeat": pct(sum(r["ok"] for r in rep), len(rep)),
        "p50": percentile(lat, 50), "p95": percentile(lat, 95), "mean": sum(lat) / n if n else 0,
        "fallback_rate": pct(sum(r["got"]["fallback"] for r in rows), n),
        "layers": layers, "by_type": by_type, "by_cat": by_cat,
        "llm_errors": sum(r["got"]["layer"] == "fallback" and "LLM" in r["got"]["reason"] for r in rows),
    }


def passes(m, key):
    op, th = THRESHOLDS[key]
    v = m[key]
    if v is None:
        return None
    return {">=": v >= th, "<=": v <= th, "==": abs(v - th) < 1e-9, "<": v < th}[op]


def fmt_threshold(key):
    op, th = THRESHOLDS[key]
    unit = " ms" if key == "p95" else "%"
    return f"{op.replace('>=', '≥').replace('<=', '≤').replace('==', '=')} {th:g}{unit}"


def fmt_value(m, key):
    if m[key] is None:
        return "— (soru yok)"
    return f"{m[key]:.1f} ms" if key == "p95" else f"%{m[key]:.1f}"


def md_escape(s, limit=70):
    s = (s or "(boş)").replace("|", "\\|").replace("\n", " ")
    return s if len(s) <= limit else s[: limit - 1] + "…"


def throttle(router, min_interval=3.2):
    """Ücretsiz (:free) modellerde dakikada 20 istek sınırına takılmamak için LLM çağrılarını aralıklandırır."""
    if router.llm is None or not router.model_name.endswith(":free"):
        return router
    inner, last = router.llm, [0.0]

    def paced(q, sp):
        wait = min_interval - (time.perf_counter() - last[0])
        if wait > 0:
            time.sleep(wait)
        last[0] = time.perf_counter()
        return inner(q, sp)

    router.llm = paced
    return router


def preflight(router):
    """Anahtar ve model adını tek istekle dener; sorun varsa açık mesajla durur."""
    if router.llm is None:
        return
    print(f"Ön kontrol: {router.model_name} deneniyor…", end=" ", flush=True)
    try:
        raw = R.openrouter_call("test", 'Yalnızca şunu döndür: {"clip_id": "FALLBACK_01", "confidence": 1, "reason": "test"}',
                                router.model_name, os.environ["OPENROUTER_API_KEY"], 30)
        print("tamam ✅")
        if "{" not in (raw or ""):
            print("  Uyarı: model JSON döndürmedi; bu modelde fallback oranı yüksek çıkabilir.")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")[:300]
        hints = {401: "API anahtarı geçersiz. .env içindeki OPENROUTER_API_KEY değerini kontrol et.",
                 402: "Hesapta kredi yok / negatif bakiye.",
                 404: "Model adı bulunamadı. Ücretsiz modelleri görmek için: python eval.py --list-free",
                 429: "İstek sınırı aşıldı (ücretsiz: dakikada 20, günde 50). Biraz bekleyip tekrar dene."}
        sys.exit(f"HATA {e.code}: {hints.get(e.code, body)}")
    except Exception as e:  # noqa: BLE001
        sys.exit(f"HATA: OpenRouter'a ulaşılamadı ({type(e).__name__}: {e}). İnternet bağlantını kontrol et.")


def list_free():
    with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))["data"]
    free = sorted(m["id"] for m in data if m["id"].endswith(":free"))
    print(f"{len(free)} ücretsiz model:")
    for mid in free:
        print("  " + mid)


def make_router(mode, model):
    R.load_env(ROOT / ".env")
    if model:
        os.environ["OPENROUTER_MODEL"] = model
    r = R.Router.from_env(mode=None, model=model)
    if mode == "rules":
        r.mode, r.llm = "rules", None
    elif mode == "llm" and r.llm is None:
        sys.exit("HATA: --mode llm için .env içinde OPENROUTER_API_KEY gerekli.")
    elif mode == "auto" and r.llm is not None:
        r.mode = "auto"
    if r.llm is not None:
        preflight(r)
        throttle(r)
    return r


def label_for(router):
    return f"kural + LLM ({router.model_name})" if router.llm else "yalnızca kurallar (LLM kapalı)"


def single_report(rows, m, router, golden_path):
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    L = []
    L.append("# Eval Raporu — Kod Morgu (`241478003-kod-morgu`)\n")
    L.append(f"- **Tarih:** {now}")
    L.append(f"- **Komut:** `python3 eval.py{'' if router.llm else ' --mode rules'}`")
    L.append(f"- **Mod:** {label_for(router)}")
    L.append(f"- **Altın set:** `{golden_path.relative_to(ROOT)}` — {m['n']} soru "
             f"({', '.join(f'{t}: {b}' for t, (_, b) in m['by_type'].items())})\n")
    L.append("## Özet Metrikler ve Kabul Eşikleri (SPEC.md §5)\n")
    L.append("| Metrik | Ölçülen | Eşik | Durum |")
    L.append("|---|---|---|---|")
    for key in THRESHOLDS:
        extra = ""
        if key == "top1":
            extra = f" ({m['top1_n']}/{m['n']})"
        elif key == "category":
            extra = f" ({m['category_n']}/{m['n']})"
        elif key in ("correct_reject", "false_reject"):
            a, b = m[key + "_n"]
            extra = f" ({a}/{b})"
        L.append(f"| {LABELS[key]} | {fmt_value(m, key)}{extra} | {fmt_threshold(key)} | {STATUS[passes(m, key)]} |")
    L.append(f"\n- **Gecikme:** ortalama {m['mean']:.2f} ms · p50 {m['p50']:.2f} ms · p95 {m['p95']:.2f} ms")
    L.append(f"- **Fallback oranı:** %{m['fallback_rate']:.1f}")
    L.append("- **Katman dağılımı:** " + ", ".join(f"`{k}`: {v}" for k, v in sorted(m["layers"].items())))
    if router.llm:
        L.append(f"- **LLM hata / zaman aşımı:** {m['llm_errors']} soru (bunlar güvenli fallback'e düştü; ayrıntı aşağıdaki tabloda)")
    L.append("\n## Test Tipine Göre Top-1\n")
    L.append("| Tip | Doğru | Oran |")
    L.append("|---|---|---|")
    for t, (a, b) in m["by_type"].items():
        L.append(f"| {t} | {a}/{b} | {'—' if not b else f'%{pct(a, b):.1f}'} |")
    L.append("\n## Beklenen Kategoriye Göre Top-1\n")
    L.append("| Kategori | Doğru | Oran |")
    L.append("|---|---|---|")
    for k, (a, b) in sorted(m["by_cat"].items()):
        L.append(f"| {k} | {a}/{b} | %{pct(a, b):.1f} |")
    L.append("\n## Hatalı Seçimler (otomatik liste)\n")
    wrong = [r for r in rows if not r["ok"]]
    if not wrong:
        L.append("Hatalı seçim yok.")
    else:
        L.append("| id | tip | soru | beklenen | seçilen | katman | gerekçe |")
        L.append("|---|---|---|---|---|---|---|")
        for r in wrong:
            g = r["got"]
            raw = f" · ham LLM: `{md_escape(r['llm_raw'], 45)}`" if r.get("llm_raw") else ""
            L.append(f"| {r['id']} | {r['type']} | {md_escape(r['query'], 55)} | {r['expected_clip']} | {g['clip_id']} | {g['layer']} | {md_escape(g['reason'], 60)}{raw} |")
    L.append("\n## Tüm Sonuçlar\n")
    L.append("| id | tip | sonuç | beklenen | seçilen | katman | güven | ms |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        g = r["got"]
        L.append(f"| {r['id']} | {r['type']} | {'✅' if r['ok'] else '❌'} | {r['expected_clip']} | {g['clip_id']} | {g['layer']} | {g['confidence']:.2f} | {g['latency_ms']:.2f} |")
    return "\n".join(L)


def diff_report(results):
    (la, ra, ma), (lb, rb, mb) = results
    L = ["\n## Diferansiyel Eval (Bonus 1)\n",
         f"Aynı {ma['n']} soruluk set, aynı kural katmanı, iki farklı LLM.\n",
         f"| Metrik | {la} | {lb} |", "|---|---|---|"]
    for key in THRESHOLDS:
        L.append(f"| {LABELS[key]} | {fmt_value(ma, key)} | {fmt_value(mb, key)} |")
    L.append(f"| Gecikme p50 | {ma['p50']:.1f} ms | {mb['p50']:.1f} ms |")
    L.append(f"| Fallback oranı | %{ma['fallback_rate']:.1f} | %{mb['fallback_rate']:.1f} |")
    L.append(f"| LLM'e giden soru | {ma['layers'].get('llm', 0) + ma['layers'].get('fallback', 0)} | {mb['layers'].get('llm', 0) + mb['layers'].get('fallback', 0)} |")
    disagree = [(x, y) for x, y in zip(ra, rb) if x["got"]["clip_id"] != y["got"]["clip_id"]]
    L.append(f"\n**Modellerin ayrıştığı sorular ({len(disagree)}):**\n")
    if disagree:
        L.append(f"| id | soru | beklenen | {la} | {lb} |")
        L.append("|---|---|---|---|---|")
        for x, y in disagree:
            L.append(f"| {x['id']} | {md_escape(x['query'], 50)} | {x['expected_clip']} | {x['got']['clip_id']} | {y['got']['clip_id']} |")
    else:
        L.append("Yok — iki model her soruda aynı klibi seçti.")
    return "\n".join(L)


def keep_manual(out_path):
    if out_path.exists():
        txt = out_path.read_text(encoding="utf-8")
        m = re.search(re.escape(MANUAL_START) + r".*?" + re.escape(MANUAL_END), txt, re.DOTALL)
        if m:
            return m.group(0)
    return (f"{MANUAL_START}\n## Hata Analizi (elle yazılan)\n\n"
            f"_Bu bölümü kendi yorumunla doldur; eval.py yeniden çalışınca korunur._\n{MANUAL_END}")


def save_json(label, rows, m):
    d = ROOT / "eval_results"
    d.mkdir(exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", label)
    (d / f"{safe}.json").write_text(json.dumps({"metrics": m, "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Kod Morgu eval koşucusu")
    ap.add_argument("--mode", choices=["auto", "rules", "llm"], default="auto")
    ap.add_argument("--model", help="OpenRouter model adı (varsayılan: .env OPENROUTER_MODEL)")
    ap.add_argument("--compare", nargs="*", metavar="MODEL", help="iki modeli kıyasla (boş bırakılırsa .env'deki OPENROUTER_MODEL ve OPENROUTER_MODEL_B)")
    ap.add_argument("--list-free", action="store_true", help="OpenRouter'daki ücretsiz modelleri listele")
    ap.add_argument("--golden", default=str(ROOT / "tests" / "golden_eval.json"))
    ap.add_argument("--out", default=str(ROOT / "eval_report.md"))
    args = ap.parse_args()

    if args.list_free:
        return list_free()
    if args.compare is not None:
        R.load_env(ROOT / ".env")
        if not args.compare:
            args.compare = [os.environ.get("OPENROUTER_MODEL", ""), os.environ.get("OPENROUTER_MODEL_B", "")]
        if len(args.compare) != 2 or not all(args.compare):
            sys.exit("HATA: --compare için iki model gerekli (ya komutta ya da .env'de OPENROUTER_MODEL ve OPENROUTER_MODEL_B).")

    golden_path = Path(args.golden).resolve()
    cases = json.loads(golden_path.read_text(encoding="utf-8"))["cases"]
    out_path = Path(args.out)
    manual = keep_manual(out_path)

    if args.compare:
        results = []
        for model in args.compare:
            router = make_router("llm" if args.mode == "llm" else "auto", model)
            if router.llm is None:
                sys.exit("HATA: --compare için .env içinde OPENROUTER_API_KEY gerekli.")
            rows = run(cases, router)
            m = metrics(rows, router.answerable)
            save_json(model, rows, m)
            results.append((model, rows, m))
            print(f"{model}: Top-1 %{m['top1']:.1f}, p95 {m['p95']:.0f} ms, LLM hata {m['llm_errors']}")
        first = R.Router.from_env(model=args.compare[0])
        body = single_report(results[0][1], results[0][2], first, golden_path)
        body += "\n" + diff_report(results)
    else:
        router = make_router(args.mode, args.model)
        rows = run(cases, router)
        m = metrics(rows, router.answerable)
        save_json("rules" if router.llm is None else router.model_name, rows, m)
        body = single_report(rows, m, router, golden_path)
        fails = [LABELS[k] for k in THRESHOLDS if passes(m, k) is False]
        print(f"Mod: {label_for(router)}")
        print(f"Top-1 %{m['top1']:.1f} ({m['top1_n']}/{m['n']}) · kategori %{m['category']:.1f} · "
              f"doğru reddetme {fmt_value(m, 'correct_reject')} · yanlış reddetme {fmt_value(m, 'false_reject')} · p95 {m['p95']:.2f} ms")
        print("Eşikler: " + ("hepsi geçti ✅" if not fails else "kalanlar ❌ " + ", ".join(fails)))
        if router.llm and m["llm_errors"]:
            print(f"⚠ {m['llm_errors']} soruda LLM hata verdi / zaman aşımına uğradı (raporda ayrıntı var).")

    out_path.write_text(body + "\n\n" + manual + "\n", encoding="utf-8")
    print(f"Rapor yazıldı: {out_path.name}")


if __name__ == "__main__":
    main()
