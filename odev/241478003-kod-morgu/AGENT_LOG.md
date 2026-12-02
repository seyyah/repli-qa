# AGENT_LOG — Kod Morgu geliştirme kaydı

Kodlama ajanı (Claude) ile çalışılırken alınan kararlar ve yakalanan hatalar. README'deki "AI Ajan Beyanı" bu kayda dayanır.

## Kararlar (öğrenci)

| Karar | Seçim |
|---|---|
| Yol | **Yol B**: kendi alanı + kendi klip seti |
| Alan / karakter | **Kod Morgu / Dr. Otopsi** (ajanın önerdiği 4 aday arasından) |
| Ek metrik | Doğru reddetme oranı + yanlış reddetme oranı |
| Klip üretimi | Konuşan karakter + Edge doğal kadın sesi |
| Karakter görseli | Öğrenci, ajanın çizdiği karakteri beğenmedi; kendisinden ilham alarak Gemini ile 4 görsel üretti (taban + 2 ağız + kapalı göz) |

## Kronoloji

1. **Keşif:** Referans şablon (`000000000-hackertubes-ornek`), `examples/akademi-lab` (Recep Abiye Sor, 100 klip / 13 kategori) ve `.github/scripts/evaluate_pr.py` okundu. Bulgu: bot golden set'te `type` alanında en az 3 farklı değer ve 25+ soru arıyor; şablon Python.
2. **Eval-first:** `SPEC.md` (eşikler) ve `tests/golden_eval.json` (30 soru) yönlendiriciden **önce** yazılıp donduruldu.
3. **Klipler:** `tools/gen_clips.py` ile 17 klip (ffmpeg + espeak-ng/MBROLA Türkçe).
4. **Yönlendirici:** Kural → önbellek → LLM → fallback. LLM çağrısı bir iş parçacığında süre sınırıyla koşuyor; her hata `FALLBACK_01`'e düşüyor.
5. **İlk eval (yalnızca kurallar):** 5 hata. 3'ü gerçek hata (aşağıda), 2'si belirsiz soru (B04, B05) → bilerek düzeltilmedi.
6. **Arayüz:** İki video elemanıyla çapraz geçiş. Ekran görüntüsüyle kontrol edildi; yanıltıcı gecikme metriği düzeltildi.
7. **Birim testleri:** 30 test, LLM sahte fonksiyonlarla taklit edildi (ağsız).
9. **Öğrenci geri bildirimi → karakter ve ses:** Öğrenci ilk kliplerde sesin çok kötü olduğunu ve karakter olmadığını söyledi. Hazır bir film karakteri önerisi telif ve Yol B özgünlüğü nedeniyle reddedildi; yerine ajan özgün bir çizgi karakter çizdi (sonra kaldırıldı, bkz. madde 10). Üretici yeniden yazıldı: sese göre ağız animasyonu, göz kırpma, morg arka planı, Edge doğal Türkçe ses, sistemde ffmpeg gerektirmeyen kurulum (`imageio-ffmpeg`).
10. **Öğrencinin kendi karakteri:** Öğrenci ajanın çizdiği karakteri beğenmedi ve önce hazır bir film karakteri önerdi (telif nedeniyle kullanılmadı). Sonra kendisinden ilham alarak Gemini ile bir doktor görseli üretti; ajanın önerisiyle görseli morg arka planına taşıyıp ağız/göz varyasyonlarını da üretti. Ajan, varyasyonlar arasında görselin geneline yayılmış küçük piksel farkları ölçtü (tam görsel değişse titreme olurdu) ve yalnızca ağız/göz bölgelerini yumuşak maskeyle birleştirdi. Ses Edge kadın sesine geçti; ajanın çizdiği eski karakter dosyaları silindi.
11. **Windows'ta ses scripti çöktü:** Öğrencinin bilgisayarında Edge ses servisi 5 klipten sonra bağlantıyı kesti; script Windows'ta olmayan espeak'e geçmeye çalışıp durdu. Öğrenci hata çıktısını iletti → artan beklemeli tekrar deneme, başarısız klibi atlama ve `klipler/voices.json` ile kaldığı yerden devam eklendi.
12. **Video kontrolleri ve sağlamlaştırma:** Öğrencinin isteğiyle duraklat/devam, baştan, sessiz ve ses seviyesi eklendi. Ajanın testinde çalışan sayfa öğrencinin bilgisayarında "inceliyor"da takıldı (neden uzaktan tespit edilemedi). Sayfa sağlamlaştırıldı: hiçbir hata kilidi açık bırakmaz, klip listesi/video yüklenemezse ya da sayfa dosyadan açılırsa neden ekranda yazılır. Bu sırada testle bir ajan hatası daha yakalandı: eski klibin hata dinleyicisi temizlenmediği için sağlam bir video da "açılamadı" diye raporlanıyordu.
13. **LLM eval hazırlığı:** Varsayılan modeller OpenRouter ücretsiz modellerine çevrildi (günde 50 / dakikada 20 istek sınırı). eval.py'ye anahtar/model ön kontrolü, ücretsiz modeller için istek aralıklandırma, `--list-free` ve rapora "LLM hata sayısı" eklendi.
14. **İlk LLM eval'i bir tasarım hatası yakaladı:** Öğrencinin bilgisayarında ilk LLM koşusu (qwen-2.5-7b:free artık yok → 404; gemma-4-31b:free yoğun → 429; nemotron-3.5-lightning:free çalıştı) Top-1 %63.3 verdi, kural modu %93.3'tü. 12 soruda LLM 2.5 sn içinde yanıt vermedi ya da JSON döndürmedi; ilk tasarım bu durumda her zaman FALLBACK_01'e gittiği için kuralların doğru zayıf eşleşmeleri de kayboluyordu. Düzeltme: LLM başarısızsa zayıf kural adayı kullanılır (SPEC §4 [*]), max_tokens 150→400. Kabul eşikleri değiştirilmedi. Regresyon testleri: `test_llm_failure_uses_weak_keyword_candidate`, `test_llm_choosing_fallback_is_respected`.
15. **LLM JSON vermiyordu:** 15 sn sınırla da hold-out'ta 10 LLM hatası sürdü → sorun hız değil format. `reasoning` alanı okunuyor, metindeki tek geçerli clip_id kabul ediliyor, ham yanıt rapora yazılıyor. Ölçüm sonuçları eval_report.md §4'te.
8. **Hold-out set:** 15 yeni soru, kurallar sabitken tek koşu → Top-1 %26.7. Kural değiştirilmedi; rapora yazıldı.

