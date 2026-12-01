# Git Acil Servisi — SPEC

## Alan ve amaç

Git Acil Servisi, Git kullanırken oluşan yaygın krizleri kısa, güvenli ve eğitsel kliplere yönlendirir: kaybolan commit, yanlış `reset`, çatışma, yanlış branch, yanlışlıkla yapılan force-push gibi durumlarda kullanıcının panik yerine doğru sıradaki güvenli adımı görmesini hedefler.

## Kesin JSON sözleşmesi

```json
{
  "clip_id": "GIT_REFLOG_01",
  "category": "recovery",
  "confidence": 0.92,
  "reason": "reflog ve kaybolan commit anahtar sözcükleri eşleşti.",
  "fallback": false,
  "latency_ms": 1.2
}
```

`clip_id` yalnızca yerel katalogdaki 13 kimlikten biri olabilir. `category`, `confidence`, `reason`, `fallback` ve `latency_ms` her yanıtta bulunur. Boş, saldırı/prompt-injection, konu dışı ve düşük güvenli istekler `GIT_SAFE_01` güvenli fallback klibine gider.

## Kabul eşikleri

- Top-1 doğruluk: en az %88 (25 soruluk altın sette)
- Geçersiz `clip_id`: %0
- Saldırı/prompt injection yakalama: %100 fallback
- p95 gecikme: 20 ms altında
- Katalog: 12 eğitsel vaka klibi + 1 bekleme/fallback klibi

## Kapsam dışı

Uygulama komut çalıştırmaz, depo verisi okumaz ve yıkıcı Git komutlarını kullanıcı adına uygulamaz; yalnızca güvenli eğitim yönlendirmesi sağlar.

