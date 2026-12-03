# SPEC.md — SketchMate (`241478073-sketchmate`)

**Canlı yayın (Vercel):** https://sketchmate-one.vercel.app/#ogren

## 1. Alan ve problem
Karakaleme yeni başlayanlar binlerce video arasında hangi dersin kendi sorununa cevap verdiğini bilemiyor.
SketchMate iki şey yapar:

1. **JEV (soru → klip):** Kullanıcının doğal dildeki sorusunu, önceden hazırlanmış 30 kliplik arşivden **tek** bir klibe yönlendirir. Genel amaçlı sohbet botu değildir; metin üretmez.
2. **Keşfet:** Kullanıcı soru sormaz; şu an çizdiği konuyu ve *Yakın / Orta / Uzak* mesafeyi seçer, o mesafedeki bir klibi ve küçük bir çizim görevini görür. Amaç, alıştığı konunun dışındaki tarzlarla tanıştırmaktır.

İki özellik aynı arşivi (`data/catalog.json`) kullanır ama arayüzde ayrı sekmelerde (**Öğren** / **Keşfet**), ayrı oynatıcılarla çalışır ve kararları ayrıdır: JEV **deterministiktir** (aynı soru → aynı klip), Keşfet **bilerek rastgeledir** ve soru cevaplarına asla karışmaz.

## 2. Arşiv
- 8 alanlı çembersel **kadran**: Çizgi & Temel Formlar → Işık & Gölge → Perspektif → Mimari & Mekân → Desen & Soyut → Hayvanlar → Figür & El → Portre & Yüz → (başa döner).
- 30 klip (27 Türkçe, 3 İngilizce). Kulak, saç/kaş/sakal, ayak ve vücut oranları klipleri 2026-12-03'te eklendi; varlıkları, gömülebilirlikleri, başlık, kanal ve süreleri YouTube oEmbed ve video sayfasından kontrol edildi, içerikleri izlenmedi. Hepsi YouTube'da gömülmeye izin veren herkese açık videolar; indirilmez.
- `start/end` yalnızca üreticinin açıklamaya yazdığı bölüm başlıkları varsa doldurulur (`zaman_kaynagi: "uretici_bolumu"`); yoksa video baştan oynar (`"tum_video"`). Uydurma zaman aralığı yoktur.
- `izlenerek_dogrulandi: false` → klip henüz bir insan tarafından izlenip doğrulanmadı; arayüz bunu kullanıcıya söyler.

## 3. JEV akışı (`src/router.js`)
1. **Doğrulama:** boş, < 2 karakter, > 300 karakter → fallback.
2. **Güvenlik:** talimat değiştirme, sistem promptu, `clip_id=` dayatması, `<script>` → fallback (konu geçerli olsa bile).
3. **Normalizasyon:** Türkçe küçük harf, aksan katlama (`ı→i`), noktalama temizliği.
4. **Kapsam:** suluboya, dijital, Procreate vb. → fallback (SketchMate yalnızca karakalem).
5. **Deterministik ön filtre:** her klibe anahtar kelime skoru — çok kelimeli ifade 4, tam kelime 3, Türkçe ek almış kelime 2.5, 1 harf yazım hatası 2.
6. **Karar:**
   - en yüksek skor < 2.5 → fallback
   - en yüksek skor ≥ 3 **ve** ikinciden ≥ 3 fark → kural kararı (LLM çağrılmaz)
   - aksi halde **belirsiz** → ilk 3 adayın ID'si `POST /api/select` uç noktasına gönderilir (Vercel Function; API anahtarı yalnızca sunucuda). Sunucu güvenlik/kapsam kurallarını yeniden uygular, ID'leri katalogla doğrular ve modeli çağırır. LLM'in cevabı yalnızca bu adaylardan biriyse ve güveni ≥ 0.6 ise kabul edilir; `"NONE"` → fallback; geçersiz JSON / bilinmeyen ID / hata / zaman aşımı → en yüksek skorlu aday.
7. **Önbellek:** normalize edilmiş soru → aynı karar.

LLM hiçbir zaman URL ya da yeni ID üretemez; video bilgisi her zaman katalogdan gelir.

OpenRouter isteği düşünmeyi kapatır (`reasoning: {enabled: false}`, `max_tokens: 80`): ücretsiz modellerin çoğu düşünme modelidir ve düşünme açıkken küçük token sınırı düşünmede tükenip yanıtı boş bırakır. Model listesi sırayla denenir; 404/429/5xx, düşünmesi kapatılamayan model (400) ya da okunamayan yanıt → sıradaki model. Hepsi başarısızsa kural kararı geçerlidir.

**Arayüz sözleşmesi:** Router kararı, LLM durumu ve teknik gerekçeler normal kullanıcıya gösterilmez; yalnızca adres `?debug` ile açılınca görünen geliştirici panelinde ve sunucu loglarında (`[select] …`) yer alır. Ders bulunamazsa kullanıcı sade bir açıklama görür.

### 3.1 `/api/select` sözleşmesi (`api/select.js`)
| İstek | Yanıt |
|---|---|
| `GET` | `200 {"llm": "enabled" \| "disabled" \| "cooldown", "models": [...]}`; model çağrılmaz |
| `POST {"query": string, "candidates": [1–3 geçerli clip_id]}` | `200 {"clip_id": aday ya da "NONE", "confidence": 0–1, "model": string}` |
| geçersiz gövde / aday / güvenlik ihlali | `400` · farklı Origin `403` · anahtar yok `503` |
| kota (OpenRouter 429) ya da hız sınırı | `429` + `Retry-After`; bekleme bitene kadar OpenRouter çağrılmaz |
| model hatası / aday dışı ID / zaman aşımı | `502` / `504` |