## Yakalanan ajan hataları

| # | Hata | Nasıl yakalandı | Düzeltme | Test |
|---|---|---|---|---|
| 1 | Aksan katlama: "dönüyor" = "donuyor" | Golden eval N09 | Çakışan kelimeler çıkarıldı | `test_regression_donuyor_vs_donuyor` |
| 2 | Eşitlikte katalog sırası kazanıyor | Golden eval N08 | Özgül > genel > uzun kelime | — |
| 3 | 2'nin ilk düzeltmesi N04'ü bozdu | Golden eval yeniden koşu | Genel klip eşitlikte geri çekildi | `test_regression_generic_clip_loses_ties` |
| 4 | "kilit" ≠ "kilidini" (ünsüz yumuşaması) | Golden eval N08 | `kilid` anahtar kelimesi | — |
| 5 | Uçtan uca gecikme yapay 700 ms'yi sayıyordu | Arayüz ekran görüntüsü | Ölçüm karar anında alınıyor | — |
| 6 | Eval raporu 0/0'ı "kaldı" yazıyordu | Hold-out raporu | "uygulanamaz" durumu | — |
| 7 | Sunucu `.env` dosyasını sunabilirdi (SimpleHTTPRequestHandler varsayılanı) | Tasarım incelemesi | İzin listesi: yalnızca `index.html`, `clips.json`, `klipler/` | Elle: `curl /.env → 404` |

## Bilinen sınırlamalar

- LLM katmanı bu ortamda ölçülemedi (OpenRouter erişimi yoktu).
- Kural katmanı görülmemiş ifadelerde zayıf (%26.7).
- Repodaki klipler geliştirme ortamında üretildiği için çevrimdışı espeak sesiyle; doğal Edge sesi öğrencinin bilgisayarında `python tools/gen_clips.py --force` ile üretilmeli (geliştirme ortamından Microsoft ses servisine erişim yoktu, bu yol orada test edilemedi).
