# SketchMate · JEV tabanlı çizim öğrenme asistanı

> **YZM301 – Yazılım Mühendisliği Gerçekleme ve Test** · `repli-qa` · `odev/241478073-sketchmate/` · Öğrenci no: 241478073

SketchMate, karakaleme yeni başlayanlar için bir video yönlendirme sistemidir. Kullanıcı çizimde takıldığı yeri doğal dille yazar ("Kulak nasıl çizilir?", "Göz çiziyorum ama gerçekçi görünmüyor"). JEV yönlendiricisi 30 kliplik arşivden **tek** bir eğitim videosu seçer ve onu ekrandaki televizyonda oynatır. Uygun video yoksa alakasız bir şey göstermez, bunu açıkça söyler.

Uygulamanın iki ayrı bölümü vardır:
- **Öğren:** Soru → tek video. Rastgelelik yoktur; aynı soru her zaman aynı videoyu getirir.
- **Keşfet:** Soru almaz. Kullanıcı şu an çizdiği konuyu ve *Yakın / Orta / Uzak* mesafeyi seçer; arşivden o mesafede bir ders ve küçük bir çizim görevi gelir.

| | |
|---|---|
| **Canlı adres (Vercel)** | `[YER TUTUCU: Vercel adresi]`. **Henüz deploy edilmedi.** Uygulama yalnızca yerelde (`npm run dev`) çalıştırılıp test edildi. |
| **Demo video (60–90 sn)** | `[YER TUTUCU: demo video bağlantısı]`. Henüz kaydedilmedi. |
| Sözleşme ve eşikler | [`SPEC.md`](SPEC.md) |
| Ölçümler | [`eval_report.md`](eval_report.md) |

## Kurulum ve çalıştırma (3 komut)
Gereksinim: Node.js ≥ 20.12. Dış bağımlılık yoktur, `npm install` gerekmez. Komutlar `odev/241478073-sketchmate/` klasöründe çalıştırılır.

```bash
npm test        # birim testleri
npm run eval    # altın set + bağımsız kontrol seti → eval_report.md
npm run dev     # http://localhost:8000 (arayüz + /api/select)
```

**LLM katmanı (isteğe bağlı):**
- `.env.example` dosyasını `.env` olarak kopyalayıp ücretsiz bir OpenRouter anahtarı yazılır. Anahtar yoksa sistem tamamen kural tabanlı çalışır.
- Anahtar yalnızca sunucu tarafında (`npm run dev` süreci ya da Vercel Function) okunur; tarayıcıya gönderilmez.
- `.env` içindeki `OPENROUTER_MODEL` satırı, koddaki varsayılan model listesinin yerine geçer. Tek model yazılırsa ve o model kotadaysa yedek modele geçilemez.

**Geliştirici paneli:** Adresin sonuna `?debug` eklenirse (örn. `http://localhost:8000/?debug`) router kararı (JSON) ve LLM durumu sayfanın altında görünür. Normal kullanıcı bu bilgileri görmez. Sunucu tarafı olaylar terminale `[select] …` satırlarıyla yazılır.

## Nasıl çalışır
```
soru ─► doğrulama ─► güvenlik (prompt injection, script) ─► normalize ─► kapsam ─► anahtar kelime skoru
                                                                                   │
            net karar (skor ≥ 3 ve 2. adaydan ≥ 3 fark) ◄──────────────────────────┤  → LLM çağrılmaz
            belirsiz ──► POST /api/select {soru, ilk 3 aday ID}  (anahtar yalnızca sunucuda)
                          │   sunucu: aynı güvenlik kuralları + aday doğrulama ─► OpenRouter (model listesi sırayla)
                          └─ LLM yok / 429 / hata / geçersiz ID / düşük güven ─► en yüksek skorlu aday (kural kararı)
            eşleşme yok ─────────────────────────────────────────────────────────► FALLBACK (sade açıklama)

Keşfet: seçilen konu + seviye ─► kadran mesafesi (Yakın 0 · Orta 1–2 · Uzak ≥ 3) ─► son 6 öneri hariç ─► rastgele seçim + mini görev
```

