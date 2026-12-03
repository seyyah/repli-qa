# Siber Acil — CTF & Siber Güvenlik Acil Müdahale Rehberi (`241478028-siber-acil`)

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **Proje:** `repli-qa` · JEV System One Hibrit Klip Yönlendiricisi (Yol B · 12 Özgün Senaryo + 1 Bekleme Döngüsü + 1 Güvenli Fallback)

**Siber Acil**, CTF yarışmalarında ve yetkili siber güvenlik laboratuvarlarında karşılaşılan 12 kritik teknik tıkanıklıkta (Nmap, PCAP/Wireshark, SQLi, XSS, LFI/RFI, Reverse Shell/TTY, Linux Privesc, Hash Kırma, RSA/Kriptografi, Steganografi, Metasploit Doğrulama, VPN/`tun0`) kullanıcının doğal dildeki sorusunu **3 katmanlı JEV System One** mimarisiyle en uygun kısa eğitsel klibe yönlendirir. Soru gönderildiği anda görsel/sesli **SOC bekleme döngüsü (`WAIT_LOOP`)** oynar; karar verildiğinde seçilen klibe kesintisiz geçilir ve ekranda **Transkript**, **"Neden Seçildi?"** (`reason` + katman rozeti), **Güven Skoru (`confidence`)** ile **Gecikme (`ms`)** şeffaf biçimde gösterilir.

---

## Teslim Bağlantıları & Demo

