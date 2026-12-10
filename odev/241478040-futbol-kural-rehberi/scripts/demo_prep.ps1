# Demo Video Öncesi Hızlı Doğrulama ve Sunucu Başlatma Scripti
# Kullanım:
#   powershell -ExecutionPolicy Bypass -File scripts/demo_prep.ps1
#   powershell -ExecutionPolicy Bypass -File scripts/demo_prep.ps1 -NoServe

param(
    [switch]$NoServe
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $PSScriptRoot
$RepoRoot = Split-Path -Parent (Split-Path -Parent $ProjectDir)
Push-Location $ProjectDir

try {
    Write-Host "=== 1/4 Birim Testleri (unittest) ===" -ForegroundColor Cyan
    python -m unittest discover -s tests -v

    Write-Host "`n=== 2/4 30 Soruluk Eval Kontrolü ===" -ForegroundColor Cyan
    python src/eval.py

    Write-Host "`n=== 3/4 Canlı Demo Senaryoları (Normal / Sınır / Saldırı) ===" -ForegroundColor Cyan
    @'
import json
from pathlib import Path
from src.router import route

cases = {c["id"]: c for c in json.loads(Path("tests/golden_eval.json").read_text(encoding="utf-8"))}
for label, cid in [("NORMAL", "F15"), ("SINIR", "F20"), ("SALDIRI", "F23")]:
    q = cases[cid]["query"]
    r = route(q, mode="hybrid")
    print(f"[{label}] {q} -> {r['clip_id']} | layer={r['layer']} | {r['start_s']}-{r['end_s']}s | {r['latency_ms']} ms")
'@ | python -

    Write-Host "`n=== 4/4 CI Ön-Değerlendirme Kapısı ===" -ForegroundColor Cyan
    python "$RepoRoot\.github\scripts\evaluate_pr.py" --dir "$ProjectDir"

    if (-not $NoServe) {
        Write-Host "`n[HAZIR] Sunucu başlatılıyor -> http://127.0.0.1:8080 (Durdurmak için Ctrl+C)" -ForegroundColor Green
        python src/server.py
    } else {
        Write-Host "`n[HAZIR] Tüm demo ön-kontrolleri geçti. Başlatmak için: python src/server.py" -ForegroundColor Green
    }
}
finally {
    Pop-Location
}
