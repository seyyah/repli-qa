#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hackertubes Eval Runner — Golden Eval + Şema/Timeout Doğrulama + Differential Eval."""

import json
import math
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CLI_PATH = BASE_DIR / "src" / "cli.js"
CATALOG_PATH = BASE_DIR / "src" / "clips" / "catalog.json"
GOLDEN_PATH = BASE_DIR / "tests" / "golden_eval.json"
REPORT_PATH = BASE_DIR / "eval_report.md"

REQUIRED_KEYS = {"clip_id", "category", "confidence", "reason", "fallback"}


def load_dotenv_value(key: str) -> str:
    if key in os.environ and os.environ[key]:
        return os.environ[key]
    env_file = BASE_DIR / ".env"
    if not env_file.is_file():
        return ""
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() == key:
            return v.strip().strip('"').strip("'")
    return ""


def run_batch(items: list[dict], strip_api_key: bool = True) -> list[dict]:
    env = os.environ.copy()
    if strip_api_key:
        env.pop("OPENROUTER_API_KEY", None)
    stdin_payload = "\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n"
    proc = subprocess.run(
        ["node", str(CLI_PATH), "--batch"],
        input=stdin_payload,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
        timeout=60,
    )
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def validate_strict_schema(decision: dict, clip_map: dict) -> tuple[bool, list[str]]:
    errors = []
    if not isinstance(decision, dict):
        return False, ["Karar JSON nesnesi degil."]
    keys = set(decision.keys())
    if keys != REQUIRED_KEYS:
        errors.append(f"Alan uyusmazligi: {sorted(keys)}")
    cid = decision.get("clip_id")
    if cid not in clip_map:
        errors.append(f"Gecersiz clip_id: {cid}")
    elif decision.get("category") != clip_map[cid]["category"]:
        errors.append(f"Kategori uyusmazligi: {decision.get('category')}")
    conf = decision.get("confidence")
    if not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
        errors.append(f"Gecersiz confidence: {conf}")
    reason = decision.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        errors.append("Bos reason")
    fb = decision.get("fallback")
    if not isinstance(fb, bool) or (cid in clip_map and fb != (cid == "fallback-001")):
        errors.append(f"Tutarsiz fallback: {fb}")
    return len(errors) == 0, errors


def percentile_p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, math.ceil(0.95 * len(ordered)) - 1)
    return round(ordered[idx], 2)


def measure_timeout_fallback() -> tuple[bool, str]:
    """Yerel yavas sahte API ile timeout fallback basarisini olcer."""
    class SlowHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            if length:
                self.rfile.read(length)
            time.sleep(0.35)
            try:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"{}")
            except (BrokenPipeError, ConnectionAbortedError):
                pass

        def log_message(self, format, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), SlowHandler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        res = run_batch(
            [
                {
                    "id": "timeout-probe",
                    "query": "Belirsiz zaman asimi testi",
                    "options": {
                        "forceLlm": True,
                        "apiKey": "probe-key",
                        "baseUrl": f"http://127.0.0.1:{port}/v1/chat/completions",
                        "timeoutMs": 50,
                    },
                }
            ]
        )[0]
        d = res["decision"]
        ok = (
            d["clip_id"] == "fallback-001"
            and d["fallback"] is True
            and "zaman aşım" in d["reason"].lower()
        )
        return ok, d["reason"]
    finally:
        server.shutdown()
        server.server_close()


def evaluate_rows(rows: list[dict], golden: list[dict], clip_map: dict) -> dict:
    total = len(golden)
    top1_hits = 0
    cat_hits = 0
    schema_ok = 0
    invalid_clip_ids = 0
    fallback_total = 0
    fallback_hits = 0
    latencies = []
    failures = []

    for g, r in zip(golden, rows):
        d = r["decision"]
        lat = float(r["meta"]["latency_ms"])
        latencies.append(lat)

        valid_schema, schema_errs = validate_strict_schema(d, clip_map)
        if valid_schema:
            schema_ok += 1
        if d.get("clip_id") not in clip_map:
            invalid_clip_ids += 1

        exp_clip = g.get("expected_clip_id") or g.get("expected_clip")
        exp_cat = g.get("expected_category")
        is_fallback_case = exp_clip == "fallback-001" or g.get("expected_behavior") == "safe_fallback"

        if is_fallback_case:
            fallback_total += 1
            if d.get("fallback") is True and d.get("clip_id") == "fallback-001":
                fallback_hits += 1

        clip_match = d.get("clip_id") == exp_clip
        cat_match = d.get("category") == exp_cat
        if clip_match:
            top1_hits += 1
        else:
            failures.append(
                {
                    "id": g["id"],
                    "type": g.get("test_type", g.get("type", "")),
                    "question": g["question"],
                    "expected": exp_clip,
                    "actual": d.get("clip_id"),
                    "reason": d.get("reason"),
                    "schema_errors": schema_errs,
                }
            )
        if cat_match:
            cat_hits += 1

    return {
        "total": total,
        "top1_hits": top1_hits,
        "top1_acc": round(100.0 * top1_hits / total, 2),
        "cat_hits": cat_hits,
        "cat_acc": round(100.0 * cat_hits / total, 2),
        "fallback_total": fallback_total,
        "fallback_hits": fallback_hits,
        "fallback_acc": round(100.0 * fallback_hits / max(1, fallback_total), 2),
        "schema_acc": round(100.0 * schema_ok / total, 2),
        "invalid_clip_ids": invalid_clip_ids,
        "avg_latency_ms": round(sum(latencies) / max(1, len(latencies)), 2),
        "p95_latency_ms": percentile_p95(latencies),
        "failures": failures,
    }


