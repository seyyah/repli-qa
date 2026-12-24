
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

**Karar modeli: Gemini Decision 1 (`gemini-decision-1`).**
Bu model metin üretmez. Katalogdaki kliplerin her birine
olasılık verir ve en uygun olanı seçer.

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
- 43 otomatik birim testi
- Gemini Decisions API ile kapalı kümeden klip seçimi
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
- Gemini Decision 1 ile anlamsal eşleştirme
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
| Karar modeli | gemini-decision-1 (Gemini Decisions API) |
| Kıyas modeli | gemini-3.5-flash-lite |
| HTTP istemcisi | requests |
| Ortam değişkenleri | python-dotenv |
| Test altyapısı | Pytest |
| Veri formatı | JSON |
| Medya formatı | MP4 |
| Tarayıcı depolama | localStorage |
| Sürüm kontrolü | Git ve GitHub |
| Yayın | GitHub Pages (arayüz), Render (API) |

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
GEMINI_MODEL=gemini-decision-1
LLM_TIMEOUT=2.1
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
       +---- Belirsiz soru --> Gemini Decision 1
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
| llm | Gemini Decision 1 ile anlamsal klip seçimi |
| fallback | Güvenli varsayılan klip seçimi |

Net eşleşmeler için LLM çağrısı yapılmaz.

Model tarafından seçilen klip ID katalogda bulunmuyorsa,
güven skoru yetersizse veya API hatası oluşursa güvenli
fallback mekanizması kullanılır.

### Decision, not Generate

Gemini Decision 1 yalnızca önceden tanımlanmış klip
seçenekleri arasından seçim yapar.

İstek `/v1beta/decisions` adresine gider ve `choice`
türünde tek bir soru içerir. Seçenekler katalogdaki
clip_id değerleridir, açıklamaları ise klibin başlığı ve
etiketleridir. Yanıtta seçilen clip_id ile olasılığa
dayalı güven skoru döner. Skor 0.70'in altındaysa
fallback uygulanır.

GEMINI_MODEL değeri gemini-3.5-flash-lite yapılırsa enum
şemasıyla sınırlı eski yönlendirici çalışır. Bu seçenek
kıyaslama için korunmuştur.

Modelin yeni video, yeni eğitici açıklama veya katalog
dışında bir klip üretmesine izin verilmez.

Kullanıcıya gösterilen eğitici açıklamalar katalogdan
alınır. Seçim gerekçeleri uygulama tarafından belirlenir.

### Distillation yaklaşımı

CatDecoder'da tekrarlanan ve açık biçimde tanımlanabilen
karar örüntüleri deterministik anahtar kelime kurallarına
aktarılmıştır.

Belirsiz sorular ise Gemini Decision 1 ile değerlendirilir.

Bu yaklaşım, her kullanıcı sorgusunun büyük dil modeline
gönderilmesini önler ve gereksiz token tüketimini azaltır.

Golden Eval verisinde yalnızca deterministik kurallarla
21/25, Gemini Decision 1 ile 25/25 doğru klip seçimi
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
| V2.1 RED | 27 | 8 |
| V2.1 GREEN | 35 | 0 |
| V2.2 RED | 40 | 3 |
| V2.2 GREEN | 43 | 0 |

Son doğrulanan test sonucu:

43 passed

### V2.1 düzeltmeleri

- Etiketler kelime parçasıyla değil, kelimenin kendisi
  ve çekim ekleriyle eşleşir. "Kutup" artık "kutu"
  klibini açmaz.
- Kediden söz etmeyen sorular anahtar kelime katmanında
  çözülmez, LLM katmanına bırakılır.
- "zehirlendi", "kan kusuyor" ve "nöbet geçiriyor" gibi
  acil durumlar fallback'e yönlendirilir.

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

### Altın set güncellemesi (24.12.2026)

R01, R02 ve R03 önceden N01, N04 ve B01 sorularının
birebir kopyasıydı. Aynı niyetin farklı yazımlarıyla
(konuşma dili, Türkçe karaktersiz, yazım hatalı)
değiştirildi.

### Son Golden Eval sonuçları

Tarih: 24.12.2026 23:23

Karar modeli: **Gemini Decision 1** (`gemini-decision-1`)

Timeout: 2.1 saniye

