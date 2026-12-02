# Git Acil Servisi

**emin han çağlar · 241478053 · Bireysel · YZM301, Yol B**

Yazılım Mühendisliği Gerçekleme ve Test · Dr. Nurettin ŞENYER.
Teslim zamanı 4 Aralık 2026, 23.59 (TSİ).

Git'e yeni başlayan öğrenciler, karşılaştıkları sorunu Türkçe yazıp kısa bir terminal dersi izleyebilir. Yol B için 12 özgün ders videosu, bir güvenli yardım klibi ve bir bekleme döngüsü üretildi. Sesli derslerde Türkçe altyazı ve transkript bulunur.

## Kurulum ve çalıştırma

Repoyu klonladıktan sonra kök dizinden Python 3.11 veya üstüyle çalıştırın. Son komuttan sonra tarayıcıda [http://127.0.0.1:8765](http://127.0.0.1:8765) adresini açın.

```bash
cd odev/241478053-git-rescue
python -m pip install -r requirements.txt
python app.py
```

Port kullanımda ise `python app.py --port 8766` komutuyla başlatıp [http://127.0.0.1:8766](http://127.0.0.1:8766) adresini açabilirsiniz. Anahtarsız kullanımda belirgin Git sorunları yerel kurallarla yanıtlanır. Yerel katmanın ayırt edemediği sorular güvenli yardım klibini açar.

- Yanlış branch'e commit attım, ne yapmalıyım?
- Git push rejected hatası alıyorum.
- Commit mesajımı yanlış yazdım.
- Silinen commitimi nasıl geri getiririm?

## Mimari ve katalog

Python, FastAPI, HTTPX ve JSON Schema yönlendirme API'sini oluşturur. Vanilla JavaScript tek video oynatıcıyı, bekleme döngüsünü ve sonuç panelini yönetir. Tarayıcıda seçim gerekçesi, kategori, güven, ms cinsinden gerçek router süresi, kaynak ve transkript gösterilir. Git komutları terminal örneği olarak sunulur ve uygulama tarafından çalıştırılmaz.

```mermaid
flowchart TD
    Q["Türkçe soru"] --> R["Yerel güvenlik ve anahtar kelime kuralları"]
    R -->|Belirgin eşleşme| P["Yerel klip ve transkript"]
    R -->|Git bağlamı, seçim belirsiz| L["OpenRouter"]
    L -->|Geçerli katalog seçimi| P
    R -->|Engelli, çatışan veya kapsam dışı| F["Güvenli yardım klibi"]
    L -->|Hata, düşük güven veya yapılandırılmamış| F
```

[Katalog](clips.json) medya, poster ve WebVTT yollarını, açıklamayı, yerel anahtar sözcükleri, süreyi ve transkripti tutar. Bekleme videosu seçim şemasından hariç tutulur. Eğitimdeki komutlar örnektir. Kendi çalışma ağacınızda doğru dalı, dosyayı ve commit'i doğrulayın. Tüm sözleşme ve eşikler [SPEC.md](SPEC.md) dosyasındadır.

## OpenRouter

[.env.example](.env.example) yapılandırma alanlarını gösterir. Uygulama süreç ortamını okur. Anahtarı terminal oturumunda veya çalıştırma ortamının gizli değişkenlerinde tanımlayın. İsteğe bağlı yerel bir `.env` dosyasını kendi ortam aracınızla yükleyebilirsiniz. `OPENROUTER_MODEL` canlı uygulama ve tek model Eval için, `OPENROUTER_MODEL_A` ve `OPENROUTER_MODEL_B` karşılaştırma için kullanılır. `LLM_TIMEOUT_MS` varsayılanı 2000 ms, üst sınırı 2200 ms'dir.

Örnek modeller canlı katalogda incelenen `qwen/qwen3.8-flash` ve `google/gemini-2.5-flash-lite` kimlikleridir. Güncel kimlikleri [OpenRouter Models API](https://openrouter.ai/api/v1/models) üzerinden kontrol edebilirsiniz. Model etkinse ön katmanın ayırt edemediği Git sorusu sağlayıcıya iletilir. Parola, anahtar ve özel repo içeriği paylaşmayın. OpenRouter erişimi ve kotası model hesabınıza bağlıdır.

## Test ve Eval

Aşağıdaki komutları teslim klasöründen çalıştırın.

```bash
python -m pytest -v
python eval.py
python eval.py --live
python eval.py --compare
```

Varsayılan Eval internet ve anahtara ihtiyaç duymadan [eval_report.md](eval_report.md) üretir. Canlı kip `eval_live_report.md`, karşılaştırma kipi `eval_compare_report.md` üretir. İki model aynı 40 soru ve ön katmanla çalışır. Rapor, modele ulaşan ortak alt kümeyi ve sağlayıcı döndürdüğünde token/maliyeti de gösterir. Canlı anahtar bulunmadığı için canlı sonuçlar ölçülmedi. Pytest model başarısı, bozuk çıktı, timeout, ağ, rate limit ve farklı iki yanıtın karşılaştırma metriklerini değiştirmesini test eder.

Chrome doğrulaması için isteğe bağlı olarak `python -m pip install playwright` kurun ve sunucu çalışırken `python scripts/browser_smoke.py` komutunu çalıştırın. Klipleri yeniden üretmek için `python -m pip install pillow imageio-ffmpeg edge-tts` ve `python scripts/generate_clips.py --speech` kullanın. Ses üretimi Microsoft Türkçe TTS bağlantısı gerektirir. Teslim edilen klipler yerel dosyalar olarak oynar. Masaüstünde veya telefonda tarayıcı sesli otomatik oynatmayı engellerse yerleşik oynat düğmesini kullanın.

Kök dizinden dersin değerlendirmesini çalıştırın.

```bash
python3 .github/scripts/evaluate_pr.py --dir odev/241478053-git-rescue
```

Windows'ta puanlayıcı çıktı kodlaması hata verirse `python3 -X utf8 .github/scripts/evaluate_pr.py --dir odev/241478053-git-rescue` komutunu kullanın.

Pytest 92/92 geçti. Chrome masaüstü/mobil kontrolü, oynatma geçişi, eski isteğin iptali ve 14 klibin yüklenmesini doğruladı. Çevrimdışı Golden Eval 40 vaka üzerinde %97,5 Top-1 ve %97,5 kategori doğruluğu ölçtü. Şema, güvenli fallback ve tekrar eşikleri geçti. Başarısız vaka, ölçülen gecikmeler ve çalışma ortamı rapordadır. Katalog 12 ders konusuyla sınırlıdır. Güven değeri router veya modelin karar puanıdır. Golden Eval'deki sonuçlar bu soru setine aittir.

## Demo

[Herkese açık 82 saniyelik demo (MP4)](https://raw.githubusercontent.com/eminhancaglar01/repli-qa/6d634ffc9681f6034b108696805997537c559927/odev/241478053-git-rescue/docs/demo.mp4) · [Demo senaryosu](docs/demo_script.md).

## AI Ajan Beyanı

- Codex repo sözleşmesini incelemek, şartnameyi taslaklamak ve Python ile JavaScript uygulamasını geliştirmek için kullanıldı.
- Codex testleri, Eval koşucusunu ve hata analizini hazırladı. Yerel testleri ve tarayıcı smoke kontrolünü çalıştırdı.
- Codex özgün klip metinlerini, terminal görsellerini ve demo akışını hazırladı. Türkçe sesler Microsoft TTS ile sentezlendi.
- **Öğrencinin bulduğu çalıştırma sorunu** · Öğrenci, `python app.py` komutunun 8000 portu doluyken Windows'ta `WinError 10048` ile kapandığını fark edip hata çıktısını paylaştı. Codex varsayılan portu 8765'e taşıdı ve `--port` seçeneğini ekledi. Codex iki başlatma biçiminde de HTTP 200 yanıtını ve `git status` sorusunun doğru klibi seçtiğini doğruladı. Ardından 92 test geçti.
