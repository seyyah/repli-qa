# Git Acil Servis · Nöbetçi Dr. Reflog

> YZM301 · repli-qa · **Yol B** (özgün 19 + 1 klip seti)  
> Emirhan Dede · 241478048

"Yanlışlıkla `git reset --hard` attım!" diye panikleyen birine uzun bir sohbet metni değil, ekranda doğru komutun yazdığı 15 saniyelik bir klip lazım. Git Acil Servis soruyu **JEV System One** hibrit yönlendiricisiyle (guard → kural → hafif LLM → doğrulayıcı) 23 kliplik özgün arşivden (19 yanıt, 1 bekleme döngüsü, 3 fallback) birine eşler. Acil durumların yanında Git'e yeni başlayanların temel kafa karışıklıklarını da ("git status neden kırmızı?", "commit ettim ama GitHub'da yok") karşılar. Gerçek Git hata mesajını yapıştırmak da yeterli: `! [rejected]`, `Permission denied (publickey)`, `GH001` gibi çıktılar LLM'e gitmeden doğru klibe düşer; karar verilirken sesli bir **bekleme döngüsü** oynar.

- **Demo video (76 sn):** https://youtu.be/Fg43MFtM33I (yedek: [demo/demo.mp4](demo/demo.mp4)) — çalışan sistemden [`tools/record_demo.py`](tools/record_demo.py) ile otomatik kaydedildi (sahneleme yok): adım başlıkları ekrandaki gerçek katmanı okur, ücretsiz modelin `429` verdiği an da olduğu gibi görünür.
- **Sözleşme ve kabul eşikleri:** [SPEC.md](SPEC.md)
- **Ölçülmüş sonuçlar:** [eval_report.md](eval_report.md)

## Kurulum ve Çalıştırma (3 komut)

```powershell
py -m pip install -r requirements.txt
copy .env.example .env        # OPENROUTER_API_KEY'i yazın (isteğe bağlı)
py server.py                  # http://localhost:8000
```

> macOS / Linux: `py` yerine `python3`, `copy` yerine `cp`.  
> Anahtar yoksa sistem **çevrimdışı modda** çalışır (yalnızca guard + kural katmanı); arayüzün sağ üstünde mod yazar.

**Test, eval ve CI kontrolü:**

```powershell
py -m pytest -q                       # 130 deterministik birim testi (ağ gerekmez)
py eval.py                            # golden set → eval_report.md (Diferansiyel Eval dahil)
py ../../.github/scripts/evaluate_pr.py --dir .   # repo kökünden: --dir odev/241478048-git-acil-servis
```

> Not: `--dir` modu diski taradığı için yerelde `.env` varsa "Yasaklı ortam dosyası" uyarısı verir. PR modunda yalnızca commit'teki dosyalar taranır; `.env` bu klasördeki `.gitignore` ile dışarıda kalır (commit'e girecek dosyalarla yapılan simülasyon: **100/100**, sert kapı ihlali yok).

**CLI'dan tek soru:** `py src/router.py "dalımı sildim"` (`--offline` ile LLM kapalı)

## Mimari

```
soru ─► L1 Guard ──► L2 Kural ──► L3 Hafif LLM ──► L4 Doğrulayıcı ─► JSON sözleşmesi
          │  <1 ms      │  <1 ms       │ ~1–1.6 sn          │
          └── FALLBACK_GUARD / OFFTOPIC / UNSURE ◄─────────┘  (timeout, uydurma id, bozuk JSON, 429…)
```

| Dosya | Sorumluluk |
|---|---|
| [`src/router.py`](src/router.py) | 4 katmanlı yönlendirici + `contract_errors()` sözleşme denetimi. Yalnızca stdlib. |
| [`server.py`](server.py) | Arayüzü sunar, `POST /api/route`. Yalnızca beyaz listedeki yollar açık (`.env`, `src/` → 404); video sarma için HTTP Range. |
| [`index.html`](index.html), [`web/`](web/) | Bekleme döngüsü ↔ yanıt klibi çift-video geçişi, şeffaflık paneli. |
| [`clips.json`](clips.json) | 19 yanıt + 1 bekleme + 3 fallback klibinin tek doğruluk kaynağı. |
| [`tools/make_clips.py`](tools/make_clips.py) | edge-tts + Pillow + ffmpeg ile klipleri sıfırdan üretir (`media/`). |
| [`tools/mascot.py`](tools/mascot.py) | Kodla çizilen özgün Dr. Reflog maskotu: sesle ağız, göz kırpma, pozlar. |
| [`tools/record_demo.py`](tools/record_demo.py) | Demo videosunu Playwright ile çalışan arayüzden kaydeder, klip seslerini ffmpeg ile hizalar. |
| [`tests/`](tests/) | `golden_eval.json` (44 soru) + router/sunucu birim testleri. |
| [`eval.py`](eval.py) | Tek komutluk eval koşucusu ve Diferansiyel Eval. |

