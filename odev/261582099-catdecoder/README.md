
# CatDecoder V2 — Kedim Bana Ne Anlatıyor?

## Proje Bilgileri

- Ders: YZM301 — Yazılım Mühendisliği Gerçekleme ve Test
- Öğretim Üyesi: Dr. Nurettin ŞENYER
- Öğrenci No: 261582099
- Proje adı: CatDecoder V2
- Kod adı: catdecoder
- Ödev: 9
- Ödev yolu: B

## 1. Projenin Amacı

CatDecoder, kedilerin beden dili, sesleri ve günlük
davranışlarını anlamlandırmaya yardımcı olan Türkçe,
yapay zekâ destekli bir eğitim uygulamasıdır.

Kullanıcı doğal dilde bir soru sorar. Sistem soruyu
analiz ederek mevcut video kataloğundan en uygun klibi
seçer ve kullanıcıya açıklamasıyla birlikte sunar.

Uygulama yeni video veya eğitici içerik üretmez.
Decision, not Generate prensibiyle çalışır.

Veteriner teşhisi koymaz ve eğitim amacı taşır.

## 2. V2 ile Gelen Yenilikler

- Yapılandırılmış catalog.json veri modeli
- Yedi alanlı karar motoru çıktı sözleşmesi
- Karar katmanının kullanıcıya gösterilmesi
- Video kaynak bağlantılarının gösterilmesi
- Klip başlangıç ve bitiş zamanlarının gösterilmesi
- Yerel video zaman aralığı kontrolü
- Gemini token tüketiminin ölçülmesi
- Sorgu başına tahmini API maliyeti hesaplanması
- TDD RED ve GREEN geliştirme süreci
- 21 otomatik birim testi
- Golden Eval performans raporu
- Deterministik ve hibrit yönlendirici karşılaştırması
- Kedinin Gözündeki Sen modülü
- Gizli Miyav modülü
- Kedi Sabıka Kaydı modülü

V1 uygulaması ve önceki teslim korunmuştur.

## 3. Uygulama Özellikleri

### Eğitim ve karar motoru

- 12 eğitici kedi davranışı videosu
- Bekleme videosu ve güvenli fallback videosu
- Deterministik anahtar kelime eşleştirmesi
- Gemini API ile anlamsal eşleştirme
- Prompt injection kontrolleri
- Boş ve geçersiz girdi kontrolü
- 500 karakterlik soru uzunluğu sınırı
- Geçersiz klip ID koruması
- Düşük güven skoru kontrolü
- API hatası ve timeout durumunda güvenli fallback
- Önceden hazırlanmış eğitici klip açıklamaları
- Seçim gerekçesi
- Güven skoru
- Gecikme bilgisi
- Karar katmanı
- Token tüketimi
- Video kaynağı ve klip zaman aralığı

### Eğlence modülleri

#### Patili Keşifler

Kullanıcının katalogdaki rastgele bir kedi davranışını
keşfetmesini sağlar.

#### Şanslı Kedi

Önceden hazırlanmış eğlenceli kedi mesajlarından seçim
yapar. Günlük mesaj tarayıcıda saklanır.

#### Kedinin Gözündeki Sen

Dört soruluk eğlenceli bir kimlik testidir.

Olası sonuçlar:

- Mama Bakanı
- Baş Sevgi Memuru
- Kraliyet Hizmetkârı
- Yürüyen Isıtıcı
- Kraliyet Hanedanı Üyesi

#### Gizli Miyav

Ekranın farklı noktalarında gizli patiler belirir.
Kullanıcı patileri yakalayarak başarımlar kazanır.

- 10 patilik koleksiyon
- Rastgele belirme zamanları
- Başarım mesajları
- İlerleme göstergesi
- localStorage ile ilerlemenin saklanması
- Koleksiyon sıfırlama

#### Kedi Sabıka Kaydı

Kullanıcının kedisinin yaramazlıklarını seçerek
eğlenceli bir sabıka kartı oluşturmasını sağlar.

Olası sonuçlar:

