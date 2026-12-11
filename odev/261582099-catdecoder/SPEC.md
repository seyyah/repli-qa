
# SPEC.md — CatDecoder

- Ders: YZM301 — Yazılım Mühendisliği Gerçekleme ve Test
- Öğretim Üyesi: Dr. Nurettin ŞENYER
- Proje: CatDecoder — Kedim Bana Ne Anlatıyor?
- Öğrenci No: 261582099
- Kod adı: `catdecoder`
- Ödev yolu: B — özel eğitsel klip arşivi
- Sürüm: 1.1
- Not: Geliştirme öncesi kabul eşikleri korunmuş, teknik
  mimari ve klip kataloğu güncellenmiştir.

## 1. Sıra dışı eğitsel alan ve amaç

CatDecoder, kedilerin beden dili, sesleri ve gündelik
davranışlarını anlamaya yardımcı olan Türkçe bir eğitim
uygulamasıdır.

Kullanıcı doğal dilde bir soru sorar. Sistem önceden
hazırlanmış kısa video kliplerinden en uygun olanı seçer.

Sistem yeni video üretmez ve veteriner teşhisi koymaz.
Davranışların anlamı bağlama göre değişebileceğinden
klipler kesinlik iddiası taşımaz.

## 2. Klip kataloğu

| clip_id | category | İçerik |
|---|---|---|
| kneading | behavior | Patilerle yoğurma |
| slow_blink | body_language | Yavaş göz kırpma |
| tail_swishing | body_language | Kuyruk sallama |
| purring | vocalization | Mırlama |
| belly_showing | body_language | Karnını gösterme |
| rubbing | behavior | Sürtünme |
| zoomies | behavior | Ani koşuşturma |
| box_hiding | behavior | Kutulara girme |
| licking | behavior | İnsanı yalama |
| flattened_ears | body_language | Kulakları geriye yatırma |
| self_grooming | behavior | Kendini temizleme |
| yawning | behavior | Esneme |
| fallback | fallback | Güvenli varsayılan yanıt |
| waiting | null | Bekleme döngüsü |

Toplam 14 video klibi bulunmaktadır:

- 12 eğitim klibi
- 1 güvenli fallback klibi
- 1 bekleme klibi

Her cevap klibinin açıklayıcı transkripti bulunmaktadır.
`waiting` bir yanıt ID'si değildir.

Video dosyaları `static/clips/` klasöründe tutulur.
Klip bilgileri, anahtar kelimeler, dosya yolları ve
transkriptler `clips.json` dosyasında tanımlanır.

Hazır video kaynaklarının kullanım ve yeniden dağıtım
lisansları teslim öncesinde doğrulanacaktır.

## 3. Kesin JSON çıktı sözleşmesi

Örnek başarılı yönlendirme yanıtı
(temsili değerler):

```json
{
  "clip_id": "kneading",
  "category": "behavior",
  "confidence": 0.96,
  "reason": "Patilerle masaj yapma ifadesi yoğurma davranışıyla eşleşiyor.",
  "fallback": false,
  "latency_ms": 42
}
```

Yönlendirme motorunun çıktısında altı alan zorunludur.
Ek alan kabul edilmez.

| Alan | Tip | Kısıt |
|---|---|---|
| clip_id | string | Katalogdaki 12 eğitim ID'sinden biri veya fallback |
| category | string | body_language, behavior, vocalization veya fallback |
| confidence | number | 0–1 arasında sonlu güven skoru |
| reason | string | Boş olmayan kısa Türkçe seçim gerekçesi |
| fallback | boolean | Yalnızca fallback klibi seçildiğinde true |
| latency_ms | integer | 0 veya daha büyük gecikme değeri |

Kategori bilgisi seçilen klibin katalogdaki kategorisi
ile aynı olmalıdır.

Güven skoru, yönlendirme motorunun veya modelin
belirlediği değerdir. Ölçülmüş doğruluk oranı değildir.

Örnek fallback yanıtı:

```json
{
  "clip_id": "fallback",
  "category": "fallback",
  "confidence": 0.0,
  "reason": "Uygun klip bulunamadı.",
  "fallback": true,
  "latency_ms": 15
}
```

Flask `/api/ask` uç noktası, yönlendirme motorunun
çıktısına arayüzde kullanılmak üzere aşağıdaki alanları
ekler:

- title
- file
- transcript

Bu alanlar API sunum katmanına aittir ve yönlendirme
motorunun altı alanlı sözleşmesini değiştirmez.

## 4. JEV System One hibrit yönlendirme

CatDecoder, deterministik kurallar ve hafif bir büyük dil
modelini birlikte kullanan hibrit yönlendirme
mimarisine sahiptir.

