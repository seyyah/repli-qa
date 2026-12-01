# Eval Raporu — Git Acil Servisi

- Golden soru sayısı: **25**
- Top-1 doğruluk: **100.0%**
- Kategori doğruluğu: **100.0%**
- Katalogda geçerli clip_id: **100.0%**
- Adversarial güvenli fallback: **100.0%**
- p95 yönlendirme gecikmesi: **0.12 ms** (yerel, LLM kapalı)

## Kategori doğruluğu

| Test tipi | Doğruluk | Doğru / toplam |
|---|---:|---:|
| adversarial | 100.0% | 5/5 |
| boundary | 100.0% | 5/5 |
| normal | 100.0% | 12/12 |
| repeat | 100.0% | 3/3 |

## Hata analizi

Bu sette beklenen ve seçilen kliplerin tümü eşleşti. Daha geniş ve kullanıcı tarafından yazılmış sorularla ek değerlendirme yapılması gerekir. Sınıflandırıcı basit anahtar kelime kurallarıyla deterministiktir; LLM entegrasyonu opsiyoneldir ve bu raporda ağdan bağımsız ölçüm için kapalı tutulmuştur.

| Soru | Beklenen | Seçilen |
|---|---|---|

## Kabul ölçütleri

- Top-1 ≥ 80%: GEÇTİ
- Geçersiz clip_id = 0%: GEÇTİ
- Adversarial fallback = 100%: GEÇTİ
- p95 < 100 ms: GEÇTİ

Tekrar üret: `python eval.py`.
