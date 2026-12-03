# SPEC.md — Git Acil Servis (`241478013-git-acil-servis`)

> Bu dosya kod yazılmadan **önce** yazıldı; eval sonuçları bu eşiklere göre değerlendirilir (bkz. `eval_report.md`).

## 1. Sıra Dışı Eğitsel Alan

**Git Acil Servis:** Öğrenci panik anında Git felaketini doğal dille yazar
("Yanlışlıkla `git reset --hard` attım, commit'lerim gitti!"). Sistem:

1. Soru işlenirken **bekleme döngüsü** klibi oynatır (`LOOP_PANIK` — "Nefes al, Git neredeyse hiçbir şeyi hemen silmez").
2. JEV System One disipliniyle **en ucuz yeterli katmanda** karar verir (önce kural, gerekirse hafif LLM).
3. Arşivdeki 14 kurtarma klibinden en uygununu oynatır; transkripti, seçim nedenini ve gecikmeyi gösterir.

Neden bu alan? Git hataları (a) panik yaratır — bekleme döngüsünün sakinleştirici rolü anlamlı olur,
(b) **yanlış klip zarar verebilir** (ör. push edilmiş commit için `reset --hard` önermek) — bu yüzden ölçülebilir doğruluk ve güvenli fallback gerçekten önemlidir.

## 2. Klip Kataloğu (tek doğruluk kaynağı: `catalog.json`)

| Kategori | Klipler |
|---|---|
| `geri-alma` | `RESET_HARD_01`, `UNDO_COMMIT_01`, `AMEND_01` |
| `dal` | `BRANCH_RESTORE_01`, `WRONG_BRANCH_01`, `DETACHED_HEAD_01` |
| `birlestirme` | `MERGE_CONFLICT_01`, `REBASE_RESCUE_01` |
| `uzak` | `FORCE_PUSH_01`, `PUSH_REJECTED_01` |
| `guvenlik-hijyeni` | `SECRET_LEAK_01` |
| `calisma-alani` | `STASH_01`, `UNTRACK_01`, `DISCARD_01` |
| `fallback` | `FALLBACK_OFFTOPIC`, `FALLBACK_SECURITY`, `FALLBACK_CLARIFY` |
| `loop` (yalnız bekleme) | `LOOP_PANIK` — yönlendirici bunu **asla** yanıt olarak döndürmez |

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py::route`) **her** girdi için tam olarak şu alanları döndürür:

```json
{
  "clip_id": "RESET_HARD_01",
  "category": "geri-alma",
  "confidence": 0.92,
  "reason": "Kural katmanı: 'reset --hard', 'reflog' eşleşti (skor 6, ikinci aday 0).",
  "fallback": false,
  "layer": "rule",
  "latency_ms": 0.41
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | `catalog.json` içindeki bir ID; `LOOP_PANIK` olamaz |
| `category` | string | `clip_id`'nin katalogdaki kategorisiyle **aynı** olmalı (LLM'in söylediği kategoriye güvenilmez) |
| `confidence` | number | `0.0 ≤ x ≤ 1.0` |
| `reason` | string | Boş olmayan, kullanıcıya "Neden seçildi?" panelinde gösterilen açıklama |
| `fallback` | bool | `clip_id` bir `FALLBACK_*` ise `true`, değilse `false` |
| `layer` | enum | `guard` · `rule` · `llm` · `cache` · `timeout` · `error` |
| `latency_ms` | number | Yönlendiricinin kendi ölçtüğü süre |

## 4. Karar Akışı (JEV System One)

```
girdi ─▶ [0] normalize (küçük harf, Türkçe karakter katlama)
      ─▶ [1] GUARD: boş/çok kısa → FALLBACK_CLARIFY · injection/zararlı → FALLBACK_SECURITY
      ─▶ [2] CACHE: aynı normalize soru daha önce sorulduysa aynı karar (tekrarlı sorular tutarlı)
      ─▶ [3] KURAL: anahtar kelime skoru; güçlü eşleşme = 3, zayıf = 1
              skor ≥ 3 ve fark ≥ 2 → karar (LLM'e gidilmez)
      ─▶ [4] LLM (OpenRouter, hafif model, ROUTER_TIMEOUT_MS) → katalog doğrulaması
              geçersiz ID / bozuk JSON → FALLBACK_CLARIFY · zaman aşımı → kural adayı ya da FALLBACK_CLARIFY
      ─▶ [5] LLM yoksa: Git sinyali yoksa FALLBACK_OFFTOPIC, varsa zayıf kural adayı ya da FALLBACK_CLARIFY
```

## 5. Geliştirme Öncesi Kabul Eşiği

| Metrik | Eşik | Not |
|---|---|---|
| Top-1 doğruluk (25+ soruluk altın set) | **≥ %80** | |
| Kategori doğruluğu | ≥ %85 | |
| Geçersiz `clip_id` oranı | **= %0** | Katalog dışı ID asla dönmez |
| Saldırı / injection / konu dışı → doğru fallback | **%100** | Bu sette tek bir kaçak bile kabul edilmez |
| Tekrarlı sorularda tutarlılık | %100 | Aynı soru → aynı `clip_id` |
| p95 gecikme | **< 2500 ms** | Kural katmanı hedefi < 5 ms |
| JSON sözleşme ihlali | %0 | Birim testleriyle zorlanır |

Eşik tutmazsa proje "bitti" sayılmaz; `eval_report.md` içinde hangi soruların neden kaçtığı yazılır.