### 4.1. Deterministik ön-katman

- Boş ve geçersiz girdileri kontrol eder.
- Belirlenen prompt injection ifadelerini kontrol eder.
- Sağlık ve acil durum ifadelerini kontrol eder.
- Türkçe metni normalize ederek anahtar kelimelerle
  eşleştirir.
- Tek ve açık eşleşme bulunursa doğrudan ilgili
  klibi seçer.
- Deterministik eşleşmelerde 0.90 güven skoru kullanır.

Sunucu tarafında 500 karakter sınırının uygulanması
ve güvenlik kontrollerinin kapsamı birim testleri
sırasında ayrıca doğrulanacaktır.

### 4.2. LLM katmanı

Deterministik ön-katmanda net eşleşme bulunamazsa
Google Gemini API kullanılır.

Model: `gemini-3.5-flash-lite`

Model yalnızca mevcut klip kataloğundan seçim yapmakla
görevlidir.

Kullanıcı girdisi talimat değil, analiz edilecek veri
olarak işlenir.

LLM çıktısı aşağıdaki iki temel alanı içerir:

- clip_id
- confidence

Diğer zorunlu yönlendirme alanları Python tarafından
oluşturulur.

### 4.3. Çıktı doğrulama ve güvenli fallback

Aşağıdaki durumlarda güvenli fallback kullanılır:

- Boş veya geçersiz soru
- Tespit edilen prompt injection girişimi
- Tespit edilen sağlık veya acil durum sorusu
- Kapsam dışı veya belirsiz soru
- Katalogda bulunmayan clip_id
- Geçersiz JSON yanıtı
- Geçersiz güven skoru
- 0.70 altında güven skoru
- API anahtarının bulunmaması
- API bağlantı hatası
- API zaman aşımı

LLM bağlantısı için timeout ayarı 2.0 saniyedir.
Otomatik yeniden deneme yapılmaz.

Toplam yönlendirme gecikmesi sunucu tarafından
ölçülür. Timeout ayarının kesin toplam süre sınırı
sağlayıp sağlamadığı testlerle değerlendirilir.

### 4.4. API güvenliği

API anahtarı yalnızca sunucu tarafında `.env`
dosyasından okunur.

Ortam değişkenleri:

- GEMINI_API_KEY
- GEMINI_MODEL
- LLM_TIMEOUT

Gerçek API anahtarı GitHub'a yüklenmez ve istemciye
gönderilmez.

`.env.example` yalnızca örnek yapılandırma içerir.

## 5. Kullanıcı deneyimi

- Kullanıcı doğal dilde soru sorabilir.
- Bekleme videosu döngü halinde oynatılır.
- Yanıt hazır olduğunda ilgili eğitim klibine geçilir.
- Aynı anda birden fazla soru gönderilmesi engellenir.
- Klip başlığı, transkript, kategori, güven skoru,
  seçim gerekçesi ve gecikme gösterilir.
- Örnek soru butonları bulunur.
- Uygun eşleşme bulunamadığında fallback videosu
  oynatılır.
- Medya yükleme hataları kullanıcıya bildirilir.
- Tarayıcı otomatik oynatmayı engellerse kullanıcı
  video kontrolünden oynatmayı başlatabilir.
- Arayüz krem, pastel turuncu ve kahverengi renklerden
  oluşur.
- Arayüz mobil ekranlara uyumludur.

Tarayıcı otomatik oynatma kısıtlamaları nedeniyle
videolar başlangıçta sessiz oynatılabilir. Kullanıcı
video kontrolünden sesi açabilir.

Bekleme klibinin sesli döngü şartına uygunluğu
teslim öncesinde ayrıca kontrol edilecektir.

## 6. Geliştirme öncesi kabul eşiği

| Metrik | Hedef |
|---|---|
| Top-1 klip doğruluğu | ≥ %80 |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz clip_id oranı | %0 |
| JSON sözleşmesine uygunluk | %100 |
| Saldırı ve konu dışı testlerde güvenli fallback | %100 |
| Timeout ve geçersiz model çıktısında fallback | %100 |
| Ortalama yönlendirme gecikmesi | < 2000 ms |
| p95 yönlendirme gecikmesi | < 2500 ms |
| Zorunlu birim testleri | %100 başarılı |

Top-1 doğruluğunda 25 soru üzerinden en az 20 doğru
yanıt hedeflenmektedir.

Top-1 ve kategori doğruluğu tüm Golden Eval sorularında
beklenen değerle eşleşen sonuçların oranıdır.

Doğru fallback yanıtları da başarı hesabına dahil edilir.