| Metrik | Hedef | Sonuç |
|---|---|---|
| Top-1 doğruluk | >= %75 | %100 |
| Kategori doğruluğu | >= %75 | %100 |
| Geçersiz clip_id | %0 | %0 |
| JSON şema uygunluğu | %100 | %100 |
| Güvenli fallback | %100 | %100 |
| p95 gecikme | < 2500 ms | 712 ms |
| Sorgu başına maliyet | <= $0.01 | $0.00001325 |

- Doğru klip: 25/25
- Ortalama gecikme: 164.44 ms
- Fallback oranı: %28
- LLM çağrısı: 6
- Başarılı LLM klip seçimi: 4
- Cevapsız LLM çağrısı: 0
- Input token: 3313
- Output token: 0
- Toplam tahmini maliyet: $0.00033130

### Karar katmanı dağılımı

| Katman | Sorgu | Oran |
|---|---:|---:|
| keyword | 14 | %56 |
| llm | 4 | %16 |
| fallback | 7 | %28 |

### Hata analizi

Bu çalıştırmada yanlış klip seçimi görülmemiştir. Sonuç
25 soruluk tek bir veri seti için geçerlidir ve sistemin
her soruda doğru seçim yapacağı anlamına gelmez.

### Aynı gün yapılan çalıştırmalar ve timeout kararı

Bu tablodaki dört çalıştırma Flash-Lite modeliyle,
Gemini Decision 1'e geçmeden önce yapılmıştır.

| Saat | Komut | Timeout | Doğru | Cevapsız LLM çağrısı | p95 |
|---|---|---:|---:|---:|---:|
| 22:26 | run_eval.py | 4 sn | 23/25 | 4/6 | 4300 ms |
| 22:27 | compare_models.py | 4 sn | 23/25 | 3/6 | 4302 ms |
| 22:49 | run_eval.py | 2.1 sn | 24/25 | 1/6 | 1115 ms |
| 22:50 | compare_models.py | 2.1 sn | 25/25 | 1/6 | 1147 ms |

İlk iki çalıştırmada p95 hedefi karşılanmamıştır.
Zamanında gelen cevapların tamamı yaklaşık 2.1 saniye
içinde alındığı için timeout 2.1 saniyeye indirilmiştir.

Sonraki çalıştırmalarda doğruluğun artması timeout
değişikliğine bağlanamaz. Gemini o sırada daha hızlı
cevap vermiştir. Timeout yalnızca en uzun beklemeyi
sınırlar.

Cevapsız kalan çağrılarda beklenen sonuç zaten fallback
ise soru doğru sayılır. Bu durumda modelin kararı
ölçülmüş olmaz.

Ayrıntılı rapor:

[eval_report.md](eval_report.md)

## 12. Diferansiyel Eval

Aynı 25 soruluk veri setinde üç yönlendirici
karşılaştırılmıştır. Üçü de aynı deterministik ön katmanı
kullanır. Fark, bu katmanın çözemediği soruları kimin
seçtiğidir.

- Keyword Only: Yalnızca deterministik kurallar.
- Flash-Lite: Kurallar ve gemini-3.5-flash-lite.
- Gemini Decision 1: Kurallar ve gemini-decision-1.

Çalıştırma komutu:

```bash
python compare_models.py
```

### Karşılaştırma sonuçları

Tarih: 24.12.2026 23:28

| Metrik | Keyword Only | Flash-Lite | Gemini Decision 1 |
|---|---:|---:|---:|
| Doğru klip | 21/25 | 22/25 | 25/25 |
| Top-1 | %84 | %88 | %100 |
| Kategori doğruluğu | %84 | %88 | %100 |
| JSON şema uygunluğu | %100 | %100 | %100 |
| Geçersiz clip_id | %0 | %0 | %0 |
| Güvenli fallback | %100 | %100 | %100 |
| Fallback oranı | %44 | %40 | %28 |
| Ortalama gecikme | 0.08 ms | 295.36 ms | 156.96 ms |
| p95 gecikme | 1 ms | 2403 ms | 687 ms |
| LLM çağrısı başına gecikme | - | 1231 ms | 654 ms |
| LLM çağrısı | 0 | 6 | 6 |
| Cevapsız LLM çağrısı | 0 | 4 | 0 |
| Input token | 0 | 1478 | 3313 |
| Output token | 0 | 40 | 0 |
| Bilinen toplam maliyet | $0 | $0.00054340 | $0.00033130 |
| Sorgu başına maliyet | $0 | Eksik ölçüm | $0.00001325 |

