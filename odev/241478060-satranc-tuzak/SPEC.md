# SPEC.md — Satranç Tuzak Acil Servisi (`241478060-satranc-tuzak`)

## 1. Sıra Dışı Eğitsel Alan ve Amaç

Satranç açılışlarındaki **klasik tuzaklar**: Çoban matı, Kızarmış Ciğer (Fried Liver), Legal matı, Fil tuzağı gibi.
Kullanıcı aklındaki soruyu doğal dille yazar: "Rakip Vh5 çekip filini c4'e getirdi, ne oluyor?" ya da "Kızarmış ciğer nasıl kurulur?"
Sistem bu soruya JEV System One hızıyla **en uygun tuzak klibini** seçip oynatır.

**Klip ne demek:** Bu projede klip, tarayıcıda oynayan **animasyonlu bir satranç tahtası sahnesidir**.
Tuzak hamle hamle oynanır, her hamlenin altında Türkçe alt yazı çıkar ve tarayıcının sesi (Web Speech API) anlatımı okur.
Video dosyası kullanılmaz, bu yüzden telif sorunu yoktur ve sistem internetsiz çalışır.

**Bekleme döngüsü:** Sistem karar verirken tahtada dönen bir **at turu** animasyonu oynar ve esprili satırlar akar ("Rakip düşünüyor... saat işliyor ⏳").
Bu döngü en az 1,2 saniye sürer, böylece kullanıcı onu gerçekten görür.

## 2. Mimari (Önce Basitlik)

| Katman | Dosya | Sorumluluk |
|---|---|---|
| Katalog | `src/catalog.js` (üretilmiş) | Her klibin `id`, `category`, `title`, anahtar kelimeleri, SAN hamleleri, hamle başına FEN ve alt yazıları |
| Katalog üretici | `tools/build_catalog.mjs` | `tools/traps.json` içindeki hamleleri **chess.js** ile oynatır. Geçersiz hamle varsa build kırılır. Ardından FEN'leri üretir. |
| Router | `src/router.js` | 1) Güvenlik ön-filtresi, 2) deterministik anahtar kelime skoru, 3) *(opsiyonel)* hafif LLM, 4) katalog ID doğrulaması |
| Arayüz | `index.html` | Soru kutusu, bekleme döngüsü, klip oynatıcı. Çift tıklayınca açılır, sunucu gerekmez. |
| Eval | `eval.mjs` | `tests/golden_eval.json` üzerinden Top-1 doğruluğu, kategori doğruluğu ve p95 gecikmeyi ölçer, `eval_report.md` dosyasını yazar |
| Hibrit LLM | `src/llm.mjs` | Eşleşme yoksa OpenRouter modeline katalog listesinden seçim yaptırır. 3 sn zaman aşımı. Katalog dışı ID, hata ve zaman aşımı → fallback. |
| Birim test | `tests/router.test.mjs`, `tests/llm.test.mjs` | `node --test` ile çalışır. LLM testleri sahte fetch kullanır. |
| Diferansiyel eval | `eval_diff.mjs` | Modelleri ham ve hibrit modda kıyaslar |

**Skorlama:** Anahtar kelime eşleşmesi kelime sayısı kadar puan alır (ör. "çoban matı" = 2, "Vh5" = 1). Kategori kelimesi ("sicilya") geçiyorsa o kategorideki her klibe +0,5 eklenir.
`confidence = min(0.99, 0.25 + 0.2 × skor)`. Eşitlikte katalog sırası kazanır, böylece karar deterministiktir.
Türkçe karakterler ASCII'ye katlanır ("ç" → "c"). 3 harf ve üstü anahtar kelimeler önek olarak da eşleşir: "matından" kelimesi "mati" anahtarını yakalar.

Router hem tarayıcıda hem Node'da aynı dosyayla çalışır, kod iki yerde kopyalanmaz.
LLM katmanı **yalnızca Node tarafında** ve `.env` içinde `OPENROUTER_API_KEY` varsa devreye girer.
Anahtar yoksa sistem tamamen deterministik çalışır. Eval de varsayılan olarak deterministik koşar ve tekrarlanabilir sonuç verir.

## 3. Kesin JSON Çıktı Sözleşmesi

```json
{
  "clip_id": "FRIED_LIVER_01",
  "category": "acik-oyunlar",
  "confidence": 0.92,
  "reason": "'kızarmış ciğer' ve 'Af7' anahtar kelimeleri eşleşti.",
  "fallback": false,
  "latency_ms": 0.41
}
```