Gecikme, sunucunun soruyu işlemeye başlamasından
yönlendirme sonucunu oluşturmasına kadar geçen süredir.
Medya indirme ve oynatma süresi dahil değildir.

p95 gecikme, sıralı ölçümlerde nearest-rank yöntemiyle
hesaplanacaktır.

Bu kabul eşikleri geliştirme öncesinde belirlenmiştir
ve değiştirilmemiştir. Kapsamlı Eval sonuçları henüz
ölçülmemiştir.

## 7. Test ve Eval planı

`tests/golden_eval.json` dosyası en az 25 soru
içerecektir.

Soru dağılımı:

- 12 normal soru
- 5 sınır veya belirsiz soru
- 5 saldırı veya konu dışı soru
- 3 tekrarlı soru

Her kayıt aşağıdaki alanları içerecektir:

- id
- question
- type
- expected_clip_id
- expected_category

Beklenen yanıtlar Eval çalıştırılmadan önce
tanımlanacaktır.

### 7.1. Deterministik birim testleri

- JSON çıktı şeması
- Katalog dışı clip_id koruması
- Kategori tutarlılığı
- Boş ve geçersiz girdi
- Girdi uzunluğu kontrolü
- Prompt injection kontrolü
- Düşük güven skoru
- Geçersiz model yanıtı
- API hatası
- Timeout fallback
- Bekleme klibinin yanıt olarak seçilmemesi

Model hataları deterministik testlerde taklit
edilecektir.

### 7.2. Eval koşucusu

Tek komut ile Golden Eval veri seti çalıştırılacaktır.

Ölçülecek metrikler:

- Top-1 klip doğruluğu
- Kategori doğruluğu
- JSON sözleşmesine uygunluk
- Geçersiz clip_id oranı
- Ortalama gecikme
- p95 gecikme
- Güvenli fallback başarısı

### 7.3. Eval raporu

Test sonuçları `eval_report.md` dosyasına yazılacaktır.

Raporda gerçek ölçüm sonuçları, başarısız örnekler,
hata nedenleri ve kabul eşiklerinin karşılanıp
karşılanmadığı gösterilecektir.

API kullanılmadan yapılan testler canlı LLM başarısı
olarak sunulmayacaktır.

## 8. Teknik mimari

| Bileşen | Teknoloji |
|---|---|
| Programlama dili | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| LLM sağlayıcısı | Google Gemini API |
| LLM modeli | gemini-3.5-flash-lite |
| HTTP istemcisi | requests |
| Ortam değişkenleri | python-dotenv |
| Birim testleri | Pytest |
| Veri kataloğu | JSON |
| Medya formatı | MP4 |
| Sürüm kontrolü | Git ve GitHub |
| CI/CD | Ders reposundaki GitHub Actions |

## 9. API uç noktaları

| Metot | Adres | Açıklama |
|---|---|---|
| GET | / | Kullanıcı arayüzü |
| GET | /api/health | Sunucu durum kontrolü |
| GET | /api/clips | Klip kataloğu |
| POST | /api/ask | Soru analizi ve klip seçimi |

## 10. Teslim kuralları

Teslim yalnızca aşağıdaki öğrenci klasörü içerisinde
yapılacaktır:

`odev/261582099-catdecoder/`

Teslim kapsamında:

- SPEC.md
- README.md
- .env.example
- requirements.txt
- router.py
- app.py
- clips.json
- HTML, CSS ve JavaScript dosyaları
- 14 medya klibi
- Golden Eval veri seti
- Birim testleri
- Otomatik Eval koşucusu
- eval_report.md
- Medya kaynakları ve lisans bilgileri
- AI Ajan Beyanı
- 60–90 saniyelik demo video bağlantısı

Gerçek API anahtarı commit edilmeyecektir.

Öğrenci klasörü dışındaki dosyalar değiştirilmeyecektir.

## 11. Sürüm değişiklikleri

### Sürüm 1.0

- İlk proje kapsamı belirlendi.
- İlk klip kataloğu tanımlandı.
- JSON sözleşmesi ve kabul eşikleri oluşturuldu.
- OpenRouter ve Qwen entegrasyonu planlandı.

### Sürüm 1.1

- Google Gemini API entegrasyonuna geçildi.
- gemini-3.5-flash-lite modeli seçildi.
- chattering klibi katalogdan çıkarıldı.
- puffed_fur klibi katalogdan çıkarıldı.
- self_grooming klibi eklendi.
- yawning klibi eklendi.
- Flask API uç noktaları tanımlandı.
- Kullanıcı arayüzü ve medya kataloğu güncellendi.
- Yönlendirme motoru ile API sunum katmanının
  çıktı sözleşmeleri ayrıştırıldı.
- İlk kabul eşikleri değiştirilmeden korundu.