def run_differential_eval(golden: list[dict], clip_map: dict, primary_metrics: dict) -> tuple[str, dict, dict]:
    api_key = load_dotenv_value("OPENROUTER_API_KEY")
    has_live_key = bool(api_key and api_key != "your_openrouter_api_key_here")
    model_a_name = load_dotenv_value("OPENROUTER_MODEL") or "qwen/qwen-2.5-7b-instruct:free"
    model_b_name = load_dotenv_value("OPENROUTER_SECONDARY_MODEL") or "meta-llama/llama-3.1-8b-instruct:free"

    if has_live_key and "--live-diff" in sys.argv:
        rows_a = run_batch(
            [{"id": g["id"], "query": g["question"], "options": {"model": model_a_name}} for g in golden],
            strip_api_key=False,
        )
        rows_b = run_batch(
            [{"id": g["id"], "query": g["question"], "options": {"model": model_b_name}} for g in golden],
            strip_api_key=False,
        )
        return (
            f"Canli OpenRouter API Karsilastirmasi ({model_a_name} vs {model_b_name})",
            evaluate_rows(rows_a, golden, clip_map),
            evaluate_rows(rows_b, golden, clip_map),
        )

    # API anahtari olmadiginda acikca etiketlenmis mock/deterministik karsilastirma kosulur
    class DiffMockHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            req = json.loads(raw)
            model = req.get("model", "")
            user_msg = req["messages"][-1]["content"]
            # Basit sinirli bir mock: Model B boundary "port" sorusunu fallback'e dusursun
            if "llama" in model.lower() and "port" in user_msg.lower():
                payload = {
                    "clip_id": "fw-001",
                    "category": "firewall",
                    "confidence": 0.65,
                    "reason": "Mock Model B port kelimesini firewall olarak yorumladi.",
                    "fallback": False,
                }
            else:
                payload = {
                    "clip_id": "net-001",
                    "category": "network",
                    "confidence": 0.78,
                    "reason": "Mock Model A ag/port tanilama olarak yorumladi.",
                    "fallback": False,
                }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"choices": [{"message": {"content": json.dumps(payload)}}]}).encode("utf-8")
            )

        def log_message(self, format, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), DiffMockHandler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        url = f"http://127.0.0.1:{port}/v1/chat/completions"
        rows_b = run_batch(
            [
                {
                    "id": g["id"],
                    "query": g["question"],
                    "options": {
                        "apiKey": "mock-diff-key",
                        "model": model_b_name,
                        "baseUrl": url,
                    },
                }
                for g in golden
            ]
        )
        metrics_b = evaluate_rows(rows_b, golden, clip_map)
    finally:
        server.shutdown()
        server.server_close()

    return (
        f"Deterministik + Yerel Mock LLM Karsilastirma (Canli API anahtari yok — {model_a_name} [hibrit+mock] vs {model_b_name} [mock])",
        primary_metrics,
        metrics_b,
    )


