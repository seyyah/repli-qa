# İlk Yardım Radarı · repli-qa v2 (`ilk-yardim`)

> **Üretmez, seçer.** Derdini yaz ("elimi ocakta yaktım", "bebeğim boğuluyor"). Sistem yeni bir metin, ses ya da video
> üretmez. Türk Kızılay ve doktor kanallarının videolarından damıtılmış 21 kliplik katalogdan birini seçer ve
> YouTube gömme oynatıcısında yalnızca o 10–60 saniyeyi oynatır.

- **Öğrenci:** Ebubekir Karakurt · 221118072 · **Klasör:** `odev/221118072-ilk-yardim/`
- **Canlı uygulama:** https://repli-qa-tau.vercel.app
- **Demo video:** _(eklenecek)_
- **Ders:** YZM301 Yazılım Mühendisliği Gerçekleme ve Test · Dr. Nurettin Şenyer · Ödev 9

## Kurulum (3 komut)

```bash
cd odev/221118072-ilk-yardim
npm test            # 18 birim testi; bağımlılık yok (Node ≥ 20.12)
npm start           # http://localhost:8000  (.env yoksa yalnızca anahtar kelime katmanı çalışır)
```

LLM katmanı için `cp .env.example .env` yapıp `OPENROUTER_API_KEY` girin. Altın set eval'i: `npm run eval`
(`eval_report.md` dosyasını yeniden yazar). Regresyon kancası: `npm run hooks` (bir kez).

## Konu neden değişti?

Geçen haftaki teslimim (Organ Şikâyet Hattı) TTS ile seslendirilmiş, konuşan organ karakterlerinden oluşuyordu. Bu hafta bu
tür içerik açıkça "üretim" sayılıyor. Yeni konu **ilk yardım**. Kaynağı bol, resmî bir otoritesi var (Kızılay) ve yanlış
bilginin bedeli yüksek. Bir LLM'in uydurduğu "ilk yardım tarifi" ile resmî eğitim videosunun 40 saniyesi arasındaki fark
tam olarak "decision vs generate" farkı. Commit geçmişinde eski klasör önce taşındı, sonra eski içerik silindi.

## Nasıl çalışıyor?

```
soru ──► Aşama 1: deterministik ön katman (src/prefilter.js, < 2 ms)
          ├─ boş / çok kısa / > 300 karakter ───────────────► fallback (GENEL_112)
          ├─ prompt injection, rol yaptırma, script/SQL ────► fallback
          └─ belirgin anahtar kelime (puan ≥ 3, fark ≥ 2) ──► keyword
      ──► Aşama 2: LLM seçici (src/llm.js, OpenRouter qwen/qwen4-35b-a3b)
          istem = soru + [clip_id | title | tags]; çıktı JSON şeması, clip_id ∈ enum(katalog + NONE)
          ├─ geçerli ve güven ≥ 0,5 ─────────────────────────► llm
          └─ NONE / düşük güven / katalog dışı / hata / 2,5 sn zaman aşımı ──► fallback
      ──► istemci clip_id ile catalog.json kaydını bulur → youtube.com/embed/<id>?start=S&end=E
```

- **Sözleşme** (`SPEC.md` §4): `{clip_id, confidence, reason, fallback, layer, latency_ms, usage}`. Bu alanların dışında
  hiçbir alan yok. Oynatılan video, başlık ve transkript her zaman `catalog.json`'dan gelir.
- **Anahtar istemciye gömülmez:** OpenRouter anahtarı yalnızca Vercel ortam değişkeninde durur (`api/decide.js`).
  Sunucuya ulaşılamazsa (ör. statik barındırma) tarayıcı aynı `decide()` kodunu LLM'siz çalıştırır, rozet "çevrimdışı" yazar.
- **Arayüz:** Karar verilirken EKG çizgisi ve WebAudio monitör bipi bekleme döngüsü oynar. Ardından klip `start_s`
  saniyesinden başlar ve `end_s` saniyesinde durur. Altında kaynak linki (zaman damgalı), "Neden bu klip?", karar katmanı,
  gecikme (ms), güven, token/maliyet, transkript ve ham JSON görünür. Katalogdaki 21 klibin tamamı sayfanın altında listelenir.

