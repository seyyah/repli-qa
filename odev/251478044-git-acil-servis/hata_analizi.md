# Hata Analizi

Bu bölüm yalnızca ölçülmüş yanlış tahminlerden ve doğrudan gözlemlerden yazılmıştır. Gözlemle doğrulanmayan her çıkarım **hipotez** olarak işaretlidir. Hatalı tahminlerin tam listesi yukarıdaki "Hatalı Tahminler" bölümündedir. **v1** = reasoning düzeltmesinden önceki router, **v2** = düzeltmeden sonraki router.

## Genel tablo

- **rules** — 6 hata (N07, N09, N14, B03, B04, R03). Hepsinde Katman 1 karar veremedi ve `SYS-UNSURE` döndü. Kural katmanı hiç yanlış içerik klibi seçmedi.
- **llm · Nemotron · v1** — aynı 6 hata. 8 LLM yanıtının hepsi `V6: geçerli JSON değil` oldu; LLM sisteme katkı sağlamadı.
- **llm · Nemotron · v2** — 2 hata (B01, B04). Top-1 %80'den %93,3'e çıktı; SPEC 2 sn simülasyonunda 6 eşiğin 6'sı geçti.
- **llm-only · Nemotron · v1** — 21 hata, hepsi geçersiz JSON.
- **llm-only · Nemotron · v2** — ölçülen 21 sorunun 2'si hatalı (N11, N14). **Düzeltme yapıldı, tam ölçülemedi:** B02'den sonraki 9 soru HTTP 429 nedeniyle ölçülemedi.
- **Gemma (v1, llm ve llm-only)** — LLM'e giden soruların hiçbiri ölçülemedi (HTTP 429). Düzeltmeden sonra yeniden koşulmadı.

## Olay: Nemotron'un bütün yanıtları boş geliyordu (eval'in yakaladığı hata)

- **Belirti:** v1'de Nemotron'un 29 eval yanıtının hepsi `V6: LLM çıktısı geçerli JSON değil` ile fallback'e düştü. llm-only Top-1 %30'du. Hibrit sistemin sonucu, LLM hiç yokmuş gibi rules ile aynıydı.
- **Kök neden (tek tanı isteğiyle doğrulandı):** `nvidia/nemotron-3.5-lightning:free` bir reasoning modeli. Router'ın `max_tokens=200` sınırının 200 token'ının 200'ünü düşünme adımına (`reasoning_tokens`) harcıyordu. Yanıt `finish_reason: "length"` ile kesiliyor ve `content` alanı `null` geliyordu. Router kesilmiş yanıtı ayırt etmeden parse etmeye çalışıp "geçersiz JSON" diyordu.
- **Düzeltme:**
  - OpenRouter isteğinde reasoning kapatıldı ve yanıttan hariç tutuldu (`reasoning: {"enabled": false, "exclude": true}`).
  - `max_tokens` 200'den 512'ye çıkarıldı.
  - `finish_reason == "length"` olan yanıtlar artık parse edilmiyor; reason "LLM yanıtı kesildi (finish_reason=length)" ile `SYS-UNSURE` fallback'ine düşüyor (SPEC V6).
  - Mock'lu birim testleri eklendi: kesik yanıt fallback'i ile reasoning ve `max_tokens` parametreleri.
- **Sonuç:** v2'de Nemotron'un geçerli JSON döndürdüğü ve kesilmediği görüldü.
  - **Hibrit:** 8 LLM çağrısının 8'i geçerli yanıt verdi. Top-1 %80,0 → %93,3, kategori %80,0 → %93,3, p95 2443 ms → 1604 ms.
  - **llm-only:** Ölçülen 21 sorunun 19'u doğru (%90,5). Kesik yanıt (`finish_reason=length`) hiç görülmedi.
  - v1 sonuçları silinmedi; raporda `v1 (düzeltme öncesi)` satırları olarak duruyor.

## v2'de kalan hatalar

### Gerçekten belirsiz soru — model makul ama etiketten farklı bir klip seçti (hibrit: B01, B04)

| id | beklenen | tahmin (katman) | model gerekçesi (özet) | değerlendirme |
|---|---|---|---|---|
| B01 "commitimi geri almak istiyorum" | SYS-UNSURE | GA10 (llm, conf ≥ 0,55) | "commit'i geri alma → amend" | Golden set bu soruyu bilerek belirsiz sayıyor (GA02/GA10/GA01). Model soru sormak yerine bir klip seçti. **Hipotez:** prompt'taki "emin değilsen SYS-UNSURE seç" kuralı, düşük güven eşiği (0,55) aşıldığında yetersiz kalıyor. |
| B04 "yanlış branch'e commit attım ve pushladım" | GA02 (v2 etiketi) | GA04 (llm) | "yanlış branch + push; cherry-pick veya reset" | Model golden v1 etiketini (GA04) seçti. Push bilgisini gördü ama revert'e (GA02) yönelmedi. Soru tasarım gereği iki klip arasında. |