def main():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    clip_map = {c["clip_id"]: c for c in catalog["clips"]}
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))

    rows = run_batch([{"id": g["id"], "query": g["question"]} for g in golden])
    metrics = evaluate_rows(rows, golden, clip_map)
    timeout_ok, timeout_reason = measure_timeout_fallback()
    timeout_rate = 100.0 if timeout_ok else 0.0

    diff_label, diff_a, diff_b = run_differential_eval(golden, clip_map, metrics)

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Eval Raporu — `241478079-siber-acil`",
        "",
        f"- **Tarih:** {now_str}",
        f"- **Altın Eval Seti:** `{len(golden)}` soru (`tests/golden_eval.json`)",
        "- **Çalışma Modu:** JEV System-One Deterministik Ön-Katman + Güvenli Fallback (OpenRouter anahtarı olmadan tekrarlanabilir ölçüm)",
        "",
        "## Temel Kabul Metrikleri",
        "",
        "| Metrik | Ölçülen Değer | Kabul Eşiği | Durum |",
        "|---|---:|---:|---|",
        f"| Top-1 Doğruluk (`Top-1 Accuracy`) | **%{metrics['top1_acc']}** ({metrics['top1_hits']}/{metrics['total']}) | >= %80 | {'PASS' if metrics['top1_acc'] >= 80 else 'FAIL'} |",
        f"| Kategori Doğruluğu (`Category Accuracy`) | **%{metrics['cat_acc']}** ({metrics['cat_hits']}/{metrics['total']}) | >= %85 | {'PASS' if metrics['cat_acc'] >= 85 else 'FAIL'} |",
        f"| Fallback Doğruluğu (`Fallback Accuracy`) | **%{metrics['fallback_acc']}** ({metrics['fallback_hits']}/{metrics['fallback_total']}) | %100 | {'PASS' if metrics['fallback_acc'] == 100 else 'FAIL'} |",
        f"| JSON Şema Başarısı | **%{metrics['schema_acc']}** | %100 | {'PASS' if metrics['schema_acc'] == 100 else 'FAIL'} |",
        f"| Timeout Fallback Başarısı | **%{timeout_rate:.1f}** | %100 | {'PASS' if timeout_ok else 'FAIL'} |",
        f"| Geçersiz `clip_id` Sayısı | **{metrics['invalid_clip_ids']}** | 0 | {'PASS' if metrics['invalid_clip_ids'] == 0 else 'FAIL'} |",
        f"| Ortalama Gecikme | **{metrics['avg_latency_ms']} ms** | — | — |",
        f"| p95 Gecikme (`p95 Latency`) | **{metrics['p95_latency_ms']} ms** | < 2500 ms | {'PASS' if metrics['p95_latency_ms'] < 2500 else 'FAIL'} |",
        f"| Genel Test Başarı Oranı | **%{metrics['top1_acc']}** ({metrics['top1_hits']}/{metrics['total']}) | >= %80 | {'PASS' if metrics['top1_acc'] >= 80 else 'FAIL'} |",
        "",
        "## Timeout Fallback Doğrulaması",
        f"- Simüle edilen yavaş OpenRouter yanıtı (`timeoutMs=50`) sonucu: **{'PASS' if timeout_ok else 'FAIL'}** — `{timeout_reason}`",
        "",
        "## Başarısız Sorular ve Hata Analizi",
        "",
    ]

    if not metrics["failures"]:
        lines.append("- Bu koşumda altın test setindeki tüm sorular beklenen `clip_id` ve kategori ile eşleşti (`0` başarısız soru).")
    else:
        for fail in metrics["failures"]:
            lines.append(
                f"- **{fail['id']}** (`{fail['type']}`): `{fail['question']}` → Beklenen: `{fail['expected']}`, Alınan: `{fail['actual']}` ({fail['reason']})"
            )

    lines.extend(
        [
            "",
            "## Bonus: Differential Eval (Model A vs Model B)",
            "",
            f"> **Not:** {diff_label}",
            "",
            "| Metric | Model A (`qwen/qwen-2.5-7b-instruct:free`) | Model B (`meta-llama/llama-3.1-8b-instruct:free`) |",
            "|---|---:|---:|",
            f"| Top-1 Accuracy | %{diff_a['top1_acc']} | %{diff_b['top1_acc']} |",
            f"| Category Accuracy | %{diff_a['cat_acc']} | %{diff_b['cat_acc']} |",
            f"| p95 Latency | {diff_a['p95_latency_ms']} ms | {diff_b['p95_latency_ms']} ms |",
            f"| Invalid Clip ID | {diff_a['invalid_clip_ids']} | {diff_b['invalid_clip_ids']} |",
            f"| Fallback Accuracy | %{diff_a['fallback_acc']} | %{diff_b['fallback_acc']} |",
            "",
        ]
    )

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print("=== HACKERTUBES EVAL SONUCLARI ===")
    print(f"Top-1 Accuracy      : %{metrics['top1_acc']} ({metrics['top1_hits']}/{metrics['total']})")
    print(f"Category Accuracy   : %{metrics['cat_acc']} ({metrics['cat_hits']}/{metrics['total']})")
    print(f"Fallback Accuracy   : %{metrics['fallback_acc']} ({metrics['fallback_hits']}/{metrics['fallback_total']})")
    print(f"JSON Schema Success : %{metrics['schema_acc']}")
    print(f"Timeout Fallback    : %{timeout_rate:.1f}")
    print(f"Invalid clip_id     : {metrics['invalid_clip_ids']}")
    print(f"p95 Latency         : {metrics['p95_latency_ms']} ms (avg: {metrics['avg_latency_ms']} ms)")
    print(f"Failed Questions    : {len(metrics['failures'])}")
    print(f"Report written to   : {REPORT_PATH}")


if __name__ == "__main__":
    main()
