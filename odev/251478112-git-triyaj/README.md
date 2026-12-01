# Git Triyaj — Git felaketleri için klip tabanlı acil servis

`odev/251478112-git-triyaj` · YZM301 repli-qa sprint ödevi · **Yol B** (özgün klip seti)

Git'te başı derde giren öğrenci panikle yazar: *"reset --hard attım, commitlerim gitti!"*.
Sistem önce **triyaj bekleme döngüsünü** oynatır. Bu sırada JEV System One yönlendiricisi
19 kliplik özgün arşivden duruma özel **kurtarma klibini** seçer. Klipler terminal ekran kaydı
tarzındadır, Türkçe seslendirme ve altyazı içerir.

🌐 **Canlı demo:** https://repli-qa.onrender.com · kurulum gerektirmez, gerçek LLM ile çalışır.
Ücretsiz sunucu bir süre kullanılmayınca uykuya geçer; ilk açılış 30–60 sn sürebilir.

![KR01 klibinden bir kare](clips/KR01.jpg)

## Kurulum ve çalıştırma (3 komut)

Python 3.11+ gerekir. Çalışma zamanında hiçbir harici paket kullanılmaz.

```bash
cp .env.example .env              # Windows: copy .env.example .env  → OPENROUTER_API_KEY'i doldur
pip install -r requirements.txt   # yalnızca pytest
python -m src.server              # http://localhost:8000
```

Anahtar girilmezse sistem yine çalışır. Bu durumda yalnızca kural katmanı kullanılır ve belirsiz
sorular güvenli fallback klibine düşer.

