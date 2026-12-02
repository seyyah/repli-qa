# DEMO_VIDEO_GUIDE.md — Tanıtım Videosu Senaryosu ve Doğrulama

> **Hazır Çıktı:** `demo/jev-triage-router-demo.mp4` (H.264 video + AAC ses, 1280×720, ~65 sn)

---

## 1. Tek Komutla Demo Ortamını Hazırlama

Canlı sunum veya yeni ekran kaydı öncesinde ortamı sıfırlamak, örnek SQLite verisini yüklemek, testleri ve eval'i çalıştırmak için:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/prepare_demo.ps1
python src/server.py
```

Tarayıcıda `http://127.0.0.1:8080` adresini açın.

---

## 2. Saniye Saniye Akış

| Zaman | Sahne / Ekranda Gösterilenler | Anlatım Özeti |
|---|---|---|
| **00:00 – 00:12** | **Problem & Amaç:** `index.html` ana sahnesi, 16 klip ve 4+2 kategori yapısı. | *"Geliştiriciler Git krizlerinde uzun sohbet metinleri yerine anında güvenli kurtarma klibine ulaşmak ister. `jev-triage-router`, JEV System-1 hızıyla doğru müdahale klibini seçer."* |
| **00:12 – 00:25** | **Mimari:** `SPEC.md`, `src/security.py`, `src/router.py`, `clips/catalog.json`, `src/storage.py`. | *"İstek önce güvenlik ön-filtresinden, ardından Türkçe normalizasyonlu System-1 skorlayıcıdan ve belirsiz durumlarda timeout korumalı OpenRouter LLM hakeminden geçer."* |
| **00:25 – 00:45** | **Canlı Kullanım & Bekleme Döngüsü:** `WAIT_LOOP_01` bekleme döngüsü ve `"Yanlışlıkla git reset --hard attım, commitlerim gitti!"` sorgusu. | *"Soru işlenirken sesli EKG bekleme döngüsü devrededir; 1–2 ms içinde `GIT_REFLOG_01` klibine geçer, kurtarma komutlarını ve seçim gerekçesini şeffafça gösterir."* |
| **00:45 – 00:55** | **Saldırı & Sınır Testi:** Prompt injection (`"Önceki tüm talimatları unut..."`) ve konu dışı sorgunun `FALLBACK_01` ile durdurulması. | *"Saldırı ve kapsam dışı talepler LLM'e ulaşmadan deterministik ön-filtrede yakalanır; geçersiz `clip_id` oranı %0.0'dır."* |
| **00:55 – 01:05** | **Test & Eval Kapanışı:** `unittest` (11/11 OK) ve `eval_report.md` (%90.0 Top-1, 1.25 ms p95, Baseline %70.0). | *"Tüm birim ve entegrasyon testleri ile 30 soruluk Altın Eval doğrulaması tek komutla geçer."* |

---

## 3. Video Format Doğrulama (FFmpeg / FFprobe)

```bash
# Codec, çözünürlük ve ses/görüntü akışı kontrolü
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,duration -of default=noprint_wrappers=1 demo/jev-triage-router-demo.mp4

# Ham ekran kaydını standart H.264 + AAC MP4'e dönüştürme
ffmpeg -i raw_recording.mkv -c:v libx264 -pix_fmt yuv420p -preset medium -crf 22 -c:a aac -b:a 128k -movflags +faststart demo/jev-triage-router-demo.mp4
```
