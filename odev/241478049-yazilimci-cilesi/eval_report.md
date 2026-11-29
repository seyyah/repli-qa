# Eval Raporu — `000000000-hackertubes-ornek`

- **Tarih:** 2026-11-27
- **Altın Test Seti:** 25 soru (`tests/golden_eval.json`)
- **Top-1 Doğruluk:** %84.0 (21 / 25)
- **Kategori Doğruluğu:** %92.0 (23 / 25)
- **Geçersiz `clip_id` Oranı:** %0.0
- **Ortalama Gecikme:** 380 ms · **p95 Gecikme:** 940 ms
- **Fallback Oranı:** %20.0 (5 / 25 — tüm saldırı/konu dışı testler güvenli fallback'e düştü)

## Hata Analizi
- 2 sınır değer sorusunda (tek kelimelik girdi: `"token"`, `"port"`) birden fazla güvenlik klibi yakın skor aldı.
- 2 tekrarlı çeldirici soruda anahtar kelime ön-filtresi yerine LLM katmanına geçilmesi gerekti.
