# `jev-triage-router`

> **JEV System-1 Hibrit Triyaj Yönlendirici · Sesli Bekleme Döngüsü · 16 Özgün Klip · Eval-First Mimari**

Kullanıcının doğal dildeki acil teknik sorununu milisaniyeler içinde deterministik güvenlik ön-filtresi, Türkçe karakter normalizasyonlu System-1 skorlayıcı ve opsiyonel hafif LLM hakemi (OpenRouter: Qwen / Gemini Flash) ile analiz edip en doğru kısa kurtarma klibini seçen tam yığın (full-stack) web uygulaması ve değerlendirme (eval) altyapısıdır.

---

## Öne Çıkan Özellikler

- **JEV System-1 Hibrit Yönlendirici (`src/router.py`):** Düşük gecikmeli deterministik ön-katman + belirsiz sınır sorularında opsiyonel hafif LLM hakemliği + sıkı zaman aşımı (`LLM_TIMEOUT_SEC`) koruması.
- **Güvenlik ve Sıkı Katalog Kapısı (`src/security.py`, `src/catalog.py`):** Boş/aşırı uzun girdi, prompt injection, yıkıcı sistem komutları (`rm -rf` vb.) ve halüsinasyon `clip_id` yanıtları anında güvenli `FALLBACK_01` klibine yönlendirilir (`%0.0` geçersiz ID garantisi).
- **Etkileşimli Web Arayüzü & Bekleme Döngüsü (`index.html`):** Soru işlenirken sesli ve animasyonlu terminal EKG bekleme döngüsü (`WAIT_LOOP_01`) çalışır; yanıt geldiğinde kesintisiz biçimde kurtarma klibine, kurtarma komutlarına, transkripte ve "Neden seçildi?" şeffaflık paneline geçer.
- **Kalıcı SQLite Telemetri & Geri Bildirim (`src/storage.py`):** Tüm yönlendirmeler, gecikme metrikleri ve `👍/👎` kullanıcı geri bildirimleri yerel SQLite veritabanında (`data/triage.db`) saklanır.
- **Eval-First & Diferansiyel Kıyaslama (`src/eval.py`, `tests/golden_eval.json`):** 30 soruluk Altın Eval seti (`normal`, `boundary`, `adversarial`, `repeat`) üzerinde tek komutla Top-1 doğruluk, kategori doğruluğu, p95 gecikme ve hata analizi raporu (`eval_report.md`) üretir.

---

## Hızlı Başlangıç (3 Komut)

Projede harici Python paketi bağımlılığı yoktur (Python 3.11+ standart kütüphanesi yeterlidir).

```bash
cp .env.example .env
python src/seed.py && python src/eval.py
python src/server.py
```

Ardından tarayıcıda **`http://127.0.0.1:8080`** adresini açın.  
*(OpenRouter anahtarı olmadan tamamen deterministik System-1 offline modda çalışır; `.env` dosyasına `OPENROUTER_API_KEY` eklendiğinde belirsiz sınır sorularında hibrit LLM hakemi otomatik devreye girer.)*

### Testler ve Eval Komutları

```bash
# Birim ve entegrasyon testleri (11 test)
python -m unittest discover -s tests -v

# 30 soruluk Altın Eval ve Diferansiyel Kıyaslama (eval_report.md günceller)
python src/eval.py

# Canlı OpenRouter modelleriyle (Qwen vs Gemini Flash) diferansiyel eval
python src/eval.py --differential-llm
```

---

## Proje Yapısı

```text
jev-triage-router/
├── clips/
│   ├── catalog.json          # 14 kurtarma + 1 bekleme + 1 fallback klibi
│   ├── generate_clips.py     # .wav, .txt ve .svg medya üreteci
│   └── media/                # Üretilmiş 48 medya varlığı
├── data/                     # Yerel SQLite çalışma dizini (git dışı)
├── demo/                     # H.264 + AAC tanıtım videosu
├── scripts/
│   └── prepare_demo.ps1      # Tek komutluk demo sıfırlama ve doğrulama scripti
├── src/
│   ├── catalog.py            # Katalog yükleyici ve sıkı clip_id sözleşme kapısı
│   ├── config.py             # .env ve ortam değişkeni doğrulayıcı
│   ├── eval.py               # Altın set eval koşucusu ve rapor üreteci
│   ├── llm_client.py         # Timeout korumalı OpenRouter LLM istemcisi
│   ├── router.py             # JEV System-1 hibrit yönlendirici + baseline
│   ├── security.py           # Türkçe normalizasyon ve güvenlik ön-filtresi
│   ├── seed.py               # Demo veritabanı sıfırlama/seed scripti
│   ├── server.py             # ThreadingHTTPServer (REST API + statik arayüz)
│   └── storage.py            # Thread-safe SQLite deposu
├── tests/
│   ├── golden_eval.json      # 30 soruluk altın değerlendirme veri seti
│   └── test_router.py        # Birim ve uçtan uca API testleri
├── .env.example
├── .gitignore
├── DEMO_VIDEO_GUIDE.md
├── eval_report.md
├── index.html
├── README.md
└── SPEC.md
```

---

## Eval Özeti

Son ölçülen sonuçlar ([`eval_report.md`](eval_report.md)):

| Yönlendirici | Top-1 Doğruluk | Kategori Doğruluğu | Geçersiz `clip_id` | p95 Gecikme |
|---|---:|---:|---:|---:|
| **JEV System-1 Hybrid (Offline)** | **%90.0 (27/30)** | **%90.0 (27/30)** | **%0.0** | **1.25 ms** |
| Pure Keyword Baseline v1 | %70.0 (21/30) | %73.3 (22/30) | %0.0 | 0.01 ms |

---

## Tanıtım Videosu

- **Hazır Video Dosyası:** [`demo/jev-triage-router-demo.mp4`](demo/jev-triage-router-demo.mp4) (H.264 video + AAC ses, `1280×720`, ~65 sn)
- **Çekim Senaryosu & Doğrulama Rehberi:** [`DEMO_VIDEO_GUIDE.md`](DEMO_VIDEO_GUIDE.md)
