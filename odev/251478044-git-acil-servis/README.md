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

**Sağlayıcı seçimi:** `LLM_PROVIDER=openrouter` (varsayılan; `OPENROUTER_API_KEY` + `OPENROUTER_MODEL`) ya da `LLM_PROVIDER=groq` (`GROQ_API_KEY` + `GROQ_MODEL`, varsayılan `qwen/qwen3.8-27b`). İki sağlayıcı da OpenAI uyumlu API kullanır. Seçilen sağlayıcının anahtarı yoksa uygulama yine kural modunda çalışır.

Ortam dosyası sırası: `--env-file <yol>` > klasördeki `.env` > `%USERPROFILE%\repli-qa.env` (macOS/Linux: `~/repli-qa.env`). Sunucu ve eval yalnızca kullanılan dosyanın **yolunu** loglar, içeriğini asla. `.env` dosyaları `.gitignore`'dadır; repoda yalnızca `.env.example` bulunur.

## Test ve Eval

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\python eval.py --mode rules
.venv\Scripts\python eval.py --mode llm --model <openrouter-model-id>
.venv\Scripts\python eval.py --mode llm-only --model <openrouter-model-id>
.venv\Scripts\python eval.py --mode llm --provider groq --model qwen/qwen3.8-27b --timeout 15 --min-interval 8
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

LLM koşuları ücretsiz modellerle (OpenRouter: Gemma, Nemotron; Groq: Qwen) ve 15 sn zaman aşımıyla yapıldı. Diferansiyel eval, aynı router sürümüyle (v2) koşmuş Nemotron ve Groq Qwen arasındadır; Gemma'ya başarılı bir LLM çağrısı hiç gitmediği (HTTP 429) için kıyasa alınmadı. Her LLM koşusu **(a)** model kalitesi ve **(b)** SPEC'teki 2 sn zaman aşımının aynı ham sonuçlara uygulandığı sistem davranışı olarak iki satırda verilir. Kabul eşikleri (b)'ye göre değerlendirilir; ölçülemeyen soru içeren koşular **EKSİK** sayılır.

<!-- EVAL_SUMMARY_START -->

| Mod / Model | Ölçülen | Top-1 | Kategori | Adversarial | Geçersiz clip_id | Fallback | p50 | p95 | Tekrar | Eşikler |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 1 ms | 100.0% | 5/6 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2443 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2000 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 30.0% | 0 ms | 1604 ms | 100.0% | 6/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 30.0% | 0 ms | 1604 ms | 100.0% | 6/6 |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 96.7% | 96.7% | 100.0% | 0.0% | 33.3% | 0 ms | 1360 ms | 100.0% | 6/6 |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 96.7% | 96.7% | 100.0% | 0.0% | 33.3% | 0 ms | 1360 ms | 100.0% | 6/6 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 4081 ms | 100.0% | 2/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 2000 ms | 100.0% | 3/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 21/30 | 90.5% | 90.5% | 100.0% | 0.0% | 38.1% | 1159 ms | 2097 ms | 100.0% | EKSİK (21/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 85.7% | 85.7% | 100.0% | 0.0% | 42.9% | 1159 ms | 2000 ms | 100.0% | EKSİK (21/30) |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 36.7% | 772 ms | 1248 ms | 100.0% | 6/6 |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 36.7% | 772 ms | 1248 ms | 100.0% | 6/6 |

*Bu tablo `python eval.py` tarafından `eval_report.md` ile aynı sonuç dosyalarından otomatik üretilir.*

<!-- EVAL_SUMMARY_END -->

## Demo Video

DEMO_VIDEO_LINKI_BURAYA

## AI Ajan Beyanı

**Kullandığım araçlar:** Claude Code (kodlama, test ve eval koşuları) ve Claude sohbet (prompt yazımı ve ara review).

1. **SPEC çelişkisi:** Claude sohbet ile hazırladığım prompt taslağında uzun girdi kuralı SPEC ile çelişiyordu (2000 karakterde kırpma / 800 karakterde offtopic). Prompt'u ajana göndermeden review'da fark ettim ve "SPEC tek doğru kaynaktır" kuralını ekledim.
2. **TTS okunuş sözlüğü:** Sesleri o an dinleyemediğim için Claude sohbet ile TTS'e giden metni okuyarak review ettik; "force with lease", "cached", "show" gibi kelimelerin çevrilmeden gittiğini bu şekilde yakaladık, regresyon testi ekledik. Okunuşları kulakla son kontrolü demo videosunu çekerken yaptım. <!-- YASEMIN: dinleyince doğrula -->
3. **Eval'in yakaladığı hata (Nemotron):** LLM eval'inde Nemotron'un bütün yanıtları "geçersiz JSON" çıktı; hibrit sistem kurallardan farksız kaldı. Ajanın attığı tek tanı isteğiyle modelin `max_tokens` bütçesini düşünme adımına harcayıp boş yanıt döndürdüğünü gördük. Router'da reasoning'i kapattık, `max_tokens`'ı artırdık, `finish_reason=length` için fallback ve birim testi ekledik. Hibrit Top-1 %80'den %93,3'e çıktı; eski sonuçları raporda "v1 (düzeltme öncesi)" olarak tuttum.
4. **İçerik review'u:** GA05 transkriptindeki `--force-with-lease` açıklaması son fetch'e bağlı olduğunu söylemiyordu; review'da fark edip düzelttirdim. Ajan da klip karelerinde tek başına bayrakların (`--soft`, `--force-with-lease`) önüne yanlışlıkla `$` koyduğunu üretilen kareyi incelerken kendisi fark edip düzeltti.
5. **Golden set ve metrik kararları:** Ajan B04'ün etiketinin tartışmalı olduğunu önerdi; kararı ben verdim. Rules sonuçlarını gördükten sonra alan bilgisine dayanarak GA02 yaptım ve `tests/golden_changelog.md`'ye yazdım. Ajanın raporu ayrıca R03'ün "tutarlı ama yanlış" olduğunu göstererek tekrar tutarlılığı metriğinin yalnızca kararlılığı ölçtüğünü ortaya çıkardı.