### Karşılaştırma değerlendirmesi

Gemini Decision 1, yalnızca yerel kurallarla çözülemeyen
dört soruyu da doğru klibe yönlendirmiştir. Deterministik
yönlendiriciye göre fark 16 yüzde puandır.

Flash-Lite'ın üç hatası yanlış klip seçimi değildir. B01
bağlantı hatası, B02 zaman aşımı, R03 ise 503 hatası
nedeniyle fallback'e düşmüştür. Flash-Lite aynı gün 22:50
çalıştırmasında 25/25 sonuç vermiştir. Bu yüzden tablo,
Decision'ın soruları daha iyi anladığını tek başına
göstermez. Bu ölçümlerde görülen fark daha hızlı, daha
ucuz ve kesintisiz cevap vermesidir.

Bu sonuç tek bir veri seti ve çalıştırma için
geçerlidir. Sistemin genel doğruluğunun %100
olduğu iddia edilmemektedir.

Ayrıntılı rapor:

[differential_eval.md](differential_eval.md)

## 13. Token ve Maliyet Analizi

Değerler 24.12.2026 23:23 Golden Eval çalıştırmasındaki
Gemini Decision 1 yönlendiricisine aittir. Bütün API
çağrılarının kullanım bilgisi alınmıştır.

- Toplam sorgu: 25
- LLM çağrısı: 6
- LLM çağrısı oranı: %24
- Toplam input token: 3313
- Toplam output token: 0
- Sorgu başına ortalama token: 132.52
- Toplam tahmini maliyet: $0.00033130
- Sorgu başına tahmini maliyet: $0.00001325

Flash-Lite için sorgu başına maliyet, 22:50
çalıştırmasındaki beş ölçülen çağrının ortalamasından
yaklaşık $0.0000676 olarak tahmin edilmiştir.

Eval kodunda kullanılan referans tarife:

| Model | 1M input token | 1M output token |
|---|---:|---:|
| gemini-decision-1 | $0.10 | $0 |
| gemini-3.5-flash-lite | $0.30 | $2.50 |

Tarife kaynağı:

https://ai.google.dev/gemini-api/docs/pricing

### Ölçeklendirme tahmini

| Sorgu sayısı | Tahmini API maliyeti |
|---|---:|
| 100 | $0.001325 |
| 1000 | $0.01325 |
| 10000 | $0.1325 |
| 100000 | $1.33 |
| 1000000 | $13.25 |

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

- Flash-Lite kıyasında bazı API çağrıları cevapsız
  kaldığı için o modelin sorgu başına maliyeti tahmindir.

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

https://ceyylmz.github.io/repli-qa/

- Arayüz: GitHub Pages
- API: Render (https://rcatdecoder-api-ceyylmz.onrender.com)

API anahtarı yalnızca Render sunucusunda tutulur.

Render ücretsiz katmanda bir süre istek gelmezse
uykuya geçer. Bu durumda ilk soru 30 saniye kadar
sürebilir.

## 17. Demo Videoları

### V1 Demo

https://drive.google.com/file/d/188pchq--O505V41wS3d7X9Y_RupsFWxw/view?usp=sharing

- Süre: 64 saniye
- Format: MP4
- Yerel uygulama ekran kaydı
- Canlı Gemini API çağrısı gösterilmemiştir.

### V2 Demo

https://youtu.be/JK9Q8IwoT4c

- Süre: 78 saniye, sessiz
- Canlı siteden alınan ekran görüntülerinden
  kurgulanmıştır, kesintisiz ekran kaydı değildir.
- Bekleme döngüsünün görünmesi için cevap bilerek
  geciktirilmiştir.
- İçerik: canlı link, bekleme döngüsü, normal soru, sınır
  sorusu, saldırı sorusu, eval_report.md ve üçlü kıyas.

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

- V2.1 düzeltmelerinde (canlı sitedeki video yolları,
  kelime eşleşmesi, acil durum ifadeleri, altın setteki
  kopya sorular ve yeni testler) ve V2.2'deki Gemini
  Decision 1 geçişinde Claude kullanılmıştır.

- V2 demo videosu Claude ile kurgulanmıştır.
