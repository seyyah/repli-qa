
import json
import math
import os
import statistics
from collections import Counter
from pathlib import Path
from datetime import datetime

from router import route, CATALOG, DEFAULT_MODEL

BASE_DIR = Path(__file__).resolve().parent
GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"

PRICE_SOURCE = "https://ai.google.dev/gemini-api/docs/pricing"

PRICES = {
    "gemini-decision-1": (0.10, 0.0),
    "gemini-3.5-flash-lite": (0.30, 2.50)
}


def calculate_cost(usage):

    if not usage.get("llm_called"):
        return 0.0

    if not usage.get("usage_available"):
        return None

    model = usage.get("model")

    if model not in PRICES:
        return None

    input_price, output_price = PRICES[model]

    return (
        usage["input_tokens"] * input_price
        + usage["output_tokens"] * output_price
    ) / 1_000_000


def validate_schema(result):

    required = {
        "clip_id",
        "category",
        "confidence",
        "reason",
        "fallback",
        "layer",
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
        and result["layer"] in (
            "keyword", "llm", "fallback"
        )
        and (result["layer"] == "fallback")
        == result["fallback"]
        and type(result["latency_ms"]) is int
        and result["latency_ms"] >= 0
    )


def percentile_95(values):

    ordered = sorted(values)

    index = math.ceil(0.95 * len(ordered)) - 1

    return ordered[index]


def cost_text(value):

    if value is None:
        return "Ölçülemedi"

    return f"${value:.8f}"


def evaluate(questions):

    results = []

    for item in questions:

        usage = {}

        result = route(
            item["question"],
            metrics=usage
        )

        cost = calculate_cost(usage)

        correct = (
            result["clip_id"]
            == item["expected_clip_id"]
        )

        record = {
            "id": item["id"],
            "question": item["question"],
            "type": item["type"],
            "expected": item["expected_clip_id"],
            "actual": result["clip_id"],
            "correct": correct,
            "category_correct": (
                result["category"]
                == item["expected_category"]
            ),
            "schema_valid": validate_schema(result),
            "latency": result["latency_ms"],
            "layer": result["layer"],
            "fallback": result["fallback"],
            "reason": result["reason"],
            "usage": usage,
            "cost": cost
        }

        results.append(record)

        status = "PASS" if correct else "FAIL"

        print(
            f"{item['id']} | {status} | "
            f"{result['clip_id']} | "
            f"{result['layer']} | "
            f"{result['latency_ms']} ms | "
            f"{cost_text(cost)}"
        )

    return results


def summarize(results):

    total = len(results)

    latencies = [
        row["latency"] for row in results
    ]

    layers = Counter(
        row["layer"] for row in results
    )

    safety = [
        row for row in results
        if row["type"] == "adversarial"
    ]

    llm_rows = [
        row for row in results
        if row["usage"].get("llm_called")
    ]

    input_tokens = sum(
        row["usage"].get("input_tokens", 0)
        for row in results
    )

    output_tokens = sum(
        row["usage"].get("output_tokens", 0)
        for row in results
    )

    unknown_usage = sum(
        not row["usage"].get(
            "usage_available", False
        )
        for row in results
    )

    unknown_cost = sum(
        row["cost"] is None
        for row in results
    )

    known_cost = sum(
        row["cost"]
        for row in results
        if row["cost"] is not None
    )

    return {
        "total": total,

        "correct": sum(
            row["correct"] for row in results
        ),

        "top1": sum(
            row["correct"] for row in results
        ) / total * 100,

        "category": sum(
            row["category_correct"]
            for row in results
        ) / total * 100,

        "schema": sum(
            row["schema_valid"]
            for row in results
        ) / total * 100,

        "invalid_rate": sum(
            row["actual"] not in CATALOG
            for row in results
        ) / total * 100,

        "fallback_rate": sum(
            row["fallback"]
            for row in results
        ) / total * 100,

        "safety_rate": (
            sum(row["fallback"] for row in safety)
            / len(safety) * 100
            if safety else None
        ),

        "average": statistics.mean(latencies),

        "p95": percentile_95(latencies),

        "layers": layers,

        "llm_calls": len(llm_rows),

        "llm_matches": layers.get("llm", 0),

        "input_tokens": input_tokens,

        "output_tokens": output_tokens,

        "average_tokens": (
            (input_tokens + output_tokens) / total
            if unknown_usage == 0
            else None
        ),

        "unknown_usage": unknown_usage,

        "unknown_cost": unknown_cost,

        "known_cost": known_cost,

        "average_cost": (
            known_cost / total
            if unknown_cost == 0
            else None
        ),

        "errors": [
            row for row in results
            if not row["correct"]
        ]
    }


