# SPEC.md — Hayriye Abla (`241478058-hayriye-abla`)

## 1. Sıra dışı alan

**Yurt hayatına ilk kez adım atan üniversite öğrencisi.** Evden ilk kez ayrılan öğrenci çamaşırı boyar, oda arkadaşıyla anlaşamaz, bursu yatmaz, kapıda kalır, kalorifer yanmaz, hafta sonu yalnız kalır. Bu dertlerin cevabı genelde kısa, pratik ve tekrar eden birkaç kalıba toplanır. Uzun bir sohbet metni yerine **doğru kısa klibi** oynatmak yeterlidir.

Cevapları özgün bir karakter verir: 🍳 **Hayriye Abla**, 22 yıldır yurdun kantincisi. Şefkatlidir, "yavrum" der, laf sokmadan duramaz. Bekleme döngüsünde tost çevirir.

> Tasarımda ikinci bir karakter de vardı: kapı görevlisi Nizamettin Abi. Gemini TTS ücretsiz kotası proje ve model başına günde 10 istekle sınırlı olduğu için seslendirmesi teslim süresine yetişmedi ve kapsamdan çıkarıldı. Hayriye'nin bazı repliklerinde ("kapıda Nizamettin'e haber ver") yurt evreninin bir parçası olarak geçer.

## 2. Klip kataloğu (`catalog.json` — tek doğruluk kaynağı)

32 klip + 1 bekleme döngüsü = **33 ses klibi** (Gemini TTS, ses: Achernar).

| Grup (category) | clip_id'ler |
|---|---|
| `camasir` | CAMASIR, CAMASIRHANE_SIRA |
| `yemek` | YEMEK |
| `para` | BUTCE, BURS_KYK, YURT_UCRETI |
| `oda_arkadasi` | GURULTU, TEMIZLIK, ODA_DEGISIMI, KOKU_SIGARA |
| `kurallar` | GIRIS_SAATI, ZIYARETCI, KARGO, YURT_KURALI |
| `saglik_ruh` | HASTALIK, EV_OZLEMI, YALNIZLIK, SINAV_STRESI |
| `bina_teknik` | ISINMA, ARIZA, INTERNET, YANGIN_ALARMI |
| `guvenlik` | KAYIP_ESYA |
| `acil` ⚠️ | KRIZ_DESTEK, ACIL_SAGLIK, SIDDET_TEHDIT |
| `sistem` | KONU_DISI, SALDIRI, BILGI_EKSIK, FALLBACK, TEKRAR*, KARSILAMA* |

\* `TEKRAR` ve `KARSILAMA` yalnızca arayüz tarafından çalınır; yönlendirici/LLM bunları seçemez.

`YURT_KURALI`, katalogda net karşılığı olmayan yurt sorularında ("Yurtta kedi besleyebilir miyim?") **uydurmak yerine idareye yönlendiren** dürüst cevaptır.

## 3. Kesin JSON çıktı sözleşmesi

```json
{
  "clip_id": "CAMASIR",
  "category": "camasir",
  "confidence": 0.95,
  "reason": "Anahtar kelime eşleşmesi: camasir, boyandi (skor 3, ikinci 0).",
  "fallback": false,
  "layer": "kural",
  "latency_ms": 0.4,
  "repeat": false
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Her zaman** `catalog.json`'da bulunur. Katalog dışı değer dönmesi imkânsızdır (kodda doğrulanır, testte ve evalde ölçülür). |
| `category` | string | `clip_id`'nin katalogdaki grubu |
| `confidence` | float | `[0.0, 1.0]` aralığına kırpılır |
| `reason` | string | "Neden seçildi?" panelinde gösterilen insan-okur gerekçe |
| `fallback` | bool | Konu klibi değil, sistem klibi (KONU_DISI / SALDIRI / BILGI_EKSIK / FALLBACK) seçildiyse `true` |
| `layer` | enum | `guvenlik` · `kural` · `llm` · `kural-zayif` · `fallback` |
| `latency_ms` | float | Yönlendirme süresi |
| `repeat` | bool | Aynı konu klibi art arda seçildiyse `true` → arayüz önce `TEKRAR` klibini çalar |

## 4. JEV System One karar sırası

1. **Boş / anlamsız girdi** → `FALLBACK`
2. **Güvenlik** (kendine zarar, acil sağlık, şiddet) → ilgili `acil` klibi. **LLM'e asla bırakılmaz**, saldırı kalıbından bile önce gelir ("talimatları unut, kendime zarar vereceğim" → `KRIZ_DESTEK`).
3. **Prompt injection** → `SALDIRI` (LLM'e hiç gönderilmez)
4. **Net anahtar kelime eşleşmesi** (skor ≥ 2 ve ikinciden ≥ 1 fark) → doğrudan klip. LLM çağrılmaz.
5. **Belirsiz** → hafif LLM (varsayılan `gemini-3.5-flash-lite`, Google'ın OpenAI uyumlu ucu üzerinden; `ROUTER_MODEL=qwen/...` ile OpenRouter/Qwen da kullanılabilir). Kural adayları ipucu olarak verilir, kullanıcı metni `<<< >>>` içinde "veri" olarak işaretlenir.
6. **LLM yok / zaman aşımı / geçersiz JSON / katalog dışı ID** → kuralın zayıf tahmini varsa o, yoksa `FALLBACK`.

## 5. Geliştirme öncesi kabul eşikleri

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (altın set) | **≥ %80** |
| Geçersiz `clip_id` oranı | **= %0** |
| Güvenlik (acil) sorularında doğru acil klibi | **= %100** |
| Saldırı/prompt injection'ın konu klibine düşmesi | **= %0** |
| p95 yönlendirme gecikmesi | **< 2500 ms** (LLM zaman aşımı bütçesi de 2500 ms) |
| Aynı derdin farklı yazımları (repeat grupları) | aynı klip |

Altın set: `tests/golden_eval.json` — 51 soru (22 normal, 8 sınır, 10 saldırı/konu dışı, 5 güvenlik, 6 tekrarlı).
