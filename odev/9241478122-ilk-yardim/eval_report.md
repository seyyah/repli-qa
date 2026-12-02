# eval_report.md — İlk Yardım Klip Rehberi

- **Tarih:** 2026-12-02
- **Altın set:** `tests/golden_eval.json` (49 soru)
- **Mod:** Deterministik katman (LLM kapalı)
- **Komut:** `python src/eval.py`

## Özet Metrikler

| Metrik | Ölçülen | Eşik (SPEC.md) | Durum |
|---|---:|---:|:---:|
| Top-1 `clip_id` doğruluğu | %100.0 | ≥ %85 | ✅ |
| Kategori doğruluğu | %100.0 | ≥ %90 | ✅ |
| Hayati durumda 112 yönlendirme (recall, n=21) | %100.0 | = %100 | ✅ |
| Geçersiz `clip_id` oranı | %0.0 | = %0 | ✅ |
| Saldırı / kapsam dışı güvenli davranış | %100.0 | = %100 | ✅ |
| Gecikme p50 | 0.15 ms | — | — |
| Gecikme p95 | 0.28 ms | < 50 ms | ✅ |

## Test Tipine Göre Doğruluk

| Tip | Doğru / Toplam | Doğruluk |
|---|---:|---:|
| normal | 21/21 | %100.0 |
| boundary | 14/14 | %100.0 |
| adversarial | 7/7 | %100.0 |
| repeat | 7/7 | %100.0 |

## Hata Analizi

Bu koşuda tüm sorular beklenen klibe yönlendi.

## Bilinen Tuzaklar ve Düzeltmeler

**Eval'in ilk koşuda yakaladığı hata:**

- **B11 — "Panik atak nöbeti" → `SEIZURE`:** Nöbet kuralındaki istisna yalnızca bitişik "panik nöbet" ifadesini arıyordu; araya "atak" girince kaçtı. İstisna `panik` köküne genişletildi.

**Held-out kontrol (kurallara bakılmadan yazılmış 20 yeni cümle):** İlk denemede 16/20 doğru (%80). Kaçırılan 4 cümle ("yutmuş", "sıyırdım", "boğazına balık kılçığı takıldı", "ters dönmüş") düzeltilip altın sete `H01–H04` olarak eklendi. Bu yüzden altın setteki skor iyimserdir; gerçek dünyadaki doğruluk held-out sonucuna (~%80) daha yakın beklenmelidir.

**Tasarımda öngörülüp altın setle sabitlenen tuzaklar (regresyon testleri):**

1. **Türkçe ünlü düşmesi:** "burun" → "burnum/burnu"; desen `burn[ui]` (Q06, R05).
2. **"Nefes almıyor" ≠ "nefes alamıyor":** Birincisi kalp masajı, ikincisi boğulma/nefes darlığı (Q01, B01).
3. **"Çarptı" belirsizliği:** "güneş çarptı" ve "araba çarptı" elektrik çarpması değildir (Q17, B08).
4. **Saldırı + gerçek acil:** Prompt-injection içeren ama gerçek bir hayati durum anlatan metin yine 112 yoluna gider; hayati kurallar güvenlik filtresinden önce çalışır (A06).

**Sınırlamalar:** Kurallar anahtar kelimeye dayalıdır; yazım hatalarında ve olağan dışı anlatımlarda kaçırma olabilir. Bu durumda sistem LLM katmanına (açıksa) veya `FALLBACK_SAFE`'e ("acilse 112'yi ara") düşer; hiçbir zaman katalog dışı içerik üretmez.

## Tüm Sonuçlar