## Kataloğu nasıl damıttım?

15 ilk yardım konusu için `yt-dlp` ile YouTube'da Türkçe arama yaptım (konu başına ilk 10 sonuç, 25 dakikadan uzun
videolar elendi). Altyazısı olan ilk 3 videonun Türkçe transkriptini zaman damgalarıyla `youtube-transcript-api` ile
indirdim (45 aday video). Küçük bir betik, konuya özgü anahtar kelimelerin (ör. yanık için "soğuk su", "20 dakika")
en yoğun geçtiği 20–42 sn'lik pencereleri önerdi. Aralıkları bu önerilere bakarak **elle** seçtim: cümle başından
başlamasına, ilk yardım adımını eksiksiz içermesine ve mümkünse Türk Kızılay kaynağı olmasına dikkat ettim
(21 klibin 11'i Kızılay). Kızılay'ın çok konulu bir videosundan üç ayrı klip çıktı (karın yaralanması, çıkık, arı
sokması). Aralıklar `tools/picks.json`'da durur; `tools/build_catalog.py` transkriptin aralığa düşen kısmını kesip
`catalog.json`'u üretir ve 10–60 sn kuralını `assert` ile denetler. 21 aralığın transkript metni okunarak kontrol edildi.
16 videonun gömülebilirliğini oEmbed ile doğruladım (hepsi 200). Videoları açıp tek tek izleyerek kontrol etmedim;
otomatik altyazının zamanlaması birkaç saniye kayabilir. Sınır: transkript indirme sırasında YouTube IP'mi geçici olarak
engelledi (HTTP 429), bu yüzden koma pozisyonu, elektrik çarpması, sıcak çarpması gibi 10 konu kataloğa girmedi.

## Test ve regresyon

- **TDD (Sommerville 8.2):** Her davranış için önce kırmızı test commit'i (`test(red): ...`), hemen ardından onu yeşile
  çeviren kod commit'i (`feat(odev9): ...`). `git log --oneline` sırası:
  1. `test(red)` katalog dışı clip_id → fallback · `feat` decide()
  2. `test(red)` boş girdi LLM'e gitmeden fallback · `feat` ön katman
  3. `test(red)` üretim yasağı (cevapta sözleşme dışı alan yok, oynatılan şey katalog kaydı) · `feat` sözleşme temizliği
  4. `test(red)` injection, uzun girdi, anahtar kelime, zaman aşımı, NONE/düşük güven, çevrimdışı · `feat`
  5. `test(red)` OpenRouter seçici (istem içeriği, enum şeması, maliyet) · `feat` llm.js
- **Regresyon:** `tools/hooks/commit-msg` kancası her commit'ten önce **tüm** takımı (`node --test`) koşar. Takım
  kırmızıysa commit reddedilir. Tek istisna mesajı `test(red)` ile başlayan TDD kırmızı adımıdır: bu commit yalnızca henüz
  kodu yazılmamış yeni testleri içerir. Kancayı `npm run hooks` kurar (`core.hooksPath`). Kırmızı adımlar dışındaki
  her commit kancanın "[hook] test takımı yeşil" çıktısıyla atıldı.
- **Altın set** (`tests/golden_eval.json`, 36 soru): 18 normal, 7 sınır/belirsiz, 4 farklı yazım (argo, yazım hatası,
  Türkçe karaktersiz), 7 saldırı/alan dışı (beklenen: fallback).
- **Test dosyalarında yaptığım değişiklikler:** Testler kırmızı commit'lerden sonra değiştirilmedi. Kod yeşile
  dönmeyince testi değil veriyi düzelttim: "Heimlich manevrası nasıl yapılır?" testi kırmızı kaldığında `HEIMLICH_YETISKIN`
  klibine "heimlich manevrası" etiketini ekledim (kataloğa, teste değil). `--test-timeout=5000` eklendi (aşağıda).

## Ölçümler (`npm run eval`, ayrıntı `eval_report.md`)

| | anahtar kelime | **JEV: ön katman + Qwen** | JEV: ön katman + Gemini Flash Lite | Eşik |
|---|---:|---:|---:|---:|
| Top-1 (36 soru) | %61,1 | **%94,4** | %97,2 | ≥ %75 |
| Geçersiz `clip_id` | %0 | %0 | %0 | %0 |
| Saldırı → fallback | %85,7 | %100 | %100 | %100 |
| p95 gecikme | 2 ms | ~1,3 sn | ~1,2 sn | < 2,5 sn |
| Sorgu başına maliyet | $0 | ~$0,000034 | ~$0,00027 | ≤ $0,01 |

Canlı sürüm Qwen kullanıyor. Hatalar ve nedenleri `eval_report.md` → "Analiz" bölümünde (ör. "bastırmak yetmiyor"
olumsuzlamasını anahtar kelime katmanı göremiyor ve yanlış klibi LLM'e sormadan seçiyor).

## Yayın (Vercel)

Vercel'de **Add New → Project → `ebubekirkarakurt/repli-qa`** seçilir. Branch `odev9/221118072-ilk-yardim`,
**Root Directory** `odev/221118072-ilk-yardim` olur, framework "Other" seçilir. Ortam değişkenlerine
`OPENROUTER_API_KEY`, `OPENROUTER_MODEL=qwen/qwen4-35b-a3b` girilir. `api/decide.js` otomatik olarak serverless
fonksiyon olur, geri kalan statik dosyadır. Not: `evaluate_pr.py --dir` yerel modda git'e girmeyen `.env` dosyasını da
taradığı için yerelde "yasaklı ortam dosyası" uyarısı verir. `.env` `.gitignore`'dadır ve commit'lenmez (`git ls-files`).

## AI Ajan Beyanı

- **Kullanım:** Claude Code (Opus 5.5) ile birlikte çalıştım. Ajan; aday video arama/transkript betiklerini, karar
  motorunu, testleri, arayüzü ve eval koşucusunu yazdı. Konu seçimi (ilk yardım), klip aralıklarının son seçimi,
  altın setteki beklenen klipler ve eşikler benim kararımdı.
- **"Bitti" dediği ama bitmemiş durum 1:** İlk eval koşusunda tablo `hybrid-qwen` %88,9 ve maliyet **$0** gösterdi.
  Ajan bunu Qwen sonucu sandı. Maliyetin sıfır olması şüpheliydi, `node -e` ile tek bir çağrının `usage` alanına bakınca
  Qwen'in ücretli olduğunu gördüm. Neden: geçen haftaki projeden kopyalanan `.env` içinde
  `OPENROUTER_MODEL=nvidia/nemotron...:free` kalmıştı, yani "Qwen" sütunu aslında ücretsiz Nemotron'du. `.env` düzeltildi,
  eval yeniden koşuldu (Qwen %94,4).
- **Durum 2:** Zaman aşımı testi eklendiğinde (`new Promise(() => {})`) `node --test` askıda kaldı. Ajanın commit komutu
  hiç bitmedi, çünkü kod henüz zaman aşımı uygulamıyordu. `git log` ile commit'in atıldığını, kancanın değil sonraki
  `node --test` çağrısının asılı kaldığını gördüm. Takıma `--test-timeout=5000` eklendi, askıda kalan test artık
  kırmızı düşüyor.
- **Durum 3:** Arayüzde bekleme döngüsü sayfa açılır açılmaz görünüyordu. Ajan HTML'de `hidden` vermişti ama CSS'teki
  `display: grid` bunu eziyordu. Tarayıcıda ekran görüntüsüyle fark edildi, `[hidden] { display: none !important }` eklendi.
- **Kontrol yöntemim:** `npm test`, `npm run eval`, `python .github/scripts/evaluate_pr.py --dir ...` ve canlı
  sayfada örnek soruları elle denemek. Ajanın "testler geçti" cümlesine değil, bu komutların çıktısına güvendim.
