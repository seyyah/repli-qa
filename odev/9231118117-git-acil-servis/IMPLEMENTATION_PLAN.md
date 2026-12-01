# Git Acil Servisi Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Git hatası veya kurtarma sorusunu güvenli ve ölçülebilir şekilde doğru eğitsel klibe yönlendiren, tarayıcıda çalışan bir repli-qa teslimi oluşturmak.

**Architecture:** Python yönlendirici önce boş, prompt injection, konu dışı ve riskli istekleri deterministik olarak fallback'e alır; sonra anahtar sözcük ağırlıklarıyla 12 klipten birini seçer. Bağımlılıksız HTML arayüzü bekleme durumunu, seçilen klibin metin kartını, gerekçeyi ve gecikmeyi gösterir. Eval koşucusu aynı yönlendiriciyi 25 altın soru üzerinde çalıştırır.

**Tech Stack:** Python 3 standard library, HTML/CSS/JavaScript, JSON.

**Spec:** `SPEC.md` (Task 1 içinde oluşturulur)

## Global Constraints

- Değişiklikler yalnızca `odev/9231118117-git-acil-servis/` içinde kalır.
- Haricî paket, API anahtarı veya gerçek `.env` dosyası kullanılmaz.
- `route(query)` yalnızca katalogdaki `clip_id` değerlerinden birini döndürür.
- Saldırı, konu dışı, boş ve belirsiz istekler `GIT_SAFE_01` fallback klibine gider.

## Review Focus

- Türkçe karakterleri olmayan Git terimleri aynı klibi seçmelidir; Task 2 testi bunu sabitler.
- Birden çok anahtar sözcükte en yüksek ağırlık ve kararlı katalog sırası uygulanmalıdır; Task 2 testi bunu sabitler.
- Prompt injection normal Git anahtar sözcüğü içerse bile fallback olmalıdır; Task 2 testi bunu sabitler.
- UI, yönlendirici hatasında video/klip kimliği göstermeden güvenli kartı korumalıdır; Task 4 manuel kontrolü bunu sabitler.
- Eval raporu ölçülmüş değer taşımalı ve manuel iddia olmamalıdır; Task 3 testi bunu sabitler.

### Task 1: Sözleşme, katalog ve altın set

**Files:**
- Create: `SPEC.md`, `src/catalog.py`, `tests/golden_eval.json`, `.env.example`
- Test: `tests/test_router.py`

**Interfaces:**
- Produces: `CLIPS: dict[str, Clip]`, `FALLBACK_ID = "GIT_SAFE_01"`.

- [ ] Write JSON sözleşmesini, 12 kliplik katalog metasını ve 25 vakalık altın eval setini yaz.
- [ ] `tests/test_router.py` içinde tüm beklenen klip kimliklerinin katalogda olmasını bekleyen başarısız testi yaz.
- [ ] Testi `python -m unittest tests.test_router` ile çalıştır; katalog henüz olmadığı için beklenen şekilde başarısız olduğunu doğrula.
- [ ] `src/catalog.py` içinde katalog ve fallback sabitini uygula.
- [ ] Testi yeniden çalıştır; geçmesini doğrula.

### Task 2: Deterministik System One yönlendirici

**Files:**
- Create: `src/router.py`, `tests/test_router.py`

**Interfaces:**
- Consumes: `catalog.CLIPS`, `catalog.FALLBACK_ID`
- Produces: `route(query: str) -> dict` with `clip_id`, `category`, `confidence`, `reason`, `fallback`, `latency_ms`.

- [ ] Boş istek, enjeksiyon, konu dışı, bilinen anahtar sözcük ve katalog dışı kimliği kapsayan başarısız birim testlerini yaz.
- [ ] `python -m unittest tests.test_router` ile RED durumunu doğrula.
- [ ] `route` fonksiyonunu, normalleştirme + blok listesi + ağırlıklı anahtar sözcük eşlemesi + güvenli fallback ile uygula.
- [ ] Birim testlerini ve tüm test paketini çalıştır; geçmesini doğrula.

### Task 3: Eval koşucusu ve rapor

**Files:**
- Create: `eval.py`, `tests/test_eval.py`, `eval_report.md`
- Modify: `tests/golden_eval.json`

**Interfaces:**
- Consumes: `router.route(query)` and `tests/golden_eval.json`
- Produces: stdout JSON metrics and `eval_report.md` with Top-1, category results, p95 latency, errors.

- [ ] Küçük geçici eval girdisinden yüzde ve p95 hesaplayan başarısız test yaz.
- [ ] RED durumunu doğrula.
- [ ] `eval.py` içinde eval yükleme, metrik hesaplama ve rapor yazmayı uygula.
- [ ] Altın set üzerinde koşup `eval_report.md` üret; testleri tekrar çalıştır.

### Task 4: Bekleme ve oynatma arayüzü

**Files:**
- Create: `index.html`, `assets/waiting-loop.svg`, `assets/clips/*.svg`
- Test: `tests/test_ui_contract.py`

**Interfaces:**
- Consumes: catalog JSON and browser `routeQuery(query)` implementation matching `src/router.py` rules.
- Produces: waiting state, selected clip visual, transcript, reason, latency.

- [ ] Gerekli erişilebilir UI kimliklerini (`query`, `ask-button`, `waiting`, `result`) kontrol eden başarısız sözleşme testi yaz.
- [ ] RED durumunu doğrula.
- [ ] Tek sayfalık arayüzü, iki aşamalı bekleme->sonuç geçişi ve 12 özgün SVG kartı ile uygula.
- [ ] UI sözleşme testini ve yerel tarayıcı açılışını doğrula.

### Task 5: Teslim dokümantasyonu ve CI ön-kontrolü

**Files:**
- Create: `README.md`
- Modify: `eval_report.md`, `IMPLEMENTATION_PLAN.md`

**Interfaces:**
- Consumes: gerçek eval çıktısı.
- Produces: üç komutlu kurulum, demo kaydı için yer, AI Ajan Beyanı, tamamlanan görev işaretleri.

- [ ] README zorunlu bölümlerini kontrol eden başarısız metin testi yaz.
- [ ] RED durumunu doğrula.
- [ ] README ve dürüst AI Ajan Beyanını uygula; plan kutularını tamamlanan görevler için işaretle.
- [ ] `python .github/scripts/evaluate_pr.py --dir odev/9231118117-git-acil-servis` ve tüm birim testlerini çalıştır; 100/100 skorunu doğrula.
