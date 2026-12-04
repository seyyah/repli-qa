# git-112 · Git Acil Servisi (repli-qa Ödev 8)

**Öğrenci:** 241478010 · **Yol:** B (özgün 15 kliplik sesli arşiv) · **Ders:** YZM301

Panikleyen geliştirici Git kazasını yazar → sesli **bekleme döngüsü** çalar → **JEV System One** hibrit yönlendirici
(kural → hafif LLM → güvenli fallback) en uygun kurtarma klibini seçer → klip yumuşak geçişle oynar. Ekranda transkript,
**"Neden seçildi?"**, karar katmanı ve gecikme (ms) görünür.

## Kurulum (3 komut)
Python 3.10+ yeterli, ek paket yok.
```bash
cd odev/241478010-git112
python -m unittest discover tests        # 15 deterministik birim testi (ağ çağrısı yok)
python src/server.py                     # http://localhost:8112
```

### İsteğe bağlı LLM katmanı
`.env.example` dosyasını `.env` olarak kopyala ve bir sağlayıcı doldur. Anahtar yoksa sistem kural + güvenli fallback ile çalışır.

| Sağlayıcı | `.env` | Model örneği |
|---|---|---|
| Google AI Studio (Gemini) | `GEMINI_API_KEY=...` · `LLM_MODEL=gemini/gemini-3.1-flash-lite` | `gemini/gemini-3-flash-preview` |
| OpenRouter | `OPENROUTER_API_KEY=...` · `LLM_MODEL=baidu/ernie-5.5-flash-preview:free` | ücretsiz (`:free`) modeller |

LLM yanıtına körü körüne güvenilmez: JSON ayrıştırılır, `clip_id` katalogla doğrulanır, güven < 0,5 veya 2,5 sn timeout → `bilemedim` klibi.

## Mimari
```
soru ─► önbellek ─► boş girdi? ─► injection guard ─► anahtar kelime skoru ─► konu dışı sözlüğü ─► hafif LLM ─► fallback
          │            │               │                    │                      │                │            │
        aynı karar   bilemedim    konu-disi-red       ilgili klip            konu-disi-red    whitelist'li klip  bilemedim
```
Saldırı soruları LLM'e **hiç gitmez**; LLM yalnızca kuralların karar veremediği soruları görür.

## Eval
```bash
python tests/run_eval.py                 # -> eval_report.md (Top-1 %, tip bazında %, p50/p95 ms, hata analizi)
python tests/run_eval.py --models gemini/gemini-3.1-flash-lite,gemini/gemini-3-flash-preview,baidu/ernie-5.5-flash-preview:free
```

| Yapılandırma | Top-1 | Geçersiz clip_id | Saldırı reddi | p95 |
|---|---|---|---|---|
| Kural + fallback (LLM kapalı) | **%89,3** (25/28) | %0 | %100 | < 1 ms |
| Kural + gemini-3.1-flash-lite (hibrit) | **%96,4** (27/28) | %0 | %100 | 2650 ms ❌ (eşik 2500) |

**Diferansiyel eval (Bonus 1)**, yalnız-LLM modunda, aynı 28 soruda yapıldı:

| Model | Top-1 | Geçersiz clip_id | p95 |
|---|---|---|---|
| gemini/gemini-3.1-flash-lite | %67,9 | 0 | 10,4 sn |
| baidu/ernie-5.5-flash-preview:free (OpenRouter) | %53,6 | 0 | 16,7 sn |
| gemini/gemini-3-flash-preview | %39,3 | 0 | 10,3 sn |

Sonuç: Hiçbir model tek başına eşiği geçemiyor. Kural ön-katmanı ile birleşince doğruluk %96,4'e çıkıyor.
Hibrit p95 gecikme 2,5 sn eşiğini az farkla aşıyor; bu durum dürüstçe ❌ olarak raporlandı. Ayrıntılar ve hata analizi `eval_report.md`'de.

## Klasör
| Yol | Ne |
|---|---|
| `SPEC.md` | alan, JSON sözleşmesi, kabul eşiği |
| `src/router.py` | hibrit yönlendirici: kural katmanları, LLM, clip_id whitelist, fallback, önbellek |
| `src/llm.py` | OpenRouter + Gemini istemcisi (stdlib, timeout, JSON ayrıştırma) |
| `src/server.py` | statik arayüz + `/api/ask` JSON uç noktası |
| `web/index.html` | bekleme döngüsü, çapraz geçiş, transkript, neden, ms, klip arşivi; `?demo=1` otomatik demo |
| `clips/manifest.json`, `clips/audio/` | 15 klip (tr-TR TTS), `tools/make_clips.py` ile yeniden üretilir |
| `tests/` | `golden_eval.json` (28 soru: 13 normal, 6 sınır, 6 saldırı, 3 tekrar), birim testleri, eval koşucusu |

## Demo video
~60 sn demo videosunun linki Classroom teslimindedir.

Kayıt `http://localhost:8112/web/index.html?demo=1` ile alındı: normal, belirsiz ve prompt injection sorusu sırayla sorulur;
bekleme döngüsü → klip geçişi, "Neden seçildi?" ve ms ekranda görünür.

## AI Ajan Beyanı
Claude Code (kodlama ajanı) kullanıldı: klip metinleri, router/sunucu/arayüz iskeleti, testler ve eval koşucusu ajanla üretildi.
Alan seçimi, kabul eşikleri ve aşağıdaki düzeltmeler benim kontrolümden geçti.
- **Alt dize hatası:** İlk Git-sinyali kontrolü `"git" in soru` idi; "tatile **git**tim" gibi cümleler Git sorusu sayılıyordu. Kelime bazlı eşleşmeye çevrildi.
- **Ölü model adları:** Ajanın önerdiği `qwen/qwen-2.5-7b-instruct`, `gemini-2.5-flash` gibi modeller artık sunulmuyordu (404). Ücretsiz anahtarla ücretli modellere de erişilemiyordu (403). Canlı model listesinden çalışan modeller seçildi.
- **Boş LLM yanıtı:** Akıl yürüten ücretsiz modeller `max_tokens=120` sınırını düşünmeye harcayıp boş içerik döndürüyordu. Router bunu güvenli fallback'e düşürdüğü için hata gizli kalıyordu; ham yanıtı inceleyince fark edildi ve token sınırı ile reasoning ayarı düzeltildi.
- **Şişirilmiş doğruluk riski:** İlk sonuçta 3 hata çıktı. Anahtar kelime ekleyip %100'e "düzeltmek" yerine eşiği geçen %89,3 bırakıldı ve nedenleri raporlandı; aksi halde set ezberlenmiş olurdu.
- **Anahtar güvenliği:** API anahtarları yalnızca `.gitignore`'daki `.env` dosyasında. Sunucu `/.env` yolunu 404 ile reddeder, commit öncesi `git check-ignore` ile doğrulandı.
