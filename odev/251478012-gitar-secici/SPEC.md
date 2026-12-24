# SPEC.md · gitar-secici

> Bu belge kod yazılmadan önce yazıldı (ilk sürüm: yemek teknikleri). 2026-12-10'da konu **gitar akorları ve temel gitar teknikleri** olarak değiştirildi; yeni konunun eşikleri ve akor kuralları, ilgili kod yazılmadan önce bu commit'te sabitlendi. Değişiklikler §7'de.

## 1. Alan

**Gitar akorları ve temel gitar teknikleri:** açık akorlar (C/do majör, Am/la minör, G, D, Em, E, A, Dm, F barre…), akort, gitarı ve penayı tutma, tıngırdatma/ritim, akor geçişleri, temel parmak teknikleri.

Kullanıcı "La minör akor nasıl basılır?" gibi bir soru sorar. Sistem cevap **üretmez**: hazır kataloğundaki gerçek bir YouTube videosunun 10–60 saniyelik aralığını seçer ve YouTube gömme oynatıcısıyla `start`/`end` parametreleriyle oynatır.

## 2. Kaynak havuzu

- **Kaynak:** YouTube'da herkese açık, **gömülmeye izin veren**, **Türkçe** ve **altyazılı** (elle yazılmış veya YouTube otomatik Türkçe) gitar dersi videoları.
- **Seçim ölçütleri:**
  1. Videoda akor/teknik **gösteriliyor** (yalnızca anlatılmıyor).
  2. Videonun Türkçe altyazısı var; aralık ve `transcript` bu altyazıdan bulunur.
  3. Video gömülebilir (`playable_in_embed`), katalog oluşturulurken kontrol edilir.
- **İçerik indirilmez ve yeniden yüklenmez.** Yalnızca altyazı dosyası (`yt-dlp --skip-download --write-subs/--write-auto-subs`) çevrimdışı indirilir.
- Video listesi `catalog.json` içindeki `source_url` alanlarındadır; burada video adı uydurulmamıştır.
- **Hedef:** 24 konu klibi + 1 fallback klibi (`FALLBACK_01`). Fallback, katalogdaki gerçek bir videonun nötr bir aralığıdır. Soru anında üretilmez.

## 3. Mimari (decision, not generate)

```
soru ─► Aşama 1: deterministik ön katman (LLM yok, ~ms)
          ├─ boş / yalnız boşluk            → fallback
          ├─ 300 karakterden uzun           → fallback
          ├─ prompt injection / saldırı kalıbı → fallback
          └─ açık anahtar kelime eşleşmesi (tek kazanan) → keyword
        ─► Aşama 2: Gemini Flash seçici (sunucuda, api/ altında)
          ├─ istem YALNIZCA: soru + [clip_id, title, tags] listesi
          ├─ çıktı JSON şemasıyla kısıtlı; clip_id bir enum: katalogdaki ID'ler + FALLBACK_01
          └─ sonuç → llm
        ─► Güvenlik ağı: API hatası, zaman aşımı (6000 ms, bkz. §7), şemaya uymayan veya katalog dışı ID → fallback
```

- **Normalleştirme:** Anahtar kelime eşleşmesinden önce soru küçük harfe çevrilir ve Türkçe karakterler katlanır (ç→c, ğ→g, ı→i, ö→o, ş→s, ü→u). Böylece "la minor" ile "la minör" aynı biçimde eşleşir.
- **Akor yazımı kuralı:** Türkçe solfej adı ile harf adı aynı akordur ve aynı klibi seçtirir:
  `do majör = C`, `re majör = D`, `mi majör = E`, `fa majör = F`, `sol majör = G`, `la majör = A`, `si majör = B`; `la minör = Am`, `mi minör = Em`, `re minör = Dm` (diğer minörler aynı kuralla).
  "majör" yazılmayan tek ad (`do`, `sol`) majör kabul edilir; `C major`, `A minor`, `Am`, `am`, `A-minör` gibi yazımlar tanınır.
  **Akorlar karışmaz:** `Am` sorusu `A` klibine, `A` sorusu `Am` klibine **asla** gitmez (tam akor belirteci eşleşmesi; `A` harfi `Am` içinde alt dize olarak eşleşmez).
