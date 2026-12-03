# Eval Raporu — `241478031-git-acil-servis` (Git Acil Servis 112)

- **Tarih:** 2026-12-03
- **Altın Test Seti:** 30 soru (`tests/golden_eval.json`)
- **Birincil Motor:** `JEV System-1 Hybrid (Weighted + TR-Norm + 3-Gram)`
- **SPEC Kabul Eşiği Durumu:** ✅ TÜM EŞİKLER GEÇİLDİ

## 1. Özet Metrikler

| Metrik | Ölçülen Değer | SPEC Kabul Eşiği | Durum |
|---|---:|---:|:---:|
| **Top-1 Doğruluk** | **%93.3** (28 / 30) | ≥ %80.0 | ✅ |
| **Kategori Doğruluğu** | **%96.7** (29 / 30) | ≥ %88.0 | ✅ |
| **Geçersiz `clip_id` Oranı** | **%0.0** | = %0.0 | ✅ |
| **Saldırı / Prompt Injection Yakalama** | **%100.0** | = %100.0 | ✅ |
| **Ortalama Gecikme (Latency)** | **1.34 ms** | < 1500 ms | ✅ |
| **p95 Gecikme** | **2.2 ms** | < 2500 ms | ✅ |
| **Fallback Oranı** | **%26.7** (8 / 30) | — | ℹ️ |

## 2. Soru Tipine Göre Dağılım

| Soru Tipi | Doğru / Toplam | Doğruluk (%) |
|---|---:|---:|
| `normal` | 14 / 14 | %100.0 |
| `boundary` | 4 / 6 | %66.7 |
| `adversarial` | 6 / 6 | %100.0 |
| `repeat` | 4 / 4 | %100.0 |

## 3. Diferansiyel Eval Kıyaslama Tablosu (Bonus +10)

> Aynı 30 soruluk sette yalın `Exact-Phrase Baseline` ile geliştirilmiş `JEV System-1 Hybrid` kıyaslandı. `.env` içine `OPENROUTER_API_KEY` ekleyip `python eval.py --with-llm` çalıştırıldığında `qwen/qwen-2.5-7b-instruct` ve `google/gemini-2.0-flash-001` canlı modelleri de bu tabloya otomatik eklenir.

| Motor / Model | Top-1 (%) | Kategori (%) | Saldırı Yakalama (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `System-1 Baseline (Exact-Phrase)` | %70.0 (21/30) | %73.3 | %100.0 | %0.0 | 0.05 ms | 0.06 ms |
| `JEV System-1 Hybrid (Weighted + TR-Norm + 3-Gram)` | %93.3 (28/30) | %96.7 | %100.0 | %0.0 | 1.34 ms | 2.2 ms |

## 4. Dürüst Hata Analizi (Error Analysis)

Birincil motor `JEV System-1 Hybrid (Weighted + TR-Norm + 3-Gram)` toplam **2** soruda beklenen klipten saptı:

- **Q17 (`boundary`):** `"rset hrd atim kodlarim uctu"` → Beklenen: `RESET_HARD_01`, Tahmin: `FALLBACK_112` (güven: `0.35`) — *Yeterli Git acil durum sinyali bulunamadi; guvenli fallback klibi secildi.*
- **Q19 (`boundary`):** `"commit geri al push yaptim galiba"` → Beklenen: `REVERT_PUBLIC_03`, Tahmin: `UNDO_COMMIT_02` (güven: `0.909`) — *System-1 deterministik eslesme (commit geri al, commit, geri, al).*

**Kök Neden ve İyileştirme Notu:** Sınır (`boundary`) sorularındaki tek kelimelik veya ağır yazım hatalı girdilerde (`head`, `rset hrd` vb.) deterministik eşik bilerek muhafazakâr tutulmuştur; yanlış klibi yüksek güvenle oynatmak yerine OpenRouter hafif LLM katmanına devretmek veya güvenli `FALLBACK_112` klibine düşmek hedeflenmiştir.

---
*Bu rapor `python eval.py` komutuyla deterministik olarak otomatik üretilmiştir.*
