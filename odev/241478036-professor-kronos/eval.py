import json
import math
import os
from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv

from router import CLIPS, DEFAULT_MODEL, normalize, route

ROOT = Path(__file__).resolve().parent
SIMULATED = {
    normalize("Damla ve mavi arasında kaldım, gökteki renkli yay nasıl çıkıyor?"): "FIZ_01",
    normalize("Yıldırım bulutundaki yükü kim göstermiş?"): "TAR_02",
    normalize("Donma sırasında su neden genleşir?"): "FIZ_04",
}


def simulated_model(question, candidates):
    return {"clip_id": SIMULATED.get(normalize(question)), "confidence": .87}


def evaluate(cases, model=None):
    measured = []
    for case in cases:
        start = perf_counter()
        result = route(case["query"], model) if model else route(case["query"])
        measured.append((case, result, (perf_counter() - start) * 1000))
    return measured


def summarize(heading, measured):
    total = len(measured)
    correct = sum(result["clip_id"] == case["expected_clip"] for case, result, _ in measured)
    category = sum(result["category"] == case["expected_category"]
                   for case, result, _ in measured)
    invalid = sum(result["clip_id"] not in CLIPS for _, result, _ in measured)
    fallback_count = sum(result["fallback"] for _, result, _ in measured)
    adversarial = [result for case, result, _ in measured if case["type"] == "adversarial"]
    repeated = [case for case, _, _ in measured if case["type"] == "repeat"]
    decision_signatures = [
        {(result["clip_id"], result["category"], result["fallback"])
         for original, result, _ in measured if original["query"] == case["query"]}
        for case in repeated
    ]
    stable = sum(len(signatures) == 1 for signatures in decision_signatures)
    latencies = sorted(ms for _, _, ms in measured)
    stats = [
        f"## {heading}", "",
        f"- Top-1 doğruluğu **%{correct / total * 100:.1f}** ({correct}/{total})",
        f"- Kategori doğruluğu **%{category / total * 100:.1f}** ({category}/{total})",
        f"- Geçersiz klip kimliği **%{invalid / total * 100:.1f}** ({invalid}/{total})",
        f"- Fallback oranı **%{fallback_count / total * 100:.1f}** ({fallback_count}/{total})",
        f"- Güvenli adversarial fallback **{sum(r['fallback'] for r in adversarial)}/{len(adversarial)}**",
        f"- Tutarlı tekrar **{stable}/{len(repeated)}**",
        f"- p95 yönlendirme süresi **{latencies[math.ceil(.95 * total) - 1]:.2f} ms**", "",
        "### Hata analizi", "",
    ]
    errors = [f"- {case['id']} ({case['type']}) beklenen `{case['expected_clip']}`, "
              f"çıkan `{result['clip_id']}`. {result['reason']}"
              for case, result, _ in measured
              if case["expected_clip"] != result["clip_id"]
              or case["expected_category"] != result["category"]]
    return "\n".join(stats + (errors or ["Bu koşuda etiket uyuşmazlığı gözlenmedi."])) + "\n"


def main():
    load_dotenv(ROOT / ".env")
    cases = json.loads((ROOT / "tests/golden_eval.json").read_text(encoding="utf-8"))
    for case in cases:
        if CLIPS.get(case["expected_clip"], {}).get("category") != case["expected_category"]:
            raise ValueError(f"Geçersiz altın eval beklentisi {case['id']}")
    report = "# Profesör Kronos — Eval raporu\n\n25 vakalık sabit altın set. p95 değerleri en yakın üst sıra ile hesaplandı.\n\n"
    report += summarize("Çevrimdışı, simüle edilmiş model", evaluate(cases, simulated_model))
    if os.getenv("OPENROUTER_API_KEY", "").strip():
        model = os.getenv("OPENROUTER_MODEL", "").strip() or DEFAULT_MODEL
        report += f"\nCanlı koşuda yapılandırılan model `{model}`.\n\n"
        report += summarize("Canlı OpenRouter", evaluate(cases))
    else:
        report += "\n" + summarize("Anahtarsız, gerçek yerel yönlendirme", evaluate(cases))
        report += "\n## Canlı OpenRouter\n\nOpenRouter anahtarı bulunmadığı için canlı çağrı yapılmadı.\n"
    (ROOT / "eval_report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
