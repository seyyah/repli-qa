# Temel İlk Yardım Rehberi (`repli-qa v2: Decision, not Generate`)

Kullanıcının doğal dildeki acil durum veya ilk yardım sorusunu alarak metin, ses veya karakter **üretmeden** yalnızca [`catalog.json`](catalog.json) içindeki doğrulanmış **24 gerçek YouTube ilk yardım kesiti** ve **1 güvenli fallback (`FALLBACK_01`)** arasından en uygun `clip_id` seçimini yapan karar motoru.

- **Canlı Yayın (Vercel):** https://repli-qa-ivory.vercel.app
- **Demo Videosu (75 sn):** [`demo.mp4`](demo.mp4)

## Kurulum ve Çalıştırma (3 Komut)

Python 3.10+ gerekir; haricî paket bağımlılığı yoktur.

```bash
cd odev/241478035-ilk-yardim-rehberi
python src/server.py
```

Tarayıcıda `http://localhost:8000` adresini açın. Altın set değerlendirmesi ve TDD birim testleri için:

```bash
python eval.py
```

*(İsteğe bağlı olarak belirsiz sorularda Structured Output LLM katmanını açmak için `.env.example` içindeki `GEMINI_API_KEY` veya `OPENROUTER_API_KEY` değişkenini ortamınıza tanımlayabilirsiniz; gerçek anahtarı asla repoya eklemeyin.)*

## Kataloğu Damıtma

Ödev 8'deki yapay zekâ/tarayıcı ses sentezi yaklaşımı yerine, Türk Kızılay İlk Yardım Birimi, CESE Akademi, TEİAŞ Akademi ve PERPA İlk Yardım Eğitimleri gibi doğrulanmış YouTube eğitim videolarından 24 temel ilk yardım konusu damıtılmıştır. Her video için en kritik müdahale adımlarını içeren **10–60 saniyelik** kesin `start_s`–`end_s` zaman aralıkları çıkarılmış, kısa bir özet transkript ve Türkçe/tıbbi etiketler (`tags`) ile [`catalog.json`](catalog.json) oluşturulmuştur; böylece arayüz `?start=X&end=Y` parametreleriyle doğrudan ilgili kesiti oynatır.

## Regresyon Testi Yöntemi

Geliştirme Sommerville 8.2 TDD disipliniyle yürütülmüştür:
1. Önce [`tests/test_router.py`](tests/test_router.py) ve 28 soruluk [`tests/golden_eval.json`](tests/golden_eval.json) (`13` normal, `6` sınır, `5` saldırı/alan dışı, `4` yazım hatalı/argo) yazılarak kırmızı (FAIL) commit atılmıştır.
2. Ardından test dosyalarına dokunulmadan [`src/router.py`](src/router.py), [`src/server.py`](src/server.py), [`api/`](api/route.py) ve [`index.html`](index.html) geliştirilerek tüm testler yeşile çevrilmiştir.
3. [`eval.py`](eval.py) her çalıştırmada "Sadece Anahtar Kelime" taban yönlendiricisi ile "2 Aşamalı Hibrit Karar Motoru"nu Top-1, gecikme ve maliyet açısından kıyaslayıp [`eval_report.md`](eval_report.md) dosyasını günceller.

## AI Ajan Beyanı

- **Kullanılan araçlar:** Bu dönüşümde kodlama ajanı `SPEC.md` sözleşmesini kurma, gerçek YouTube kaynaklarını arama/doğrulama, kırmızı TDD testlerini yazma ve karar motoru + Vercel API + arayüz refaktörünü uygulama süreçlerinde kullanıldı.
- **Yakalanan ve düzeltilen hatalar:**
  1. Ödev 8'deki tarayıcı `speechSynthesis` ses üretimi ve Git alanına ait sabit sözlük tamamen kaldırılarak "Decision, not Generate" kuralına göre `catalog.json` + YouTube `?start=X&end=Y` embed mimarisine geçildi.
  2. Ödev 8 klasörüyle (`241478035-git-acil-servisi`) karışmaması için yeni proje ayrı bir klasörde (`odev/241478035-ilk-yardim-rehberi/`) ve temiz `origin/main` dalında konumlandırıldı.
  3. Türkçe karakter içermeyen veya argo yazımlı sorularda (`"heimlik"`, `"burnum kaniyo"`, `"gunes carpmasi"`, `"sekeri dustu"`) yalnızca katı etiket eşleşmesinin başarısız olduğunu tespit edip Türkçe ASCII indirgeme ve ek kural katmanı (`EXTRA_RULES`) eklendi.
  4. Çevrimdışı eval sırasında LLM ağ çağrısı yapılmadan token/maliyet telemetrisinin bozulmaması için `decide()` çıktısı katı 6 alanlı sözleşmede tutularak telemetri `decide_with_metrics()` fonksiyonuna ayrıldı.
