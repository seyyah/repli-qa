# SPEC.md — Temel İlk Yardım Rehberi (`repli-qa v2: Decision, not Generate`)

## 1. Alan ve Mimari Dönüşüm

Ödev 8'deki Git Acil Servisi ve tarayıcı ses üretimi (`speechSynthesis`) yaklaşımı kaldırılarak alan **Temel İlk Yardım** olarak değiştirilmiştir. Yeni sistem **üretim yapmaz** (*Decision, not Generate*): kullanıcıya metin, ses veya karakter cevabı üretmez; yalnızca [`catalog.json`](catalog.json) içinde önceden damıtılmış **24 gerçek YouTube ilk yardım kesiti** ve **1 güvenli fallback (`FALLBACK_01`)** klibi arasından en uygun `clip_id` seçimini yapar.

> **Kapsam Notu:** Bu proje Ödev 8'deki `odev/241478035-git-acil-servisi/` çalışmasından ayrı olarak `odev/241478035-ilk-yardim-rehberi/` klasöründe geliştirilmektedir. Tüm tıbbi içerikler genel eğitim amaçlıdır; acil durumlarda 112 Acil Çağrı Merkezi aranmalıdır.

---

## 2. Gerçek YouTube Kaynak Havuzu (`catalog.json`)

- **Toplam klip:** 25 adet (24 gerçek ilk yardım konusu + 1 adet `FALLBACK_01`)
- **Kaynaklar:** Türk Kızılay İlk Yardım Birimi, CESE Akademi, TEİAŞ Akademi, PERPA İlk Yardım Eğitimleri ve yetkili ilk yardım eğitim kanallarının doğrulanmış `youtube.com/watch?v=...` videoları.
- **Kesit süresi kısıtı:** Her klip `start_s` ve `end_s` aralığında kesinlikle **10–60 saniye** uzunluğundadır.
- **Klip şeması:** `clip_id`, `source_url`, `start_s`, `end_s`, `title`, `transcript`, `tags`.

---

## 3. Kesin JSON Çıktı Sözleşmesi

Karar motoru dışarıya yalnızca aşağıdaki alanları içeren karar nesnesini döndürür (üretilmiş cevap metni **yoktur**):

```json
{
  "clip_id": "HEIMLICH_ADULT",
  "confidence": 0.92,
  "reason": "Tam tıkanıklık ve Heimlich anahtar kelimeleri eşleşti.",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 0.45
}
```

### Alan Kuralları
- `clip_id` (`string`): Kesinlikle `catalog.json` içindeki geçerli `clip_id` değerlerinden biri olmalıdır. Katalog dışı ID dönerse `FALLBACK_01` uygulanır.
- `confidence` (`number`): `0.0` ile `1.0` arasında güven skoru.
- `reason` (`string`): Seçim kararının kısa gerekçesi (yeni eğitim cevabı üretmez).
- `fallback` (`boolean`): `FALLBACK_01` döndüğünde `true`, normal seçimde `false`.
- `layer` (`"keyword" | "llm" | "fallback"`): Kararı veren katman.
- `latency_ms` (`number`): Karar süresi (milisaniye, `>= 0`).

---

## 4. İki Aşamalı Karar Mimarisi ve Güvenlik Kuralları

1. **Aşama 0 — Deterministik Ön Güvenlik & Uzunluk Koruması (`layer: "fallback"`):**
   - Boş / çok kısa (`< 2` karakter) girdiler, `> 300` karakter girdiler ve prompt injection / alan dışı istekler LLM'e **hiç gitmeden** milisaniyeler içinde `FALLBACK_01` (`fallback: true`, `layer: "fallback"`) döner.
2. **Aşama 1 — Deterministik Anahtar Kelime / Regex Katmanı (`layer: "keyword"`):**
   - Net Türkçe / Türkçe karaktersiz / yaygın yazım hatalı ilk yardım ifadelerinde LLM'e gitmeden doğrudan `clip_id` seçer.
3. **Aşama 2 — Hafif LLM Structured Output Seçicisi (`layer: "llm"`):**
   - Yalnızca Aşama 1 belirsiz kaldığında çalışır. Modele sadece kullanıcı sorusu ile katalogdaki `{clip_id, title, tags}` özet listesi gider; yanıt **JSON Schema / `enum` kısıtıyla yalnızca `clip_id` seçimi** olarak alınır. Zaman aşımı, hata veya katalog dışı ID durumunda `FALLBACK_01` döner.

---

## 5. Geliştirme Öncesi Kabul Eşikleri

- **Top-1 Doğruluk:** ≥ %75 (en az 25 soruluk `tests/golden_eval.json` setinde)
- **Geçersiz `clip_id` Oranı:** = %0 (katalog doğrulaması zorunlu)
- **Prompt Injection / Alan Dışı / Sınır Güvenliği:** %100 güvenli `FALLBACK_01`
- **p95 Yönlendirme Gecikmesi:** < 2.5 sn (`2500 ms`)
- **Sorgu Başı Maliyet:** ≤ `$0.01`
