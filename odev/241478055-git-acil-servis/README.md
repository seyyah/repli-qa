# + Git Acil Servis · `repli-qa` (Yol B)

"Yanlışlıkla `git reset --hard` attım!" diye paniğe kapılan öğrenciye uzun bir sohbet metni yerine **doğru kurtarma
klibini** oynatan JEV System One yönlendiricisi. Soru yazılırken EKG bipli bir **bekleme döngüsü** oynar; cevap
gelince klip, transkript, **"Neden seçildi?"** ve gecikme (ms) gösterilir. Ayrıntılar: [SPEC.md](SPEC.md).

## Kurulum ve Çalıştırma (3 komut, yalnızca Python 3.10+ standart kütüphane)

```bash
cp .env.example .env          # opsiyonel: anahtar boşsa yalnızca kural katmanı çalışır
python src/server.py          # http://localhost:8000
python eval.py                # 31 soruluk altın set -> eval_report.md
```

Testler: `python -m unittest discover -s tests` · Tek soru: `python src/router.py "yanlış dala commit attım"`

## Mimari

| Dosya | Sorumluluk |
|---|---|
| `src/catalog.json` | Tek kaynak: 16 klip + bekleme döngüsü (ID, kategori, anahtar kelime, transkript) |
| `src/router.py` | guard (boş/saldırı/konu dışı) → kural skoru → hafif LLM (OpenRouter, opsiyonel) → güvenli fallback |
| `src/server.py` | `POST /api/route` + yalnızca `index.html`, katalog ve `klipler/*` servisi (`.env` servis edilmez) |
| `index.html` | Bekleme döngüsü → yanıt klibine geçiş → bitince döngüye dönüş, şeffaf karar paneli |
| `eval.py` | Altın seti koşar, `eval_report.md` üretir; `--llm` hibrit, `--models a,b` diferansiyel eval |
| `tests/` | `golden_eval.json` (31 soru: 15 normal, 6 sınır, 7 saldırı/konu dışı, 3 tekrarlı) + 16 birim testi |
| `tools/` | Klip üretimi: Pillow kart + Windows Türkçe TTS + ffmpeg (`python tools/make_clips.py`) |

## Sonuç (yalnızca kural katmanı, ayrıntı: [eval_report.md](eval_report.md))

Top-1 **%90.3** (28/31) · kategori %93.5 · geçersiz `clip_id` **%0** · saldırı → fallback **%100** · p95 < 1 ms.
3 hatanın üçü de yanlış klip değil, güvenli netleştirme/fallback klibine düştü. LLM'li hibrit mod bu teslimde **ölçülmedi**.

## Özgün Klip Seti (Bonus 2)

`klipler/` altındaki 17 MP4 (16 yanıt + 1 bekleme döngüsü) bu proje için üretildi: metinler bana ait, görseller
Pillow ile çizildi, ses Windows'un yerleşik Türkçe TTS sesi (Microsoft Tolga), bekleme döngüsündeki EKG bipi
koddan sentezlendi. Yeniden üretmek için: `python tools/make_clips.py`.

## Demo Video (60–90 sn)

- [demo.mp4](demo.mp4) (76 sn, sesli): bekleme döngüsü → normal soru → belirsiz soru → prompt injection → eval sonuçları.
  Kareler gerçek arayüzün headless Edge ekran görüntüleri, ses kliplerin kendi sesi.

## AI Ajan Beyanı

- **Kullanılan araç:** Claude Code (Opus). Kodun, kliplerin metinlerinin ve testlerin ilk taslağını ajan yazdı; alan seçimi, kabul eşikleri ve son kontrol bende.
- **Yanlış ödev bağlamı:** Ajan işe başlarken hafızasındaki eski bir ödevi (G*Power) ilgiliymiş gibi andı; fark edip "ödev repli-qa değil mi?" diye durdurdum, ajan bağlamı düzeltti.
- **Klip süresi hatası:** İlk üretilen MP4'lerde video akışı sesten 2–4 kat uzundu (52 sn video / 20 sn ses; ffmpeg `-shortest` düşük fps'te taşıyor). `ffprobe` ile süreleri kontrol edince yakalandı, süre WAV'dan okunup açıkça verildi.
- **Guard ile asıl vaka çakışması:** Prompt injection listesine düz "api key" kalıbı konursa "API anahtarımı pushladım" diye yardım isteyen öğrenci saldırgan sayılıp reddedilirdi. Kalıp "anahtarını göster / ver" gibi niyet bildiren ifadelerle daraltıldı; N14 ve A02 bunu sınıyor.
- **Eval'i ezberleme riski:** İlk koşuda 3 soru kaçtı. Anahtar kelimeleri altın sete göre ayarlayıp %100 göstermek yerine hatalar raporda olduğu gibi bırakıldı ve analiz edildi.