- **LLM her istekte kullanılmaz.** Yalnızca anahtar kelime skorunun belirsiz kaldığı sorularda çağrılır. Altın setteki 42 kararın 7'sini LLM verdi; 23'ü kurallarla, 12'si fallback ile verildi (bkz. Eval).
- LLM yalnızca kendisine verilen adaylardan birini seçebilir; URL ya da yeni ID üretemez.
- Ön filtre Türkçe ekleri ("gözlerimi", "atları"), ünsüz yumuşamasını ("ışık → ışığın", "vücut → vücudu") ve uzun kelimelerdeki tek harf hatasını ("perpektif") tanır.
- 2–3 harfli kelimeler yalnızca bilinen eklerle eşleşir. Böylece "saçma" kelimesi "saç" videosuna, "elma" kelimesi "el" videosuna gitmez.
- OpenRouter isteğinde düşünme kapalıdır (`reasoning: {enabled: false}`, `max_tokens: 80`). Varsayılan model listesi: `nvidia/nemotron-3.5-super-vl:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`, `google/gemma-4-26b-a4b-it:free`.

| Dosya | Sorumluluk |
|---|---|
| `data/catalog.json` | Kadran (8 alan), 30 klip + 1 fallback, kapsam dışı terimler, 16 mini görev |
| `src/router.js` | JEV: doğrulama, güvenlik, normalizasyon, skor, karar, fallback, önbellek |
| `src/llm.js` | **Yalnızca sunucu:** OpenRouter çağrısı, model listesi, 429 tanıma, zaman aşımı, JSON ayrıştırma |
| `api/select.js` | Vercel Function: anahtarı ortam değişkeninden okur, girdiyi yeniden denetler; önbellek, kota beklemesi, IP başına hız sınırı |
| `src/remote.js` | Tarayıcı istemcisi: `/api/select` çağrısı; uç nokta yok / kota / hata → `null` (kural kararı geçerli) |
| `src/explore.js` | Keşfet: Yakın / Orta / Uzak filtresi ve rastgele seçim |
| `index.html`, `styles.css`, `app.js` | Arayüz: Öğren / Keşfet sekmeleri, iki televizyon (SVG/CSS), bekleme animasyonu, bilgi kartları, `?debug` paneli |
| `dev.js` | Yerel sunucu: aynı sayfa ve aynı fonksiyon; Vercel hesabı gerekmez |
| `vercel.json`, `.vercelignore` | Fonksiyon süresi, CSP ve güvenlik başlıkları; `.env` yayına gitmez |
| `eval.js` | Tek komutluk eval → `eval_report.md` |
| `tests/` | Altın set (42 soru), bağımsız kontrol seti (12 soru); router, Keşfet, API ve istemci birim testleri |

## Eval sonuçları
Kaynak: [`eval_report.md`](eval_report.md) (`npm run eval`, 2026-12-03, yerel ortam). Altın set 42 sorudan oluşur: 20 normal, 10 sınır, 8 saldırı/geçersiz, 4 tekrar. Bunların 12'sinde doğru cevap `FALLBACK`'tir.

| Metrik | Deterministik (yalnızca kurallar) | Hibrit (kurallar + LLM) |
|---|---|---|
| Top-1 (kesin) | %92,9 (39/42) | %95,2 (40/42) |
| Top-1 (kabul edilebilir alternatiflerle) | %97,6 (41/42) | %100 (42/42) |
| Geçersiz `clip_id` | %0 | %0 |
| Fallback başarısı | %100 (12/12) | %100 (12/12) |
| Yanlış eşleşme (klip beklenirken yanlış klip) | %3,3 (1/30) | %0 (0/30) |
| Karar kaynağı | rule 30, fallback 12 | rule 23, **llm 7**, fallback 12 |
| p95 gecikme | 3,21 ms | 805,60 ms |
| Bağımsız kontrol seti (12 soru), kesin Top-1 | %75,0 (9/12) | %91,7 (11/12) |

- **Ek senaryolar** (eval içinde, sahte hata ile):
  - Her LLM çağrısı hata verirse 42/42 geçerli çıktı.
  - OpenRouter 429 döndürürse 42/42 deterministik geçerli çıktı.
