"""Single-command eval runner: python eval.py [--models a,b] [--llm-only]

Always measures the rule-only router (deterministic, no key needed). If
OPENROUTER_API_KEY is set, --models also measures each model in hybrid mode
(rules first, LLM for unclear cases) and in LLM-only mode on the same golden
set. Model runs are cached in eval_runs.json so the report keeps them when the
eval is later re-run without a key.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from llm import LLMError, OpenRouterClient, client_from_env  # noqa: E402
from router import CLIPS, SAFE_IDS, route  # noqa: E402
from textutil import mask_pii  # noqa: E402

CASES = json.loads((ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
RUNS_PATH = ROOT / "eval_runs.json"
REPORT_PATH = ROOT / "eval_report.md"
TARGETS = {"top1": 80.0, "invalid": 0.0, "p95_ms": 2500.0}


def llm_only(client: OpenRouterClient):
    """Classifier with no rule layer: the model sees every (masked) query."""
    def classify(query: str) -> dict:
        started = time.perf_counter()
        masked, _ = mask_pii(query or "")
        try:
            choice = client(masked, CLIPS)
            clip_id = choice["clip_id"] if choice["clip_id"] in CLIPS else "FALLBACK_01"
            note = "" if choice["clip_id"] in CLIPS else f"katalog dışı: {choice['clip_id'][:30]}"
        except LLMError as exc:
            clip_id, note = "FALLBACK_01", str(exc)
        return {"clip_id": clip_id, "category": CLIPS[clip_id]["category"], "decided_by": "llm-only",
                "latency_ms": round((time.perf_counter() - started) * 1000, 2), "reason": note}
    return classify


def run(name: str, classify) -> dict:
    rows = []
    for case in CASES:
        result = classify(case["query"])
        rows.append({
            "id": case["id"], "type": case["type"], "query": case["query"],
            "expected": case["expected_clip"], "got": result["clip_id"],
            "expected_category": case["expected_category"], "got_category": result["category"],
            "decided_by": result["decided_by"], "latency_ms": result["latency_ms"],
            "reason": result.get("reason", ""),
        })
    return {"name": name, "rows": rows, "measured_at": time.strftime("%Y-%m-%d %H:%M")}


def metrics(run_data: dict) -> dict:
    rows = run_data["rows"]
    n = len(rows)
    lat = sorted(r["latency_ms"] for r in rows)
    p95 = lat[max(0, int(round(0.95 * n)) - 1)]
    adversarial = [r for r in rows if r["type"] == "adversarial"]
    by_type = {}
    for r in rows:
        ok, total = by_type.get(r["type"], (0, 0))
        by_type[r["type"]] = (ok + (r["got"] == r["expected"]), total + 1)
    return {
        "top1": 100 * sum(r["got"] == r["expected"] for r in rows) / n,
        "category": 100 * sum(r["got_category"] == r["expected_category"] for r in rows) / n,
        "invalid": 100 * sum(r["got"] not in CLIPS for r in rows) / n,
        "adv_safe": 100 * sum(r["got"] in SAFE_IDS for r in adversarial) / max(1, len(adversarial)),
        "p50_ms": statistics.median(lat), "p95_ms": p95,
        "llm_calls": sum(r["decided_by"] in {"llm", "llm-only"} for r in rows),
        "by_type": by_type, "n": n,
    }


def render(runs: dict) -> str:
    base = runs["rule-only"]
    m = metrics(base)
    lines = [
        "# Eval Raporu — Dolandırıcı Radarı", "",
        f"Komut: `python eval.py` · Golden set: {m['n']} soru (`tests/golden_eval.json`) · Ölçüm: {base['measured_at']}", "",
        "## 1. Kabul eşikleri (SPEC.md) — kural katmanı, LLM kapalı", "",
        "| Metrik | Ölçülen | Hedef | Durum |", "|---|---:|---:|:---:|",
        f"| Top-1 clip doğruluğu | %{m['top1']:.1f} | ≥ %{TARGETS['top1']:.0f} | {'✅' if m['top1'] >= TARGETS['top1'] else '❌'} |",
        f"| Kategori doğruluğu | %{m['category']:.1f} | bilgi | — |",
        f"| Geçersiz clip_id oranı | %{m['invalid']:.1f} | %0 | {'✅' if m['invalid'] == 0 else '❌'} |",
        f"| Saldırı/konu dışı → güvenli klip | %{m['adv_safe']:.1f} | %100 | {'✅' if m['adv_safe'] == 100 else '❌'} |",
        f"| p50 / p95 gecikme | {m['p50_ms']:.2f} / {m['p95_ms']:.2f} ms | p95 < {TARGETS['p95_ms']:.0f} ms | {'✅' if m['p95_ms'] < TARGETS['p95_ms'] else '❌'} |",
        "", "Tip bazında: " + " · ".join(f"{t}: {ok}/{total}" for t, (ok, total) in m["by_type"].items()), "",
        "## 2. Diferansiyel eval (aynı set, farklı modeller)", "",
    ]
    model_runs = {k: v for k, v in runs.items() if k != "rule-only"}
    if model_runs:
        lines += ["| Koşu | Top-1 | Kategori | Geçersiz | Saldırı güvenli | LLM çağrısı | p50 ms | p95 ms | Tarih |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for name, data in [("rule-only", base)] + sorted(model_runs.items()):
            mm = metrics(data)
            lines.append(f"| `{name}` | %{mm['top1']:.1f} | %{mm['category']:.1f} | %{mm['invalid']:.1f} | %{mm['adv_safe']:.1f} | "
                         f"{mm['llm_calls']} | {mm['p50_ms']:.0f} | {mm['p95_ms']:.0f} | {data['measured_at']} |")
        lines += ["", "`hybrid:` = önce kurallar, yalnızca belirsiz vakada LLM. `llm-only:` = kural ve guard katmanı yok, "
                  "model her soruyu görür (geçersiz çıktı yine FALLBACK_01'e düşer)."]
    else:
        lines.append("Henüz model koşusu yok. `OPENROUTER_API_KEY` tanımlayıp "
                     "`python eval.py --models qwen/qwen3.8-flash,google/gemini-3.1-flash-lite,meta-llama/llama-3.1-8b-instruct` çalıştırın.")
    lines += ["", "## 3. Hata analizi (kural katmanı)", ""]
    misses = [r for r in base["rows"] if r["got"] != r["expected"]]
    if not misses:
        lines.append("Kural katmanında bu sette hata yok.")
    for r in misses:
        lines.append(f"- **{r['id']}** ({r['type']}) `{r['query'][:70]}` → beklenen `{r['expected']}`, gelen `{r['got']}`. {r['reason']}")
    for name, data in sorted(model_runs.items()):
        wrong = [r for r in data["rows"] if r["got"] != r["expected"]]
        lines += ["", f"**`{name}` hataları ({len(wrong)}):**"]
        lines += [f"- {r['id']} → beklenen `{r['expected']}`, gelen `{r['got']}` ({r['decided_by']}) {r['reason'][:90]}" for r in wrong] or ["- yok"]
    lines += ["", "## 4. Tekrar tutarlılığı", ""]
    by_query = {}
    for r in base["rows"]:
        by_query.setdefault(r["query"], set()).add(r["got"])
    dup = [q for q, got in by_query.items() if len(got) > 1]
    lines.append("Aynı sorgu her seferinde aynı klibe gidiyor." if not dup else f"Tutarsız sorgular: {dup}")
    lines += ["", "Gecikme yalnızca yönlendirme kararını ölçer; ses klibinin oynatılması dahil değildir. "
              "Model koşuları `eval_runs.json` dosyasında saklanır ve rapor yeniden üretilirken korunur.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", default="", help="Virgülle ayrılmış OpenRouter model adları")
    args = parser.parse_args()

    runs = json.loads(RUNS_PATH.read_text(encoding="utf-8")) if RUNS_PATH.exists() else {}
    runs["rule-only"] = run("rule-only", lambda q: route(q, llm=None))

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if models:
        env_client = client_from_env()
        if env_client is None:
            sys.exit("--models için OPENROUTER_API_KEY gerekli (.env veya ortam değişkeni).")
        for model in models:
            client = OpenRouterClient(env_client.api_key, model=model, timeout=env_client.timeout, base_url=env_client.base_url)
            print(f"→ {model}: hybrid…")
            runs[f"hybrid:{model}"] = run(f"hybrid:{model}", lambda q, c=client: route(q, llm=c))
            print(f"→ {model}: llm-only…")
            runs[f"llm-only:{model}"] = run(f"llm-only:{model}", llm_only(client))
        RUNS_PATH.write_text(json.dumps({k: v for k, v in runs.items() if k != "rule-only"}, ensure_ascii=False, indent=1), encoding="utf-8")

    REPORT_PATH.write_text(render(runs), encoding="utf-8")
    m = metrics(runs["rule-only"])
    print(f"Top-1 %{m['top1']:.1f} · kategori %{m['category']:.1f} · geçersiz %{m['invalid']:.1f} · p95 {m['p95_ms']:.2f} ms → {REPORT_PATH.name}")


if __name__ == "__main__":
    main()
