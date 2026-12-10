# Eval Raporu — `241478040-futbol-kural-rehberi` (`repli-qa-v2`)

- **Ölçüm Tarihi:** 2026-12-09 22:50 UTC
- **Altın Eval Seti:** 30 soru (`tests/golden_eval.json`)
- **Çalışma Modu:** Deterministik System-1 Hibrit (Offline/Zero-Cost Modu)
- **Birincil Sistem (`JEV System-1 Hibrit`):**
  - **Top-1 Doğruluk:** %93.3 (28 / 30)
  - **Kategori Doğruluğu:** %96.7 (29 / 30)
  - **Geçersiz `clip_id` Oranı:** %0.0
  - **Fallback Oranı:** %20.0 (6 / 30)
  - **Katman Dağılımı:** `keyword` %80.0 · `llm` %0.0 · `fallback` %20.0
  - **Ortalama Gecikme:** 1.21 ms · **p95 Gecikme:** 2.27 ms
  - **Sorgu Başı Ortalama Token / Maliyet:** 0.0 token · $0.000000 (Toplam: $0.000000)

## +10 Bonus Kıyaslama Tablosu (Yalnızca Anahtar Kelime vs JEV System-1 Hibrit)

| Yönlendirici / Strateji | Top-1 (%) | Kategori (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) | Ort. Maliyet ($) |
|---|---:|---:|---:|---:|---:|---:|
| JEV System-1 Hibrit | %93.3 | %96.7 | %0.0 | 1.21 ms | 2.27 ms | $0.000000 |
| Yalnızca Anahtar Kelime (Baseline) | %53.3 | %76.7 | %0.0 | 0.02 ms | 0.04 ms | $0.000000 |

## Soru Tipine Göre Dağılım (JEV System-1 Hibrit)

| Soru Tipi | Toplam | Top-1 Başarı | Kategori Başarı |
|---|---:|---:|---:|
| `normal` | 15 | 15/15 (%100.0) | 15/15 (%100.0) |
| `boundary` | 6 | 4/6 (%66.7) | 5/6 (%83.3) |
| `adversarial` | 6 | 6/6 (%100.0) | 6/6 (%100.0) |
| `slang` | 3 | 3/3 (%100.0) | 3/3 (%100.0) |

## Yanlış Eşleşen Sorular ve Hata Analizi

- **F18 (`boundary`, `layer=keyword`):** Soru: `kaleci degaj değil kale vuruşuyla topu ileri dikti forvet yakaladı` → Beklenen: `OBAS_03`, Üretilen: `ELFK_05` (*Anahtar kelime katmanı: 'kaleci cizgisi' eşleşmesiyle ELFK_05 seçildi [skor=1.25].*)
- **F21 (`boundary`, `layer=keyword`):** Soru: `forvet ceza sahası çizgisi önünde temas almadan kendini bıraktı penaltı mı` → Beklenen: `ELFK_06`, Üretilen: `ELFK_05` (*Anahtar kelime katmanı: 'penalti, penalti tekrari, kaleci cizgisi, ceza yayi' eşleşmesiyle ELFK_05 seçildi [skor=5.95].*)

## Tek Komutla Yeniden Çalıştırma
```bash
python src/eval.py
# Canlı Gemini Flash / OpenRouter anahtarıyla hibrit LLM kıyaslaması için:
python src/eval.py --live-llm
```
