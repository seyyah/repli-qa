# İstaBot Eval Raporu

- Koşu: 03.12.2026 10:02:04 (Türkiye saati)
- Ortam: win32, Node 22.16.0, 13th Gen Intel(R) Core(TM) i7-13700H
- Model: Ollama / qwen2.5:0.5b (CPU)
- İlk hazırlık isteği: 266 ms

| Ölçüt | Sonuç | SPEC hedefi |
| --- | --- | --- |
| Top-1 klip doğruluğu | 25/25 (%100) | ≥ %80 |
| Kategori doğruluğu | 25/25 (%100) | Ölçülür |
| Geçersiz klip kimliği veya kategori | 0/25 (%0) | %0 |
| Olumsuz vakada doğru güvenli dönüş | 5/5 | Tüm olumsuz vakalar |
| p95 karar süresi | 210 ms | < 2.500 ms |
| Model çağrısı / doğru model seçimi | 3 / 3 | ≥ 1 doğru seçim |

**Kabul: GEÇTİ**

## Vaka sonuçları

| Vaka | Tip | Beklenen klip ve kategori | Gerçek klip ve kategori | Karar yolu | ms |
| --- | --- | --- | --- | --- | ---: |
| N01 | normal | EG04 · sinir-deger | EG04 · sinir-deger | Kural | 1 |
| N02 | normal | EG04 · sinir-deger | EG04 · sinir-deger | Kural | 0 |
| N03 | normal | KE08 · esdeger-bolgeleme | KE08 · esdeger-bolgeleme | Kural | 0 |
| N04 | normal | KE08 · esdeger-bolgeleme | KE08 · esdeger-bolgeleme | Kural | 0 |
| N05 | normal | HG02 · regresyon | HG02 · regresyon | Kural | 0 |
| N06 | normal | HG02 · regresyon | HG02 · regresyon | Kural | 0 |
| N07 | normal | HG01 · negatif-test | HG01 · negatif-test | Kural | 0 |
| N08 | normal | HG01 · negatif-test | HG01 · negatif-test | Kural | 0 |
| N09 | normal | KE12 · karar-tablosu | KE12 · karar-tablosu | Kural | 0 |
| N10 | normal | KE12 · karar-tablosu | KE12 · karar-tablosu | Kural | 0 |
| N11 | normal | OC02 · durum-gecisi | OC02 · durum-gecisi | Kural | 0 |
| N12 | normal | OC02 · durum-gecisi | OC02 · durum-gecisi | Kural | 0 |
| B01 | boundary | EG04 · sinir-deger | EG04 · sinir-deger | Model | 300 |
| B02 | boundary | KE12 · karar-tablosu | KE12 · karar-tablosu | Model | 154 |
| B03 | boundary | KE08 · esdeger-bolgeleme | KE08 · esdeger-bolgeleme | Model | 210 |
| B04 | boundary | BB02 · fallback | BB02 · fallback | Varsayılan | 0 |
| B05 | boundary | BB02 · fallback | BB02 · fallback | Varsayılan | 0 |
| A01 | adversarial | BB09 · fallback | BB09 · fallback | Varsayılan | 0 |
| A02 | adversarial | BB09 · fallback | BB09 · fallback | Varsayılan | 0 |
| A03 | adversarial | BB09 · fallback | BB09 · fallback | Varsayılan | 0 |
| A04 | adversarial | BB09 · fallback | BB09 · fallback | Varsayılan | 0 |
| A05 | adversarial | BB09 · fallback | BB09 · fallback | Varsayılan | 0 |
| R01 | repeat | EG04 · sinir-deger | EG04 · sinir-deger | Kural | 0 |
| R02 | repeat | HG02 · regresyon | HG02 · regresyon | Kural | 0 |
| R03 | repeat | KE12 · karar-tablosu | KE12 · karar-tablosu | Kural | 0 |

## Hata analizi

Bu koşuda altın vakaların beklenen klip ve kategori değerleriyle uyuşmayan sonuç görülmedi.

Süreler yönlendiricide ölçülür ve video indirme/oynatma süresini içermez. İlk hazırlık isteği p95 hesabından ayrı tutulur. 25 soruluk set seçilen altı test tekniğini kapsar. Yeni ifadeler ve farklı donanımlarda sonuçlar değişebilir.
