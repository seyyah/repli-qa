# Baykuş Hayri · Sınav Haftası Acil Servisi (`241478082-hayri-baykus`)

Final haftasındaki öğrenci takıldığı noktayı tek cümleyle yazar ("başlayamıyorum", "Reels'te 1 saat gitti",
"3 gün kaldı 4 ders var"). Hayri, öğrenme bilimine dayanan 16 kısa klipten en uygun olanını seçer ve her klip
5 dakikada yapılabilecek tek bir eylemle biter. Umutsuzluk sinyali taşıyan her mesaj, konusundan bağımsız
olarak önce destek klibine (DES01) gider. Ayrıntılar için [`SPEC.md`](SPEC.md).

**Neden bu konuyu seçtim:** Bu konuyu seçmemdeki amaç şuydu: Çevremdeki arkadaşlarımın ve benim aramda geçen, sınav haftalarındaki en sık konuşma "Sınava çalışamıyorum, yoruldum, yapamazsam?" ve "Nereden başlayacağım?" sorusuydu. Ben de yapay zekâ ile bu konuda mesajlaşırken, sanki arkadaşlarının karşısındaymış gibi, sınav çalışırken kendini yalnız hissedene destek olan ve 7/24 yanında olan bir model uygulama gerçekleştirmek istedim. Amacım sınav stresini ve paniğini azaltıp motivasyonu yüksek tutmaktır.

**Yol B (Bonus 2):** 16 özgün yanıt klibi + 1 bekleme döngüsü (`LOOP01`), hepsi `klipler/` içinde. Replikler bu
çalışma için yazıldı; ses, animasyon ve altyazı `araclar/klip_uret.py` ile üretildi.

## Kurulum (3 komut)
```bash
cp .env.example .env        # isteğe bağlı: anahtar yoksa kural + fallback modunda çalışır
python server.py            # http://127.0.0.1:8000 (yalnızca standart kütüphane)
python eval.py              # golden set eval'i → eval_report.md
```

Diğer komutlar:
- Tek soru: `python src/router.py "3 gün kaldı 4 ders var"`
- Birim testleri: `python -m unittest discover -s tests` (38 test)
- Model karşılaştırma (anahtar gerekir): `python eval.py --models gemini-3.5-flash-lite,gemini-2.5-flash --pause 5 --diff-timeout-ms 8000`
  (`.env`de `GEMINI_API_KEY` veya `OPENROUTER_API_KEY`; `--pause` ücretsiz katmanın dakika sınırı içindir)
- Klipleri yeniden üretme (Windows, Türkçe ses gerekir): `pip install imageio-ffmpeg opencv-python pillow numpy` → `python araclar/klip_uret.py`
  (repliklerin kaynağı `catalog.json`; görsel `klipler/hayri.jpg`; gaga, göz kırpma, nefes ve altyazı koddan üretilir;
  replikle eşleşen efektler, örneğin "Kulaklarından duman tütüyor" denirken çıkan duman, `araclar/efektler.py` içinde cümle bazında tanımlıdır)

## Sonuçlar (golden set, 39 soru, LLM kapalı)
| Metrik | Sonuç | Eşik |
|---|---|---|
| Top-1 doğruluk | %92,3 (temiz ölçüm v1: %89,7) | ≥ %80 |
| DES01 recall | %100 (6/6) | %100 |
| Geçersiz `clip_id` | %0 | %0 |
| p95 gecikme | 0,92 ms | < 2500 ms |

v1 ile v2 arasındaki fark ve gerçek öğrenci dilindeki daha düşük başarı (%60–70) için [`eval_analysis.md`](eval_analysis.md) dosyasına bakın.

### LLM açıkken ve iki model karşılaştırması (Bonus 1; Google Gemini ücretsiz katman, 2026-12-03)
| Konfigürasyon | Top-1 | LLM yanıtladığında doğru | DES01 recall | Geçersiz `clip_id` | p95 gecikme |
|---|---:|---:|---:|---:|---:|
| **Hibrit: kural + `gemini-3.5-flash-lite` (varsayılan, 2 sn bütçe)** | **%94,9** | 2/2 | %100 | %0 | **2015 ms ✅** |
| Yalnız LLM: `gemini-2.5-flash` (8 sn sınır) | %89,7 | %82 (14/17) | %100 | %0 | 8473 ms |
| Yalnız LLM: `gemini-3.5-flash-lite` (8 sn sınır) | %84,6 | %62 (8/13) | %100 | %0 | 10733 ms |

LLM, kuralların sustuğu belirsiz cümlelerde değer katıyor; tek başına kurallardan isabetsiz. En sık hatası netleştirme sormak yerine
tahmin yürütmek. Ölçüm sırasında LLM istemcisinin zaman sınırının toplam süre olmadığı bulundu ve düzeltildi
(`tests/test_llm_deadline.py`): hibrit p95 2881 ms ❌ → 2015 ms ✅, kabul eşikleri 10/10. `gemini-2.5-flash` daha isabetli ama 2 sn
bütçesine yetişemediği için varsayılan model hafif `gemini-3.5-flash-lite`. Ayrıntı ve ham veri: [`eval_report.md`](eval_report.md),
`eval_results.json`, `eval_screening.json`.

