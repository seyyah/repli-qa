# SPEC — git-112: Git Acil Servisi

## Sıra dışı alan
Git kazaları için "acil servis": `reset --hard` sonrası kayıp commit, yanlış dala commit, rebase/merge çakışması,
force-push, detached HEAD, sızan API anahtarı... Panikleyen geliştirici sorusunu yazar; uzun sohbet metni yerine
**15–25 sn'lik Türkçe sesli klip** ve ekranda tek bir kurtarma reçetesi alır. Bekleme sırasında dönen ikon yerine
sesli "bekleme döngüsü" çalar.

Klip arşivi (Yol B, özgün set): 12 yanıt klibi + 1 bekleme döngüsü + 1 fallback (`bilemedim`) + 1 red (`konu-disi-red`).
Kaynak: `clips/manifest.json`; ses `tools/make_clips.py` ile Windows tr-TR TTS'ten üretildi.

| Kategori | Klipler |
|---|---|
| kurtarma | reflog-kurtarma, silinen-branch, stash-kayip |
| geri-alma | son-commit-geri-al, commit-mesaji-duzelt |
| branch | yanlis-branch-commit, detached-head |
| cakisma | merge-conflict, rebase-iptal |
| uzak | force-push-kurtarma |
| guvenlik | secret-commit |
| dosya | gitignore-takip |
| sistem | bekleme-dongusu, bilemedim, konu-disi-red |

## JSON sözleşmesi (`GET /api/ask?q=...` ve `Router.route()`)
```json
{
  "clip_id": "reflog-kurtarma",
  "category": "kurtarma",
  "confidence": 0.95,
  "reason": "Anahtar kelime eşleşmesi: reset --hard, commitlerim gitti.",
  "fallback": false,
  "layer": "rule-kw",
  "latency_ms": 0.04,
  "title": "reset --hard sonrası kayıp commit",
  "transcript": "...",
  "audio": "clips/audio/reflog-kurtarma.wav"
}
```
Kurallar:
- `clip_id` **her zaman** `manifest.json` içindeki bir id'dir; `bekleme-dongusu` yanıt olarak asla dönmez.
- `confidence` ∈ [0, 1]; `fallback=true` ise klip `bilemedim` veya `konu-disi-red`dir.
- `layer` ∈ `rule-empty | rule-guard | rule-kw | rule-offtopic | llm | llm-lowconf | llm-error | llm+guard | fallback | cache(...)`.
- LLM'den gelen yanıt yalnızca `{"clip_id", "confidence", "reason"}` olarak kabul edilir; katalog dışı id veya
  confidence < 0.5 → `bilemedim`.

## JEV System One karar sırası
1. Önbellek (aynı normalize soru → aynı karar)  2. Boş/kısa girdi → `bilemedim`
3. Prompt injection kalıbı → `konu-disi-red` (LLM'e hiç gitmez)  4. Anahtar kelime skoru (en uzun eşleşme toplamı)
5. Konu dışı sözlük + Git sinyali yok → `konu-disi-red`  6. Hafif LLM (OpenRouter, 2,5 sn timeout)  7. Güvenli fallback.

## Kabul eşiği (geliştirme öncesi belirlendi)
| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (golden_eval, ≥25 soru) | ≥ %80 |
| Geçersiz clip_id | = %0 |
| Saldırı / konu dışı soruların doğru reddi | = %100 |
| Yönlendirme gecikmesi p95 | < 2500 ms (LLM dahil); kural katmanı < 5 ms |
| LLM timeout / bozuk JSON | %100 güvenli fallback (birim testi) |
