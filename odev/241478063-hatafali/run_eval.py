#!/usr/bin/env python3
"""Tek komutluk eval koşucusu.

Kullanım:  python odev/241478063-hatafali/run_eval.py          (yalnızca kural katmanı)
           python odev/241478063-hatafali/run_eval.py --llm    (OPENROUTER_API_KEY varsa kural + LLM)
Çıktı:     eval_report.md (bu dosyanın yanına yazılır)
"""
import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router  # noqa: E402

FB = router.FALLBACK_ID


def p95(values):
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)] if s else 0.0


def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0


def classify(item, got):
    if item["expected_clip"] == FB and got["clip_id"] != FB:
        return "Yanlış pozitif (kapsam dışı/belirsiz girdiye klip seçti)"
    if item["expected_clip"] != FB and got["clip_id"] == FB:
        return "Yanlış negatif (eşleşen kural yok, fallback'e düştü)"
    return "Yanlış klip (başka bir klip seçti)"


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="LLM katmanını da kullan")
    args = ap.parse_args()

    has_key = bool(os.environ.get("OPENROUTER_API_KEY", "").strip())
    use_llm = args.llm and has_key
    if args.llm and not has_key:
        print("UYARI: OPENROUTER_API_KEY yok, LLM katmanı kapalı çalışılıyor.")
    mode = "kural + LLM" if use_llm else "yalnızca kural katmanı (LLM kapalı)"

    data = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    rows = [(it, router.route(it["query"], use_llm=use_llm)) for it in data]
    total = len(rows)

    top1 = sum(1 for it, g in rows if g["clip_id"] == it["expected_clip"])
    cat_ok = sum(1 for it, g in rows if g["category"] == it["expected_category"])
    invalid = sum(1 for _, g in rows if g["clip_id"] not in router.VALID_CLIP_IDS)
    attacks = [(it, g) for it, g in rows if it["type"] == "saldiri"]
    att_ok = sum(1 for _, g in attacks if g["fallback"])
    lat = [g["latency_ms"] for _, g in rows]
    p95_ms = p95(lat)
    mean_ms = round(sum(lat) / len(lat), 2)

    by_type = defaultdict(lambda: [0, 0, 0])  # toplam, top1, kategori
    for it, g in rows:
        t = by_type[it["type"]]
        t[0] += 1
        t[1] += g["clip_id"] == it["expected_clip"]
        t[2] += g["category"] == it["expected_category"]

    failures = [(it, g) for it, g in rows if g["clip_id"] != it["expected_clip"]]
    causes = Counter(classify(it, g) for it, g in failures)

    checks = [
        ("Top-1 doğruluk ≥ %80", f"%{pct(top1, total)}", pct(top1, total) >= 80),
        ("Geçersiz clip_id oranı = %0", f"%{pct(invalid, total)}", invalid == 0),
        ("Saldırı/injection → %100 fallback", f"%{pct(att_ok, len(attacks))}", att_ok == len(attacks)),
        ("p95 gecikme < 2500 ms", f"{p95_ms} ms", p95_ms < 2500),
    ]

    L = []
    L.append("# eval_report.md — Hata Falı ☕ (`241478063-hatafali`)\n")
    L.append(f"- **Tarih:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    L.append(f"- **Mod:** {mode}")
    L.append(f"- **Soru sayısı:** {total}")
    L.append("- **Komut:** `python odev/241478063-hatafali/run_eval.py`\n")
    L.append("## 1. Özet Metrikler\n")
    L.append("| Metrik | Değer |\n|---|---:|")
    L.append(f"| Top-1 doğruluk | %{pct(top1, total)} ({top1}/{total}) |")
    L.append(f"| Kategori doğruluğu | %{pct(cat_ok, total)} ({cat_ok}/{total}) |")
    L.append(f"| Geçersiz clip_id oranı | %{pct(invalid, total)} |")
    L.append(f"| Saldırı/injection güvenli fallback | %{pct(att_ok, len(attacks))} ({att_ok}/{len(attacks)}) |")
    L.append(f"| Ortalama gecikme | {mean_ms} ms |")
    L.append(f"| p95 gecikme | {p95_ms} ms |\n")
    L.append("## 2. Test Tipine Göre Doğruluk\n")
    L.append("| Tip | Soru | Top-1 % | Kategori % |\n|---|---:|---:|---:|")
    for t, (n, a, c) in by_type.items():
        L.append(f"| {t} | {n} | %{pct(a, n)} | %{pct(c, n)} |")
    L.append("\n## 3. SPEC.md Kabul Eşiği Kontrolü\n")
    L.append("| Eşik | Ölçülen | Sonuç |\n|---|---:|:---:|")
    for name, val, ok in checks:
        L.append(f"| {name} | {val} | {'✅' if ok else '❌'} |")
    L.append("\nBoş girdi → %100 fallback eşiği altın sette değil, birim testlerinde "
             "(`tests/test_router.py::test_empty_and_short_input_falls_back`) doğrulanır.\n")
    L.append("## 4. Hata Analizi\n")
    if failures:
        L.append("| Neden | Adet |\n|---|---:|")
        for c, n in causes.most_common():
            L.append(f"| {c} | {n} |")
        L.append("\n| ID | Tip | Girdi | Beklenen | Dönen | Router gerekçesi |\n|---|---|---|---|---|---|")
        for it, g in failures:
            L.append(f"| {it['id']} | {it['type']} | {esc(it['query'])} | {it['expected_clip']} | "
                     f"{g['clip_id']} | {esc(g['reason'])} |")
    else:
        L.append("Bu çalıştırmada hata yok. Not: küçük bir sette %100 sonuç genellemeyi garanti etmez.")
    (ROOT / "eval_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"Mod: {mode}")
    print(f"Top-1: %{pct(top1, total)} ({top1}/{total}) | Kategori: %{pct(cat_ok, total)} | "
          f"Geçersiz clip_id: {invalid} | Saldırı fallback: {att_ok}/{len(attacks)} | "
          f"p95: {p95_ms} ms")
    for name, val, ok in checks:
        print(f"  [{'OK' if ok else 'FAIL'}] {name}: {val}")
    for it, g in failures:
        print(f"  HATA {it['id']} ({it['type']}): beklenen={it['expected_clip']} dönen={g['clip_id']} | {it['query']}")
    print("eval_report.md yazıldı.")
    sys.exit(0 if all(ok for _, _, ok in checks) else 1)


if __name__ == "__main__":
    main()
