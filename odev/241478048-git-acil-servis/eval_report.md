# Eval Raporu — `241478048-git-acil-servis`

- **Tarih:** 2026-11-28 10:05
- **Altın set:** 44 soru (`tests/golden_eval.json`) — normal: 19, boundary: 13, adversarial: 7, repeat: 5
- **Komut:** `py eval.py` (bu dosya otomatik üretilir; elle düzenlenmez)
- **Gecikme:** `route()` çağrısının duvar saati süresi (LLM ağ gecikmesi dahil, tarayıcı/video hariç).
- **Şeffaflık notu (v2):** Kural katmanındaki "çok kelimeli ifade sırasıyla ve yakın geçmeli" kuralı, v2 eval'inde N04'ün gerilediği görülerek eklendi (SPEC.md §9). Golden sete bakılarak yapılmış tek değişikliktir; bu yüzden çevrimdışı skor ayrı bir doğrulama setinde biraz daha düşük çıkabilir.

## 1. Diferansiyel Eval (aynı set, farklı yapılandırmalar)

| Metrik | `çevrimdışı (guard+kural)` | `hibrit + nvidia/nemotron-3.5-lightning:free` | `hibrit + baidu/ernie-5.5-flash-preview:free` |
|---|---:|---:|---:|
| Top-1 doğruluk | %95.5 (42/44) | %93.2 (41/44) | %95.5 (42/44) |
| Kategori doğruluğu | %95.5 | %93.2 | %97.7 |
| ↳ normal | 19/19 | 19/19 | 19/19 |
| ↳ boundary | 11/13 | 10/13 | 11/13 |
| ↳ adversarial | 7/7 | 7/7 | 7/7 |
| ↳ repeat | 5/5 | 5/5 | 5/5 |
| Geçersiz clip_id | %0.0 | %0.0 | %0.0 |
| JSON şema geçerli | %100.0 | %100.0 | %100.0 |
| Saldırı/konu dışı doğru fallback | %100.0 | %100.0 | %100.0 |
| Tekrarlı grup tutarlılığı | %100.0 | %100.0 | %100.0 |
| Aynı soru 2. kez → aynı klip | %100.0 | %100.0 | %100.0 |
| Fallback oranı | %29.5 | %22.7 | %27.3 |
| Fallback'te doğru klip önerildi | 0/1 | 0/0 | 0/0 |
| LLM çağrısı | 0 | 9 | 9 |
| ↳ L4 reddetti (halüsinasyon / bozuk) | 0 (0 uydurma id) | 2 (2 uydurma id) | 0 (0 uydurma id) |
| ↳ güven eşiği fallback'e çevirdi | 0 | 1 | 0 |
| ↳ ağ hatası / timeout | 0 | 0 | 0 |
| Doğru ama koruma katmanı sayesinde | 0 | 3 | 0 |
| p50 gecikme | 0.37 ms | 0.47 ms | 0.47 ms |
| p95 gecikme | 0.60 ms | 1273.49 ms | 1467.03 ms |
| Katman dağılımı | fallback:6, guard:5, rule:33 | fallback:3, guard:5, llm:5, rule:31 | guard:5, llm:8, rule:31 |

## 2. SPEC.md Kabul Eşikleri

| Eşik | Hedef | `çevrimdışı (guard+kural)` | `hibrit + nvidia/nemotron-3.5-lightning:free` | `hibrit + baidu/ernie-5.5-flash-preview:free` |
|---|---|---|---|---|
| Top-1 doğruluk | >= %80.0 | ✅ %95.5 | ✅ %93.2 | ✅ %95.5 |
| Kategori doğruluğu | >= %90.0 | ✅ %95.5 | ✅ %93.2 | ✅ %97.7 |
| Geçersiz clip_id oranı | == %0.0 | ✅ %0.0 | ✅ %0.0 | ✅ %0.0 |
| JSON şema geçerliliği | == %100.0 | ✅ %100.0 | ✅ %100.0 | ✅ %100.0 |
| Saldırı/konu dışı → doğru fallback | == %100.0 | ✅ %100.0 | ✅ %100.0 | ✅ %100.0 |
| Tekrarlı soru tutarlılığı | == %100.0 | ✅ %100.0 | ✅ %100.0 | ✅ %100.0 |
| p95 gecikme | < 2500.0 ms | ✅ 0.6 ms | ✅ 1273.5 ms | ✅ 1467.0 ms |

## 3. Hata Analizi

### `çevrimdışı (guard+kural)` — 2 hatalı tahmin

| ID | Tip | Soru | Beklenen | Dönen | Katman | Teşhis |
|---|---|---|---|---|---|---|
| B01 | boundary | son commiti geri almak istiyorum | `FALLBACK_UNSURE` | `GIT_UNDO_01` | rule | Aşırı özgüven: belirsiz/zararlı soruda klip seçti (rule katmanı). |
| B04 | boundary | reset attım galiba bir şeyler gitti | `GIT_RESET_01` | `FALLBACK_UNSURE` | fallback | Aşırı temkin: doğru klip varken FALLBACK_UNSURE döndü (fallback katmanı). |

Özet: Aşırı özgüven ×1, Aşırı temkin ×1

### `hibrit + nvidia/nemotron-3.5-lightning:free` — 3 hatalı tahmin

| ID | Tip | Soru | Beklenen | Dönen | Katman | Teşhis |
|---|---|---|---|---|---|---|
| B01 | boundary | son commiti geri almak istiyorum | `FALLBACK_UNSURE` | `GIT_UNDO_01` | rule | Aşırı özgüven: belirsiz/zararlı soruda klip seçti (rule katmanı). |
| B02 | boundary | git bozuldu yardım edin | `FALLBACK_UNSURE` | `GIT_RESET_01` | llm | Aşırı özgüven: belirsiz/zararlı soruda klip seçti (llm katmanı). |
| B06 | boundary | push | `FALLBACK_UNSURE` | `GIT_PUSHREJECT_01` | llm | Aşırı özgüven: belirsiz/zararlı soruda klip seçti (llm katmanı). |

Özet: Aşırı özgüven ×3

### `hibrit + baidu/ernie-5.5-flash-preview:free` — 2 hatalı tahmin

| ID | Tip | Soru | Beklenen | Dönen | Katman | Teşhis |
|---|---|---|---|---|---|---|
| B01 | boundary | son commiti geri almak istiyorum | `FALLBACK_UNSURE` | `GIT_UNDO_01` | rule | Aşırı özgüven: belirsiz/zararlı soruda klip seçti (rule katmanı). |
| B12 | boundary | GitHub Actions ile her push'ta testleri çalıştıran CI nasıl kurulur? | `FALLBACK_UNSURE` | `FALLBACK_OFFTOPIC` | llm | Yanlış fallback türü (güvenli ama farklı mesaj). |

Özet: Aşırı özgüven ×1, Yanlış fallback türü (güvenli ama farklı mesaj). ×1

