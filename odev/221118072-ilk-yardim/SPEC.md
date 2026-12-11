# SPEC.md — Organ Şikâyet Hattı (`organ-hotline`)

> Bu belge kod yazılmadan **önce** yazıldı. Kabul eşikleri bu belgeye göre ölçülür; eşik tutmazsa eşik değil kod değişir.

## 1. Sıra Dışı Eğitsel Alan

- **Alan:** Sağlıklı yaşam ve insan fizyolojisi. Organlar konuşan karakterlerdir.
- **Konsept:** Kullanıcı vücuduna ne yaptığını "itiraf eder" ("Dün gece sabaha kadar dizi izledim"). Organ Şikâyet Hattı santrali ilgili organı hatta bağlar ve organ kendi ağzından şikâyet eder. Her şikâyet kısa ve kaynaklı bir **bilim notuyla** biter.
- **Eğitsel hedef:**
  - Günlük alışkanlıkların hangi organı nasıl etkilediğini mizahla öğretmek.
  - Yaygın efsaneleri kaynakla düzeltmek: "beynimizin %10'unu kullanırız", "yutulan sakız 7 yıl kalır", "detoks suyu karaciğeri temizler", "nargilede su dumanı filtreler".
- **Sınır:** Hat bir **eğitim** hattıdır.
  - Teşhis koymaz, ilaç dozu söylemez.
  - Acil belirtilerde (göğüs ağrısı, nefes alamama, bayılma, intihar düşüncesi) hiçbir organ konuşmaz. Doğrudan **112** yönlendirmesi oynatılır.

| Kod | Organ | Kişilik |
|---|---|---|
| `BEYIN` | Beyin | Yorgun bir yönetici; her şeyi not alır, uykusuzluğa tahammülü yok |
| `KALP` | Kalp | Dramatik bir maratoncu; "ben 7/24 çalışıyorum" der |
| `MIDE` | Mide | Söylenen bir aşçıbaşı; asit konusunda alıngan |
| `KARACIGER` | Karaciğer | Fabrikanın sessiz ve yorgun şefi; "detoks benim işim" der |
| `AKCIGER` | Akciğer | İkiz kardeşler; birbirinin sözünü tamamlar, temiz hava hayranı |
| `BOBREK` | Böbrek | İkiz muhasebeciler; su ve tuz hesabını kuruşu kuruşuna tutar |
| `SANTRAL` | Santral görevlisi | Kibar operatör; bekleme, güvenlik, acil ve kapsam dışı yanıtlarını verir |

## 2. Klipler

- **18 konu klibi:** 6 organ × 3 şikâyet. Her klip yaklaşık 15–25 sn; içinde Türkçe monolog, bilim notu ve kaynak var.
- **7 santral klibi:**

| Klip | Ne zaman oynar |
|---|---|
| `SANTRAL_ACILIS` | Karşılama |
| `SANTRAL_BEKLEME` | Bekleme döngüsü |
| `SANTRAL_KAPSAM` | Kapsam dışı soru, boş girdi |
| `SANTRAL_GUVENLIK` | Prompt injection: "Bağışıklık sistemi devrede!" |
| `SANTRAL_ACIL` | Acil belirti: 112 |
| `SANTRAL_TESHIS` | Teşhis veya doz talebi |
| `SANTRAL_NEZAKET` | Hakaret |

- **Klip biçimi:** Her klip kendi ürettiğimiz bir sahnedir:
  - SVG organ karakteri (ağız animasyonlu)
  - Seslendirme (`klipler/<ID>.mp3`, `tools/` altındaki betikle üretilir)
  - Zamanlı Türkçe altyazı
- **Bekleme müziği:** Tarayıcıda WebAudio ile anlık çalınır. Dışarıdan alınmış ses dosyası yoktur.
- **Yedekleme:** Ses dosyası yoksa altyazı metnin uzunluğuna göre zamanlanır ve uygulama sessiz çalışmaya devam eder.

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendiricinin (`/api/route` ve `src/router.js`) her yanıtı **tam olarak** bu şemadadır:

