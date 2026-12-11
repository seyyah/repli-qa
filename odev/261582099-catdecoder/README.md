
# CatDecoder — Kedim Bana Ne Anlatıyor?

## Proje Bilgileri

- Ders: YZM301 — Yazılım Mühendisliği Gerçekleme ve Test
- Öğretim Üyesi: Dr. Nurettin ŞENYER
- Öğrenci No: 261582099
- Proje adı: CatDecoder
- Kod adı: catdecoder
- Ödev yolu: B

## 1. Projenin Amacı

CatDecoder, kedilerin beden dili, sesleri ve günlük
davranışlarını anlamlandırmaya yardımcı olan Türkçe,
yapay zekâ destekli bir eğitim uygulamasıdır.

Kullanıcı doğal dilde bir soru sorar. Sistem soruyu
analiz ederek mevcut video kataloğundan en uygun klibi
seçer ve kullanıcıya açıklamasıyla birlikte sunar.

Uygulama veteriner teşhisi koymaz ve eğitim amacı taşır.

## 2. Uygulamanın Özellikleri

- 12 eğitici kedi davranışı videosu
- Bekleme videosu ve güvenli fallback videosu
- Deterministik anahtar kelime eşleştirmesi
- Gemini API ile anlamsal eşleştirme
- Prompt injection kontrolleri
- Boş ve geçersiz girdi kontrolü
- 500 karakterlik soru uzunluğu sınırı
- Geçersiz klip ID koruması
- API hatası ve timeout durumunda güvenli fallback
- Klip transkripti
- Seçim gerekçesi
- Güven skoru ve gecikme gösterimi
- Mobil uyumlu web arayüzü
- Otomatik birim testleri ve Golden Eval
- Diferansiyel model karşılaştırması
- Rastgele kedi davranışı keşfetme
- 20 farklı eğlenceli mesaj içeren Şanslı Kedi modülü
- Günlük kedi falının tarayıcıda saklanması
- Hareketli pati desenli arka plan
- Fareyi takip eden renkli pati animasyonları
- Şanslı Kedi kristal küre ve yıldız animasyonları
- Gece Miyavı ve Gündüz Miyavı tema seçenekleri
- Kullanıcı tema tercihinin localStorage ile saklanması
- Hareket hassasiyetine yönelik erişilebilirlik desteği

## 3. Kullanılan Teknolojiler

| Bileşen | Teknoloji |
|---|---|
| Programlama dili | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Yapay zekâ | Google Gemini API |
| Ana model | gemini-3.5-flash-lite |
| Karşılaştırma modeli | gemini-3.5-flash |
| HTTP istemcisi | requests |
| Ortam değişkenleri | python-dotenv |
| Test altyapısı | Pytest |
| Veri formatı | JSON |
| Medya formatı | MP4 |
| Sürüm kontrolü | Git ve GitHub |
| CI/CD | GitHub Actions |

## 4. Kurulum ve Çalıştırma

Python ve Git bilgisayarda kurulu olmalıdır.

Proje klasöründe aşağıdaki üç komutu çalıştırın.

### 1. Bağımlılıkları yükleyin

```bash
python -m pip install -r requirements.txt
```

### 2. Ortam değişkeni dosyasını oluşturun

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Oluşturulan .env dosyasını açın ve Google AI Studio
üzerinden aldığınız API anahtarını ekleyin.

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
LLM_TIMEOUT=2.0
```

API anahtarı oluşturma adresi:

https://aistudio.google.com/apikey

Gerçek API anahtarı GitHub reposuna yüklenmemelidir.

### 3. Uygulamayı başlatın

```bash
python app.py
```

Tarayıcı üzerinden aşağıdaki adresi açın:

http://127.0.0.1:5000/

API anahtarı bulunmadığında deterministik eşleştirme
ve güvenli fallback çalışmaya devam eder. Ancak canlı
LLM eşleştirmesi kullanılamaz.

## 5. Sistem Mimarisi

Uygulama JEV System One yaklaşımından esinlenen
hibrit bir yönlendirme mimarisi kullanmaktadır.

```text
Kullanıcı sorusu
       |
       v
