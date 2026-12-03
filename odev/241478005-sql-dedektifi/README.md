# SQL Dedektifi

SQL öğrenen öğrencilerin Türkçe sorularını analiz edip uygun kısa eğitim ses klibine yönlendiren etkileşimli soruşturma merkezi. Arayüz chatbot yerine koyu terminal/dedektif temalı bir klip oynatıcı olarak tasarlanmıştır.

## Kurulum ve çalıştırma

```powershell
cd odev/241478005-sql-dedektifi
C:/Users/Belinay/AppData/Local/Programs/Python/Python313/python.exe media/generate_media.py
C:/Users/Belinay/AppData/Local/Programs/Python/Python313/python.exe eval.py
```

Arayüzü `index.html` dosyasını tarayıcıda açarak kullanabilirsiniz. CLI örneği:

```powershell
C:/Users/Belinay/AppData/Local/Programs/Python/Python313/python.exe src/router.py "Notları azalan sırala"
```

## Mimari ve güvenlik

`src/router.py` önce deterministik normalizasyon, konu kapsamı, prompt-injection/kötüye kullanım ve anahtar kelime kontrollerini uygular. Belirsiz fakat SQL kapsamındaki sorular için `OPENROUTER_API_KEY` varsa OpenRouter çağrısı yapılır; yanıt katalog ve JSON sözleşmesiyle doğrulanır. Her hata güvenli `sql_fallback` klibine gider. API anahtarı frontend'e gönderilmez.

## Klip kataloğu

12 SQL klibi: SELECT, WHERE, INSERT INTO, UPDATE, DELETE, CREATE TABLE, ALTER TABLE, JOIN, GROUP BY, HAVING, ORDER BY ve COUNT/SUM/AVG. Ayrıca `sql_waiting` ve `sql_fallback` sistem klipleri vardır. `media/generate_media.py`, dış bağımlılık olmadan geçerli kısa WAV klipleri üretir.

## Test ve eval

```powershell
C:/Users/Belinay/AppData/Local/Programs/Python/Python313/python.exe -m unittest discover -s tests -v
C:/Users/Belinay/AppData/Local/Programs/Python/Python313/python.exe eval.py
```

Golden sette 27 Türkçe soru bulunur: normal, sınır, adversarial ve tekrar türleri. Son ölçümler [eval_report.md](eval_report.md) dosyasına yazılır.

## Demo

Gerçek demo videosu: [SQL Dedektifi Demo](https://youtu.be/vATYxEOBVCU)

Videoda normal SQL sorusu, bekleme ve yanıt klibi geçişi, belirsiz soru, prompt-injection fallback'i ve yerel test sonuçları gösterilir.

## Ortam değişkenleri ve sınırlılıklar

`.env.example` içindeki `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` ve `OPENROUTER_TIMEOUT_SECONDS` değişkenleri kullanılabilir. API anahtarı bulunmadığı için canlı LLM çağrısı test edilmemiştir; deterministik katman anahtarsız çalışır. İki farklı modelle karşılaştırmalı eval de gerçekleştirilmemiştir.

## Teslim kapsamı

Teslim edilecek tek klasör `odev/241478005-sql-dedektifi/` klasörüdür. Eğitim amaçlı 14 WAV klibi korunmuştur. Demo üretimi sırasında oluşan MP4 dosyası, geçici video kareleri ve video yardımcı dosyaları teslim kapsamına alınmamıştır. `.env`, API anahtarları, sanal ortamlar, `__pycache__` ve geçici dosyalar teslim edilmez.

## AI Ajan Beyanı

- Codex'i proje mimarisi, kodlama, ses klibi üretimi ve otomatik testlerin hazırlanmasında kullandım.
- Manuel tarayıcı kontrolünde klip oynatma mekanizmasının çalışmadığını fark ettim ve Codex yardımıyla düzelttim.
- Birim testlerini, Golden Eval değerlendirmesini ve otomatik puanlama scriptini VS Code terminalinde kendim çalıştırarak sonuçları kontrol ettim.
- Demo videosunu uygulamayı kendim kullanarak kaydettim.
