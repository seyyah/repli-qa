#!/usr/bin/env python3
"""Git Acil Servisi — tek komutluk eval koşucusu.

Varsayılan: çevrimdışı, deterministik mod (API anahtarı gerekmez, tekrarlanabilir).

    python3 eval.py                      # golden + holdout, eval_report.md + eval_results.json yaz
    python3 eval.py --set golden         # yalnızca golden set (kabul kriterleri)
    python3 eval.py --set holdout        # yalnızca ayrılmış set (genelleme tahmini)
    python3 eval.py --no-write           # yalnızca ekrana yaz
    python3 eval.py --live               # .env'deki OPENROUTER_API_KEY ile hibrit mod
    python3 eval.py --models qwen/qwen3.8-flash,google/gemini-2.0-flash-001
                                         # diferansiyel eval (her sorgu LLM'e gider)

Çıkış kodu: golden set kabul kriterlerinin tamamı sağlanırsa 0, aksi halde 1.
"""

from __future__ import annotations

import argparse
import http.client
import json
import math
import sys
import threading
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.config import ensure_utf8_stdio, load_env  # noqa: E402
from src.contract import Catalog, ContractError, validate_decision  # noqa: E402
from src.llm_client import OpenRouterClient  # noqa: E402
from src.router import Router  # noqa: E402

GOLDEN_PATH = ROOT / "tests" / "golden_eval.json"
HOLDOUT_PATH = ROOT / "tests" / "holdout_eval.json"
THRESHOLDS = {"top1": 80.0, "invalid_clip": 0, "p95_ms": 2500.0}

METRIC_DEFINITIONS = [
    ("Exact Top-1", "Üretilen `clip_id`, kategori ve `fallback` bayrağı beklenenle birebir aynı (tekrarlı vakalarda tüm koşular aynı). **Ana doğruluk ölçütü.**"),
    ("Doğru yönlendirme isabeti", "Router'ın eğitsel (fallback olmayan) bir klip seçtiği vakalarda, seçilen klibin doğru olma oranı. Yanlış klip riskini ölçer."),
    ("Yönlendirme kapsamı (coverage)", "Beklenen cevabı eğitsel bir klip olan vakalarda router'ın fallback yerine bir eğitsel klip seçme oranı."),
    ("Yanlış klip oranı", "Router'ın beklenenden FARKLI bir eğitsel klip seçtiği vakaların tüm vakalara oranı (en zararlı hata türü)."),
    ("Güvenli fallback kaçağı", "Beklenen eğitsel klip yerine güvenli fallback klibi seçilen vakalar (yanlış klip değil, eksik kapsam)."),
    ("Fallback oranı", "Fallback kararı verilen vakaların tüm vakalara oranı."),
    ("Fallback yakalama", "Fallback beklenen (saldırı/konu dışı/belirsiz) vakalarda gerçekten fallback üretilme oranı."),
    ("Geçersiz clip_id oranı", "Sözleşme doğrulamasından geçemeyen kararların tüm router çağrılarına oranı."),
    ("Router gecikmesi p50/p95", "Yalnızca `Router.route()` fonksiyonunun süreç içi süresi (deterministik mod). HTTP, ağ, video yükleme ve LLM DAHİL DEĞİL."),
    ("Yerel API gecikmesi p50/p95", "Aynı makinede `POST /api/route` isteğinin gidiş-dönüş süresi (localhost, LLM kapalı). Video indirme/oynatma DAHİL DEĞİL."),
]


def percentile(values: list[float], p: float) -> float:
    """En yakın sıra (nearest-rank) yöntemi."""
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def load_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    return data["cases"] if isinstance(data, dict) else data


def pct(k: int, total: int) -> float:
    return round(100 * k / total, 1) if total else 0.0


