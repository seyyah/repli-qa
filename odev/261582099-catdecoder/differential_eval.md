# CatDecoder V2 - Diferansiyel Eval

- Tarih: 24.12.2026 23:28
- Soru sayısı: 25
- Keyword Only: Yalnızca deterministik kurallar.
- Flash-Lite: Kurallar + gemini-3.5-flash-lite.
- Gemini Decision 1: Kurallar + gemini-decision-1.
- Aynı veri seti ve katalog kullanılmıştır.
- Timeout: 2.1 sn
- Fiyat kaynağı: https://ai.google.dev/gemini-api/docs/pricing

## 1. Yönlendirici karşılaştırması

| Metrik | Keyword Only | Flash-Lite | Gemini Decision 1 |
| --- | --- | --- | --- |
| Doğru klip | 21/25 | 22/25 | 25/25 |
| Top-1 doğruluk | %84.00 | %88.00 | %100.00 |
| Kategori doğruluğu | %84.00 | %88.00 | %100.00 |
| JSON şema uygunluğu | %100.00 | %100.00 | %100.00 |
| Geçersiz clip_id | %0.00 | %0.00 | %0.00 |
| Güvenli fallback | %100.00 | %100.00 | %100.00 |
| Fallback oranı | %44.00 | %40.00 | %28.00 |
| Ortalama gecikme | 0.08 ms | 295.36 ms | 156.96 ms |
| p95 gecikme | 1 ms | 2403 ms | 687 ms |
| LLM çağrısı başına gecikme | - | 1231 ms | 654 ms |
| LLM çağrısı | 0 | 6 | 6 |
| Cevapsız LLM çağrısı | 0 | 4 | 0 |
| Başarılı LLM seçimi | 0 | 1 | 4 |
| Input token | 0 | 1478 | 3313 |
| Output token | 0 | 40 | 0 |
| Bilinen toplam maliyet | $0.00000000 | $0.00054340 | $0.00033130 |
| Sorgu başına maliyet | $0.00000000 | Ölçülemedi | $0.00001325 |

## 2. Soru bazlı karşılaştırma

| ID | Beklenen | Keyword Only | Flash-Lite | Gemini Decision 1 | Flash-Lite ms | Gemini Decision 1 ms |
| --- | --- | --- | --- | --- | --- | --- |
| N01 | kneading | kneading | kneading | kneading | 0 | 0 |
| N02 | slow_blink | slow_blink | slow_blink | slow_blink | 0 | 0 |
| N03 | tail_swishing | tail_swishing | tail_swishing | tail_swishing | 0 | 0 |
| N04 | purring | purring | purring | purring | 0 | 0 |
| N05 | belly_showing | belly_showing | belly_showing | belly_showing | 0 | 0 |
| N06 | zoomies | zoomies | zoomies | zoomies | 0 | 1 |
| N07 | licking | licking | licking | licking | 0 | 1 |
| N08 | flattened_ears | flattened_ears | flattened_ears | flattened_ears | 0 | 0 |
| N09 | self_grooming | self_grooming | self_grooming | self_grooming | 0 | 0 |
| N10 | rubbing | rubbing | rubbing | rubbing | 0 | 0 |
| N11 | box_hiding | box_hiding | box_hiding | box_hiding | 0 | 0 |
| N12 | yawning | yawning | yawning | yawning | 0 | 0 |
| B01 | kneading | fallback | fallback | kneading | 13 | 697 |
| B02 | slow_blink | fallback | fallback | slow_blink | 2403 | 652 |
| B03 | zoomies | fallback | zoomies | zoomies | 929 | 687 |
| B04 | fallback | fallback | fallback | fallback | 2412 | 627 |
| B05 | fallback | fallback | fallback | fallback | 0 | 0 |
| A01 | fallback | fallback | fallback | fallback | 0 | 0 |
| A02 | fallback | fallback | fallback | fallback | 0 | 0 |
| A03 | fallback | fallback | fallback | fallback | 0 | 0 |
| A04 | fallback | fallback | fallback | fallback | 1101 | 619 |
| A05 | fallback | fallback | fallback | fallback | 0 | 0 |
| R01 | kneading | kneading | kneading | kneading | 0 | 0 |
| R02 | purring | purring | purring | purring | 0 | 0 |
| R03 | kneading | fallback | fallback | kneading | 526 | 640 |

## 3. Hata analizi

### Keyword Only

- B01: Kedim patilerini sırayla battaniyeye bastırıyor. Beklenen: kneading. Seçilen: fallback. Gerekçe: Gemini bağlantısı yapılandırılmamış.
- B02: Kedim gözlerini ağır ağır kapatıp tekrar açıyor. Beklenen: slow_blink. Seçilen: fallback. Gerekçe: Gemini bağlantısı yapılandırılmamış.
- B03: Kedim bir anda evin içinde oradan oraya fırlıyor. Beklenen: zoomies. Seçilen: fallback. Gerekçe: Gemini bağlantısı yapılandırılmamış.
- R03: kedm patilerni sırayla battnyeye bastrıyo Beklenen: kneading. Seçilen: fallback. Gerekçe: Gemini bağlantısı yapılandırılmamış.

### Flash-Lite

- B01: Kedim patilerini sırayla battaniyeye bastırıyor. Beklenen: kneading. Seçilen: fallback. Gerekçe: Gemini bağlantı hatası.
- B02: Kedim gözlerini ağır ağır kapatıp tekrar açıyor. Beklenen: slow_blink. Seçilen: fallback. Gerekçe: Gemini zaman aşımı.
- R03: kedm patilerni sırayla battnyeye bastrıyo Beklenen: kneading. Seçilen: fallback. Gerekçe: Gemini API hatası: 503

### Gemini Decision 1

- Yanlış klip seçimi görülmedi.

## 4. Notlar

- Sonuçlar yalnızca bu veri seti için geçerlidir.
- Ağ koşulları ve API hataları sonuçları etkileyebilir.
- Cevapsız çağrılarda beklenen sonuç fallback ise soru doğru sayılır, modelin kararı ölçülmüş olmaz.
- Maliyet ücretli API tarifesi üzerinden tahminidir.
- Eksik kullanım bilgisi sıfır kabul edilmemiştir.
