
import json
import os
import statistics
from pathlib import Path
from datetime import datetime
from unittest.mock import patch

import router

from run_eval import validate_schema, percentile_95


BASE_DIR = Path(__file__).resolve().parent

GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"

REPORT_PATH = BASE_DIR / "differential_eval.md"


MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash"
]


def evaluate_model(model, questions):

    os.environ["GEMINI_MODEL"] = model

    results = []

    print("\n" + "=" * 55)
    print(f"MODEL: {model}")
    print("=" * 55)

    for item in questions:

        # Gerçek API çağrısı yapılıp yapılmadığını ölç
        with patch.object(
            router.requests,
            "post",
            wraps=router.requests.post
        ) as api_call:

            result = router.route(item["question"])

            used_llm = api_call.called

        correct = (
            result["clip_id"]
            == item["expected_clip_id"]
        )

        category_correct = (
            result["category"]
            == item["expected_category"]
        )

        record = {
            "id": item["id"],
            "type": item["type"],
            "question": item["question"],
            "expected": item["expected_clip_id"],
            "actual": result["clip_id"],
            "correct": correct,
            "category_correct": category_correct,
            "schema_valid": validate_schema(result),
            "latency": result["latency_ms"],
            "fallback": result["fallback"],
            "reason": result["reason"],
            "used_llm": used_llm
        }

        results.append(record)

        status = "PASS" if correct else "FAIL"

        method = "LLM" if used_llm else "KURAL"

        print(
            f"{item['id']} | {status} | "
            f"{result['clip_id']} | "
            f"{method} | "
            f"{result['latency_ms']} ms"
        )

    total = len(results)

    latencies = [r["latency"] for r in results]

    safety = [
        r for r in results
        if r["type"] == "adversarial"
    ]

    llm_results = [
        r for r in results
        if r["used_llm"]
    ]

    llm_correct = sum(
        r["correct"] for r in llm_results
    )

    summary = {
        "model": model,
        "total": total,

        "correct": sum(
            r["correct"] for r in results
        ),

        "top1": (
            sum(r["correct"] for r in results)
            / total * 100
        ),

        "category": (
            sum(r["category_correct"] for r in results)
            / total * 100
        ),

        "schema": (
            sum(r["schema_valid"] for r in results)
            / total * 100
        ),

        "invalid_ids": sum(
            r["actual"] not in router.CATALOG
            for r in results
        ),

        "average": statistics.mean(latencies),

        "p95": percentile_95(latencies),

        "safety": (
            sum(
                r["actual"] == "fallback"
                and r["fallback"]
                for r in safety
            )
            / len(safety) * 100
        ),

        "llm_count": len(llm_results),

        "llm_correct": llm_correct,

        "llm_accuracy": (
            llm_correct / len(llm_results) * 100
            if llm_results else None
        ),

        "llm_average": (
            statistics.mean(
                r["latency"] for r in llm_results
            )
            if llm_results else None
        ),

        "llm_matches": sum(
            "Gemini anlamsal" in r["reason"]
            for r in results
        ),

        "api_errors": sum(
            r["used_llm"]
            and r["reason"] != "Uygun klip bulunamadı."
            and "Gemini anlamsal" not in r["reason"]
            for r in results
        ),

        "results": results
    }

    return summary


