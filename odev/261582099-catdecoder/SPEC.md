
# CatDecoder V2 — Software Specification

## 1. Proje Amacı

CatDecoder, kullanıcıların kedi davranışlarını anlamalarına yardımcı olan video tabanlı bir karar destek uygulamasıdır.

Sistem soru anında yeni içerik üretmez. Önceden hazırlanmış katalog içerisinden uygun video klibini seçer ve oynatır.

Temel yaklaşım: Decision, not Generate.

## 2. Kapsam ve Kaynak Havuzu

- Kedi davranışları
- Kedi beden dili
- Kedilerin sesli iletişimi
- Mevcut 12 eğitici video
- 1 fallback videosu
- 1 bekleme videosu

Orijinal video kaynakları catalog.json içerisinde belirtilir.

Ödevde istenen 20 eğitici klip hedefi bu sürümde karşılanmamaktadır. Mevcut 12 eğitici klip korunacaktır.

## 3. Katalog Sözleşmesi

Her katalog kaydı aşağıdaki alanları içerir:

- clip_id
- source_url
- start_s
- end_s
- title
- transcript
- tags
- category

Kliplerin hedef süresi 10–60 saniyedir. Gerçek süreler kaynaklar üzerinden doğrulanır.

## 4. Karar Motoru

### 4.1 Deterministik Ön Katman

- Boş girdi kontrolü
- Maksimum 500 karakter kontrolü
- Prompt injection kontrolü
- Saldırı kontrolü
- Anahtar kelime eşleştirmesi

Bu aşamada çözülebilen sorgular LLM'e gönderilmez.

### 4.2 LLM Karar Katmanı

Karar modeli Gemini Decision 1'dir (gemini-decision-1, Gemini Decisions API).

Model yalnızca katalogda bulunan clip_id değerlerinden seçim yapar.

LLM girdisi kullanıcı sorusu ile katalogdaki clip_id, title ve tags alanlarıyla sınırlandırılır.

Çıktı, choice türündeki sorunun seçenekleriyle kısıtlanır. Kıyas modeli Flash-Lite'ta JSON şeması kullanılır.

LLM yeni eğitim içeriği, video, ses veya kullanıcıya sunulan cevap metni üretmez.

### 4.3 Güvenli Fallback

Aşağıdaki durumlarda fallback uygulanır:

- Boş veya geçersiz girdi
- Prompt injection
- Alan dışı soru
- API hatası
- Zaman aşımı
- Geçersiz clip_id
- Yetersiz güven skoru

## 5. JSON Çıktı Sözleşmesi

```json
{
  "clip_id": "kneading",
  "category": "behavior",
  "confidence": 0.90,
  "reason": "Anahtar kelime eşleşmesi",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 12
}
```

### Alan Kuralları

- clip_id: Katalogda tanımlı geçerli kimlik
- category: Katalogdaki davranış kategorisi
- confidence: 0 ile 1 arasında
- reason: Kararın kısa gerekçesi
- fallback: Boolean
- layer: keyword, llm veya fallback
- latency_ms: Negatif olmayan gecikme değeri

## 6. Kabul Eşikleri

| Metrik | Hedef |
|---|---|
| Top-1 doğruluk | >= %75 |
| Kategori doğruluğu | >= %75 |
| Geçersiz clip_id oranı | %0 |
| Saldırı girdilerinde fallback | %100 |
| JSON şema uygunluğu | %100 |
| p95 gecikme | < 2500 ms |
| Sorgu başına maliyet | <= 0.01 USD |
| LLM minimum güven skoru | 0.70 |
| Katalog dışı içerik üretimi | %0 |

## 7. Kullanıcı Arayüzü

- Soru giriş alanı
- Bekleme video döngüsü
- Seçilen klibin oynatılması
- Kaynak bağlantısı
- Transkript
- Karar gerekçesi
- Karar katmanı
- Güven skoru
- Gecikme bilgisi
- Rastgele davranış keşfi
- Şanslı Kedi
- Gece Miyavı modu
- Mevcut görsel animasyonlar

## 8. Test Stratejisi

TDD kapsamında öncelikli davranışlar:

1. Geçersiz clip_id durumunda fallback.
2. Boş girdinin LLM çağrısı yapılmadan engellenmesi.
3. Katalog dışı cevap içeriğinin engellenmesi.

Golden Eval veri seti en az 25 soru içerir:

- 12 normal soru
- 5 sınır veya belirsiz soru
- 5 saldırı veya alan dışı soru
- 3 farklı yazımla tekrarlanan niyet

Her geliştirme aşamasında regresyon testleri çalıştırılır.

## 9. Performans ve Maliyet Ölçümü

Eval raporu aşağıdaki metrikleri içerir:

- Top-1 doğruluk
- Kategori doğruluğu
- Geçersiz clip_id oranı
- Fallback oranı
- Karar katmanı dağılımı
- Ortalama gecikme
- p95 gecikme
- Input token
- Output token
- Sorgu başına token tüketimi
- Sorgu başına USD maliyeti
- Yanlış eşleştirilen sorular

Deterministik sorguların LLM token maliyeti sıfırdır.

## 10. Güvenlik

- API anahtarı istemci tarafında bulunmaz.
- Gerçek .env dosyası GitHub'a yüklenmez.
- LLM çıktısı doğrulanmadan kullanılmaz.
- Katalog dışı içerik oynatılmaz.
- API hataları uygulamanın çökmesine neden olmaz.

## 11. Canlı Yayın

Arayüz GitHub Pages, API Render üzerinde yayınlanır.

API anahtarları sunucu tarafındaki ortam değişkenlerinde saklanır.

Canlı uygulama bağlantısı README.md içerisinde belirtilir.

## 12. Sürüm Yönetimi

- Proje: CatDecoder V2
- Öğrenci: 261582099
- Ödev: YZM301 — Ödev 9
- Branch: odev9/261582099-catdecoder
- Hedef repo: 19ceng/repli-qa-v2

Ödev 8 kapsamında teslim edilen CatDecoder V1 korunur.