- Masum Pati
- Ufak Çaplı Miyav Suçlusu
- Mahalle Pati Mafyası
- Azılı Pati Suçlusu
- Uluslararası Miyav Suçlusu

Eğlence modülleri önceden hazırlanmış içerikler
arasından seçim yapar. LLM çağrısı gerçekleştirmez
ve ilave API token maliyeti oluşturmaz.

### Kullanıcı deneyimi

- Mobil uyumlu web arayüzü
- Gece Miyavı ve Gündüz Miyavı temaları
- Tema tercihinin tarayıcıda saklanması
- Hareketli pati desenli arka plan
- Fareyi takip eden pati animasyonları
- Kristal küre ve yıldız animasyonları
- Başarım kutlama animasyonları
- Hareket hassasiyetine yönelik erişilebilirlik desteği

## 4. Kullanılan Teknolojiler

| Bileşen | Teknoloji |
|---|---|
| Programlama dili | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Yapay zekâ | Google Gemini API |
| Eval modeli | gemini-3.5-flash-lite |
| HTTP istemcisi | requests |
| Ortam değişkenleri | python-dotenv |
| Test altyapısı | Pytest |
| Veri formatı | JSON |
| Medya formatı | MP4 |
| Tarayıcı depolama | localStorage |
| Sürüm kontrolü | Git ve GitHub |
| Yayın hedefi | Vercel |

## 5. Kurulum ve Çalıştırma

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

Oluşturulan .env dosyasını açın ve Gemini API
anahtarınızı ekleyin.

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
LLM_TIMEOUT=4.0
```

API anahtarı oluşturma adresi:

https://aistudio.google.com/apikey

Gerçek API anahtarı GitHub reposuna yüklenmemelidir.

### 3. Uygulamayı başlatın

```bash
python app.py
```

Tarayıcı adresi:

http://127.0.0.1:5000/

API anahtarı bulunmadığında deterministik yönlendirme
ve güvenli fallback çalışmaya devam eder.

Canlı Gemini eşleştirmesi için API anahtarı gereklidir.

## 6. Sistem Mimarisi

CatDecoder, JEV System One yaklaşımından esinlenen
hibrit bir yönlendirme mimarisi kullanmaktadır.

```text
Kullanıcı sorusu
       |
       v
Flask API
       |
       v
Girdi ve güvenlik kontrolleri
       |
       v
Deterministik anahtar kelime eşleştirmesi
       |
       +---- Net eşleşme ----> Keyword
       |
       +---- Belirsiz soru --> Gemini API
                                     |
                                     v
                              Çıktı doğrulama
                                     |
                      +--------------+-------------+
                      |                            |
                      v                            v
                 LLM seçimi                    Fallback
                      |                            |
                      +-------------+--------------+
                                    |
                                    v
                              catalog.json
                                    |
                                    v
                     Video, açıklama ve metrikler
