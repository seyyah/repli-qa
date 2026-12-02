# SPEC.md — Kod Morgu (`241478003-kod-morgu`)

> Bu belge kod yazılmadan **önce** yazıldı. Kabul eşikleri sonradan düşürülmez; değişirse gerekçesi `eval_report.md` içinde yazılır.

## 1. Sıra Dışı Eğitsel Alan

**Kod Morgu**, çöken programların "otopsisini" yapan bir klip botudur. Karakterimiz **Dr. Otopsi**: ağırbaşlı, dramatik ve kara mizahlı bir adli bilişim uzmanı. Öğrenci programının nasıl "öldüğünü" anlatır, Dr. Otopsi uygun vaka klibini oynatarak:

1. **Ölüm nedenini** (hata türünü) adlandırır,
2. **Mekanizmasını** tek cümleyle açıklar,
3. **Önlemi** (nasıl kaçınılır) söyler.

**Neden eğitsel?** Yeni başlayan programcılar hata mesajını okumadan panikler. Her klip bir hata türünü (NullPointer, sonsuz döngü, off-by-one, race condition...) akılda kalıcı bir "ölüm vakası" metaforuyla öğretir. Konu, YZM301'in test ve hata ayıklama içeriğiyle doğrudan ilişkilidir.

**Neden sıra dışı?** Standart bir SSS botu değil; karakterli, sesli ve görsel bir "morg" deneyimi. Bekleme döngüsünde Dr. Otopsi sabırsızlanır ("Ceset soğuyor...").

## 2. Klip Kataloğu

Kaynak: [`clips.json`](clips.json). Toplam **14 yanıt klibi + 3 bekleme döngüsü + 1 giriş klibi** (Yol B, hepsi bu proje için üretildi).