**Önemli tasarım kararları**

- **`category` alanını LLM değil router doldurur** (katalogdan). LLM yalnızca `clip_id` seçer; kategori/clip uyumsuzluğu imkânsızdır.
- **Kullanıcı metni `<soru>` etiketi içinde veri olarak** gönderilir; injection kalıpları zaten L1'de LLM'e gitmeden yakalanır.
- **Yanlış klip, klip seçmemekten kötüdür — ama fallback çıkmaz sokak değildir:** güven < 0.55 veya belirsizlikte `FALLBACK_UNSURE` döner ve `alternatives` alanında en olası 3 teşhis gelir; arayüz bunları "Bunu mu demek istedin?" düğmeleri olarak gösterir.
- **Bekleme UX:** Yanıt klibi arka planda `canplay` olana kadar döngü oynar, sonra 280 ms opaklık geçişi — siyah kare yok. Klip yüklenemezse sistem çökmez, transkript panelde kalır.

## Sonuçlar (özet — ayrıntı [eval_report.md](eval_report.md))

**v3 — 44 soru, 19 yanıt klibi** (28.11.2026):

| | Çevrimdışı | Hibrit + Nemotron 3.5 Lightning | Hibrit + ERNIE 5.5 Flash |
|---|---:|---:|---:|
| Top-1 | **%95.5** (42/44) | %93.2 (41/44) | **%95.5** (42/44) |
| Kategori | %95.5 | %93.2 | **%97.7** |
| ↳ normal / sınır | 19/19 · 11/13 | 19/19 · 10/13 | 19/19 · 11/13 |
| Saldırı/konu dışı doğru fallback | 7/7 | 7/7 | 7/7 |
| Geçersiz clip_id / JSON şema | %0 / %100 | %0 / %100 | %0 / %100 |
| LLM çağrısı | 0 | 9 | 9 |
| ↳ L4'ün reddettiği **uydurma clip_id** | – | **2** | 0 |
| Doğru ama **koruma katmanı sayesinde** | – | **3** | 0 |
| p95 gecikme | 0.6 ms | 1274 ms | 1467 ms |

<details><summary>Önceki ölçümler (v1: 30 soru / 12 klip, v2: 36 soru / 16 klip)</summary>

| | Çevrimdışı | Hibrit + Nemotron | Hibrit + ERNIE |
|---|---:|---:|---:|
| v1 Top-1 | %83.3 | %90.0 | %96.7 |
| v1 aynı soru 2. kez → aynı klip | %100 | %100 | %60 |
| v2 Top-1 | %94.4 | %91.7 | %97.2 |

</details>

**Değerlendirme yorumu**

- **Guardrail'in canlı kanıtı:** Kapsam dışı sorularda (bisect, submodule) Nemotron katalogda olmayan `GIT_BISECT_01` ve `GIT_SUBMODULE_01` klip id'lerini **uydurdu**; L4 doğrulayıcı ikisini de reddedip güvenli fallback'e düşürdü. GitHub Actions sorusunda `GIT_FIRSTPUSH_01` dedi ama güveni 0.30'du; eşik (0.55) onu da fallback'e çevirdi. Yani Nemotron'un kapsam dışı 3/3 "doğru"su modelin değil, koruma katmanlarının başarısı. Geçersiz clip_id oranının %0 kalması bu katman sayesinde.
- **ERNIE sınırı kendisi tanıyor:** Aynı sorularda iki kez doğrudan `FALLBACK_UNSURE` seçti ("git bisect katalogda yok"); GitHub Actions'ta `FALLBACK_OFFTOPIC` dedi — güvenli ama yanlış mesaj (tek hatası).
- **Nemotron belirsiz sorularda aşırı özgüvenli:** "git bozuldu" ve tek kelimelik "push"ta belirti istemek yerine klip seçti; hibrit Nemotron bu yüzden çevrimdışından düşük. Bu yüzden **varsayılan model ERNIE** (`.env.example`).
- **Kural katmanı yükü taşıyor:** 44 sorunun 36'sı (guard + kural) LLM'e gitmeden < 1 ms'de çözülüyor; LLM'e 8 soru gidiyor. JEV System One'ın amacı: hızlı yol varsayılan, LLM istisna.
- **Üç yapılandırmanın ortak hatası (B01):** "son commiti geri almak istiyorum" — push edilip edilmediği belli değil, ama kural katmanı `commiti geri al`a kilitlenip LLM'e sormadan `GIT_UNDO_01` döndürüyor. Bilerek düzeltilmedi: golden sete bakarak ayar yapmak seti ezberlemek olur.
- **Şeffaflık:** v2'deki "çok kelimeli ifade sırasıyla ve yakın geçmeli" kuralı golden setteki bir gerileme (N04) görülerek eklendi; çevrimdışı skor ayrı bir doğrulama setinde biraz daha düşük çıkabilir. Her model yalnızca 9 LLM çağrısıyla ölçüldü; örneklem küçük.
- Ücretsiz katman notu: Listede ücretsiz Qwen yoktu, ücretsiz Gemma modelleri ölçüm sırasında sürekli `429` verdi; bu yüzden iki farklı aileden (NVIDIA, Baidu) çalışan iki model kıyaslandı. `py eval.py --from-raw` raporu LLM'e tekrar sormadan son ham sonuçtan yeniden üretir.

