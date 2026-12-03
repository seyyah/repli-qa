# 🌙 Minik Namaz Rehberi · `repli-qa`

Çocuklara namaz kılmayı öğreten, soruya göre **en uygun kısa klibi seçip oynatan** etkileşimli rehber.
Çocuk soru yazar, rehber "düşünürken" sesli bir bekleme döngüsü oynar, ardından seçilen klibe geçer. Yanda transkript, **"Neden seçildi?"** açıklaması ve gecikme (ms) görünür.

> YZM301 · Yol B (sıra dışı alan) · Alan tanımı, JSON sözleşmesi ve kabul eşikleri: [`SPEC.md`](SPEC.md)

## Kurulum (3 komut)

Python 3.10+ yeterli. Harici paket gerekmez.

```bash
cp .env.example .env          # (isteğe bağlı) OPENROUTER_API_KEY ekleyin; boşsa sadece kurallar çalışır
python3 src/server.py         # http://localhost:8000 adresini tarayıcıda açın
python3 eval.py               # golden set ölçümü -> eval_report.md
```

Birim testleri: `python3 -m unittest discover -s tests -v`

## Demo Video

- 60–90 sn demo: **https://youtu.be/SXNjkqCYFqM**

## Mimari: JEV System One

```
soru ─► Guard ──► Kurallar ──► (belirsizse) Hafif LLM ──► Katalog doğrulaması ──► klip
         │            │                  │ zaman aşımı / hata / uydurma ID
         ▼            ▼                  ▼
   boş / saldırı / hüküm / konu dışı    güvenli fallback (kural adayı veya FALLBACK_01)
```

| Dosya | Sorumluluk |
|---|---|
| `clips.json` | Klip kataloğu: 18 öğretici + 4 özel klip, transkriptler, anahtar kelimeler, YouTube ID / başlangıç / bitiş |
| `src/router.py` | Guard + anahtar kelime puanlama + LLM çağrısı + fallback. `route()` asla istisna fırlatmaz |
| `src/llm.py` | OpenRouter istemcisi (stdlib `urllib`), JSON ayrıştırma, `.env` okuma |
| `src/server.py` | Arayüzü ve `/api/route` uç noktasını sunan küçük HTTP sunucusu |
| `index.html` | Bekleme döngüsü (animasyon + isteğe bağlı ses), YouTube oynatıcı, sesli anlatım yedeği, şeffaf yan panel |
| `eval.py` | Tek komutluk eval koşucusu; `--compare A B` ile iki modeli kıyaslar |
| `tests/` | `golden_eval.json` (36 soru) ve `test_router.py` (24 birim testi) |

### Klipler nasıl oynuyor?

- `clips.json` içinde bir klibin `youtube_id`, `start` ve `end` alanları doluysa YouTube oynatıcısı videonun **sadece o aralığını** gömülü (embed) olarak oynatır. Video dosyası repoya konmaz.
- `youtube_id` boşsa, YouTube'a erişilemiyorsa veya video kaldırılmışsa klibin transkripti tarayıcının Türkçe sesiyle (Web Speech API) cümle cümle okunur. Böylece her klip her durumda oynatılabilir.

### Model kıyası (Bonus)

```bash
python3 eval.py --compare qwen/qwen-2.5-7b-instruct google/gemini-2.0-flash-001
```

`eval_report.md` dosyasına iki modelin Top-1, kategori, geçersiz ID, güvenlik ve gecikme sonuçlarını içeren bir **Diferansiyel Eval** tablosu eklenir.

## İçerik Kaynağı

Klip metinleri Diyanet İşleri Başkanlığı yayınları ve Hanefi mezhebi esas alınarak sade bir dille yazılmıştır. Hüküm gerektiren sorular ("günah mı?", "caiz mi?") bilerek cevaplanmaz; çocuk bir büyüğüne yönlendirilir.

## AI Ajan Beyanı

**Ajanı nerede kullandım?**

- **Kullanılan araç:** Claude (Anthropic). Proje iskeletini, yönlendiriciyi (`src/router.py`), arayüzü (`index.html`), birim testlerini, eval koşucusunu (`eval.py`) ve klip transkriptlerinin ilk hâlini ajan yazdı.

**Hangi kararları ve kontrolleri ben yaptım?**

1. **Video seçimi:** Kliplerde oynayan YouTube videolarının hepsini kendim bulup seçtim. Ajan bu çalışma ortamından YouTube'a erişemiyordu, yalnızca verdiğim ID'leri `clips.json` dosyasına işledi.
2. **Zaman aralıkları:** Rükû, secde, oturuş ve selam klipleri tek bir iki rekâtlık namaz videosunun farklı bölümlerini oynatıyor. Bu bölümlerin başlangıç ve bitiş saniyelerini videoyu izleyerek ben belirledim.
3. **Kapsam kararları:** Ajanın ilk önerdiği katalogdan niyet, kıyam ve dua ezberi kliplerini çıkardım. Bunların yerine her vakit için ayrı "namaz nasıl kılınır" klipleri ekledim. Selam klibini bir ara çıkarıp sonra geri ekledim. Ajan test setini ve raporu bu kararlara göre güncelledi.
4. **Transkript doğrulaması:** Ajan, iki rekât, ikindi, yatsı ve vitir videolarının transkriptlerini videoları izlemeden, sadece başlıklarından yola çıkarak yazmıştı. Bu metinleri videolarla tek tek karşılaştırdım ve bir yanlışlık bulmadım.
5. **Uçtan uca test:** Uygulamayı kendi bilgisayarımda çalıştırıp videoların doğru kliplerde ve doğru aralıklarda oynadığını kontrol ettim.
