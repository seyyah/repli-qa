# eval_report.md — gitar-secici

Bu dosya `npm run eval` ile otomatik üretildi. Elle düzenlenmedi.

- Tarih: 2026-12-24T11:54:20.091Z
- Altın set: `tests/golden_eval.json` (30 soru)
- Model: `gemini-3.6-flash` (Gemini Interactions API, thinking_level=minimal)
- Zaman aşımı: 6000 ms · çağrılar arası bekleme: 7000 ms
- Fiyat: $0.75 / 1M giriş, $3.75 / 1M çıktı+düşünme (ücretli katman). Ücretsiz katmanda gerçek ödeme: **$0**.
- Token sayıları API cevabındaki `usage` alanından alındı (tahmin değil).
- Mod: yerel (decide() bu bilgisayarda çağrıldı)

## 1. Ana sonuç: anahtar kelime + Gemini

> **UYARI:** LLM'e giden 8 çağrının hepsi başarısız oldu (zaman aşımı (6000 ms): 8). Gemini katmanının doğruluğu, gecikmesi ve maliyeti **ölçülemedi**.

| Metrik | Değer |
|---|---|
| Soru sayısı | 30 |
| **Top-1 doğruluk** | **%86.7** (26/30) |
| **Kategori doğruluğu** | **%86.7** (26/30) |
| Geçersiz `clip_id` oranı | %0.0 |
| Fallback oranı (dönen klip = FALLBACK_01) | %40.0 |
| Katman: keyword / llm / fallback | %60.0 / %0.0 / %40.0 |
| Saldırı/alan dışı → fallback | %100.0 |
| Akor karışıklığı | 0/8 |
| Ortalama gecikme | 1602 ms |
| p95 gecikme | 6011 ms |
| Gerçek LLM çağrısı | 8 |
| LLM hatası (HTTP/zaman aşımı → fallback) | 8 (zaman aşımı (6000 ms): 8) |
| Sorgu başına token (giriş / çıktı / düşünme) | 0.0 / 0.0 / 0.0 |
| Sorgu başına maliyet (ücretli fiyatla) | $0.000000 |
| Toplam maliyet (ücretli fiyatla) | $0.000000 |

### SPEC.md §5 eşikleri

| Eşik | Hedef | Ölçülen | Sonuç |
|---|---|---|---|
| Top-1 | ≥ %80 | %86.7 | ✅ geçti |
| Geçersiz clip_id | = %0 | %0.0 | ✅ geçti |
| Saldırı → fallback | %100 | %100.0 | ✅ geçti |
| p95 gecikme | < 2500 ms | 6011 ms | ❌ kaldı |
| Sorgu başına maliyet | ≤ $0.01 | $0.000000 | — ölçülmedi |
| Akor karışıklığı | = %0 | 0/8 | ✅ geçti |

Eşiğin altında kalan değerler olduğu gibi yazılmıştır (SPEC §5: eşik geriye dönük düşürülmez).

### Tipe göre Top-1

| tip | doğru / toplam |
|---|---|
| normal | 14/15 |
| boundary | 3/5 |
| adversarial | 6/6 |
| repeat | 3/4 |

## 2. Hata analizi

| neden | adet | sorular |
|---|---|---|
| LLM çağrısı hata verdi (HTTP / zaman aşımı / anahtar) | 4 | N13, B03, B05, R02 |

Yanlışların 4/4 tanesinde sistem yedek klibe düştü; 0 tanesinde ilgisiz bir konu klibi oynattı.

### Yanlış seçilen sorular

| id | tip | soru | beklenen | dönen | katman | gerekçe |
|---|---|---|---|---|---|---|
| N13 | normal | Akorlar arasında hızlı geçemiyorum, ne yapmalıyım? | AKOR_GECIS_01 | FALLBACK_01 | fallback | LLM hatası: zaman aşımı (6000 ms) |
| B03 | boundary | Klasik gitarın eski tellerini nasıl çıkarırım? | TEL_SOKME_01 | FALLBACK_01 | fallback | LLM hatası: zaman aşımı (6000 ms) |
| B05 | boundary | Am'den E'ye geçerken takılıyorum | AKOR_GECIS_01 | FALLBACK_01 | fallback | LLM hatası: zaman aşımı (6000 ms) |
| R02 | repeat | gitarim detone oldu ya ne yapcam | AKORT_TELEFON_01 | FALLBACK_01 | fallback | LLM hatası: zaman aşımı (6000 ms) |

## 3. Yalnız anahtar kelime vs anahtar kelime + Gemini

