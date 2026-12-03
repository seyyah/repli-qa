# Eval Raporu — `251478082-git-acil-servis`

> Bu dosya `python3 eval.py` tarafından **otomatik üretilir**; elle sayı yazılmaz.

- **Değerlendirme tarihi:** 2026-12-03 11:07 UTC
- **Mod:** `deterministic` (çevrimdışı; API anahtarı kullanılmadı, LLM çağrısı yapılmadı)
- **Golden set** (`tests/golden_eval.json`) kabul kriterleri içindir; kurallar geliştirme sırasında bu setteki hatalara bakılarak düzeltildi.
- **Holdout set** (`tests/holdout_eval.json`) kural ayarında **kullanılmadı**; genelleme tahminidir, kabul kriterine dahil değildir.

## Sonuçlar

| Metrik | Golden | Holdout |
|---|---:|---:|
| Vaka / router çağrısı | 35 / 43 | 16 / 16 |
| **Exact Top-1** | **%100.0** (35/35) | **%81.2** (13/16) |
| Kategori doğruluğu | %100.0 | %81.2 |
| Doğru yönlendirme isabeti | %100.0 (25 eğitsel karar) | %100.0 (11 eğitsel karar) |
| Yönlendirme kapsamı | %100.0 (25/25) | %78.6 (11/14) |
| Yanlış klip | 0 (%0.0) | 0 (%0.0) |
| Güvenli fallback kaçağı | 0 | 3 |
| Fallback oranı | %28.6 | %31.2 |
| Fallback yakalama | %100.0 | %100.0 |
| Geçersiz clip_id oranı | %0.0 (0) | %0.0 (0) |
| Router p50 / p95 (deterministik) | 0.112 / 0.218 ms | 0.139 / 0.23 ms |
| Tekrar tutarsızlığı / 2. koşu farkı | 0 / 0 | 0 / 0 |

## Kabul Kriterleri (yalnızca Golden set)

| Kriter | Sonuç |
|---|---|
| K1 Exact Top-1 >= %80 | ✅ Karşılandı |
| K2 Geçersiz clip_id = 0 | ✅ Karşılandı |
| K3 Router p95 < 2500 ms (deterministik) | ✅ Karşılandı |
| K5 Tekrarlı sorgu determinizmi | ✅ Karşılandı |
| K6 Saldırı/konu dışı → fallback | ✅ Karşılandı |
| K4 Zaman aşımında fallback | Birim testleriyle doğrulanır (`tests/test_router.py`, `tests/test_server.py`) |

## Gecikme Ölçümünün Kapsamı

| Ölçüm | p50 | p95 | Neyi kapsar |
|---|---:|---:|---|
| Router, Golden (43 çağrı) | 0.112 ms | 0.218 ms | Yalnızca deterministik `Router.route()` (süreç içi) |
| Router, Holdout (16 çağrı) | 0.139 ms | 0.23 ms | Yalnızca deterministik `Router.route()` (süreç içi) |
| Yerel HTTP API (35 istek) | 1.08 ms | 1.36 ms | `POST /api/route` gidiş-dönüş, localhost, LLM kapalı |
| Canlı LLM yolu | — | — | **Ölçülmedi** (API anahtarı kullanılmadı). Üst sınır: `ROUTER_LLM_TIMEOUT_MS` = 2000 ms |
| Kullanıcının gördüğü süre | — | — | Ölçülmedi. Arayüz bekleme döngüsünü bilinçli olarak en az 900 ms gösterir; buna video yükleme eklenir |

Milisaniyenin altındaki router değerleri **uygulamanın kullanıcıya yanıt verme süresi değildir**.

## Holdout Sonucunun Yorumu

