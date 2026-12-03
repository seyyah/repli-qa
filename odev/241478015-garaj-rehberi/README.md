# Garaj Rehberi

Yol B · 241478015 · Parçanın adını bilmeyen yeni sürücüler için Türkçe araç parçası tanıma rehberi. Sürücünün gördüğü belirti, simge veya parça konumu üzerinden kısa bir ses klibi seçer.

## Kurulum

Python 3.11 veya üzeri ve modern bir tarayıcı yeterli. Depo kökünde:

```sh
cd odev/241478015-garaj-rehberi
python app.py
```

Tarayıcıda [Garaj Rehberi'ni aç](http://127.0.0.1:8765/). “Camı silen lastik çizgi bırakıyor” ile başla. Parça adını kullanmadan silecek klibine ulaşabilirsin. “Far ampulünü nasıl değiştiririm?” sorusunda marka, model ve model yılını gir. Örnek olarak Renault, Clio ve 2018 kullanabilirsin. Bot genel far klibini açar ve araç kılavuzuna yönlendirir.

“Z rot değişimi” ve “salıncak burcu değişimi” gibi katalog dışı araç soruları **YouTube’da ara** düğmesini gösterir. Aramaya aracını eklemek için marka, model ve yılı doldurup aynı soruyu tekrar gönder. Arama sonuçları YouTube tarafından listelenir.

## Yönlendirme ve model

Boş ve özel komut içeren girdiler yerelde durdurulur. Açık anahtar kelime eşleşmeleri katalogdan seçilir. Tanınmayan ifadeler, anahtar varsa OpenRouter modeline gider. Yanıt şeması, katalog ID’si, kategori ve güven eşiği doğrulanır. Ağ hatasında veya zaman aşımında yardım klibi açılır. Yönlendirici metni komut olarak çalıştırmaz ve modelin ürettiği gerekçeyi arayüzde göstermez.

Modeli etkinleştirmek için `.env.example` dosyasından yerel bir `.env` oluşturup kendi OpenRouter anahtarını ekle. Model kimliğini hesabında kullanılabilen küçük bir modelle değiştirebilirsin. Model açıkken yalnızca yerelde eşleşmeyen soru metni OpenRouter’a gönderilir. Marka, model ve yıl ayrı alanlarda kalır. `.env` dosyasını Git'e ekleme.

## Test ve ölçüm

- Birim testleri: `python -m unittest discover -s tests`
- Tek komutluk eval: `python evaluate.py --output eval_report.md`
- Canlı model eval: `python evaluate.py --live`
- Depo kökünde teslim kontrolü: `python .github/scripts/evaluate_pr.py --dir odev/241478015-garaj-rehberi`

[Yerel ölçüm raporu](eval_report.md) ve [canlı Qwen ölçümü](eval_live_report.md) aynı 31 soruyu kapsar. Katalogda doğrudan ifadesi bulunmayan tarifler yerel koşuda hata analizine girer ve canlı model koşusunda aynı sorularla ölçülebilir. İlk canlı koşuda eski Qwen kimliği HTTP 404 döndürdü. Qwen3.5 Flash ile yeniden ölçümde modelden üç sözleşmeye uygun yanıt alındı. İki model karşılaştırması yapılmadı.

## Klipler ve demo

12 özgün Türkçe parça klibi, bir yardım klibi ve bir bekleme döngüsü `media/` içindedir. Özgün metinler `catalog.json` dosyasında, seslendirme Microsoft Tolga ile yapılmıştır. Yerel yeniden üretim için Windows, Tolga sesi ve FFmpeg gerekir. Bakım ipuçlarında aracın kendi kılavuzu esas alınır. Lastik basıncı ve temel kontroller için [NHTSA sürüş ve bakım rehberi](https://www.nhtsa.gov/sites/nhtsa.gov/files/2023-05/Summer-Driving-Tips-2023.pdf).

[68 saniyelik demo videosu](demo.mp4). Videoda gerçek uygulama ekranları ve Türkçe anlatım kullanılır.

## Karşılaşılan sorunlar

- **Katalog dışı parça sorgusu.** Öğrenci “z rot değişimi” yazınca botun yalnızca “Soruyu netleştirelim” dediğini fark etti. Katalogda z rot klibi yoktu ve yardım yanıtı bir arama seçeneği sunmuyordu.
- **İlk düzeltmenin kapsamı.** İlk güncelleme yalnızca z rot için arama açıyordu. Kuralı tanınan parça ifadelerine ve araç bağlamı içeren bakım sorularına genişlettik. Kullanıcı aramaya marka, model ve yılı ekleyebiliyor.
- **Doğrulama.** Z rot, salıncak burcu, amortisör ve triger örnekleri ile boş, belirsiz ve saldırı girdileri test edildi. Harici aramada kullanıcı videoyu YouTube sonuçlarından seçiyor.

## AI Ajan Beyanı

- Codex başlık, kapsam, klip metinleri ve ses üretimi için kullanıldı.
- Codex yönlendirici, arayüz, test ve değerlendirme aracını hazırladı.
- Öğrenci “z rot değişimi” sorusunun genel yardım yanıtına düştüğünü tespit etti, düzeltme istedi ve ilk güncellemenin tek parçayla sınırlı kaldığını sorguladı. Codex, bildirilen sorun üzerine kapsamı genişletti ve testleri hazırladı.