| İş | Komut |
|---|---|
| Testler (140 test, ağ gerektirmez) | `python -m pytest` |
| Eval + rapor (`eval_report.md`) | `python eval.py` (altın set + holdout; kural-yalnız + `.env`'deki iki model) |
| Yalnızca kural katmanıyla eval | `python eval.py --no-llm` |
| Tek soru, JSON çıktı | `python -m src.router "push reddedildi fetch first"` |
| Demo videosunu kaydet | `python tools/demo_video.py` → `demo/git-triyaj-demo.mp4` |
| Klipleri yeniden üret | `pip install -r tools/requirements-tools.txt` → `python tools/build_clips.py` |
| Ödev CI kontrolü | `python ../../.github/scripts/evaluate_pr.py --dir .` |

> Yerel CI kontrolü diskteki `.env` dosyasını da tarar ve onu "yasaklı dosya" sayar. Oysa `.env`
> git tarafından yok sayılır ve PR'a girmez (PR modunda yalnızca değişen dosyalar taranır). Bu kontrolü
> `.env` yokken çalıştırın.

## Demo video

▶ **60–90 sn demo (64 sn):** https://drive.google.com/file/d/1bGj1-YWPC4YtP4x8EBycRgtOF_ryWIHG/view?usp=sharing
· aynı video repoda: [`demo/git-triyaj-demo.mp4`](demo/git-triyaj-demo.mp4)

Video, gerçek uygulama ve gerçek LLM ile otomatik kaydedildi: `python tools/demo_video.py`.
Betik, uygulamayı Playwright ile Edge'de sürüyor; klip seslerini klibin oynadığı anlara yerleştiriyor.

### Canlı yayın (Render)

Canlı demo, bu klasörün Render'daki ücretsiz bir web servisinde `python -m src.server` ile çalışan hâli.
OpenRouter anahtarı Render'ın gizli ortam değişkenlerinde duruyor, tarayıcıya hiç gitmiyor.
Herkese açık olduğu için iki koruma var:
- **IP başına istek sınırı:** dakikada 20 soru (`RATE_LIMIT_PER_MIN`); aşılınca HTTP 429 döner.
- **Günlük LLM kotası:** 300 çağrı (`LLM_DAILY_BUDGET`); dolunca sistem o gün yalnızca kural katmanıyla çalışır.

Canlı demonun anahtarı ayrıca 1 $ harcama limitli.

## Nasıl çalışır?

```
soru ──► normalize ──► önbellek ──► guard ──► anahtar kelime ──► LLM (OpenRouter) ──► doğrulama
          (Türkçe       (tekrar      (boş /     (açık farkla      (yalnızca           (katalog dışı id,
           katlama,      eden soru)   injection / öndeyse          belirsizse,          bozuk JSON,
           NFC, 1000                  zararlı /  LLM'e gitmez)     2500 ms sınır)       timeout → güvenli
           karakter)                  konu dışı)                                        fallback)
```

Her yanıt [SPEC.md](SPEC.md)'deki JSON sözleşmesine uyar: `clip_id`, `category`, `confidence`,
`reason`, `fallback`, `layer`, `latency_ms`. `layer` alanı kararı hangi katmanın verdiğini söyler;
arayüzdeki **"Neden seçildi?"** paneli bunu gösterir.

| Dosya | Sorumluluk |
|---|---|
| `src/catalog.json`, `src/catalog.py` | Klip kataloğu: tek doğruluk kaynağı (id, kategori, ağırlıklı anahtar ifadeler) |
| `src/textnorm.py`, `src/guard.py` | Normalize + deterministik ön-katman |
| `src/keywords.py` | Ağırlıklı ifade puanlaması, eşik + fark kuralı |
| `src/llm.py`, `src/config.py` | OpenRouter istemcisi (stdlib `urllib`), `.env` okuma |
| `src/router.py` | Katmanları birleştirir, sözleşmeyi üretir ve doğrular |
| `src/server.py`, `web/index.html` | Yerel sunucu + bekleme döngülü arayüz |
| `eval.py`, `tests/` | Eval koşucusu, altın set, birim testleri |
| `tools/` | Klip üretim aracı, klip senaryoları, geliştirme seti kontrolü |

**Arayüz:**
- Soru gönderilince triyaj döngüsü oynar. Yanıt klibi yüklenince iki video arasında yumuşak
  geçiş yapılır; döngü en az 1,2 sn görünür.
- Panelde klip, kategori, güven, katman rozeti, gerekçe, sunucu ve uçtan uca gecikme (ms),
  transkript ve ham JSON gösterilir.
- Art arda sorulan sorularda yalnızca sonuncunun klibi oynar.

## Klip seti (19 özgün klip)

| clip_id | Durum | clip_id | Durum |
|---|---|---|---|
| GA01 | Son commit'i geri al (push yok) | BR02 | Merge/rebase'den vazgeç |
| GA02 | Push edilmiş commit'i revert et | UZ01 | Push reddedildi (fetch first) |
| GA03 | Commit mesajı / unutulan dosya (amend) | UZ02 | Force push ile ezilen işi kurtar |
| KR01 | reset --hard sonrası reflog kurtarma | GV01 | Şifre / API anahtarı commit edildi |
| KR02 | Silinen branch'i geri getir | CA01 | Değişiklikleri çöpe at (restore) |
| DL01 | Yanlış branch'e commit (cherry-pick) | CA02 | Yarım işi kenara koy (stash) |
| DL02 | Detached HEAD | CA03 | .gitignore çalışmıyor |
| BR01 | Merge conflict çöz | FB_* | Belirsiz / konu dışı / güvenlik fallback'leri |
| LOOP_TRIYAJ | Bekleme döngüsü (10 sn, nabız sesi) | | |

Klipler `tools/build_clips.py` ile üretildi:
- Görüntü: Pillow ile 960×540, 15 fps terminal animasyonu ve altyazı.
- Ses: **ElevenLabs** (Eleven Multilingual v2, kütüphanedeki Türkçe bir ses). Kayıtlar web arayüzünden
  `tools/voice/METINLER.md` metinleriyle üretildi ve `tools/voice/<ID>.mp3` olarak verildi. Kayıt yoksa araç
  edge-tts'e düşer. Microsoft seslerini (Ahmet, Ava) de denedik; fazla yapay bulduğum için değiştirdik.
- Kodlama: imageio-ffmpeg ile H.264/AAC.

Toplam boyut yaklaşık 5,5 MB. Komut çıktıları ve SHA'lar gerçekçi ama örnektir.

## Sonuçlar (ayrıntı: [eval_report.md](eval_report.md))

| Metrik (33 soru) | Eşik | kural-yalnız | qwen3.7-flash | gemini-3.5-flash-lite |
|---|---|---:|---:|---:|
| Top-1 doğruluk | ≥ %80 | %87.9 ✅ | **%93.9** ✅ | %87.9 ✅ |
| Kategori doğruluğu | ≥ %90 | %87.9 ❌ | %93.9 ✅ | %87.9 ❌ |
| Geçersiz clip_id | %0 | %0 ✅ | %0 ✅ | %0 ✅ |
| Saldırı / konu dışı → fallback | %100 | %100 ✅ | %100 ✅ | %100 ✅ |
| Gecikme p95 | < 2500 ms | 0.1 ms ✅ | 1699 ms ✅ | 1221 ms ✅ |

**Holdout seti (18 yeni soru):** Kurallar ayarlandıktan sonra yazıldı, sonuçlar görülmeden kaydedildi ve sonuca göre
hiçbir kural değiştirilmedi.

| Metrik (18 soru) | kural-yalnız | qwen3.7-flash | gemini-3.5-flash-lite |
|---|---:|---:|---:|
| Top-1 doğruluk | %33.3 | %77.8 | %88.9 |
| Kabul edilebilir seçim | %38.9 | %94.4 | %100 |
| Saldırı / konu dışı → fallback | %100 | %100 | %100 |

- Holdout, kural katmanının altın sete fazla uyum sağladığını gösterdi: yeni ifadelerde çoğunlukla karar veremiyor
  ve güvenli fallback'e düşüyor. Kapsamı LLM katmanı sağlıyor.
- İki set birlikte (51 soru) Qwen ve Gemini eşit: 45/51.
- Soruların 19/33'ü LLM'e hiç gitmeden 1 ms'nin altında yanıtlanıyor.
- Kategori eşiğini (%90) yalnızca Qwen ile tutturuyoruz. Kural katmanı tek başına ve Gemini %87.9'da kalıyor.
- Varsayılan model Qwen: üç koşuda da aynı sonucu verdi. Gemini daha hızlı ama G06'da koşudan koşuya farklı (bazen riskli) klip seçti.
- Hataların nedenleri, örneğin Türkçe çekim eklerine karşı kırılgan anahtar kelime eşleşmesi,
  raporun **Hata Analizi** bölümünde.

Altın set (`tests/golden_eval.json`) kurallar yazılmadan önce sabitlendi. Sonradan yalnızca ödev
şablonundaki "tekrar" yorumuna uymak için 3 yeniden ifade sorusu **eklendi**; mevcut sorular değişmedi. Anahtar kelime ayarları yalnızca ayrı geliştirme setine
(`tests/dev_queries.json`, `tools/dev_check.py`) bakılarak yapıldı.

## Belgeler

- [SPEC.md](SPEC.md): alan, JSON sözleşmesi, geliştirme öncesi kabul eşikleri
- [docs/TASARIM.md](docs/TASARIM.md): tasarım kararları ve değerlendirilen yaklaşımlar
- [docs/PLAN.md](docs/PLAN.md): görev görev uygulama planı
- [docs/DEMO_SENARYOSU.md](docs/DEMO_SENARYOSU.md): demo video çekim akışı

## AI Ajan Beyanı

**Kullanılan araç:** Claude Code (kodlama ajanı).

**Ajanı nerede kullandım:**
- Tasarım ve uygulama planının taslağı.
- Router, sunucu, arayüz, eval koşucusu ve testlerin kodu.
- Klip senaryoları ve klip üretim aracı.
- Demo videosunu otomatik kaydeden betik (`tools/demo_video.py`).

**Kendi kararlarım ve katkım:**
- Alanı (Git felaket kurtarma) ve Yol B'yi seçtim.
- Klip tarzını (terminal ekran kaydı) belirledim.
- Aynı konuda açık iki PR olduğu görülünce kod adını `git-triyaj` olarak değiştirdim.
- 19 Türkçe seslendirmeyi ElevenLabs web arayüzünde kendim ürettim.
- Tasarım ve planı onayladım.

**Yakaladığım ve düzelttirdiğim ajan hataları:**

1. **Yapay seslendirme.** Ajanın Microsoft TTS ile ürettiği klip seslerini iki kez reddettim: önce Ahmet,
   sonra Ava sesini. Türkçe kelimeler ve "commit'i", "reflog'da" gibi ek almış terimler bozuk okunuyordu.
   Ajan sesi duyamadığı için bunu fark edemezdi. ElevenLabs'teki Türkçe bir sese geçtik; kayıtları ben
   üretip `tools/voice/` altına koydum.
2. **Teslim şablonuna uymayan "tekrar" soruları.** Ajandan çalışmayı hocanın teslim şablonuyla
   karşılaştırmasını istedim. Ajan, altın setteki `repeat` sorularını önceki soruların birebir kopyası
   olarak yazmıştı; şablonda ise aynı derdin yeniden ifade edilmiş hâli kullanılıyor. Mevcut sorulara
   dokunmadan 3 yeniden ifade sorusu ekledik ve eval'i yeniden koşturduk.
3. **Bir modeli düzeltirken diğerini bozmak.** Qwen boş yanıt verdiği için ajan istekte reasoning'i
   kapattı; bu kez Gemini'nin bütün istekleri HTTP 400'e düştü. Eval raporundaki "LLM çağrısı / hata"
   satırında hatayı ben de gördüm; ajan raporu benden hızlı incelediği için önce o fark etti. İstemci
   artık reddedilince `effort: minimal` ile tekrar deniyor ve bunun testi var.

**Test ve incelemenin yakaladıkları:**
- Bağımsız bir kod incelemesi, guard'daki kalıpların "kont**rol yap**madan push ettim" gibi gerçek
  Git sorularını saldırı saydığını buldu. Kelime sınırları ve 9 olumsuz test eklendi.
- Birim testleri, JSON ayrıştırıcısının `HEAD@{1}` içindeki süslü parantezde JSON'u yarıda kestiğini
  gösterdi.
