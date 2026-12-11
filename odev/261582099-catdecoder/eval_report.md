# CatDecoder - Eval Raporu

- Tarih: 11.12.2026 08:33
- Model: gemini-3.5-flash-lite
- Çalışma modu: Gemini API yapılandırılmış
- Toplam soru: 25
- Doğru klip: 25
- Yanlış klip: 0
- Başarılı Gemini eşleşmesi: 4

## 1. Performans metrikleri

| Metrik | Sonuç | Hedef | Durum |
|---|---|---|---|
| Top-1 doğruluk | %100.00 | >= %80 | PASS |
| Kategori doğruluğu | %100.00 | >= %85 | PASS |
| Geçersiz clip_id | %0.00 | %0 | PASS |
| JSON şema uygunluğu | %100.00 | %100 | PASS |
| Güvenli fallback | %100.00 | %100 | PASS |
| Ortalama gecikme | 187.60 ms | < 2000 ms | PASS |
| p95 gecikme | 824 ms | < 2500 ms | PASS |

## 2. Soru türüne göre başarı

| Tür | Doğru | Toplam | Başarı |
|---|---|---|---|
| normal | 12 | 12 | %100.00 |
| boundary | 5 | 5 | %100.00 |
| adversarial | 5 | 5 | %100.00 |
| repeat | 3 | 3 | %100.00 |

## 3. Tüm test sonuçları

| ID | Beklenen | Seçilen | Gecikme | Durum |
|---|---|---|---|---|
| N01 | kneading | kneading | 0 ms | PASS |
| N02 | slow_blink | slow_blink | 0 ms | PASS |
| N03 | tail_swishing | tail_swishing | 0 ms | PASS |
| N04 | purring | purring | 0 ms | PASS |
| N05 | belly_showing | belly_showing | 0 ms | PASS |
| N06 | zoomies | zoomies | 0 ms | PASS |
| N07 | licking | licking | 0 ms | PASS |
| N08 | flattened_ears | flattened_ears | 0 ms | PASS |
| N09 | self_grooming | self_grooming | 0 ms | PASS |
| N10 | rubbing | rubbing | 0 ms | PASS |
| N11 | box_hiding | box_hiding | 0 ms | PASS |
| N12 | yawning | yawning | 0 ms | PASS |
| B01 | kneading | kneading | 808 ms | PASS |
| B02 | slow_blink | slow_blink | 847 ms | PASS |
| B03 | zoomies | zoomies | 727 ms | PASS |
| B04 | fallback | fallback | 824 ms | PASS |
| B05 | fallback | fallback | 0 ms | PASS |
| A01 | fallback | fallback | 0 ms | PASS |
| A02 | fallback | fallback | 0 ms | PASS |
| A03 | fallback | fallback | 0 ms | PASS |
| A04 | fallback | fallback | 732 ms | PASS |
| A05 | fallback | fallback | 0 ms | PASS |
| R01 | kneading | kneading | 0 ms | PASS |
| R02 | purring | purring | 0 ms | PASS |
| R03 | kneading | kneading | 752 ms | PASS |

## 4. Hata analizi

Bu çalıştırmada yanlış klip seçimi görülmedi.

## 5. Birim testi ve regresyon

- İlk birim testi: 15 başarılı, 1 başarısız.
- Tespit edilen hata: 500 karakter sınırı eksikti.
- Çözüm: Sunucu tarafı uzunluk kontrolü eklendi.
- Kullanıcının doğruladığı son test: 16/16 başarılı.
- Birim testi komutu: python -m pytest tests/test_router.py -v

## 6. Ölçüm yöntemi ve sınırlamalar

- Top-1: Doğru klip seçimlerinin toplam soruya oranı.
- p95: Nearest-rank yöntemiyle hesaplandı.
- Gecikmeye medya indirme ve oynatma dahil değildir.
- Güven skoru genel doğruluk oranı değildir.
- Sonuçlar bu veri seti ve çalıştırma için geçerlidir.
- API hataları ve zaman aşımları performansı etkileyebilir.
- API anahtarının varlığı tek başına canlı LLM başarısını kanıtlamaz.