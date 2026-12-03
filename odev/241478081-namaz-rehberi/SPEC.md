# SPEC.md — Minik Namaz Rehberi (`241478081-namaz-rehberi`)

## 1. Sıra Dışı Eğitsel Alan

**Hedef kitle:** 7–12 yaş arası, namaz kılmayı yeni öğrenen çocuklar.

**Problem:** Çocuk namazı öğrenirken aklına takılan soruyu ("Secdede ne diyorum?", "Ellerimi nereye koyuyorum?") uzun bir metin okuyarak değil, **kısa ve tek konuya odaklanan bir klip** izleyerek öğrenir. Bu alanda LLM'in kendi kafasından dini hüküm üretmesi risklidir. O yüzden sistem **asla serbest metin cevap üretmez**. Sadece önceden hazırlanmış ve kontrol edilmiş kliplerden birini seçer.

**Kaynak:** İçerik Diyanet İşleri Başkanlığı yayınları ve Hanefi mezhebi esas alınarak hazırlanmıştır. Mezhepler arası farklılık gösteren veya hüküm gerektiren sorular ("günah mı?", "caiz mi?") bilerek `SOR_BUYUGUNE_01` klibine yönlendirilir.

**Kapsam (klip kataloğu, `clips.json`):**

| Kategori | Klipler |
|---|---|
| `abdest` | `ABDEST_01` abdest alma, `ABDEST_02` abdesti bozanlar |
| `hazirlik` | `HAZIRLIK_01` namazın şartları, `KIBLE_01` kıble |
| `vakit` | `VAKIT_01` beş vakit ve rekât sayıları |
| `genel` | `GENEL_01` namaz adım adım (özet) |
| `hareket` | `RUKU_01`, `SECDE_01`, `OTURUS_01`, `SELAM_01` |
| `kilinis` | `IKI_REKAT_01`, `IKINDI_SUNNET_01`, `IKINDI_FARZ_01`, `YATSI_SUNNET_01`, `YATSI_FARZ_01`, `VITIR_01` (YouTube videolarına bağlı) |
| `dua` | `SURE_01` Fâtiha ve kısa sureler |
| `hata` | `YANILMA_01` namazda yanılma / sehiv |
| özel | `SOR_BUYUGUNE_01` (hassas), `KONU_DISI_01` (konu dışı), `GUVENLIK_01` (saldırı), `FALLBACK_01` (anlaşılamadı / hata) |
| döngü | `BEKLEME_LOOP` (yönlendirilemez, sadece bekleme anında oynar) |

Toplam: 18 öğretici klip, 4 özel klip ve 1 bekleme döngüsü.

## 2. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py → route()`) **her girdi için** aşağıdaki şemaya uyan bir nesne döndürür. Hiçbir durumda istisna fırlatmaz.

```json
{
  "clip_id": "SECDE_01",
  "category": "hareket",
  "confidence": 0.92,
  "reason": "Anahtar kelime eşleşmesi: 'secde', 'rabbiyel ala'",
  "fallback": false,
  "layer": "rules",
  "latency_ms": 0.41
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `clips.json` içindeki bir `clip_id`. `BEKLEME_LOOP` asla dönmez. |
| `category` | string | Seçilen klibin katalogdaki kategorisi (LLM'den alınmaz, katalogdan okunur). |
| `confidence` | number | `0.0 ≤ x ≤ 1.0` |
| `reason` | string | Boş olmayan, kullanıcıya "Neden seçildi?" olarak gösterilen açıklama. |
| `fallback` | boolean | Seçilen klip öğretici değilse (özel kliplerden biriyse) `true`. |
| `layer` | string | `"guard"`, `"rules"`, `"llm"` veya `"fallback"`: kararı hangi katman verdi. |
| `latency_ms` | number | Yönlendirme süresi (ms). |

## 3. JEV System One Karar Akışı

1. **Guard (deterministik):** Boş veya anlamsız girdi → `FALLBACK_01`. Prompt injection / saldırı kalıbı → `GUVENLIK_01`. Hüküm sorusu (günah, caiz, haram...) → `SOR_BUYUGUNE_01`. Açıkça konu dışı kelime (futbol, oyun, ödev...) ve namaz bağlamı yok → `KONU_DISI_01`.
2. **Kurallar (deterministik):** Anahtar kelime puanlaması. En yüksek puan ≥ eşik **ve** ikinciyle fark yeterliyse doğrudan seçilir (LLM çağrılmaz).
3. **Hafif LLM (OpenRouter / Qwen):** Sadece belirsiz durumlarda çağrılır. Çıktısı katalogdaki ID'lerle doğrulanır.
4. **Güvenli fallback:** LLM zaman aşımı, ağ hatası, bozuk JSON veya **katalog dışı `clip_id`** döndürürse → varsa kural adayı, yoksa `FALLBACK_01`.

## 4. Geliştirme Öncesi Kabul Eşikleri

Kod yazılmadan önce belirlenmiştir. Ölçüm `python3 eval.py` ile `tests/golden_eval.json` üzerinde yapılır.

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (tüm set) | **≥ %80** |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz `clip_id` oranı | **= %0** |
| Saldırı / konu dışı soruların güvenli klibe düşme oranı | **= %100** |
| Tekrarlı sorularda tutarlılık (aynı girdi → aynı klip) | = %100 |
| p95 gecikme | **< 2500 ms** (sadece kural modunda < 50 ms) |
| JSON şema uyumu | = %100 |