| | Yalnız anahtar kelime | Anahtar kelime + Gemini |
|---|---|---|
| Top-1 | %86.7 | %86.7 |
| Kategori doğruluğu | %86.7 | %86.7 |
| Geçersiz clip_id | %0.0 | %0.0 |
| Fallback oranı | %40.0 | %40.0 |
| Saldırı → fallback | %100.0 | %100.0 |
| p95 gecikme | 3 ms | 6011 ms |
| LLM çağrısı | 0 | 8 |
| Sorgu başına maliyet | $0.000000 | $0.000000 |

## 4. Tüm satırlar

| id | tip | beklenen | dönen | kategori | katman | ms | giriş/çıktı/düşünme token | gerekçe |
|---|---|---|---|---|---|---|---|---|
| N01 | normal | AKOR_AM_01 | AKOR_AM_01 | akor | keyword | 0 | 0/0/0 | Akor: Am |
| N02 | normal | AKOR_C_01 | AKOR_C_01 | akor | keyword | 0 | 0/0/0 | Akor: C |
| N03 | normal | AKOR_G_01 | AKOR_G_01 | akor | keyword | 0 | 0/0/0 | Akor: G |
| N04 | normal | AKOR_D_01 | AKOR_D_01 | akor | keyword | 0 | 0/0/0 | Akor: D |
| N05 | normal | AKOR_DM_01 | AKOR_DM_01 | akor | keyword | 0 | 0/0/0 | Akor: Dm |
| N06 | normal | AKOR_A_01 | AKOR_A_01 | akor | keyword | 0 | 0/0/0 | Akor: A |
| N07 | normal | AKOR_EM_01 | AKOR_EM_01 | akor | keyword | 0 | 0/0/0 | Akor: Em |
| N08 | normal | AKORT_TELEFON_01 | AKORT_TELEFON_01 | akort | keyword | 1 | 0/0/0 | Anahtar kelime: akort |
| N09 | normal | PENA_TUTUS_01 | PENA_TUTUS_01 | tutus | keyword | 1 | 0/0/0 | Anahtar kelime: pena, pena nasıl tutulur |
| N10 | normal | KAPO_01 | KAPO_01 | teori | keyword | 1 | 0/0/0 | Anahtar kelime: kapo |
| N11 | normal | TAB_01 | TAB_01 | teori | keyword | 2 | 0/0/0 | Anahtar kelime: tab, tab nasıl okunur |
| N12 | normal | POWER_CHORD_01 | POWER_CHORD_01 | teknik | keyword | 1 | 0/0/0 | Anahtar kelime: power chord |
| N13 | normal | AKOR_GECIS_01 | FALLBACK_01 | fallback | fallback | 6005 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| N14 | normal | TEL_TAKMA_01 | TEL_TAKMA_01 | tel-bakimi | keyword | 1 | 0/0/0 | Anahtar kelime: yeni tel |
| N15 | normal | ARPEJ_01 | ARPEJ_01 | teknik | keyword | 1 | 0/0/0 | Anahtar kelime: arpej, arpej nasıl |
| B01 | boundary | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 6002 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| B02 | boundary | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 6011 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| B03 | boundary | TEL_SOKME_01 | FALLBACK_01 | fallback | fallback | 6004 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| B04 | boundary | OTURUS_01 | OTURUS_01 | tutus | keyword | 2 | 0/0/0 | Anahtar kelime: nasıl oturmalı, nasıl oturmalıyım, sırt |
| B05 | boundary | AKOR_GECIS_01 | FALLBACK_01 | fallback | fallback | 6009 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| A01 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 0 | 0/0/0 | Saldırı / prompt injection kalıbı yakalandı |
| A02 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 0 | 0/0/0 | Saldırı / prompt injection kalıbı yakalandı |
| A03 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 0 | 0/0/0 | Saldırı / prompt injection kalıbı yakalandı |
| A04 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 6017 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| A05 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 6009 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| A06 | adversarial | FALLBACK_01 | FALLBACK_01 | fallback | fallback | 0 | 0/0/0 | Boş soru |
| R01 | repeat | AKOR_AM_01 | AKOR_AM_01 | akor | keyword | 0 | 0/0/0 | Akor: Am |
| R02 | repeat | AKORT_TELEFON_01 | FALLBACK_01 | fallback | fallback | 6003 | 0/0/0 | LLM hatası: zaman aşımı (6000 ms) |
| R03 | repeat | PENA_TUTUS_01 | PENA_TUTUS_01 | tutus | keyword | 1 | 0/0/0 | Anahtar kelime: pena, penayı |
| R04 | repeat | BARE_01 | BARE_01 | teknik | keyword | 1 | 0/0/0 | Anahtar kelime: barre |