### Model yanlış sınıflandırdı (llm-only: N11)

- N11 "git branch -D ile yanlış branchi sildim": beklenen GA11, tahmin GA04.
- Modelin gerekçesi ("branch silme ile commit kaybı… cherry-pick veya reflog") silmeyi doğru anlıyor, ama kataloğun "yanlış branch'e commit" başlığını seçiyor.
- **Hipotez:** sorudaki "yanlış branch" ifadesi GA04'ün başlığıyla birebir örtüşüyor. Prompt'ta yalnızca `clip_id | category | title` olduğu için model başlık eşleşmesine kapılıyor.
- Hibrit sistemde bu soruyu kural katmanı doğru çözüyor (GA11).

### Ağ hatası (llm-only: N14, B01)

- İki çağrı `V6: LLM ağ/HTTP hatası (ConnectionError)` ile fallback'e düştü (N14 18,2 sn sonra, B01 hemen).
- Bu, modelin değil bağlantının hatası. Sistem SPEC'e uygun davrandı.
- B01'in beklenen cevabı zaten `SYS-UNSURE` olduğu için doğru sayıldı; bu doğruluk tesadüfi.

### Ölçülemedi (HTTP 429)

- **llm-only · Nemotron · v2:** B02'de dört denemenin dördü de 429 aldı; B02–B06, A04 ve R01–R03 ölçülemedi.
- **Gemma (v1):** 16 isteğin 16'sı 429. Tanı isteğine göre neden, Google AI Studio sağlayıcısındaki geçici hız sınırı (*temporarily rate-limited upstream*).
- **Sonuç:** İki modelin de LLM'den yanıt aldığı ortak soru sayısı 0; gerçek bir diferansiyel kıyas yapılamadı.

## Gecikme (SPEC 2 sn)

- **v1:** Nemotron yanıtlarının hibritte 8'de 5'i, llm-only'de 21'de 15'i 2000 ms'yi aşıyordu; llm-only p95 4081 ms.
- **v2:**
  - Hibrit: p95 1604 ms, 2000 ms'yi aşan yanıt yok.
  - llm-only: 2000 ms'yi aşan iki çağrı var. Biri N03 (2097 ms, geçerli yanıt), diğeri N14 (18 235 ms, ağ hatası; zaten fallback). SPEC simülasyonunda (b) N03 `SYS-UNSURE`'a çevrildi, Top-1 %90,5'ten %85,7'ye düştü.
- **Hipotez:** Gecikmedeki düşüş büyük ölçüde reasoning token'larının artık üretilmemesinden geliyor. Ücretsiz kuyruk yükü ölçülmedi.

## Bundan sonra ne yapardım

1. **llm-only v2'yi tamamlamak:** Kota yenilendiğinde kalan 9 soruyu koşmak. Koşucu kaldığı yerden devam eder.
2. **Gerçek diferansiyel eval:** Gemma'yı v2 router'la yeniden denemek ya da kredi yükleyip planlanan Qwen ve Mistral/Llama çiftini aynı gün koşmak.
3. **Belirsiz sorularda soru sorma:** Prompt'a "birden çok klip makulse SYS-UNSURE" örnekleri eklemek ya da LLM için güven eşiğini (V7) belirsiz kategorilerde yükseltmek. Bunu ayrı bir doğrulama setiyle ölçmek (B01 tipi hatalar).
4. **Prompt'a kısa açıklamalar:** Katalog satırlarına bir cümlelik ayırt edici ipucu eklemek (ör. GA04 "commit yanlış dalda" / GA11 "dal silindi"). Hipotez: N11 tipi başlık karışmasını azaltır.
5. **K1 anahtar kelime boşlukları:** GA07 ve GA09'a panik dili ifadeleri eklemek (rules modundaki N07, N09, N14). Golden set'e bakarak eklemek aşırı uyum riski taşır; ayrı bir setle ölçmek gerekir.
6. **Tekrar tutarlılığı metriği:** Doğrulukla birlikte raporlamak. R03 gibi "tutarlı ama yanlış" durumları ayrı göstermek.