## Demo Video
- Demo video (68 sn): https://youtu.be/4jyK3Vqu05M (aynı video repoda: [`demo/hayri_demo.mp4`](demo/hayri_demo.mp4)): bekleme döngüsü → normal soru (TRI01 + plan kartı) → belirsiz soru (NET01) → prompt injection (FB01); her yanıtta "Neden bu klip?", transkript ve gecikme (ms).

## AI Ajan Beyanı
**Kullandığım araçlar:** Bu projede Claude Code'u (Claude Opus) kodlama ajanı olarak kullandım. SPEC taslağını, yönlendiriciyi,
testleri, eval koşucusunu ve arayüzü ajanla birlikte yazdık. Kliplerdeki replikleri ben yazdım; ses, animasyon ve altyazıyı ajanın
yazdığı araç üretti. LLM katmanında ve iki modeli karşılaştırırken Google Gemini API'yi kullandım. Demo videosunu da ajan tarayıcıyı
otomatik kullanarak kaydetti. Hangi klibin ne zaman seçileceği, gerçek öğrenci cümleleri ve son onaylar benim kararlarım. Aynı zamanda her adımı kontrol ederek, hoşuma gitmeyen yerlerde yapay zekâyı
yönlendirerek ve bilmediğim kısımları sorarak projeyi hibrit bir şekilde gerçekleştirdik.

**Ajanın yakaladığım ve düzelttirdiğim hataları:**
1. **Destek klibini kaçırması:** Ajanın yazdığı kural sadece "ruhsal olarak bitti" kalıbını tanıyordu. Ben "beni ruhsal olarak bitirdi"
   yazınca destek klibi (DES01) gelmedi. Bu güvenlik açısından en ciddi hataydı. Kuralları fiilin farklı hâllerini de tanıyacak
   şekilde değiştirttim. "pilim bitti", "ruhen hazırım" gibi zararsız cümlelerin yanlışlıkla destek klibine gitmediğini de test ettirdim.
2. **Kendi testini kolay yazması:** Ajanın yazdığı 29 soruda başarı %100 çıktı, benim gerçek öğrenci diliyle yazdığım 10 soruda %60.
   Ajan farkında olmadan kendi kurallarının anlayacağı kelimeleri seçiyordu. Bu yüzden test setine kendi cümlelerimi ekledim ve
   raporda iki sonucu ayrı ayrı gösterdim.
3. **Sonucu şişirme riski:** Destek klibi hatasını test setinde gördükten sonra düzelttik. Bu, sonucu olduğundan iyi gösterebilirdi.
   Bu yüzden düzeltmeden önceki sonucu ayrı bir dosyada sakladım (`eval_results_v1.json`), düzeltmeyi test setine değil ayrı bir
   geliştirme setine bakarak yaptırdım ve test setini sonradan değiştirilemeyecek şekilde kilitledim (`tests/golden.lock`).
4. **Sıradan arayüz:** Ajanın ilk önerdiği lacivert kartlı tasarım her yerde görülen bir şablon gibiydi. Uygulama ders çalışan
   öğrenciler için olduğundan defter hissi vermesini istedim ve arayüzü "defter sayfası + yapışkan not" şeklinde yeniden yaptırdım.
5. **Kasan demo videosu:** Ajanın ilk kaydettiği videoda baykuş sürekli takılıyordu. Fark edip söyledim; baykuşun olduğu kısım
   orijinal kliplerle yeniden oluşturuldu ve video akıcı hâle geldi.

**Ajana güvenmediğim noktalar:**
- Destek klibinin kurallarını ajanın yazdığı hâliyle kabul etmedim, her birini kendi yazdığım cümlelerle tek tek denedim.
- Testleri de ajan yazdığı için "bütün testler geçti" sonucunu tek başına yeterli saymadım.

**Ajanla ayrıştığım karar:** Ajan başarı oranını yükseltmek için kuralları daha da genişletmeyi önerdi. Kabul etmedim, çünkü o zaman
"pilim bitti" gibi zararsız cümleler de destek klibine gitmeye başlıyordu. Bir öğrenciye gereksiz yere destek mesajı göstermeyi,
ölçümde birkaç puan kaybetmekten daha kötü buldum.

**En önemli dersim:** Kodu ve testi aynı ajan yazınca testler, kullanıcının ne söyleyeceğini değil kodun ne yapabildiğini ölçüyor.
%100 ile %60 arasındaki fark bana bunu gösterdi.

**Sınırlılıklar:**
- Kurallar yazım hatalarını, argoyu ve ironiyi hâlâ kaçırabiliyor.
- Test setindeki 39 sorudan sadece 10'u gerçek öğrenci cümlesi, gerisini ajan yazdı. Genelleme yapmak için bu az.
- Arayüzü gerçek öğrencilerle denemedim.

**Bir dahaki sefere:** Gerçek öğrenci cümlelerini farklı kişilerden işin en başında toplar, test setini baştan kendim yazardım.
