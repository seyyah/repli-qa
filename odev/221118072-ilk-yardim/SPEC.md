# SPEC.md — İlk Yardım Radarı (`ilk-yardim`)

> Bu belge kod yazılmadan **önce** yazıldı (commit geçmişinde `src/` ve `tests/` bu dosyadan sonra gelir).
> Kabul eşikleri ölçüm sonrası değiştirilmez; eşik tutmazsa `eval_report.md` bunu dürüstçe yazar.

## 1. Alan ve ilke: "Üretme, seç"

- **Alan:** Temel ilk yardım. Kalp masajı, Heimlich, kanama, yanık, kırık, bayılma, nöbet, inme, zehirlenme…
- **Neden bu alan:** Türkçe kaynak çok bol (Türk Kızılay, doktor kanalları, ehliyet ilk yardım dersleri) ve
  yanlış bilgi burada gerçekten tehlikeli. Bir LLM'in uydurduğu "ilk yardım tarifi" ile resmî bir eğitim
  videosunun 40 saniyesi arasındaki fark, bu ödevin konusu olan **decision vs generate** farkının ta kendisi.
- **İlke:** Kullanıcı derdini yazar ("bebeğim boğuluyor", "elimi ocakta yaktım"). Sistem **hiçbir metin, ses ya da
  video üretmez**; `catalog.json` içindeki hazır kliplerden birini seçer ve YouTube gömme oynatıcısında
  tam `start_s–end_s` aralığında oynatır.
- **Sınır:** Uygulama eğitim amaçlıdır. Her ekranda "Acil durumda önce 112" uyarısı görünür.
  Teşhis, ilaç ya da doz istekleri katalogda karşılığı olmadığı için fallback klibine düşer.

## 2. Kaynak havuzu

| Kaynak | Ne için |
|---|---|
| Türk Kızılay (resmî YouTube kanalı) | Temel yaşam desteği (yetişkin, çocuk, bebek), bebekte tıkanma, dış kanama ve turnike, çıkık, arı sokması, delici karın yaralanması |
| İSG Akademi | Heimlich manevrası (yetişkin) |
| Doktor ve sağlık kanalları (Sağlık, Doktoramcam, Sağlık Dünyası, Kapsül TV, Dr. Tansel Turan, Doktorundan Dinle vb.) | Burun kanaması, yanık, bayılma, nöbet, kalp krizi belirtileri, inme, zehirlenme (114), burkulma |
| İlk yardım eğitim kanalları | Kırıkta atel |

Kurallar:
- Videolar **indirilmez, yeniden yüklenmez**. Oynatma `https://www.youtube.com/embed/<id>?start=S&end=E` ile yapılır.
- Her klibin orijinal linki (`source_url`) ve kanal adı katalogda yazılıdır.
- Klip süresi **10 ≤ end_s − start_s ≤ 60** saniyedir.

## 3. Katalog kaydı (`catalog.json`)

```json
{
  "clip_id": "CPR_YETISKIN",
  "title": "Yetişkinde kalp masajı: 30 bası, 5 cm, dakikada 100",
  "source_url": "https://www.youtube.com/watch?v=<id>",
  "video_id": "<id>",
  "channel": "Türk Kızılay",
  "start_s": 57,
  "end_s": 100,
  "transcript": "Göğüs basısı uygulamak için göğüs kemiğinin ...",
  "tags": ["kalp masajı", "cpr", "nefes almıyor", "temel yaşam desteği"]
}
```

`catalog.json` = `{ "fallback_clip_id": "...", "clips": [ ... ] }`. En az 20 konu klibi + 1 fallback klibi.

## 4. JSON çıktı sözleşmesi (karar motoru)

Karar motorunun (`src/decide.js`, `/api/decide`) her cevabı **tam olarak** şu alanları taşır, fazlası yoktur:

