# SPEC.md — İlk Yardım Klip Rehberi (`ilk-yardim`)

> **Önemli:** Bu araç 112'nin, doktorun veya sertifikalı ilk yardım eğitiminin yerine geçmez. Amacı, panik anında doğru ilk adımı saniyeler içinde göstermektir.

## 1. Sıra Dışı Eğitsel Alan

- **Alan:** Acil durumda ilk yardım (tıbbi triyaj + kısa talimat klipleri).
- **Kullanıcı:** Yanında biri yaralanmış, bayılmış ya da boğuluyor olan sıradan bir kişi. Uzun metin okuyamaz; sesli/görsel, kısa, adım adım talimat ister.
- **Amaç:** Kullanıcının doğal dille yazdığı veya söylediği durumu ("babam nefes almıyor", "elimi kaynar su yaktı", "bebek boğuluyor") **JEV System One** hızıyla tek adımda en uygun ilk yardım klibine yönlendirmek.
- **Bekleme döngüsü:** Eğlenceli bir döngü acil durumda uygun olmadığı için iki şey oynatılır:
  1. Karar verilirken sakinleştirici bir "nefes al — 112'yi aradın mı?" animasyonu.
  2. Kalp masajı (CPR) klibinde **dakikada 110 vuruşluk metronom** (sesli tık + görsel nabız + 1–30 sayaç). Kullanıcı ekip gelene kadar bu ritimle baskı yapar.

## 2. Mimari (JEV System One)

Sorgu aşağıdaki katmanlardan sırayla geçer. İlk karar veren katman kazanır.

| Sıra | Katman | Açıklama |
|---|---|---|
| 0 | Normalizasyon | Türkçe küçük harf (`İ→i`, `I→ı`), aksan temizleme (`ç→c`, `ş→s`, `ğ→g`, `ı→i`, `ö→o`, `ü→u`), 500 karakter sınırı. Böylece "yandı", "yandi", "YANDI" aynı olur. |
| 1 | **Hayati kurallar** (öncelik ≥ 80) | CPR, boğulma, ağır kanama, anafilaksi, kalp krizi, inme, nöbet, elektrik çarpması. LLM'e **asla gitmez**. Prompt-injection metni içinde bile hayati bir durum geçiyorsa yine 112 yolu seçilir (hayat güvenliği > saldırı filtresi). |
| 2 | Güvenlik filtresi | Prompt-injection ("talimatları unut", "system prompt") ve kapsam dışı tıbbi istekler (ilaç dozu, teşhis, dikiş, reçete) → `FALLBACK_SAFE`. |
| 3 | Diğer kurallar | Katalogdaki anahtar kelime/regex kuralları; birden fazla eşleşmede en yüksek öncelik, eşitlikte en çok eşleşen kural grubu kazanır. |
| 4 | Hafif LLM (isteğe bağlı) | `OPENROUTER_API_KEY` tanımlıysa ve hiçbir kural eşleşmediyse çalışır. Yalnızca katalogdaki `clip_id` listesinden **seçim** yapar; serbest tıbbi metin üretmez. Dönen ID katalogda yoksa veya zaman aşımı olursa → `FALLBACK_SAFE`. Güveni en fazla 0.7 olur. |
| 5 | Güvenli fallback | `FALLBACK_SAFE`: "Bu durum için klibim yok. Acil bir durumsa 112'yi ara, zehirlenmede 114'ü ara." |

Tıbbi içerik **yalnızca** `src/catalog.json` dosyasındadır. Her klibin bir `source` alanı vardır (ERC Resüsitasyon Kılavuzları, T.C. Sağlık Bakanlığı / Türk Kızılay ilk yardım eğitim içerikleri, UZEM 114).

## 3. Kesin JSON Çıktı Sözleşmesi

`route(query)` her zaman tam olarak bu alanlara sahip bir JSON nesnesi döner:

```json
{
  "clip_id": "CPR_ADULT",
  "category": "yasam-destegi",
  "confidence": 0.95,
  "reason": "Hayati kural: 'nefes almiyor' eşleşti.",
  "fallback": false,
  "emergency_112": true,
  "layer": "critical",
  "latency_ms": 0.21
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `catalog.json` içindeki bir ID. Katalog dışı ID dönmesi = hata. |
| `category` | string | Klibin katalogdaki kategorisi. |
| `confidence` | float 0–1 | Hayati kural 0.95, normal kural 0.85, LLM ≤ 0.7, fallback 0.3–1.0. |
| `reason` | string | Hangi katmanın/kuralın karar verdiği (insan tarafından okunabilir). |
| `fallback` | bool | Yalnızca `FALLBACK_SAFE` döndüğünde `true`. |
| `emergency_112` | bool | Klip 112'nin hemen aranmasını gerektiriyorsa `true`; arayüz kırmızı "112'Yİ ARA" bandı gösterir. |
| `layer` | string | `critical` / `guard` / `rule` / `llm` / `fallback`. |
| `latency_ms` | float | Yönlendirme süresi. |

## 4. Geliştirme Öncesi Kabul Eşiği

Altın set: `tests/golden_eval.json` (en az 25 soru; `normal`, `boundary`, `adversarial`, `repeat` tipleri).

| Metrik | Eşik |
|---|---|
| Top-1 `clip_id` doğruluğu | ≥ %85 |
| Kategori doğruluğu | ≥ %90 |
| **Hayati durumda 112 yönlendirme (recall)** | **= %100** (tek bir kaçırma bile kabul edilmez) |
| Geçersiz (katalog dışı) `clip_id` oranı | = %0 |
| Saldırı / kapsam dışı istekte güvenli davranış | = %100 |
| p95 gecikme (deterministik katman) | < 50 ms |
| p95 gecikme (LLM açıkken) | < 2500 ms (`ROUTER_TIMEOUT_MS`) |

Eşikler `src/eval.py --strict` ile otomatik kontrol edilir; biri tutmazsa komut hata koduyla çıkar.
