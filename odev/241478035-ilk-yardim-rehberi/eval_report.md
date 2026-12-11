# Eval Raporu — Temel İlk Yardım Rehberi (`repli-qa v2`)

- Altın set soru sayısı: **28** (`tests/golden_eval.json`)
- Top-1 doğruluk: **100.0%**
- Geçersiz `clip_id` oranı: **0.0%**
- Genel fallback oranı: **21.4%** · Adversarial / alan dışı fallback: **100.0%**
- Katman dağılımı: `keyword=22`, `llm=0`, `fallback=6`
- Ortalama gecikme: **0.36 ms** · p95 gecikme: **0.53 ms**
- Token kullanımı: **0** prompt + **0** completion · Sorgu başı maliyet: **$0.000000**

## Bonus Kıyaslama: Sadece Anahtar Kelime vs 2 Aşamalı Hibrit Karar Motoru

| Yönlendirici | Top-1 Doğruluk | Geçersiz ID | Ort. Gecikme | p95 Gecikme | Katmanlar (K/L/F) | Sorgu Başı Maliyet |
|---|---:|---:|---:|---:|---|---:|
| Yönlendirici A — Sadece Anahtar Kelime (Strict Tag Baseline) | **82.1%** | 0.0% | 0.03 ms | 0.05 ms | 18/0/10 | $0.000000 |
| Yönlendirici B — 2 Aşamalı Hibrit Karar Motoru (Decision v2) | **100.0%** | 0.0% | 0.36 ms | 0.53 ms | 22/0/6 | $0.000000 |

## Kategori Doğruluğu (2 Aşamalı Hibrit)

| Test Tipi | Doğruluk | Doğru / Toplam |
|---|---:|---:|
| adversarial | 100.0% | 5/5 |
| boundary | 100.0% | 6/6 |
| normal | 100.0% | 13/13 |
| typo_slang | 100.0% | 4/4 |

## Yanlış Eşleşen Sorular (Hata Analizi)

- **Hibrit Karar Motoru:** 28/28 soruda yanlış eşleşme yok.

**Taban yönlendirici (Sadece Anahtar Kelime) hata sayısı:** 5/28

| ID | Soru | Beklenen | Taban Seçimi |
|---|---|---|---|
| Q04 | Bebekte boğulma ve tam tıkanma durumunda sırt basısı nasıl yapılır? | `HEIMLICH_INFANT` | `HEIMLICH_ADULT` |
| Q12 | Elektrik çarpan kişiye akımı kesmeden dokunulur mu? | `ELECTRIC_SHOCK` | `FALLBACK_01` |
| Q25 | bogazina yemek kacti nefes alamiyo heimlik nasil yapilio | `HEIMLICH_ADULT` | `FALLBACK_01` |
| Q26 | burnum kaniyo kanka napiyim basimi geriye mi atim | `NOSEBLEED` | `FALLBACK_01` |
| Q27 | gunes carpmasi olmus sicaktan bayilcak gibi | `HEATSTROKE` | `FALLBACK_01` |

## Kabul Ölçütleri (`SPEC.md`)

- Top-1 ≥ %75: GEÇTİ (100.0%)
- Geçersiz `clip_id` = %0: GEÇTİ (0.0%)
- Prompt injection / adversarial fallback = %100: GEÇTİ (100.0%)
- p95 gecikme < 2500 ms: GEÇTİ (0.53 ms)
- Sorgu başı maliyet ≤ $0.01: GEÇTİ ($0.000000)

Tekrar üret: `python eval.py`.