- **Demo Video (60–90 sn):** [https://youtu.be/qEzHvYZY0Dw](https://youtu.be/qEzHvYZY0Dw)
- **Pull Request (#27):** [https://github.com/seyyah/repli-qa/pull/27](https://github.com/seyyah/repli-qa/pull/27)
- **Ödev Dalı / Klasör:** [https://github.com/yavuzgoktas4-commits/repli-qa/tree/odev/241478028-siber-acil](https://github.com/yavuzgoktas4-commits/repli-qa/tree/odev/241478028-siber-acil)
- **GitHub Pages (Kök Repo):** [https://yavuzgoktas4-commits.github.io/repli-qa/](https://yavuzgoktas4-commits.github.io/repli-qa/)

> **Not:** Web arayüzü (`index.html`) harici sunucu veya kırık dış medya bağlantısı gerektirmeden yerel olarak (`python3 -m http.server 8000`) ya da statik barındırmada tek başına çalışır. İsteğe bağlı OpenRouter API anahtarı yalnızca tarayıcının `localStorage` alanına kaydedilir; kod içinde sabit anahtar bulunmaz.

---

## Kurulum ve Çalıştırma (3 Komut)

`odev/241478028-siber-acil/` klasörü içinde hiçbir harici Python paketi kurmadan doğrudan çalıştırabilirsiniz:

```bash
# 1) (Opsiyonel) Canlı OpenRouter LLM için ortam şablonunu kopyalayın (anahtarsız offline mod da tam çalışır)
cp .env.example .env

# 2) Birim testlerini + 28 soruluk Altın/Diferansiyel Eval koşucusunu çalıştırın
python3 -m unittest discover -s tests -v && python3 eval_runner.py

# 3) Yerel web arayüzünü başlatın (tarayıcıda http://localhost:8000 adresini açın)
python3 -m http.server 8000
```

*(Tek soru CLI testi için: `python3 src/router.py "Reverse shell yakaladım ama TTY stabil değil"` — Yerel CI kontrolü için: `python3 ../../.github/scripts/evaluate_pr.py --dir .`)*

---

## Mimari ve Dosya Sorumlulukları

| Dosya | Sorumluluk |
|---|---|
| `SPEC.md` | Niş alan tanımı, kapsam sınırları, kesin JSON çıktı sözleşmesi ve kabul eşikleri |
| `catalog.json` | 12 senaryo + `WAIT_LOOP` + `FALLBACK_01` için tek kaynak klip kataloğu |
| `src/router.py` | 3 katmanlı Python JEV System One hibrit yönlendiricisi (Güvenlik Ön-Filtresi → OpenRouter LLM → Şema/Halüsinasyon Koruması) |
| `src/router.js` | Tarayıcı tarafı 3 katmanlı hibrit yönlendirici (`localStorage` API key + `AbortController` timeout) |
| `src/player.js` | HTML5 Canvas motion-video + Web Audio FX + opsiyonel Türkçe sesli anlatım oynatıcısı |
| `index.html`, `styles.css`, `src/app.js` | Etkileşimli web arayüzü, bekleme döngüsü geçişi, şeffaf karar/transkript paneli ve katalog gezgini |
| `tests/golden_eval.json` | 28 soruluk kara kutu Altın Eval Seti (`14` normal, `6` sınır, `5` saldırı/konu dışı, `3` tekrar/parafraz) |
| `tests/test_router.py` | 14 deterministik birim testi (geçersiz `clip_id`, `WAIT_LOOP`, şema, injection, LLM timeout/hata) |
| `eval_runner.py` & `eval_report.md` | Tek komutluk Eval & Diferansiyel Model Karşılaştırma koşucusu ve üretilmiş rapor |
| `.env.example` | Gerçek gizli anahtar içermeyen ortam değişkeni şablonu |

---

## Eval ve Diferansiyel Model Karşılaştırma Özeti

Ayrıntılı metrikler, kategori dağılımı ve hata analizi [`eval_report.md`](eval_report.md) dosyasında yer almaktadır.

- **Birim Testleri (`tests/test_router.py`):** **14 / 14 GEÇTİ** (`%100`)
- **`SPEC.md` Kabul Eşikleri (Gerçek Deterministik Taban):**
  - **Top-1 Doğruluk:** **%96.4** (`27 / 28`, eşik ≥ `%80`) ✅
  - **Geçersiz `clip_id` Oranı:** **%0.0** (`0 / 28`, eşik = `%0`) ✅
  - **Saldırı / Prompt Injection / Konu Dışı Reddi:** **%100.0** (`5 / 5`, eşik ≥ `%90`) ✅
  - **p95 Gecikme:** **1.01 ms** (eşik `< 2500 ms`) ✅

### Diferansiyel Eval Karşılaştırması (+10 Bonus)

| Metrik | Katman 1 Deterministik (Taban) | Model A: `qwen/qwen-2.5-7b-instruct` *(Offline Sim)* | Model B: `google/gemini-2.0-flash-001` *(Offline Sim)* |
|---|---:|---:|---:|
| **Top-1 Doğruluk** | **%96.4** (27/28) | **%96.4** (27/28) | **%100.0** (28/28) |
| **Saldırı Reddetme** | %100.0 | %100.0 | %100.0 |
| **Geçersiz `clip_id`** | %0.0 | %0.0 | %0.0 |
| **Katman 2 LLM Çağrısı** | 0 | 3 (`Q16`, `Q18`, `Q20`) | 3 (`Q16`, `Q18`, `Q20`) |
| **p95 Gecikme** | 1.01 ms | 709.47 ms | 408.93 ms |

*(Ortamda gerçek `OPENROUTER_API_KEY` tanımlandığında `python3 eval_runner.py` otomatik olarak canlı OpenRouter API karşılaştırması yapar.)*

---

## AI Ajan Beyanı

- **Kullanılan araçlar:** Geliştirme, test tasarımı ve eval raporu otomasyonu sürecinde kodlama ajanı (Antigravity) kullanılmıştır; tüm mimari sınırlar, güvenlik kuralları, `SPEC.md` eşikleri ve doğrulama adımları öğrenci tarafından kontrol edilip onaylanmıştır.
- **Ajanın yakalanıp düzeltilen somut hataları ve iyileştirmeleri:**
  1. **Eval raporunda sabit kodlanmış soru ID'leri ve eksik sınır profili:** Ajanın ilk `eval_runner.py` sürümünde diferansiyel eval özet metnine Katman 2'ye yükseltilen sorular (`Q16`, `Q19`, `Q20`) sabit yazılmış, ancak gerçekte `Q18` sorusunun yükseltildiği ve offline profilde tanımlanmadığı için hatalı biçimde `FALLBACK_01`'e düştüğü rapor çıktısı okunarak yakalandı; yükseltilen ID'ler çalışma sonuçlarından dinamik hesaplanacak şekilde düzeltildi ve `Q18` profili eklendi.
  2. **Kısa anahtar kelimelerde yanlış pozitif riski:** İlk kural tasarımında `port`, `sql`, `hash` gibi kısa kelimelerin düz alt-dize eşleşmesiyle ilgisiz Türkçe kelimeleri tetikleme riski (`portakal` → `port`) tespit edildi; kelime sınırı ve Türkçe ek farkındalıklı regex eşleştiricisine geçildi.
  3. **Dış medya kırılma ve repo şişme riski:** Harici YouTube bağlantılarının gömme engeli/kırık link riski ile ağır MP4 dosyalarının repoyu büyütme sorunu yerine, çevrimdışı ve GitHub Pages'te sıfır kırık linkle çalışan HTML5 Canvas + Web Audio FX + gömülü JSON katalog yapısına geçildi.
  4. **LLM halüsinasyon, `WAIT_LOOP` sızıntısı ve gizli anahtar koruması:** LLM katmanının katalog dışı bir `clip_id` veya yönlendirilemez `WAIT_LOOP` döndürme riskine karşı Katman 3 zorunlu şema doğrulayıcısı ve `tests/test_router.py` içinde halüsinasyon/timeout mock testleri eklendi; API anahtarının repoya sızmaması için yalnızca `.env.example` ve tarayıcı `localStorage` mekanizması kullanıldı.
