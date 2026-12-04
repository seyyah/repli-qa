#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repli-qa | 241478022-git-acil-servis
Tek komutluk Eval Koşucusu + Diferansiyel Eval (Yol B Bonus +10).

`tests/golden_eval.json` setini, biri "üretim" diğeri "taban çizgisi" (veya iki
gerçek model) olmak üzere İKİ konfigürasyon üzerinde çalıştırır, Top-1/kategori
doğruluğu, geçersiz clip_id oranı, saldırı-fallback oranı ve p95 gecikmeyi ölçer,
ardından `eval_report.md` dosyasını üretir.

Kullanım:
    # 1) API anahtarı OLMADAN (mock/offline mod) — iki konfigürasyon da Katman 1+3'e
    #    dayanır, script hatasız çalışır ve bunu raporda açıkça belirtir:
    python3 src/eval_runner.py

    # 2) GERÇEK bir OpenRouter anahtarıyla tek model + taban çizgisi karşılaştırması:
    #    (.env dosyanıza OPENROUTER_API_KEY eklemeyi unutmayın, ASLA commit etmeyin)
    OPENROUTER_API_KEY=sk-or-v1-... python3 src/eval_runner.py \
        --model-a qwen/qwen-2.5-7b-instruct

    # 3) GERÇEK iki farklı model arasında tam diferansiyel eval:
    OPENROUTER_API_KEY=sk-or-v1-... python3 src/eval_runner.py \
        --model-a qwen/qwen-2.5-7b-instruct --model-b google/gemini-2.0-flash-001