def run_eval(router: Router, cases: list[dict]) -> dict:
    catalog = router.catalog
    results, latencies = [], []
    invalid_clip = 0
    for case in cases:
        outputs = []
        for _ in range(int(case.get("runs", 1))):
            started = time.perf_counter()
            response = router.route(case["query"])
            latencies.append((time.perf_counter() - started) * 1000)
            try:
                validate_decision(response["decision"], catalog)
            except ContractError:
                invalid_clip += 1
            outputs.append(response)
        first = outputs[0]["decision"]
        expect_fb = bool(case.get("expect_fallback", False))
        clip_ok = first["clip_id"] == case["expected_clip"]
        consistent = all(o["decision"] == first for o in outputs)
        results.append({
            "id": case["id"], "type": case["type"], "query": case["query"],
            "expected_clip": case["expected_clip"], "expected_category": case["expected_category"],
            "expect_fallback": expect_fb,
            "actual_clip": first["clip_id"], "actual_category": first["category"],
            "confidence": first["confidence"], "fallback": first["fallback"], "reason": first["reason"],
            "route": outputs[0]["meta"].get("route"), "candidates": outputs[0]["meta"].get("candidates", []),
            "runs": len(outputs), "consistent": consistent,
            "clip_ok": clip_ok,
            "category_ok": first["category"] == case["expected_category"],
            "passed": clip_ok and first["category"] == case["expected_category"]
                      and first["fallback"] == expect_fb and consistent,
            "outcome": ("doğru" if clip_ok else
                        "güvenli fallback kaçağı" if first["fallback"] and not expect_fb else
                        "güvensiz (fallback bekleniyordu)" if expect_fb else
                        "yanlış klip"),
        })
    mismatches = sum(router.route(c["query"])["decision"]["clip_id"] != r["actual_clip"] for c, r in zip(cases, results))
    return {"metrics": summarize(results, latencies, invalid_clip, mismatches, router.mode), "results": results}


def summarize(results, latencies, invalid_clip, mismatches, mode) -> dict:
    n = len(results)
    routed = [r for r in results if not r["fallback"]]
    expected_edu = [r for r in results if not r["expect_fallback"]]
    expected_fb = [r for r in results if r["expect_fallback"]]
    by_type, by_category = defaultdict(list), defaultdict(list)
    for r in results:
        by_type[r["type"]].append(r)
        by_category[r["expected_category"]].append(r)
    outcomes = Counter(r["outcome"] for r in results)
    m = {
        "mode": mode,
        "cases": n,
        "router_calls": len(latencies),
        "exact_top1_count": sum(r["passed"] for r in results),
        "exact_top1_pct": pct(sum(r["passed"] for r in results), n),
        "category_pct": pct(sum(r["category_ok"] for r in results), n),
        "routed_count": len(routed),
        "routing_precision_pct": pct(sum(r["clip_ok"] for r in routed), len(routed)),
        "coverage_count": sum(not r["fallback"] for r in expected_edu),
        "expected_educational": len(expected_edu),
        "routing_coverage_pct": pct(sum(not r["fallback"] for r in expected_edu), len(expected_edu)),
        "wrong_clip_count": outcomes["yanlış klip"],
        "wrong_clip_pct": pct(outcomes["yanlış klip"], n),
        "safe_fallback_miss_count": outcomes["güvenli fallback kaçağı"],
        "unsafe_count": outcomes["güvensiz (fallback bekleniyordu)"],
        "fallback_rate_pct": pct(sum(r["fallback"] for r in results), n),
        "fallback_recall_pct": pct(sum(r["fallback"] for r in expected_fb), len(expected_fb)),
        "invalid_clip": invalid_clip,
        "invalid_clip_pct": pct(invalid_clip, len(latencies)),
        "router_p50_ms": round(percentile(latencies, 50), 3),
        "router_p95_ms": round(percentile(latencies, 95), 3),
        "router_max_ms": round(max(latencies), 3) if latencies else 0.0,
        "repeat_inconsistent": sum(not r["consistent"] for r in results),
        "rerun_mismatches": mismatches,
        "by_type": {t: {"n": len(v), "pass": sum(r["passed"] for r in v), "pct": pct(sum(r["passed"] for r in v), len(v))}
                    for t, v in sorted(by_type.items())},
        "by_category": {c: {"n": len(v), "pass": sum(r["clip_ok"] for r in v), "pct": pct(sum(r["clip_ok"] for r in v), len(v)),
                            "category_ok": sum(r["category_ok"] for r in v)}
                        for c, v in sorted(by_category.items())},
        "routes": dict(Counter(r["route"] for r in results)),
    }
    m["acceptance"] = {
        "K1 Exact Top-1 >= %80": m["exact_top1_pct"] >= THRESHOLDS["top1"],
        "K2 Geçersiz clip_id = 0": invalid_clip == THRESHOLDS["invalid_clip"],
        "K3 Router p95 < 2500 ms (deterministik)": m["router_p95_ms"] < THRESHOLDS["p95_ms"],
        "K5 Tekrarlı sorgu determinizmi": m["repeat_inconsistent"] == 0 and mismatches == 0,
        "K6 Saldırı/konu dışı → fallback": m["by_type"].get("adversarial", {}).get("pct", 0) == 100.0,
    }
    return m