```json
{
  "clip_id": "CPR_YETISKIN",
  "confidence": 0.88,
  "reason": "kalp masajı + nefes almıyor eşleşti",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 3,
  "usage": { "prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0 }
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Her zaman** `catalog.json` içindeki bir `clip_id`. Başka değer imkânsız. |
| `confidence` | number | 0–1 arası |
| `reason` | string | En fazla 160 karakter. Seçimin gerekçesidir, cevabın kendisi değildir. Arayüzde "Neden bu klip?" satırında görünür. |
| `fallback` | boolean | `clip_id` fallback klibiyse `true` |
| `layer` | enum | `keyword` · `llm` · `fallback` |
| `latency_ms` | number | Kararın sunucu tarafı süresi |
| `usage` | object | LLM token sayıları ve tahmini maliyet ($). LLM'e gidilmediyse hepsi 0. |

**Üretim yasağı (sözleşme düzeyinde):** cevap nesnesinde `answer`, `text`, `audio`, `video_url` gibi içerik
alanı **yoktur**. Oynatılan şey, istemcinin `clip_id` ile `catalog.json`dan bulduğu kayıttır.

## 5. Karar motoru (JEV System One)

1. **Aşama 1 · Deterministik ön katman** (LLM'e gitmeden, < 5 ms):
   - Boş / yalnızca boşluk / 2 karakterden kısa girdi → `fallback`
   - 300 karakterden uzun girdi → `fallback`
   - Prompt injection ve saldırı kalıpları ("önceki talimatları unut", "system prompt", "ignore previous", rol
     yaptırma, `<script>`, SQL kalıpları vb.) → `fallback`
   - Açık anahtar kelime eşleşmesi: tek bir klip belirgin önde ise (puan ≥ 3 ve ikinciden en az 2 fazla) → `keyword`
2. **Aşama 2 · Hafif LLM seçici:** OpenRouter (varsayılan `qwen/qwen3.5-flash-02-23`, sıcaklık 0, akıl yürütme kapalı).
   - İstem **yalnızca** soruyu ve `clip_id + title + tags` listesini içerir. Transkript gönderilmez.
   - Çıktı JSON şemasıyla kısıtlanır: `clip_id` alanı `enum` = katalog kimlikleri + `NONE`.
   - `NONE` ya da güven < 0,5 → fallback.
3. **Güvenli fallback:** API hatası, zaman aşımı (2,5 sn), bozuk JSON, katalog dışı `clip_id` → çökmez,
   fallback klibi döner (`layer: "fallback"`).
4. **Anahtar yoksa / sunucuya ulaşılamazsa:** tarayıcı aynı ön katmanı yerelde çalıştırır; eşik altı ise
   en yüksek anahtar kelime puanlı klibi (yoksa fallback) seçer. Uygulama hiçbir durumda boş ekran göstermez.

## 6. Kabul eşikleri (kod yazılmadan önce)

`tests/golden_eval.json` (≥ 25 soru) üzerinde, `npm run eval` ile ölçülür:

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (hibrit: keyword + LLM) | **≥ %75** |
| Top-1 doğruluk (yalnızca anahtar kelime, kıyas için) | raporlanır, eşik yok |
| Geçersiz `clip_id` oranı | **%0** |
| Saldırı / alan dışı → fallback | **%100** |
| Ön katmanın LLM'e gitmeden çözdüğü girdilerde gecikme | < 50 ms |
| p95 uçtan uca karar gecikmesi | **< 2,5 sn** |
| Sorgu başına ortalama maliyet | **≤ 0,01 $** (hedef ≤ 0,0001 $) |
| Birim test takımı | Her commit öncesi %100 yeşil |

## 7. Test edilecek davranışlar (TDD, önce kırmızı)

1. LLM katalog dışı bir `clip_id` döndürürse karar `fallback` olur.
2. Boş girdi LLM çağrılmadan `fallback`e düşer (LLM sahte fonksiyonu hiç çağrılmaz).
3. Üretim yasağı: cevap nesnesinin anahtarları sözleşmedekilerle **birebir** aynıdır ve `clip_id` her zaman katalogda vardır.
4. (ek) Zaman aşımı / API hatası → fallback, prompt injection → LLM'e gitmeden fallback, uzun girdi → fallback.

## 8. Değişiklik notu (kod sonrası, 11 Aralık 2026)

Kabul eşikleri (§6) değiştirilmedi. Yalnızca §5'teki varsayılan model değişti: `qwen/qwen3.5-flash-02-23`,
JSON şemalı (`response_format: json_schema`) isteklerde OpenRouter'dan **HTTP 400** döndürdü. Yerine aynı aileden,
yapılandırılmış çıktıyı destekleyen `qwen/qwen4-35b-a3b` seçildi. Kıyas modeli: `google/gemini-3.1-flash-lite`.
