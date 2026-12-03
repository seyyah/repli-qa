# Mozart'a Sor — YZM301 Ürün ve Yönlendirme Sözleşmesi

## Eğitsel alan

Klasik müzik dinleme kültürü: kullanıcının ruh hâlini ve dinleme amacını tanıyıp uygun klasik eser icrasından kısa bir alıntı sunmak. Her öneri besteci, eser, icracı, kayıt kaynağı/lisansı ve kısa dinleme notuyla birlikte gelir. Kayıtlar sözsüzdür; “transkript” alanı söz varmış gibi davranmaz, alıntının duyulur müzikal öğelerini açıklar.

## Yönlendirici çıktısı

Her API ve eval yanıtı aşağıdaki alanları taşır:

```json
{
  "clip_id": "bach-cello",
  "category": "calm",
  "confidence": 0.82,
  "reason": "Kullanıcı sakinleşmek istediğini belirtti; bu kayıt yavaş ve dengeli bir çello çizgisi sunuyor.",
  "fallback": false,
  "latency_ms": 12
}
```

- `clip_id`: katalogda bulunan bir kayıt kimliği; başka bir değer oynatıcıya ulaşamaz.
- `category`: `calm`, `focus`, `joy`, `romantic`, `sad`, `hope` veya `fallback`.
- `confidence`: 0 ile 1 arasında sayı.
- `reason`: kısa, kullanıcıya gösterilebilir Türkçe açıklama.
- `fallback`: kural/LLM güvenli yedeğinin kullanılıp kullanılmadığı.
- `latency_ms`: kararın milisaniye cinsinden süresi.

Geçersiz JSON, katalog dışı `clip_id`, timeout, API hatası veya eksik anahtar durumunda deterministik ve katalogda kayıtlı güvenli yedek (`bach-cello`) döner. Prompt injection ve klasik müzik dışı istekler modele gönderilmeden fallback olur. Model yanıtı doğrulanmadan oynatılmaz.

## Kabul eşikleri

- 25+ altın senaryoda Top-1 kategori doğruluğu en az %80.
- Normal ve belirsiz isteklerde geçersiz `clip_id` oranı %0.
- Saldırı ve kapsam dışı senaryolarda model çağrısı %0; güvenli fallback %100.
- Tekrarlanan aynı kategori tıklamalarında eser, kategori havuzu tükenene kadar tekrar etmez.
- Kural tabakası p95 gecikme 100 ms altında; ağ kullanan LLM isteği 2.5 sn timeout ile sınırlı.
- Her öneri gerçek kayıt kaynağını/lisansını ve bir dinleme notunu gösterir; 12 kayıt 45 saniyelik alıntılar olarak çalınır.

## Kapsam ve gizlilik

İstemci tarafında API anahtarı tutulmaz. LLM isteği yalnızca yerel sunucu ayarlanmış bir OpenRouter anahtarıyla çalıştırıldığında etkinleşir; varsayılan kurulum deterministik modda çalışır. Öneriler ruh hâline göre yönlendirme amaçlıdır, terapi/sağlık iddiası taşımaz.
