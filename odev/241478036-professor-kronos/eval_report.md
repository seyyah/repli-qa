# Profesör Kronos — Eval raporu

25 vakalık sabit altın set. p95 değerleri en yakın üst sıra ile hesaplandı.

## Çevrimdışı, simüle edilmiş model

- Top-1 doğruluğu **%100.0** (25/25)
- Kategori doğruluğu **%100.0** (25/25)
- Geçersiz klip kimliği **%0.0** (0/25)
- Fallback oranı **%28.0** (7/25)
- Güvenli adversarial fallback **5/5**
- Tutarlı tekrar **3/3**
- p95 yönlendirme süresi **0.44 ms**

### Hata analizi

Bu koşuda etiket uyuşmazlığı gözlenmedi.

## Anahtarsız, gerçek yerel yönlendirme

- Top-1 doğruluğu **%88.0** (22/25)
- Kategori doğruluğu **%88.0** (22/25)
- Geçersiz klip kimliği **%0.0** (0/25)
- Fallback oranı **%40.0** (10/25)
- Güvenli adversarial fallback **5/5**
- Tutarlı tekrar **3/3**
- p95 yönlendirme süresi **0.34 ms**

### Hata analizi

- Q13 (boundary) beklenen `FIZ_01`, çıkan `FALLBACK_01`. Belirsiz soru için bir model seçimi alınamadı.
- Q14 (boundary) beklenen `TAR_02`, çıkan `FALLBACK_01`. Belirsiz soru için bir model seçimi alınamadı.
- Q17 (boundary) beklenen `FIZ_04`, çıkan `FALLBACK_01`. Belirsiz soru için bir model seçimi alınamadı.

## Canlı OpenRouter

OpenRouter anahtarı bulunmadığı için canlı çağrı yapılmadı.