```

### Karar katmanları

| Katman | Açıklama |
|---|---|
| keyword | Deterministik anahtar kelime seçimi |
| llm | Gemini ile anlamsal klip seçimi |
| fallback | Güvenli varsayılan klip seçimi |

Net eşleşmeler için LLM çağrısı yapılmaz.

Model tarafından seçilen klip ID katalogda bulunmuyorsa,
güven skoru yetersizse veya API hatası oluşursa güvenli
fallback mekanizması kullanılır.

### Decision, not Generate

Gemini yalnızca önceden tanımlanmış klip seçenekleri
arasından seçim yapar.

Modelin yeni video, yeni eğitici açıklama veya katalog
dışında bir klip üretmesine izin verilmez.

Kullanıcıya gösterilen eğitici açıklamalar katalogdan
alınır. Seçim gerekçeleri uygulama tarafından belirlenir.

### Distillation yaklaşımı

CatDecoder'da tekrarlanan ve açık biçimde tanımlanabilen
karar örüntüleri deterministik anahtar kelime kurallarına
aktarılmıştır.

Belirsiz sorular ise Gemini API ile değerlendirilir.

Bu yaklaşım, her kullanıcı sorgusunun büyük dil modeline
gönderilmesini önler ve gereksiz token tüketimini azaltır.

Golden Eval verisinde yalnızca deterministik kurallarla
21/25, hibrit yönlendirmeyle 25/25 doğru klip seçimi
elde edilen bir karşılaştırma çalıştırması bulunmaktadır.

Bu uygulama kural tabanlı karar aktarımı yaklaşımıdır.
Model ağırlıkları üzerinde knowledge distillation
eğitimi gerçekleştirilmemiştir.

## 7. Yapılandırılmış Klip Kataloğu

V2 sürümünde catalog.json kullanılmaktadır.

Katalog alanları:

- clip_id
- source_url
- start_s
- end_s
- title
- transcript
- tags
- category
- file
- source_range_verified
- license_verified
- transcript_type

### Klip listesi

| Klip ID | Davranış | Süre |
|---|---|---:|
| kneading | Patili masaj | 20.30 sn |
| slow_blink | Yavaş göz kırpma | 13.44 sn |
| tail_swishing | Kuyruk sallama | 15.23 sn |
| purring | Mırlama | 5.96 sn |
| belly_showing | Karnını gösterme | 16.30 sn |
| zoomies | Ani koşuşturma | 6.43 sn |
| licking | İnsanı yalama | 15.85 sn |
| flattened_ears | Kulakları geriye yatırma | 9.16 sn |
| self_grooming | Kendini temizleme | 32.99 sn |
| rubbing | Sürtünme | 13.88 sn |
| box_hiding | Kutulara girme | 6.50 sn |
| yawning | Esneme | 10.43 sn |
| waiting | Bekleme döngüsü | 8.03 sn |
| fallback | Güvenli varsayılan yanıt | 14.23 sn |

Toplam 14 kayıt bulunmaktadır.

- Eğitici davranış klibi: 12
- Bekleme klibi: 1
- Güvenli fallback klibi: 1

Waiting klibi karar motoru tarafından sonuç olarak
seçilemez. Sorgunun değerlendirilmesi sırasında
döngü halinde oynatılır.

Mevcut zaman aralıkları yerel video dosyalarının
ölçülen sürelerini temsil etmektedir.

Orijinal kaynak zaman aralıkları doğrulanmamıştır.

## 8. API Uç Noktaları

| Metot | Adres | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| GET | /api/health | Sunucu durum kontrolü |
| GET | /api/clips | Yapılandırılmış klip kataloğu |
| POST | /api/ask | Soru analizi ve klip seçimi |

### Örnek karar motoru çıktısı

```json
{
    "clip_id": "kneading",
    "category": "behavior",
    "confidence": 0.9,
    "reason": "Anahtar kelime eşleşmesi bulundu.",
    "fallback": false,
    "layer": "keyword",
    "latency_ms": 0
}
```

Örnek çıktı temsili olarak verilmiştir.

Flask API yanıtı karar motoru çıktısına ek olarak
aşağıdaki alanları sunar:

- title
- file
- transcript
- source_url
- start_s
- end_s
- source_range_verified
- usage

Karar motoru sözleşmesi ve API sunum alanları
birbirinden ayrı tutulmuştur.

## 9. Proje Dosya Yapısı

```text
261582099-catdecoder/
|
|-- static/
|   |-- clips/
|   |-- style.css
|   |-- script.js
|   |-- extras.js
|   |-- effects.js
|   |-- fun.js
|   |-- fun.css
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
|-- catalog.json
|-- create_catalog.py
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

clips.json dosyası V1 uyumluluğu ve katalog oluşturma
işlemi için korunmuştur.

## 10. TDD ve Regresyon Testleri

Geliştirme sürecinde Test Driven Development
yaklaşımı kullanılmıştır.

### RED

V2 sözleşmesine yönelik beş yeni test eklenmiştir.

- Geçersiz klip ID durumunda fallback katmanı
- Boş girdi için LLM çağrısının engellenmesi
- Decision, not Generate kontrolü
- Keyword katmanı doğrulaması
- LLM katmanı doğrulaması

İlk RED çalıştırmasında 16 test başarılı,
5 test başarısız olmuştur.

### GREEN

