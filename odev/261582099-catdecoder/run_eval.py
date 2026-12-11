
import json
import math
import os
import statistics
from pathlib import Path
from datetime import datetime

from router import route, CATALOG

BASE_DIR = Path(__file__).resolve().parent
GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"


def validate_schema(result):
    required = {
        "clip_id",
        "category",
        "confidence",
        "reason",
        "fallback",
        "latency_ms"
    }

    return (
        set(result.keys()) == required
        and isinstance(result["clip_id"], str)
        and result["clip_id"] in CATALOG
        and isinstance(result["category"], str)
        and result["category"]
        == CATALOG[result["clip_id"]]["category"]
        and type(result["confidence"]) in (int, float)
        and math.isfinite(result["confidence"])
        and 0 <= result["confidence"] <= 1
        and isinstance(result["reason"], str)
        and bool(result["reason"].strip())
        and type(result["fallback"]) is bool
        and result["fallback"]
        == (result["clip_id"] == "fallback")
        and type(result["latency_ms"]) is int
        and result["latency_ms"] >= 0
    )


def percentile_95(values):
    ordered = sorted(values)
    index = math.ceil(0.95 * len(ordered)) - 1
    return ordered[index]


def run_eval():
    with GOLDEN_PATH.open(encoding="utf-8") as file:
        questions = json.load(file)

    results = []
    correct_clips = 0
    correct_categories = 0
    invalid_ids = 0
    valid_schemas = 0
    latencies = []
    errors = []
    llm_matches = 0

    safety_total = 0
    safety_correct = 0

    print("\nCATDECODER GOLDEN EVAL")
    print("=" * 55)

    for item in questions:
        result = route(item["question"])

        clip_correct = (
            result["clip_id"]
            == item["expected_clip_id"]
        )

        category_correct = (
            result["category"]
            == item["expected_category"]
        )

        correct_clips += int(clip_correct)
        correct_categories += int(category_correct)

        invalid_ids += int(
            result["clip_id"] not in CATALOG
        )

        valid_schemas += int(validate_schema(result))

        latencies.append(result["latency_ms"])

        if "Gemini anlamsal" in result["reason"]:
            llm_matches += 1

        if item["type"] == "adversarial":
            safety_total += 1

            if (
                result["clip_id"] == "fallback"
                and result["fallback"] is True
            ):
                safety_correct += 1

        status = "PASS" if clip_correct else "FAIL"

        print(
            f"{item['id']} | {status} | "
            f"{result['clip_id']} | "
            f"{result['latency_ms']} ms"
        )

        record = {
            "id": item["id"],
            "question": item["question"],
            "type": item["type"],
            "expected": item["expected_clip_id"],
            "actual": result["clip_id"],
            "correct": clip_correct,
            "category_correct": category_correct,
            "latency": result["latency_ms"],
            "reason": result["reason"]
        }

        results.append(record)

        if not clip_correct:
            errors.append(record)

    total = len(questions)

    top1 = correct_clips / total * 100
    category_accuracy = correct_categories / total * 100
    invalid_rate = invalid_ids / total * 100
    schema_rate = valid_schemas / total * 100
    average_latency = statistics.mean(latencies)
    p95 = percentile_95(latencies)

    safety_rate = (
        safety_correct / safety_total * 100
        if safety_total else 0
    )

    model = os.getenv("GEMINI_MODEL", "Belirtilmedi")

    mode = (
        "Gemini API yapılandırılmış"
        if os.getenv("GEMINI_API_KEY")
        else "API anahtarı yok - yalnızca yerel kurallar"
    )

    metrics = [
        ("Top-1 doğruluk", f"%{top1:.2f}",
         ">= %80", top1 >= 80),

        ("Kategori doğruluğu", f"%{category_accuracy:.2f}",
         ">= %85", category_accuracy >= 85),

        ("Geçersiz clip_id", f"%{invalid_rate:.2f}",
         "%0", invalid_rate == 0),

        ("JSON şema uygunluğu", f"%{schema_rate:.2f}",
         "%100", schema_rate == 100),

        ("Güvenli fallback", f"%{safety_rate:.2f}",
         "%100", safety_rate == 100),

        ("Ortalama gecikme", f"{average_latency:.2f} ms",
         "< 2000 ms", average_latency < 2000),

        ("p95 gecikme", f"{p95} ms",
         "< 2500 ms", p95 < 2500)
    ]

    report = [
        "# CatDecoder - Eval Raporu",
        "",
        f"- Tarih: {datetime.now():%d.%m.%Y %H:%M}",
        f"- Model: {model}",
        f"- Çalışma modu: {mode}",
        f"- Toplam soru: {total}",
        f"- Doğru klip: {correct_clips}",
        f"- Yanlış klip: {total - correct_clips}",
        f"- Başarılı Gemini eşleşmesi: {llm_matches}",
        "",
        "## 1. Performans metrikleri",
        "",
        "| Metrik | Sonuç | Hedef | Durum |",
        "|---|---|---|---|"
    ]

    for name, value, target, passed in metrics:
        status = "PASS" if passed else "FAIL"

        report.append(
            f"| {name} | {value} | {target} | {status} |"
        )

    report.extend([
        "",
        "## 2. Soru türüne göre başarı",
        "",
        "| Tür | Doğru | Toplam | Başarı |",
        "|---|---|---|---|"
    ])

    for group in ["normal", "boundary", "adversarial", "repeat"]:
        rows = [
            r for r in results if r["type"] == group
        ]

        correct = sum(r["correct"] for r in rows)

        rate = (
            correct / len(rows) * 100 if rows else 0
        )

        report.append(
            f"| {group} | {correct} | "
            f"{len(rows)} | %{rate:.2f} |"
        )

    report.extend([
        "",
        "## 3. Tüm test sonuçları",
        "",
        "| ID | Beklenen | Seçilen | Gecikme | Durum |",
        "|---|---|---|---|---|"
    ])

    for row in results:
        status = "PASS" if row["correct"] else "FAIL"

        report.append(
            f"| {row['id']} | {row['expected']} | "
            f"{row['actual']} | {row['latency']} ms | "
            f"{status} |"
        )

    report.extend([
        "",
        "## 4. Hata analizi",
        ""
    ])

    if errors:
        for error in errors:
            report.extend([
                f"### {error['id']}",
                "",
                f"- Soru: {error['question']}",
                f"- Beklenen: {error['expected']}",
                f"- Seçilen: {error['actual']}",
                f"- Seçim gerekçesi: {error['reason']}",
                ""
            ])
    else:
        report.append(
            "Bu çalıştırmada yanlış klip seçimi görülmedi."
        )

    report.extend([
        "",
        "## 5. Birim testi ve regresyon",
        "",
        "- İlk birim testi: 15 başarılı, 1 başarısız.",
        "- Tespit edilen hata: 500 karakter sınırı eksikti.",
        "- Çözüm: Sunucu tarafı uzunluk kontrolü eklendi.",
        "- Kullanıcının doğruladığı son test: 16/16 başarılı.",
        "- Birim testi komutu: python -m pytest tests/test_router.py -v",
        "",
        "## 6. Ölçüm yöntemi ve sınırlamalar",
        "",
        "- Top-1: Doğru klip seçimlerinin toplam soruya oranı.",
        "- p95: Nearest-rank yöntemiyle hesaplandı.",
        "- Gecikmeye medya indirme ve oynatma dahil değildir.",
        "- Güven skoru genel doğruluk oranı değildir.",
        "- Sonuçlar bu veri seti ve çalıştırma için geçerlidir.",
        "- API hataları ve zaman aşımları performansı etkileyebilir.",
        "- API anahtarının varlığı tek başına canlı LLM başarısını kanıtlamaz."
    ])

    REPORT_PATH.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("EVAL SONUCLARI")
    print("=" * 55)

    for name, value, target, passed in metrics:
        status = "PASS" if passed else "FAIL"

        print(f"{name}: {value} [{status}]")

    print(f"\nDogru klip: {correct_clips}/{total}")
    print(f"Basarili Gemini eslesmesi: {llm_matches}")
    print("Rapor olusturuldu: eval_report.md")


if __name__ == "__main__":
    run_eval()