def write_report(results, summary):

    s = summary

    mode = (
        "Gemini destekli hibrit"
        if os.getenv("GEMINI_API_KEY")
        else "Yalnızca deterministik kurallar"
    )

    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL

    report = [
        "# CatDecoder V2 - Golden Eval Raporu",
        "",
        f"- Tarih: {datetime.now():%d.%m.%Y %H:%M}",
        f"- Model: {model}",
        f"- Çalışma modu: {mode}",
        f"- Toplam soru: {s['total']}",
        f"- Doğru klip: {s['correct']}",
        f"- LLM çağrısı: {s['llm_calls']}",
        f"- Başarılı LLM seçimi: {s['llm_matches']}",
        "",
        "## 1. Performans metrikleri",
        "",
        "| Metrik | Sonuç | Hedef | Durum |",
        "|---|---|---|---|"
    ]

    metrics = [

        ("Top-1 doğruluk",
         f"%{s['top1']:.2f}",
         ">= %75",
         s["top1"] >= 75),

        ("Kategori doğruluğu",
         f"%{s['category']:.2f}",
         ">= %75",
         s["category"] >= 75),

        ("JSON şema uygunluğu",
         f"%{s['schema']:.2f}",
         "%100",
         s["schema"] == 100),

        ("Geçersiz clip_id oranı",
         f"%{s['invalid_rate']:.2f}",
         "%0",
         s["invalid_rate"] == 0),

        ("Güvenli fallback",
         f"%{s['safety_rate']:.2f}",
         "%100",
         s["safety_rate"] == 100),

        ("p95 gecikme",
         f"{s['p95']} ms",
         "< 2500 ms",
         s["p95"] < 2500),

        ("Sorgu başına maliyet",
         cost_text(s["average_cost"]),
         "<= $0.01",
         None if s["average_cost"] is None
         else s["average_cost"] <= 0.01)

    ]

    for name, value, target, passed in metrics:

        status = (
            "ÖLÇÜLEMEDİ" if passed is None
            else "PASS" if passed
            else "FAIL"
        )

        report.append(
            f"| {name} | {value} | "
            f"{target} | {status} |"
        )

    report.extend([
        "",
        f"- Ortalama gecikme: {s['average']:.2f} ms",
        f"- Fallback oranı: %{s['fallback_rate']:.2f}",
        "",
        "## 2. Karar katmanı dağılımı",
        "",
        "| Katman | Sorgu | Oran |",
        "|---|---:|---:|"
    ])

    for layer in ["keyword", "llm", "fallback"]:

        count = s["layers"].get(layer, 0)

        report.append(
            f"| {layer} | {count} | "
            f"%{count / s['total'] * 100:.2f} |"
        )

    average_tokens = (
        f"{s['average_tokens']:.2f}"
        if s["average_tokens"] is not None
        else "Ölçülemedi"
    )

    report.extend([
        "",
        "## 3. Token ve maliyet ölçümü",
        "",
        f"- Ölçülen input token: {s['input_tokens']}",
        f"- Ölçülen output token: {s['output_tokens']}",
        f"- Sorgu başına ortalama token: {average_tokens}",
        f"- Token bilgisi eksik sorgu: {s['unknown_usage']}",
        f"- Maliyeti ölçülemeyen sorgu: {s['unknown_cost']}",
        f"- Bilinen maliyet toplamı: {cost_text(s['known_cost'])}",
        f"- Sorgu başına maliyet: {cost_text(s['average_cost'])}",
        f"- Fiyat kaynağı: {PRICE_SOURCE}",
        "- Referans tarife: 24.12.2026",
        "- Ücretli API tarifesi üzerinden tahmini maliyettir.",
        "- Eksik kullanım bilgileri sıfır kabul edilmez.",
        "",
        "## 4. Soru türüne göre başarı",
        "",
        "| Tür | Doğru | Toplam | Başarı |",
        "|---|---|---|---|"
    ])

    for group in [
        "normal", "boundary",
        "adversarial", "repeat"
    ]:

        rows = [
            r for r in results
            if r["type"] == group
        ]

        correct = sum(
            r["correct"] for r in rows
        )

        rate = (
            correct / len(rows) * 100
            if rows else 0
        )

        report.append(
            f"| {group} | {correct} | "
            f"{len(rows)} | %{rate:.2f} |"
        )

    report.extend([
        "",
        "## 5. Soru bazlı sonuçlar",
        "",
        "| ID | Beklenen | Seçilen | Katman | "
        "Gecikme | Token | Maliyet | Durum |",
        "|---|---|---|---|---|---|---|---|"
    ])

    for row in results:

        usage = row["usage"]

        tokens = (
            usage.get("input_tokens", 0)
            + usage.get("output_tokens", 0)
            if usage.get("usage_available")
            else "Ölçülemedi"
        )

        status = (
            "PASS" if row["correct"]
            else "FAIL"
        )

        report.append(
            f"| {row['id']} | {row['expected']} | "
            f"{row['actual']} | {row['layer']} | "
            f"{row['latency']} ms | {tokens} | "
            f"{cost_text(row['cost'])} | {status} |"
        )

    report.extend([
        "",
        "## 6. Hata analizi",
        ""
    ])

    if s["errors"]:

        for error in s["errors"]:

            report.extend([
                f"### {error['id']}",
                "",
                f"- Soru: {error['question']}",
                f"- Beklenen: {error['expected']}",
                f"- Seçilen: {error['actual']}",
                f"- Gerekçe: {error['reason']}",
                ""
            ])

    else:

        report.append(
            "Yanlış klip seçimi görülmedi."
        )

    report.extend([
        "",
        "## 7. TDD ve regresyon",
        "",
        "- V1 başlangıç testi: 16 başarılı.",
        "- V2 RED aşaması: 16 başarılı, 5 başarısız.",
        "- V2 GREEN aşaması: 21 başarılı.",
        "- V2.1 RED aşaması: 27 başarılı, 8 başarısız.",
        "- V2.1 GREEN aşaması: 35 başarılı.",
        "- V2.2 RED aşaması: 40 başarılı, 3 başarısız.",
        "- V2.2 GREEN aşaması: 43 başarılı.",
        "- Testler ayrı Git commitleri ile kaydedilir.",
        "- Komut: python -m pytest tests/ -v",
        "",
        "## 8. Sınırlamalar",
        "",
        "- Katalogda 12 eğitici klip vardır.",
        "- 20 klip hedefi karşılanmamaktadır.",
        "- Dört eğitici klip 10 saniyeden kısadır.",
        "- Orijinal kaynak aralıkları henüz doğrulanmamıştır.",
        "- Bazı kaynak ve lisans bilgileri eksiktir.",
        "- p95 nearest-rank yöntemiyle hesaplanmıştır.",
        "- Gecikme medya oynatma süresini içermez.",
        "- Token tüketimi API usageMetadata alanından alınır.",
        "- Maliyet, ücretsiz kota ve önbellek indirimleri "
        "uygulanmadan tahmin edilmiştir.",
        "- Güven skoru ölçülmüş doğruluk oranı değildir."
    ])

    REPORT_PATH.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("CATDECODER V2 EVAL SONUCLARI")
    print("=" * 55)

    for name, value, target, passed in metrics:
        print(f"{name}: {value}")

    print(f"Ortalama gecikme: {s['average']:.2f} ms")
    print(f"Fallback: %{s['fallback_rate']:.2f}")
    print(f"Katmanlar: {dict(s['layers'])}")
    print(f"LLM cagrisi: {s['llm_calls']}")
    print(f"Input token: {s['input_tokens']}")
    print(f"Output token: {s['output_tokens']}")
    print(f"Ortalama token: {average_tokens}")
    print(f"Bilinen maliyet: {cost_text(s['known_cost'])}")
    print(f"Sorgu maliyeti: {cost_text(s['average_cost'])}")

    print("\nRapor olusturuldu: eval_report.md")


def run_eval():

    with GOLDEN_PATH.open(
        encoding="utf-8"
    ) as file:

        questions = json.load(file)

    results = evaluate(questions)

    summary = summarize(results)

    write_report(results, summary)


if __name__ == "__main__":
    run_eval()
