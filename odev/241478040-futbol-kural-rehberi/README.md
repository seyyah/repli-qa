# Futbol Oyun Kuralları, Hakem Kararları ve Taktik Analiz Rehberi (`241478040-futbol-kural-rehberi`)

> **Proje:** `repli-qa-v2` (YZM301 Ödev 9 — *"Decision, not Generate"*)  
> **Özellikler:** 23 Kayıtlı YouTube Klibi (`start_s`–`end_s` 10–60 sn) · JEV System-1 Hibrit Seçici · OWASP LLM01 Ön-Filtre · Vercel Serverless API · %93.3 Top-1 Eval

---

## Kurulum ve Çalıştırma (3 Komut)

```bash
cp .env.example .env
python src/eval.py
python src/server.py
```

Ardından tarayıcıda **`http://127.0.0.1:8080`** adresini açın.  
*(OpenRouter/Gemini anahtarı olmadan `layer="keyword"` ile sıfır maliyetli çalışır; `.env` dosyasına `GEMINI_API_KEY` veya `OPENROUTER_API_KEY` eklendiğinde belirsiz sınır sorularında enum-kısıtlı LLM hakemi devreye girer.)*

---

## Katalog Damıtma Süreci

IFAB/TFF Futbol Oyun Kuralları (ofsayt, pasif ofsayt, seken top, VAR protokolü, doğal olmayan elle oynama, destek eli, DOGSO, SPA, penaltı ihlalleri, kaleciye geri pas, endirekt serbest vuruş, taç/korner/aut istisnaları, avantaj) ve modern saha taktikleri (gegenpressing, tiki-taka, alçak blok, ofsayt tuzağı, sahte 9 / yarı alan) konularındaki uzun YouTube eğitim ve analiz videoları taranarak her kural/taktik için yalnızca konuyu doğrudan anlatan **10–60 saniyelik** zaman damgalı kesitler (`start_s`–`end_s`) çıkarılmıştır. Her klip için kısa transkript özeti, normalizasyon dostu Türkçe etiketler (`tags`) ve orijinal kaynak bağlantısı (`source_url`) doğrulanarak `clips/catalog.json` içine 22 eğitim klibi + 1 güvenli karantina klibi (`FALLBACK_01`) olarak damıtılmıştır; tüm eski yerel `.wav`/`.svg`/`.mp4` medya üretimleri kaldırılmıştır.

---

## Regresyon Testi Yöntemi

Her yeni kural etiketi veya yönlendirici değişikliğinde davranışın bozulmadığını doğrulamak için `.git/hooks/pre-commit` kancası kuruludur. Commit öncesinde otomatik olarak `tests/test_router.py` birim test takımını çalıştırır; sözleşme dışı alan, prompt injection sızıntısı, 10–60 sn süre ihlali veya katalog dışı `clip_id` dönüşü tespit edildiğinde commit'i durdurur. Manuel doğrulama ve CI ön-kontrolü için:

```bash
python -m unittest discover -s tests -v
python ../../.github/scripts/evaluate_pr.py --dir .
```

---

## AI Ajan Beyanı

- **Ajanın kullanıldığı yerler:** Ödev 8 (`241478040-jev-triage-router`) tabanının Ödev 9 *"Decision, not Generate"* mimarisine uyarlanması, 23 kayıtlı YouTube futbol kural/taktik kataloğunun şemalandırılması, `SPEC.md` sözleşmesinin güncellenmesi, Vercel Serverless API (`api/route.py`) ve YouTube IFrame Embed arayüzünün oluşturulmasında kodlama ajanı kullanıldı.
- **Yakalanıp düzeltilen hatalar:**
  1. **Eski Katalog Şeması (`id` vs `clip_id`) Çakışması:** TDD kırmızı test adımında (`python -m unittest discover -s odev/241478040-futbol-kural-rehberi/tests -v`) ajanın bıraktığı eski `src/catalog.py` yükleyicisinin yeni `catalog.json` içindeki `clip_id` anahtarı yerine `c["id"]` aradığı için `KeyError` fırlattığı görüldü ve `src/catalog.py` 10–60 sn süre doğrulaması ile `embed_url` üreticisiyle güncellendi.
  2. **Çoklu Etiket Çakışması ve Sınır Değer Hata Analizi:** `python src/eval.py` çalıştırıldığında `F18` ve `F21` sınır sorularında (`penalti` vs `kendini birakma`, `kaleci` vs `aut`) anahtar kelime skorlayıcının `ELFK_05`'i öne çıkardığı dürüstçe tespit edildi; bu sınır örnekleri `eval_report.md` içinde hata analizine eklendi.
  3. **Eski Medya Kalıntılarının Temizlenmesi:** Başlangıç dalından taşınan `.wav`/`.svg`/`.mp4` ve `DEMO_VIDEO_GUIDE.md` kalıntıları `git rm` ile temizlenerek yalnızca YouTube embed tabanlı *Decision, not Generate* mimarisi bırakıldı.
  4. **OWASP LLM01 Sıfır-Çağrı Koruması:** Prompt injection ve aşırı uzun girdilerin deterministik ön-filtrede LLM'e hiç ulaşmadan kesildiği `spy_calls == 0` birim testiyle (`tests/test_router.py`) doğrulandı.
