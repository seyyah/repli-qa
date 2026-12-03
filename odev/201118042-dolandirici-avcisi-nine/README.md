# Dolandırıcı Avcısı Nine

YZM301 sprint ödevi · Öğrenci no: 201118042 · Yol B (özgün alan)

Şüpheli bir SMS, WhatsApp ya da e-posta metnini yapıştırırsın. Sistem 13 kliplik arşivden mesajın dolandırıcılık türüne uygun klibi seçer ve o türe eşlenmiş tanıdık bir film/dizi **replik klibini** oynatır; yanında üç kırmızı bayrak ve "ne yapmalı" gösterir. Bir türe henüz replik atanmamışsa Nine'nin metni sesli okunur. Emin değilse ya da mesaj saldırı içeriyorsa koruyucu bir yedek klip oynar. Sistem hiçbir mesaja "güvenli" demez.

## Kurulum (3 komut)

Gereksinim: Python 3.9+ (ek paket gerekmez).

```bash
cp .env.example .env              # isteğe bağlı: OPENROUTER_API_KEY ekle (anahtarsız da çalışır)
python3 eval_runner.py            # altın seti koşar, eval_report.md üretir
python3 server.py                 # http://127.0.0.1:8000
```

Birim testleri: `python3 -m unittest discover -s tests`

LLM'li (hibrit) eval: `.env` içine anahtarı yaz, sonra `python3 eval_runner.py --hybrid`.

## Replik klipleri

Sunucu açıkken `http://127.0.0.1:8000/klip-doldur` sayfasında 15 yuva var: bekleme döngüsü, 13 dolandırıcılık türü ve güvenli yedek. Her yuvaya bir YouTube linki (ya da `klipler/` altındaki kısa bir MP4), başlangıç/bitiş saniyesi, kendi yazdığın transkript ve "neden bu replik" açıklaması girilir; "Kaydet" `replikler.json` dosyasını yazar ve denetler.

Replikler yalnızca sunum katmanıdır: hangi klibin seçileceğini **değiştirmez**, yalnızca seçilen türün nasıl oynatılacağını belirler. Bu yüzden eval sonuçları replik seçiminden bağımsızdır (bunu bir birim testi doğrular).

Telif notu: film ve dizi sahnelerini herkese açık repoya MP4 olarak yüklemek telif riski taşır; YouTube linki ve saniye aralığıyla gömmek daha güvenli yoldur.

## Nasıl çalışıyor?

0. **Gizlilik:** 9 ve daha uzun rakam dizileri (kart, telefon, IBAN parçaları) LLM'e gitmeden maskelenir.
1. **Deterministik ön-katman:** boş mesaj, aşırı uzun mesaj ve prompt injection kalıpları doğrudan fallback'e gider.
2. **Kural puanı:** anahtar kelime ağırlıkları toplanır; yeterince emin ise klip seçilir (LLM çağrılmaz).
3. **Hafif LLM (OpenRouter):** yalnızca kurallar emin değilse ve metin mesaj/dolandırıcılık alanına benziyorsa çağrılır.
4. **Güvenli fallback:** timeout, bozuk JSON, olmayan `clip_id` ve düşük güvende koruyucu klip oynar.

Ayrıntılı sözleşme ve kabul eşikleri: [SPEC.md](SPEC.md). Ölçüm sonuçları ve hata analizi: [eval_report.md](eval_report.md).

## Dosyalar

| Dosya | Görev |
|---|---|
| `SPEC.md` | Alan, JSON sözleşmesi, kabul eşikleri |
| `clips.json` | 13 klip, fallback klibi, bekleme döngüsü replikleri |
| `router.py` | Hibrit yönlendirici |
| `server.py`, `index.html` | Yerel sunucu ve arayüz (bekleme döngüsü, replik videosu, "Neden seçildi?", gecikme, kırmızı bayraklar) |
| `klip_doldur.html`, `replikler.json`, `klipler/` | Replik kliplerini seçme sayfası, seçimlerin kaydı, isteğe bağlı yerel MP4'ler |
| `eval_runner.py` | Tek komutluk eval koşucusu |
| `tests/` | Altın set (38 mesaj: normal, boundary, adversarial, repeat), 50 birim testi, analiz notları |

## Sınırlar (dürüst not)

- Replik atanmamış türlerde Nine'nin metni tarayıcının konuşma sentezi (Web Speech API) ile okunur. Kod en doğal Türkçe sesi öne alır (Edge'in "Natural" sesleri, Chrome'un "Google Türkçe" sesi); sağ üstten başka ses seçilebilir. Ses kalitesi tarayıcıya ve işletim sistemine bağlıdır; en iyi sonuç için Microsoft Edge önerilir. Bir yuvaya kendi ses kaydını `.mp3` olarak koyarsan o çalar.
- Replik klipleri kullanıcının seçtiği hazır film/dizi sahneleridir; özgün üretim değildir.
- Altın setin ilk bölümü ve anahtar kelimeler aynı kişi tarafından yazıldı. Bu yüzden sete kullanıcı gibi yazılmış 6 zor mesaj eklendi; kural katmanı bunların 4'ünü kaçırıyor (güvenli fallback'e düşüyor). Ayrıntı `eval_report.md`'de.
- LLM katmanı yalnızca sahte cevaplarla birim testinden geçti; gerçek model doğruluğu ve gecikmesi ölçülmedi (`--hybrid` ve iki model kıyası için `--compare` modu hazır ama koşturulmadı).
- Bu araç hukuki ya da güvenlik tavsiyesi yerine geçmez. Mağdur olduysan bankanı hemen ara ve karakola ya da savcılığa başvur.

## Demo video

75 saniyelik demo (altyazılı): https://youtu.be/E67GL9-zSng

## AI Ajan Beyanı

Bu projede kodlama ajanı olarak Claude kullanıldı.

- **Ajanı nerede kullandım:** Kodun (yönlendirici, sunucu, arayüz), birim testlerinin, altın setin, eval koşucusunun ve demo videosunun neredeyse tamamını ajan yazdı. Alanı ve yönü ben seçtim: önce SQL dedektifliğiyle başladık, fikri sıradan bulup Dolandırıcı Avcısı Nine'ye geçtim.
- **Klip metinlerini ben reddettim:** İlk klipler bilgi veriyordu ama komik değildi; ajanı bekleme replikleri ve Nine karakteriyle yeniden yazmaya yönlendirdim.
- **Arayüzü ben reddettim:** İlk arayüz sıradan bir form gibiydi. Mesajlaşma uygulaması düzeni, "SAHTE KARGO" damgası ve şüpheli kelimelerin altının çizilmesi bu geri bildirimden sonra geldi.
- **Sesin kötü olduğunu ben fark ettim:** Tarayıcı ilk bulduğu, en robotik Türkçe sesi kullanıyordu. Ajan en doğal sesi öne alan ve ses seçici ekleyen düzeltmeyi yaptı. Ses kalitesi hâlâ tarayıcıya bağlı; bunu bilerek bu hâliyle bıraktım.
- **Ajanın kendi yakaladığı hatalar ve ölçmediğimiz şey:** Mobilde sayfanın yana taşması, `.env.example` dosyasının kaybolması ve kart numarasının yazı kutusunda açık kalması gibi hataları ajan kendi testlerinde yakaladı, ben değil. LLM katmanını gerçek bir modelle ölçmedim; bu yüzden `eval_report.md` yalnızca kural katmanının sonuçlarını içeriyor.
