# Ritim Atölyesi · kabul sözleşmesi
Amaç, ritim ve ölçü sorularına kısa bir işitsel deneyle yanıt vermektir. Öğrenci duyduğu vuruşu ekrandaki sayım ve açıklamayla karşılaştırır.

POST /route isteği tek bir question metni taşır (en çok 500 karakter). Başarılı HTTP yanıtının JSON gövdesi tam olarak aşağıdaki beş alanı içerir.

```json
{"clip_id":"ucle","category":"bolme","confidence":0.95,"reason":"Üçleme ile tek bir eşleşme bulundu.","fallback":false}
```

- clip_id, catalog.json içindeki benzersiz kimliklerden biridir.
- category ilgili klibin kategorisidir (olcu, bolme, vurgu, tempo veya destek).
- confidence sonlu bir sayı, kapalı aralığı [0,1]. Kural güveni sabit bir seçim puanıdır.
- reason kullanıcıya gösterilecek 1–200 karakterlik metindir.
- fallback yalnızca güvenli yardım klibinde true olur. Bu durumda kimlik yardim, kategori destek ve güven 0 olur.

Önceden belirlenen kabul eşikleri: çevrimdışı altın sette Top-1 ve kategori doğruluğu ≥ %80, geçersiz kimlik %0, yönlendirme p95 < 2500 ms. Boş giriş, tanınan talimat saldırısı, eşit adaylar, geçersiz model çıktısı ve zaman aşımı yardım klibine döner. Ölçüm ses çalma süresini dışarıda bırakır.
