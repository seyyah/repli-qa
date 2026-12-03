# Mozart'a Sor

Ruh hâline göre klasik müzik icralarından kısa alıntılar öneren Türkçe keşif uygulaması. Besteci, icracı, kaynak/lisans, öneri nedeni ve sözsüz kayıt için dinleme notu oynatıcıda görünür. 12 eserin her biri 45 saniyelik alıntı olarak çalar.

## Çalıştırma

Node.js 18+ yeterlidir; ek paket kurulumu gerekmez. Proje klasöründe:

```bash
npm start
```

Tarayıcıda `http://127.0.0.1:4173` adresini aç. Kayıtlar Wikimedia Commons'tan geldiği için internet bağlantısı gerekir. Yerel kural katmanı ve tüm testler API anahtarı olmadan çalışır.

İsteğe bağlı OpenRouter kullanımı için `.env.example` dosyasını `.env` olarak kopyala ve yerel düzenleyicide kendi anahtarını gir. `.env` dosyasını Git'e ekleme. Anahtar sadece yerel Node sunucusunda tutulur; tarayıcıya gönderilmez. OpenRouter `chat/completions` çağrısı yalnızca önce güvenlik ve konu filtresinden geçen sorular için yapılır; model yanıtı klip kataloğuna göre doğrulanır. API kapalıysa deterministik kural sonucu kullanılır. [OpenRouter API başvurusu](https://openrouter.ai/docs/api/api-reference/chat/send-chat-completion-request).

## Doğrulama

```bash
npm test
npm run eval
```

`npm run eval`, 25 senaryoyu çalıştırıp `eval_report.md` dosyasını ölçülen sonuçlarla yeniler. Senaryolar normal, belirsiz, saldırı/kapsam dışı ve tekrarlı girdileri kapsar.

## Demo

- Demo video: [Mozarta Sor tanıtım videosu](https://youtu.be/fQqCkfijkso)

## Kayıt ve lisans bilgisi

Kayıt bağlantıları Wikimedia Commons dosya sayfalarına gider. CC BY-SA kayıtları oynatıcıda besteci/icracı ve lisans atfıyla gösterilir; yeniden dağıtım bu lisans koşullarına uymalıdır. Örnek doğrulanmış sayfalar: [Vivaldi Bahar, Allegro](https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_1_Spring_mvt_1_Allegro_-_John_Harrison_violin.oga), [Vivaldi Yaz, Presto](https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga), [Chopin Noktürn Op. 9 No. 2](https://commons.wikimedia.org/wiki/File:Frederic_Chopin_-_Nocturne_Eb_major_Opus_9,_number_2.ogg).

Bekleme sesi, bu klasörde üretilen özgün ve altı saniyelik kısa bir WAV döngüsüdür; önerilen eser kayıtlarından ayrı tutulur. Kaynak: `src/create-wait-loop.mjs`.

## AI Ajan Beyanı

- Codex'i teslim ölçütlerini incelemek, SPEC taslağı, istemci/sunucu kodu, eval senaryoları ve README hazırlamak için kullandım.
- Ajanın ilk oynatıcı uygulamasında `preload="none"` iken `canplay` olayını beklediğini ve ses yüklemesini başlatmadığını yakaladım; `play()` çağrısını kaynak atamasının hemen arkasına aldım ve yerel tarayıcıda ses zamanının ilerlediğini doğruladım.
- İlk teslim kopyasında kural yönlendiricisi ve test altyapısı yoktu; `SPEC.md`, 25 girdilik altın set, şema kontrolleri ve rapor koşucusunu ekledim.
- Kaynak kayıtları için gerçek performans, icracı ve lisans bilgilerini Commons dosya sayfalarıyla karşılaştırıp uygulamadaki atıfları düzenledim.


