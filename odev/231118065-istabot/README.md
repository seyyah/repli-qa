# İstaBot — Yazılım Testi Koçu

İstaBot, Türkçe yazılım testi sorularını Recep Abiye Sor arşivindeki kısa tepki klipleriyle eşleştirir. Seçilen klibin yanında bir test girdisi, beklenen sonuç ve denenecek bir sonraki adım gösterir. Konu kapsamı ve JSON sözleşmesi [SPEC.md](SPEC.md) dosyasındadır.

## Kurulum

Node.js 22+ ve çalışan [Ollama](https://ollama.com/download) gerekir. Repo klonlandıktan sonra `odev/231118065-istabot/` dizininde çalıştır:

```sh
npm ci
ollama pull qwen2.5:0.5b
npm start
```

Tarayıcıdan [İstaBot'u aç](http://127.0.0.1:3018). Örnek sorulardan birini seçebilir ya da kendi sorunu yazabilirsin. Ses tercihini soru göndermeden önce seç. Qwen yerel işlemcide çalışır. Ollama hazır değilse açık eşleşmeler çalışır, model gerektiren vakalarda uygulama güvenli klibe döner. İsteğe bağlı ayarlar `.env.example` içindedir.

## Test ve demo

- `npm test` çevrimdışı birim testlerini çalıştırır.
- `npm run eval` yerel model ile 25 soruyu çalıştırır ve [eval_report.md](eval_report.md) dosyasını günceller.
- [Demo videosu](demo/istabot-demo.mp4)

Klipler ve transkriptler öğretim reposundaki [Akademi Lab arşivinden](../../examples/akademi-lab/) gelir. Yönlendirme kuralları ve test önerileri İstaBot için hazırlanmıştır.

## AI Ajan Beyanı

- Codex, ödev metninden uygulama kapsamını çıkarmak ve JSON sözleşmesini taslaklamak için kullanıldı.
- Codex, yönlendiriciyi ve arayüzü geliştirirken birim testlerinin, altın setin ve eval koşucusunun hazırlanmasına yardım etti.
- Demo, Codex yardımıyla çalışan uygulama üzerinde kaydedildi. Rapordaki metrikler yerel model koşusundan alındı.
- eskiden çalışan bir özelliği tekrar doğrulamayı sorunca bot açıklama istiyordu. regresyon kuralını genişlettim ve aynı soruda hg02 klibinin seçildiğini test etti
