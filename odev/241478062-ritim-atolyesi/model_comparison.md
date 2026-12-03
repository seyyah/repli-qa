# Diferansiyel eval

Aynı 26 soru, aynı eğitim metinleri ve iki yerel sınıflandırıcı. Eğitim girdileri katalog başlıkları, anahtar kelimeler, transkriptler ve yardım sınıfı için kısa bir ret sözlüğüdür. Altın sorular eğitim girdisine eklenmez. Bu deney modelleri tek başına ölçer; uygulamadaki kural kapısı devre dışıdır.

| Model | Top-1 | Kategori | p95 |
|---|---:|---:|---:|
| Kelime tabanlı multinom Naive Bayes | 17/26 (%65.4) | 17/26 (%65.4) | 0.058 ms |
| Karakter üçlüsü / en yakın kosinüs merkezi | 19/26 (%73.1) | 19/26 (%73.1) | 0.189 ms |

## Modellerin ayrıştığı sorular

| Soru | Beklenen | Naive Bayes | Kosinüs |
|---|---|---|---|
| Vuruşu iki eşit parçaya böler misin? | sekiz | alti | sekiz |
| Bir tane çal | yardim | vals | yardim |
| 3/4 ve 4/4 arasından seç | yardim | sekiz | ucle |

Küçük katalog ve yakın sözcük örtüşmesi sonuçları etkiler. Özellikle iki ritim içeren sorular ve saldırı metninde geçen geçerli ritim adı, tek başına metin benzerliğinin sınırını gösterir. Canlı LLM performansı ayrıca ölçülmelidir.