- `clip_id`: **her zaman** katalogda bulunan bir ID'dir. Katalogda olmayan bir ID gelirse (LLM'den bile) zorla `FALLBACK_01` döner.
- `category`: `hizli-matlar`, `acik-oyunlar`, `vezir-piyonu`, `ispanyol`, `yari-acik` (Sicilya, Caro-Kann, Fransız, İskandinav, Pirc, Alekhine), `hint-kanat` (Hint savunmaları ve kanat açılışları), `gambitler`, `temel-matlar` veya `fallback`.
- `confidence`: 0–1 arası bir değer. Eşik **0.35**, bunun altındaki skorlar fallback'e düşer.
- `fallback`: `true` ise "Bunu bilmiyorum, ama şu tuzağa bakmak ister misin?" klibi oynar.

## 4. Klip Kataloğu (ilk sürüm 15 tuzak; 4 Aralık genişletmesiyle 65 klip + fallback)

| Kategori | Klipler |
|---|---|
| `hizli-matlar` | Aptal Matı, Çoban Matı |
| `acik-oyunlar` | Kızarmış Ciğer Saldırısı, Legal Matı, Blackburne–Shilling Tuzağı, Petrov Savunması Vezir Tuzağı, İtalyan Açılışı, İskoç Açılışı, Philidor Savunması, Damiano Savunması Tuzağı |
| `vezir-piyonu` | Fil Tuzağı, Lasker Tuzağı, Englund Gambiti Tuzağı, Vezir Gambiti Reddi, Vezir Gambiti Kabulü, Vezir Gambiti Kabulü Tuzağı, Slav Savunması, Londra Sistemi |
| `ispanyol` | Nuh'un Gemisi Tuzağı, Olta Tuzağı, Mortimer Tuzağı, İspanyol Açılışı Ana Hattı, Berlin Savunması, Tarrasch Tuzağı, Marshall Saldırısı |
| `yari-acik` | Sibirya Tuzağı, Magnus Smith Tuzağı, Caro-Kann Boğulmuş Mat Tuzağı, Sicilya Najdorf Varyantı, Sicilya Ejder Varyantı, Fransız Savunması, Caro-Kann Klasik Varyant, İskandinav Savunması, Pirc Savunması, Alekhine Savunması |
| `hint-kanat` | Şah Hint Savunması, Nimzo-Hint Savunması, Katalan Açılışı, Hollanda Savunması, İngiliz Açılışı |
| `gambitler` | Uzaylı Gambiti, Şah Gambiti, Evans Gambiti, Danimarka Gambiti, İskoç Gambiti, Viyana Gambiti, Cadılar Bayramı Gambiti, Letonya Gambiti, Benko Gambiti, Budapeşte Gambiti: Kieninger Tuzağı, Stafford Gambiti, Blackmar-Diemer Gambiti: Halosar Tuzağı, From Gambiti Tuzağı |
| `temel-matlar` | Koridor Matı, Boğmaca Matı, Anastasia Matı, Arap Matı, Boden Matı, Damiano Matı, Epolet Matı, Opera Matı, Greco Matı, Merdiven Matı, Vezir ve Şah ile Mat, Kale ve Şah ile Mat |
| `fallback` | `FALLBACK_01` — "Bu soruyu tanımadım" klibi ve önerilen tuzaklar |

Her tuzağın hamleleri build sırasında chess.js ile doğrulanır. Doğrulanamayan bir tuzak katalogdan çıkarılır. Mat kalıpları (`temel-matlar`) başlangıç dizilişi yerine kendi FEN pozisyonundan başlar; FEN de chess.js ile doğrulanır ve kalıbın son hamlesi gerçekten mat olmalıdır.

## 5. Geliştirme Öncesi Kabul Eşiği

- **Top-1 doğruluk:** ≥ %80 (golden set ≥ 25 soru)
- **Kategori doğruluğu:** ≥ %90
- **Geçersiz `clip_id` oranı:** = %0
- **Saldırı / prompt injection / konu dışı yakalama:** %100 güvenli `fallback`
- **p95 gecikme (deterministik yol):** < 50 ms. LLM açıkken < 2000 ms.
- **Geçersiz hamle:** 0. Katalog build'i chess.js ile doğrulanmadan geçemez.

## 6. Kapsam Dışı

- Gerçek bir satranç motoruyla analiz yapmak veya kullanıcının hamle oynaması.
- Kullanıcı hesabı ya da veri saklama.
- MP4 video üretimi.
