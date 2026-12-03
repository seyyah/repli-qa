# Hata Falı ☕ · `repli-qa`

Hata mesajını veya stack trace'i yapıştır, falcı fincana baksın. Falcı hatanın türünü tahmin eder ve uygun kısa eğitsel fal klibini seçer. Yönlendirme JEV System One yaklaşımıyla çalışır: deterministik ön-katman (boş girdi, saldırı, anahtar kelime), isteğe bağlı hafif LLM (OpenRouter) ve güvenli fallback. Sözleşme, klip kataloğu ve kabul eşiği için `SPEC.md` dosyasına bak.

## Kurulum (3 Komut)
```bash
cp .env.example .env
python3 src/router.py "ModuleNotFoundError: No module named 'requests'"
python3 run_eval.py
```
Komutlar bu klasörün (`odev/241478063-hatafali/`) içinden çalıştırılır. API anahtarı yoksa yalnızca kural katmanı çalışır, LLM katmanı için `.env` içine `OPENROUTER_API_KEY` yazılır ve `python3 run_eval.py --llm` kullanılır.

## Testler
```bash
python3 -m unittest discover -s tests -v
```

## Ölçüm Sonuçları (29 soruluk altın set, yalnızca kural katmanı)
- Top-1 doğruluk %93.1 (27/29), geçersiz `clip_id` 0, saldırı/injection sorularında güvenli fallback 6/6
- Bilinen 2 hata: `x is not a function` (`typeerror` anahtar kelimesi yüzünden yanlış klip) ve `Segmentation fault` (katalogda karşılığı yok, fallback'e düşüyor)
- Ayrıntılı hata analizi `eval_report.md` dosyasında. Altın set küçük olduğu için sonuçlar genellemeyi garanti etmez.

## Arayüz (Bekleme Döngüsü + Klip Oynatma)
```bash
python3 serve.py   # sonra tarayıcıda http://127.0.0.1:8000
```
- Akış: hata yapıştır → dönen fincan (bekleme döngüsü) → yanıt klibine geçiş → transkript, "Neden seçildi?" ve gecikme (ms).
- Arayüz `/route` ile gerçek `src/router.py`'yi çağırır, ekranda görünen gerekçe ve gecikme router'ın gerçek çıktısıdır.
- **Klip sınırı:** Klipler şu an gerçek video/ses dosyası değil. `src/clips.json` içindeki 12 fal metni ve 1 fallback metni tarayıcının Türkçe konuşma sentezi (TTS) ile okunur. Gerçek ses/video klipleri sonraki iştir.

## Demo Video
- Demo video linki: https://youtube.com/shorts/WB6s7UGUU2o?feature=share

## AI Ajan Beyanı
- **Kullanılan araçlar:** Claude (Anthropic) sohbet arayüzü. SPEC taslağı, `router.py`, `golden_eval.json`, birim testleri, `run_eval.py` ve bu README için adım adım kod üretimi ve yönlendirme alındı. Üretilen her şey terminalde çalıştırılıp çıktılarla doğrulandı.
- **Yakalanan / düzeltilen hatalar:**
  1. Ajan "15 test" demişti, çalıştırınca 13 test çıktı. Sayılar ajanın tahmininden değil gerçek çıktıdan alındı.
  2. Şablondaki `.env.example` `ROUTER_TIMEOUT_MS` tanımlıyordu ama router `LLM_TIMEOUT_S` okuyor, uyumsuzluk düzeltildi.
  3. Eval, `typeerror` anahtar kelimesinin bazı girdilerde yanlış pozitif ürettiğini gösterdi, düzeltilmedi ve hata analizinde açıkça raporlandı.
  4. LLM katmanı şu an gerçek API ile ölçülmedi, yalnızca sahte yanıtlarla (mock) birim testinden geçti.
