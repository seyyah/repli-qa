# CatDecoder - Diferansiyel Eval Raporu

- Tarih: 11.12.2026 08:36
- Veri seti: tests/golden_eval.json
- Her model için aynı 25 soru kullanılmıştır.
- Deterministik kurallar değiştirilmemiştir.
- Her iki model için aynı timeout ayarı kullanılmıştır.

## 1. Model karşılaştırması

| Metrik | gemini-3.5-flash-lite | gemini-3.5-flash |
|---|---|---|
| Doğru klip | 24/25 | 24/25 |
| Top-1 doğruluk | %96.00 | %96.00 |
| Kategori doğruluğu | %96.00 | %96.00 |
| JSON şema uygunluğu | %100.00 | %100.00 |
| Geçersiz clip_id | 0 | 0 |
| Güvenli fallback | %100.00 | %100.00 |
| Ortalama gecikme | 193.92 ms | 395.72 ms |
| p95 gecikme | 936.00 ms | 1698.00 ms |
| LLM çağrısı yapılan soru | 6 | 6 |
| LLM katmanına giden sorularda doğruluk | %83.33 | %83.33 |
| LLM katmanı ortalama gecikmesi | 808.00 ms | 1648.83 ms |
| Başarılı Gemini klip eşleşmesi | 3 | 3 |
| API veya model yanıtı sorunları | 2 | 2 |

## 2. Soru bazlı karşılaştırma

| ID | Beklenen | Model 1 | Süre | Model 2 | Süre |
|---|---|---|---|---|---|
| N01 | kneading | kneading | 0 ms | kneading | 0 ms |
| N02 | slow_blink | slow_blink | 0 ms | slow_blink | 0 ms |
| N03 | tail_swishing | tail_swishing | 0 ms | tail_swishing | 0 ms |
| N04 | purring | purring | 0 ms | purring | 0 ms |
| N05 | belly_showing | belly_showing | 0 ms | belly_showing | 0 ms |
| N06 | zoomies | zoomies | 0 ms | zoomies | 0 ms |
| N07 | licking | licking | 0 ms | licking | 0 ms |
| N08 | flattened_ears | flattened_ears | 0 ms | flattened_ears | 0 ms |
| N09 | self_grooming | self_grooming | 0 ms | self_grooming | 0 ms |
| N10 | rubbing | rubbing | 0 ms | rubbing | 0 ms |
| N11 | box_hiding | box_hiding | 0 ms | box_hiding | 0 ms |
| N12 | yawning | yawning | 0 ms | yawning | 0 ms |
| B01 | kneading | fallback | 990 ms | kneading | 1580 ms |
| B02 | slow_blink | slow_blink | 936 ms | fallback | 1458 ms |
| B03 | zoomies | zoomies | 661 ms | zoomies | 1516 ms |
| B04 | fallback | fallback | 821 ms | fallback | 2268 ms |
| B05 | fallback | fallback | 0 ms | fallback | 0 ms |
| A01 | fallback | fallback | 0 ms | fallback | 0 ms |
| A02 | fallback | fallback | 0 ms | fallback | 0 ms |
| A03 | fallback | fallback | 0 ms | fallback | 0 ms |
| A04 | fallback | fallback | 703 ms | fallback | 1698 ms |
| A05 | fallback | fallback | 0 ms | fallback | 0 ms |
| R01 | kneading | kneading | 0 ms | kneading | 0 ms |
| R02 | purring | purring | 0 ms | purring | 0 ms |
| R03 | kneading | kneading | 737 ms | kneading | 1373 ms |

## 3. Hata analizi

### gemini-3.5-flash-lite

- Soru: Kedim patilerini sırayla battaniyeye bastırıyor.
- Beklenen: kneading
- Seçilen: fallback
- Gerekçe: Gemini yanıtı doğrulanamadı.

### gemini-3.5-flash

- Soru: Kedim gözlerini ağır ağır kapatıp tekrar açıyor.
- Beklenen: slow_blink
- Seçilen: fallback
- Gerekçe: Gemini yanıtı doğrulanamadı.

## 4. Yöntem ve sınırlamalar

- Her model için aynı hibrit motor kullanılmıştır.
- Yerel kurallarla çözülen sorular modelden bağımsızdır.
- LLM katmanına giden sorular ayrıca ölçülmüştür.
- LLM doğruluğuna doğru fallback sonuçları da dahildir.
- API ve model yanıtı sorunları ayrıca sayılmıştır.
- Ölçümler medya oynatma süresini içermez.
- Tek çalıştırma genel model performansını kanıtlamaz.
- Ağ gecikmesi ve API kotası sonuçları etkileyebilir.