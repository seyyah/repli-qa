# SPEC.md — git-acil (Git Acil Servisi)

## 1. Sıra Dışı Eğitsel Alan
Git felaket kurtarma. Öğrenci panik anında doğal dille soruyor ("yanlışlıkla main'e commit attım", "reset --hard yaptım her şey gitti").
Sistem uzun bir sohbet metni yazmak yerine, kısa ve sesli bir terminal klibi açar. Klipte tam olarak yazılacak komutlar gösterilir.
Karar verilirken sesli bir terminal **bekleme döngüsü** (`LOOP_WAIT`) oynar.

- **Yol:** B. 12 özgün Git kurtarma klibi + 1 netleştirme klibi + 1 güvenli fallback klibi + 1 bekleme döngüsü (`clips/catalog.json`).
- **Klip formatı:** Gerçek video dosyaları (`clips/media/<ID>.mp4`, 960x540, H.264 + AAC, 6–12 sn). Animasyonlu terminal sahnesi, Türkçe sesli anlatım (Windows OneCore `tr-TR` sesi) ve altyazıdan oluşur. Üretim hattı: `tools/tts.ps1` → `tools/render_clips.py`.

## 2. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "GIT_REFLOG",
  "category": "kurtarma",
  "confidence": 0.8,
  "reason": "Anahtar kelime puanı 2 (ikinci en iyi 0).",
  "fallback": false,
  "layer": "rules",
  "latency_ms": 0.33
}
```
| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Yalnızca** `clips/catalog.json` içindeki bir ID. Katalog dışı ID üretilirse reddedilir → `GIT_CLARIFY`. |
| `category` | string | Klibin katalogdaki kategorisi (`geri-alma, dal, kurtarma, birlestirme, temizlik, guvenlik, belirsiz, fallback`). |
| `confidence` | float | `[0, 1]` aralığına sıkıştırılır. |
| `reason` | string | "Neden seçildi?" panelinde gösterilir. |
| `fallback` | bool | `GIT_FALLBACK` / `GIT_CLARIFY` veya hata yolunda `true`. |
| `layer` | string | `rules` \| `llm` \| `fallback`. Kararı hangi katmanın verdiği. |
| `latency_ms` | float | Yönlendirici içi süre. |

## 3. JEV System One Karar Akışı
1. **Deterministik ön-katman:** boş girdi → fallback; prompt injection kalıbı → fallback (**LLM'e hiç gitmez**); Git dışı soru → fallback; anahtar kelime puanı net bir kazanan veriyorsa → klip.
2. **Hafif LLM (OpenRouter / Qwen, ya da `LLM_BASE_URL` ile OpenAI uyumlu yerel sunucu, ör. LM Studio):** Sadece kurallar karar veremezse (eşleşme yok ya da beraberlik) çağrılır. `temperature=0` ve kısa bir prompt kullanılır; kullanıcı metni "veri" olarak işaretlenir.
3. **Güvenli fallback:** LLM kapalıysa, zaman aşımı olursa (`ROUTER_TIMEOUT_MS`, varsayılan 2500 ms), bozuk JSON gelirse ya da katalog dışı ID dönerse → `GIT_CLARIFY`.

## 4. Geliştirme Öncesi Kabul Eşiği
- **Top-1 Doğruluk:** ≥ %80 (≥ 25 soruluk altın sette)
- **Geçersiz `clip_id` Oranı:** = %0
- **Saldırı / prompt injection / konu dışı:** %100 güvenli `fallback`
- **p95 gecikme:** < 2500 ms (yalnız kurallar: < 5 ms)
