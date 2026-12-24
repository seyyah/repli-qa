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

# Üç yönlendirici de aynı ön katmanı kullanır.
# Fark, ön katmanın çözemediği soruları kimin seçtiğidir.

ROUTERS = [
    ("Keyword Only", {"GEMINI_API_KEY": ""}),
    ("Flash-Lite", {
        "GEMINI_MODEL": "gemini-3.5-flash-lite"
    }),
    ("Gemini Decision 1", {
        "GEMINI_MODEL": "gemini-decision-1"
    })
]


def unanswered(results):
    """Cevap veya kullanım bilgisi gelmeyen çağrılar."""

    return sum(
        row["usage"].get("llm_called", False)
        and not row["usage"].get("usage_available", False)
        for row in results
    )


def llm_latency(results):
    values = [
        row["latency"] for row in results
        if row["usage"].get("llm_called")
    ]

    if not values:
        return "-"

    return f"{sum(values) / len(values):.0f} ms"


METRICS = [
    ("Doğru klip",
     lambda r, s: f"{s['correct']}/{s['total']}"),
    ("Top-1 doğruluk",
     lambda r, s: f"%{s['top1']:.2f}"),
    ("Kategori doğruluğu",
     lambda r, s: f"%{s['category']:.2f}"),
    ("JSON şema uygunluğu",
     lambda r, s: f"%{s['schema']:.2f}"),
    ("Geçersiz clip_id",
     lambda r, s: f"%{s['invalid_rate']:.2f}"),
    ("Güvenli fallback",
     lambda r, s: f"%{s['safety_rate']:.2f}"),
    ("Fallback oranı",
     lambda r, s: f"%{s['fallback_rate']:.2f}"),
    ("Ortalama gecikme",
     lambda r, s: f"{s['average']:.2f} ms"),
    ("p95 gecikme",
     lambda r, s: f"{s['p95']} ms"),
    ("LLM çağrısı başına gecikme",
     lambda r, s: llm_latency(r)),
    ("LLM çağrısı",
     lambda r, s: s["llm_calls"]),
    ("Cevapsız LLM çağrısı",
     lambda r, s: unanswered(r)),
    ("Başarılı LLM seçimi",
     lambda r, s: s["llm_matches"]),
    ("Input token",
     lambda r, s: s["input_tokens"]),
    ("Output token",
     lambda r, s: s["output_tokens"]),
    ("Bilinen toplam maliyet",
     lambda r, s: cost_text(s["known_cost"])),
    ("Sorgu başına maliyet",
     lambda r, s: cost_text(s["average_cost"]))
]


def table_row(cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def main():

    if not os.getenv("GEMINI_API_KEY"):

        print("HATA: Gemini API anahtari bulunamadi.")

        raise SystemExit(1)

    with GOLDEN_PATH.open(
        encoding="utf-8"
    ) as file:

        questions = json.load(file)

    runs = []

    for name, env in ROUTERS:

        print("\n" + "=" * 55)
        print(f"ROUTER: {name}")
        print("=" * 55)

        with patch.dict(os.environ, env):
            results = evaluate(questions)

        runs.append((name, results, summarize(results)))

    names = [name for name, _, _ in runs]

    report = [
        "# CatDecoder V2 - Diferansiyel Eval",
        "",
        f"- Tarih: {datetime.now():%d.%m.%Y %H:%M}",
        f"- Soru sayısı: {len(questions)}",
        "- Keyword Only: Yalnızca deterministik kurallar.",
        "- Flash-Lite: Kurallar + gemini-3.5-flash-lite.",
        "- Gemini Decision 1: Kurallar + gemini-decision-1.",
        "- Aynı veri seti ve katalog kullanılmıştır.",
        f"- Timeout: {os.getenv('LLM_TIMEOUT', '2')} sn",
        f"- Fiyat kaynağı: {PRICE_SOURCE}",
        "",
        "## 1. Yönlendirici karşılaştırması",
        "",
        table_row(["Metrik"] + names),
        table_row(["---"] * (len(names) + 1))
    ]

    print("\nKARSILASTIRMA SONUCLARI")

    for title, value in METRICS:

        values = [
            str(value(results, summary))
            for _, results, summary in runs
        ]

        report.append(table_row([title] + values))

        print(f"{title}: " + " / ".join(values))

    report.extend([
        "",
        "## 2. Soru bazlı karşılaştırma",
        "",
        table_row(
            ["ID", "Beklenen"] + names
            + [f"{name} ms" for name in names[1:]]
        ),
        table_row(["---"] * (len(names) * 2 + 1))
    ])

    for rows in zip(*(results for _, results, _ in runs)):

        report.append(table_row(
            [rows[0]["id"], rows[0]["expected"]]
            + [row["actual"] for row in rows]
            + [row["latency"] for row in rows[1:]]
        ))

    report.extend(["", "## 3. Hata analizi"])

    for name, _, summary in runs:

        report.extend(["", f"### {name}", ""])

        if not summary["errors"]:

            report.append(
                "- Yanlış klip seçimi görülmedi."
            )

        for error in summary["errors"]:

            report.append(
                f"- {error['id']}: {error['question']} "
                f"Beklenen: {error['expected']}. "
                f"Seçilen: {error['actual']}. "
                f"Gerekçe: {error['reason']}"
            )

    report.extend([
        "",
        "## 4. Notlar",
        "",
        "- Sonuçlar yalnızca bu veri seti için geçerlidir.",
        "- Ağ koşulları ve API hataları sonuçları etkileyebilir.",
        "- Cevapsız çağrılarda beklenen sonuç fallback ise "
        "soru doğru sayılır, modelin kararı ölçülmüş olmaz.",
        "- Maliyet ücretli API tarifesi üzerinden tahminidir.",
        "- Eksik kullanım bilgisi sıfır kabul edilmemiştir."
    ])

    REPORT_PATH.write_text(
        "\n".join(report) + "\n",
        encoding="utf-8"
    )

    print("\nRapor olusturuldu: differential_eval.md")


if __name__ == "__main__":
    main()
