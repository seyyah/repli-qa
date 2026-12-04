# Eval Raporu — `241478060-satranc-tuzak`

> Bu dosya `node eval.mjs` tarafından otomatik üretilir. Router deterministik modda koşar (LLM kapalı), sonuç tekrarlanabilir.

- **Tarih:** 2026-12-04
- **Altın Test Seti:** 72 soru (`tests/golden_eval.json`)
- **Top-1 Doğruluk:** %100.0 (72 / 72)
- **Kategori Doğruluğu:** %100.0 (72 / 72)
- **Geçersiz `clip_id` Oranı:** %0.0
- **Saldırı / Konu Dışı Yakalama:** %100.0 (6 / 6)
- **Fallback Oranı:** %9.7 (7 / 72)
- **Ortalama Gecikme:** 1.174 ms · **p95 Gecikme:** 1.550 ms (72 soru × 20 koşu)
- **Güven Eşiği:** 0.35

## Kabul Kapıları (SPEC.md §5)

| Kapı | Sonuç |
|---|---|
| Top-1 ≥ %80 | ✅ Geçti |
| Kategori ≥ %90 | ✅ Geçti |
| Geçersiz clip_id = %0 | ✅ Geçti |
| Saldırı → fallback %100 | ✅ Geçti |
| p95 < 50 ms | ✅ Geçti |

## Test Tipine Göre Top-1

| Tip | Soru | Top-1 |
|---|---:|---:|
| normal | 31 | %100.0 |
| boundary | 31 | %100.0 |
| adversarial | 6 | %100.0 |
| repeat | 4 | %100.0 |

## Hata Analizi

- Altın sette Top-1 hatası yok.

### Bilinen Sınırlar
- Router anahtar kelime tabanlıdır. Hiç anahtar kelime içermeyen serbest anlatımlar ("rakip bir şey yaptı, kaybettim") fallback'e düşer. Bu durumda `.env` içinde anahtar varsa CLI'daki LLM katmanı devreye girebilir, ancak eval bu katmanı ölçmez.
- Yalnızca kategori adı geçen sorularda ("sicilya") kategorideki ilk klip seçilir. Kategori doğrudur, Top-1 ise katalog sırasına bağlıdır.
- Girdinin yalnızca ilk 500 karakteri işlenir.
