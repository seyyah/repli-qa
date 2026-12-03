# Lehim Acil Servisi · `241478067-lehim-acil`

**Mehmet Enes Karaviranlı · 241478067** · YZM301 · Yol B (özgün klip seti)

Lehim masasındaki sorunu tek cümleyle yazın; sistem sesli bir bekleme döngüsü oynatırken karar verir ve
14 özgün klipten en uygununu (ya da güvenli fallback klibini) açar. Ayrıntılar: [SPEC.md](SPEC.md).

## Kurulum (3 Komut)
Python 3.10+ yeterlidir, ek paket gerekmez. Bu klasörün içinde:
```bash
python -m unittest discover -s tests
python src/eval.py
python src/server.py
```
Sonra tarayıcıda `http://localhost:8000`.

LLM katmanı isteğe bağlıdır: `.env.example` dosyasını `.env` olarak kopyalayıp `OPENROUTER_API_KEY` ve
`LLM_MODEL` girin (veya `LLM_PROVIDER=ollama`).

## Demo Video
- Demo video (83 sn): [demo.mp4](demo.mp4)
- Video, çalışan uygulamadan kodlama ajanının betiğiyle ekransız Chrome'da otomatik kaydedildi. Anlatıcı sesi
  sentetiktir (Microsoft Edge TTS); klip sesleri oynayan kliplerin kendi ses izlerinden eklendi. Açılış kartı,
  alt yazı şeridi, anlatım sırasındaki duraklatma ve vurgular kayıt betiğine aittir. Sonuç kartındaki sayılar
  kayıt sırasında çalıştırılan test ve eval komutlarının çıktısından alınmıştır.

## Mimari
`guard` (boş / uzun / injection / zarar) → `kural` (ağırlıklı ifade eşleşmesi) → `hafif LLM` (2 sn, opsiyonel)
→ `güvenli fallback`. Kategori her zaman katalogdan gelir; katalog dışı `clip_id` dönemez.

| Dosya | Sorumluluk |
|---|---|
| `src/router.py` | Hibrit yönlendirici |
| `src/llm.py` | OpenRouter / Ollama istemcisi, kesin zaman aşımı |
| `src/server.py`, `web/index.html` | Arayüz ve `/api/route` |
| `web/catalog.json`, `web/klipler/` | 14 klip + fallback + bekleme döngüsü |
| `tools/build_clips.py` | Klip üretimi (edge-tts + Pillow + ffmpeg) |
| `tests/`, `src/eval.py` | Birim testleri, altın ve holdout setleri, eval koşucusu |

Ölçüm sonuçları ve dürüst hata analizi: [eval_report.md](eval_report.md).

Klipler bu proje için üretildi: metinler özgün, seslendirme sentetik (Microsoft Edge TTS), görseller kodla
çizildi. Klipler genel eğitim amaçlıdır.

## AI Ajan Beyanı
- **Kullanılan araç:** Claude Code. SPEC, kod, klip metinleri, test setleri ve bu README ajanla üretildi.
- **Ajanı nerede kullandım:** alan seçimi sonrası router, arayüz, klip üretim betiği, testler ve eval koşucusu.
- **Doğrulamada bulunan ajan hataları** (ajanın kendi tarayıcı testi ve holdout koşusu ile):
  1. Arayüz 1.541 ms'lik karar süresini Türkçede "bin beş yüz" gibi okunacak biçimde gösteriyordu; yerel
     biçime çevrildi.
  2. "Uçtan uca" değeri yalnızca API çağrısını ölçüyor, klip açılışını içermiyordu; ölçüm klip oynamaya
     başladığı ana taşındı.
  3. Altın sette %100 alan kural katmanı holdout'ta %50'de kaldı; sonuç gizlenmeden raporlandı.
- **Benim rolüm:** alanı seçtim, ajanı yönlendirdim, ilk demo videoyu beğenmeyip yeniden yaptırdım. Yukarıdaki hataları ajan kendi doğrulamasında
  bulup düzeltti; benim ayrıca yakalayıp düzelttiğim bir kod hatası bu teslimde yoktur.
- **Bilinen sınır:** altın set %100 görünse de ayrık sette doğruluk belirgin biçimde düşüktür (bkz. rapor).