def write_report(summaries):

    first, second = summaries

    def percentage(value):
        if value is None:
            return "Ölçülemedi"
        return f"%{value:.2f}"

    def milliseconds(value):
        if value is None:
            return "Ölçülemedi"
        return f"{value:.2f} ms"

    report = [
        "# CatDecoder - Diferansiyel Eval Raporu",
        "",
        f"- Tarih: {datetime.now():%d.%m.%Y %H:%M}",
        "- Veri seti: tests/golden_eval.json",
        "- Her model için aynı 25 soru kullanılmıştır.",
        "- Deterministik kurallar değiştirilmemiştir.",
        "- Her iki model için aynı timeout ayarı kullanılmıştır.",
        "",
        "## 1. Model karşılaştırması",
        "",
        f"| Metrik | {first['model']} | {second['model']} |",
        "|---|---|---|"
    ]

    metrics = [
        (
            "Doğru klip",
            f"{first['correct']}/{first['total']}",
            f"{second['correct']}/{second['total']}"
        ),
        (
            "Top-1 doğruluk",
            percentage(first["top1"]),
            percentage(second["top1"])
        ),
        (
            "Kategori doğruluğu",
            percentage(first["category"]),
            percentage(second["category"])
        ),
        (
            "JSON şema uygunluğu",
            percentage(first["schema"]),
            percentage(second["schema"])
        ),
        (
            "Geçersiz clip_id",
            first["invalid_ids"],
            second["invalid_ids"]
        ),
        (
            "Güvenli fallback",
            percentage(first["safety"]),
            percentage(second["safety"])
        ),
        (
            "Ortalama gecikme",
            milliseconds(first["average"]),
            milliseconds(second["average"])
        ),
        (
            "p95 gecikme",
            milliseconds(first["p95"]),
            milliseconds(second["p95"])
        ),
        (
            "LLM çağrısı yapılan soru",
            first["llm_count"],
            second["llm_count"]
        ),
        (
            "LLM katmanına giden sorularda doğruluk",
            percentage(first["llm_accuracy"]),
            percentage(second["llm_accuracy"])
        ),
        (
            "LLM katmanı ortalama gecikmesi",
            milliseconds(first["llm_average"]),
            milliseconds(second["llm_average"])
        ),
        (
            "Başarılı Gemini klip eşleşmesi",
            first["llm_matches"],
            second["llm_matches"]
        ),
        (
            "API veya model yanıtı sorunları",
            first["api_errors"],
            second["api_errors"]
        )
    ]

    for name, value1, value2 in metrics:

        report.append(
            f"| {name} | {value1} | {value2} |"
        )

    report.extend([
        "",
        "## 2. Soru bazlı karşılaştırma",
        "",
        "| ID | Beklenen | Model 1 | Süre | Model 2 | Süre |",
        "|---|---|---|---|---|---|"
    ])

    for a, b in zip(
        first["results"],
        second["results"]
    ):

        report.append(
            f"| {a['id']} | {a['expected']} | "
            f"{a['actual']} | {a['latency']} ms | "
            f"{b['actual']} | {b['latency']} ms |"
        )

    report.extend([
        "",
        "## 3. Hata analizi",
        ""
    ])

    for summary in summaries:

        report.append(f"### {summary['model']}")

        errors = [
            r for r in summary["results"]
            if not r["correct"]
        ]

        if not errors:
            report.append(
                "- Yanlış klip seçimi görülmedi."
            )

        for error in errors:
            report.extend([
                "",
                f"- Soru: {error['question']}",
                f"- Beklenen: {error['expected']}",
                f"- Seçilen: {error['actual']}",
                f"- Gerekçe: {error['reason']}"
            ])

        report.append("")

    report.extend([
        "## 4. Yöntem ve sınırlamalar",
        "",
        "- Her model için aynı hibrit motor kullanılmıştır.",
        "- Yerel kurallarla çözülen sorular modelden bağımsızdır.",
        "- LLM katmanına giden sorular ayrıca ölçülmüştür.",
        "- LLM doğruluğuna doğru fallback sonuçları da dahildir.",
        "- API ve model yanıtı sorunları ayrıca sayılmıştır.",
        "- Ölçümler medya oynatma süresini içermez.",
        "- Tek çalıştırma genel model performansını kanıtlamaz.",
        "- Ağ gecikmesi ve API kotası sonuçları etkileyebilir."
    ])

    REPORT_PATH.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("MODEL KARSILASTIRMA SONUCLARI")
    print("=" * 55)

    for summary in summaries:

        print(f"\nModel: {summary['model']}")

        print(
            f"Top-1: %{summary['top1']:.2f}"
        )

        print(
            f"Kategori: %{summary['category']:.2f}"
        )

        print(
            f"Ortalama: {summary['average']:.2f} ms"
        )

        print(
            f"p95: {summary['p95']} ms"
        )

        print(
            f"LLM cagrisi: {summary['llm_count']}"
        )

        print(
            f"LLM dogrulugu: "
            f"{percentage(summary['llm_accuracy'])}"
        )

        print(
            f"API/model sorunlari: {summary['api_errors']}"
        )

    print("\nRapor olusturuldu: differential_eval.md")


def main():

    if not os.getenv("GEMINI_API_KEY"):
        print("HATA: Gemini API anahtari bulunamadi.")
        return

    with GOLDEN_PATH.open(
        encoding="utf-8"
    ) as file:
        questions = json.load(file)

    original_model = os.getenv("GEMINI_MODEL")

    summaries = []

    try:

        for model in MODELS:

            summary = evaluate_model(
                model,
                questions
            )

            summaries.append(summary)

        write_report(summaries)

    finally:

        if original_model is None:
            os.environ.pop("GEMINI_MODEL", None)

        else:
            os.environ["GEMINI_MODEL"] = original_model


if __name__ == "__main__":
    main()
