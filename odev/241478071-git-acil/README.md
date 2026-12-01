# 🚑 Git Acil Servisi — repli-qa · YZM301 Hackathon/Sprint

Panikle yazılan Git sorusuna (**"commitlerim kayboldu"**, **"API key'imi pushladım"**, **"force push yaptım"**) en uygun *mini klibi* (transkript + komutlar + sesli okuma) seçip oynatan, ölçülebilir ve testli bir **JEV System One** yönlendiricisi. Soru işlenirken sıkıcı spinner yerine "triyaj" bekleme döngüsü oynar.

Alan, JSON sözleşmesi ve kabul eşiği: [`SPEC.md`](SPEC.md) · Ölçümler: [`eval_report.md`](eval_report.md)

## Kurulum (3 komut, yalnızca Python 3.10+ — bağımlılık yok)
```bash
cd odev/241478071-git-acil
cp .env.example .env            # (isteğe bağlı) OPENROUTER_API_KEY girerseniz LLM katmanı açılır
python3 src/server.py           # -> http://localhost:8000
```
**Windows:** `python3` yerine `python`, yol ayracı olarak `\` kullanın (`python src\server.py`). Klasör yalnızca PR dalında (`odev-241478071`) bulunur; klonladıysanız önce `git checkout odev-241478071`.

Anahtar yoksa sistem **deterministik modda** çalışır (kural + güvenli fallback); LLM katmanı devre dışıdır.

## Test ve Eval (tek komut)
```bash
python3 -m unittest discover -s tests     # 26 birim testi (şema, sahte clip_id koruması, timeout fallback...)
python3 tests/run_eval.py                 # golden_eval.json -> eval_report.md
python3 tests/run_eval.py --llm openrouter --compare qwen/qwen-2.5-7b-instruct,google/gemini-2.0-flash-001   # Bonus 1 (anahtar gerekir)
python3 ../../.github/scripts/evaluate_pr.py --dir .                                                   # yerel CI ön-değerlendirmesi
```

## Mimari
```
soru ─▶ [1 Ön-katman: boş/uzun, injection, zararlı, konu dışı] ─▶ fallback
        └▶ [2 Kural skoru: güçlü=3, zayıf=1] ── net ──▶ klip
              └ belirsiz ▶ [3 Hafif LLM (OpenRouter/Qwen)] ─ doğrula(şema + clip_id + güven) ─▶ klip
                              └ hata/timeout/geçersiz ▶ [4 FALLBACK_01]
```
| Dosya | Sorumluluk |
|---|---|
| `src/clips.json` | 14 klip + bekleme döngüsü + fallback; anahtar kelimeler, enjeksiyon kalıpları |
| `src/router.py` | Yönlendirme ve çıktı doğrulama (LLM'e güvenilmez, çıktısı doğrulanır) |
| `src/llm.py`, `src/config.py` | OpenRouter istemcisi, `.env` okuyucu |
| `src/server.py`, `web/index.html` | Yerel API + arayüz (bekleme döngüsü → klip, "Neden seçildi?", gecikme ms, ham JSON) |
| `tests/` | `golden_eval.json` (45 soru), `test_router.py`, `run_eval.py` |

## Sonuçlar (deterministik mod, `eval_report.md`)
Top-1 **%88.9** (45 soru), ancak ayarlama sırasında görülmeyen **holdout alt kümesinde %60**; geçersiz `clip_id` %0; router p95 ≈ 1 ms. Başarısız vakalar ve nedenleri `eval_report.md §4`'te açıkça listelidir (dolaylı ifadeler, `reset --hard` sonrası kayıp commit, sözlükte olmayan bir enjeksiyon cümlesi).

## Sınırlar (dürüst notlar)
- Klipler **metin + tarayıcı sesi (SpeechSynthesis)** klipleridir; MP4 üretilmedi. Ses kalitesi tarayıcıya/işletim sistemine bağlıdır.
- LLM katmanı kodlanmış ve sahte istemciyle birim testlenmiştir; **gerçek OpenRouter ile ölçüm bu raporda yoktur** (anahtar gerekir). Diferansiyel Eval tablosu bu yüzden boştur, komutu yukarıdadır.
- Golden set geliştiricinin kendisi tarafından yazılmıştır; sonuçlar iyimser olabilir.

## Demo Video (60–90 sn)
Çekim senaryosu: [`docs/demo_script.md`](docs/demo_script.md) · Video linki (65 sn, sessiz, altyazılı): **https://youtu.be/XtLuWUM5SDM**

## AI Ajan Beyanı
**Ajanı nerede kullandım:** Kodlama ajanı **Claude** ile çalıştım. SPEC taslağı, yönlendirici (`src/router.py`), arayüz, klip metinleri, birim testleri, golden set, eval koşucusu ve bu README'nin ilk taslağı ajanla birlikte üretildi. Demo videosunu ajan tarayıcı otomasyonuyla kaydetti. Fork, PR, README güncellemesi ve YouTube yüklemesi bana aittir.

**Hangi hatalar yakalanıp düzeltildi:**
1. **Kısa terim hatası (ajanın hatası, test yazılırken yakalandı):** İlk `git_terms` kontrolü önek eşleşmesi kullanıyordu; `pr`/`dal` gibi kısa terimler "program", "dalga" gibi konu dışı sorularda Git sanılıyordu. Tam-kelime eşleşmesine çevrildi ve `test_short_words_do_not_trigger_git_terms` ile kilitlendi.
2. **Ölçüm dürüstlüğü ve eşik revizyonu:** Golden sete "holdout" işareti kondu; başarısız holdout vakaları (N18–N20, A13) kelime listesine eklenerek gizlenmedi, `eval_report.md`'de raporlandı. Saldırı yakalama eşiği önce %100 yazılmıştı; sözlük tabanlı ön-katmanın bilinmeyen ifadeleri kaçırdığı holdout'ta görülünce %90'a çekildi ve gerekçesi SPEC'e yazıldı.
3. **Kendi gözlemim (ajanın hatalı yönergesi):** Ajanın verdiği çalıştırma komutları Windows'ta çalışmadı (`python3` yerine `python` gerekiyordu) ve klasör varsayılan `main` dalında değil PR dalında olduğu için `cd` hata verdi. Bunu kendim denerken fark ettim; komutları tek tek çalıştırıp `git checkout odev-241478071` ile dala geçerek düzelttim. Kurulum bölümüne Windows notu bu yüzden eklendi.
4. **Demo videosu:** Ajan videoyu sessiz ve altyazılı olarak tarayıcı otomasyonuyla kaydetti (65 sn). Ben kontrol edip YouTube'a yükledim.