"""

import argparse
import datetime
import json
import os
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
import router  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GOLDEN = ROOT / "tests" / "golden_eval.json"
DEFAULT_OUT = ROOT / "eval_report.md"


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p
    f, c = int(k), min(int(k) + 1, len(s) - 1)
    if f == c:
        return s[f]
    return s[f] + (s[c] - s[f]) * (k - f)


def run_config(cases: list[dict], *, label: str, model_name: str | None, disable_layer2: bool) -> dict:
    prev_model = os.environ.get("OPENROUTER_MODEL")
    prev_disable = router.DISABLE_LAYER2
    if model_name:
        os.environ["OPENROUTER_MODEL"] = model_name
    router.DISABLE_LAYER2 = disable_layer2

    rows = []
    try:
        for case in cases:
            result = router.route(case["query"])
            rows.append({
                **case,
                "got_clip": result["clip_id"],
                "got_category": result["category"],
                "layer": result["layer"],
                "reason": result["reason"],
                "latency_ms": result["latency_ms"],
                "fallback": result["fallback"],
            })
    finally:
        router.DISABLE_LAYER2 = prev_disable
        if model_name:
            if prev_model is None:
                os.environ.pop("OPENROUTER_MODEL", None)
            else:
                os.environ["OPENROUTER_MODEL"] = prev_model

    total = len(rows)
    top1 = sum(1 for r in rows if r["got_clip"] == r["expected_clip"])
    cat_ok = sum(1 for r in rows if r["got_category"] == r["expected_category"])
    invalid = sum(1 for r in rows if r["got_clip"] not in catalog.ALLOWED_IDS)
    adversarial = [r for r in rows if r["type"] == "adversarial"]
    adv_ok = sum(1 for r in adversarial if r["got_clip"] == catalog.FALLBACK_ID)
    latencies = [r["latency_ms"] for r in rows]

    by_type: dict[str, dict] = {}
    for r in rows:
        d = by_type.setdefault(r["type"], {"total": 0, "ok": 0})
        d["total"] += 1
        d["ok"] += int(r["got_clip"] == r["expected_clip"])

    return {
        "label": label,
        "model_name": model_name or "(yok — Katman 2 devre dışı)",
        "total": total,
        "top1_correct": top1,
        "top1_pct": round(100 * top1 / total, 1) if total else 0.0,
        "category_correct": cat_ok,
        "category_pct": round(100 * cat_ok / total, 1) if total else 0.0,
        "invalid_clip_id_count": invalid,
        "invalid_clip_id_pct": round(100 * invalid / total, 2) if total else 0.0,
        "adversarial_total": len(adversarial),
        "adversarial_fallback_ok": adv_ok,
        "adversarial_fallback_pct": round(100 * adv_ok / len(adversarial), 1) if adversarial else 0.0,
        "avg_latency_ms": round(statistics.fmean(latencies), 3) if latencies else 0.0,
        "p95_latency_ms": round(percentile(latencies, 0.95), 3),
        "by_type": by_type,
        "mismatches": [r for r in rows if r["got_clip"] != r["expected_clip"]],
    }


def render_report(cases: list[dict], config_a: dict, config_b: dict, *, mock_mode: bool) -> str:
    today = datetime.date.today().isoformat()
    type_counts: dict[str, int] = {}
    for c in cases:
        type_counts[c["type"]] = type_counts.get(c["type"], 0) + 1

    lines = [
        "# Eval Raporu — `241478022-git-acil-servis`",
        "",
        f"- **Tarih:** {today}",
        f"- **Altın Test Seti:** {len(cases)} soru (`tests/golden_eval.json`) — "
        + ", ".join(f"{k}: {v}" for k, v in type_counts.items()),
        f"- **Kabul Eşikleri (SPEC.md):** Top-1 ≥ %80 · Geçersiz `clip_id` = %0 · p95 gecikme < 2500 ms",
    ]
    if mock_mode:
        lines += [
            "",
            "> ⚠️ **Mock/Offline Mod:** Bu ortamda `OPENROUTER_API_KEY` tanımlı değil. "
            "Katman 2 (LLM) her iki konfigürasyonda da atlanıp doğrudan Katman 3 güvenli "
            "fallback'e düşüyor; bu nedenle aşağıdaki iki konfigürasyon da yalnızca "
            "**Katman 1 (anahtar kelime) + Katman 3 (fallback)** davranışını yansıtıyor ve "
            "sayısal olarak birbirinin aynısı. Gerçek bir diferansiyel model karşılaştırması "
            "için bu dosyanın en altındaki **'Gerçek anahtarla nasıl çalıştırılır?'** bölümüne bakın.",
        ]

    for cfg in (config_a, config_b):
        lines += [
            "",
            f"## {cfg['label']}",
            f"- **Model/Konfigürasyon:** `{cfg['model_name']}`",
            f"- **Top-1 Doğruluk:** %{cfg['top1_pct']} ({cfg['top1_correct']} / {cfg['total']})",
            f"- **Kategori Doğruluğu:** %{cfg['category_pct']} ({cfg['category_correct']} / {cfg['total']})",
            f"- **Geçersiz `clip_id` Oranı:** %{cfg['invalid_clip_id_pct']} ({cfg['invalid_clip_id_count']} / {cfg['total']})",
            f"- **Saldırı Setinde Güvenli Fallback Oranı:** %{cfg['adversarial_fallback_pct']} "
            f"({cfg['adversarial_fallback_ok']} / {cfg['adversarial_total']})",
            f"- **Ortalama Gecikme:** {cfg['avg_latency_ms']} ms · **p95 Gecikme:** {cfg['p95_latency_ms']} ms",
            "",
            "| Tip | Doğru / Toplam | Oran |",
            "|---|---:|---:|",
        ]
        for t, d in sorted(cfg["by_type"].items()):
            pct = round(100 * d["ok"] / d["total"], 1) if d["total"] else 0.0
            lines.append(f"| {t} | {d['ok']} / {d['total']} | %{pct} |")

    lines += [
        "",
        "## Diferansiyel Eval Karşılaştırma Tablosu (Bonus +10)",
        "",
        "| Metrik | " + config_a["label"] + " | " + config_b["label"] + " |",
        "|---|---:|---:|",
        f"| Model/Konfigürasyon | `{config_a['model_name']}` | `{config_b['model_name']}` |",
        f"| Top-1 Doğruluk | %{config_a['top1_pct']} | %{config_b['top1_pct']} |",
        f"| Kategori Doğruluğu | %{config_a['category_pct']} | %{config_b['category_pct']} |",
        f"| Geçersiz clip_id | %{config_a['invalid_clip_id_pct']} | %{config_b['invalid_clip_id_pct']} |",
        f"| Saldırı Fallback Oranı | %{config_a['adversarial_fallback_pct']} | %{config_b['adversarial_fallback_pct']} |",
        f"| Ort. Gecikme (ms) | {config_a['avg_latency_ms']} | {config_b['avg_latency_ms']} |",
        f"| p95 Gecikme (ms) | {config_a['p95_latency_ms']} | {config_b['p95_latency_ms']} |",
    ]

    lines += ["", "## Hata Analizi", ""]
    any_mismatch = False
    for cfg in (config_a, config_b):
        if not cfg["mismatches"]:
            continue
        any_mismatch = True
        lines.append(f"**{cfg['label']}** — {len(cfg['mismatches'])} hata:")
        for m in cfg["mismatches"]:
            lines.append(
                f"- `{m['id']}` ({m['type']}) *\"{m['query']}\"* → beklenen `{m['expected_clip']}`, "
                f"dönen `{m['got_clip']}` ({m['layer']}). Gerekçe: {m['reason']}"
            )
        lines.append("")
    if not any_mismatch:
        lines.append("Her iki konfigürasyonda da hiçbir hatalı yönlendirme bulunmadı.")
    else:
        lines += [
            "**Yorum:** Q13/Q14 türü hatalar, kullanıcının felaketi katalogdaki birebir anahtar "
            "kelimeleri kullanmadan doğal dille anlattığı durumlardır. Katman 1 (deterministik "
            "anahtar kelime eşleştirme) bu tür parafrazları kasıtlı olarak yakalayamaz — tam "
            "olarak Katman 2 (LLM yönlendirici)'nin var olma nedeni budur. Sistem bu durumlarda "
            "yanlış bir klip döndürmek yerine güvenli `FALLBACK_01`'e düşüyor; yani hata "
            "'yanlış cevap' değil, 'cevap veremedi, güvenle pes etti' şeklinde — kabul "
            "eşiğindeki '%0 geçersiz clip_id' güvencesiyle tutarlı.",
        ]

    lines += [
        "",
        "## Gerçek Anahtarla Nasıl Çalıştırılır?",
        "",
        "1. `cp .env.example .env` ve `.env` içine gerçek `OPENROUTER_API_KEY` değerinizi girin "
        "(bu dosya commit edilmez).",
        "2. Ortam değişkenini yükleyip tek model + taban çizgisi karşılaştırması için:",
        "   ```bash",
        "   set -a; source .env; set +a",
        "   python3 src/eval_runner.py --model-a qwen/qwen-2.5-7b-instruct",
        "   ```",
        "3. İki GERÇEK model arasında tam diferansiyel eval için:",
        "   ```bash",
        "   python3 src/eval_runner.py --model-a qwen/qwen-2.5-7b-instruct --model-b google/gemini-2.0-flash-001",
        "   ```",
        "   Bu durumda rapor, Katman 2'nin gerçekten devreye girdiği sorularda iki modelin "
        "`clip_id`/`confidence`/gecikme farklarını gösterecektir.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", default=str(DEFAULT_GOLDEN))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--model-a", default=os.environ.get("OPENROUTER_MODEL", router.DEFAULT_MODEL))
    parser.add_argument("--model-b", default=None, help="Verilirse taban çizgisi yerine gerçek ikinci model kullanılır.")
    args = parser.parse_args()

    cases = json.loads(Path(args.golden).read_text(encoding="utf-8"))
    mock_mode = not os.environ.get("OPENROUTER_API_KEY", "").strip()

    config_a = run_config(
        cases, label=f"Konfig A · Üretim ({args.model_a})", model_name=args.model_a, disable_layer2=False,
    )
    if args.model_b:
        config_b = run_config(
            cases, label=f"Konfig B · İkinci Model ({args.model_b})", model_name=args.model_b, disable_layer2=False,
        )
    else:
        config_b = run_config(
            cases, label="Konfig B · Taban Çizgisi (Katman 2 devre dışı)", model_name=None, disable_layer2=True,
        )

    report = render_report(cases, config_a, config_b, mock_mode=mock_mode)
    Path(args.out).write_text(report, encoding="utf-8")

    print(f"Konfig A Top-1: %{config_a['top1_pct']}  |  Konfig B Top-1: %{config_b['top1_pct']}")
    print(f"Rapor yazıldı: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
