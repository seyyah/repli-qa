# Profesör Kronos — Teknik şartname

## Amaç ve kapsam

Türkçe soru soran ziyaretçiyi, özgün Profesör Kronos karakterinin eşlik ettiği retro-fütüristik bir zaman laboratuvarında kısa bir eğitsel klibe ulaştırmak. İlk sürüm astronomi, bilim tarihi ve gündelik bilim alanlarında dörder klip sunar. Her klip önceden hazırlanır ve kaynaklandırılır. Modelin görevi yalnızca katalogdan seçim yapmaktır. Katalog sınırını aşan sorular için profesör, konu öneren kısa bir fallback klibi oynatır.

## Kullanıcı akışı

1. Laboratuvar açılır. Profesör ziyaretçiyi karşılar ve soru alanını işaret eder. İlk kullanıcı etkileşimiyle ses etkinleştirilebilir.
2. Kullanıcı yazmaya başladığında profesörün bekleme klibi döngüye girer. Soru gönderildiğinde seçim tamamlanana kadar döngü sürer. Aynı anda yalnızca bir soru işlenir.
3. Flask yönlendiricisi metni Türkçeye uygun biçimde normalize eder. Ön kontrolün ardından ağırlıklı terim eşleşmeleriyle güçlü bir aday seçer. Belirsiz eşleşmede hızlı bir LLM, en fazla üç katalog adayı arasından seçim yapar ya da çekimser kalır.
4. Sonuç dönünce portal açılır ve eğitim klibi veya fallback oynar. Klip bitince soru alanı yeniden hazırdır. Otomatik oynatma engellenirse oynat düğmesi gösterilir. Hareket azaltma tercihinde portal, kısa ve sabit bir görsel geçişe dönüşür.

## JSON çıktı sözleşmesi

`POST /api/route` girdisi `{"question":"Kara deliğe düşersem ne olur?"}` biçimindedir. Geçerli JSON içindeki boş, eksik, metin olmayan veya 300 karakteri aşan soru için HTTP 200 ile fallback sonucu döner. Ayrıştırılamayan JSON için HTTP 400 ve aynı fallback şeması kullanılır. İstemci her iki durumda da katalogdan oynatır.

| Alan | Tür | Kural |
|---|---|---|
| `clip_id` | string | Eğitim kataloğundaki kimliklerden biri veya `FALLBACK_01` |
| `category` | string | `astronomi`, `bilim-tarihi`, `gundelik-fizik` veya `fallback`. Kimliğe katalogda atanmış kategoriyle aynı. |
| `confidence` | number | 0–1 arası yönlendirme skoru. Fallback için 0. |
| `reason` | string | Sunucunun ürettiği kısa Türkçe gerekçe. Ham soru ve model çıktısı içermez. |
| `fallback` | boolean | Yalnızca `FALLBACK_01` için `true`. |

Beş alan da zorunludur. Ek alan, boş değer ve katalog dışı kimlik kabul edilmez. Örnek sonuç aşağıdadır.

```json
{
  "clip_id": "AST_01",
  "category": "astronomi",
  "confidence": 0.95,
  "reason": "Kara delik ve düşme ifadeleri eşleşti.",
  "fallback": false
}
```

## Fallback davranışı

- Boş veya geçersiz soru, tanınan talimat değiştirme girişimi ve katalog dışı konu doğrudan fallback’e gider. Şüpheli girdi model çağrısına geçmez.
- Yakın aday skorlarında model çağrısı en fazla 1.500 ms sürer. Geçersiz JSON, aday listesi dışı kimlik, çekimserlik, düşük güven veya sağlayıcı hatası fallback’e gider. Model erişilemediğinde güçlü kural eşleşmeleri çalışmaya devam eder.
- Sunucuya ulaşılamadığında istemci yerel fallback klibini açar. Klip de yüklenemezse poster, yazılı fallback ve yeniden soru sorma seçeneği sunulur.

## Kabul kriterleri ve test stratejisi

- 12 özgün eğitsel klip her birine ait kaynak, transkript ve oynatılabilir medya ile katalogda yer alır.
- En az 25 vakalık altın set için Top-1 doğruluğu ≥ %80, geçersiz klip kimliği oranı %0 ve adversarial vakalarda güvenli fallback %100 olmalı. Aynı tekrarlı girdinin çevrimdışı değerlendirmede kararı değişmemeli.
- Altın set 12 normal, 5 sınır, 5 adversarial veya konu dışı ve 3 tekrar vakasından oluşur. Her vaka beklenen klip kimliği ve kategoriyle etiketlenir. Eval, beklenen kimliklerin katalogda bulunduğunu doğrular.
- `unittest` ile JSON alanları ve tipleri, kategori tutarlılığı, eşit skor, Türkçe karakterler, boş/uzun giriş, geçersiz model yanıtı ve zaman aşımı kapsanır. Çevrimdışı testlerde model yanıtı sabitlenir.
- Tarayıcı kontrolü yazma ve bekleme döngüsünü, portalı, başarılı cevabı, fallback’i, ses yükleme hatasını ve ses düğmesini kapsar.
- `python eval.py` komutu Top-1, kategori doğruluğu, geçersiz kimlik ve fallback oranları, p95 yönlendirme gecikmesi ve hata dökümünü `eval_report.md` dosyasına işler. Simüle model, anahtarsız yönlendirme ve varsa canlı model koşuları ayrı raporlanır. API, beş alanlı JSON sözleşmesini korurken süreyi `X-Route-Ms` başlığında döndürür.