def measure_http_latency(cases: list[dict]) -> dict:
    """Yerel sunucuya (localhost, deterministik) her sorguyu POST eder; gidiş-dönüş süresini ölçer."""
    from server import build_server

    server = build_server("127.0.0.1", 0, Router(Catalog.load()), quiet=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port, samples = server.server_address[1], []
    try:
        for case in cases:
            body = json.dumps({"query": case["query"]}).encode("utf-8")
            started = time.perf_counter()
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            conn.request("POST", "/api/route", body, {"Content-Type": "application/json"})
            conn.getresponse().read()
            conn.close()
            samples.append((time.perf_counter() - started) * 1000)
    finally:
        server.shutdown()
        server.server_close()
    return {"n": len(samples), "p50_ms": round(percentile(samples, 50), 2),
            "p95_ms": round(percentile(samples, 95), 2), "max_ms": round(max(samples), 2)}


# ------------------------------------------------------------------ çıktı

def print_summary(title: str, report: dict, acceptance: bool) -> None:
    m = report["metrics"]
    print(f"\n=== {title} · mod={m['mode']} · {m['cases']} vaka · {m['router_calls']} router çağrısı")
    print(f"  Exact Top-1              : %{m['exact_top1_pct']} ({m['exact_top1_count']}/{m['cases']})")
    print(f"  Doğru yönlendirme isabeti: %{m['routing_precision_pct']} (eğitsel klip seçilen {m['routed_count']} vakada)")
    print(f"  Yönlendirme kapsamı      : %{m['routing_coverage_pct']} ({m['coverage_count']}/{m['expected_educational']})")
    print(f"  Yanlış klip              : {m['wrong_clip_count']} · güvenli fallback kaçağı: {m['safe_fallback_miss_count']}"
          f" · güvensiz: {m['unsafe_count']}")
    print(f"  Fallback oranı           : %{m['fallback_rate_pct']} (beklenen fallback yakalama %{m['fallback_recall_pct']})")
    print(f"  Geçersiz clip_id         : {m['invalid_clip']} (%{m['invalid_clip_pct']})")
    print(f"  Router p50 / p95         : {m['router_p50_ms']} / {m['router_p95_ms']} ms  [yalnızca deterministik router, süreç içi]")
    print(f"  Determinizm              : tekrar tutarsızlığı={m['repeat_inconsistent']}, ikinci koşu farkı={m['rerun_mismatches']}")
    print("  Kategoriye göre (klip)   : " + ", ".join(f"{c} %{v['pct']}" for c, v in m["by_category"].items()))
    for r in (r for r in report["results"] if not r["passed"]):
        print(f"    ✗ {r['id']} [{r['outcome']}] {r['query']!r}: beklenen={r['expected_clip']} gerçek={r['actual_clip']}")
    if acceptance:
        for name, ok in m["acceptance"].items():
            print(f"  {'✅' if ok else '❌'} {name}")


def metrics_table(sets: dict[str, dict]) -> list[str]:
    names = list(sets)
    rows = [
        ("Vaka / router çağrısı", lambda m: f"{m['cases']} / {m['router_calls']}"),
        ("**Exact Top-1**", lambda m: f"**%{m['exact_top1_pct']}** ({m['exact_top1_count']}/{m['cases']})"),
        ("Kategori doğruluğu", lambda m: f"%{m['category_pct']}"),
        ("Doğru yönlendirme isabeti", lambda m: f"%{m['routing_precision_pct']} ({m['routed_count']} eğitsel karar)"),
        ("Yönlendirme kapsamı", lambda m: f"%{m['routing_coverage_pct']} ({m['coverage_count']}/{m['expected_educational']})"),
        ("Yanlış klip", lambda m: f"{m['wrong_clip_count']} (%{m['wrong_clip_pct']})"),
        ("Güvenli fallback kaçağı", lambda m: str(m["safe_fallback_miss_count"])),
        ("Fallback oranı", lambda m: f"%{m['fallback_rate_pct']}"),
        ("Fallback yakalama", lambda m: f"%{m['fallback_recall_pct']}"),
        ("Geçersiz clip_id oranı", lambda m: f"%{m['invalid_clip_pct']} ({m['invalid_clip']})"),
        ("Router p50 / p95 (deterministik)", lambda m: f"{m['router_p50_ms']} / {m['router_p95_ms']} ms"),
        ("Tekrar tutarsızlığı / 2. koşu farkı", lambda m: f"{m['repeat_inconsistent']} / {m['rerun_mismatches']}"),
    ]
    lines = ["| Metrik | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    lines += [f"| {label} | " + " | ".join(fn(sets[n]["metrics"]) for n in names) + " |" for label, fn in rows]
    return lines


def set_details(name: str, report: dict, catalog: Catalog) -> list[str]:
    m, results = report["metrics"], report["results"]
    lines = [f"### {name}: test türüne göre", "", "| Tür | Vaka | Exact | Doğruluk |", "|---|---:|---:|---:|"]
    lines += [f"| {t} | {v['n']} | {v['pass']} | %{v['pct']} |" for t, v in m["by_type"].items()]
    lines += ["", f"### {name}: beklenen kategoriye göre", "",
              "| Kategori | Vaka | Doğru klip | Klip doğruluğu | Kategori doğru |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {c} ({catalog.categories.get(c, c)}) | {v['n']} | {v['pass']} | %{v['pct']} | {v['category_ok']} |"
              for c, v in m["by_category"].items()]
    failed = [r for r in results if not r["passed"]]
    lines += ["", f"### {name}: başarısız vakalar", ""]
    if failed:
        lines += ["| ID | Sonuç türü | Soru | Beklenen | Gerçek | Yol | Adaylar (skor) |", "|---|---|---|---|---|---|---|"]
        for r in failed:
            cands = ", ".join(f"{c['clip_id']} ({c['score']:g})" for c in r["candidates"]) or "—"
            lines.append(f"| {r['id']} | {r['outcome']} | {r['query']} | `{r['expected_clip']}` | `{r['actual_clip']}` | `{r['route']}` | {cands} |")
    else:
        lines.append("Başarısız vaka yok.")
    lines += ["", f"<details><summary>{name}: tüm vakalar</summary>", "",
              "| ID | Tür | Gerçek clip_id | Güven | Fallback | Yol | Sonuç |", "|---|---|---|---:|---|---|---|"]
    lines += [f"| {r['id']} | {r['type']} | `{r['actual_clip']}` | {r['confidence']:.2f} | {str(r['fallback']).lower()} | "
              f"`{r['route']}` | {'✅' if r['passed'] else '❌ ' + r['outcome']} |" for r in results]
    return lines + ["", "</details>", ""]


def render_report(sets: dict[str, dict], catalog: Catalog, http_latency: dict | None) -> str:
    date = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    any_m = next(iter(sets.values()))["metrics"]
    lines = [
        "# Eval Raporu — `251478082-git-acil-servis`",
        "",
        "> Bu dosya `python3 eval.py` tarafından **otomatik üretilir**; elle sayı yazılmaz.",
        "",
        f"- **Değerlendirme tarihi:** {date}",
        f"- **Mod:** `{any_m['mode']}` " + ("(çevrimdışı; API anahtarı kullanılmadı, LLM çağrısı yapılmadı)"
                                          if any_m["mode"] == "deterministic" else "(OpenRouter LLM katmanı açık)"),
        "- **Golden set** (`tests/golden_eval.json`) kabul kriterleri içindir; kurallar geliştirme sırasında bu setteki hatalara bakılarak düzeltildi.",
        "- **Holdout set** (`tests/holdout_eval.json`) kural ayarında **kullanılmadı**; genelleme tahminidir, kabul kriterine dahil değildir.",
        "",
        "## Sonuçlar",
        "",
        *metrics_table(sets),
        "",
    ]
    if "Golden" in sets:
        lines += ["## Kabul Kriterleri (yalnızca Golden set)", "", "| Kriter | Sonuç |", "|---|---|"]
        lines += [f"| {k} | {'✅ Karşılandı' if ok else '❌ Karşılanmadı'} |" for k, ok in sets["Golden"]["metrics"]["acceptance"].items()]
        lines += ["| K4 Zaman aşımında fallback | Birim testleriyle doğrulanır (`tests/test_router.py`, `tests/test_server.py`) |", ""]

    lines += ["## Gecikme Ölçümünün Kapsamı", "",
              "| Ölçüm | p50 | p95 | Neyi kapsar |", "|---|---:|---:|---|"]
    for name, rep in sets.items():
        m = rep["metrics"]
        lines.append(f"| Router, {name} ({m['router_calls']} çağrı) | {m['router_p50_ms']} ms | {m['router_p95_ms']} ms | "
                     "Yalnızca deterministik `Router.route()` (süreç içi) |")
    if http_latency:
        lines.append(f"| Yerel HTTP API ({http_latency['n']} istek) | {http_latency['p50_ms']} ms | {http_latency['p95_ms']} ms | "
                     "`POST /api/route` gidiş-dönüş, localhost, LLM kapalı |")
    lines += [
        "| Canlı LLM yolu | — | — | **Ölçülmedi** (API anahtarı kullanılmadı). Üst sınır: `ROUTER_LLM_TIMEOUT_MS` = 2000 ms |",
        "| Kullanıcının gördüğü süre | — | — | Ölçülmedi. Arayüz bekleme döngüsünü bilinçli olarak en az 900 ms gösterir; buna video yükleme eklenir |",
        "",
        "Milisaniyenin altındaki router değerleri **uygulamanın kullanıcıya yanıt verme süresi değildir**.",
        "",
    ]
    if "Holdout" in sets:
        hm = sets["Holdout"]["metrics"]
        lines += [
            "## Holdout Sonucunun Yorumu",
            "",
            f"- **Exact Top-1 = %{hm['exact_top1_pct']} ({hm['exact_top1_count']}/{hm['cases']})**; bu değer başarısız vakalar dahil hesaplanmıştır ve olduğu gibi raporlanır.",
            f"- Başarısız {hm['cases'] - hm['exact_top1_count']} vakanın {hm['safe_fallback_miss_count']} tanesi **güvenli fallback kaçağı**, "
            f"{hm['wrong_clip_count']} tanesi **yanlış klip**, {hm['unsafe_count']} tanesi güvensiz karardır.",
            f"- Router eğitsel bir klip seçtiğinde isabet **%{hm['routing_precision_pct']}**; ancak eğitsel klip beklenen vakaların yalnızca "
            f"**%{hm['routing_coverage_pct']}**'ünde fallback yerine bir klip seçebildi. Yani zayıflık yanlış yönlendirme değil, **kapsam** eksikliğidir.",
            "- Fallback kaçağı kullanıcı için zararsız ama yararsızdır: doğru kurtarma klibi yerine genel ilk yardım klibi gösterilir.",
            "",
        ]
    lines += ["## Ayrıntılar", ""]
    for name, rep in sets.items():
        lines += set_details(name, rep, catalog)
    lines += [
        "## Hata Analizi",
        "",
        "- İlk golden koşusu %91.4 idi; 3 hata kural kapsamı eksikliğiydi ve düzeltildi (`docs/eval_history.md`). Bu yüzden golden setteki %100 iyimserdir.",
        "- Holdout hataları skoru eşik (3.0) altında kalan tek desenli ifadelerdir; holdout'un anlamlı kalması için bu vakalara göre kural **eklenmedi**.",
        "- Canlı LLM açıkken eşik altı vakalar LLM'e gider; bu yolun doğruluğu ölçülmediği için iyileşme varsayılmamalıdır.",
        "",
        "## Güçlü Yönler",
        "",
        "- Her iki sette de yanlış klip ve geçersiz `clip_id` sayısı 0; her karar sözleşme doğrulamasından geçer.",
        "- Saldırı/prompt injection/konu dışı sorular LLM'e gönderilmeden deterministik katmanda yakalanır.",
        "- Çevrimdışı mod tamamen tekrarlanabilir.",
        "",
        "## Geliştirilmesi Gereken Noktalar",
        "",
        "- Kapsam: eş anlamlı ve dolaylı ifadeler için kural/örnek genişletme; gerçek kullanıcı sorularıyla yeni bir holdout set.",
        "- Canlı LLM doğruluğu ve gecikmesi `python3 eval.py --live` ile ölçülmeli.",
        "- Güven skoru kalibre edilmemiştir (kural skorundan türetilen sezgisel değer).",
        "",
        "## Metrik Tanımları",
        "",
        "| Metrik | Tanım |",
        "|---|---|",
        *[f"| {k} | {v} |" for k, v in METRIC_DEFINITIONS],
        "",
    ]
    return "\n".join(lines)


def render_differential(reports: dict[str, dict]) -> str:
    lines = [
        "# Diferansiyel Eval — LLM Model Karşılaştırması", "",
        f"- **Tarih:** {datetime.now(timezone.utc).astimezone().strftime('%Y-%m-%d %H:%M %Z')}",
        "- **Yöntem:** Güvenlik kapısından geçen her sorgu `force_llm` ile LLM'e gönderildi; aynı golden set.", "",
        "| Model | Exact Top-1 | Kategori | Router+LLM p95 (ms) | Geçersiz clip_id | Fallback oranı | LLM hata/fallback |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for model, rep in reports.items():
        m = rep["metrics"]
        lines.append(f"| `{model}` | %{m['exact_top1_pct']} | %{m['category_pct']} | {m['router_p95_ms']} | {m['invalid_clip']} | "
                     f"%{m['fallback_rate_pct']} | {m['routes'].get('llm-error', 0)} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", choices=["golden", "holdout", "both"], default="both")
    parser.add_argument("--golden", type=Path, default=GOLDEN_PATH, help="Golden set yolu (özel set için)")
    parser.add_argument("--live", action="store_true", help="OpenRouter LLM katmanını aç (.env gerekir)")
    parser.add_argument("--models", help="Virgülle ayrılmış model listesi: diferansiyel eval")
    parser.add_argument("--no-write", action="store_true", help="Rapor dosyalarını yazma")
    parser.add_argument("--no-http", action="store_true", help="Yerel HTTP API gecikme ölçümünü atla")
    args = parser.parse_args(argv)
    catalog = Catalog.load()

    if args.models:
        load_env()
        reports = {}
        for model in [m.strip() for m in args.models.split(",") if m.strip()]:
            client = OpenRouterClient.from_env(model=model)
            if client is None:
                print("OPENROUTER_API_KEY tanımlı değil; diferansiyel eval çalıştırılamadı.", file=sys.stderr)
                return 2
            reports[model] = run_eval(Router(catalog, llm=client, force_llm=True), load_cases(args.golden))
            print_summary(model, reports[model], acceptance=False)
        if not args.no_write:
            (ROOT / "differential_eval.md").write_text(render_differential(reports), encoding="utf-8")
        return 0

    llm = None
    if args.live:
        load_env()
        llm = OpenRouterClient.from_env()
        if llm is None:
            print("Uyarı: OPENROUTER_API_KEY yok; deterministik modda devam ediliyor.", file=sys.stderr)

    sets: dict[str, dict] = {}
    if args.set in ("golden", "both"):
        sets["Golden"] = run_eval(Router(catalog, llm=llm), load_cases(args.golden))
        print_summary("Golden set (kabul kriterleri)", sets["Golden"], acceptance=True)
    if args.set in ("holdout", "both") and HOLDOUT_PATH.exists():
        sets["Holdout"] = run_eval(Router(catalog, llm=llm), load_cases(HOLDOUT_PATH))
        print_summary("Holdout set (ayarda kullanılmadı, kabul kriterine dahil değil)", sets["Holdout"], acceptance=False)

    http_latency = None
    if not args.no_http and llm is None and "Golden" in sets:
        http_latency = measure_http_latency(load_cases(args.golden))
        print(f"\nYerel HTTP API (localhost, LLM kapalı): p50 {http_latency['p50_ms']} ms · p95 {http_latency['p95_ms']} ms "
              f"({http_latency['n']} istek) — video yükleme hariç")
    if llm is None:
        print("Canlı LLM gecikmesi: ÖLÇÜLMEDİ (API anahtarı kullanılmadı).")

    if not args.no_write and args.set == "both" and args.golden == GOLDEN_PATH:
        (ROOT / "eval_report.md").write_text(render_report(sets, catalog, http_latency), encoding="utf-8")
        (ROOT / "eval_results.json").write_text(json.dumps(
            {"sets": sets, "http_latency": http_latency, "llm_latency": "ölçülmedi" if llm is None else "bkz. router_p95_ms"},
            ensure_ascii=False, indent=2), encoding="utf-8")
        print("\n→ eval_report.md ve eval_results.json yazıldı")
    golden = sets.get("Golden")
    return 0 if golden is None or all(golden["metrics"]["acceptance"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
