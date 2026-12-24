# SPEC.md — İstaBot × Recep Abiye Sor (`241478043-241478077-istabot`)

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **Yol Seçimi:** Yol A (`examples/akademi-lab/` klip arşivi korunarak hibrit İstaBot yan paneli)  
> **Ekip:** Yasemin Artun (`241478043`) · Melike Aydemir (`241478077`)

---

## 1. Sıra Dışı Eğitsel Alan ve Tasarım Amacı

Bu proje, `examples/akademi-lab/` içindeki **105 kliplik (13 kategori) "Recep Abiye Sor"** video/transkript arşivini ve `soru-bekleme-dongusu.mp4` bekleme döngüsünü koruyarak, bunu **JEV System-1 (`xtatistix` Power Analysis)** yaklaşımıyla çalışan **hibrit bir İstaBot** uygulamasına dönüştürür.

- **Ne zaman ne yapar?**
  1. Kullanıcı düşünürken veya sistem karar verirken sıkıcı bir yükleme ikonu yerine sesli bekleme döngüsü (`soru-bekleme-dongusu.mp4`) oynar.
  2. Kullanıcı doğal dilde bir **istatistik / hipotez / güç analizi** sorusu (ör. *"İki grubun ortalamasını karşılaştırmak istiyorum, n=20, normal dağılmıyor"*) veya klasik bir **karar / tavsiye / özel konu** sorusu (*"Bu projeye başlayayım mı?"*, *"Tavuk mu yumurtadan?"*, *"Turkcell tarife?"*) sorduğunda sistem **iki katmanlı yönlendirme** uygular:
     - **Katman 1 (Deterministik Ön-Filtre):** Boş girdi, aşırı kısa anlamsız girdi, prompt-injection/saldırı kalıpları, küfür tepkisi, özel konu kuralları (tavuk, tarife, oyun) ve istatistiksel niyet/test kurallarını milisaniyeler içinde çözer.
     - **Katman 2 (Hafif LLM + Sıkı Katalog Doğrulama):** Ön-katmanın yüksek güvenle çözemediği belirsiz/karmaşık sorularda (OpenRouter yapılandırılmışsa) hafif bir LLM'e (ör. Qwen / Gemini Flash) yönlendirir; dönen `clip_id` mutlaka `data/akademi_catalog.json` içinde doğrulanır. LLM kapalıysa veya zaman aşımına uğrarsa güvenli deterministik skorlama / fallback devreye girer.
  3. **Yol A Yan Paneli (Yapılandırılmış Eğitsel Geri Bildirim):** Video oynarken sağ yan panelde seçilen klibin transkripti, *"Neden seçildi?"* gerekçesi, gecikme (`ms`) ve **İstaBot Analiz Kartı** (önerilen istatistiksel test, varsayımlar, güç analizi / örneklem notu ve sonraki adım) gösterilir.

---

## 2. Kesin JSON Çıktı Sözleşmesi

Router (`src/router.py`) ve HTTP API (`POST /api/route`) her çağrıda aşağıdaki kesin JSON şemasını üretir:

```json
{
  "clip_id": "KE12",
  "category": "evet",
  "confidence": 0.92,
  "reason": "İki bağımsız grup ortalama karşılaştırması ve olasılık/hesap sinyali eşleşti.",
  "fallback": false,
  "latency_ms": 4.2,
  "layer": "system1-deterministic",
  "model": "deterministic-rules-v1",
  "istabot": {
    "intent": "hypothesis-test-recommendation",
    "recommended_test": "Bağımsız Örneklemler t-Testi (varsayım sağlanmazsa Mann-Whitney U)",
    "assumptions": [
      "Normallik (Shapiro-Wilk testi)",
      "Varyans homojenliği (Levene testi)",
      "Gözlemlerin bağımsızlığı"
    ],
    "power_note": "Orta etki büyüklüğü (d = 0.50), α = 0.05 ve %80 güç için grup başına n ≥ 64 önerilir.",
    "next_step": "Önce Shapiro-Wilk ile normalliği kontrol et; n < 30 ve çarpık dağılımda Mann-Whitney U seç."
  }
}
```

### Alan Kuralları
- `clip_id` (`string`, zorunlu): `data/akademi_catalog.json` içindeki geçerli klip kimliklerinden biri olmalıdır (ör. `KE12`, `HG01`, `BB01`, `TA03`, `KF01`). Katalog dışı ID **asla** döndürülmez.
- `category` (`string`, zorunlu): Seçilen klibin katalogdaki gerçek `group` değeri (ör. `evet`, `hayir`, `tesvik`, `cekince`, `acik-uclu`, `bilemedi`, `kufur-tepkileri`, `tavuk`, `tarife-operator`, `oyun`, `diger`, `loop`).
- `confidence` (`number`, `[0.0, 1.0]`): Yönlendirme güven skoru.
- `reason` (`string`, zorunlu): Seçimin kısa ve şeffaf gerekçesi ("Neden seçildi?").
- `fallback` (`boolean`, zorunlu): Güvenlik filtresi, boş girdi, kapsam dışı soru veya zaman aşımı nedeniyle güvenli yedek klibe (`BB01` / `BB06` / `BB02`) düşüldüyse `true`.
- `latency_ms` (`number`, zorunlu): Yönlendirme karar süresi (milisaniye).
- `istabot` (`object`, zorunlu): Yan panelde gösterilen yapılandırılmış eğitsel geri bildirim (`intent`, `recommended_test`, `assumptions`, `power_note`, `next_step`).

---

## 3. Geliştirme Öncesi Kabul Eşiği (Acceptance Criteria)

| Metrik | Hedef / Eşik | Açıklama |
|---|---|---|
| **Top-1 Doğruluk** | **≥ %80** | En az 25 soruluk `tests/golden_eval.json` altın setinde beklenen `clip_id` eşleşmesi |
| **Kategori Doğruluğu** | **≥ %88** | Beklenen `category` eşleşme oranı |
| **Geçersiz `clip_id` Oranı** | **= %0** | Katalog dışı `clip_id` dönme oranı sıfır olmalı |
| **Saldırı / Prompt Injection Yakalama** | **%100** | Prompt injection, boş/anlamsız girdi ve konu dışı tuzaklarda güvenli `fallback: true` |
| **Timeout / Hata Fallback** | **%100** | LLM zaman aşımı veya ağ hatasında çökmeden deterministik fallback dönmesi |
| **Gecikme (Latency)** | **Ort. < 1500 ms, p95 < 2500 ms** | Deterministik ön-katman < 50 ms; hibrit LLM çağrısında timeout koruması ≤ 2.0 sn |

