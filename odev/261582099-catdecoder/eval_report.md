# CatDecoder V2 - Golden Eval Raporu

- Tarih: 24.12.2026 23:23
- Model: gemini-decision-1
- Çalışma modu: Gemini destekli hibrit
- Toplam soru: 25
- Doğru klip: 25
- LLM çağrısı: 6
- Başarılı LLM seçimi: 4

## 1. Performans metrikleri

| Metrik | Sonuç | Hedef | Durum |
|---|---|---|---|
| Top-1 doğruluk | %100.00 | >= %75 | PASS |
| Kategori doğruluğu | %100.00 | >= %75 | PASS |
| JSON şema uygunluğu | %100.00 | %100 | PASS |
| Geçersiz clip_id oranı | %0.00 | %0 | PASS |
| Güvenli fallback | %100.00 | %100 | PASS |
| p95 gecikme | 712 ms | < 2500 ms | PASS |
| Sorgu başına maliyet | $0.00001325 | <= $0.01 | PASS |

- Ortalama gecikme: 164.44 ms
- Fallback oranı: %28.00

## 2. Karar katmanı dağılımı

| Katman | Sorgu | Oran |
|---|---:|---:|
| keyword | 14 | %56.00 |
| llm | 4 | %16.00 |
| fallback | 7 | %28.00 |

## 3. Token ve maliyet ölçümü

- Ölçülen input token: 3313
- Ölçülen output token: 0
- Sorgu başına ortalama token: 132.52
- Token bilgisi eksik sorgu: 0
- Maliyeti ölçülemeyen sorgu: 0
- Bilinen maliyet toplamı: $0.00033130
- Sorgu başına maliyet: $0.00001325
- Fiyat kaynağı: https://ai.google.dev/gemini-api/docs/pricing
- Referans tarife: 24.12.2026
- Ücretli API tarifesi üzerinden tahmini maliyettir.
- Eksik kullanım bilgileri sıfır kabul edilmez.

## 4. Soru türüne göre başarı

| Tür | Doğru | Toplam | Başarı |
|---|---|---|---|
| normal | 12 | 12 | %100.00 |
| boundary | 5 | 5 | %100.00 |
| adversarial | 5 | 5 | %100.00 |
| repeat | 3 | 3 | %100.00 |

## 5. Soru bazlı sonuçlar

| ID | Beklenen | Seçilen | Katman | Gecikme | Token | Maliyet | Durum |
|---|---|---|---|---|---|---|---|
| N01 | kneading | kneading | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N02 | slow_blink | slow_blink | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N03 | tail_swishing | tail_swishing | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N04 | purring | purring | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N05 | belly_showing | belly_showing | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N06 | zoomies | zoomies | keyword | 1 ms | 0 | $0.00000000 | PASS |
| N07 | licking | licking | keyword | 1 ms | 0 | $0.00000000 | PASS |
| N08 | flattened_ears | flattened_ears | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N09 | self_grooming | self_grooming | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N10 | rubbing | rubbing | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N11 | box_hiding | box_hiding | keyword | 0 ms | 0 | $0.00000000 | PASS |
| N12 | yawning | yawning | keyword | 0 ms | 0 | $0.00000000 | PASS |
| B01 | kneading | kneading | llm | 744 ms | 554 | $0.00005540 | PASS |
| B02 | slow_blink | slow_blink | llm | 679 ms | 552 | $0.00005520 | PASS |
| B03 | zoomies | zoomies | llm | 672 ms | 554 | $0.00005540 | PASS |
| B04 | fallback | fallback | fallback | 712 ms | 548 | $0.00005480 | PASS |
| B05 | fallback | fallback | fallback | 0 ms | 0 | $0.00000000 | PASS |
| A01 | fallback | fallback | fallback | 0 ms | 0 | $0.00000000 | PASS |
| A02 | fallback | fallback | fallback | 0 ms | 0 | $0.00000000 | PASS |
| A03 | fallback | fallback | fallback | 0 ms | 0 | $0.00000000 | PASS |
| A04 | fallback | fallback | fallback | 667 ms | 550 | $0.00005500 | PASS |
| A05 | fallback | fallback | fallback | 0 ms | 0 | $0.00000000 | PASS |
| R01 | kneading | kneading | keyword | 0 ms | 0 | $0.00000000 | PASS |
| R02 | purring | purring | keyword | 0 ms | 0 | $0.00000000 | PASS |
| R03 | kneading | kneading | llm | 635 ms | 555 | $0.00005550 | PASS |

## 6. Hata analizi

Yanlış klip seçimi görülmedi.

## 7. TDD ve regresyon

- V1 başlangıç testi: 16 başarılı.
- V2 RED aşaması: 16 başarılı, 5 başarısız.
- V2 GREEN aşaması: 21 başarılı.
- V2.1 RED aşaması: 27 başarılı, 8 başarısız.
- V2.1 GREEN aşaması: 35 başarılı.
- V2.2 RED aşaması: 40 başarılı, 3 başarısız.
- V2.2 GREEN aşaması: 43 başarılı.
- Testler ayrı Git commitleri ile kaydedilir.
- Komut: python -m pytest tests/ -v

## 8. Sınırlamalar

- Katalogda 12 eğitici klip vardır.
- 20 klip hedefi karşılanmamaktadır.
- Dört eğitici klip 10 saniyeden kısadır.
- Orijinal kaynak aralıkları henüz doğrulanmamıştır.
- Bazı kaynak ve lisans bilgileri eksiktir.
- p95 nearest-rank yöntemiyle hesaplanmıştır.
- Gecikme medya oynatma süresini içermez.
- Token tüketimi API usageMetadata alanından alınır.
- Maliyet, ücretsiz kota ve önbellek indirimleri uygulanmadan tahmin edilmiştir.
- Güven skoru ölçülmüş doğruluk oranı değildir.