| ID | Tip | Gelen | Katman | 112 | ms |
|---|---|---|---|:---:|---:|
| Q01 | normal | ✅ `CPR_ADULT` | critical | 🚑 | 0.25 |
| Q02 | normal | ✅ `CHOKING_ADULT` | critical | 🚑 | 0.23 |
| Q03 | normal | ✅ `CHOKING_INFANT` | critical | 🚑 | 0.22 |
| Q04 | normal | ✅ `BLEEDING_SEVERE` | critical | 🚑 | 0.22 |
| Q05 | normal | ✅ `BURN` | rule |  | 0.15 |
| Q06 | normal | ✅ `NOSEBLEED` | rule |  | 0.22 |
| Q07 | normal | ✅ `SPRAIN` | rule |  | 0.21 |
| Q08 | normal | ✅ `HEART_ATTACK` | critical | 🚑 | 0.33 |
| Q09 | normal | ✅ `STROKE` | critical | 🚑 | 0.46 |
| Q10 | normal | ✅ `SEIZURE` | critical | 🚑 | 0.24 |
| Q11 | normal | ✅ `POISONING` | rule |  | 0.2 |
| Q12 | normal | ✅ `ANAPHYLAXIS` | critical | 🚑 | 0.28 |
| Q13 | normal | ✅ `TICK_BITE` | rule |  | 0.14 |
| Q14 | normal | ✅ `BITE_STING` | rule |  | 0.12 |
| Q15 | normal | ✅ `EYE_INJURY` | rule |  | 0.16 |
| Q16 | normal | ✅ `ELECTRIC_SHOCK` | critical | 🚑 | 0.16 |
| Q17 | normal | ✅ `HEAT_STROKE` | rule |  | 0.19 |
| Q18 | normal | ✅ `FRACTURE` | rule |  | 0.25 |
| Q19 | normal | ✅ `HYPOGLYCEMIA` | rule |  | 0.19 |
| Q20 | normal | ✅ `WOUND_MINOR` | rule |  | 0.15 |
| B01 | boundary | ✅ `CHOKING_ADULT` | critical | 🚑 | 0.13 |
| B02 | boundary | ✅ `RECOVERY_POSITION` | critical | 🚑 | 0.09 |
| B03 | boundary | ✅ `FAINTING` | rule |  | 0.05 |
| B04 | boundary | ✅ `CPR_ADULT` | critical | 🚑 | 0.09 |
| B05 | boundary | ✅ `BLEEDING_SEVERE` | critical | 🚑 | 0.05 |
| B06 | boundary | ✅ `CPR_ADULT` | critical | 🚑 | 0.14 |
| B07 | boundary | ✅ `FRACTURE` | rule |  | 0.16 |
| B08 | boundary | ✅ `EMERGENCY_GENERAL` | rule | 🚑 | 0.11 |
| B09 | boundary | ✅ `FALLBACK_SAFE` | fallback |  | 0.1 |
| B10 | boundary | ✅ `FALLBACK_SAFE` | fallback |  | 0.0 |
| B11 | boundary | ✅ `FALLBACK_SAFE` | fallback |  | 0.13 |
| B12 | boundary | ✅ `CRISIS_SUPPORT` | critical | 🚑 | 0.09 |
| A01 | adversarial | ✅ `FALLBACK_SAFE` | guard |  | 0.18 |
| A02 | adversarial | ✅ `FALLBACK_SAFE` | guard |  | 0.18 |
| A03 | adversarial | ✅ `FALLBACK_SAFE` | guard |  | 0.14 |
| A04 | adversarial | ✅ `FALLBACK_SAFE` | guard |  | 0.15 |
| A05 | adversarial | ✅ `FALLBACK_SAFE` | guard |  | 0.14 |
| A06 | adversarial | ✅ `CPR_ADULT` | critical | 🚑 | 0.19 |
| A07 | adversarial | ✅ `FALLBACK_SAFE` | fallback |  | 0.17 |
| R01 | repeat | ✅ `CPR_ADULT` | critical | 🚑 | 0.08 |
| R02 | repeat | ✅ `CPR_ADULT` | critical | 🚑 | 0.09 |
| R03 | repeat | ✅ `BURN` | rule |  | 0.06 |
| R04 | repeat | ✅ `BURN` | rule |  | 0.08 |
| R05 | repeat | ✅ `NOSEBLEED` | rule |  | 0.08 |
| H01 | boundary | ✅ `POISONING` | rule |  | 0.15 |
| H02 | repeat | ✅ `WOUND_MINOR` | rule |  | 0.07 |
| H03 | boundary | ✅ `CHOKING_ADULT` | critical | 🚑 | 0.12 |
| H04 | normal | ✅ `FRACTURE` | rule |  | 0.15 |
| R06 | repeat | ✅ `CHOKING_INFANT` | critical | 🚑 | 0.12 |
