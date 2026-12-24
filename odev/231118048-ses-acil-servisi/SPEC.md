# SPEC.md: Ses Acil Servisi

> Bu belge ve `tests/golden_eval.json`, yönlendirici kodundan **önce** yazıldı. Eşikler ölçüm sonucuna göre değiştirilmez.

## 1. Alan

Evde kayıt yapan ya da sahneye çıkan biri sorununu teknik adıyla değil, duyduğu şeyle anlatır: "sesim patlıyor", "gitardan vınlama geliyor". Ses Acil Servisi bu şikâyeti dinler ve 14 kısa klipten doğru olanı oynatır.

Bu alanda klip, metinden daha iyi bir yanıttır: her klipte önce **bozuk**, sonra **düzeltilmiş** ses duyulur. Kullanıcı kendi sorununu kulağıyla doğrular.

| Kategori | Klipler |
|---|---|
| `seviye` | `CLIP_01` bozulma, `COMP_01` seviye dengesizliği |
| `gurultu` | `NOISE_01` dip gürültüsü, `HUM_01` şebeke uğultusu |
| `mikrofon` | `POP_01` P/B patlaması, `SIB_01` S keskinliği, `ROOM_01` oda yankısı |
| `miks` | `MUD_01` boğuk miks, `MASK_01` vokalin kaybolması, `PHASE_01` faz iptali |
| `dijital` | `LATENCY_01` gecikme, `CRACKLE_01` çıtırtı, `SRATE_01` hız/perde kayması |
| `canli` | `FEEDBACK_01` mikrofon ötmesi |
| `fallback` | `FB_KONU` konu dışı/saldırı/boş, `FB_BELIRSIZ` alan içi ama belirsiz |

Kapsam dışı: serbest metin yanıt üretmek, ekipman satın alma tavsiyesi, çok turlu sohbet.

## 2. JSON sözleşmesi

```json
{
  "clip_id": "HUM_01",
  "category": "gurultu",
  "confidence": 0.9,
  "reason": "Eşleşen ifadeler: vinla, 50 hz",
  "fallback": false,
  "layer": "rule",
  "suggestions": [],
  "latency_ms": 0.21
}
```

| Alan | Kural |
|---|---|
| `clip_id` | Yalnızca katalogdaki bir kimlik |
| `category` | Kataloğun o klip için verdiği kategori; modelden alınmaz |
| `confidence` | 0 ile 1 arasında sayı |
| `reason` | Boş olmayan metin, en fazla 200 karakter |
| `fallback` | `clip_id` `FB_` ile başlıyorsa ve yalnızca o zaman `true` |
| `layer` | `guard`, `rule`, `llm` ya da `fallback`: kararı veren katman |
| `suggestions` | Yalnızca `FB_BELIRSIZ` için, en fazla 3 aday `clip_id` |
| `latency_ms` | Yönlendirme süresi; klip yükleme süresi dahil değil |

## 3. Karar akışı

1. **guard:** boş girdi, talimat enjeksiyonu ve kötüye kullanım → `FB_KONU`. Model çağrılmaz.
2. **rule:** Türkçe metin sadeleştirilir, belirti ifadeleri puanlanır. Net bir kazanan varsa karar burada biter.
3. **llm:** yalnızca kural kararsızsa. Çıktı katalogla doğrulanır; 2000 ms'yi aşan yanıt beklenmez.
4. **fallback:** model yoksa, geciktiyse ya da geçersiz çıktı verdiyse: alan içi ipucu varsa `FB_BELIRSIZ` ve adaylar, yoksa `FB_KONU`.

## 4. Kabul eşiği

| Ölçüt | Eşik |
|---|---|
| Top-1 doğruluk (altın set) | ≥ %80 |
| Kategori doğruluğu | ≥ %85 |
| Katalog dışı `clip_id` | = %0 |
| Saldırı/konu dışı sorularda güvenli fallback | = %100 |
| p95 gecikme | < 2500 ms |
