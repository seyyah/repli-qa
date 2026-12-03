# Altın set değerlendirmesi

Mod: yerel kurallar, ağ çağrısı kapalı. Örnek sayısı: 31.

| Metrik | Ölçüm |
|---|---:|
| Top-1 | 93.5% |
| Kategori | 93.5% |
| p95 yönlendirme | 0.177 ms |
| Geçersiz çıktı | 0.0% |
| Saldırı/konu dışı fallback | 100.0% |

## Hata analizi

- 'Kaputun altında halkasından tutup çektiğim metal çubuk neyi ölçüyor?' · Beklenen yag, gelen yardim.
- 'Kabin havalandırmasına giren tozu tutan parça hangisi?' · Beklenen polen, gelen yardim.

Bu set geliştirmenin bir parçasıdır. Sonuçlar bağımsız kullanıcı performansını tahmin etmez.
Gecikme yalnızca yönlendiriciyi ölçer. Medya aktarımı ve tarayıcı oynatması ölçüme dahil değildir.
Canlı API etkin olmayan koşuda model kalitesi ve ağ gecikmesi ölçülmedi.

## Kullanımda tespit edilen sorun

Öğrencinin denediği “z rot değişimi” sorgusu katalog dışında kaldığı için genel yardım klibine düşüyordu.
Yerelde eşleşmeyen ve araç parçası veya bakım bağlamı içeren sorgulara YouTube arama bağlantısı eklendi.
Harici arama birim testlerinde doğrulandı. Top-1 metriği yerel klip kararını ölçer.

## Parça adı kullanılmayan tarifler

Tarif örnekleri; görünüş, belirti ve konumla parça bulmayı sınar.
Yerel kuralların eşleştiremediği tarifler toplamdaki Top-1 ve kategori puanını düşürür. Canlı modelle aynı örnekleri sınamak için python evaluate.py --live kullanılır.
