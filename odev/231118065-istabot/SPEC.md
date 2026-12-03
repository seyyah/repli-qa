# İstaBot — Yazılım Testi Koçu

İstaBot, ilk test vakasını tasarlayan bir YZM301 öğrencisine kısa bir tepki klibi ve uygulanabilir bir test örneği seçer. Yol A kapsamında Recep Abiye Sor arşivini kullanır. Altı konu sınır değer, eşdeğer bölgeleme, regresyon, negatif test, karar tablosu ve durum geçişidir.

## JSON sözleşmesi

`POST /api/route` UTF-8 JSON `{ "query": "..." }` kabul eder. `query` boş olabilen, en fazla 500 karakterlik bir dizgedir. Bozuk JSON ve geçersiz tipler `400`, sunucu sınırını aşan gövdeler `413` döndürür. Geçerli istekler `200` ile aşağıdaki sözleşmeye uyar.

```json
{
  "clip_id": "EG04",
  "category": "sinir-deger",
  "confidence": 0.95,
  "reason": "Soruda sınır değer tekniği açıkça belirtiliyor.",
  "fallback": false,
  "latency_ms": 1
}
```

| Alan | Kural |
| --- | --- |
| `clip_id` | Yanıt kataloğundaki benzersiz dizge. Bekleme klibi bir yanıt kimliği olamaz. |
| `category` | `sinir-deger`, `esdeger-bolgeleme`, `regresyon`, `negatif-test`, `karar-tablosu`, `durum-gecisi` veya `fallback`. Kimliğin katalog kategorisi ile eşleşir. |
| `confidence` | `0`–`1` arası sayı. Kural eşleşmesi `0.95`, kabul edilen model seçimi `0.70`, varsayılan dönüş `0.00`. Bu sabitler karar yolunu belirtir. |
| `reason` | Sunucuda tanımlı kısa gerekçe. Kullanıcı ve model metni buraya kopyalanmaz. |
| `fallback` | Yalnızca `BB02` ve `BB09` için `true`. |
| `latency_ms` | Soru alındıktan sonra yönlendiricinin kararına kadar geçen süre, negatif olmayan milisaniye. |

## Yönlendirme ve oynatma

Türkçe harfleri ve boşluğu normalleştir. Boş veya aşırı kısa girdide `BB02`, yönlendiricinin talimatlarını değiştirme denemesinde `BB09` seç. Açık konu adı veya güçlü belirti tek bir sonuç veriyorsa kuralı kullan. Birden çok güçlü aday varsa veya zayıf belirtiye test bağlamı eşlik ediyorsa yerel `qwen2.5:0.5b` modelinden yalnızca aday kategori ya da `unclear` iste. Model için toplam üst sınır 2.200 ms. Şema, aday kümesi veya sağlayıcı kontrolü başarısız olursa `BB02` seç. Test alanına dair sinyal taşımayan konu dışı soruda `BB09` seç. `GET /api/catalog` istemciye aynı katalogdan video, transkript ve hazır test önerisi verir.

`hadi-oglum` yanıt hazırlanırken döner. Yanıt videosu başlayınca döngü durur. Tarayıcı sesi engellerse kullanıcı oynatmayı başlatabilir. Görünen eğitim içeriği katalogdaki seçime bağlıdır.

## Geliştirme öncesi kabul eşiği

- 25 altın vakada Top-1 klip doğruluğu en az %80; kategori doğruluğu ayrıca ölçülür.
- Geçersiz `clip_id` oranı %0; beş olumsuz vakanın tamamında güvenli varsayılan klip döner.
- `latency_ms` için en yakın sıra yöntemiyle p95 < 2.500 ms. İlk model yüklemesi ayrıca bildirilir.
- Sıcak model koşusunda en az bir gerçek model seçimi doğrulanır. Model kapalıyken deterministik yönlendirme ve güvenli dönüş kullanılabilir.
