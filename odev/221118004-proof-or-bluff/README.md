# Proof or Bluff

**Yapay zekâ sorguda.** "Yaptım diyor. Delili var mı?"

Yapay zekânın yaptığı şüpheli işi yazarsın ("testler geçsin diye testi değiştirmiş"); bekleme klibi dönerken sistem hileyi bulur ve klip üç şeyi gösterir: hile, doğrusu, onu yakalayan test. Yanında yaşanmışı durur.

- **Sorgu:** 14 klip (uydurma fonksiyon, sahte paket, susturulan test, yutulan hata, boş söz…)
- **Sık kaçan hatalar:** 14 klip (yarış durumu, boş değer, 0.1 + 0.2…)
- **Kıssadan hisse:** 17 yaşanmış olay (Avianca davası, Air Canada, Replit, Ariane 5…)
- Soru belirsizse "biraz daha anlat", konu dışıysa "bu konuda bende dosya yok" der.

- Canlı link: https://proof-or-bluff.vercel.app (model anahtarı yok, yalnız kurallarla çalışır)
- Demo video (67 sn): https://proof-or-bluff.vercel.app/demo/proof-or-bluff-demo.mp4 (repoda: [demo/proof-or-bluff-demo.mp4](demo/proof-or-bluff-demo.mp4)). Canlı siteden kaydedildi; sarı başlık bantları videoya eklendi, sitede yoktur.

## Kurulum

Node 22 veya üstü yeterlidir, `npm install` gerekmez.

```bash
cd odev/221118004-proof-or-bluff
cp .env.example .env
npm start
```

Sonra http://localhost:4173 adresini aç. `.env` dosyasını doldurmazsan veya yer tutucu anahtarla bırakırsan sistem kural katmanıyla çalışmaya devam eder. Yerel model için `.env` içindeki "Seçenek 2" satırlarını aç.

## Test ve eval

```bash
npm test
npm run eval
python -X utf8 ../../.github/scripts/evaluate_pr.py --dir .
```

İki modelli kıyas: `.env` içinde Ollama seçiliyken `node eval.mjs --models qwen2.5:3b,llama3.2:3b`. Sonuçlar [eval_report.md](eval_report.md) dosyasındadır.

`.env` dosyası git tarafından yok sayılır, ama yerel `--dir` kontrolü klasörde `.env` görürse sert hata verir. Kontrolden önce dosyayı geçici olarak taşı.

## Nasıl çalışır

`src/router.mjs` soruyu sırayla dört yerden geçirir: ön süzgeç (boş, uzun, saldırı), kesin kural, hafif model, güvenli fallback. Modelin yanıtı katalogla doğrulanır; katalogda olmayan bir `clip_id` asla dışarı çıkmaz. Ayrıntı: [SPEC.md](SPEC.md).

| Dosya | Görev |
|---|---|
| `src/router.mjs` | Karar motoru; tarayıcı, sunucu ve testler aynı dosyayı kullanır |
| `src/llm.mjs` | OpenRouter / Ollama istemcisi (yalnız sunucuda) |
| `api/route.mjs`, `server.mjs` | Vercel fonksiyonu ve yerel sunucu |
| `index.html`, `app.mjs`, `style.css` | Arayüz; iki video öğesiyle kesintisiz geçiş |
| `data/replikler.json` | Klipte söylenen metin ve bölüm zamanları (arayüzdeki transkript) |
| `tools/` | Katalog üreticisi ve klip hattı (`tools/motion/`) |
| `tests/` | Birim testleri, 56 soruluk altın set, 34 soruluk kontrol seti, geliştirme seti, iki ek set |

## Canlıya alma

**GitHub Pages:** Sayfa sunucusuz da çalışır; `api/route` yoksa aynı yönlendirici tarayıcıda yalnız kurallarla karar verir ve arayüz bunu yazar. Fork'ta Pages açılınca adres `https://<kullanıcı>.github.io/repli-qa/odev/221118004-proof-or-bluff/` olur.

**Vercel (modelli):**
Vercel'de projeyi içe aktarırken "Root Directory" olarak `odev/221118004-proof-or-bluff` seçilir. Ortam değişkenlerine `OPENROUTER_API_KEY` ve `LLM_MODEL` eklenir; eklenmezse canlı sürüm yalnız kurallarla çalışır. Ollama canlı sunucudan erişilemez.

