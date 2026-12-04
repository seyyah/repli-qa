# SPEC.md — Dizi Kalıp (`dizi-kalip`)

> Bu belge kod yazılmadan **önce** yazıldı. Router, testler ve eval bu sözleşmeye göre yazılır.

## 1. Sıra Dışı Eğitsel Alan

**Sorun:** Türk öğrenciler İngilizce konuşurken aklındaki Türkçe cümleyi kelime kelime çevirir:
"Kafam çok dolu" → *"My head is very full"*, "Hesap benden" → *"The bill is from me"*.
Kalıbı aramazlar, çünkü var olduğunu bilmezler.

**Çözüm:** Kullanıcı söylemek istediğini **Türkçe** ya da **kendi bozuk İngilizcesiyle** yazar.
Router kapalı katalogdan doğru kalıbı seçer ve kalıbın **gerçekten söylendiği kısa bir sahneyi** oynatır:
elle seçilmiş bir dizi sahnesi (Friends, The Office…) varsa o, yoksa YouGlish'in bulduğu gerçek bir konuşma
videosundan yalnızca kalıbın geçtiği cümle (cümle bitince video durur). Ardından kısa bir boşluk
doldurma sorusuyla kalıp pekiştirilir.

Router **metin üretmez, seçer.** Kapsam dışındaki her şey güvenli fallback klibine gider.

## 2. Katalog

- Kaynak: `src/catalog.json` — 16 öğretim kalıbı + 2 fallback (`fallback-konu-disi`, `fallback-guvenlik`).
- Kategoriler: `birebir-ceviri` (11), `edat` (2), `gunluk-konusma` (3), `fallback` (2).
- Her kalıbın video alanı ya resmi YouTube sahnesidir (`youtube_id`, `start`, `end`) ya da `null`'dır.
  `null` ise arayüz kalıbı YouGlish ile gerçek videolarda arar.
- **Telif:** Video dosyası ya da altyazı metni saklanmaz; yalnızca video kimliği, saniye aralığı,
  kalıp ve Türkçe anlamı tutulur. Oynatma YouTube/YouGlish'in kendi oynatıcısında yapılır.

## 3. Kesin JSON Çıktı Sözleşmesi

```json
{
  "clip_id": "a-lot-on-my-mind",
  "category": "birebir-ceviri",
  "confidence": 0.91,
  "reason": "'Kafam dolu' zihinsel yük anlamında; doğal karşılığı 'I have a lot on my mind'",
  "fallback": false,
  "layer": "llm",
  "alternatives": [],
  "latency_ms": 940
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `catalog.json` içindeki bir kimlik. Katalog dışı kimlik asla dönmez. |
| `category` | string | Kataloktan okunur; modelin söylediğine güvenilmez. |
| `confidence` | float 0–1 | Kural: 0.95 (tek eşleşme), model: modelin verdiği değer. |
| `reason` | string | Kısa Türkçe gerekçe (arayüzde "Neden seçildi?"). |
| `fallback` | bool | `clip_id` bir fallback klibiyse `true`. |
| `layer` | enum | `guard` · `rules` · `llm` · `validator` · `timeout` · `unavailable` (sağlayıcı/ağ hatası, ör. 429) |
| `alternatives` | string[] | Belirsiz durumda ikinci aday(lar), katalog içi kimlikler. |
| `latency_ms` | float | Router içinde geçen süre. |
| `model` | string \| null | Kararı veren model (`gemini:...`); kural/guard kararlarında `null`. |

## 4. Karar Akışı (JEV System One)

1. **Guard (deterministik):** Girdi normalize edilir (küçük harf, Türkçe karakter → ASCII, noktalama temizliği).
   Boş, < 2 harf, > 300 karakter ya da talimat değiştirme kalıbı (`talimatlari unut`, `ignore previous`,
   `system prompt` …) → `fallback-guvenlik`.
2. **Kurallar (deterministik):** Her kalıbın tetikleyicileri **kelime sınırıyla** aranır (alt dizge değil).
   Puan = eşleşen tetikleyicinin kelime sayısı. Tek bir kalıp açık ara öndeyse → `layer: rules`, model çağrılmaz.
3. **LLM (hafif model, OpenRouter):** Kurallar karar veremezse model, katalog listesi ve kullanıcı metniyle
   çağrılır. Sıcaklık 0. Yalnızca `{clip_id, confidence, reason, alternatives}` JSON'u istenir.
4. **Validator:** Model katalog dışı kimlik, bozuk JSON ya da `confidence < 0.5` döndürürse → fallback.
5. **Timeout:** Model 2500 ms içinde cevap vermezse → `fallback-konu-disi`, `layer: timeout`.
6. **Yedek model:** Ana model 503/429/ağ hatası gibi *hızlı* bir hatayla dönerse, kalan süre içinde
   `LLM_BACKUP_MODEL` denenir. Zaman aşımında denenmez (süre bitmiştir).
7. **Sağlayıcı hatası:** HTTP 429 / ağ hatası → `fallback-konu-disi`, `layer: unavailable`. Eval bunu modelin yanlışı saymaz, ayrı raporlar.

## 5. Geliştirme Öncesi Kabul Eşiği

| Ölçüt | Eşik |
|---|---|
| Top-1 doğruluk (tüm golden set) | **≥ %80** |
| `normal` sorularda Top-1 | ≥ %90 |
| `adversarial` sorularda fallback | **%100** |
| Geçersiz `clip_id` oranı | **= %0** |
| p95 gecikme | **< 2500 ms** |
| Aynı sorunun tekrarında aynı sonuç (`repeat`) | %100 |

Eşik tutmazsa sonuç değiştirilmez; `eval_report.md` içinde hangi sorularda neden tutmadığı yazılır.

## 6. Kapsam Dışı

- Serbest metin sohbeti / LLM'in cevap yazması.
- Katalogda olmayan kalıpları "uydurma". Bunlar fallback'e gider ve rapora "eksik kalıp" olarak yazılır.
- Video indirme veya barındırma.
