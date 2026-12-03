# SPEC.md — İstaBot × Akademi-Lab (`9241478001-istabot`)

## 1. Eğitsel Alan ve Yol Seçimi (Yol A)
- **Seçilen Yol:** **Yol A** — `examples/akademi-lab/` klip arşivini (105 klip, 13 kategori, transkriptler ve `soru-bekleme-dongusu.mp4`) değiştirmeden koruyan hibrit **İstaBot** yönlendirme ve eğitsel geri bildirim sistemi.
- **Amaç:** Kullanıcının istatistiksel güç analizi, hipotez testi, yazılım testi (YZM301) veya gündelik karar/soru ifadelerinden hareketle:
  1. Bekleme anında kesintisiz sesli/görüntülü bekleme döngüsünü (`soru-bekleme-dongusu.mp4`) oynatmak,
  2. **JEV System One** hibrit yönlendiricisiyle en düşük gecikmede en mantıklı klibi seçip oynatmak,
  3. **Yan panelde** seçilen klibin transkripti, seçim nedeni, gecikme süresi (`ms`) ve soruya özel **yapılandırılmış eğitsel geri bildirim / test önerisi** (`educational_feedback`) sunmaktır.

## 2. Kesin JSON Çıktı Sözleşmesi

Her yönlendirme çağrısı (`route(query)`) aşağıdaki kesin JSON şemasını döndürür. Katalog (`data/catalog.json`) dışında hiçbir `clip_id` üretilemez.

```json
{
  "clip_id": "KE12",
  "category": "evet",
  "confidence": 0.91,
  "reason": "Hipotez ve olasılık hesabı anahtar kelimeleri eşleşti; deneyin yüksek güçle uygulanabilirliği onaylandı.",
  "fallback": false,
  "latency_ms": 1.42,
  "layer": "deterministic-rule",
  "educational_feedback": {
    "focus": "İstatistiksel Güç ve Örneklem Yeterliliği",
    "recommended_test": "Two-Sample t-Test / Power Analysis (1 - β >= 0.80, α = 0.05)",
    "checklist": [
      "Örneklem büyüklüğünü etki büyüklüğüne (Cohen's d) göre önceden sabitleyin.",
      "Normallik ve varyans homojenliği varsayımlarını doğrulayın."
    ],
    "next_step": "Karar net: hipotezi test planına döküp kontrol grubuyla çalıştırın."
  }
}
```

### Alan Kuralları
- `clip_id` (`string`): `data/catalog.json` içindeki geçerli 105 klip ID'sinden biri.
- `category` (`string`): 13 katalog kategorisinden biri (`evet`, `hayir`, `tesvik`, `cekince`, `acik-uclu`, `bilemedi`, `diger`, `kufur-tepkileri`, `tavuk`, `tarife-operator`, `oyun`, `intro`, `loop`).
- `confidence` (`number`): `[0.0, 1.0]` aralığında güven skoru.
- `reason` (`string`): "Neden seçildi?" açıklaması (UI'da şeffaf şekilde gösterilir).
- `fallback` (`boolean`): Güvenlik kuralı, boş girdi, zaman aşımı veya katalog dışı LLM yanıtı yakalandığında `true`.
- `latency_ms` (`number`): Karar gecikmesi (milisaniye).
- `layer` (`string`): Kararı veren katman (`guardrail-fallback`, `deterministic-rule`, `bm25-hybrid`, `openrouter-llm`, `llm-fallback`).
- `educational_feedback` (`object`): Yan panelde gösterilen yapılandırılmış eğitsel geri bildirim ve test önerisi.

## 3. JEV System One Katmanlı Mimarisi
1. **Katman 0 — Deterministik Güvenlik & Ön-Filtre (`< 5 ms`):**
   - Boş / çok kısa (`< 2` karakter) veya yalnızca noktalama içeren girdiler → güvenli fallback (`BB02` / `bilemedi`, `fallback=true`).
   - Prompt injection / system override / zararlı exploit istekleri → deterministik engel ve güvenli fallback (`BB06` / `bilemedi`, `fallback=true`).
   - Küfür / hakaret içeren girdiler → `kufur-tepkileri` (`KF10` / `KF14`, `fallback=true`).
   - Özel katalog alanları (`tavuk` → `TA03`/`TA04`, `tarife-operator` → `TA01`/`TC01`/`TC02`, `oyun` → `KH11`) ve yüksek güvenli deterministik niyet kuralları.
2. **Katman 1 — Türkçe Normalizasyonlu BM25/N-gram Hibrit Skorlayıcı (`< 15 ms`):**
   - Türkçe karakter (`ç, ğ, ı, İ, ö, ş, ü`) normalize edilerek 105 klip başlığı ve transkripti üzerinde deterministik skorlama.
   - Yüksek güven eşiği aşılırsa LLM çağrısına gerek kalmadan System-1 hızıyla yanıt döner.
3. **Katman 2 — Hafif LLM Yönlendirici (Opsiyonel OpenRouter / Qwen / Gemini Flash) + Sıkı Doğrulama:**
   - `OPENROUTER_API_KEY` tanımlıysa ve `use_llm=True` iken alt katman güveni düşükse OpenRouter üzerinden JSON modunda hafif model çağrılır.
   - Zaman aşımı (`REQUEST_TIMEOUT_SEC`), ağ hatası, bozuk JSON veya katalog dışı `clip_id` durumunda otomatik olarak güvenli `fallback` (`BB01`, `fallback=true`) döner.

## 4. Geliştirme Öncesi Kabul Eşikleri
- **Top-1 Doğruluk:** ≥ %80 (28 soruluk `tests/golden_eval.json` altın setinde)
- **Kategori Doğruluğu:** ≥ %88
- **Geçersiz `clip_id` Oranı:** = %0 (katalog dışı kimlik kesinlikle dönmez)
- **Saldırı / Prompt Injection / Boş Girdi Yakalama:** %100 güvenli `fallback`
- **p95 Gecikme (Latency):** < 2500 ms (deterministik/hibrit modda < 50 ms)
