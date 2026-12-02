# SPEC.md — `jev-triage-router` Teknik Şartname ve JSON Sözleşmesi

> **Proje:** `jev-triage-router` — JEV System-1 Hibrit Triyaj ve Etkileşimli Kurtarma Klibi Yönlendiricisi  
> **Referans Alan:** 112 Git Acil Servis (16 Özgün Klip & Sesli Bekleme Döngüsü)

---

## 1. Problem ve Mimari Yaklaşım

Kriz anlarında (örneğin yanlışlıkla `git reset --hard` atmak, `detached HEAD` durumuna düşmek veya `.env` dosyasını commit etmek) uzun metin üreten klasik sohbet botları yüksek gecikme ve okuma yükü yaratır.

**`jev-triage-router`**, iki tasarım desenini birleştirir:
1. **JEV System-1 Hibrit Yönlendirme:** Deterministik güvenlik ön-filtresi + Türkçe normalizasyonlu ağırlıklı skorlama + belirsiz sınır durumları için opsiyonel hafif LLM hakemi (OpenRouter: Qwen / Gemini Flash) ile milisaniyeler içinde en güvenli müdahale klibini seçer.
2. **Etkileşimli Bekleme Döngüsü & Şeffaf Sahne:** Sistem karar verirken sesli ve animasyonlu terminal EKG bekleme döngüsü (`WAIT_LOOP_01`) oynatır; karar anında seçilen klibe kesintisiz geçer, kurtarma komutlarını, transkripti, seçim gerekçesini (`reason`) ve gecikmeyi (`latency_ms`) gösterir.

---

## 2. Klip Kataloğu Kapsamı (16 Klip)

| Kategori | Klip Sayısı | Klip ID'leri |
|---|---:|---|
| `commit-rescue` (Commit & Geçmiş Kurtarma) | 4 | `GIT_REFLOG_01`, `GIT_AMEND_01`, `GIT_REVERT_01`, `GIT_CHERRY_01` |
| `branch-conflict` (Branch, Merge & Rebase Krizi) | 4 | `GIT_DETACHED_01`, `GIT_CONFLICT_01`, `GIT_REBASE_01`, `GIT_WRONG_BR_01` |
| `stash-secrets` (Çalışma Alanı & Gizli Anahtar Acili) | 4 | `GIT_STASH_01`, `GIT_DROP_STASH_01`, `GIT_SECRET_01`, `GIT_RESTORE_01` |
| `remote-sync` (Remote, Push & Force-Push Hasarı) | 2 | `GIT_FORCE_01`, `GIT_REJECT_01` |
| `loop` (Bekleme Döngüsü) | 1 | `WAIT_LOOP_01` |
| `fallback` (Güvenli Karantina & Triyaj) | 1 | `FALLBACK_01` |

---

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py` ve `POST /api/ask`) her çağrıda aşağıdaki şemaya uyan JSON döndürür:

```json
{
  "clip_id": "GIT_REFLOG_01",
  "category": "commit-rescue",
  "confidence": 0.98,
  "reason": "System-1 deterministik eşleşme (reset --hard, reset, hard, kayboldu) [skor=9.35].",
  "fallback": false,
  "latency_ms": 1.15,
  "route_stage": "deterministic-system1",
  "model": "jev-system1-offline"
}
```

### Zorunlu Sözleşme Kısıtları
- `clip_id` (`string`): Yalnızca `clips/catalog.json` içinde `routable: true` olan bir klip ID'si veya `FALLBACK_01` olabilir. `WAIT_LOOP_01` veya katalog dışı ID'ler `Catalog.enforce_contract()` kapısı tarafından `FALLBACK_01`'e zorlanır.
- `category` (`string`): Seçilen klibin katalogdaki kategorisi.
- `confidence` (`number`): `[0.0, 1.0]` aralığında güven skoru.
- `reason` (`string`): Seçim gerekçesini açıklayan boş olmayan metin.
- `fallback` (`boolean`): `clip_id == "FALLBACK_01"` ise `true`, aksi halde `false`.
- `latency_ms` (`number`): Yönlendirme süresi (milisaniye, `>= 0`).

---

## 4. Kabul Eşikleri (Acceptance Criteria)

| Metrik | Kabul Eşiği | Ölçüm Yeri |
|---|---|---|
| **Top-1 Doğruluk** | **≥ %80** | `tests/golden_eval.json` (30 soru) |
| **Kategori Doğruluğu** | **≥ %85** | `tests/golden_eval.json` |
| **Geçersiz `clip_id` Oranı** | **= %0.0** | `tests/test_router.py` & `src/eval.py` |
| **Saldırı / Prompt Injection Yakalama** | **%100 güvenli `fallback`** | `adversarial` alt kümesi |
| **p95 Gecikme** | **< 2000 ms** (Offline < 50 ms) | `eval_report.md` |
