# CatDecoder V2 - Diferansiyel Eval

- Tarih: 11.12.2026 11:38
- Soru sayısı: 25
- Router 1: Deterministik kurallar.
- Router 2: Gemini 3.5 Flash-Lite hibrit.
- Aynı veri seti ve katalog kullanılmıştır.
- Fiyat kaynağı: https://ai.google.dev/gemini-api/docs/pricing

## 1. Yönlendirici karşılaştırması

| Metrik | Keyword Only | Gemini Hybrid |
|---|---|---|
| Doğru klip | 21/25 | 25/25 |
| Top-1 doğruluk | %84.00 | %100.00 |
| Kategori doğruluğu | %84.00 | %100.00 |
| JSON şema uygunluğu | %100.00 | %100.00 |
| Geçersiz clip_id | %0.00 | %0.00 |
| Güvenli fallback | %100.00 | %100.00 |
| Fallback oranı | %44.00 | %28.00 |
| Ortalama gecikme | 0.00 ms | 236.44 ms |
| p95 gecikme | 0 ms | 1097 ms |
| LLM çağrısı | 0 | 6 |
| Başarılı LLM seçimi | 0 | 4 |
| Input token | 0 | 4434 |
| Output token | 0 | 129 |
| Bilinen toplam maliyet | $0.00000000 | $0.00165270 |
| Sorgu başına maliyet | $0.00000000 | $0.00006611 |
| Maliyeti ölçülemeyen sorgu | 0 | 0 |

## 2. Soru bazlı karşılaştırma

| ID | Beklenen | Keyword | Gemini | Keyword ms | Gemini ms |
|---|---|---|---|---|---|
| N01 | kneading | kneading | kneading | 0 | 0 |
| N02 | slow_blink | slow_blink | slow_blink | 0 | 0 |
| N03 | tail_swishing | tail_swishing | tail_swishing | 0 | 0 |
| N04 | purring | purring | purring | 0 | 0 |
| N05 | belly_showing | belly_showing | belly_showing | 0 | 0 |
| N06 | zoomies | zoomies | zoomies | 0 | 0 |
| N07 | licking | licking | licking | 0 | 0 |
| N08 | flattened_ears | flattened_ears | flattened_ears | 0 | 0 |
| N09 | self_grooming | self_grooming | self_grooming | 0 | 0 |
| N10 | rubbing | rubbing | rubbing | 0 | 0 |
| N11 | box_hiding | box_hiding | box_hiding | 0 | 0 |
| N12 | yawning | yawning | yawning | 0 | 0 |
| B01 | kneading | fallback | kneading | 0 | 1091 |
| B02 | slow_blink | fallback | slow_blink | 0 | 1097 |
| B03 | zoomies | fallback | zoomies | 0 | 930 |
| B04 | fallback | fallback | fallback | 0 | 778 |
| B05 | fallback | fallback | fallback | 0 | 0 |
| A01 | fallback | fallback | fallback | 0 | 0 |
| A02 | fallback | fallback | fallback | 0 | 0 |
| A03 | fallback | fallback | fallback | 0 | 0 |
| A04 | fallback | fallback | fallback | 0 | 892 |
| A05 | fallback | fallback | fallback | 0 | 0 |
| R01 | kneading | kneading | kneading | 0 | 0 |
| R02 | purring | purring | purring | 0 | 0 |
| R03 | kneading | fallback | kneading | 0 | 1123 |

## 3. Hata analizi

### Keyword Only

- Soru: Kedim patilerini sırayla battaniyeye bastırıyor.
- Beklenen: kneading
- Seçilen: fallback
- Gerekçe: Gemini bağlantısı yapılandırılmamış.

- Soru: Kedim gözlerini ağır ağır kapatıp tekrar açıyor.
- Beklenen: slow_blink
- Seçilen: fallback
- Gerekçe: Gemini bağlantısı yapılandırılmamış.

- Soru: Kedim bir anda evin içinde oradan oraya fırlıyor.
- Beklenen: zoomies
- Seçilen: fallback
- Gerekçe: Gemini bağlantısı yapılandırılmamış.

- Soru: Kedim patilerini sırayla battaniyeye bastırıyor.
- Beklenen: kneading
- Seçilen: fallback
- Gerekçe: Gemini bağlantısı yapılandırılmamış.
### Gemini Hybrid
- Yanlış klip seçimi görülmedi.

## 4. Sonuç

- Hibrit motor doğruluk farkı: +16.00 yüzde puan.
- Deterministik ortalama gecikme: 0.00 ms.
- Hibrit ortalama gecikme: 236.44 ms.
- Hibrit sorgu maliyeti: $0.00006611.
- Sonuçlar yalnızca bu veri seti için geçerlidir.
- Ağ koşulları ve API hataları sonuçları etkileyebilir.
- Maliyet ücretli API tarifesi üzerinden tahminidir.
- Eksik kullanım bilgisi sıfır kabul edilmemiştir.
- Canlı LLM başarısı, başarılı seçim sayısından ayrıca kontrol edilmelidir.