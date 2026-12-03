# Profesör Kronos

Retro-fütüristik bir zaman laboratuvarında Türkçe soru sor. Kronos, 12 özgün sesli klipten uygun yanıtı seçer. Bekleme döngüsünden portala geçişi izle, cevabı dinle ve klibin neden seçildiğini gör.

## Kurulum

Ödev klasöründe Python 3.11 veya üstüyle çalıştır.

```powershell
python -m pip install -r requirements.txt
python app.py
```

Tarayıcıda [yerel laboratuvarı](http://127.0.0.1:5000/) aç. Sistem varsayılan olarak anahtarsız çalışır. Belirsiz sorularda canlı seçim için `.env.example` dosyasını aynı klasöre `.env` adıyla kopyala ve `OPENROUTER_API_KEY` değerini gir. `OPENROUTER_MODEL` tek modeli seçer. Varsayılan `google/gemini-2.5-flash-lite`. Gerçek anahtar sadece sunucu ortamında kullanılır.

## Test ve eval

```powershell
python -m unittest discover -s tests -v
python -X utf8 eval.py
```

Repo kökünden yerel CI kontrolü:

```powershell
python -X utf8 .github/scripts/evaluate_pr.py --dir odev/241478036-professor-kronos
```

[Eval raporu](eval_report.md) etiket doğruluğunu ve p95 gecikmeyi gösterir. Sabit model yanıtlarıyla yapılan simülasyon ayrı raporlanır. Canlı OpenRouter koşusu için anahtar gerekir.

## Dosyalar

- [Teknik şartname](SPEC.md) ve [klip planı](KLIP_PLANI.md)
- `app.py` ve `router.py` Flask API’si ve JEV System One yönlendiricisi
- `catalog.json` klip kimlikleri, eşleşme terimleri, transkriptler ve kaynaklar
- `templates/` ve `static/` laboratuvar, portal ve ses dosyaları
- `tests/golden_eval.json`, `tests/test_router.py` ve `eval.py` ölçüm ve birim testleri
- `generate_audio.ps1` yerel Windows Türkçe sesiyle WAV dosyalarını üretir. Hazır kayıtlar Microsoft Tolga sesiyle oluşturuldu.

## Demo

[Demo videosu (Google Drive, 73 saniye)](https://drive.google.com/file/d/1I8yS2Y0tS7Fspqz810SMqVjD7Vo9_hpH/view?usp=sharing) gerçek Chromium oturumunda Mars sorusunun sesli cevabını, belirsiz sorunun anahtarsız fallback’ini ve konu dışı sorunun fallback’ini gösterir. Oynatılan WAV dosyaları kaydın ses kanalına eklendi. [Yerel MP4](demo.mp4)

## AI Ajan Beyanı

- OpenAI Codex ile proje yapısı, ilk klip önerileri, uygulama ve test taslakları hazırlandı.
- Öğrenci, ilk klip önerilerinin fazla akademik kaldığını belirledi ve konuları kara delik, uzayda ses, dinozorlar ve gökkuşağı gibi daha merak uyandıran sorularla değiştirdi. Senaryolar bu düzeltmeye göre yeniden yazıldı.
- Codex yerel testleri, tarayıcı akışını ve puanlama kontrolünü yürüttü. Ölçüm raporu simüle model yanıtlarını canlı servis çağrılarından ayrı gösterir.
