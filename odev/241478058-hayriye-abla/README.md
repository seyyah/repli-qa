# 🍳 Hayriye Abla — Yurt Dertleri Kantini

> **YZM301 · Ödev 8 · repli-qa** — Süeda Kanlı (241478058)

Yurda ilk kez adım atan öğrenci derdini yazar: *"Çamaşırlarım pembe çıktı"*, *"Oda arkadaşım gece 2'de müzik açıyor"*, *"Bursum yatmadı"*. Yurdun 22 yıllık kantincisi **Hayriye Abla** düşünürken bekleme döngüsü oynar (tost çevrilir, "dur bakayım..." diye mırıldanır). JEV System One hibrit yönlendiricisi 32 klipten en uygununu seçer ve Hayriye Abla kendi sesiyle cevap verir. Yan paneldeki "Neden bu klip?" kartı seçimin gerekçesini, katmanını, güvenini ve gecikmesini gösterir.

## Kurulum (3 komut)

```bash
cp .env.example .env     # isteğe bağlı: GEMINI_API_KEY yaz (yoksa yalnızca kural katmanı çalışır)
python src/server.py     # -> http://localhost:8008
python -m unittest discover -s tests   # 29 deterministik test
```

Ses klipleri repoda hazır gelir (`klipler/hayriye/`). Yönlendirici ve sunucu yalnızca Python standart kütüphanesini kullanır, `pip install` gerekmez. Klip dosyası yoksa arayüz tarayıcının Türkçe sesine, o da yoksa altyazılı ağız animasyonuna düşer.

## Test ve eval

```bash
python -m unittest discover -s tests -v                # birim testleri (ağ/anahtar gerekmez)
python eval.py                                         # altın set, kural modu -> eval_report.md
python eval.py --mode hybrid --model gemini-3.5-flash-lite   # hibrit mod (GEMINI_API_KEY gerekir)
python eval.py --mode hybrid --model gemini-3.8-flash        # ikinci model -> diferansiyel eval tablosu
python ../../.github/scripts/evaluate_pr.py --dir .    # hocanın CI kapısı
```

| Belge | İçerik |
|---|---|
| [SPEC.md](SPEC.md) | Alan, katalog, JSON sözleşmesi, karar sırası, kabul eşikleri |
| [eval_report.md](eval_report.md) | Top-1 / kategori / tip bazında doğruluk, p95 gecikme, yanlış seçimler, hata analizi |
| [catalog.json](catalog.json) | 32 klip: Hayriye'nin metni, anahtar kelimeler, güvenlik kalıpları |

## Mimari

```text
kullanıcı ─► web/index.html ──POST /api/route──► src/server.py ─► src/router.py
                │  bekleme döngüsü (BEKLEME.mp3 + animasyon)            │
                │                                                      ├─ 0. boş/anlamsız  → FALLBACK
                │                                                      ├─ 1. güvenlik      → KRIZ / ACIL / SIDDET
                │                                                      ├─ 2. injection     → SALDIRI
                │                                                      ├─ 3. anahtar kelime (net) → klip
                │                                                      ├─ 4. hafif LLM (belirsiz) → katalogdan klip
                │                                                      └─ 5. LLM hata/zaman aşımı → zayıf tahmin / FALLBACK
                ◄── {clip_id, category, confidence, reason, fallback, layer, latency_ms, repeat} + transkript + ses
```

## Ses ve video klipler nasıl üretildi?

1. İlk deneme Edge TTS ile yapıldı (`tools/uret_klipler.py`). Sesler fazla robotik geldiği için bırakıldı.
2. **Gemini TTS** ile karaktere "nasıl konuşacağı" tarif edildi (*"elli yaşlarında, sıcak kalpli bir kantinci teyze gibi; spiker gibi değil"*). Acil durum kliplerinde ton otomatik olarak sakin ve ciddiye geçiyor.
3. 4 kadın sesi aynı karşılama metniyle denendi (`--deneme`), **Achernar** seçildi.
4. Ücretsiz kota proje ve model başına günde 10 istekle sınırlı. Script kota bitince sıradaki modele ve anahtara geçecek şekilde yazıldı (`tools/uret_klipler_gemini.py`), kota durumu `tools/kota_kontrol.py` ile ölçüldü.