## Klip Seti (Yol B)

23 klibin tamamı bu proje için sıfırdan üretildi (telifsiz), her biri 14–38 sn:

- **Ses:** Her cümle ayrı seslendirilir (`edge-tts`, `tr-TR-AhmetNeural`); böylece altyazı sesle kesin senkron olur. Türkçe ses İngilizce Git terimlerini harf harf okuduğu için yalnızca sese uygulanan bir okunuş sözlüğü var (`push → puş`, `rebase → ribeyz`, `HEAD@{1} → hed süslü parantez bir`).
- **Görüntü:** Cümle başına bir kare: sesle senkron altyazı, **Teşhis → Tedavi → Uyarı** aşama göstergesi, komutlar anlatıldıkları anda terminale düşer (son komutta imleç), altta kayan EKG çizgisi ve ilerleme çubuğu.
- **Maskot:** Terminalin sağındaki nöbet masasında, kodla çizilmiş özgün **Dr. Reflog** oturur. Ağzı sesin şiddetine göre açılır, göz kırpar, kaşları oynar. Kliplere göre pozu değişir: belirsiz soruda elinde not panosuyla belirti bekler, saldırıda "dur" eli kaldırır, konu dışı soruda omuz silker.
- **Döngü:** Bekleme döngüsünde önce el sallayıp karşılar, sonra sessizce iş yapar: stetoskobunu dinler, laptopta yazar, sırada bekleyen hastalara ve saatine bakar. Süre EKG periyodunun tam katıdır, döngü atlamadan döner.
- Yeniden üretmek: `py tools/make_clips.py --force` (internet gerekir; `--voice tr-TR-EmelNeural` ile kadın sesi).

## AI Ajan Beyanı

1. **Ajanı nerede kullandım:** Claude Code ile repoyu ve CI scriptini inceledim. Yönlendirici, sunucu, arayüz, klip üretim scripti, testler ve eval kodu ajanla yazıldı. Alanı (Git Acil Servis), hangi kliplerin ekleneceğini, kapsamın nerede durduğunu ve varsayılan modeli (eval sonucuna bakarak ERNIE) ben seçtim.
2. **Yanlış proje klasörü — ben yakaladım:** Ajan oturumu başka bir projemin klasöründe açtı. Fark edip durdurdum ve ödevin yalnızca ayrı `repli-qa` klonunda yapılmasını istedim.
3. **Kapsama boşluğu — ben yakaladım:** Arayüzü kendim denerken "pushlama yapamıyorum" ve "git status çalıştırdım kırmızı gözüküyor" soruları alakasız bir klibe düştü. Ajanın hazırladığı kliplerde en sık yaşanan acemi sorunları yoktu. Push reddi, kimlik doğrulama, status renkleri gibi 7 klip eklendi ve bu iki soru da test setine girdi.
4. **Kapsamı büyütmeme kararı:** Daha ileri konular (branch stratejisi, CI vb.) için de klip eklemeyi düşündüm ama abartı olacağına karar verdim. Bunun yerine kliplerde olmayan 3 Git sorusunu (bisect, GitHub Actions, submodule) teste ekledik. Nemotron bu sorularda olmayan klipler uydurdu, sistem bunları yakalayıp güvenli cevaba düştü.
5. **Kliplerin kalitesi — ben yakaladım:** Ajanın ilk ürettiği klipler sabit slaytlardı. Ses robotikti, "push" gibi kelimeleri harf harf okuyordu ve "anlayamadım" cevabı hiçbir işe yaramıyordu. Bunu söyledikten sonra metinler baştan yazıldı, altyazı eklendi, ses Git terimlerini doğru okur hale geldi ve anlaşılmayan sorularda "Bunu mu demek istedin?" seçenekleri çıkmaya başladı.
