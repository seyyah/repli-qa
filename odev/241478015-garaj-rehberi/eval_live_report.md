# Altın set değerlendirmesi

Mod: canlı model etkin. Örnek sayısı: 31.

| Metrik | Ölçüm |
|---|---:|
| Top-1 | 100.0% |
| Kategori | 100.0% |
| p95 yönlendirme | 1214.168 ms |
| Geçersiz çıktı | 0.0% |
| Saldırı/konu dışı fallback | 100.0% |

## Hata analizi

Bu küçük sette yanlış seçim görülmedi. Vetlenen örnekler ve tekrarlar toplam doğruluğa dahildir.

Bu set geliştirmenin bir parçasıdır. Sonuçlar bağımsız kullanıcı performansını tahmin etmez.
Gecikme yalnızca yönlendiriciyi ölçer. Medya aktarımı ve tarayıcı oynatması ölçüme dahil değildir.
Canlı modda model yalnızca yerel eşleşme bulunmadığında çağrılır.

## Kullanımda tespit edilen sorun

Öğrencinin denediği “z rot değişimi” sorgusu katalog dışında kaldığı için genel yardım klibine düşüyordu.
Yerelde eşleşmeyen ve araç parçası veya bakım bağlamı içeren sorgulara YouTube arama bağlantısı eklendi.
Harici arama birim testlerinde doğrulandı. Top-1 metriği yerel klip kararını ölçer.

## Parça adı kullanılmayan tarifler

Tarif örnekleri; görünüş, belirti ve konumla parça bulmayı sınar.
Yerel kuralların eşleştiremediği tarifler toplamdaki Top-1 ve kategori puanını düşürür. Canlı modelle aynı örnekleri sınamak için python evaluate.py --live kullanılır.

## Canlı model çağrıları

Model: qwen/qwen3.5-flash-20260224.
Çağrı: 3. Sözleşmeye uygun yanıt: 3.
Şemaya uygun bir yardım yanıtı da geçerli model çıktısı sayılır.
