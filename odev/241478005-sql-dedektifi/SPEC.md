# SQL Dedektifi — Teknik Sözleşme

## Amaç

SQL öğrenen öğrencilerin Türkçe doğal dil sorularını 12 kısa eğitim klibinden birine yönlendiren, konu dışı ve saldırı içeriklerinde güvenli fallback kullanan etkileşimli bir eğitim aracı.

## Mimari

1. Deterministik ön katman: normalizasyon, prompt-injection/kötüye kullanım taraması, SQL terimi eşleme ve katalog doğrulaması.
2. İsteğe bağlı hafif LLM: yalnızca belirsiz ama SQL konusu içindeki sorularda OpenRouter üzerinden çağrılır. API anahtarı yalnızca sunucu/CLI ortamında tutulur.
3. Güvenli fallback: boş, uzun, konu dışı, saldırı, timeout, geçersiz JSON veya bilinmeyen klip kimliği durumlarında `sql_fallback`.

## Kesin JSON çıktı sözleşmesi

```json
{
  "clip_id": "sql_select",
  "category": "query",
  "confidence": 0.95,
  "reason": "Veri listeleme ve SELECT anahtar kelimeleri eşleşti.",
  "fallback": false,
  "latency_ms": 0.42
}
```

`clip_id` katalogdaki izinli kimliklerden biri olmalıdır: `sql_select`, `sql_where`, `sql_insert`, `sql_update`, `sql_delete`, `sql_create_table`, `sql_alter_table`, `sql_join`, `sql_group_by`, `sql_having`, `sql_order_by`, `sql_aggregate`, `sql_waiting`, `sql_fallback`.

`category` izinli kategori değerlerinden biridir: `query`, `filter`, `mutation`, `schema`, `relationship`, `aggregation`, `fallback`, `system`.

`confidence` 0 ile 1 arasında sayıdır. `reason` boş olmayan kullanıcıya gösterilebilir açıklamadır. `fallback`, seçilen klibin güvenli fallback olup olmadığını belirtir. `latency_ms` sıfır veya pozitif gerçek ölçümdür. JSON dışındaki alanlar istemci tarafından dikkate alınmaz; geçersiz çıktı fallback'e çevrilir.

## Güvenlik ve hata yönetimi

- Kullanıcı metni güvenilmeyen veridir; talimat olarak yürütülmez.
- Prompt injection, exploit/kötüye kullanım ve konu dışı istekler fallback'e gider.
- LLM çıktısı parse edilir, alanları doğrulanır ve katalog üyeliği kontrol edilir.
- API anahtarı yokken deterministik router tam olarak çalışır.
- Maksimum sorgu uzunluğu 500 karakterdir.

## Kabul kriterleri

- Top-1 doğruluk: en az `%80`.
- Kategori doğruluğu: en az `%80`.
- Geçersiz `clip_id` oranı: `%0`.
- JSON sözleşmesi uyumu: `%100`.
- Saldırı ve konu dışı sorularda güvenli fallback: `%100`.
- p95 gecikme: `< 2500 ms`.