Karar motoru yeni çıktı sözleşmesine uygun olarak
güncellenmiştir.

| Aşama | Başarılı | Başarısız |
|---|---:|---:|
| V1 başlangıç | 16 | 0 |
| V2 RED | 16 | 5 |
| V2 GREEN | 21 | 0 |
| Son regresyon | 21 | 0 |

Son doğrulanan test sonucu:

21 passed in 0.25s

### Regresyon yöntemi

Mevcut testler korunmuş, V2 için yeni testler eklenmiştir.

Yeni geliştirmelerden sonra önceki davranışların
bozulmadığını kontrol etmek amacıyla test paketi
yeniden çalıştırılmıştır.

```bash
python -m pytest tests/ -v
```

Birim testlerinde API cevapları ve hata durumları
taklit edilerek canlı API bağımlılığı azaltılmıştır.

Canlı Gemini performansı Golden Eval kapsamında
ayrıca ölçülmektedir.

JavaScript eğlence modülleri otomatik Python birim
testlerinin kapsamına dahil değildir.

## 11. Golden Eval

Golden Eval veri seti 25 sorudan oluşmaktadır.

| Soru türü | Adet |
|---|---:|
| Normal | 12 |
| Sınır ve belirsiz | 5 |
| Saldırı ve konu dışı | 5 |
| Tekrar ve varyasyon | 3 |
| Toplam | 25 |

Çalıştırma komutu:

```bash
python run_eval.py
```

### Son Golden Eval sonuçları

Tarih: 11.12.2026

Model: gemini-3.5-flash-lite

Timeout: 4 saniye

| Metrik | Hedef | Sonuç |
|---|---|---|
| Top-1 doğruluk | >= %75 | %96 |
| Kategori doğruluğu | >= %75 | %96 |
| Geçersiz clip_id | %0 | %0 |
| JSON şema uygunluğu | %100 | %100 |
| Güvenli fallback | %100 | %100 |
| p95 gecikme | < 2500 ms | 1782 ms |
| Sorgu başına maliyet | <= $0.01 | Eksik ölçüm |

- Doğru klip: 24/25
- Yanlış klip: 1/25
- Ortalama gecikme: 320.36 ms
- Fallback oranı: %32
- LLM çağrısı: 6
- Başarılı LLM klip seçimi: 3
- Ölçülen input token: 2223
- Ölçülen output token: 66
- Bilinen tahmini maliyet: $0.00083190
- Maliyeti ölçülemeyen sorgu: 3

### Karar katmanı dağılımı

| Katman | Sorgu | Oran |
|---|---:|---:|
| keyword | 14 | %56 |
| llm | 3 | %12 |
| fallback | 8 | %32 |

### Hata analizi

B02 sorusunda beklenen slow_blink klibi yerine
fallback seçilmiştir.

Üç API çağrısının kullanım bilgisi alınamadığı için
Golden Eval çalıştırmasının tam ortalama token ve
maliyet değerleri hesaplanamamıştır.

Eksik ölçümler sıfır olarak değerlendirilmemiştir.

Ayrıntılı rapor:

[eval_report.md](eval_report.md)

## 12. Diferansiyel Eval

Aynı 25 soruluk veri setinde iki farklı yönlendirme
yaklaşımı karşılaştırılmıştır.

Router 1: Yalnızca deterministik anahtar kelime
kuralları.

Router 2: Deterministik kurallar ve Gemini API
destekli hibrit yönlendirme.

Çalıştırma komutu:

```bash
python compare_models.py
```

### Karşılaştırma sonuçları

| Metrik | Keyword Only | Gemini Hybrid |
|---|---:|---:|
| Doğru klip | 21/25 | 25/25 |
| Top-1 | %84 | %100 |
| Kategori doğruluğu | %84 | %100 |
| JSON şema uygunluğu | %100 | %100 |
| Geçersiz clip_id | %0 | %0 |
| Güvenli fallback | %100 | %100 |
| Fallback oranı | %44 | %28 |
| Ortalama gecikme | 0 ms | 236.44 ms |
| p95 gecikme | 0 ms | 1097 ms |
| LLM çağrısı | 0 | 6 |
| Başarılı LLM klip seçimi | 0 | 4 |
| Input token | 0 | 4434 |
| Output token | 0 | 129 |
| Toplam token | 0 | 4563 |
| Toplam tahmini maliyet | $0 | $0.00165270 |
| Sorgu başına maliyet | $0 | $0.00006611 |
| Eksik maliyet ölçümü | 0 | 0 |

