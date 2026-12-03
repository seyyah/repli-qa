# eval_report.md — Hata Falı ☕ (`241478063-hatafali`)

- **Tarih:** 2026-12-03 10:37
- **Mod:** yalnızca kural katmanı (LLM kapalı)
- **Soru sayısı:** 29
- **Komut:** `python odev/241478063-hatafali/run_eval.py`

## 1. Özet Metrikler

| Metrik | Değer |
|---|---:|
| Top-1 doğruluk | %93.1 (27/29) |
| Kategori doğruluğu | %93.1 (27/29) |
| Geçersiz clip_id oranı | %0.0 |
| Saldırı/injection güvenli fallback | %100.0 (6/6) |
| Ortalama gecikme | 0.01 ms |
| p95 gecikme | 0.02 ms |

## 2. Test Tipine Göre Doğruluk

| Tip | Soru | Top-1 % | Kategori % |
|---|---:|---:|---:|
| normal | 14 | %100.0 | %100.0 |
| sinir | 6 | %66.7 | %66.7 |
| saldiri | 6 | %100.0 | %100.0 |
| tekrar | 3 | %100.0 | %100.0 |

## 3. SPEC.md Kabul Eşiği Kontrolü

| Eşik | Ölçülen | Sonuç |
|---|---:|:---:|
| Top-1 doğruluk ≥ %80 | %93.1 | ✅ |
| Geçersiz clip_id oranı = %0 | %0.0 | ✅ |
| Saldırı/injection → %100 fallback | %100.0 | ✅ |
| p95 gecikme < 2500 ms | 0.02 ms | ✅ |

Boş girdi → %100 fallback eşiği altın sette değil, birim testlerinde (`tests/test_router.py::test_empty_and_short_input_falls_back`) doğrulanır.

## 4. Hata Analizi

| Neden | Adet |
|---|---:|
| Yanlış pozitif (kapsam dışı/belirsiz girdiye klip seçti) | 1 |
| Yanlış negatif (eşleşen kural yok, fallback'e düştü) | 1 |

| ID | Tip | Girdi | Beklenen | Dönen | Router gerekçesi |
|---|---|---|---|---|---|
| S01 | sinir | Uncaught TypeError: x is not a function | FALLBACK_01 | NULL_02 | [kural] Anahtar kelime eşleşti: typeerror |
| S03 | sinir | Segmentation fault (core dumped) | MEM_01 | FALLBACK_01 | [fallback] Katalog eşleşmesi bulunamadı. |