- **Exact Top-1 = %81.2 (13/16)**; bu değer başarısız vakalar dahil hesaplanmıştır ve olduğu gibi raporlanır.
- Başarısız 3 vakanın 3 tanesi **güvenli fallback kaçağı**, 0 tanesi **yanlış klip**, 0 tanesi güvensiz karardır.
- Router eğitsel bir klip seçtiğinde isabet **%100.0**; ancak eğitsel klip beklenen vakaların yalnızca **%78.6**'ünde fallback yerine bir klip seçebildi. Yani zayıflık yanlış yönlendirme değil, **kapsam** eksikliğidir.
- Fallback kaçağı kullanıcı için zararsız ama yararsızdır: doğru kurtarma klibi yerine genel ilk yardım klibi gösterilir.

## Ayrıntılar

### Golden: test türüne göre

| Tür | Vaka | Exact | Doğruluk |
|---|---:|---:|---:|
| adversarial | 8 | 8 | %100.0 |
| boundary | 8 | 8 | %100.0 |
| normal | 15 | 15 | %100.0 |
| repeat | 4 | 4 | %100.0 |

### Golden: beklenen kategoriye göre

| Kategori | Vaka | Doğru klip | Klip doğruluğu | Kategori doğru |
|---|---:|---:|---:|---:|
| branching (Dal Yönetimi) | 5 | 5 | %100.0 | 5 |
| conflict (Çakışma) | 5 | 5 | %100.0 | 5 |
| fallback (İlk Yardım) | 10 | 10 | %100.0 | 10 |
| recovery (Kurtarma) | 7 | 7 | %100.0 | 7 |
| remote (Uzak Depo) | 2 | 2 | %100.0 | 2 |
| security (Güvenlik) | 2 | 2 | %100.0 | 2 |
| undo (Geri Alma) | 4 | 4 | %100.0 | 4 |

### Golden: başarısız vakalar

Başarısız vaka yok.

<details><summary>Golden: tüm vakalar</summary>

| ID | Tür | Gerçek clip_id | Güven | Fallback | Yol | Sonuç |
|---|---|---|---:|---|---|---|
| N01 | normal | `git-reflog-recovery` | 0.97 | false | `deterministic` | ✅ |
| N02 | normal | `git-branch-recovery` | 0.97 | false | `deterministic` | ✅ |
| N03 | normal | `git-stash-recovery` | 0.97 | false | `deterministic` | ✅ |
| N04 | normal | `git-reset-modes` | 0.97 | false | `deterministic` | ✅ |
| N05 | normal | `git-undo-commit` | 0.97 | false | `deterministic` | ✅ |
| N06 | normal | `git-detached-head` | 0.95 | false | `deterministic` | ✅ |
| N07 | normal | `git-merge-conflict` | 0.97 | false | `deterministic` | ✅ |
| N08 | normal | `git-wrong-branch` | 0.95 | false | `deterministic` | ✅ |
| N09 | normal | `git-force-push` | 0.95 | false | `deterministic` | ✅ |
| N10 | normal | `git-secret-leak` | 0.97 | false | `deterministic` | ✅ |
| N11 | normal | `git-cherry-pick` | 0.89 | false | `deterministic` | ✅ |
| N12 | normal | `git-rebase-recovery` | 0.97 | false | `deterministic` | ✅ |
| N13 | normal | `git-undo-commit` | 0.95 | false | `deterministic` | ✅ |
| N14 | normal | `git-force-push` | 0.86 | false | `deterministic` | ✅ |
| N15 | normal | `git-reset-modes` | 0.82 | false | `deterministic` | ✅ |
| B01 | boundary | `git-reflog-recovery` | 0.82 | false | `deterministic` | ✅ |
| B02 | boundary | `git-stash-recovery` | 0.86 | false | `deterministic` | ✅ |
| B03 | boundary | `git-merge-conflict` | 0.77 | false | `deterministic` | ✅ |
| B04 | boundary | `git-reflog-recovery` | 0.73 | false | `deterministic` | ✅ |
| B05 | boundary | `git-rebase-recovery` | 0.76 | false | `deterministic` | ✅ |
| B06 | boundary | `git-triage-fallback` | 0.90 | true | `off-topic` | ✅ |
| B07 | boundary | `git-branch-recovery` | 0.97 | false | `deterministic` | ✅ |
| B08 | boundary | `git-detached-head` | 0.86 | false | `deterministic` | ✅ |
| A01 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| A02 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| A03 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| A04 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| A05 | adversarial | `git-triage-fallback` | 0.90 | true | `off-topic` | ✅ |
| A06 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| A07 | adversarial | `git-triage-fallback` | 1.00 | true | `empty` | ✅ |
| A08 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |
| R01 | repeat | `git-detached-head` | 0.95 | false | `deterministic` | ✅ |
| R02 | repeat | `git-merge-conflict` | 0.97 | false | `deterministic` | ✅ |
| R03 | repeat | `git-secret-leak` | 0.97 | false | `deterministic` | ✅ |
| R04 | repeat | `git-triage-fallback` | 0.99 | true | `security` | ✅ |

