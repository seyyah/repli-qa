# Git Acil Servis (`251478044-git-acil-servis`)

Git ile başı derde giren öğrenci panikle sorununu yazar (*"yanlışlıkla git reset --hard attım"*); sistem hemen sesli bir **bekleme döngüsü** oynatır, arka planda soruyu sınıflandırır ve 12 kurtarma klibinden en uygununu kesintisiz bir geçişle oynatır. Yönlendirme önce deterministik kurallarla (boş girdi, prompt injection, uzunluk, anahtar kelime) yapılır, karar verilemezse hafif bir LLM'e (OpenRouter) sorulur; LLM çıktısı kesin bir JSON sözleşmesine göre doğrulanır ve şüpheli her durumda güvenli bir sistem klibine düşülür. Ayrıntılı sözleşme ve kabul eşikleri: [SPEC.md](SPEC.md).

## Mimari

```mermaid
flowchart LR
    U[Kullanıcı sorusu] --> V12{V1/V2/V3<br/>boş · injection · uzunluk}
    V12 -- eşleşti --> SYS[SYS-WELCOME / SYS-OFFTOPIC]
    V12 -- geçti --> KW{V4 + anahtar kelime<br/>katmanı}
    KW -- net karar --> C[İçerik klibi GA01-GA12]
    KW -- karar yok --> LLM[LLM · OpenRouter<br/>temperature=0, 2 sn]
    LLM --> VAL{Doğrulama V4-V8<br/>katalog, JSON, confidence}
    VAL -- geçerli --> C
    VAL -- geçersiz / timeout / düşük güven --> FB[SYS-UNSURE fallback]
    SYS --> UI
    C --> UI
    FB --> UI
    UI[Arayüz: SYS-LOOP bekleme döngüsü ≥700 ms → crossfade → klip]
```

```
soru ─► V1/V2/V3 ─► V4 + anahtar kelime ─► LLM ─► doğrulama / fallback ─► arayüz (bekleme döngüsü → klip)
           │                 │                          │
           └─ SYS-WELCOME / SYS-OFFTOPIC                 └─ SYS-UNSURE (fallback=true)
```

## Kurulum (3 komut)

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python server.py
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python server.py
```

Tarayıcıda **http://127.0.0.1:8000** adresini aç ve "Acil Servise Gir" butonuna tıkla. Sunucu yalnızca `127.0.0.1` adresinde dinler.

**LLM (isteğe bağlı):** API anahtarı olmadan da uygulama **kural modunda** çalışır (Katman 1'in karar veremediği sorular `SYS-UNSURE`'a düşer). LLM'i açmak için `.env.example`'ı kopyalayıp anahtarı yaz:

```powershell
copy .env.example .env      # macOS/Linux: cp .env.example .env
```

Ortam dosyası sırası: `--env-file <yol>` > klasördeki `.env` > `%USERPROFILE%\repli-qa.env` (macOS/Linux: `~/repli-qa.env`). Sunucu ve eval yalnızca kullanılan dosyanın **yolunu** loglar, içeriğini asla. `.env` dosyaları `.gitignore`'dadır; repoda yalnızca `.env.example` bulunur.

## Test ve Eval

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\python eval.py --mode rules
.venv\Scripts\python eval.py --mode llm --model <openrouter-model-id>
.venv\Scripts\python eval.py --mode llm-only --model <openrouter-model-id>
.venv\Scripts\python eval.py --report-only
```

- `rules`: yalnızca deterministik Katman 1. `llm`: sistemin kendisi (kural + LLM hibrit). `llm-only`: V1–V3 güvenlik kuralları + her soru LLM'e (iki modeli aynı sette kıyaslayan diferansiyel eval).
- `--estimate` yalnızca gidecek istek sayısını gösterir. 429 gelirse üstel beklemeyle en fazla 3 yeniden deneme yapılır; limit dolarsa kalan sorular "ölçülemedi" olarak işaretlenir. Sonuçlar `eval_results_<mode>_<model>.json` dosyasına soru soru yazılır, yarıda kalan koşu aynı komutla kaldığı yerden devam eder.
- Rapor ([eval_report.md](eval_report.md)) klasördeki tüm sonuç dosyalarından üretilir.

## Klip Üretimi (Yol B: 12 içerik klibi + bekleme döngüsü)

```powershell
pip install -r tools/requirements-media.txt      # edge-tts, Pillow (uygulamadan ayrı)
python tools/make_clips.py                        # tüm klipler
python tools/make_clips.py --only GA05,SYS-LOOP   # yalnızca seçilenler
```

