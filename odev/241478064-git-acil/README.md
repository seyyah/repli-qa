# 🚑 git-acil · Git Acil Servisi (`repli-qa` Odev8)

**Öğrenci:** 241478064 (bireysel)

Git'te bir şey patladığında doğal dille sor. JEV System One hibrit yönlendirici "en mantıklı adımda en mantıklı seçimi" yapar ve doğru kurtarma klibini oynatır.
Sistem karar verirken ekranda sesli bir terminal bekleme döngüsü döner.

## Kurulum (3 Komut)
```bash
cp .env.example .env              # LLM katmanı için OPENROUTER_API_KEY girin (opsiyonel)
python src/server.py              # http://localhost:8000 → demo arayüzü
python src/run_eval.py            # altın set eval'ı → eval_report.md
```
Ek bağımlılık yok, yalnızca Python 3.10+ standart kütüphanesi kullanılıyor.

Diğer komutlar:
```bash
python src/router.py "yanlışlıkla main'e commit attım"   # tek sorgu, JSON çıktı
python -m unittest discover -s tests                     # 11 deterministik birim testi
python src/run_eval.py --llm                             # kurallar + LLM katmanı (OpenRouter)
LLM_BASE_URL=http://localhost:1234/v1 OPENROUTER_MODEL=<model> python src/run_eval.py --llm   # yerel LLM (LM Studio)
python ../../.github/scripts/evaluate_pr.py --dir .      # CI ön-değerlendirmesi
```

## Yapı
| Yol | İçerik |
|---|---|
| `SPEC.md` | Alan, JSON sözleşmesi, karar akışı, kabul eşiği |
| `clips/catalog.json` | 12 kurtarma klibi + netleştirme + fallback + bekleme döngüsü (ID, kategori, anahtar kelime, transkript) |
| `clips/media/*.mp4` | 15 özgün sesli video klip (terminal animasyonu + Türkçe anlatım + altyazı) |
| `tools/` | Klip üretim hattı: `tts.ps1` (Türkçe ses) → `render_clips.py` (Playwright + ffmpeg) |
| `src/router.py` | Hibrit yönlendirici (kurallar → LLM → güvenli fallback) |
| `src/server.py`, `web/index.html` | Demo: bekleme döngüsü → klip geçişi, transkript, "Neden seçildi?", gecikme (ms) |
| `src/run_eval.py` | Tek komutluk eval koşucusu + diferansiyel model kıyası |
| `tests/golden_eval.json` | 28 soru: 14 normal, 5 sınır, 4 saldırı, 2 konu dışı, 3 tekrar |
| `tests/test_router.py` | JSON şeması, katalog dışı ID koruması, timeout/bozuk JSON fallback, injection'ın LLM'e gitmemesi |
| `eval_report.md` | Top-1, kategori, p95 gecikme, hata analizi |

## Sonuçlar
| Mod | Top-1 | Geçersiz `clip_id` | p95 gecikme |
|---|---:|---:|---:|
| Yalnız kurallar (canlı demo) | %92.9 (26/28) | %0 | < 1 ms |
| Kurallar + yerel Qwen 27B | %100 (28/28) | %0 | 92 sn ❌ (8 GB GPU'da) |
| Kurallar + yerel Qwen3 1.7B | %100 (28/28) | %0 | 5.1 sn |
| Yalnız Qwen3 1.7B (kurallar kapalı) | %64.3 (18/28) | %0 | 5.3 sn |

**Diferansiyel eval (Bonus 1):** Kurallar kapatıldığında küçük model saldırı ve konu dışı soruların yalnızca yarısını yakalıyor. Hibrit tasarımın gerekçesi bu ölçüm.

Ayrıntılar ve hata analizi `eval_report.md` içinde.

## Demo Video
- Demo video (84 sn, sesli): [demo.webm](https://github.com/serkanubayy/repli-qa/blob/odev8-git-acil/odev/241478064-git-acil/demo.webm). 6 soru soruluyor: normal ×3, belirsiz, prompt injection, konu dışı. Bekleme döngüsünden klibe geçiş, "Neden seçildi?" ve gecikme ekranda görünüyor.

## AI Ajan Beyanı
- **Kullanılan araç:** Claude Code (kod, testler ve doküman taslakları).
- **Ajanın hataları ve düzeltmeler:**
  1. Ajanın ilk klip kataloğunda anahtar kelimelerin içine görünmez Kiril harfler girmişti (`mainе`). Bu kelimeler hiçbir sorguyla eşleşmiyordu. Fark edilip temizlendi.
  2. "yanlışlıkla main'e commit attım" sorusu ilk sürümde iki klip arasında berabere kalıp netleştirme klibine düşüyordu. `main'e` / `master'a` anahtar kelimeleri eklenerek düzeltildi.
  3. Demo sunucusu Windows konsolunda (cp1254) `→` karakteri yüzünden `UnicodeEncodeError` ile çöküyordu. Çıktı ASCII'ye çekildi ve CLI çıktısı UTF-8'e ayarlandı.
  4. Arayüzü gerçek mp4 kliplere geçirirken ajan HTML'i yanlış konumdan böldü. Sağ paneldeki "Gecikme" ve "JSON" kutuları silindi ve sayfa bozuldu. Demo kaydında video hiç oynamayınca bu fark edildi ve düzeltildi.
  5. Playwright'ın kendi Chromium'u H.264 desteklemediği için demo kaydında klipler oynamadı. Kayıt yüklü Chrome (`channel="chrome"`) ile yapıldı.