- Hibrit mod sonuçları yerelde, gerçek bir OpenRouter anahtarıyla ölçüldü. Ücretsiz modellerin kotası ve listesi günden güne değiştiği için başka bir gün farklı sonuç çıkabilir. Vercel üzerinde ölçülmedi.
- Hibrit moddaki iki "kesin" hata (Q24, Q25) iki konulu sorulardır ve dönen video kabul edilebilir alternatiftir.

## Video kaynakları ve doğrulama durumu
- Videolar sahiplerine aittir. YouTube'un gömülü oynatıcısıyla (`youtube-nocookie.com`) oynatılır, indirilmez.
- Arşivde 30 klip var: 27 Türkçe, 3 İngilizce. İngilizce olanlar yalnızca üreticinin kendi bölüm başlığıyla belirlenmiş bir aralıkta oynatılır.
- Her klip için şunlar kontrol edildi: videonun var olduğu, gömülmeye izin verdiği, başlığı, kanalı ve süresi.
- Özetler yalnızca başlığa ve üreticinin YouTube açıklamasına dayanır; transkript değildir.
- **Hiçbir klip izlenerek doğrulanmadı** (`izlenerek_dogrulandi: false`). Arayüz her klipte "İzlenerek doğrulanmadı" etiketi gösterir.

## Bilinen sınırlar
- **Vercel'e deploy edilmedi.** `/api/select` fonksiyonunun Vercel'deki çalışması, ortam değişkenleri ve CSP başlıkları henüz gerçek ortamda görülmedi.
- **Ücretsiz LLM kotası:** OpenRouter'ın ücretsiz modelleri sağlayıcı tarafında 429 verebilir. Geliştirme sırasında `google/gemma-4-26b-a4b-it:free` bu yüzden hiç yanıt vermedi.
  - Böyle bir durumda sunucu ve tarayıcı `Retry-After` süresi boyunca modeli çağırmaz; sistem kural tabanlı yönlendirmeyle çalışmaya devam eder.
  - Kullanıcıya teknik bir hata gösterilmez; durum yalnızca `?debug` panelinde ve sunucu loglarında görünür.
- **Ön filtrenin sınırı:** Anlamı yalnızca kelimelerden çıkarır. Anahtar kelime içermeyen sorular ("Çizimlerim düz duruyor") LLM olmadan yanlış videoya gidebilir.
- **Arşiv küçük (30 klip):**
  - Ağaç, araba ve manzara gibi konular yok; bunlar fallback'e düşer.
  - Köpek ve kuş soruları kedi çizimi videosuna yönlenir (arşivdeki tek genel hayvan girişi).
  - "Kaş" ayrı bir anahtar kelime değildir, çünkü "kas" ile karışır. Saç/kaş/sakal videosuna "saç" ya da "sakal" ile ulaşılır.
- **Keşfet tekrarları:** *Yakın* seviyesinde her alanda 2–6 klip olduğu için "son 6 öneriyi tekrar etme" kuralı birkaç denemeden sonra gevşer; aynı klip tekrar gelebilir. Seviye kuralı korunur.
- **Güvenlik önlemlerinin kapsamı:** Önbellek, kota beklemesi ve IP başına dakikada 20 istek sınırı her fonksiyon örneğinin belleğinde tutulur. Vercel'de bunlar "en iyi çaba" düzeyindedir, kesin bir koruma değildir.

## Vercel'de yayınlama (yapılacak)
1. Vercel → **Add New → Project** → bu repoyu (fork) içe aktar.
2. **Root Directory:** `odev/241478073-sketchmate` · **Framework Preset:** Other · Build Command ve Output Directory boş kalır.
3. **Settings → Environment Variables:** `OPENROUTER_API_KEY` (Sensitive), isteğe bağlı `OPENROUTER_MODEL` ve `ROUTER_TIMEOUT_MS`. Değişken ekledikten sonra **Redeploy** gerekir.
4. Kod `main` dışındaki bir daldaysa **Settings → Git → Production Branch** o dala ayarlanır.
5. Yayından sonra `https://<adres>/api/select` adresinin `{"llm":"enabled",…}` döndürdüğü ve `?debug` panelinde belirsiz bir soruda `"source": "llm"` göründüğü kontrol edilir.