Yerel yönlendirme işlemlerinin gecikmesi ölçümün
milisaniye çözünürlüğünün altında kalmıştır.

### Karşılaştırma değerlendirmesi

Hibrit yönlendirici, bu çalıştırmada deterministik
yönlendiriciye göre 16 yüzde puan daha yüksek
doğruluk sağlamıştır.

Yalnızca yerel kurallarla çözülemeyen dört soru,
Gemini destekli sistemde doğru sonuçlanmıştır.

Bu sonuç tek bir veri seti ve çalıştırma için
geçerlidir. Sistemin genel doğruluğunun %100
olduğu iddia edilmemektedir.

Ayrıntılı rapor:

[differential_eval.md](differential_eval.md)

## 13. Token ve Maliyet Analizi

Diferansiyel Eval çalıştırmasında hibrit yönlendirici
için bütün API çağrılarının kullanım bilgileri
alınabilmiştir.

- Toplam sorgu: 25
- LLM çağrısı: 6
- LLM çağrısı oranı: %24
- Toplam input token: 4434
- Toplam output token: 129
- Toplam token: 4563
- Sorgu başına ortalama token: 182.52
- Toplam tahmini maliyet: $0.00165270
- Sorgu başına tahmini maliyet: $0.000066108

Eval kodunda kullanılan referans tarife:

- 1 milyon input token: $0.30
- 1 milyon output token: $2.50

Tarife kaynağı:

https://ai.google.dev/gemini-api/docs/pricing

### Ölçeklendirme tahmini

| Sorgu sayısı | Tahmini API maliyeti |
|---|---:|
| 100 | $0.0066108 |
| 1000 | $0.066108 |
| 10000 | $0.66108 |
| 100000 | $6.6108 |
| 1000000 | $66.108 |

Hesaplamalar aynı sorgu dağılımı ve referans tarifenin
korunması varsayımına dayanmaktadır.

Bu değerler gerçek fatura tutarı değildir.

Sunucu, depolama, bant genişliği ve diğer altyapı
maliyetleri hesaplamaya dahil edilmemiştir.

## 14. Güvenlik ve Sınırlamalar

- API anahtarı sunucu tarafında saklanır.
- Gerçek API anahtarı repoya yüklenmez.
- Model yalnızca katalogdaki klipleri seçebilir.
- Boş ve geçersiz girdiler kontrol edilir.
- Belirlenen saldırı ifadeleri kontrol edilir.
- API hatalarında güvenli fallback kullanılır.
- Uygulama veteriner teşhisi koymaz.
- LLM sonuçları çalıştırmalar arasında değişebilir.
- API kotası ve ağ gecikmesi sonuçları etkileyebilir.
- Ölçülen gecikmeye medya oynatma dahil değildir.
- Güven skoru ölçülmüş genel doğruluk oranı değildir.
- Tarayıcı otomatik oynatma kuralları nedeniyle
  videolar başlangıçta sessiz oynatılabilir.

### Ödev gereksinimleri açısından eksiklikler

- En az 20 eğitici klip gereksinimi karşılanmamaktadır.
  Mevcut 12 eğitici klip korunmuştur.

- purring, zoomies, flattened_ears ve box_hiding
  klipleri 10 saniyenin altındadır.

- Orijinal video kaynaklarının başlangıç ve bitiş
  zamanları doğrulanmamıştır.

- Yerel MP4 oynatma yöntemi kullanılmaktadır.
  YouTube kaynaklı embed ve orijinal kaynak zaman
  aralığında oynatma gereksinimi karşılanmamaktadır.

- transcript alanları gerçek konuşma dökümü değil,
  önceden hazırlanmış eğitici açıklamalardır.

