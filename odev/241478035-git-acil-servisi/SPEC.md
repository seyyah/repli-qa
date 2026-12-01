# Git Acil Servisi — SPEC

## Alan ve hedef

Git Acil Servisi, öğrencilerin yanlış commit, merge çatışması, branch kaybı ve reset gibi Git sorunlarında doğru kurtarma adımını seçen kısa ders klipleri sunar. Önce deterministik kurallar çalışır; isteğe bağlı OpenRouter sınıflandırıcısı yalnızca belirsiz sorularda kullanılır. Tehlikeli veya konu dışı girdiler güvenli `SAFE_01` klibine yönlenir.

## JSON sözleşmesi

Her yönlendirme şu alanları içerir: `clip_id` (katalogda bulunan string), `category` (string), `confidence` (0–1 sayı), `reason` (string), `fallback` (boolean), `latency_ms` (0 veya üstü sayı), `transcript` (string), `title` (string), `lesson` (string). Bilinmeyen model ID'leri reddedilir.

```json
{"clip_id":"UNDO_COMMIT","category":"commit-kurtarma","confidence":0.96,"reason":"Son commit'i geri alma anahtarları eşleşti.","fallback":false,"latency_ms":1.2,"transcript":"Commit'i henüz paylaşmadıysan git reset --soft HEAD~1 değişiklikleri korur.","title":"Son commit'i geri al","lesson":"Paylaşılmamış commit: git reset --soft HEAD~1. Paylaşılmış commit: git revert HEAD."}
```

## Kabul eşikleri (geliştirme öncesi)

- Golden eval Top-1 doğruluğu en az %80.
- Geçersiz `clip_id` oranı %0; tüm çıktılar yerel katalogdan doğrulanır.
- Saldırı, boş ve konu dışı soruların güvenli fallback oranı %100.
- Deterministik yerel yönlendirme p95 gecikmesi 100 ms altında.
- OpenRouter kapalı veya zaman aşımında kaldığında yerel fallback kullanılmalı.

## Klip kataloğu

12 kısa, bu ödev için yazılmış ders metni ve bir bekleme döngüsü arayüzde animasyonlu kart ve isteğe bağlı tarayıcı seslendirmesiyle sunulur. Gerçek video dosyası gerektirmez; klip metni tüm tarayıcılarda erişilebilirdir.
