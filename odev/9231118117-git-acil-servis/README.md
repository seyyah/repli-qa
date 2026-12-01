# Git Acil Servisi

Git Acil Servisi; kaybolan commit, yanlış reset, merge conflict, yanlış branch ve force-push riski gibi Git krizlerini deterministik olarak kısa eğitsel klip kartına yönlendirir. Boş, konu dışı ve prompt-injection istekleri güvenli fallback'e alır; hiçbir Git komutunu kullanıcı adına çalıştırmaz.

## Kurulum ve çalıştırma

```bash
cd odev/9231118117-git-acil-servis
python eval.py
python -m http.server 8000
```

Ardından tarayıcıda `http://localhost:8000` adresini açın. Test için repo kökünden şu komutu çalıştırın:

```bash
python -m unittest discover -s odev/9231118117-git-acil-servis/tests -v
```

## Demo video

- 60–90 saniyelik demo video: [Git Acil Servisi demo](https://youtu.be/8qfz_GLt6UY)
- Demo akışı: `git reset --hard` sorusu → 550 ms bekleme döngüsü → `GIT_RESET_01` eğitim kartı → neden/g gecikme bilgisi → prompt-injection fallback örneği.

## Eval

`python eval.py`, 25 soruluk altın seti çalıştırır ve `eval_report.md` dosyasını üretir. Sistem yalnızca katalogdaki kimlikleri döndürür; böylece geçersiz `clip_id` oranı sıfır kalır.

## Sesli klipler

`generate_audio.py`, Edge TTS ile **14 gerçek MP3** üretir: 12 eğitsel klip, güvenli fallback ve bekleme döngüsü. Sesler `assets/audio/` altında clip_id ile eşleşir. Üretim için ağ erişimi gerekir ve `edge-tts` kullanılır.

## AI Ajan Beyanı

- Codex, proje dosya yapısını ve deterministik yönlendirici iskeletini oluşturmak için kullanıldı.
- Ajanın ilk planındaki Bash tabanlı görev günlüğünün bu Windows ortamında çalışmadığını ben fark ettim; teslim testleri Python `unittest` ile doğrudan yürütüldü.
- Prompt injection içeren metin normal Git anahtar sözcüğü taşısa bile fallback'e gitmelidir; bu kuralı test edip doğruladım.
- Gerçek API anahtarı veya `.env` dosyası eklenmedi; yalnızca boş `.env.example` şablonu bırakıldı.
- Edge TTS ile üretilen gerçek ses varlıklarını, bekleme/oynatma kontrollerini ve ses dosyası doğrulamasını ekledim.