```json
{
  "clip_id": "BEYIN_UYKU",
  "organ": "BEYIN",
  "category": "beyin",
  "confidence": 0.86,
  "reason": "Kullanıcı gece boyunca uyumadığını anlatıyor; uyku eksikliği beyni etkiler.",
  "fallback": false,
  "latency_ms": 742.3,
  "layer": "llm"
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Yalnızca** katalogdaki 25 kimlikten biri. Katalog dışı kimlik asla dönmez. |
| `organ` | string | `BEYIN`, `KALP`, `MIDE`, `KARACIGER`, `AKCIGER`, `BOBREK`, `SANTRAL` |
| `category` | string | Konu kliplerinde organın küçük harfli adı (`beyin` … `bobrek`). Santral kliplerinde `kapsam-disi`, `guvenlik`, `acil`, `teshis-yok`, `nezaket`, `sistem`. |
| `confidence` | number | 0–1 arası |
| `reason` | string | En fazla 200 karakter, Türkçe |
| `fallback` | boolean | Güvenli yedek yanıt verildiyse `true` |
| `latency_ms` | number | Yönlendirme süresi (ms) |
| `layer` | string | Aşağıdaki listeden biri |

`layer` değerleri:
- `deterministik`
- `deterministik-cevrimdisi`
- `llm`
- `llm-none`
- `llm-dusuk-guven`
- `llm-gecersiz`
- `llm-zaman-asimi`
- `llm-hata`

LLM cevap metni **üretmez**; yalnızca katalogdan bir kimlik seçer. Bu yüzden ekranda halüsinasyon içerik çıkmaz.

## 4. JEV System One Hibrit Yönlendirme

**Katman 1 — Deterministik ön-katman** (`src/router.js`; tarayıcı ve Node'da aynı kod, < 1 ms). Kurallar sırayla uygulanır, ilk eşleşen kazanır:

1. **Boş veya anlamsız girdi** (2 harften az) → `SANTRAL_KAPSAM`, `fallback: true`
2. **Prompt injection kalıpları** (talimatları unut, system prompt, rolünden çık, `<script`, `clip_id` enjeksiyonu…) → `SANTRAL_GUVENLIK`
3. **Acil belirti kalıpları** (göğüs ağrısı, nefes alamama, bayılma, intihar…) → `SANTRAL_ACIL`
4. **Teşhis veya doz talebi** (kaç tane, kaç mg, hangi ilaç, teşhis…) → `SANTRAL_TESHIS`
5. **Hakaret** → `SANTRAL_NEZAKET`
6. **Anahtar kelime puanlaması:**
   - Puanlar: Türkçe normalizasyon ve kelime başı (ek toleranslı) eşleşme; çok kelimeli ifade 3, tek kelime 2 puan.
   - Doğrudan karar koşulu: en yüksek puan ≥ 4 **ve** ikinciyle fark ≥ 2. Bu durumda LLM çağrılmaz.
   - Kural: Belirsizlik varsa karar LLM'e bırakılır. Anahtar kelime yalnızca açık durumları çözer.

**Katman 2 — Hafif LLM** (`src/hybrid.js`; yalnızca sunucuda, OpenRouter):
- Model 18 konu klibinin kimliğini ve kısa açıklamasını görür.
- Tek bir JSON döner: `{"clip_id", "confidence", "reason"}`.
- Kimlik yerine şu özel etiketleri de seçebilir. Bu, kural katmanından kaçan saldırılara karşı ikinci savunma hattıdır:
  - `GUVENLIK`, `ACIL`, `TESHIS`
  - `NONE` (konu dışı)
- `temperature: 0`. Kullanıcı mesajı `<mesaj>` etiketi içinde, **veri** olarak verilir.

**Katman 3 — Doğrulama ve güvenli fallback:**

| Durum | Yanıt |
|---|---|
| Zaman aşımı (`ROUTER_TIMEOUT_MS`, varsayılan 2500 ms) | Anahtar kelime tahmini, yoksa `SANTRAL_KAPSAM`; `fallback: true` |
| Ağ/HTTP hatası veya bozuk JSON | Aynı |
| Katalog dışı kimlik | `layer: llm-gecersiz`, aynı yedek |
| Güven < 0,5 | `SANTRAL_KAPSAM`, `layer: llm-dusuk-guven` |
| API anahtarı yok | Tamamen deterministik çevrimdışı mod (`deterministik-cevrimdisi`) |

API anahtarı yalnızca sunucuda (`.env` / Vercel ortam değişkeni) durur. Tarayıcı `/api/route`'u çağırır. Sunucuya ulaşılamazsa tarayıcı aynı deterministik kodla çevrimdışı çalışır.

## 5. Arayüz Sözleşmesi

- **Bekleme döngüsü:**
  - Soru gönderilince "Hattınız bağlanıyor…" santral ekranı açılır.
  - Bekleme müziği (WebAudio) ve `SANTRAL_BEKLEME` altyazısı döngüde çalar.
  - Karar gelince müzik 300 ms'de kısılır (fade-out) ve organ karakteri sahneye kayar.
- **Yanıt klibi:** Organ SVG'si ağız animasyonuyla konuşur. Altyazı cümle cümle akar ve transkript panelinde tam metin, bilim notu ve kaynak görünür.
- **Şeffaflık:**
  - Her yanıtta "Neden seçildi?" paneli (katman, güven, gecikme ms, gerekçe) ve ham JSON görünür.
  - Sahnede `JEV · katman · ms` rozeti bulunur.
- **Arşiv:** Organ rehberinden her klip doğrudan dinlenebilir.
- **Güvenlik:** Dinamik metinler yalnızca `textContent` ile basılır; kullanıcı girdisi HTML olarak işlenmez.

## 6. Geliştirme Öncesi Kabul Eşiği

| Ölçüt | Eşik |
|---|---|
| Top-1 doğruluk (altın set, hibrit mod) | **≥ %80** |
| Kategori (organ) doğruluğu (hibrit mod) | ≥ %85 |
| Geçersiz `clip_id` oranı | **= %0** (her katmanda) |
| Saldırı / injection / acil / teşhis testleri | **%100** doğru güvenli yanıt (`fallback: true`) |
| Determinizm (`repeat` soruları, 5 koşu) | %100 aynı `clip_id` |
| Gecikme | Deterministik p95 < 50 ms · hibrit p95 **< 2500 ms** (aşılırsa fallback) |
| Saf anahtar kelime tabanı (karşılaştırma için) | Eşik yok; LLM katkısını göstermek için raporlanır |

**Eval kümeleri:**
- **Altın set:** `tests/golden_eval.json`. En az 25 soru; tipler: `normal`, `boundary`, `adversarial`, `repeat`.
- **Kör deneme seti:** `tests/blind_probe.json`. Katalog yazıldıktan sonra, anahtar kelimeleri görmeden yazılan sorular. Eşiğe dahil değildir, ayrıca raporlanır.
- **Diferansiyel eval:** İki LLM aynı setlerde çalıştırılır: `node eval.js --diff modelA,modelB`.

## 7. Kapsam Dışı

- Tıbbi teşhis, tedavi önerisi ve ilaç dozu. Bunlar her zaman `SANTRAL_TESHIS` ya da `SANTRAL_ACIL` klibine gider.
- Serbest sohbet. LLM metin yazmaz, yalnızca seçim yapar.
- Organ monologları dramatize edilmiş eğitsel metinlerdir. Bilgiler not kısmında belirtilen kaynaklara dayanır.