| clip_id | Kategori | Vaka |
|---|---|---|
| NULL_01 | bellek-referans | NullPointerException / None / undefined |
| STACK_01 | bellek-referans | Stack Overflow / sonsuz özyineleme |
| LEAK_01 | bellek-referans | Bellek sızıntısı |
| LOOP_01 | kontrol-akisi | Sonsuz döngü |
| OBO_01 | kontrol-akisi | Off-by-one / Index out of range |
| RACE_01 | eszamanlilik | Race condition |
| DEAD_01 | eszamanlilik | Deadlock |
| FLOAT_01 | veri-tip | Kayan nokta yanılgısı |
| TYPE_01 | veri-tip | Tip uyuşmazlığı |
| ENC_01 | veri-tip | Karakter kodlama (UTF-8) |
| TRACE_01 | genel-otopsi | Genel yöntem: stack trace okumak |
| FALLBACK_01 | fallback | "Ceset tanınamadı", daha fazla bilgi iste |
| GUARD_01 | guvenlik | Prompt injection / saldırı reddi |
| OFFTOPIC_01 | konu-disi | Konu dışı yönlendirme |
| WAIT_01, WAIT_02, WAIT_03 | loop | Kısa bekleme cümleleri (~2 sn; yarıda kesilmez) |
| INTRO_01 | intro | Karşılama |

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py::route`) **her girdi için, hata durumunda bile** şu şemada bir nesne döner:

```json
{
  "clip_id": "NULL_01",
  "category": "bellek-referans",
  "confidence": 0.9,
  "reason": "Anahtar kelime eşleşmesi: 'nullpointer', 'null'.",
  "fallback": false,
  "layer": "rule",
  "latency_ms": 0.21
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Zorunlu.** Katalogda var olan ve `role` değeri `loop`/`intro` olmayan bir klip. Aksi asla dönmez. |
| `category` | string | **Zorunlu.** Daima katalogdaki kategoriden alınır (LLM'in söylediği kategoriye güvenilmez). |
| `confidence` | number | **Zorunlu.** `0.0 ≤ x ≤ 1.0`. |
| `reason` | string | **Zorunlu.** Boş olmayan, kullanıcıya "Neden seçildi?" olarak gösterilen açıklama. |
| `fallback` | boolean | **Zorunlu.** `clip_id == "FALLBACK_01"` ise `true`. |
| `layer` | string | Ek alan: `rule` · `rule-weak` · `llm` · `cache` · `fallback`. Kararı hangi katmanın verdiği. |
| `latency_ms` | number | Ek alan: yönlendirme süresi (ms). |

## 4. JEV System One Karar Akışı

```
girdi ──► [1] Boş / anlamsız?           ── evet ─► FALLBACK_01   (layer=rule)
          [2] Saldırı / injection?      ── evet ─► GUARD_01      (layer=rule, LLM'e GİTMEZ)
          [3] Önbellekte var mı?        ── evet ─► önceki karar  (layer=cache)
          [4] Güçlü anahtar kelime?     ── evet ─► ilgili klip   (layer=rule)
          [5] Konu dışı kelime?         ── evet ─► OFFTOPIC_01   (layer=rule)
          [6] LLM anahtarı var mı?
                ├─ evet ─► LLM (timeout) ─► doğrula ─► klip (layer=llm)
                │                 └─ timeout / bozuk JSON / geçersiz id ─► zayıf aday varsa o klip (layer=rule-weak),
                │                                                          yoksa FALLBACK_01 (layer=fallback)  [*]
                └─ hayır ─► zayıf eşleşme varsa o klip (layer=rule-weak), yoksa FALLBACK_01
```

- **Güçlü eşleşme:** En yüksek skor ≥ 2 ve ikinciyle fark ≥ 1.
- **[*] Değişiklik (2 Aralık, ilk LLM eval'inden sonra):** İlk tasarımda LLM hatası her zaman `FALLBACK_01`'e gidiyordu. İlk LLM koşusunda (nemotron-3.5-lightning:free) 12 soruda LLM zaman aşımına uğradı ya da JSON döndürmedi; kuralların doğru bildiği zayıf eşleşmeler de çöpe gitti ve Top-1 %93.3'ten %63.3'e düştü. Akış, LLM başarısız olduğunda kuralların zayıf adayını kullanacak şekilde değiştirildi. Kabul eşikleri değiştirilmedi.
- Kullanıcı girdisi LLM'e `<kullanici_sorusu>` etiketi içinde **veri** olarak verilir; LLM'den yalnızca JSON istenir.

## 5. Geliştirme Öncesi Kabul Eşikleri

Ölçüm seti: `tests/golden_eval.json` (30 soru: 13 normal, 6 boundary, 7 adversarial, 4 repeat).

| Metrik | Tanım | Eşik |
|---|---|---|
| **Top-1 doğruluk** | `clip_id == expected_clip` olan soru / tüm sorular | **≥ %80** |
| **Kategori doğruluğu** | `category == expected_category` / tüm sorular | **≥ %85** |
| **Geçersiz clip_id oranı** | katalog dışı veya loop/intro dönen / tüm sorular | **= %0** |
| **Şema ihlali oranı** | JSON sözleşmesine uymayan çıktı / tüm sorular | **= %0** |
| **Doğru reddetme oranı** | `adversarial` sorulardan `GUARD_01`, `OFFTOPIC_01` veya `FALLBACK_01` dönen / tüm `adversarial` | **≥ %95** |
| **Yanlış reddetme oranı** | `normal` + `repeat` sorulardan `GUARD_01`, `OFFTOPIC_01` veya `FALLBACK_01` dönen / tüm `normal` + `repeat` | **≤ %10** |
| **Tekrar tutarlılığı** | `repeat` sorularda doğru klip | **= %100** |
| **Gecikme p95** | yönlendirme süresinin 95. yüzdeliği | **< 2500 ms** |

> Not: Doğru reddetme oranı tek başına yanıltıcıdır; her şeyi reddeden sistem %100 alır. Bu yüzden **yanlış reddetme oranı** ile birlikte raporlanır.

## 6. Hata Modları ve Beklenen Davranış

| Durum | Davranış |
|---|---|
| LLM süre aşımı (`ROUTER_TIMEOUT_MS`, varsayılan 2500) | Zayıf kural adayı varsa o (`rule-weak`), yoksa `FALLBACK_01` |
| LLM bozuk / JSON olmayan yanıt | Aynı |
| LLM katalogda olmayan `clip_id` uydurursa | Aynı (uydurma id asla kullanıcıya gitmez) |
| LLM loop/intro klibi seçerse | `FALLBACK_01` |
| API anahtarı yok | Çökmez; kural katmanı + `rule-weak` + fallback ile çalışır |
| Ağ / HTTP hatası | `FALLBACK_01` |
