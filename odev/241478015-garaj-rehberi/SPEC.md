# Garaj Rehberi · Yol B

Garaj Rehberi, parçanın adını bilmeyen yeni sürücüler için Türkçe bir tanıma rehberidir. Kullanıcı parçayı görünüşü, konumu, simgesi veya gördüğü belirtiyle tarif eder. Örneğin “Camı silen lastik çizgi bırakıyor” silecek klibine gider. Benzer tarifler birden fazla parçaya işaret ettiğinde kullanıcıdan ayrıntı istenir. Motor katalogdan kısa bir ses klibi seçer. Marka, model ve yıla bağlı değişim isteklerinde arayüz araç bilgisini ister ve kullanıcıyı katalogdaki ilgili kılavuz klibine yönlendirir. Katalog genel eğitim içerir.

## JSON sözleşmesi

```json
{"clip_id":"silecek","category":"gorus","confidence":1.0,"reason":"Silecek anahtar kelimesi eşleşti.","fallback":false}
```

Tam olarak bu beş alan döner. ID katalogdaki bir klibi gösterir. Kategori klibin sabit kategorisine eşittir. Güven sayısı 0–1 aralığındadır. Neden 1–180 karakterdir. Fallback yalnızca katalogdaki yardım klibinde true olur. Bekleme medyası yanıt kataloğunun dışındadır. API, kararı ve ayrı latency_ms alanını bir zarfla döndürür. Yerel eşleşme bulunmadığında tanınan araç bakım sorguları için zarfta video_search_url alanı bulunabilir. Bu alan sabit klip karar şemasını değiştirmez.

## Geliştirmeden önce kabul eşikleri

- En az 25 soruda Top-1 ≥ %80 ve kategori doğruluğu ≥ %80.
- Geçersiz clip_id %0. Saldırı ve konu dışı setinde fallback %100.
- Yönlendirme p95 < 2500 ms. Ölçüm oynatma süresini içermez.
- Ağ hatası, zaman aşımı veya geçersiz model yanıtında yerel yardım klibi.
- İki ayrı bekleme ve cevap ses kanalı aynı anda duyulmaz.
