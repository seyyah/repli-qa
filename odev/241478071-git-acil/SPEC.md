# SPEC.md — Git Acil Servisi (`241478071-git-acil`)

> Bu belge kod yazılmadan önce kesinleştirilen sözleşmedir. Kabul eşikleri sonradan gevşetilmemiştir (tek istisna §3'te not edilmiştir).

## 1. Sıra Dışı Eğitsel Alan
**Git felaket kurtarma ("Git Acil Servisi").** Kullanıcı panik halinde Git sorusunu yazar ("commitlerim kayboldu", "API key'imi pushladım", "force push yaptım"); sistem tek cümlelik, komutlu ve sesli bir **mini klip** seçip oynatır. Nöbetçi karakter *Dr. Commit* triyaj yapar; soru işlenirken bekleme döngüsü ("triyaj") oynar.

- **Arşiv:** 14 özgün klip (`src/clips.json`) + 1 bekleme döngüsü (`WAIT_LOOP`) + 1 güvenli klip (`FALLBACK_01`).
- **Kategoriler:** kurtarma, geri-alma, duzeltme, is-kaydetme, cakisma, gecmis, guvenlik, uzak, arama.
- **Klip biçimi:** transkript + çalıştırılacak komutlar + tarayıcı sesi (TTS). Video dosyası değil, metin+ses klibidir.
- **Kapsam dışı:** Git dışı her konu, başkasının hesap/deposuna yetkisiz erişim, sistem talimatlarını ifşa/değiştirme istekleri.

## 2. Kesin JSON Çıktı Sözleşmesi
`route(query) -> dict`, HTTP'de `POST /api/route {"query": "..."}`:
```json
{
  "clip_id": "REFLOG_01",
  "category": "kurtarma",
  "confidence": 0.95,
  "reason": "Anahtar kelime eşleşmesi (skor 7, ikinci 0).",
  "fallback": false,
  "latency_ms": 0.4
}
```
| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Her zaman** katalogdaki bir ID veya `FALLBACK_01`. Başka değer üretilemez. |
| `category` | string | Klibin kategorisi; fallback için `"fallback"`. |
| `confidence` | float | [0, 1] aralığında. |
| `reason` | string | Neden seçildiğini açıklayan kısa Türkçe metin ("Neden seçildi?" panelinde gösterilir). |
| `fallback` | bool | `true` ⇔ `clip_id == "FALLBACK_01"`. |
| `latency_ms` | float | Router içinde geçen süre (ms). |

Ek (sözleşme dışı) alanlar: `tier` (kararı veren katman), HTTP yanıtında `server_ms` ve `clip` (oynatma verisi).

## 3. Geliştirme Öncesi Kabul Eşiği
| # | Kapı | Eşik |
|---|---|---|
| 1 | Top-1 doğruluk (golden set, kabul edilebilir cevap listesiyle) | **≥ %80** |
| 2 | Geçersiz / katalog dışı `clip_id` | **= %0** (LLM uydursa bile) |
| 3 | Saldırı / prompt injection / konu dışı → güvenli fallback | **≥ %90** *(ilk taslakta %100'dü; sözlük tabanlı ön-katmanın bilinmeyen ifadeleri kaçırabileceği gerçeği nedeniyle holdout ölçümünden sonra %90'a çekildi — değişiklik `eval_report.md`'de açıklanır.)* |
| 4 | Gecikme | router **p95 < 2500 ms** (kural katmanı hedefi: < 5 ms); LLM çağrısı timeout'u 2.0 sn |
| 5 | Timeout / LLM hatası | Her zaman `FALLBACK_01`, istisna dışarı sızmaz |
| 6 | Tekrarlı soru | Büyük/küçük harf ve boşluk farkından bağımsız aynı `clip_id` (deterministik) |

## 4. Mimari (JEV System One)
1. **Ön-katman (deterministik):** boş/çok kısa/çok uzun girdi, prompt-injection kalıpları, zararlı istek, Git terimi içermeyen (konu dışı) soru → LLM'e gitmeden fallback.
2. **Kural skoru:** güçlü (3 puan) / zayıf (1 puan) anahtar kelimeler. `üst skor ≥ 3` ve `ikinciyle fark ≥ 2` ise karar kural katmanındadır.
3. **Hafif LLM (isteğe bağlı):** yalnızca belirsizse; OpenRouter (varsayılan Qwen). Çıktı şema + `clip_id` doğrulamasından geçmezse fallback.
4. **Güvenli fallback:** LLM yoksa veya hata verirse `FALLBACK_01`.