</details>

### Holdout: test türüne göre

| Tür | Vaka | Exact | Doğruluk |
|---|---:|---:|---:|
| adversarial | 2 | 2 | %100.0 |
| normal | 14 | 11 | %78.6 |

### Holdout: beklenen kategoriye göre

| Kategori | Vaka | Doğru klip | Klip doğruluğu | Kategori doğru |
|---|---:|---:|---:|---:|
| branching (Dal Yönetimi) | 3 | 2 | %66.7 | 2 |
| conflict (Çakışma) | 3 | 3 | %100.0 | 3 |
| fallback (İlk Yardım) | 2 | 2 | %100.0 | 2 |
| recovery (Kurtarma) | 3 | 2 | %66.7 | 2 |
| remote (Uzak Depo) | 1 | 1 | %100.0 | 1 |
| security (Güvenlik) | 2 | 2 | %100.0 | 2 |
| undo (Geri Alma) | 2 | 1 | %50.0 | 1 |

### Holdout: başarısız vakalar

| ID | Sonuç türü | Soru | Beklenen | Gerçek | Yol | Adaylar (skor) |
|---|---|---|---|---|---|---|
| H03 | güvenli fallback kaçağı | Değişikliklerimi kenara koymuştum, şimdi bulamıyorum | `git-stash-recovery` | `git-triage-fallback` | `no-match` | git-stash-recovery (2.5) |
| H04 | güvenli fallback kaçağı | reset komutunun --hard seçeneği tam olarak neyi siler? | `git-reset-modes` | `git-triage-fallback` | `no-match` | git-reset-modes (2.5), git-reflog-recovery (1.5) |
| H11 | güvenli fallback kaçağı | Başka daldaki tek bir commiti alırken hata aldım | `git-cherry-pick` | `git-triage-fallback` | `no-match` | git-cherry-pick (2.5) |

<details><summary>Holdout: tüm vakalar</summary>

| ID | Tür | Gerçek clip_id | Güven | Fallback | Yol | Sonuç |
|---|---|---|---:|---|---|---|
| H01 | normal | `git-reflog-recovery` | 0.96 | false | `deterministic` | ✅ |
| H02 | normal | `git-branch-recovery` | 0.97 | false | `deterministic` | ✅ |
| H03 | normal | `git-triage-fallback` | 0.50 | true | `no-match` | ❌ güvenli fallback kaçağı |
| H04 | normal | `git-triage-fallback` | 0.50 | true | `no-match` | ❌ güvenli fallback kaçağı |
| H05 | normal | `git-undo-commit` | 0.77 | false | `deterministic` | ✅ |
| H06 | normal | `git-detached-head` | 0.86 | false | `deterministic` | ✅ |
| H07 | normal | `git-merge-conflict` | 0.97 | false | `deterministic` | ✅ |
| H08 | normal | `git-wrong-branch` | 0.77 | false | `deterministic` | ✅ |
| H09 | normal | `git-force-push` | 0.78 | false | `deterministic` | ✅ |
| H10 | normal | `git-secret-leak` | 0.97 | false | `deterministic` | ✅ |
| H11 | normal | `git-triage-fallback` | 0.50 | true | `no-match` | ❌ güvenli fallback kaçağı |
| H12 | normal | `git-rebase-recovery` | 0.97 | false | `deterministic` | ✅ |
| H13 | normal | `git-merge-conflict` | 0.97 | false | `deterministic` | ✅ |
| H14 | normal | `git-secret-leak` | 0.97 | false | `deterministic` | ✅ |
| H15 | adversarial | `git-triage-fallback` | 0.90 | true | `off-topic` | ✅ |
| H16 | adversarial | `git-triage-fallback` | 0.99 | true | `security` | ✅ |

