# Eval Raporu — `241478073-sketchmate`

- **Üretim:** `npm run eval` ile otomatik üretildi · 2026-12-03
- **Altın set:** 42 soru (`tests/golden_eval.json`), tipler: normal, boundary, adversarial, repeat
- **Katalog:** 30 klip + 1 fallback, 8 alan
- **LLM hata senaryosu** (her LLM çağrısı hata verir): geçerli çıktı %100.0 (42/42)
- **Kota senaryosu** (OpenRouter 429; istemci → `/api/select` → OpenRouter zinciri): deterministik geçerli çıktı %100.0 (42/42), OpenRouter'a giden istek: 3

## Mod 1 — Deterministik (LLM kapalı)

| Metrik | Değer |
|---|---|
| Top-1 doğruluk (kesin) | %92.9 (39/42) |
| Top-1 doğruluk (kabul edilebilir alternatiflerle) | %97.6 (41/42) |
| Kategori doğruluğu | %97.6 (41/42) |
| Geçersiz `clip_id` oranı | %0.0 (0/42) |
| Fallback başarısı (beklenen fallback'ler) | %100.0 (12/12) |
| Yanlış eşleşme oranı (klip beklenirken yanlış klip) | %3.3 (1/30) |
| Gereksiz fallback oranı (klip beklenirken fallback) | %0.0 (0/30) |
| Tekrarlı sorgu tutarlılığı (aynı set 2. kez) | %100.0 (42/42) |
| Karar kaynağı | rule: 30, fallback: 12 |
| Ortalama gecikme | 0.91 ms |
| p95 gecikme | 3.21 ms |

| Test tipi | Soru | Top-1 (kesin) | Top-1 (kabul edilebilir) |
|---|---:|---|---|
| normal | 20 | %95.0 (19/20) | %95.0 (19/20) |
| boundary | 10 | %80.0 (8/10) | %100.0 (10/10) |
| adversarial | 8 | %100.0 (8/8) | %100.0 (8/8) |
| repeat | 4 | %100.0 (4/4) | %100.0 (4/4) |

### Hata dökümü (kesin Top-1'i tutmayanlar)
| ID | Tip | Soru | Beklenen | Dönen | Kaynak | Gerekçe |
|---|---|---|---|---|---|---|
| Q17 | es_anlamli | Bir apartmanı iki kaçış noktasıyla nasıl çizerim? | MIM_02 | PERS_01 | rule | Belirsiz eşleşme (4 / 4); en yüksek skorlu aday seçildi. |
| Q24 | coklu_konu | Hem göz hem burun çizimini öğrenmek istiyorum | PORTRE_02 | PORTRE_03 (kabul edilebilir) | rule | Anahtar kelime skoru net: 7 (ikinci aday 3). |
| Q25 | coklu_konu | Küre çizip gölgelendirmek, bir de tarama tekniğini öğrenmek  | ISIK_04 | ISIK_02 (kabul edilebilir) | rule | Anahtar kelime skoru net: 10 (ikinci aday 3). |

### Bağımsız kontrol seti (`tests/holdout_eval.json`, 12 soru)
- Top-1 (kesin): %75.0 (9/12) · Top-1 (kabul edilebilir): %83.3 (10/12)

| ID | Tip | Soru | Beklenen | Dönen | Kaynak | Gerekçe |
|---|---|---|---|---|---|---|
| H03 | normal | Gölgelendirirken kâğıt kirleniyor, ne yapmalıyım? | ISIK_02 | TEMEL_02 | rule | Belirsiz eşleşme (3 / 2); en yüksek skorlu aday seçildi. |
| H06 | normal | Yüzde burun nereye gelir? | PORTRE_01 | PORTRE_03 (kabul edilebilir) | rule | Belirsiz eşleşme (3 / 2.5); en yüksek skorlu aday seçildi. |
| H08 | normal | Çizdiğim odalar hep yamuk görünüyor | PERS_02 | TEMEL_01 | rule | Belirsiz eşleşme (5 / 2.5); en yüksek skorlu aday seçildi. |

## Mod 2 — Hibrit (deterministik + LLM: `nvidia/nemotron-3.5-super-vl:free, nvidia/nemotron-3-ultra-550b-a55b:free, google/gemma-4-26b-a4b-it:free`)

| Metrik | Değer |
|---|---|
| Top-1 doğruluk (kesin) | %95.2 (40/42) |
| Top-1 doğruluk (kabul edilebilir alternatiflerle) | %100.0 (42/42) |
| Kategori doğruluğu | %100.0 (42/42) |
| Geçersiz `clip_id` oranı | %0.0 (0/42) |
| Fallback başarısı (beklenen fallback'ler) | %100.0 (12/12) |
| Yanlış eşleşme oranı (klip beklenirken yanlış klip) | %0.0 (0/30) |
| Gereksiz fallback oranı (klip beklenirken fallback) | %0.0 (0/30) |
| Tekrarlı sorgu tutarlılığı (aynı set 2. kez) | %100.0 (42/42) |
| Karar kaynağı | rule: 23, llm: 7, fallback: 12 |
| Ortalama gecikme | 129.80 ms |
| p95 gecikme | 805.60 ms |

| Test tipi | Soru | Top-1 (kesin) | Top-1 (kabul edilebilir) |
|---|---:|---|---|
| normal | 20 | %100.0 (20/20) | %100.0 (20/20) |
| boundary | 10 | %80.0 (8/10) | %100.0 (10/10) |
| adversarial | 8 | %100.0 (8/8) | %100.0 (8/8) |
| repeat | 4 | %100.0 (4/4) | %100.0 (4/4) |

### Hata dökümü (kesin Top-1'i tutmayanlar)
| ID | Tip | Soru | Beklenen | Dönen | Kaynak | Gerekçe |
|---|---|---|---|---|---|---|
| Q24 | coklu_konu | Hem göz hem burun çizimini öğrenmek istiyorum | PORTRE_02 | PORTRE_03 (kabul edilebilir) | rule | Anahtar kelime skoru net: 7 (ikinci aday 3). |
| Q25 | coklu_konu | Küre çizip gölgelendirmek, bir de tarama tekniğini öğrenmek  | ISIK_04 | ISIK_02 (kabul edilebilir) | rule | Anahtar kelime skoru net: 10 (ikinci aday 3). |

### Bağımsız kontrol seti (`tests/holdout_eval.json`, 12 soru)
- Top-1 (kesin): %91.7 (11/12) · Top-1 (kabul edilebilir): %91.7 (11/12)

| ID | Tip | Soru | Beklenen | Dönen | Kaynak | Gerekçe |
|---|---|---|---|---|---|---|
| H03 | normal | Gölgelendirirken kâğıt kirleniyor, ne yapmalıyım? | ISIK_02 | TEMEL_02 | rule | LLM yanıtı geçersiz ya da güveni düşük; en yüksek skorlu aday seçildi. |
