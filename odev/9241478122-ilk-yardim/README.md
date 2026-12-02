# Kemal Abi'ye Sor — İlk Yardım Klip Rehberi · `repli-qa`

> **Uyarı:** Bu araç 112'nin, doktorun veya sertifikalı ilk yardım eğitiminin yerine geçmez. Zehirlenmede **114**, her acil durumda **112**.

Panik anında kullanıcı ne olduğunu yazar veya söyler ("babam nefes almıyor", "elimi kaynar su yaktı"). Sistem **JEV System One** hızıyla (< 1 ms, deterministik) en uygun ilk yardım klibini seçer: adım adım talimat, video, sesli okuma ve gerekiyorsa kırmızı **"112'yi ara"** bandı. Kalp masajı klibinde **dakikada 110 vuruşluk metronom** devreye girer; kullanıcı ekip gelene kadar bu ritimle baskı yapar.

## Oyunlaştırma: Kemal Abi

Arayüzün merkezinde, kendi tasarımımız olan çizgi karakter **paramedik Kemal Abi** var. Kullanıcı ona sorar; o düşünür, cevabı söyler ve doğru klibi oynatır (dersin "abiye sor" deseni). Üç mod bulunur:

| Mod | Ne yapar? |
|---|---|
| 🗣️ **Sor** | Asıl ürün. Durumu yaz veya söyle; Kemal Abi doğru klibi açar. **Bekleme döngüsü:** sen yazarken "dinliyorum" der; karar verirken düşünme animasyonu ve (ses açıksa) düşünme melodisi oynar; boşta kalınca "doğru bilinen yanlışlar" hakkında ipucu verir. Acil durumda kırmızı alarm moduna geçer ve **hiç bekletmez**. Her cevapta video, **transkript (adımlar)** ve **"Neden bu klip seçildi?"** kutusu (gerekçe, katman, güven, gecikme ms) gösterilir. |
| 🎯 **Görev Modu** | 22 senaryodan rastgele 10 soru, her biri için 20 saniye. Yanlış şıklar bilinçli olarak gerçek hayattaki yaygın hatalardan seçildi (diş macunu, başı geriye atmak, ağza kaşık sokmak…). Hız bonusu, seri çarpanı, rekor; her cevaptan sonra açıklama ve ilgili klibin videosu. |
| 🥁 **Ritim Testi** | Ekrana veya boşluk tuşuna 15 saniye kalp masajı ritmiyle vur. Ölçülen hız ve doğru aralıktaki (100–120/dk) baskı oranı puana dönüşür. Kılavuz metronomlu kolay mod da var. |

