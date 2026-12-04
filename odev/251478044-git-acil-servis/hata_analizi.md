# Hata Analizi

Bu bölüm yalnızca ölçülmüş yanlış tahminlerden ve doğrudan gözlemlerden yazılmıştır. Gözlemle doğrulanmayan her çıkarım **hipotez** olarak işaretlidir. Hatalı tahminlerin tam listesi yukarıdaki "Hatalı Tahminler" bölümündedir.

## Genel tablo

- **rules** — 6 hata. Hepsinde Katman 1 karar veremedi ve `SYS-UNSURE` döndü. Kural katmanı hiç yanlış içerik klibi seçmedi.
- **llm · Nemotron** — aynı 6 hata. Katman 1'in karar veremediği 8 sorunun 8'inde de LLM çağrıldı ve yanıt `V6: geçerli JSON değil` ile fallback'e düştü. B01, B02 ve B06 doğru sayıldı, ama yalnızca beklenen cevap zaten `SYS-UNSURE` olduğu için. LLM bu sistemde hiçbir soruda katkı sağlamadı.
- **llm-only · Nemotron** — 21 hata. 21 LLM çağrısının hepsi geçersiz JSON döndü.
- **Gemma (llm ve llm-only)** — hata sayısı 0 görünüyor, ama LLM'e giden soruların **hiçbiri ölçülemedi** (HTTP 429). Bu koşulardaki doğruluk yalnızca kural katmanını yansıtır ve raporda EKSİK olarak işaretlidir.

## Kümeler

### K1 — Anahtar kelime eksikliği / eşik altı skor (rules: N07, N09, N14, R03)

Kararı veren katman: `fallback`. Router'ın `keyword_scores` çıktısıyla doğrulandı; karar eşiği skor ≥ 2,0 ve fark ≥ 1,0.

| id | soru (özet) | beklenen | eşleşen anahtar kelime → skor | kök neden |
|---|---|---|---|---|
| N07 | API anahtarımı commitleyip pushladım | GA07 | `api anahtarı` → 1,5 | Tek ve doğru bir eşleşme var, ama iki kelimelik anahtar 1,5 puan ediyor ve eşiğin altında kalıyor. |
| R03 | aynı sorunun Türkçe karaktersiz hâli | GA07 | `api anahtarı` → 1,5 | N07 ile aynı. Tekrar tutarlılığı "evet" görünüyor, ama iki cevap da yanlış. |
| N09 | rebase ortasında her şey karıştı | GA09 | `rebase` → 1,0 | "rebase'den önceki haline dön" gibi geri alma ifadeleri GA09'un anahtar kelimelerinde yok. |
| N14 | şifrelerin olduğu dosyayı repoya koymuşum | GA07 | `şifre` → 1,0 | Panik dili ("herkes görüyor") ve "dosya + şifre" birleşimi anahtar kelime olarak yok. |

### K2 — Gerçekten belirsiz / iki kategori arasında kalan soru (rules: B03, B04)

| id | beklenen | skorlar | kök neden |
|---|---|---|---|
| B03 | GA03 | GA03 `conflict` 1,0 · GA09 `rebase` 1,0 | Eşit skor (fark 0). Soru gerçekten iki klip arasında. Kural katmanının kararı LLM'e bırakması tasarım gereği doğru davranış. |
| B04 | GA02 | GA04 `yanlış branch` 1,5 | Golden v2 etiketi GA02 (push edilmiş → revert). Ama soruda GA02'ye götüren bir anahtar kelime yok ("pushladım", "ekip çekmiş"). Skor eşiği geçseydi kural katmanı **yanlış** klibe (GA04) giderdi; bu soruda eşik yanlış kararı önlemiş. |

K1 ve K2 sistem tasarımında LLM'e devredilmesi beklenen sorular. Bu koşularda LLM katkısı olmadığı için hata olarak kaldılar.

### K3 — Model talimata / çıktı biçimine uymadı (Nemotron: tüm LLM çağrıları)

- **Gözlem:** Nemotron'un 29 eval yanıtının hepsi `V6: LLM çıktısı geçerli JSON değil` ile fallback'e düştü. Bunlar llm koşusundaki N07, N09, N14, B03, B04 ve llm-only koşusundaki N01–N14, B03–B05 ve A04.
- **Kök neden (tek tanı isteğiyle doğrulandı):** `nvidia/nemotron-3.5-lightning:free` bir reasoning modeli. Router'ın `max_tokens=200` sınırının 200 token'ının 200'ünü düşünme adımına (`reasoning_tokens`) harcıyor. Yanıt `finish_reason: "length"` ile kesiliyor ve `content` alanı `null` geliyor. Model yanlış klip seçmiyor; cevap vermeye hiç fırsat bulamıyor.
- **Etki:** Doğrulama katmanı doğru çalıştı. Geçersiz `clip_id` %0 ve hiçbir hata kullanıcıya ulaşmadı. Ama llm-only koşusunda Top-1 %30'a düştü: doğru sayılan 9 sorunun 6'sını V1–V3 kuralları belirledi, 3'ü ise beklenen cevap `SYS-UNSURE` olduğu için tesadüfen tuttu.
- **A04 (pizza tarifi):** llm-only modunda V4 (Git sinyali yok) atlandığı için soru LLM'e gitti ve `SYS-OFFTOPIC` yerine `SYS-UNSURE` döndü. Adversarial %83,3'e bu yüzden düştü. Hibrit sistemde V4 bu soruyu yakalıyor.

