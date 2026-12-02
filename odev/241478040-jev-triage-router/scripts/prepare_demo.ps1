# jev-triage-router — Demo Hazırlık Scripti (Windows PowerShell)
# Kullanım: powershell -ExecutionPolicy Bypass -File scripts/prepare_demo.ps1

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $PSScriptRoot
Push-Location $ProjectDir

try {
    Clear-Host
    Write-Host "=== jev-triage-router Demo Hazırlığı ===" -ForegroundColor Cyan

    Write-Host "`n[1/4] Klip ses/metin/poster varlıkları doğrulanıyor..." -ForegroundColor Yellow
    python clips/generate_clips.py

    Write-Host "`n[2/4] Demo SQLite veritabanı sıfırlanıp örnek veriler yükleniyor..." -ForegroundColor Yellow
    python src/seed.py

    Write-Host "`n[3/4] Birim ve entegrasyon testleri çalıştırılıyor..." -ForegroundColor Yellow
    python -m unittest discover -s tests -v

    Write-Host "`n[4/4] 30 soruluk Altın Eval çalıştırılıyor..." -ForegroundColor Yellow
    python src/eval.py

    Write-Host "`n[HAZIR] Sunucuyu başlatmak için şu komutu çalıştırın:" -ForegroundColor Green
    Write-Host "  python src/server.py" -ForegroundColor White
    Write-Host "Tarayıcıda açın: http://127.0.0.1:8080" -ForegroundColor Cyan
}
finally {
    Pop-Location
}