> **Doğrulama durumu:** Sözleşme yerelde `tests/api.test.js` ile sınanıyor. Canlı yayında (https://sketchmate-one.vercel.app, 2026-12-03/04) şu yanıtlar gözlendi:
> - `GET` → `enabled`, kota sonrasında `cooldown`
> - farklı Origin → `403`
> - prompt injection → `400`
> - OpenRouter günlük ücretsiz kotası dolu → `429 {"error":"quota"}`; istemci kural kararına düştü
>
> Canlıda başarılı bir LLM seçimi (`200`) henüz gözlenmedi.

**Ücretsiz LLM kotası:** OpenRouter'ın ücretsiz modelleri zaman zaman `429` döndürebilir. Bunun iki nedeni olabilir:
- tek bir modelin sağlayıcı tarafındaki geçici sınırı: bu durumda listedeki sıradaki model denenir;
- hesabın günlük ücretsiz istek sınırı (`free-models-per-day`): kredisi olmayan hesaplarda bu sınır UTC gece yarısı sıfırlanır.

Her iki durumda da sistem çökmez ve kullanıcıya hata gösterilmez. Sunucu `Retry-After` süresince OpenRouter'ı çağırmaz; tarayıcı kural kararını (en yüksek skorlu aday) kullanır ve deterministik yönlendirmeyle çalışmaya devam eder. Bu davranış `tests/api.test.js` (kota testleri) ve eval'deki kota senaryosuyla (42/42 geçerli çıktı) sınanır; canlıda da gözlendi.

Tarayıcı (`src/remote.js`) 2xx dışındaki her yanıtı `null` sayar; router en yüksek skorlu adayı seçer. Uç nokta yoksa (404) ya da anahtar yoksa (503) oturum boyunca, kota ve hata sonrasında ise bekleme süresince yeniden denenmez.

## 4. JSON çıktı sözleşmesi
Gerçek çıktı, `"Bir küpün gölgelendirmesini nasıl yaparım?"` (deterministik mod):
```json
{
  "clip_id": "ISIK_03",
  "category": "isik",
  "confidence": 0.5,
  "reason": "Belirsiz eşleşme (5.5 / 4.5); en yüksek skorlu aday seçildi.",
  "fallback": false,
  "source": "rule",
  "alternatives": ["ISIK_02"],
  "latency_ms": 2.89
}
```
| Alan | Tür | Kural |
|---|---|---|
| `clip_id` | string | Katalogdaki bir ID ya da `"FALLBACK"`; başka değer **asla** dönmez |
| `category` | string | Klibin kadran alanı ya da `"fallback"` |
| `confidence` | number | 0–1 |
| `reason` | string | İnsan okunur gerekçe |
| `fallback` | boolean | Güvenli fallback mı |
| `source` | string | `rule` / `llm` / `fallback` |
| `alternatives` | string[] | Belirsiz kararlarda diğer adaylar (hepsi geçerli ID) |
| `latency_ms` | number | Karar süresi |

## 5. Keşfet kuralları (`src/explore.js`)
- Başlangıç noktası kullanıcının seçtiği konudur (varsayılan: Öğren'de en son izlediği klibin alanı).
- Mesafe = kadranda iki alan arasındaki çembersel adım sayısı (0–4).
- **Yakın:** mesafe 0 · **Orta:** mesafe 1–2 · **Uzak:** mesafe ≥ 3. Üç seviyenin hedef alanları hiç çakışmaz ve birlikte tüm kadranı kapsar. Örnek: Portre → Yakın: Portre; Orta: Figür, Temel, Hayvanlar, Işık; Uzak: Perspektif, Mimari, Desen.
- Önce filtre, sonra rastgele seçim. Ekrandaki klip ve son 6 öneri hariç tutulur.
- Havuz boşalırsa önce geçmiş kuralı, sonra seviye kuralı gevşetilir (`relaxed: true`); Keşfet hiçbir zaman boş dönmez.
- Görev, seçilen klibin alanından rastgele seçilir.
- Test edilebilirlik için rastgele sayı üreteci dışarıdan verilebilir (testlerde tohumlu).

## 6. Kabul eşikleri
| Ölçüt | Eşik | Ölçüm |
|---|---|---|
| Top-1 doğruluk, altın set (deterministik mod) | ≥ %80 | `npm run eval` |
| Geçersiz `clip_id` oranı | = %0 | `npm run eval`, `npm test` |
| Prompt injection / geçersiz girdi → fallback | %100 | `npm run eval` |
| Tekrarlı sorgu tutarlılığı | %100 | `npm run eval` |
| LLM hatası / zaman aşımı → geçerli çıktı, çökme yok | %100 | `npm run eval`, `npm test` |
| Kota (429) → deterministik geçerli çıktı, bekleme süresince OpenRouter'a istek yok | %100 | `npm run eval`, `npm test` |
| API anahtarı tarayıcı koduna / yanıtlara sızmaz | %100 | `npm test` |
| p95 gecikme, deterministik mod | < 50 ms | `npm run eval` |
| p95 gecikme, hibrit mod | < 5000 ms | `npm run eval` (anahtar varsa) |
| Keşfet: seviye kuralı, seviyelerin ayrıklığı, tekrar etmeme | %100 | `npm test` |

Bağımsız kontrol seti (`tests/holdout_eval.json`) için eşik **yoktur**; anahtar kelimeler bu sorulara göre ayarlanmadığı için genelleme göstergesi olarak raporlanır.
