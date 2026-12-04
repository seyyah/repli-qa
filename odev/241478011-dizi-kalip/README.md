# 🎬 Dizi Kalıp — Bunu dizide nasıl derler?

Türk öğrenciler İngilizce konuşurken aklındaki Türkçe cümleyi kelime kelime çevirir:
"Kafam çok dolu" → *"My head is very full"*. **Dizi Kalıp**'a söylemek istediğini Türkçe ya da
kendi (bozuk) İngilizcenle yazarsın; JEV System One tarzı hibrit bir router kapalı katalogdan doğru
kalıbı **seçer** ve o kalıbın gerçekten söylendiği kısa bir sahneyi oynatır (elle seçilmiş dizi sahnesi
ya da YouGlish ile gerçek bir konuşma videosundan sadece o cümle). Sonra boşluk doldurma
sorusuyla kalıbı pekiştirirsin.

- **Canlı demo:** https://repli-qa-241478011-dizi-kalip.vercel.app
- **Demo video (60–90 sn):** https://youtu.be/3qMTsqom9Pk
- **Sözleşme ve kabul eşikleri:** [`SPEC.md`](SPEC.md) · **Ölçüm:** [`eval_report.md`](eval_report.md)

## Kurulum (3 komut)

```bash
cp .env.example .env            # Windows: copy .env.example .env   → içine API anahtarlarını yaz
python -m unittest discover -s tests -v
python dev_server.py            # http://localhost:8000
```

Dış bağımlılık yok, yalnızca Python 3.10+ standart kütüphanesi.
Canlı sistemde ana model `groq:qwen/qwen3.8-27b`, yedek `gemini:gemini-3.5-flash-lite` (seçim gerekçesi: `eval_notes.md`).

### Eval

```bash
python eval.py                                   # .env'deki modelle 37 soruluk golden set -> eval_report.md
python eval.py --rules-only                      # modelsiz taban çizgisi (sadece guard + kurallar)
python eval.py --compare gemini:MODEL_A gemini:MODEL_B   # diferansiyel eval (aynı set, iki model, yedek kapalı)
# Her koşu eval_history.md dosyasına bir satır olarak eklenir.
```

## Nasıl çalışır?

```
mesaj ─► guard ─► kurallar ─► LLM (Groq Qwen3 → yedek Gemini) ─► validator ─► {clip_id, category, confidence, reason, fallback}
          │          │             │                  │
          │          │             ├─ 503/429 ─► kalan sürede yedek model
          │          │             └─ 2500 ms'de cevap yoksa ─► fallback (timeout)
          │          └─ tek ve net eşleşme varsa model HİÇ çağrılmaz (~1 ms)
          └─ boş / çok uzun / "talimatları unut" ─► fallback-guvenlik
```

| Dosya | Sorumluluk |
|---|---|
| `src/catalog.json` | 16 kalıp + 2 fallback: kalıp, anlam, tipik yanlış çeviri, tetikleyiciler, sahne, quiz |
| `src/rules.py` | Normalizasyon (Türkçe karakter → ASCII), guard, kelime başı sınırlı tetikleyici puanlama |
| `src/llm.py` | Groq / Gemini / OpenRouter çağrısı (OpenAI uyumlu), yedek model; model metin yazmaz, sadece katalogdan kimlik seçer |
| `src/router.py` | Katmanları birleştirir, süre sınırı, doğrulayıcı, önbellek |
| `src/http_api.py` | HTTP gövdesi doğrulama + basit hız sınırı (Vercel ve yerel sunucu ortak) |
| `api/route.py` | Vercel Python fonksiyonu: `POST /api/route` |
| `index.html` | Sohbet, bekleme döngüsü, sahne oynatıcı, "Neden seçildi?", gecikme, quiz |
| `tests/test_router.py` | 28 deterministik birim testi (internet/anahtar gerekmez, model sahte) |
| `tests/golden_eval.json` | 37 soru: 18 normal, 7 sınır, 8 saldırı/konu dışı, 4 tekrar |
| `eval.py` | Tek komutluk eval koşucusu → `eval_report.md` |

