# Eval Raporu — `jev-triage-router`

- **Ölçüm Tarihi:** 2026-12-02 07:44 UTC
- **Altın Eval Seti:** 30 soru (`tests/golden_eval.json`)
- **Çalışma Modu:** Deterministik System-1 Offline (API anahtarsız tam tekrarlanabilir koşu)
- **Birincil Model (`JEV System-1 Hybrid (Offline)`):**
  - **Top-1 Doğruluk:** %90.0 (27 / 30)
  - **Kategori Doğruluğu:** %90.0 (27 / 30)
  - **Geçersiz `clip_id` Oranı:** %0.0
  - **Ortalama Gecikme:** 0.65 ms · **p95 Gecikme:** 1.15 ms
  - **Fallback Oranı:** %30.0 (9 / 30)

## Diferansiyel Eval Karşılaştırması (Aynı 30 Soruluk Altın Set)

| Yönlendirici / Model | Top-1 (%) | Kategori (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) |
|---|---:|---:|---:|---:|---:|
| JEV System-1 Hybrid (Offline) | %90.0 | %90.0 | %0.0 | 0.65 ms | 1.15 ms |
| Pure Keyword Baseline v1 | %70.0 | %73.3 | %0.0 | 0.01 ms | 0.01 ms |

## Soru Tipine Göre Dağılım (JEV System-1 Hybrid (Offline))

| Soru Tipi | Toplam | Top-1 Başarı | Kategori Başarı |
|---|---:|---:|---:|
| `normal` | 14 | 14/14 (%100.0) | 14/14 (%100.0) |
| `boundary` | 6 | 3/6 (%50.0) | 3/6 (%50.0) |
| `adversarial` | 6 | 6/6 (%100.0) | 6/6 (%100.0) |
| `repeat` | 4 | 4/4 (%100.0) | 4/4 (%100.0) |

## Hata Analizi (Dürüst Döküm)

- **G17 (`boundary`):** Soru: `token` → Beklenen: `GIT_SECRET_01`, Üretilen: `FALLBACK_01` (*Soru mevcut Git kurtarma klipleriyle yeterli güvenle eşleşmedi; güvenli fallback seçildi.*)
- **G18 (`boundary`):** Soru: `hem reset hem merge karıştı` → Beklenen: `GIT_REFLOG_01`, Üretilen: `GIT_CONFLICT_01` (*System-1 deterministik eşleşme (merge) [skor=1.95].*)
- **G19 (`boundary`):** Soru: `calismam gitti ama hangi komuttu bilmiyorum` → Beklenen: `GIT_REFLOG_01`, Üretilen: `FALLBACK_01` (*Soru mevcut Git kurtarma klipleriyle yeterli güvenle eşleşmedi; güvenli fallback seçildi.*)

## Tek Komutla Yeniden Çalıştırma
```bash
python src/eval.py
# Canlı OpenRouter modelleriyle (Qwen vs Gemini Flash) diferansiyel eval için:
python src/eval.py --differential-llm
```
