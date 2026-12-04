# Git-112 Acil Repo Kurtarma Hattı · `241478022-git-acil-servis`

> **repli-qa** öğrenci teslimi — YZM301 Yazılım Mühendisliği Gerçekleme ve Test
> **Niş alan:** Git Felaket Kurtarma Acil Servisi · **Persona:** Operatör Derya
> **Yol:** B (Özgün 12+ eğitsel klip üretimi · Bonus +5) + Diferansiyel Eval (Bonus +10)

Kullanıcının panik hâlde yazdığı Git felaketini ("yanlışlıkla `git reset --hard`
attım!") JEV System One hibrit yönlendiricisiyle saniyenin altında doğru kısa
kurtarma klibine yönlendiren, kesintisiz bekleme döngülü bir acil servis hattı.

## Kurulum (3 komut)

```bash
cp .env.example .env
python3 src/server.py
# Tarayıcıda açın: http://localhost:8000/
```

`.env` dosyasına gerçek bir `OPENROUTER_API_KEY` girmezseniz sistem **çökmez** —
Katman 2 (LLM) otomatik atlanır ve her şey Katman 1 (anahtar kelime) + Katman 3
(güvenli fallback) ile çalışmaya devam eder.

## Demo Video

- Demo video linki: *(60–90 sn ekran kaydı buraya eklenecek)*

## Kullanım Rehberi

**CLI'den tek sorgu yönlendirme:**
```bash
python3 src/router.py "yanlışlıkla git reset --hard attım, commit'lerim gitti"
```

**Birim testlerini çalıştırma** (ek bağımlılık: `pip install -r requirements.txt`):
```bash
python3 -m pytest tests/ -v
```

**Tek komutluk Eval Koşucusu + Diferansiyel Eval** (üretir: `eval_report.md`):
```bash
python3 src/eval_runner.py
```
Varsayılan olarak "Konfig A · Üretim" ile "Konfig B · Taban Çizgisi (Katman 2
kapalı)" karşılaştırılır — API anahtarı olmadan da sorunsuz çalışır. Gerçek iki
model arasında karşılaştırma için `eval_report.md` dosyasının en altındaki
"Gerçek Anahtarla Nasıl Çalıştırılır?" bölümüne bakın.

**Yerel CI/CD ön-kontrolü:**
```bash
python3 ../../.github/scripts/evaluate_pr.py --dir .
```

## Proje Yapısı

| Yol | İçerik |
|---|---|
| `SPEC.md` | Persona, JSON sözleşmesi, kabul eşikleri, 12+1 klip katalog tasarımı |
| `catalog/clips.json` | Tek doğruluk kaynağı: klip metadata, transkript, tetikleyici anahtar kelimeler |
| `assets/klipler/`, `assets/kareler/` | Üretilmiş 12 içerik klibi + 1 bekleme döngüsü (mp4/jpg/txt) |
| `src/router.py` | JEV System One 3 katmanlı yönlendirme motoru (stdlib-only) |
| `src/server.py` | Bağımlılıksız statik+API HTTP sunucusu |
| `src/static/` | Kesintisiz bekleme döngülü web arayüzü |
| `src/generate_media.py` | Klip/ses/video üretim hattı (gTTS + ffmpeg) |
| `src/eval_runner.py` | Tek komutluk eval koşucusu + diferansiyel eval |
| `tests/golden_eval.json` | 28 soruluk altın test seti (normal/boundary/adversarial/repeat) |
| `tests/test_router.py`, `tests/test_catalog_integrity.py` | pytest birim testleri |
| `eval_report.md` | Ölçülmüş doğruluk/gecikme metrikleri ve hata analizi |

## AI Ajan Beyanı

Bu teslimde Claude Code (Sonnet 5) kodlama ajanı olarak uçtan uca kullanıldı
(katalog tasarımı, medya üretim pipeline'ı, yönlendirme motoru, arayüz, testler,
eval raporu). İnsan olarak gözden geçirirken ajanın kendi kendine yakaladığı ve
düzelttiği somut hatalar:

1. **ffmpeg poster çıkarımı ilk denemede çöktü:** Yeni ffmpeg sürümünün `image2`
   muxer'ı tekil kare çıktısı için `-update 1` bayrağı istiyor; ayrıca hedef
   `assets/kareler/` klasörü henüz oluşturulmamıştı ("Could not open file"
   hatası). Hata mesajları okunup script buna göre düzeltildi.
2. **Klip başlığındaki kesme işareti ffmpeg'i bozdu:** "Yanlış Branch**'**e Commit
   Atma" başlığındaki `'` karakteri, ffmpeg `drawtext` filtresinin tek tırnaklı
   değerini erken kapatıp filtergraph'ı geçersiz kıldı. Çözüm: filtre metinlerine
   gömülen tüm başlıklar için düz kesme işareti → tipografik kesme işaretine
   (`’`) otomatik çeviren bir kaçış fonksiyonu eklendi.
3. **Sunucu Türkçe karakterli isteklerde çöküyordu:** İlk uçtan uca testte
   `curl -d` ile gönderilen Türkçe karakterler shell/locale kodlama sorunu
   yüzünden geçersiz UTF-8 baytlarına dönüşüp sunucuyu `UnicodeDecodeError` ile
   çökertti. `server.py` bu durumu yakalayıp güvenli şekilde boş payload'a
   düşecek şekilde sağlamlaştırıldı; doğrulama da Python `urllib` ile
   (doğru UTF-8 kodlamasıyla) tekrarlandı.
4. **Arayüzdeki görsel çakışmalar yalnızca gerçek ekran görüntüsüyle fark
   edildi:** Playwright ile tarayıcıda çekilen gerçek ekran görüntülerinde, HTML
   rozeti videonun kendi "yakılmış" klip etiketiyle üst üste biniyordu ve
   bekleme döngüsündeki nokta animasyonu uzun transkript metniyle çakışıyordu.
   Kod incelemesiyle görünmeyen bu sorunlar, uygulamayı gerçekten çalıştırıp
   görsel olarak doğrulayınca ortaya çıktı ve konumlandırmalar düzeltildi.