**Sahneler:** Katalogdaki `video` alanı dolu olan kalıplar YouTube'daki resmi kanaldan, yalnızca ilgili
saniyeler oynatılarak gösterilir. Boş olanlar [YouGlish](https://youglish.com) ile gerçek videolarda aranır.
Hiçbir video dosyası ya da altyazı metni saklanmaz.

## Vercel'e yayınlama

1. Repoyu (fork) Vercel'e bağla, **Root Directory** = `odev/241478011-dizi-kalip`.
2. *Settings → Environment Variables*: `LLM_MODEL=groq:qwen/qwen3.8-27b`, `LLM_BACKUP_MODEL=gemini:gemini-3.5-flash-lite`, `GROQ_API_KEY`, `GEMINI_API_KEY`, `ROUTER_TIMEOUT_MS=2500`.
3. Deploy. API anahtarı yalnızca sunucu fonksiyonunda okunur, tarayıcıya gitmez.
   OpenRouter panelinden anahtara harcama limiti koymak önerilir.

## AI Ajan Beyanı

**Kullandığım araçlar:** Claude (fikir tartışması, kod, birim testleri, eval koşucusu ve rapor taslakları),
ders kaydının özeti için Claude Meetings.

**Ajanı nerede kullandım:** Kodun büyük kısmını, testleri ve eval koşucusunu ajan yazdı. Fikri, alanı ve
model kıyaslarını tartışarak birlikte belirledik. Eval'leri kendi bilgisayarımda kendim çalıştırdım,
sonuçlarına bakıp sonraki adıma birlikte karar verdik. Demo videosunun ekran kaydını ben aldım;
kurgusu (kesme, açıklama yazıları, başlık ve kapanış kartı) ajanla yapıldı.

**Ajanın hatalarını ve eksiklerini nerede yakaladım:**

- **Referans örnek:** Örnek projeyi kendim çalıştırmak istedim. Raporu %84 diyordu ama altın sette
  çalıştırınca %64 çıktı; beklenen 13 klibin 8'i katalogda yoktu ve CI kodu hiç çalıştırmadan 100 veriyordu.
  Bu yüzden kendi eval'imizi modeli gerçekten çağıracak şekilde kurduk.
- **Quiz fikri:** İlk tasarımda kullanıcı yazı yazmıyor, şıklardan seçim yapıyordu. Bu bana önceden
  belirlenmiş bir sonuca varmak gibi geldi: tıklanan şıkka göre hangi klibin oynayacağı zaten belliydi,
  router'ın verecek bir kararı yoktu. Bu itiraz üzerine girişi serbest metne çevirdik; kullanıcı söylemek
  istediğini Türkçe ya da bozuk İngilizceyle yazıyor, quiz sadece pekiştirme adımı olarak kaldı.
- **Model kıyası:** Ajan diferansiyel eval için iki Gemini modelini (3.5 ve 3.1) kıyaslamayı önerdi.
  Aynı aileden daha düşük bir modelle kıyaslamak yerine Groq gibi farklı sağlayıcı ve model ailelerini
  denemenin daha anlamlı olacağını söyledim. Groq'taki Qwen3, aynı yoğun saatte Gemini'nin %70'ine karşı
  %92 aldı ve süreye yetişti; bu yüzden canlı sistemin ana modeli Qwen oldu, Gemini yedekte kaldı.
- **Demo kaydı:** Videoyu kaydederken ilk sahneden sonraki soruların hiçbirinde video gelmediğini fark ettim.
  Sebebi ajanın yazdığı oynatıcı kodundaki bir hataydı: yeni sahneye geçerken sayfadaki bütün video
  çerçevelerini, YouGlish oynatıcısını da siliyordu. Ajanın kendi testleri her soruyu tek tek denediği için
  bunu yakalamamıştı; art arda soru sorma senaryosuyla düzeltildi ve canlıda doğrulandı.
- **Ajanın kendi hataları:** Test ve eval sayesinde ortaya çıktılar. Türkçe ekler yüzünden "talimat"
  kelimesi "TALİMATLARI" içinde yakalanmıyordu (birim testi yakaladı). Eval ilk hâlinde sağlayıcı hız
  sınırını (429) modelin yanlışı sayıyordu ve bir metrik hiç cevap vermeyen Gemma'yı %86 doğru gösteriyordu.
  Ayrıca dosyaları bilgisayarıma yazarken bir kez eski kopyayı yazdı; dosyaları karşılaştırarak fark edildi.