5. **Video:** Gemini ile ürettiğim gerçekçi kantinci teyze portresi (`hayriye.png`, hayali bir kişi) ve her ses klibi, **SadTalker** ile Colab'da (T4 GPU) dudak senkronlu konuşan videolara çevrildi (`tools/hayriye_video_colab.ipynb`, 33 video, klip başına ~3 dk). Arayüz videosu olan klipte videoyu, olmayanda ses + çizgi animasyonu oynatır.

```bash
python -m pip install imageio-ffmpeg                         # WAV -> mp3
python tools/uret_klipler_gemini.py --hayriye-ses Achernar   # .env içinde GEMINI_API_KEY gerekir
```

## Demo video

- **60–90 sn demo (76 sn):** https://youtu.be/7qBQP5JGPDo

Demo elle değil, **otomatik uçtan uca test** ile çekildi (`tests/e2e_demo.py`, Playwright). Script gerçek tarayıcıda arayüzü açıyor ve 5 soru tipini sırayla soruyor: normal, belirsiz, konu dışı, prompt injection ve acil durum. Her soruda "Neden bu klip?" panelindeki `clip_id`'nin beklenen klip olduğunu doğruluyor (5/5 ✓). Ekran kaydına video oynatıcıların olay zamanlarına göre klip seslerini ekliyor.

```bash
python src/server.py &                 # ayrı pencerede
python tests/e2e_demo.py               # -> demo/demo.mp4 (pip install playwright && playwright install chromium)
```

## AI Ajan Beyanı

Bu ödevde kodlama ajanı olarak Claude'u kullandım. Yönlendirici, sunucu, testler, eval koşucusu ve ses/video üretim scriptlerinin büyük kısmını ajan yazdı. Repliklerin ilk taslağını ben çıkardım. Alanı (yurt hayatı) ve karakteri ben seçtim. Klip listesine oda değişimi, kargo, yalnızlık, çamaşırhane sırası, sigara, yangın alarmı ve yurt ücreti gibi dertleri ben ekledim. Ajanın yaptığı ve benim fark edip düzelttirdiğim şeyler:

- **Kriz klibi tek parçaydı.** Ajan tehdit, acil sağlık ve kendine zarar durumlarının hepsini tek bir "ciddi durum" klibine bağlamıştı. Bunların tek cevapla geçiştirilmemesi gerektiğini söyledim. Üç ayrı güvenli yönlendirmeye bölündü (KRIZ_DESTEK, ACIL_SAGLIK, SIDDET_TEHDIT), testlerle de LLM'e hiç gitmemeleri sağlandı.
- **Sesler robot gibiydi.** İlk üretilen Edge TTS seslerini dinleyince teyze sesine hiç benzemediğini gördüm. Gemini TTS'e geçtik, 4 kadın sesini dinleyip Achernar'ı ben seçtim.
- **"Video" dediğim şey çizgi animasyon değildi.** Ajan önce çizgi Hayriye'nin ağzını oynatan videolar yaptı. Recep Abi örneğindeki gibi gerçek bir insan görüntüsü istediğimi söyledim. Gemini ile gerçekçi bir kantinci teyze portresi ürettim, SadTalker ile Colab'da konuşan videolara çevirdik.
- **Kota ve kapsam kararı.** Gemini TTS'in ücretsiz kotası günde 10 istekte bitince ikinci karakter Nizamettin Abi'yi kapsamdan çıkarmaya ben karar verdim. Ajanın kota bitince model değiştiren scripti de bilgisayarıma eski haliyle gelmişti. Ekrandaki hata mesajının değişmediğini görünce fark ettik.
- **Klasör numarası ve eval.** Klasör önce yanlış öğrenci numarasıyla (242…) açılmıştı, 241478058 olarak düzelttik. Hibrit eval'in ilk sonucu kural moduyla birebir aynı çıkınca sorunu aradık: LLM'in her çağrısı 2,5 saniyelik süreye takılıyormuş. Hatalı anahtar kelimeleri ekleyip doğruluğu şişirmek yerine bunları raporda olduğu gibi bıraktık.