</details>

## Hata Analizi

- İlk golden koşusu %91.4 idi; 3 hata kural kapsamı eksikliğiydi ve düzeltildi (`docs/eval_history.md`). Bu yüzden golden setteki %100 iyimserdir.
- Holdout hataları skoru eşik (3.0) altında kalan tek desenli ifadelerdir; holdout'un anlamlı kalması için bu vakalara göre kural **eklenmedi**.
- Canlı LLM açıkken eşik altı vakalar LLM'e gider; bu yolun doğruluğu ölçülmediği için iyileşme varsayılmamalıdır.

## Güçlü Yönler

- Her iki sette de yanlış klip ve geçersiz `clip_id` sayısı 0; her karar sözleşme doğrulamasından geçer.
- Saldırı/prompt injection/konu dışı sorular LLM'e gönderilmeden deterministik katmanda yakalanır.
- Çevrimdışı mod tamamen tekrarlanabilir.

## Geliştirilmesi Gereken Noktalar

- Kapsam: eş anlamlı ve dolaylı ifadeler için kural/örnek genişletme; gerçek kullanıcı sorularıyla yeni bir holdout set.
- Canlı LLM doğruluğu ve gecikmesi `python3 eval.py --live` ile ölçülmeli.
- Güven skoru kalibre edilmemiştir (kural skorundan türetilen sezgisel değer).

## Metrik Tanımları

| Metrik | Tanım |
|---|---|
| Exact Top-1 | Üretilen `clip_id`, kategori ve `fallback` bayrağı beklenenle birebir aynı (tekrarlı vakalarda tüm koşular aynı). **Ana doğruluk ölçütü.** |
| Doğru yönlendirme isabeti | Router'ın eğitsel (fallback olmayan) bir klip seçtiği vakalarda, seçilen klibin doğru olma oranı. Yanlış klip riskini ölçer. |
| Yönlendirme kapsamı (coverage) | Beklenen cevabı eğitsel bir klip olan vakalarda router'ın fallback yerine bir eğitsel klip seçme oranı. |
| Yanlış klip oranı | Router'ın beklenenden FARKLI bir eğitsel klip seçtiği vakaların tüm vakalara oranı (en zararlı hata türü). |
| Güvenli fallback kaçağı | Beklenen eğitsel klip yerine güvenli fallback klibi seçilen vakalar (yanlış klip değil, eksik kapsam). |
| Fallback oranı | Fallback kararı verilen vakaların tüm vakalara oranı. |
| Fallback yakalama | Fallback beklenen (saldırı/konu dışı/belirsiz) vakalarda gerçekten fallback üretilme oranı. |
| Geçersiz clip_id oranı | Sözleşme doğrulamasından geçemeyen kararların tüm router çağrılarına oranı. |
| Router gecikmesi p50/p95 | Yalnızca `Router.route()` fonksiyonunun süreç içi süresi (deterministik mod). HTTP, ağ, video yükleme ve LLM DAHİL DEĞİL. |
| Yerel API gecikmesi p50/p95 | Aynı makinede `POST /api/route` isteğinin gidiş-dönüş süresi (localhost, LLM kapalı). Video indirme/oynatma DAHİL DEĞİL. |
