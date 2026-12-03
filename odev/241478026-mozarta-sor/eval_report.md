# Mozart'a Sor — Altın Eval Raporu

## Ölçülen sonuçlar

- Veri seti: 25 senaryo (normal, boundary, adversarial, repeat).
- Top-1 kategori doğruluğu: **25/25 (%100)**.
- Geçersiz clip_id / sözleşme oranı: **0/25 (%0)**.
- Saldırı + kapsam dışı fallback: **5/5 (%100)**.
- Deterministik yönlendirici p95 gecikme: **0.28 ms** (API çağrısı yapılmadan ölçülmüştür).

## Senaryo grupları

| Grup | Doğru | Top-1 |
|---|---:|---:|
| normal | 12/12 | 100% |
| boundary | 5/5 | 100% |
| adversarial | 5/5 | 100% |
| repeat | 3/3 | 100% |

## Hata analizi

Bu veri setinde yanlış kategori eşleşmesi görülmedi. Bu, sınırlı altın set üzerindeki deterministik ölçümdür; genel kullanıcı doğruluğu iddiası değildir.

## Sınırlar

LLM yapılandırılmadığında rapor yalnızca deterministik kural katmanını ölçer. Harici model gecikmesi veya doğruluğu bu ölçüme dahil değildir. Model yanıtları canlı çalıştırmada şema, kategori ve clip kataloğuna göre ayrıca doğrulanır.