### K4 — Ölçülemedi: sağlayıcı hız sınırı (Gemma: tüm LLM soruları)

- **Gözlem:** `google/gemma-4-26b-a4b-it:free` için yapılan 16 isteğin 16'sı HTTP 429 döndü (iki koşu × 4 deneme × 2 oturum). Kalan LLM soruları "ölçülemedi" olarak işaretlendi.
- **Kök neden (tek tanı isteğiyle doğrulandı):** OpenRouter yanıtına göre model, Google AI Studio sağlayıcısında geçici olarak hız sınırına takılmış (*temporarily rate-limited upstream*). Bu bizim günlük limitimiz değil; Nemotron aynı dakikalarda sorunsuz yanıt verdi.
- **Etki:** Diferansiyel eval'de iki modelin de LLM'den yanıt aldığı ortak soru sayısı **0**. Gerçek bir model kıyası yapılamadı.

### K5 — Zaman aşımı / gecikme (SPEC 2 sn)

- Eval'de zaman aşımına düşen istek olmadı (zaman aşımı 15 sn idi).
- Nemotron yanıtlarının hibrit koşuda 8'de 5'i, llm-only'de 21'de 15'i 2000 ms'yi aştı. En yavaşı B04: 6850 ms. (b) simülasyonunda bu yanıtlar `SYS-UNSURE`'a çevrildi. Bu yanıtlar zaten geçersiz JSON'du, bu yüzden doğruluk değişmedi.
- (a) satırında p95, hibritte 2443 ms, llm-only'de 4081 ms; llm-only SPEC eşiğini (2500 ms) aşıyor. **Hipotez:** gecikme büyük ölçüde ücretsiz model kuyruğundan ve reasoning token'larından geliyor. Ücretli bir uç noktada ya da reasoning kapalıyken tekrar ölçülmedi.

## Bundan sonra ne yapardım

1. **Reasoning modelleri için router ayarı:** OpenRouter isteğinde reasoning'i kapatmak ya da sınırlamak (`reasoning` parametresi) ve/veya `max_tokens`'ı artırmak. Ardından Nemotron'u yeniden ölçmek. Bu değişiklik bu koşudan sonra yapılmadı, çünkü ücretsiz kotada yeniden ölçüm bütçesi kalmadı.
2. **`finish_reason` kontrolü:** `length` ile kesilen yanıtları ayrı bir V6 nedeni olarak raporlamak ("çıktı kesildi"). Böylece "geçersiz JSON" ile karıştırılmaz.
3. **Gerçek diferansiyel eval:** Kredi yükleyip ya da sağlayıcı hız sınırı geçtikten sonra iki modeli aynı gün, kısa aralıklarla koşmak. Asıl plandaki Qwen ve Mistral/Llama çifti ücretli uç noktada 0,01 $'ın altında maliyetle koşulabilir.
4. **K1 anahtar kelime boşlukları (hipotez: Top-1'i artırır):** GA07'ye "şifre dosyası", "herkes görüyor", "anahtarımı pushladım"; GA09'a "rebase'den önce", "rebase öncesine dön" eklemek. Bu ekleme golden set'e bakarak yapılacağı için aşırı uyum (overfitting) riski taşır; yeni, ayrı bir doğrulama setiyle ölçülmeli.
5. **Kategori doğruluğu eşiği (%85):** rules modunda %80'de kalıyor. Hataların hepsi `SYS-UNSURE` (kategori `sistem`) döndüğü için kategori metriği de düşüyor. Bunu düzeltmenin tek yolu K1 ve K2'deki soruları doğru klibe götürmek; LLM katmanı çalışır hâle gelmeden bu eşik geçilemez.
6. **Tekrar tutarlılığı metriği:** Doğrulukla birlikte raporlanmalı. R03 gibi "tutarlı ama yanlış" durumlar ayrı bir sütunda gösterilmeli.
7. **Gemma için yerel/yedek sağlayıcı:** Hız sınırına takılan ücretsiz modelde sağlayıcı yedeği (ör. OpenRouter `provider` sıralaması ya da kendi sağlayıcı anahtarı) kullanmak.