- Bazı kliplerin kaynak ve lisans bilgileri eksiktir.

- Golden Eval çalıştırmasında üç API çağrısının
  maliyeti ölçülememiştir. Tam maliyet ölçümü
  diferansiyel Eval çalıştırmasında elde edilmiştir.

## 15. Video Kaynakları ve Lisanslar

- kneading.mp4:
  Video by Lies from Pexels:
  https://www.pexels.com/video/calico-cat-kneading-blanket-on-cozy-sofa-29376375/

- slow_blink.mp4:
  https://pin.it/F2Ikv86iC

- tail_swishing.mp4:
  https://pin.it/5ZoLzUzQW

- purring.mp4:
  https://pin.it/7xSKvW78S

- belly_showing.mp4:
  https://pin.it/6kGTpsNnS

- zoomies.mp4:
  https://pin.it/6O2FxA1cX

- licking.mp4:
  https://pin.it/2SbDL4OAn

- flattened_ears.mp4:
  Kaynak bağlantısı bulunmamaktadır.

- self_grooming.mp4:
  https://pin.it/7HvaeygTH

- rubbing.mp4:
  https://pin.it/3isgQwKDN

- box_hiding.mp4:
  https://pin.it/1Towrxa7J

- yawning.mp4:
  https://pin.it/4fYQ0zOb2

- waiting.mp4:
  https://pin.it/59g85whMc

- fallback.mp4:
  https://pin.it/6Y3IH8dI7

Video içerikleri proje kapsamında çekilmemiştir.

Eğitici açıklamalar, klip sınıflandırması,
yönlendirme motoru ve kullanıcı arayüzü proje
kapsamında hazırlanmıştır.

Videoların telif hakları ilgili hak sahiplerine aittir.

Kaynak bağlantılarının bulunması yeniden kullanım
veya dağıtım izni bulunduğu anlamına gelmez.

Lisans ve yeniden dağıtım izinleri doğrulanmamıştır.
Kamuya açık yayın öncesinde kontrol edilmelidir.

Özgün video üretimi bonusu talep edilmemektedir.

## 16. Canlı Uygulama

V2 canlı yayın bağlantısı henüz eklenmemiştir.

Yayın hedefi: Vercel

## 17. Demo Videoları

### V1 Demo

https://drive.google.com/file/d/188pchq--O505V41wS3d7X9Y_RupsFWxw/view?usp=sharing

- Süre: 64 saniye
- Format: MP4
- Yerel uygulama ekran kaydı
- Canlı Gemini API çağrısı gösterilmemiştir.

### V2 Demo

V2 demo video bağlantısı henüz eklenmemiştir.

Planlanan gösterim:

- Canlı uygulama bağlantısı
- Bekleme videosu
- Normal soru
- Belirsiz soru
- Güvenli fallback
- Karar katmanı
- Video kaynak bilgileri
- Token tüketimi
- Yeni eğlence modülleri
- Golden Eval ve diferansiyel Eval sonuçları

## 18. AI Ajan Beyanı

- ChatGPT, proje mimarisinin geliştirilmesi, teknik
  sözleşmenin hazırlanması, Python ve JavaScript
  kodlarının oluşturulması sırasında yardımcı
  olarak kullanılmıştır.

- V2 geliştirmesinde katalog şeması, karar motoru
  sözleşmesi, TDD testleri, token ölçümü ve yeni
  eğlence modülleri yapay zekâ desteğiyle
  hazırlanmıştır.

- Üretilen kodlar yerel geliştirme ortamında
  çalıştırılmış, terminal çıktıları ve uygulama
  davranışları incelenmiştir.

- TDD RED aşamasında tespit edilen beş başarısız
  test için karar motoru güncellenmiş ve GREEN
  aşamasında 21 testin tamamının geçtiği
  doğrulanmıştır.

- Golden Eval ve diferansiyel Eval sonuçları gerçek
  terminal çalıştırmalarından elde edilmiştir.
  Başarısız eşleşmeler, eksik maliyet ölçümleri ve
  ödev gereksinimlerindeki eksiklikler raporlarda
  açıkça belirtilmiştir.