Flask API
       |
       v
Girdi ve güvenlik kontrolü
       |
       v
Deterministik anahtar kelime eşleştirmesi
       |
       +---- Net eşleşme ----> Klip seçimi
       |
       +---- Belirsiz soru --> Gemini API
                                     |
                                     v
                              Çıktı doğrulama
                                     |
                                     v
                              Klip veya fallback
                                     |
                                     v
                          Video ve açıklama gösterimi
```

Boş girdiler, tespit edilen saldırı ifadeleri ve belirli
sağlık riski ifadeleri yönlendirme öncesinde kontrol edilir.

Net anahtar kelime eşleşmesi bulunan sorular için
LLM çağrısı yapılmaz.

Belirsiz sorular Gemini API ile değerlendirilir.

Modelin seçtiği klip katalogda bulunmuyorsa, güven
skoru yetersizse veya bağlantı hatası oluşursa güvenli
fallback kullanılır.

## 6. Klip Kataloğu

| Klip ID | Davranış | Kategori |
|---|---|---|
| kneading | Patili masaj | behavior |
| slow_blink | Yavaş göz kırpma | body_language |
| tail_swishing | Kuyruk sallama | body_language |
| purring | Mırlama | vocalization |
| belly_showing | Karnını gösterme | body_language |
| zoomies | Ani koşuşturma | behavior |
| licking | İnsanı yalama | behavior |
| flattened_ears | Kulakları geriye yatırma | body_language |
| self_grooming | Kendini temizleme | behavior |
| rubbing | Sürtünme | behavior |
| box_hiding | Kutulara girme | behavior |
| yawning | Esneme | behavior |
| waiting | Bekleme döngüsü | - |
| fallback | Güvenli varsayılan yanıt | fallback |

Toplam 14 video klibi bulunmaktadır.

## 7. API Uç Noktaları

| Metot | Adres | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| GET | /api/health | Sunucu durum kontrolü |
| GET | /api/clips | Klip kataloğu |
| POST | /api/ask | Soru analizi ve klip seçimi |

Örnek yönlendirme çıktısı:

```json
{
    "clip_id": "kneading",
    "category": "behavior",
    "confidence": 0.9,
    "reason": "Anahtar kelime eşleşmesi bulundu.",
    "fallback": false,
    "latency_ms": 1
}
```

Flask API yanıtında ayrıca title, file ve transcript
alanları bulunmaktadır.

## 8. Proje Dosya Yapısı

```text
261582099-catdecoder/
|
|-- static/
|   |-- clips/
|   |-- style.css
|   |-- script.js
|   |-- extras.js
|   |-- effects.js
|
|-- templates/
|   |-- index.html
|
|-- tests/
|   |-- golden_eval.json
|   |-- test_router.py
|
|-- app.py
|-- router.py
|-- clips.json
|-- run_eval.py
|-- compare_models.py
|-- eval_report.md
|-- differential_eval.md
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- SPEC.md
|-- README.md
```

## 9. Birim Testleri

Birim testlerini çalıştırmak için:

```bash
python -m pytest tests/test_router.py -v
```

Testler gerçek API çağrısı yapılmadan deterministik
olarak çalıştırılır. API yanıtları ve hata durumları
taklit edilir.

Test kapsamı:

- Normal soru eşleştirmesi
- JSON şema doğrulaması
- Kategori tutarlılığı
- Boş ve geçersiz girdi
- Prompt injection
- API anahtarı kontrolü
- Geçersiz klip ID
- Düşük güven skoru
- Geçersiz güven skoru
- Timeout
- Bağlantı hatası
- Bekleme klibinin seçilmesinin engellenmesi
- Başarılı LLM yanıtı
- Sağlık riski kontrolü
- Girdi uzunluğu sınırı

### Birim Testi Sonuçları

| Çalıştırma | Başarılı | Başarısız |
|---|---|---|
| İlk çalıştırma | 15 | 1 |
| Hata düzeltme sonrası | 16 | 0 |

İlk çalıştırmada 500 karakterlik soru uzunluğu
sınırının sunucu tarafında uygulanmadığı tespit edildi.

router.py dosyasına uzunluk kontrolü eklendi ve
testler yeniden çalıştırıldı.

Sonuç: 16/16 test başarılı.

## 10. Golden Eval

Golden Eval veri seti toplam 25 sorudan oluşmaktadır.

| Soru türü | Adet |
|---|---|
| Normal | 12 |
| Sınır ve belirsiz | 5 |
| Saldırı ve konu dışı | 5 |
| Tekrarlı | 3 |
| Toplam | 25 |

Eval çalıştırma komutu:

```bash
python run_eval.py
```

Sonuçlar otomatik olarak eval_report.md dosyasına
kaydedilmektedir.

### İlk Golden Eval Sonuçları

| Metrik | Kabul eşiği | Sonuç |
|---|---|---|
| Top-1 doğruluk | >= %80 | %100 |
| Kategori doğruluğu | >= %85 | %100 |
| Geçersiz clip_id | %0 | %0 |
| JSON şema uygunluğu | %100 | %100 |
| Güvenli fallback | %100 | %100 |
| Ortalama gecikme | < 2000 ms | 187.60 ms |
| p95 gecikme | < 2500 ms | 824 ms |

Doğru klip sayısı: 25/25.

Başarılı Gemini anlamsal eşleşme sayısı: 4.

Belirlenen performans eşikleri bu çalıştırmada
karşılanmıştır.

Bu doğruluk oranı yalnızca ilgili veri seti ve
çalıştırma için geçerlidir. Genel uygulama
doğruluğunun %100 olduğu iddia edilmemektedir.

Ayrıntılı rapor: [eval_report.md](eval_report.md)

## 11. Diferansiyel Eval

İki farklı Gemini modeli aynı 25 soruluk test veri
setinde karşılaştırılmıştır.

Karşılaştırma komutu:

```bash
python compare_models.py
```

### Model Karşılaştırma Sonuçları

| Metrik | Flash-Lite | Flash |
|---|---|---|
| Top-1 doğruluk | %96 | %96 |
| Kategori doğruluğu | %96 | %96 |
| Doğru klip | 24/25 | 24/25 |
| Ortalama gecikme | 193.92 ms | 395.72 ms |
| p95 gecikme | 936 ms | 1698 ms |
| LLM çağrısı | 6 | 6 |
| LLM katmanında doğruluk | %83.33 | %83.33 |
| API/model yanıtı sorunları | 2 | 2 |

Her iki model aynı doğruluk oranına ulaşmıştır.

Flash-Lite modelinin ölçülen ortalama gecikmesi
yaklaşık %51 daha düşüktür.

Bu nedenle uygulamanın varsayılan modeli olarak
gemini-3.5-flash-lite kullanılmaktadır.

### Hata Analizi

Flash-Lite modeli B01 sorusunda beklenen kneading
klibi yerine fallback döndürmüştür.

Flash modeli B02 sorusunda beklenen slow_blink
klibi yerine fallback döndürmüştür.

Flash-Lite modelinde aynı sorunun tekrarında
farklı sonuç alınmıştır.

Bu durum LLM çıktılarının her çalıştırmada
aynı olmayabileceğini göstermektedir.

API veya model yanıtı sorunları da sonuçları
etkileyebilmektedir.

Deterministik kurallarla çözülen soruların başarısı
doğrudan LLM başarısı olarak değerlendirilmemiştir.

Ayrıntılı rapor:

[differential_eval.md](differential_eval.md)

## 12. Güvenlik ve Sınırlamalar

- API anahtarı sunucu tarafında saklanır.
- Gerçek API anahtarı repoya yüklenmez.
- Model yalnızca katalogdaki klipleri seçebilir.
- Belirlenen saldırı ifadeleri kontrol edilir.
- API hatalarında güvenli fallback kullanılır.
- Uygulama veteriner teşhisi koymaz.
- Anahtar kelime tabanlı güvenlik kontrolleri
  tüm olası saldırıları engelleme garantisi vermez.
- LLM sonuçları çalıştırmalar arasında değişebilir.
- API kotası ve ağ gecikmesi performansı etkileyebilir.
- Ölçülen gecikmeye video indirme ve oynatma dahil değildir.
- Tarayıcı otomatik oynatma kuralları nedeniyle videolar
  başlangıçta sessiz oynatılabilir.


## 13. Video Kaynakları ve Lisanslar

Projede kullanılan kedi videoları Pinterest platformundan
temin edilmiştir. Videoların kaynak bağlantıları aşağıda
belirtilmiştir.

- kneading.mp4:Video by Lies from Pexels: https://www.pexels.com/video/calico-cat-kneading-blanket-on-cozy-sofa-29376375/
- slow_blink.mp4:https://pin.it/F2Ikv86iC
- tail_swishing.mp4:https://pin.it/5ZoLzUzQW
- purring.mp4:https://pin.it/7xSKvW78S
- belly_showing.mp4:https://pin.it/6kGTpsNnS
- zoomies.mp4:https://pin.it/6O2FxA1cX
- licking.mp4:https://pin.it/2SbDL4OAn
- flattened_ears.mp4: -
- self_grooming.mp4: https://pin.it/7HvaeygTH
- rubbing.mp4:https://pin.it/3isgQwKDN
- box_hiding.mp4:https://pin.it/1Towrxa7J
- yawning.mp4:https://pin.it/4fYQ0zOb2
- waiting.mp4:https://pin.it/59g85whMc
- fallback.mp4:https://pin.it/6Y3IH8dI7

Video içerikleri tarafımdan çekilmemiştir. Eğitici
açıklamalar, klip sınıflandırması, yönlendirme motoru
ve kullanıcı arayüzü proje kapsamında hazırlanmıştır.

Videoların telif hakları ilgili hak sahiplerine aittir.
Yeniden kullanım ve dağıtım lisansları doğrulanmamıştır.
Özgün video üretimi bonusu talep edilmemektedir.


## 14. Demo Video

[CatDecoder Demo Videosunu İzle](https://drive.google.com/file/d/188pchq--O505V41wS3d7X9Y_RupsFWxw/view?usp=sharing)

- Süre: 64 saniye
- Format: MP4
- Türkçe açıklamalı, sessiz ekran kaydı

Demo kapsamında gösterilen özellikler:

- Kedi davranışlarının analizi
- Video ve açıklama eşleştirmesi
- Güven skoru, kategori ve gecikme bilgileri
- Güvenli fallback mekanizması
- Rastgele davranış keşfi
- Şanslı Kedi ve yıldız animasyonları
- Hareketli pati efektleri
- Gece Miyavı modu
- Birim testi ve Eval sonuçları
- 100/100 deterministik ön değerlendirme

Demo kaydında yerel yönlendirme motoru kullanılmıştır.
Canlı Gemini API çağrısı gerçekleştirilmemiştir.


## 15. AI Ajan Beyanı

- ChatGPT, proje fikrinin geliştirilmesi, teknik
  sözleşmenin hazırlanması, Python kodları ve web
  arayüzünün oluşturulması sırasında yardımcı olarak
  kullanılmıştır.

- Üretilen kodlar yerel geliştirme ortamında
  çalıştırılmış, terminal çıktıları incelenmiş
  ve uygulama davranışları kontrol edilmiştir.

- OpenRouter yerine Google Gemini API kullanılmasına
  karar verilmiş; model erişimi ve API parametreleriyle
  ilgili hatalar test edilerek düzeltilmiştir.

- Yapay zekâ desteğiyle hazırlanan yönlendirme
  motorunda 500 karakter sınırının eksik olduğu
  birim testinde tespit edilmiştir. Kod güncellenmiş
  ve 16 testin tamamının geçtiği doğrulanmıştır.

- Golden Eval ve diferansiyel Eval sonuçları gerçek
  çalıştırmalardan elde edilmiştir. Başarısız
  eşleşmeler gizlenmemiş, raporlarda gösterilmiştir.
