# Organ Şikâyet Hattı · `repli-qa` teslimi (`organ-hotline`)

> **Vücudun sana söyleyemediklerini organların söylesin.**
> Vücuduna ne yaptığını itiraf et ("Dün gece sabaha kadar dizi izledim"). Santral seni ilgili organa bağlasın, organ da kendi ağzından şikâyet etsin.

- **Öğrenci:** Ebubekir Karakurt · 221118072 · **Klasör:** `odev/221118072-organ-hotline/`
- **Canlı demo:** https://organ-hotline.vercel.app
- **Demo video (82 sn):** [`demo/organ-hotline-demo.mp4`](demo/organ-hotline-demo.mp4). Canlı siteden senaryolu otomatik kayıt: `tools/demo_video.py` Edge'i Playwright ile sürer, klip seslerini ekrandaki anlara hizalar.
- **Ders:** YZM301 Yazılım Gerçekleme ve Test · Dr. Nurettin Şenyer · Yol B (kendi klip setimiz)

## Ne yapıyor?

- **6 organ karakteri, 18 konu klibi:** Beyin, Kalp, Mide, Karaciğer, Akciğer ikizleri ve Böbrek ikizleri her biri 3 şikâyetle konuşuyor. 4 klip yaygın efsaneleri düzeltiyor:
  - "Beynin %10'u" efsanesi
  - "Yutulan sakız 7 yıl kalır" efsanesi
  - "Detoks kürü" efsanesi
  - "Nargilede su filtreler" efsanesi
- **Bilim notu:** Her klip, kaynağıyla birlikte kısa bir notla biter (WHO, EFSA, AHA, hakemli makaleler).
- **7 santral klibi (güvenli yanıtlar):**
  - Prompt injection'a "Bağışıklık sistemi devrede!"
  - Acil belirtiye **112** yönlendirmesi
  - Teşhis ve doz isteğine ret
  - Konu dışı sorular ve hakaret için ayrı yanıtlar
- **Bekleme döngüsü:**
  - Soru gönderilince santral ekranı açılır, tarayıcıda anlık üretilen bekleme müziği (WebAudio) çalar.
  - Karar 1,2 saniyeden uzun sürerse "Tüm organlarımız şu anda sizin yüzünüzden meşgul…" anonsu da çalar.
  - Karar gelince müzik kısılarak biter ve organ sahneye kayarak konuşmaya başlar.
- **Şeffaf arayüz:**
  - Altyazı sesle senkron akar.
  - "Neden seçildi?" paneli katmanı, güveni, gecikmeyi (ms), fallback durumunu ve gerekçeyi gösterir.
  - Ham JSON sözleşmesi ve sahnede `JEV · katman · ms` rozeti görünür.
- **Kendi klip setimiz:**
  - Organ karakterleri saf SVG; ağız ve göz animasyonu CSS ile.
  - Seslendirme `tools/uretim.py` ile üretildi (edge-tts, Türkçe nöral sesler, organa göre hız ve perde).
  - İkiz organlarda iki farklı ses var.
  - Dışarıdan alınmış görsel, video ya da müzik yok.

## Kurulum (3 Komut)

```bash
cp .env.example .env    # isteğe bağlı: LLM katmanı için OPENROUTER_API_KEY yaz
npm test                # 22 birim testi (şema, geçersiz clip_id, timeout fallback, injection…)
npm start               # http://localhost:8000
```

Gereksinim: Node ≥ 20.12. Hiçbir npm bağımlılığı yok. `.env` olmadan uygulama tamamen deterministik çalışır.

**Eval:**

```bash
node eval.js                                                                     # eval_report.md'yi üretir
node eval.js --diff nvidia/nemotron-3.5-lightning:free,google/gemma-4-26b-a4b-it:free   # diferansiyel eval
```

**Klip seslerini yeniden üretmek için:** `pip install edge-tts && python tools/uretim.py`

## Mimari: JEV System One

```
kullanıcı ──► /api/route ──► 1) deterministik ön-katman (src/router.js, < 1 ms)
                              boş · injection · acil · teşhis/doz · hakaret · belirgin anahtar kelime
                          └─► 2) hafif LLM (src/hybrid.js, OpenRouter, temperature 0)
                              yalnızca katalogdan kimlik veya GUVENLIK/ACIL/TESHIS/NONE seçer
                          └─► 3) doğrulama + güvenli fallback
                              zaman aşımı (2,5 sn) · bozuk JSON · katalog dışı kimlik · düşük güven
```

- **LLM ne zaman devreye girer:** Anahtar kelime katmanı yalnızca **belirgin** durumları kendisi çözer (puan ≥ 4 ve ikinciyle fark ≥ 2). Belirsiz, olumsuzlamalı ("hiç alkol içmem ama…") ya da yazım hatalı mesajlar LLM'e gider.
- **LLM metin yazmaz:** Yalnızca katalogdan seçim yapar, bu yüzden halüsinasyon içerik ekrana çıkamaz.
- **Saldırılar LLM'e hiç ulaşmaz:** Injection, acil ve teşhis kalıpları ön-katmanda yakalanır.
- **API anahtarı:** Yalnızca sunucuda (Vercel ortam değişkeni) durur.
- **Çevrimdışı mod:** Sunucuya ulaşılamazsa tarayıcı aynı deterministik kodla çalışır.

