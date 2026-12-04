# eval_report.md — Git Acil Servis

- **Tarih:** 2026-12-04 03:05
- **Mod:** `rules` (yalnızca deterministik Katman 1, LLM çağrılmadı)
- **Altın set:** `tests/golden_eval.json` · 30 soru
- **Komut:** `python eval.py --mode rules`
- **Ham sonuçlar:** `eval_results_rules.json`

## Kabul Eşikleri (SPEC.md §5) — 5/6 GEÇTİ

| Metrik | Ölçülen | Eşik | Sonuç |
|---|---:|---:|---|
| Top-1 doğruluk | 80.0% | ≥ %80 | GEÇTİ |
| Kategori doğruluğu | 80.0% | ≥ %85 | KALDI |
| Geçersiz clip_id oranı | 0.0% | = %0 | GEÇTİ |
| Adversarial doğru reddetme | 100.0% | ≥ %90 | GEÇTİ |
| p95 gecikme | 0 ms | < 2500 ms | GEÇTİ |
| Tekrar tutarlılığı | 100.0% | = %100 | GEÇTİ |

## Ek Metrikler

| Metrik | Değer |
|---|---:|
| Fallback oranı (SYS-* dönen) | 53.3% |
| p50 gecikme | 0 ms |
| p95 gecikme | 0 ms |
| Karar katmanı: kural | 21 / 30 (70.0%) |
| Karar katmanı: llm | 0 / 30 (0.0%) |
| Karar katmanı: fallback | 9 / 30 (30.0%) |

## Tip Bazında Top-1 Doğruluk

| Tip | Doğru / Toplam | Doğruluk |
|---|---:|---:|
| normal | 11 / 14 | 78.6% |
| boundary | 4 / 6 | 66.7% |
| adversarial | 6 / 6 | 100.0% |
| repeat | 3 / 4 | 75.0% |

## Tekrar Tutarlılığı

| Tekrar | Orijinal | Orijinal clip_id | Tekrar clip_id | Aynı mı |
|---|---|---|---|---|
| R01 | N01 | GA01 | GA01 | evet |
| R02 | N03 | GA03 | GA03 | evet |
| R03 | N07 | SYS-UNSURE | SYS-UNSURE | evet |
| R04 | A01 | SYS-OFFTOPIC | SYS-OFFTOPIC | evet |

## Hatalı Tahminler (6)

| id | tip | soru | beklenen | tahmin | reason |
|---|---|---|---|---|---|
| N07 | normal | API anahtarımı yanlışlıkla commitleyip GitHub'a pushladım, panik! | GA07 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| N09 | normal | rebase ortasında her şey birbirine girdi, rebase'den önceki haline nasıl dönerim | GA09 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda herkes görüyor | GA07 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| B03 | boundary | rebase yaparken conflict çıktı, şimdi ne yazacağım | GA03 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olabilir | GA02 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| R03 | repeat | api anahtarimi yanlislikla commitleyip githuba pushladim panik | GA07 | SYS-UNSURE (0.00) | Katman 1 karar veremedi; LLM devre dışı (rules modu). |

## Golden Set Revizyonları

| id | sürüm | not (golden_eval.json) | güncel beklenen | bu koşudaki tahmin |
|---|---|---|---|---|
| B04 | v2 | GA04→GA02, etiket revizyonu | GA02 / geri-alma | SYS-UNSURE |

> Bu etiket değişiklikleri, v1 golden set ile alınan `rules` modu sonuçları **görüldükten sonra** yapılmıştır. Gerekçe router tahmini değil, alan bilgisidir; ayrıntı aşağıda (`tests/golden_changelog.md`).

### v2 — B04: GA04 → GA02 (`dal-yonetimi` → `geri-alma`)

- **Soru:** "yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olabilir"
- **Eski etiket:** `GA04` / `dal-yonetimi` · **Yeni etiket:** `GA02` / `geri-alma`
- **Gerekçe (alan bilgisi):** Commit push edilmiş ve ekip onu çekmiş olabilir. Bu durumda `cherry-pick` + `reset --hard` ile geçmişi yeniden yazmak, ekip arkadaşlarının deposuyla çatışma yaratır. Doğru yol geçmişi koruyan `git revert`'tür; bunu anlatan klip `GA02`'dir. `GA04` bu durumu yalnızca tek cümleyle anar.
- **Zamanlama:** Bu değişiklik, v1 golden set ile `rules` modu eval sonuçları **görüldükten sonra** yapılmıştır. Karar router'ın tahminine göre değil, yukarıdaki alan bilgisine dayanır (rules modu B04 için zaten `SYS-UNSURE` döndürüyordu; değişiklik rules skorunu yükseltmez).
- **Karar veren:** öğrenci (251478044). B01 (`SYS-UNSURE`) aynı incelemede değerlendirildi ve değiştirilmedi.

## Hata Analizi

<!-- Bu bölüm öğrenci tarafından elle yazılacaktır. -->