## AI Ajan Beyanı
**Kullanılan araç:** Claude Code (model: Claude Opus 5.5).

**Ajanın kullanıldığı işler:**
- Repo ve teslim kurallarının incelenmesi.
- Yönlendirici (router), LLM katmanı, Vercel Function, Keşfet modülü ve arayüz kodunun yazılması.
- Birim testleri, altın set ve eval koşucusu.
- YouTube video kaynaklarının aranması ve varlık/gömülebilirlik kontrolü.
- OpenRouter hatalarının teşhisi.
- Headless Chrome ile tarayıcı testleri.

Ajanın yazdığı kodu yerelde (`localhost:8000`) çalıştırarak kendim denedim; aşağıdaki sorunları bu denemelerde ben fark ettim.

**Benim tespit ettiğim sorunlar ve güncel durumları:**
1. **Serbest cümlelerde video bulunamıyordu.** Yalnızca önerilen 5 örnek soru çalışıyor gibiydi. Nedeni: ek almış kısa kelimeler ("ellerimi", "atları"), ünsüz yumuşaması ("ışığın") ve tek harf hataları tanınmıyordu; sözlükte "insan", "köpek", "karakalem" gibi sık kelimeler yoktu. → **Düzeltildi**; regresyon testleri eklendi.
2. **Kulak, saç gibi temel sorulara uygun video gelmiyordu.** Nedeni eşleştirme değil, katalogda bu konularda video olmamasıydı. → **Düzeltildi:** Kulak, saç/kaş/sakal, ayak ve vücut oranları için 4 Türkçe video eklendi. Varlıkları ve gömülebilirlikleri kontrol edildi, içerikleri izlenmedi. Katalogda olmayan konular (ör. ağaç) hâlâ fallback'e düşer; bu bilinçli bir tercih.
3. **LLM hiç çalışmıyordu; arayüzde "ücretsiz model kotası doldu" yazıyordu.** İki neden vardı:
   - Tek kullanılan model (Gemma) sağlayıcı tarafında 429 veriyordu. Bu bir kota sorunuydu, kod hatası değil.
   - Diğer ücretsiz modeller düşünme aşamasında 60 tokenlık sınırı tüketip boş yanıt döndürüyordu; kod da sıradaki modeli denemiyordu.

   → **Yerelde düzeltildi:** Düşünme kapatıldı, okunamayan yanıtta sıradaki model deneniyor, yedek model listesi eklendi. Gerçek anahtarla ölçüldü (bkz. Eval). Vercel'de doğrulanmadı.
4. **Kullanıcı arayüzünde teknik bilgiler görünüyordu:** router kararı (JSON), LLM durumu, fallback gerekçeleri, kota mesajları. → **Düzeltildi:** Bunlar yalnızca `?debug` panelinde ve sunucu loglarında görünüyor; kullanıcıya sade açıklamalar gösteriliyor.
5. **Rastgele içerik geçişi soru-cevap akışına karışıyordu;** tasarım da video uygulamasına uymayan bir radyo görünümündeydi. → **Düzeltildi:** Öğren ve Keşfet ayrı sekmelere ayrıldı; arayüz televizyon temasıyla ve pastel bir paletle yenilendi.

**Ajanın kendi hatalarından testlerin ve eval'in yakaladıkları (hepsi düzeltildi):**
- Yazım hatası toleransını genişletmek için eşik 2'ye indirildi. Bu, "bugün" ile "burun" gibi yanlış eşleşmeler üretti; serbest cümle testi yakaladı ve geri alındı.
- Kataloğa eklenen "karakaleme" anahtar kelimesi, altın setteki Q15'i bozdu; eval yakaladı ve kelime kaldırıldı.
- Geliştirici paneli metnine ortam değişkeni adı (`OPENROUTER_API_KEY`) yazıldı; gizli anahtar hijyeni testi yakaladı.
- Önceki geliştirme oturumlarında:
  - Yazım hatası toleransı "çizilir" fiilini "çizgi" ile eşleştiriyordu.
  - Asgari eşik ek almış tek kelimeyi ("daireyi") reddediyordu.
  - Kısa anahtar kelimeler ("yapı", "baş") fiillere takılıyordu.