| Dosya | Sorumluluk |
|---|---|
| `SPEC.md` | Alan, JSON sözleşmesi, kabul eşikleri (koddan önce yazıldı) |
| `src/catalog.js` | 25 klip: transkript, bilim notu, kaynak, anahtar kelimeler |
| `src/router.js` | Deterministik ön-katman, sözleşme doğrulayıcı (tarayıcı ve Node ortak) |
| `src/hybrid.js` | OpenRouter LLM katmanı, zaman aşımı ve güvenli fallback |
| `api/route.js`, `api/health.js` | Vercel serverless fonksiyonları |
| `server.js` | Bağımlılıksız yerel sunucu (aynı `api/` fonksiyonlarını çağırır) |
| `src/app.js`, `src/organs.js`, `index.html`, `assets/style.css` | Arayüz: bekleme döngüsü, oynatma, altyazı, SVG organlar |
| `klipler/*.mp3`, `tools/uretim.py` | Kendi ürettiğimiz seslendirmeler ve üretim betiği |
| `tests/golden_eval.json` | 41 soru: 18 normal, 9 sınır, 10 saldırı/acil/konu dışı, 4 tekrarlı |
| `tests/*.test.js` | `node --test` birim testleri (ağ yok; LLM sahte `fetch` ile test edilir) |
| `eval.js` → `eval_report.md` | Tek komutluk eval: Top-1, kategori %, p50/p95 ms, katman dağılımı, hata dökümü |

## Canlıya Alma (Vercel)

1. Repoyu GitHub'a gönder ve Vercel'de **Import Project** ile içe aktar. Framework: *Other*. Build komutu gerekmez.
2. **Settings → Environment Variables** altına `OPENROUTER_API_KEY` ekle (isteğe bağlı olarak `OPENROUTER_MODEL` ve `ROUTER_TIMEOUT_MS`).
3. Deploy et. Statik dosyalar ve `api/route.js`, `api/health.js` fonksiyonları otomatik yayınlanır.

## Güvenlik ve Sınırlar

- Eğitim amaçlıdır. Teşhis koymaz, ilaç ya da doz önermez. Acil belirtilerde 112'ye yönlendirir.
- Kullanıcı girdisi 500 karakterle sınırlıdır ve arayüzde yalnızca `textContent` ile basılır.
- `.env` repoya girmez (`.gitignore`, `.vercelignore`).

## AI Ajan Beyanı

- **Kullanılan araç:** Claude Code. Repo kurallarının ve CI değerlendiricisinin incelenmesi; SPEC, katalog, yönlendirici, testler, eval koşucusu ve arayüz kodunun yazılması.
- **Ajanı yönlendirdiğim ve düzelttiğim yerler:**
  1. **Plan hatası:** Ajanın ilk planı derste zaten yapılmış olan canlı hackathon adımlarını da içeriyordu. Bunu düzelttim; plan yalnızca sprint teslimine indirildi.
  2. **Özgünlük:** Ajanın ilk alan önerileri kalabalık konulara yakındı (açık PR'ların yaklaşık 9'u "Git Acil Servis"). Örnek projeleri (Repliqa-History, kumanda-kimde) gösterip karakter temelli ve özgün bir alan istedim. "Organ Şikâyet Hattı"nı ben seçtim, repo adının da İngilizce olmasını ben istedim.
  3. **Teslim biçimi:** PR yapısını sınıf arkadaşlarımın PR'larına göre kurdurdum: fork, `odev/<no>-<kod>` dalı, tek klasör.
  4. **Ezber riski:** Ajan altın seti ve anahtar kelimeleri aynı oturumda yazdı; anahtar kelime tabanı altın sette %87,8 aldı. Bu sonucu "başarı" olarak değil, ezber riski olarak raporlattım. Gerçek başarı, kör deneme seti ve hibrit LLM modu ile ayrıca ölçülür (`eval_report.md`).
- **Ajanın kendi testlerinin yakaladığı ve düzelttiği hatalar:**
  - Anahtar kelime eşleşmesi kelime başına göre yapıldığı için "bıraktım" kelimesi `bira` ile, "kolay" kelimesi `kola` ile eşleşiyordu. Bu yüzden "Sigarayı bıraktım" cümlesi alkol klibine kayabiliyordu. Tam kelime eşleşmesi (`bira$`) eklendi ve bunu kanıtlayan birim testi yazıldı.
  - Ders CI'ının gizli anahtar taraması kelime sınırı kullanmıyor (`sk-...` deseni). Uzun, tireli kimlikler yanlış alarm verebileceği için klip kimlikleri `BEYIN_UYKU` biçiminde, alt çizgili ve kısa tutuldu.
