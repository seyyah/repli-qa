# Git Acil Servisi

Bir Git aksiliğinde sorunu yaz; deterministik JEV System One yönlendiricisi uygun kısa ders klibini seçsin. Arayüz bekleme animasyonu, transkript, seçim gerekçesi, gecikme ölçümü ve tarayıcıda Türkçe seslendirme sunar. Kural motoru yerelde çalışır; istersen belirsiz sorular için OpenRouter/Qwen kullanabilirsin.

## Gereksinimler ve çalıştırma

Python 3.10+ gerekir; ek paket yoktur.

```bash
cd odev/241478035-git-acil-servisi
python src/server.py
```

Tarayıcıda `http://localhost:8000` adresini aç. Golden değerlendirme ve birim testleri:

```bash
python eval.py
python -m unittest discover -s tests -v
```

Eval raporu `eval_report.md` dosyasına yazılır. İsteğe bağlı model için `.env.example` içindeki değişkenleri ortamına aktar; gerçek anahtarı repoya ekleme. Sunucu API anahtarı olmadan tamamen yerel çalışır.

## Demo

75 saniyelik demo video dosyası: [`demo.mp4`](demo.mp4)

Video akışı: (0–10 sn) Git Acil Servisi ve bekleme döngüsü; (10–25 sn) “Son commit'i geri almak istiyorum” sorusunun gönderimi, bekleme animasyonu ve `UNDO_COMMIT` seçimi; (25–40 sn) gerekçe, gecikme, komut kopyalama ve katalog; (40–55 sn) `git push --force` sorusunda `RESET_SAFETY` güvenlik klibi; (55–70 sn) prompt injection örneğinde `SAFE_01` güvenli fallback; (70–75 sn) eval ve CI ön-değerlendirme ölçümleri.

## AI Ajan Beyanı

- Bu teslimde Codex ve Antigravity'yi gereksinimleri ayrıştırma, yönlendirici, arayüz, eval seti ve testleri oluşturup doğrulama için kullandım.
- Ajanın ilk yönlendirme yaklaşımında `git push --force` için ayrı bir güvenlik yanıtı yoktu; yıkıcı komutları `RESET_SAFETY` klibine alan deterministik kural ekledim.
- Model yanıtının katalog dışı bir klip ID'si döndürebileceğini fark edip model çıktısına kesin katalog doğrulaması ve zaman aşımı fallback'i ekledim.
- Türkçe `İ`/`I` normalizasyonunun `casefold()` sonrası birleşik nokta (`\u0307`) üretmesi ve kesme işaretli `"Branch'imi sildim"` ile katalog kartı başlıklarının `SAFE_01`'e düşmesi hatalarını yakalayıp normalizasyonu ve anahtar kelimeleri düzelttim.
- `SPEC.md` sözleşmesindeki eksik `lesson` alanını, arayüzdeki klip sayısı sayacını (`12` yerine `13` göstermesini) ve sunucuda geçersiz JSON / noktalı dosya erişimi kontrollerini düzelttim. Demo videosu teslim öncesi öğrenci tarafından kaydedilmelidir.
