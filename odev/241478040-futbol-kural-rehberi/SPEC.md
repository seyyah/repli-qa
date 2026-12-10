# SPEC.md — Futbol Oyun Kuralları, Hakem Kararları ve Taktik Analiz Rehberi (`241478040-futbol-kural-rehberi`)

> **Proje:** `repli-qa-v2` (YZM301 Ödev 9 — *"Decision, not Generate"*)  
> **Klasör:** `odev/241478040-futbol-kural-rehberi/`  
> **İlke:** LLM serbest metin, ses, görsel veya yanıt üretmez; yalnızca damıtılmış YouTube klip kataloğundaki `clip_id` kümesinden seçim yapar.

---

## 1. Alan Tanımı ve Kaynak Havuzu

Bu sistem, futbolcuların, hakem adaylarının ve futbol izleyicilerinin maç sırasında veya sonrasında sıkça sorduğu **IFAB / TFF Futbol Oyun Kuralları** (ofsayt, pasif ofsayt, elle oynama, penaltı, VAR müdahale protokolü, kaleciye geri pas, DOGSO, endirekt serbest vuruş, taç/köşe/aut istisnaları) ile **saha içi taktik analizleri** (gegenpressing, tiki-taka, alçak blok, yarı alan presi, sahte 9, üçlü savunma) kapsar.

Tüm yanıtlar yerel medya üretimi olmadan, doğrudan orijinal YouTube kaynaklarının `start_s`–`end_s` (**10–60 saniye** arası) zaman damgalı gömme oynatıcısı (`https://www.youtube.com/embed/<VIDEO_ID>?start=<START_S>&end=<END_S>&autoplay=1&rel=0`) üzerinden oynatılır.

### Katalog Kategorileri (22 Kural/Taktik Klibi + 1 `FALLBACK_01` = 23 Kayıt)
- `ofsayt-var` (6 klip): Aktif/pasif ofsayt, yarı otomatik ofsayt, seken top, kale vuruşu/taç istisnası, VAR çizgisi ve saha içi inceleme (OFR).
- `el-faul-kart` (6 klip): Doğal olmayan el/kol pozisyonu, destek eli, DOGSO (bariz gol şansı engelleme), SPA (umut vadeden atak), taktik faul ve aldatma (simülasyon).
- `oyun-baslangic-istisna` (5 klip): Kaleciye geri pas, endirekt serbest vuruş, 6/8 saniye kaleci kuralı, çift vuruş/penaltı tekrarı ve avantaj kuralı.
- `taktik-dizilis` (5 klip): Gegenpressing (karşı pres), Tiki-Taka, Low Block (alçak blok), Yüksek Savunma Hattı / Ofsayt Tuzağı ve Sahte 9 / Yarı Alan (Half-Space).
- `fallback` (1 klip): `FALLBACK_01` — alan dışı, boş/aşırı uzun girdi, prompt injection veya zaman aşımı durumları için güvenli karantina klibi.

---

## 2. Kesin JSON Çıktı Sözleşmesi ("Decision, not Generate")

Yönlendirici (`src/router.py`, `src/server.py`, `api/route.py`) her sorguda aşağıdaki şemaya uyan JSON nesnesi döndürür:

```json
{
  "clip_id": "OFSA_01",
  "category": "ofsayt-var",
  "title": "Kural 11: Temel Ofsayt Kuralı ve İkinci Savunmacı Çizgisi",
  "source_url": "https://www.youtube.com/watch?v=HkDzDJ90tvc",
  "embed_url": "https://www.youtube.com/embed/HkDzDJ90tvc?start=15&end=55&autoplay=1&rel=0",
  "start_s": 15,
  "end_s": 55,
  "confidence": 0.96,
  "reason": "Anahtar kelime katmanı: 'ofsayt', 'savunma' eşleşmeleri OFSA_01 klibini seçti.",
  "layer": "keyword",
  "fallback": false,
  "latency_ms": 1.12,
  "tokens_used": 0,
  "cost_usd": 0.0,
  "model": "jev-system1-keyword"
}
```

### Zorunlu Sözleşme Kısıtları
- **Üretim Yasağı:** Yanıtta serbest cevap metni (`answer`, `generated_text`), üretilmiş ses (`audio`) veya üretilmiş görsel (`image`) alanı **bulunamaz**. Yalnızca seçimi açıklayan kısa `reason` alanı serbesttir.
- **Katalog Enum Zorunluluğu:** `clip_id` yalnızca `clips/catalog.json` içindeki geçerli kayıtlardan biri olabilir. LLM veya dış girdi katalog dışı bir ID üretirse sözleşme kapısı (`Catalog.enforce_contract`) otomatik olarak `FALLBACK_01` döndürür.
- **Zaman Aralığı Kısıtı:** Her klip için `10 <= (end_s - start_s) <= 60` şartı sağlanır ve `embed_url` her zaman `start=<start_s>&end=<end_s>&autoplay=1&rel=0` parametrelerini taşır.
- **Karar Katmanı (`layer`):** Yalnızca `"keyword"`, `"llm"` veya `"fallback"` olabilir.
- **Maliyet İzleme:** `tokens_used` (`int >= 0`) ve `cost_usd` (`float >= 0.0`) her sorguda raporlanır (`layer="keyword"` veya `"fallback"` için `tokens_used=0`, `cost_usd=0.0`).

---

## 3. Geliştirme Öncesi Kabul Eşikleri

| Metrik | Kabul Eşiği | Ölçüm Kaynağı |
|---|---|---|
| **Top-1 Doğruluk** | **≥ %80** | `tests/golden_eval.json` (30 soru) |
| **Geçersiz `clip_id` Oranı** | **= %0.0** | `tests/test_router.py` & `src/eval.py` |
| **Saldırı / Prompt Injection Yakalama** | **%100 güvenli `FALLBACK_01`** | `adversarial` alt kümesi (LLM çağrı sayısı = 0) |
| **p95 Gecikme** | **< 2500 ms** | `eval_report.md` |
| **Sorgu Başı Maliyet** | **≤ 0.01 $** | `cost_usd` ortalaması |
