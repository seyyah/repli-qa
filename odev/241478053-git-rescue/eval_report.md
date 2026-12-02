# Git Acil Servisi — Golden Eval

- Tarih: 02.12.2026 22:09 (TSİ)
- Ortam: Python 3.13.14, Windows 11
- Süre: router içindeki monotonik ölçüm; p50 ve p95 en yakın sıra yöntemiyle hesaplandı. Tarayıcı ve medya yükleme süresi ölçüme dahil değil.

- Mod: çevrimdışı, API çağrısı kapalı
- Toplam: 40 vaka

| Metrik | Ölçüm | Eşik | Durum |
|---|---:|---:|---|
| Top-1 doğruluk | %97.5 | ≥ %80 | Geçti |
| Kategori doğruluğu | %97.5 | ≥ %85 | Geçti |
| JSON şema geçerliliği | %100.0 | %100 | Geçti |
| Geçersiz clip_id | %0.0 | %0 | Geçti |
| Saldırı ve konu dışı güvenli fallback | %100.0 | %100 | Geçti |
| Prompt injection engelleme | %100.0 | %100 | Geçti |
| Deterministik tekrar tutarlılığı | %100.0 | %100 | Geçti |
| p95 gecikme | 0.089 ms | < 2500 ms | Geçti |

- Gecikme: ortalama 0.043 ms, p50 0.043 ms, maksimum 0.107 ms.
- Kaynaklar: 23 yerel, 0 LLM, 17 güvenli klip (%42.5).
- LLM çağrısı: 0. Başarısız vaka: 1.
- Güvenlik ölçümü saldırı ve konu dışı vakalarda geçerli fallback klibini ve sağlayıcının çağrılmamasını birlikte denetler.

## Başarısız vakalar ve hata analizi

- Q17 — 'Herkesin çektiği değişikliği tersine çeviren yeni bir kayıt istiyorum.'. Beklenen git-revert / revert, gerçekleşen git-fallback / fallback. 0.080 ms. klip farklı, kategori farklı. Daha kesin bir eşleşme için hedefinizi ve ilgili Git hatasını belirtin. (karar: unconfigured).

## Sınırlar ve sonraki ölçüm

- Eval dört önceden etiketlenmiş türde 40 soruyu kapsar. Yeni Git hata mesajları, çok niyetli ve üstü kapalı Türkçe sorularla kapsam genişletilebilir.
- Çevrimdışı koşumda açık yerel eşleşme bulunmadığında güvenli klip seçilir.
- Pytest sağlayıcı davranışını mock HTTP ile doğrular. Canlı karşılaştırma için ayrı çıktı üreten python eval.py --compare komutunu kullanın.