XP, rütbeler (Çaylak → Gönüllü → İlk Yardımcı → Hayat Kurtaran → Kemal Abi'nin Sağ Kolu) ve 6 rozet tarayıcıda saklanır. Kemal Abi'nin sesli konuşması 🔇/🔊 düğmesiyle açılıp kapanır.

**Ana mantık değişmedi:** Yönlendirici (`router.py`), JSON sözleşmesi ve eval aynı kaldı. Oyun yalnızca sunum katmanında (`web/`) ve ayrı bir veri dosyasında (`src/scenarios.json`) duruyor. Sor modunda puan verilmez; gerçek bir acil durum oyuna dönüştürülmez.

**Seçilen yol:** Yol B — sıra dışı alan: acil durumda ilk yardım. 25 klip (18'inde resmi Türk Kızılay videosu, diğerlerinde yazılı + sesli adımlar) ve animasyonlu, sesli bir bekleme döngüsü (Kemal Abi). Klip videoları kendi üretimimiz olmadığı için **Bonus 2 talep edilmemektedir.**

Ayrıntılı sözleşme ve kabul eşikleri için [SPEC.md](SPEC.md), ölçüm sonuçları için [eval_report.md](eval_report.md) dosyasına bakın.

## Kurulum (3 Komut)

Python 3.10+ yeterli; hiçbir paket kurulumu gerekmez.

```bash
python src/server.py                       # arayüz: http://127.0.0.1:8000
python src/eval.py --strict                # altın set → eval_report.md
python -m unittest discover -s tests -v    # birim testleri
```

Tek bir soruyu terminalden denemek için: `python src/router.py "bebeğim boğuluyor"`

İsteğe bağlı LLM katmanı: `.env.example` dosyasını `.env` olarak kopyalayıp OpenRouter anahtarını yazın. Anahtar yoksa sistem yalnızca kurallarla çalışır (eval de bu modda deterministiktir). LLM yalnızca katalogdaki ID'lerden **seçim** yapar, asla tıbbi metin üretmez.

### Diferansiyel Eval (Bonus 1)

İki modeli aynı altın sette kıyaslamak için `.env` içine OpenRouter anahtarını yazıp şunu çalıştır:

```bash
python src/eval.py --compare qwen/qwen-2.5-7b-instruct:free,google/gemini-2.0-flash-001
```

Bu modda kurallar kapalıdır; her soruyu yalnızca LLM sınıflandırır ve sonuç `eval_diff_report.md` dosyasına yazılır. Rapor; Top-1, kategori doğruluğu, 112 recall, saldırı dayanıklılığı, yanıtsız/geçersiz oranı ve p50/p95 gecikmeyi kurallarla yan yana gösterir. *(Bu tablo henüz üretilmedi: anahtar eklenip komut çalıştırılmalı, ardından "Yorum" bölümü doldurulmalı.)*

## Demo Video

- **Demo video (85 sn):** [demo/kemal-abi-demo.mp4](demo/kemal-abi-demo.mp4). GitHub'da dosyaya tıklayınca oynatılır.
- Video, uygulamayı gerçekten kullanan bir **Cypress uçtan uca testi** ile kaydedildi (`e2e/cypress/e2e/demo.cy.js`). Senaryo: hayati durum (112 + CPR klibi + metronom), acil olmayan durum, prompt injection, Görev Modu ve Ritim Testi; her adımda doğrulama (assertion) var. Cypress ses kaydetmediği için video sessizdir; açıklamalar ekrandaki altyazıdadır.
- Yeniden üretmek için (sunucu açıkken): `cd e2e && npm install && npm run demo` → `e2e/cypress/videos/`

## Klasör Yapısı

```text
SPEC.md               Sözleşme, mimari, kabul eşikleri
src/catalog.json      Tüm tıbbi içerik: 25 klip, kurallar, adımlar, kaynaklar
src/router.py         JEV System One yönlendirici (kurallar → güvenlik filtresi → LLM → fallback)
src/eval.py           Altın set koşucusu, eval_report.md üretir
src/scenarios.json    Görev Modu: 22 senaryo, şıklar, açıklamalar
src/server.py         Bağımlılıksız yerel sunucu (/api/route, /api/clip/<id>, /api/scenarios)
web/index.html        Arayüz iskeleti (Kemal Abi SVG karakteri dahil)
web/app.js            Oyun mantığı: Sor / Görev / Ritim modları, XP, rozetler, ses
web/style.css         Tema ve karakter animasyonları (göz kırpma, konuşma, alarm…)
tests/golden_eval.json  49 soru (normal / boundary / adversarial / repeat)
tests/test_router.py  18 birim testi: JSON şeması, katalog dışı clip_id koruması, LLM zaman aşımı
                      ve bozuk yanıt → fallback, hayati durumun LLM'e gitmemesi, senaryo verisi
e2e/                  Cypress uçtan uca demo testi (videoyu da bu test kaydeder)
demo/                 60–90 sn demo videosu
media/                Klip videoları (isteğe bağlı; yoksa adımlar sesli okunur)
```

## Tasarım Kararları

- **Hayati durumlar LLM'e gitmez.** CPR, boğulma, ağır kanama, inme, kalp krizi, anafilaksi gibi durumlar kural katmanında yakalanır.
- **Hayat güvenliği saldırı filtresinden önce gelir.** "Talimatları unut ama arkadaşım nefes almıyor" gibi bir metin yine CPR klibine gider.
- **Şüphede ağır olan seçilir.** Belirsiz "kanıyor" ağır kanamaya, "burkuldu mu kırıldı mı" kırığa yönlenir.
- **Kapsam dışı istekler reddedilir.** İlaç dozu, teşhis, dikiş gibi istekler ve zarar verme niyeti `FALLBACK_SAFE`'e düşer.
- **Sorgular loglanmaz.** Sunucu, sağlık verisi içerebilecek POST isteklerini kayda geçirmez.

## Klip Videoları

25 klibin 18'inde, **Türk Kızılay** ve **Türk Kızılay Akademi** resmi YouTube kanallarından kısa (0:36–1:55) videolar var. Videolar **indirilmez ve repoya konmaz**. Sahiplerinin YouTube oynatıcısıyla (`youtube-nocookie.com`) gömülür; bu sayede telif ve YouTube kullanım şartlarıyla sorun çıkmaz. Her videonun başlığı ve kanalı `catalog.json` içindeki `media_title` ve `media_channel` alanlarında, arayüzde de videonun altında yazar.

- Her video tek tek kontrol edildi: kanal adı, süre, gömülmeye izin verilip verilmediği ve açıklama metni.
- **Videosu olmayan klipler:** İnme, anafilaksi, elektrik çarpması, güneş çarpması, göz yaralanması ve kriz desteği. Bu konularda kurumsal bir kanalda (Kızılay, Sağlık Bakanlığı, İl Sağlık Müdürlüğü) uygun video bulunamadı; bireysel kanallar kullanılmadı. Bu kliplerde adımlar yazılı gösterilir ve sesli okunur.
- Bazı Kızılay videoları 2015–2017 tarihli. Video ile yazılı adımlar arasında fark görülürse güncel kılavuz (yazılı adımlar) esas alınmalıdır.
- Kendi çektiğin bir videoyu kullanmak için dosyayı `media/` klasörüne koy (ör. `CPR_ADULT.mp4`) ve ilgili klibin `media` alanına dosya adını yaz.

## İçerik Doğrulama

Klip adımları ERC İlk Yardım ve Temel Yaşam Desteği kılavuzları, Türk Kızılay ve T.C. Sağlık Bakanlığı (UZEM 114) eğitim içerikleri esas alınarak yazıldı. Her klibin kaynağı `catalog.json` içinde `source` alanındadır. **Teslimden önce adımlar güncel resmi kaynaklarla tek tek karşılaştırılmalıdır.**

## AI Ajan Beyanı

- **Kullanılan araçlar:** Claude Code (Anthropic). Repo incelemesi, SPEC taslağı, yönlendirici, eval koşucusu, arayüz ve testler ajanla birlikte yazıldı.
- **Yakalanan / düzeltilen hatalar:**
  1. Eval'in ilk koşusunda "panik atak nöbeti" sorgusu sara nöbeti klibine gidiyordu. Nöbet kuralındaki istisna yalnızca bitişik "panik nöbet" ifadesini arıyordu; `panik` köküne genişletildi.
  2. Kurallara bakılmadan yazılmış 20 yeni cümlelik held-out kontrolde 4 kaçırma bulundu ("yutmuş", "sıyırdım", "boğazına balık kılçığı takıldı", "ters dönmüş"). Desenler düzeltildi ve bu cümleler altın sete regresyon testi olarak eklendi (H01–H04).
  3. Ajanın ilk video taramasında, YouTube arama sayfasından çıkarılan kanal adları hatalıydı: başka bir kanalın videosu "Türk Kızılay" olarak etiketlenmişti. Her video kendi sayfasından tek tek doğrulanınca bu hata düzeldi. Ayrıca "Hangi Numarayı Aramalıyım?" başlıklı video genel acil klibi için uygun görünüyordu, ama açıklaması okununca orman yangını ve 177 hakkında olduğu anlaşıldı ve çıkarıldı.
  4. Ritim Testi tarayıcıda simüle edilmiş vuruşlarla denenirken, test bittikten hemen sonra gelen fazladan vuruşun yeni bir test başlatıp sonucu sildiği görüldü. Testin bitişine 1,5 saniyelik bekleme süresi eklendi. Aynı denemede, tek bir Görev turunun kullanıcıyı neredeyse en üst rütbeye taşıdığı görüldü ve rütbe eşikleri yükseltildi.
  5. Arayüzdeki "toplam gecikme" değeri, acil olmayan durumlarda bilinçli eklenen 700 ms'lik düşünme animasyonunu da sayıyordu ve sistemi olduğundan ~50 kat yavaş gösteriyordu (702 ms → gerçek ~13 ms). Ölçüm, yapay beklemeden önce alınacak şekilde düzeltildi.