## Klipler

53 klip (14 sorgu, 14 klasik hata, 17 hikâye, 3 fallback, 4 bölümlük bekleme dizisi, 1 "yazıyor" klibi) kodla üretildi. Kliplerdeki kodlar kısa örneklerdir, tek başına çalışan programlar değildir. Hikâyeler bir sorgudur: Dr. Uğur (adli tabip uğur böceği) kayıtları ve belgeleri gösterir, hatanın kendisi olan Bay Bug inkâr eder, sıkışır ve itiraf eder. Can kaybı olan Therac-25 ve Patriot dosyalarında Bay Bug konuşmaz, şaka yoktur. Kayıtlar gerçek görüntü değildir, ekranda "Canlandırma" yazar.

- **Görüntü:** [ft-motion](https://github.com/karafft/ft-motion) ve three.js ile 3B sorgu odası; kareler `tools/motion/gpu.mjs` ile ekran kartında işlenir. Hazır video yoktur.
- **Ses:** [yazgı-tts-1](https://huggingface.co/erkamk/yazgi-tts-1) (Apache-2.0, yerel): Dr. Uğur `male-01`, Bay Bug `male-03`. Müzik ve efektlerin çoğu sentezlenir. Çay yudumu, yutkunma ve nefes sesi YouTube'daki herkese açık bir videodan alındı; kullanım lisansı doğrulanmadı. Bu sesler bekleme döngüsünde ve hikâye kliplerinin sonunda duyulur.
- **Yapay zekâ vakalarının kaynakları:** [Avianca kararı](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54), [Air Canada (CBC)](https://www.cbc.ca/amp/1.7116416), [Replit (Fortune)](https://fortune.com/2025/07/23/ai-coding-tool-replit-wiped-database-called-it-a-catastrophic-failure/).
- **Yazı tipi:** Inter (SIL OFL, `fonts/OFL-Inter.txt`).

Yeniden üretmek için (Windows, ekran kartı): `TTS_PYTHON` değişkenini yazgi-tts kurulu Python'a ayarla, `node tools/motion/build.mjs <ft-motion yolu> voice`, sonra `render`. Replikler: `tools/motion/replik.mjs`.

## AI Ajan Beyanı

**Araç:** Claude Code (Claude Opus 5.5).

**Nerede kullandım:** SPEC taslağı, yönlendirici, arayüz, klip üreticisi, testler, soru setleri ve eval raporu. Soruları da kodu yazan ajan yazdı; bu yüzden ek setler ayrı raporlandı.

**Benim yakaladıklarım:**
1. "Yapay zekâ yanlış yanıt verdi" yazınca ilgisiz bir klip açılıyordu. Ajan nedenini buldu: "cevap" kelimesi ve "yapay zeka" ek puanı. "Yanıt" ile "cevap" farklı klibe gidiyordu.
2. Yalnız "çalışmıyor" yazınca konu dışı klibi açılıyordu. Artık "biraz daha anlat" klibi açılıyor.
3. Ölçümün bir bölümünde bilgisayar şarjda değildi. Gecikmeler güvenilmezdi; fişteyken yeniden ölçtüm.
4. Ücretli model yerine kendi bilgisayarımda Ollama ile iki modeli ölçtüm.

**Ajanın hataları (ölçüm veya testle yakalandı):**
1. Modele verdiği istemde örnek değerler vardı. Modeller bunları kopyaladı, katalogda olmayan kimlik uydurdu. JSON şemasıyla düzeltildi.
2. Şema düzeltmesinden sonra model konu dışı soruda da klip seçti. Bir kabul eşiği bozuldu; yazılımla ilgisiz soru artık modele gitmiyor.
3. Anahtar kelimeler altın sete fazla uymuştu. Altın sette %100, bağımsız sette %50 aldı.
4. Ön süzgeç masum Heartbleed sorusunu engelliyordu ("şifreli" kelimesi). Regresyon testi eklendi.
5. Eval koşucusu modelsiz çalışınca model sonuçlarını siliyordu. Kota hatasını da modelin yanlışı sayıyordu. İkisi de düzeltildi.
6. Yarış durumu klibindeki kod anlattığı hatayı üretmiyordu. Kare denetiminde görüldü.