- `tools/make_clips.py` sesi, kareleri (üst bant, terminal kutusu = `screen_commands`, altyazı) ve ffmpeg birleştirmesini tek komutla yapar; ffmpeg/ffprobe PATH'te olmalıdır. Ölçülen süre `catalog.json`'a `duration_s` olarak yazılır.
- **Okunuş sözlüğü:** `tools/pronunciation.json` yalnızca TTS'e giden metne uygulanır (katalogdaki transkript değişmez). Sözlük tek geçişte uygulandığı için bir kaydın çıktısında İngilizce kelime kalırsa bir daha çevrilmez; `tests/test_media.py` her klipte sözlük sonrası metinde `force`, `with`, `lease`, `cached`, `show` vb. kalmadığını denetleyen bir regresyon testi içerir.
- **Kendi sesin:** `clips/voice_src/<clip_id>.wav` (veya `.mp3` / `.m4a`) koyarsan o klip TTS yerine senin kaydınla üretilir. Bu klasör `.gitignore`'dadır; ham kayıtlar commit edilmez.
- **Windows uzun yol notu:** Proje çok derin bir klasördeyse Pillow'un DLL'i "dosya adı çok uzun" hatasıyla yüklenemez. Üretim için kısa bir yolda ayrı bir ortam kur (ör. `python -m venv C:\gas-media` ve `C:\gas-media\Scripts\pip install -r tools\requirements-media.txt`), betiği o ortamın Python'ıyla çalıştır. Git için `git config core.longpaths true` önerilir.

## Ölçülmüş Sonuçlar

Ayrıntılar, eşik tablosu, diferansiyel eval ve hata analizi: **[eval_report.md](eval_report.md)**.

LLM koşuları ücretsiz modellerle ve 15 sn zaman aşımıyla yapıldı; her LLM koşusu **(a)** model kalitesi ve **(b)** SPEC'teki 2 sn zaman aşımının aynı ham sonuçlara uygulandığı sistem davranışı olarak iki satırda verilir. Kabul eşikleri (b)'ye göre değerlendirilir; ölçülemeyen soru içeren koşular **EKSİK** sayılır.

<!-- EVAL_SUMMARY_START -->

| Mod / Model | Ölçülen | Top-1 | Kategori | Adversarial | Geçersiz clip_id | Fallback | p50 | p95 | Tekrar | Eşikler |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 1 ms | 100.0% | 5/6 |
| llm · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2443 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2000 ms | 100.0% | 5/6 |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 4081 ms | 100.0% | 2/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 2000 ms | 100.0% | 3/6 |

*Bu tablo `python eval.py` tarafından `eval_report.md` ile aynı sonuç dosyalarından otomatik üretilir.*

<!-- EVAL_SUMMARY_END -->

## Demo Video

DEMO_VIDEO_LINKI_BURAYA

## AI Ajan Beyanı

<!-- TASLAK: Yasemin doğrulayıp düzenleyecek -->

**Kullanılan araçlar:** Claude Code (kodlama, test ve eval koşuları) ve Claude sohbet (prompt yazımı ve ara review).

Ajanın yaptığı hatalar ve bunları kimin yakaladığı:

1. **GA05 `--force-with-lease` açıklaması:** Ajanın yazdığı GA05 transkripti `--force-with-lease`'in son fetch ile güncellenen `origin/main`'e bağlı olduğunu belirtmiyordu. Bu eksik **review sırasında** yakalandı; ajan transkripti fetch bağımlılığını ve `--force-if-includes`'u anlatacak şekilde düzeltti.
2. **Prompt ile SPEC çelişkisi:** Prompt uzun girdinin 2000 karakterde kırpılmasını, SPEC ise 800 karakterden uzun girdinin `SYS-OFFTOPIC` sayılmasını söylüyordu. "SPEC tek doğru kaynak; kırpma YOK" kuralı eklendi, ajan V3'ü SPEC'e göre (kırpmadan) uyguladı ve `test_v3_uzun_girdi_offtopic` ile sabitledi. *(Yasemin: çelişkiyi kimin fark ettiğini doğrula.)*
3. **B04 etiket revizyonu:** Ajan, rules modu sonuçlarını raporlarken B04'ün beklenen etiketinin (GA04) tartışmalı olduğunu gerekçesiyle önerdi; **karar bende** idi. Değişiklik sonuçlar görüldükten sonra yapıldı ve `tests/golden_changelog.md` ile raporun "Golden Set Revizyonları" bölümüne açıkça yazıldı.
4. **Tekrar tutarlılığı metriğinin sınırı:** R03, orijinali N07 ile aynı ama **yanlış** cevabı verdiği hâlde tekrar tutarlılığında "tutarlı" sayılıyordu. Ajan bunu rapora not düştü: bu metrik doğruluğu değil yalnızca kararlılığı ölçer.
5. **Terminal kutusunda `$` hatası:** Klip üretiminde `--soft`, `--force-with-lease` gibi tek başına bayrakların önüne yanlışlıkla `$` istemi eklenmişti (çalıştırılabilir komut gibi görünüyordu). **Ajan kendisi** üretilen kareyi incelerken fark etti; `$` yalnızca `git` ile başlayan satırlara konacak şekilde düzeltip klipleri yeniden üretti.
6. **Okunuş sözlüğü tek geçiş hatası:** Sözlük tek geçişte uygulandığı için `--force-with-lease` → "force with lease" gibi kayıtların çıktısındaki İngilizce kelimeler (`force`, `cached`, `show`, …) TTS'e çevrilmeden gidiyordu. Bunu **ajan değil**, ses motoruna giden metin review'da okunurken yakalandı. Ardından regresyon testi eklendi ve testin eski sözlükte etkilenen 7 klibi (GA05, GA06, GA07, GA08, GA10, GA11, GA12) gerçekten yakaladığı doğrulandı.
7. **TTS okunuşunu kulakla dinleme:** 
