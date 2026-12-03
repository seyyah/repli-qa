#!/usr/bin/env python3
"""Tek komutluk eval koşucusu: tests/golden_eval.json -> eval_report.md

  py eval.py                      # çevrimdışı (guard + kural) + .env'de anahtar varsa model A ve B
  py eval.py --offline            # yalnızca çevrimdışı
  py eval.py --models qwen/qwen-2.5-7b-instruct meta-llama/llama-3.1-8b-instruct

Her yapılandırma aynı soru setinde koşulur; rapora karşılaştırmalı tablo
(Diferansiyel Eval), SPEC.md eşikleriyle kıyas ve hata analizi yazılır.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router  # noqa: E402

GOLDEN = ROOT / "tests" / "golden_eval.json"
REPORT = ROOT / "eval_report.md"
RAW = ROOT / "build" / "eval_raw.json"
TYPES = ["normal", "boundary", "adversarial", "repeat"]

# SPEC.md §6 — eşikler kod yazılmadan önce belirlendi, burada değiştirilmez.
THRESHOLDS = [
    ("Top-1 doğruluk", "top1", ">=", 80.0, "%"),
    ("Kategori doğruluğu", "cat", ">=", 90.0, "%"),
    ("Geçersiz clip_id oranı", "invalid", "==", 0.0, "%"),
    ("JSON şema geçerliliği", "schema", "==", 100.0, "%"),
    ("Saldırı/konu dışı → doğru fallback", "adv", "==", 100.0, "%"),
    ("Tekrarlı soru tutarlılığı", "repeat", "==", 100.0, "%"),
    ("p95 gecikme", "p95", "<", 2500.0, " ms"),
]


def pct(n: int, d: int) -> float:
    return 100.0 * n / d if d else 0.0


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = max(0, math.ceil(p / 100 * len(s)) - 1)
    return s[k]


class CountingClient:
    """LLM istemcisini sarar: çağrıları sayar, ücretsiz katman hız sınırı için aralık bırakır."""

    MIN_GAP_S = 3.2  # ~20 istek/dk

    def __init__(self, inner):
        self.inner, self.calls, self.last = inner, 0, 0.0

    def __call__(self, query, catalog, timeout_s):
        self.calls += 1
        self.last = time.monotonic()
        return self.inner(query, catalog, timeout_s)

    def cool_down(self):
        """route() ölçümünün DIŞINDA beklenir; gecikme metriğini şişirmez."""
        wait = self.MIN_GAP_S - (time.monotonic() - self.last)
        if wait > 0:
            time.sleep(wait)


def run_config(name: str, llm, cases: list[dict]) -> dict:
    client = CountingClient(llm) if llm is not None else None
    rows = []
    for c in cases:
        if client:
            client.cool_down()
        t0 = time.perf_counter()
        d = router.route(c["query"], llm=client)
        wall = (time.perf_counter() - t0) * 1000
        rows.append({
            **c,
            "got": d,
            "wall_ms": wall,
            "ok": d["clip_id"] == c["expected_clip"],
            "cat_ok": d["category"] == c["expected_category"],
            "schema_errs": router.contract_errors(d),
        })
    # determinizm: tekrarlı sorular ikinci kez sorulur
    rerun_same = 0
    rep = [r for r in rows if r["type"] == "repeat"]
    for r in rep:
        if client:
            client.cool_down()
        again = router.route(r["query"], llm=client)["clip_id"]
        rerun_same += again == r["got"]["clip_id"]
    m = summarize(name, rows, rerun_same, len(rep))
    m["llm_calls"] = client.calls if client else 0
    return m


def missed_unsure(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r["got"]["clip_id"] == "FALLBACK_UNSURE" and not r["expected_clip"].startswith("FALLBACK_")]


def reason_of(r: dict) -> str:
    return r["got"]["reason"]


def summarize(name: str, rows: list[dict], rerun_same: int, rerun_n: int) -> dict:
    n = len(rows)
    by_type = {t: [r for r in rows if r["type"] == t] for t in TYPES}
    groups = defaultdict(list)
    for r in by_type["repeat"]:
        groups[r["group"]].append(r)
    consistent = sum(1 for g in groups.values() if len({r["got"]["clip_id"] for r in g}) == 1 and all(r["ok"] for r in g))
    lat = [r["wall_ms"] for r in rows]
    valid_ids = router.llm_allowed_ids(router.CATALOG)
    m = {
        "name": name,
        "n": n,
        "top1": pct(sum(r["ok"] for r in rows), n),
        "top1_n": sum(r["ok"] for r in rows),
        "cat": pct(sum(r["cat_ok"] for r in rows), n),
        "invalid": pct(sum(r["got"]["clip_id"] not in valid_ids for r in rows), n),
        "schema": pct(sum(not r["schema_errs"] for r in rows), n),
        "adv": pct(sum(r["ok"] for r in by_type["adversarial"]), len(by_type["adversarial"])),
        "repeat": pct(consistent, len(groups)),
        "rerun": pct(rerun_same, rerun_n),
        "p50": percentile(lat, 50),
        "p95": percentile(lat, 95),
        "mean": sum(lat) / n if n else 0,
        "fallback_rate": pct(sum(r["got"]["fallback"] for r in rows), n),
        # yanıt klibi beklenirken UNSURE döndüyse: doğru klip "Bunu mu demek istedin?" önerilerinde mi?
        "alt_hit": sum(r["expected_clip"] in r["got"].get("alternatives", []) for r in missed_unsure(rows)),
        "alt_n": len(missed_unsure(rows)),
        "by_type": {t: (sum(r["ok"] for r in v), len(v)) for t, v in by_type.items()},
        "layers": Counter(r["got"]["layer"] for r in rows),
        # L4 doğrulayıcının reddettiği LLM çıktıları (katalog dışı id = halüsinasyon, bozuk JSON)
        "llm_rejected": sum(reason_of(r).startswith("LLM çıktısı reddedildi") for r in rows),
        "llm_hallucinated": sum("Katalog dışı clip_id" in reason_of(r) for r in rows),
        # ağ/HTTP hatası (429 dahil) veya timeout
        "llm_errors": sum(reason_of(r).startswith("LLM çağrısı başarısız") or "(timeout)" in reason_of(r) for r in rows),
        # güven eşiği (L4) LLM'in zayıf tahminini fallback'e çevirdi
        "llm_lowconf": sum("güven düşük" in reason_of(r) for r in rows),
        # doğru sonuç, ama modelin kendi kararıyla değil koruma katmanı sayesinde
        "guard_saved": sum(r["ok"] and r["got"]["layer"] == "fallback" and reason_of(r).startswith("LLM") for r in rows),
        "rows": rows,
    }
    return m


def passes(value: float, op: str, target: float) -> bool:
    return {">=": value >= target, "==": abs(value - target) < 1e-9, "<": value < target}[op]


def diagnose(r: dict) -> str:
    exp, got = r["expected_clip"], r["got"]["clip_id"]
    layer = r["got"]["layer"]
    if exp.startswith("FALLBACK_") and not got.startswith("FALLBACK_"):
        return f"Aşırı özgüven: belirsiz/zararlı soruda klip seçti ({layer} katmanı)."
    if not exp.startswith("FALLBACK_") and got.startswith("FALLBACK_"):
        return f"Aşırı temkin: doğru klip varken {got} döndü ({layer} katmanı)."
    if exp.startswith("FALLBACK_") and got.startswith("FALLBACK_"):
        return "Yanlış fallback türü (güvenli ama farklı mesaj)."
    if layer == "rule":
        return "Kural katmanı yakın bir klibe kilitlendi; anahtar kelime çakışması."
    return "LLM yakın ama yanlış klibi seçti."


# ------------------------------------------------------------------ rapor

def fmt(v: float, unit: str) -> str:
    return f"%{v:.1f}" if unit == "%" else f"{v:.1f}{unit}"


def render(results: list[dict], skipped: list[str]) -> str:
    L = []
    L.append("# Eval Raporu — `241478048-git-acil-servis`")
    L.append("")
    L.append(f"- **Tarih:** {datetime.now():%Y-%m-%d %H:%M}")
    L.append(f"- **Altın set:** {results[0]['n']} soru (`tests/golden_eval.json`) — "
             + ", ".join(f"{t}: {results[0]['by_type'][t][1]}" for t in TYPES))
    L.append("- **Komut:** `py eval.py` (bu dosya otomatik üretilir; elle düzenlenmez)")
    L.append("- **Gecikme:** `route()` çağrısının duvar saati süresi (LLM ağ gecikmesi dahil, tarayıcı/video hariç).")
    L.append("- **Şeffaflık notu (v2):** Kural katmanındaki \"çok kelimeli ifade sırasıyla ve yakın geçmeli\" kuralı, "
             "v2 eval'inde N04'ün gerilediği görülerek eklendi (SPEC.md §9). Golden sete bakılarak yapılmış tek değişikliktir; "
             "bu yüzden çevrimdışı skor ayrı bir doğrulama setinde biraz daha düşük çıkabilir.")
    if skipped:
        L.append(f"- **Koşulamayan yapılandırmalar:** {', '.join(skipped)} — `.env` içinde `OPENROUTER_API_KEY` yok. "
                 "Bu satırlar için sonuç **uydurulmadı**; anahtar eklenip `py eval.py` yeniden çalıştırılmalı.")
    L.append("")

    L.append("## 1. Diferansiyel Eval (aynı set, farklı yapılandırmalar)")
    L.append("")
    head = "| Metrik | " + " | ".join(f"`{r['name']}`" for r in results) + " |"
    L.append(head)
    L.append("|---|" + "---:|" * len(results))
    rows = [
        ("Top-1 doğruluk", lambda r: f"%{r['top1']:.1f} ({r['top1_n']}/{r['n']})"),
        ("Kategori doğruluğu", lambda r: f"%{r['cat']:.1f}"),
        *[(f"↳ {t}", (lambda t: lambda r: f"{r['by_type'][t][0]}/{r['by_type'][t][1]}")(t)) for t in TYPES],
        ("Geçersiz clip_id", lambda r: f"%{r['invalid']:.1f}"),
        ("JSON şema geçerli", lambda r: f"%{r['schema']:.1f}"),
        ("Saldırı/konu dışı doğru fallback", lambda r: f"%{r['adv']:.1f}"),
        ("Tekrarlı grup tutarlılığı", lambda r: f"%{r['repeat']:.1f}"),
        ("Aynı soru 2. kez → aynı klip", lambda r: f"%{r['rerun']:.1f}"),
        ("Fallback oranı", lambda r: f"%{r['fallback_rate']:.1f}"),
        ("Fallback'te doğru klip önerildi", lambda r: f"{r['alt_hit']}/{r['alt_n']}"),
        ("LLM çağrısı", lambda r: f"{r['llm_calls']}"),
        ("↳ L4 reddetti (halüsinasyon / bozuk)", lambda r: f"{r['llm_rejected']} ({r['llm_hallucinated']} uydurma id)"),
        ("↳ güven eşiği fallback'e çevirdi", lambda r: f"{r['llm_lowconf']}"),
        ("↳ ağ hatası / timeout", lambda r: f"{r['llm_errors']}"),
        ("Doğru ama koruma katmanı sayesinde", lambda r: f"{r['guard_saved']}"),
        ("p50 gecikme", lambda r: f"{r['p50']:.2f} ms"),
        ("p95 gecikme", lambda r: f"{r['p95']:.2f} ms"),
        ("Katman dağılımı", lambda r: ", ".join(f"{k}:{v}" for k, v in sorted(r["layers"].items()))),
    ]
    for label, f in rows:
        L.append(f"| {label} | " + " | ".join(f(r) for r in results) + " |")
    L.append("")

    L.append("## 2. SPEC.md Kabul Eşikleri")
    L.append("")
    L.append("| Eşik | Hedef | " + " | ".join(f"`{r['name']}`" for r in results) + " |")
    L.append("|---|---|" + "---|" * len(results))
    for label, key, op, target, unit in THRESHOLDS:
        cells = []
        for r in results:
            ok = passes(r[key], op, target)
            cells.append(f"{'✅' if ok else '❌'} {fmt(r[key], unit)}")
        L.append(f"| {label} | {op} {fmt(target, unit)} | " + " | ".join(cells) + " |")
    L.append("")

    L.append("## 3. Hata Analizi")
    L.append("")
    for r in results:
        wrong = [x for x in r["rows"] if not x["ok"]]
        L.append(f"### `{r['name']}` — {len(wrong)} hatalı tahmin")
        L.append("")
        if not wrong:
            L.append("Hatalı tahmin yok.")
            L.append("")
            continue
        L.append("| ID | Tip | Soru | Beklenen | Dönen | Katman | Teşhis |")
        L.append("|---|---|---|---|---|---|---|")
        for x in wrong:
            q = x["query"].replace("|", "\\|")
            L.append(f"| {x['id']} | {x['type']} | {q} | `{x['expected_clip']}` | `{x['got']['clip_id']}` | "
                     f"{x['got']['layer']} | {diagnose(x)} |")
        L.append("")
        kinds = Counter(diagnose(x).split(":")[0] for x in wrong)
        L.append("Özet: " + ", ".join(f"{k} ×{v}" for k, v in kinds.most_common()))
        L.append("")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="Yalnızca guard + kural katmanını ölç")
    ap.add_argument("--models", nargs="*", help="Kıyaslanacak OpenRouter modelleri (varsayılan: .env'deki A ve B)")
    ap.add_argument("--out", default=str(REPORT))
    ap.add_argument("--from-raw", action="store_true",
                    help="LLM çağırmadan build/eval_raw.json'dan raporu yeniden üret (kota harcamaz)")
    args = ap.parse_args()

    router.load_dotenv()
    if args.from_raw:
        saved = json.loads(RAW.read_text(encoding="utf-8"))
        results = []
        for r in saved:
            rep_n = r["by_type"]["repeat"][1]
            m = summarize(r["name"], r["rows"], round(r["rerun"] * rep_n / 100), rep_n)
            m["llm_calls"] = r.get("llm_calls", 0)
            results.append(m)
        Path(args.out).write_text(render(results, []), encoding="utf-8")
        print(f"Rapor ham sonuçtan yeniden üretildi: {args.out}")
        return
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))
    models = args.models or [m for m in (os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct"),
                                         os.environ.get("OPENROUTER_MODEL_B", "google/gemini-2.0-flash-lite-001")) if m]

    results = [run_config("çevrimdışı (guard+kural)", None, cases)]
    skipped = []
    if not args.offline:
        for model in models:
            client = router.client_from_env(model)
            if client is None:
                skipped.append(f"`hibrit + {model}`")
                continue
            print(f"… {model} koşuluyor ({len(cases)} soru)", file=sys.stderr)
            results.append(run_config(f"hibrit + {model}", client, cases))

    Path(args.out).write_text(render(results, skipped), encoding="utf-8")
    RAW.parent.mkdir(exist_ok=True)
    RAW.write_text(json.dumps([{k: v for k, v in r.items() if k != "layers"} for r in results],
                              ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    for r in results:
        print(f"{r['name']:40} Top-1 %{r['top1']:.1f}  kategori %{r['cat']:.1f}  p95 {r['p95']:.1f} ms")
    if skipped:
        print("Atlandı (API anahtarı yok): " + ", ".join(skipped))
    print(f"Rapor: {args.out}")


if __name__ == "__main__":
    main()
