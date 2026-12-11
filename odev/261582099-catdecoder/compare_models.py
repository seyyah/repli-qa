
import json
import os
from pathlib import Path
from datetime import datetime
from unittest.mock import patch

from run_eval import (
    evaluate,
    summarize,
    cost_text,
    PRICE_SOURCE
)

BASE_DIR = Path(__file__).resolve().parent

GOLDEN_PATH = (
    BASE_DIR / "tests" / "golden_eval.json"
)

REPORT_PATH = BASE_DIR / "differential_eval.md"


def main():

    if not os.getenv("GEMINI_API_KEY"):

        print("HATA: Gemini API anahtari bulunamadi.")

        raise SystemExit(1)

    with GOLDEN_PATH.open(
        encoding="utf-8"
    ) as file:

        questions = json.load(file)

    print("\n" + "=" * 55)
    print("ROUTER 1: KEYWORD ONLY")
    print("=" * 55)

    with patch.dict(
        os.environ,
        {"GEMINI_API_KEY": ""}
    ):

        keyword_results = evaluate(questions)

    keyword_summary = summarize(keyword_results)

    print("\n" + "=" * 55)
    print("ROUTER 2: GEMINI HYBRID")
    print("=" * 55)

    with patch.dict(
        os.environ,
        {"GEMINI_MODEL": "gemini-3.5-flash-lite"}
    ):

        hybrid_results = evaluate(questions)

    hybrid_summary = summarize(hybrid_results)

    a = keyword_summary
    b = hybrid_summary

    metrics = [

        (
            "Doğru klip",
            f"{a['correct']}/{a['total']}",
            f"{b['correct']}/{b['total']}"
        ),

        (
            "Top-1 doğruluk",
            f"%{a['top1']:.2f}",
            f"%{b['top1']:.2f}"
        ),

        (
            "Kategori doğruluğu",
            f"%{a['category']:.2f}",
            f"%{b['category']:.2f}"
        ),

        (
            "JSON şema uygunluğu",
            f"%{a['schema']:.2f}",
            f"%{b['schema']:.2f}"
        ),

        (
            "Geçersiz clip_id",
            f"%{a['invalid_rate']:.2f}",
            f"%{b['invalid_rate']:.2f}"
        ),

        (
            "Güvenli fallback",
            f"%{a['safety_rate']:.2f}",
            f"%{b['safety_rate']:.2f}"
        ),

        (
            "Fallback oranı",
            f"%{a['fallback_rate']:.2f}",
            f"%{b['fallback_rate']:.2f}"
        ),

        (
            "Ortalama gecikme",
            f"{a['average']:.2f} ms",
            f"{b['average']:.2f} ms"
        ),

        (
            "p95 gecikme",
            f"{a['p95']} ms",
            f"{b['p95']} ms"
        ),

        (
            "LLM çağrısı",
            a["llm_calls"],
            b["llm_calls"]
        ),

        (
            "Başarılı LLM seçimi",
            a["llm_matches"],
            b["llm_matches"]
        ),

        (
            "Input token",
            a["input_tokens"],
            b["input_tokens"]
        ),

        (
            "Output token",
            a["output_tokens"],
            b["output_tokens"]
        ),

        (
            "Bilinen toplam maliyet",
            cost_text(a["known_cost"]),
            cost_text(b["known_cost"])
        ),

        (
            "Sorgu başına maliyet",
            cost_text(a["average_cost"]),
            cost_text(b["average_cost"])
        ),

        (
            "Maliyeti ölçülemeyen sorgu",
            a["unknown_cost"],
            b["unknown_cost"]
        )

    ]

    report = [
        "# CatDecoder V2 - Diferansiyel Eval",
        "",
        f"- Tarih: {datetime.now():%d.%m.%Y %H:%M}",
        f"- Soru sayısı: {len(questions)}",
        "- Router 1: Deterministik kurallar.",
        "- Router 2: Gemini 3.5 Flash-Lite hibrit.",
        "- Aynı veri seti ve katalog kullanılmıştır.",
        f"- Fiyat kaynağı: {PRICE_SOURCE}",
        "",
        "## 1. Yönlendirici karşılaştırması",
        "",
        "| Metrik | Keyword Only | Gemini Hybrid |",
        "|---|---|---|"
    ]

    print("\nKARSILASTIRMA SONUCLARI")

    for name, value1, value2 in metrics:

        report.append(
            f"| {name} | {value1} | {value2} |"
        )

        print(f"{name}: {value1} / {value2}")

    report.extend([
        "",
        "## 2. Soru bazlı karşılaştırma",
        "",
        "| ID | Beklenen | Keyword | Gemini | "
        "Keyword ms | Gemini ms |",
        "|---|---|---|---|---|---|"
    ])

    for first, second in zip(
        keyword_results, hybrid_results
    ):

        report.append(
            f"| {first['id']} | {first['expected']} | "
            f"{first['actual']} | {second['actual']} | "
            f"{first['latency']} | {second['latency']} |"
        )

    report.extend([
        "",
        "## 3. Hata analizi",
        ""
    ])

    for name, summary in [
        ("Keyword Only", a),
        ("Gemini Hybrid", b)
    ]:

        report.append(f"### {name}")

        if not summary["errors"]:

            report.append(
                "- Yanlış klip seçimi görülmedi."
            )

        for error in summary["errors"]:

            report.extend([
                "",
                f"- Soru: {error['question']}",
                f"- Beklenen: {error['expected']}",
                f"- Seçilen: {error['actual']}",
                f"- Gerekçe: {error['reason']}"
            ])

    improvement = b["top1"] - a["top1"]

    report.extend([
        "",
        "## 4. Sonuç",
        "",
        f"- Hibrit motor doğruluk farkı: "
        f"{improvement:+.2f} yüzde puan.",
        f"- Deterministik ortalama gecikme: "
        f"{a['average']:.2f} ms.",
        f"- Hibrit ortalama gecikme: "
        f"{b['average']:.2f} ms.",
        f"- Hibrit sorgu maliyeti: "
        f"{cost_text(b['average_cost'])}.",
        "- Sonuçlar yalnızca bu veri seti için geçerlidir.",
        "- Ağ koşulları ve API hataları sonuçları etkileyebilir.",
        "- Maliyet ücretli API tarifesi üzerinden tahminidir.",
        "- Eksik kullanım bilgisi sıfır kabul edilmemiştir.",
        "- Canlı LLM başarısı, başarılı seçim sayısından "
        "ayrıca kontrol edilmelidir."
    ])

    REPORT_PATH.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nRapor olusturuldu: differential_eval.md")


if __name__ == "__main__":
    main()