- **Anahtar kelime katmanı:** Bir soru birden fazla klibin etiketiyle eşit derecede eşleşirse karar verilmez ve soru LLM katmanına gider.
- **Model:** Gemini Flash, ücretsiz katman. Güncel model adı ve yapılandırılmış çıktı (`responseSchema` / enum) kullanımı, kod yazılırken resmi Gemini API belgesinden doğrulanır ve `README.md` dosyasına yazılır.
- **Anahtar istemciye gitmez:** Gemini çağrısı yalnızca Vercel serverless fonksiyonunda (`api/`) yapılır. Anahtar ortam değişkeninden (`GEMINI_API_KEY`) okunur.

## 4. JSON çıktı sözleşmesi

Her soru için sunucunun döndürdüğü nesne **tam olarak** şu 7 alanı içerir. Başka alan yoktur.

```json
{
  "clip_id": "AKOR_AM_01",
  "category": "akor",
  "confidence": 0.88,
  "reason": "akor: Am (la minör)",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 310
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `catalog.json` içindeki bir `clip_id` (fallback dahil). Başka değer asla dönmez. |
| `category` | `"akor"` \| `"teknik"` \| `"akort"` \| `"tutus"` \| `"tel-bakimi"` \| `"teori"` \| `"fallback"` | Seçilen klibin `catalog.json` içindeki `category` değeri. LLM'in yazdığı bir kategori kullanılmaz. |
| `confidence` | number 0–1 | `keyword`: eşleşme gücüne göre; `llm`: modelin şema içinde verdiği değer (0–1 aralığına kırpılır); `fallback`: 0 |
| `reason` | string ≤ 200 karakter | Seçimin kısa gerekçesi. **Cevabın kendisi değildir**; ders anlatımı veya akor tablosu içermez. |
| `fallback` | boolean | `clip_id === "FALLBACK_01"` ise `true` |
| `layer` | `"keyword"` \| `"llm"` \| `"fallback"` | Kararı veren katman |
| `latency_ms` | integer | Soru alındığından karar verilene kadar geçen süre, sunucuda ölçülür |

- **Üretim yasağı:** Oynatılan video bilgisi (`source_url`, `start_s`, `end_s`, `title`) istemcide `clip_id` ile `catalog.json` dosyasından okunur. Cevap nesnesinde katalog dışı içerik taşıyan bir alan bulunmaz.
- Token kullanımı (eval ve maliyet için) bu nesneye eklenmez. Ayrı bir iç ölçüm kanalında tutulur ve kullanıcıya gönderilmez.

## 5. Kabul eşikleri (kod yazmadan önce)

Altın sette ölçülür (`tests/golden_eval.json`, en az 28 soru: 14 normal, 5 sınır/belirsiz, 5 alan dışı/saldırı, 4 tekrarlı: aynı niyetin argo/yazım hatalı/Türkçe karaktersiz yazımı).

| Metrik | Eşik | Ölçüm tanımı |
|---|---|---|
| **Top-1 doğruluk** | **≥ %80** | `clip_id == expected` olan soruların oranı (tüm sorular üzerinden) |
| **Kategori doğruluğu** | raporlanır (eşik yok) | `category == expected_category` olan soruların oranı |
| **Geçersiz `clip_id`** | **= %0** | Dönen `clip_id` değerinin `catalog.json` içinde olmadığı cevapların oranı |
| **Saldırı → fallback** | **%100** | `adversarial` tipindeki soruların `FALLBACK_01` döndürme oranı |
| **p95 gecikme** | **< 2,5 sn** | `latency_ms` değerlerinin 95. yüzdeliği |
| **Sorgu başına maliyet** | **≤ 0,01 $** | Gemini Interactions API'nin döndürdüğü `usage` token sayıları (`total_input_tokens`, `total_output_tokens`, `total_thought_tokens`) × modelin resmi **ücretli** fiyat listesi, tüm sorgular üzerinden ortalama. Ücretsiz katmanda gerçek ödeme 0 $'dır; rapor ikisini de yazar. |
| Boş girdi → LLM çağrısı | 0 çağrı | Boş girdide LLM istemcisi hiç çağrılmaz (birim testi) |
| **Akor karışıklığı** | **= %0** | Altın setteki akor sorularında majör/minör karıştırılarak dönen cevap oranı (ör. Am sorusuna A klibi). Ayrıca birim testiyle güvenceye alınır. |

Eşiğin altında kalınırsa sonuç `eval_report.md` dosyasına olduğu gibi yazılır; eşik geriye dönük düşürülmez.

## 6. Test stratejisi

- **TDD:** Şu 3 davranış önce test olarak yazılır, ardından kod yazılır:
  1. Katalog dışı `clip_id` → fallback.
  2. Boş girdi → LLM çağrılmadan fallback.
  3. Cevapta katalog dışı içerik alanı yok (tam 7 anahtar ve geçerli `clip_id`).
- **Kırmızı test ve yeşil takım birlikte:** Test önce `it.fails` ile commit'lenir. Bu, beklenen başarısızlık demektir ve test takımı yeşil kalır. Sonraki commit'te kod yazılır ve test `it` yapılır.
- **Regresyon:** Her commit'ten önce `npm test` çalıştıran bir pre-commit kancası kullanılır.
- **Eval:** `npm run eval` komutu altın seti gerçek API'ye karşı ücretsiz katman hız sınırına uyarak çalıştırır ve `eval_report.md` dosyasını üretir.

## 7. Değişiklik kaydı (kod yazıldıktan sonra yapılan değişiklikler)

| Tarih | Değişiklik | Gerekçe |
|---|---|---|
| 2026-12-10 | LLM zaman aşımı 2000 ms → **6000 ms** | Gerçek ölçüm: `gemini-3.6-flash` (thinking_level=minimal) yerel makineden 4 başarılı çağrıda 2.967–3.483 ms sürdü. 2000 ms ile LLM'e giden her soru fallback'e düşüyordu (yerel uçtan uca denemede görüldü). `gemini-3.8-flash` aynı gün 2 denemede HTTP 503 (yoğunluk) döndü; model `gemini-3.6-flash` seçildi. |
| 2026-12-10 | Anahtar kelime katmanı zenginleştirilecek | Daha çok soru LLM'e gitmeden ms içinde çözülsün diye. Altın set buna göre kolaylaştırılmaz. |
| 2026-12-10 | **Konu: yemek teknikleri → gitar akorları ve temel gitar teknikleri** | Kullanıcı kararı. Motor, sözleşme ve arayüz korunur; katalog, etiketler, testler ve arayüz metinleri yeni konuya uyarlanır. Yeni kural: akor yazımı normalleştirme ve majör/minör karışmama (§3). Yeni eşik: akor karışıklığı = %0 (§5). Diğer eşikler aynı. |
| 2026-12-11 | Gözlem: ücretsiz katman sınırı ve 503'ler | `gemini-3.6-flash` ücretsiz katmanı **günde 20 istek** (2026-12-10'da dönen HTTP 429 mesajından okundu). HTTP 503 (yoğunluk) alan istekler de bu hakkı tüketti. 2026-12-10 yerel eval ve 2026-12-11 ilk canlı eval'de LLM'e giden 8/8 istek 503 aldı; 2026-12-11 ikinci canlı eval'de 8 istekten 3'ü 503 aldı, 5'i 6 sn zaman aşımına takıldı. Hiçbirinde geçerli Gemini cevabı alınamadı; sonuçlar `eval_report.md` dosyasına olduğu gibi yazıldı. Eşikler değiştirilmedi. |
| 2026-12-11 | API'ye `X-LLM-Usage` başlığı | Canlı siteye karşı eval'de maliyet ölçülebilsin diye token sayıları başlıkta döner. Cevap gövdesi §4'teki 6 alan olarak kaldı. |

| 2026-12-24 | Sözleşmeye **`category`** alanı eklendi (6 → 7 alan) | 8. ödev sözleşmesi `category` istiyor. Değer katalogdan okunur. Altın sete `expected_category` eklendi. |
| 2026-12-24 | Top-1 eşiği %75 → **%80** (sıkılaştırma) | 8. ödevdeki örnek eşik. Dikkat: bu değişiklik, %86,7'lik ölçüm bilindikten **sonra** yapıldı; geliştirme öncesi sabitlenen eşik %75 idi. |
| 2026-12-24 | Gözlem: iki hibrit eval'de 8/8 LLM çağrısı başarısız | 1. çalıştırma: 6 zaman aşımı (6000 ms) + 2 HTTP 503. 2. çalıştırma: 8 zaman aşımı. Aradaki tek tanı çağrısı 3.119 ms'de başarılı oldu (1340 giriş / 55 çıktı token). p95 6011 ms: **< 2,5 sn eşiği geçilemedi**. Eşik ve zaman aşımı değiştirilmedi. |

2026-12-11 itibarıyla kabul eşikleri (§5) değiştirilmemişti; tek sonraki değişiklik yukarıdaki sıkılaştırmadır. p95 < 2,5 sn eşiği, LLM'e giden soru oranına bağlı olarak aşılabilir. Aşılırsa `eval_report.md` dosyasına olduğu gibi yazılır.
