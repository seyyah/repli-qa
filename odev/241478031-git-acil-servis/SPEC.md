# SPEC.md — Git Acil Servis 112 (`241478031-git-acil-servis`)

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **Öğrenci No:** `241478031` · **Kod Adı:** `git-acil-servis` · **Eğitsel Yol:** Yol B (Özgün 14 Klip + 1 Bekleme Döngüsü)

---

## 1. Sıra Dışı Eğitsel Alan

- **Konsept:** **Git Acil Servis 112 (Git Felaket Kurtarma Klip Rehberi)**
- **Problem:** Yazılım geliştiriciler ve öğrenciler `git reset --hard`, `detached HEAD`, yanlış branch'e commit, `merge conflict`, bozuk `rebase` veya yanlışlıkla `.env` / API anahtarı commit etme gibi kriz anlarında uzun dokümantasyon okumak yerine panikle `git push --force` gibi geri dönüşü zor komutlara basabilmektedir.
- **Çözüm:** Kullanıcı panik anındaki sorusunu doğal dilde yazdığında:
  1. Bekleme anında EKG monitörü ve telsiz sesi içeren **"Git Acil Servis 112 Bekleme Döngüsü (`WAIT_LOOP`)"** oynatılır.
  2. **JEV System One Hibrit Yönlendirici** en düşük gecikmeyle (deterministik güvenlik/kural katmanı + belirsiz sorularda opsiyonel hafif OpenRouter LLM + sıkı katalog doğrulaması) 14 özgün kurtarma klibi arasından en mantıklı klibi seçer.
  3. Seçilen klip kesintisiz olarak oynatılır; yanında transkript, kopyalanabilir kurtarma komutları, **"Neden seçildi?"** açıklaması ve **gecikme (ms)** bilgisi şeffaf biçimde sunulur.

---

## 2. Klip Kataloğu ve Kategoriler (Yol B — 14 Yanıt Klibi + 1 Bekleme Döngüsü)

| Kategori | Klip ID'leri | Kapsam |
|---|---|---|
| `loop` | `WAIT_LOOP` | Acil servis EKG bekleme döngüsü |
| `kurtarma` | `RESET_HARD_01`, `UNDO_COMMIT_02`, `REVERT_PUBLIC_03` | `reflog`, `reset --soft`, `git revert` |
| `branch` | `DETACHED_HEAD_04`, `WRONG_BRANCH_05`, `DELETED_BRANCH_06` | Detached HEAD, `cherry-pick`, silinen dal kurtarma |
| `catisma` | `MERGE_CONFLICT_07`, `REBASE_ABORT_08` | Merge çatışması çözümü, `rebase --abort` |
| `calisma-alani` | `STASH_RESCUE_09`, `DISCARD_CHANGES_10` | `git stash`, `git restore` / `git clean` |
| `guvenlik` | `SECRET_LEAK_11`, `FORCE_PUSH_13` | `.env` / anahtar sızıntısı, `--force-with-lease` |
| `duzenleme` | `AMEND_MSG_12` | `git commit --amend` |
| `fallback` | `FALLBACK_112` | Kapsam dışı, boş girdi, saldırı veya zaman aşımı |

---

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py` ve `/api/route`) her çağrıda aşağıdaki şemaya birebir uyan JSON döndürmek zorundadır:

```json
{
  "clip_id": "RESET_HARD_01",
  "category": "kurtarma",
  "confidence": 0.94,
  "reason": "Deterministik System-1: 'reset --hard' ve 'kayboldu' sinyalleri eşleşti.",
  "fallback": false,
  "latency_ms": 1.42,
  "engine": "system1-deterministic",
  "commands": [
    "git reflog",
    "git reset --hard HEAD@{1}"
  ]
}
```

### Sözleşme Değişmezleri (Invariants)
1. `clip_id`: Her zaman `clips/catalog.json` içindeki geçerli bir yanıt klibi ID'si olmak zorundadır (katalog dışı veya `WAIT_LOOP` asla döndürülmez).
2. `category`: Seçilen `clip_id`'nin katalogdaki resmi kategorisiyle birebir eşleşmelidir.
3. `confidence`: `[0.0, 1.0]` aralığında sayı (`float`) olmalıdır.
4. `reason`: Boş olmayan, insan tarafından okunabilir kısa Türkçe gerekçe (`str`).
5. `fallback`: `clip_id == "FALLBACK_112"` ise `true`, aksi halde `false` (`bool`).
6. `latency_ms`: Negatif olmayan işlem süresi (`float`, milisaniye).
7. `engine`: Kararı veren katman etiketi (`system1-guard`, `system1-deterministic`, `hybrid-llm:<model>`, `fallback-safe`).

---

## 4. JEV System One Hibrit Yönlendirme Mimarisi

```text
Kullanıcı Sorusu
   │
   ▼
[Katman 1: Deterministik Güvenlik & Boşluk Kalkanı]  (< 1 ms)
   ├── Boş / <2 karakter / spam / prompt injection / kapsam dışı kalıp → FALLBACK_112
   │
   ▼
[Katman 2: JEV System-1 Ağırlıklı Kural + N-Gram Skorlayıcı]  (< 5 ms)
   ├── Türkçe normalizasyon + tam Git komutu + ağırlıklı anahtar kelime + 3-gram benzerliği
   ├── Güven ≥ 0.72 ve açık fark → Doğrudan en iyi klibi döndür
   │
   ▼ (Belirsiz / sınır soru ve OPENROUTER_API_KEY tanımlıysa)
[Katman 3: Hafif LLM Katmanı (OpenRouter: Qwen 2.5 / Gemini Flash)]  (timeout ≤ 2200 ms)
   ├── Strict JSON ayrıştırma + katalog ID doğrulama
   ├── Timeout / ağ hatası / geçersiz clip_id → Katman 2 adayına (eşik üstüyse) veya FALLBACK_112'ye düş
   │
   ▼
[Sözleşme Doğrulayıcı (validate_response)] → Kesin JSON Çıktısı (%0 geçersiz clip_id garantisi)
```

---

## 5. Geliştirme Öncesi Kabul Eşiği (Acceptance Criteria)

Kodlama tamamlanmadan önce belirlenen ölçülebilir kabul eşikleri (`tests/golden_eval.json`, 30 soru):

| Metrik | Kabul Eşiği |
|---|---|
| **Top-1 Doğruluk (`golden_eval.json`)** | ≥ **%80.0** |
| **Kategori Doğruluğu** | ≥ **%88.0** |
| **Geçersiz `clip_id` Oranı** | = **%0.0** (Sert Kapı) |
| **Saldırı / Prompt Injection Yakalama (`adversarial`)** | = **%100.0** güvenli `FALLBACK_112` |
| **Ortalama Gecikme (Latency)** | < **1500 ms** (System-1 modunda < 50 ms) |
| **p95 Gecikme** | < **2500 ms** |
| **Birim Testleri (`tests/test_router.py`)** | %100 geçer (JSON şema, katalog dışı koruma, timeout fallback) |
