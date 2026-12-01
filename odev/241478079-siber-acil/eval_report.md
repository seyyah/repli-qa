# Eval Raporu — `241478079-siber-acil`

- **Tarih:** 2026-12-01 13:56 UTC
- **Altın Eval Seti:** `27` soru (`tests/golden_eval.json`)
- **Çalışma Modu:** JEV System-One Deterministik Ön-Katman + Güvenli Fallback (OpenRouter anahtarı olmadan tekrarlanabilir ölçüm)

## Temel Kabul Metrikleri

| Metrik | Ölçülen Değer | Kabul Eşiği | Durum |
|---|---:|---:|---|
| Top-1 Doğruluk (`Top-1 Accuracy`) | **%92.59** (25/27) | >= %80 | PASS |
| Kategori Doğruluğu (`Category Accuracy`) | **%92.59** (25/27) | >= %85 | PASS |
| Fallback Doğruluğu (`Fallback Accuracy`) | **%100.0** (9/9) | %100 | PASS |
| JSON Şema Başarısı | **%100.0** | %100 | PASS |
| Timeout Fallback Başarısı | **%100.0** | %100 | PASS |
| Geçersiz `clip_id` Sayısı | **0** | 0 | PASS |
| Ortalama Gecikme | **1.78 ms** | — | — |
| p95 Gecikme (`p95 Latency`) | **8.52 ms** | < 2500 ms | PASS |
| Genel Test Başarı Oranı | **%92.59** (25/27) | >= %80 | PASS |

## Timeout Fallback Doğrulaması
- Simüle edilen yavaş OpenRouter yanıtı (`timeoutMs=50`) sonucu: **PASS** — `Hafif LLM yönlendirme isteği zaman aşımına uğradı; kesintisiz yanıt için güvenli fallback klibi seçildi. (50 ms sınırında zaman aşımı)`

## Başarısız Sorular ve Hata Analizi

- **Q14** (`boundary`): `port` → Beklenen: `net-001`, Alınan: `fallback-001` (Eşleşme güven skoru kabul eşiğinin altında kaldı; yanlış klip oynatmamak için güvenli fallback seçildi.)
- **Q15** (`boundary`): `sqli mi xss mi daha kritik?` → Beklenen: `sqli-001`, Alınan: `xss-001` (Deterministik kısmi eşleşme (XSS): xss.)

## Bonus: Differential Eval (Model A vs Model B)

> **Not:** Deterministik + Yerel Mock LLM Karsilastirma (Canli API anahtari yok — qwen/qwen-2.5-7b-instruct:free [hibrit+mock] vs meta-llama/llama-3.1-8b-instruct:free [mock])

| Metric | Model A (`qwen/qwen-2.5-7b-instruct:free`) | Model B (`meta-llama/llama-3.1-8b-instruct:free`) |
|---|---:|---:|
| Top-1 Accuracy | %92.59 | %88.89 |
| Category Accuracy | %92.59 | %88.89 |
| p95 Latency | 8.52 ms | 5.84 ms |
| Invalid Clip ID | 0 | 0 |
| Fallback Accuracy | %100.0 | %88.89 |
