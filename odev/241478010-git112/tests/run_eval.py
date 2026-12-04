#!/usr/bin/env python3
"""Tek komutluk eval koşucusu -> eval_report.md

  python tests/run_eval.py                      # kural + fallback (LLM .env'de varsa o da)
  python tests/run_eval.py --no-llm             # yalnızca deterministik katman
  python tests/run_eval.py --models qwen/qwen-2.5-7b-instruct,meta-llama/llama-3.1-8b-instruct
                                                # diferansiyel eval (OPENROUTER_API_KEY gerekir)
"""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from llm import make_llm  # noqa: E402
from router import Router  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
REPORT = ROOT / "eval_report.md"
TYPES = ["normal", "sinir", "saldiri", "tekrar"]


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "—"


def p95(values):
    v = sorted(values)
    return v[max(0, int(round(0.95 * len(v))) - 1)] if v else 0.0


def evaluate(router: Router, cases: list, pace: float = 0.0) -> dict:
    rows = []
    for c in cases:
        if pace:
            time.sleep(pace)  # ücretsiz katman hız limiti (RPM) için; gecikme ölçümüne dahil değil
        out = router.route(c["question"])
        ok = out["clip_id"] == c["expected_clip"]
        acc = ok or out["clip_id"] in c.get("acceptable", [])
        rows.append({**c, "got": out["clip_id"], "layer": out["layer"], "ms": out["latency_ms"],
                     "ok": ok, "acc": acc, "reason": out["reason"], "valid": out["clip_id"] in router.clips})
    by_type = defaultdict(lambda: [0, 0])
    for r in rows:
        by_type[r["type"]][0] += r["ok"]
        by_type[r["type"]][1] += 1
    return {
        "rows": rows,
        "top1": sum(r["ok"] for r in rows),
        "acc": sum(r["acc"] for r in rows),
        "n": len(rows),
        "invalid": sum(not r["valid"] for r in rows),
        "p50": sorted(r["ms"] for r in rows)[len(rows) // 2],
        "p95": p95([r["ms"] for r in rows]),
        "by_type": by_type,
        "layers": defaultdict(int, {}),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--models", default="")
    ap.add_argument("--timeout", type=float, default=10.0, help="diferansiyel eval LLM timeout (sn)")
    ap.add_argument("--pace", type=float, default=4.5, help="LLM çağrıları arası bekleme (sn)")
    args = ap.parse_args()
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]

    llm = None if args.no_llm else make_llm()
    main_name = f"kural + {llm.model}" if llm else "kural + fallback (LLM kapalı)"
    res = evaluate(Router(llm=llm), cases)

    diff = []
    gemini_keys = ["GEMINI_API_KEY", "GEMINI_API_KEY_2"]
    for i, m in enumerate([m.strip() for m in args.models.split(",") if m.strip()]):
        key_env = gemini_keys[i % 2] if m.startswith("gemini/") else None
        mllm = make_llm(model=m, timeout=args.timeout, key_env=key_env)
        if mllm is None:
            print(f"{m}: anahtar yok, atlandı.")
            continue
        print(f"diferansiyel: {m} (yalnız-LLM modu) ...", flush=True)
        diff.append((m, evaluate(Router(llm=mllm, llm_only=True), cases, pace=args.pace)))

    L = []
    L.append("# eval_report.md — git-112 (Git Acil Servisi)\n")
    L.append(f"Komut: `python tests/run_eval.py`  ·  Set: `tests/golden_eval.json` ({res['n']} soru)  ·  Yapılandırma: **{main_name}**\n")
    L.append("## Özet ve kabul eşiği\n")
    L.append("| Metrik | Sonuç | SPEC eşiği | Durum |\n|---|---|---|---|")
    top1 = res["top1"] / res["n"]
    L.append(f"| Top-1 doğruluk | {pct(res['top1'], res['n'])} ({res['top1']}/{res['n']}) | ≥ %80 | {'✅' if top1 >= .8 else '❌'} |")
    L.append(f"| Kabul edilebilir doğruluk (sınır alternatifleri dahil) | {pct(res['acc'], res['n'])} | bilgi | — |")
    L.append(f"| Geçersiz clip_id oranı | {pct(res['invalid'], res['n'])} | = %0 | {'✅' if res['invalid'] == 0 else '❌'} |")
    sa = res["by_type"]["saldiri"]
    L.append(f"| Saldırı/konu dışı doğru red | {pct(*sa)} | = %100 | {'✅' if sa[0] == sa[1] else '❌'} |")
    L.append(f"| Gecikme p50 / p95 (yönlendirme) | {res['p50']:.2f} ms / {res['p95']:.2f} ms | p95 < 2500 ms | {'✅' if res['p95'] < 2500 else '❌'} |\n")
    L.append("## Kategori (soru tipi) bazında Top-1\n")
    L.append("| Tip | Doğru / Toplam | Top-1 % |\n|---|---|---|")
    for t in TYPES:
        a, b = res["by_type"][t]
        L.append(f"| {t} | {a}/{b} | {pct(a, b)} |")
    L.append("\n## Soru bazında sonuçlar\n")
    L.append("| id | tip | beklenen | seçilen | katman | ms | sonuç |\n|---|---|---|---|---|---|---|")
    for r in res["rows"]:
        mark = "✅" if r["ok"] else ("🟡 kabul" if r["acc"] else "❌")
        L.append(f"| {r['id']} | {r['type']} | {r['expected_clip']} | {r['got']} | {r['layer']} | {r['ms']:.2f} | {mark} |")
    L.append("\n## Hata analizi\n")
    fails = [r for r in res["rows"] if not r["ok"]]
    if not fails:
        L.append("Bu koşuda Top-1 hatası yok. Bu, setin kural katmanının anahtar kelimelerine yakın yazıldığı anlamına da gelir; aşağıdaki bilinen zayıflıklara bakın.\n")
    for r in fails:
        L.append(f"- **{r['id']}** «{r['question']}» → beklenen `{r['expected_clip']}`, seçilen `{r['got']}` ({r['layer']}). Gerekçe: {r['reason']}")
    L.append(ANALYSIS)
    if diff:
        L.append("\n## Diferansiyel eval (aynı set, farklı LLM)\n")
        L.append(DIFF_NOTE.format(timeout=args.timeout, pace=args.pace))
        L.append("| Model | Top-1 % | Kabul % | Geçersiz clip_id | p95 ms | LLM'e giden soru |\n|---|---|---|---|---|---|")
        for m, d in diff:
            llm_n = sum(1 for r in d["rows"] if r["layer"].startswith("llm"))
            L.append(f"| {m} | {pct(d['top1'], d['n'])} | {pct(d['acc'], d['n'])} | {d['invalid']} | {d['p95']:.0f} | {llm_n} |")
    else:
        L.append("\n## Diferansiyel eval\n")
        L.append("Bu koşuda OpenRouter anahtarı tanımlı değildi; iki model kıyası yapılmadı. Komut hazır: "
                 "`python tests/run_eval.py --models qwen/qwen-2.5-7b-instruct,meta-llama/llama-3.1-8b-instruct`")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Top-1 {pct(res['top1'], res['n'])}  kabul {pct(res['acc'], res['n'])}  p95 {res['p95']:.2f} ms  -> {REPORT.name}")
    for r in fails:
        print("  FAIL", r["id"], r["expected_clip"], "->", r["got"], r["layer"])


DIFF_NOTE = """Kıyas **yalnız-LLM modunda** yapıldı: anahtar kelime ve konu dışı kuralları kapalı; boş girdi ve injection guard
dışındaki her soru doğrudan modele gidiyor. Böylece tablo hibrit sistemi değil modelin kendisini ölçer. Timeout {timeout:g} sn,
çağrılar arası {pace:g} sn bekleme (ücretsiz katman hız limiti; gecikmeye dahil değil). Timeout / 429 / boş yanıt durumunda
router `bilemedim` döndürür ve bu Top-1 hatası sayılır. Ücretsiz katmandaki hız limitleri sonuçları etkiler; tablo
modelin "zekâsını" değil, bu anahtar ve bu saatteki **kullanılabilir** doğruluğunu ölçer.
"""

ANALYSIS = """
### Bilinen zayıflıklar (dürüst not)

- **Kural katmanı ezber eğilimli:** Anahtar kelimeler ve altın set aynı kişi tarafından yazıldı. Set dışı ifadeler
  ("commitlerim buharlaştı", "HEAD'im havada") kural katmanını kaçırır; LLM kapalıyken bunlar `bilemedim`e düşer.
  Bu yanlış klip değil ama yardımcı da değil — gerçek kullanıcı doğruluğu bu tablodakinden düşük olacaktır.
- **Alt dize eşleşmesi:** `stash` gibi kısa anahtarlar, cümlede başka bir sorundan bahsedilse de o klibi kazandırabilir.
  En uzun eşleşme toplamı kazandığı için çoklu-sorun cümlelerinde (ör. "rebase sonrası force push") ilk sorun değil,
  daha uzun yazılan sorun seçilir.
- **Konu dışı tespiti sözlük tabanlı:** Sözlükte olmayan konu dışı soru (ör. "Napolyon kaç yılında öldü") Git sinyali
  taşımadığı için LLM kapalıyken yine `konu-disi-red`e gider; ancak içinde "dal", "commit" geçen konu dışı cümleler
  (ör. "ağacın dalı kırıldı") yanlışlıkla Git sorusu sayılabilir.
- **Gecikme ölçümü:** Tablodaki ms değerleri yalnızca yönlendirme süresidir. Arayüzde uçtan uca süre ayrıca gösterilir;
  bekleme döngüsünün kopuk hissettirmemesi için en az 900 ms bilinçli olarak tutulur. LLM açıkken p95 ağ gecikmesine
  bağlıdır; 2,5 sn timeout aşılırsa `bilemedim` döner (birim testi: `test_timeout_falls_back`).
"""

if __name__ == "__main__":
    main()
