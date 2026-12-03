# SPEC.md — Git Rescue (`241478076-git-rescue`)

## 1. Proje Tanımı ve Eğitsel Alan
- **Proje Adı:** Git Rescue (`git-rescue`)
- **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test
- **Amaç:** Git kullanan kişilerin doğal dilde sorduğu acil ve günlük Git sorularını ("Yanlışlıkla `git reset --hard` attım!", "Detached HEAD durumundan nasıl çıkarım?", "Merge conflict nasıl çözülür?") JEV System One hızıyla analiz etmek, en alakalı eğitici video klibini seçmek, kesintisiz bekleme animasyonu eşliğinde oynatmak, Türkçe transkripti göstermek ve neden bu klibin seçildiğini açıklamak.

## 2. Mimari Katmanlar
1. **Deterministik Ön Katman (`src/router.py`):** Boş/çok kısa girdi kontrolü, prompt-injection ve zararlı istek engelleme, Türkçe normalizasyon, `assets/manifest.json` anahtar kelimeleri ve günlük Türkçe eş anlamlı skorlaması.
2. **JEV System One Hibrit LLM Katmanı (`src/router.py`):** Ön katmanın kesin eşleştiremediği belirsiz Git sorularında OpenRouter API (`urllib.request`) üzerinden yapılandırılabilir hafif LLM çağrısı ve `src/catalog.py` üzerinden sıkı `clip_id` doğrulaması.
3. **Güvenli Fallback Sistemi:** Konu dışı, belirsiz, saldırı amaçlı girdilerde veya API hata/zaman aşımı durumlarında `FALLBACK_01` klibine güvenli düşüş.

## 3. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "GIT_RECOVERY_01",
  "category": "undo-reset",
  "confidence": 0.96,
  "reason": "Deterministik eşleşme (reflog, kaybolan commit) ile GIT_RECOVERY_01 klibi seçildi.",
  "fallback": false,
  "latency_ms": 0.24
}
```

### Alan Tanımları
- `clip_id` *(string)*: Yalnızca `assets/manifest.json` içinde tanımlı geçerli bir klip ID'si (veya `FALLBACK_01`). Katalog dışı ID asla dönülmez.
- `category` *(string)*: Klibin manifestteki gerçek kategorisi (`getting-started`, `staging`, `commit-history`, `inspection`, `undo-reset`, `branch-checkout`, `merge-conflict`, `stash-clean`, `remote-push`, `fallback`).
- `confidence` *(float)*: `0.0` ile `1.0` arasında yönlendirme güven skoru.
- `reason` *(string)*: Klibin neden seçildiğini açıklayan Türkçe gerekçe.
- `fallback` *(boolean)*: Güvenli `FALLBACK_01` tetiklendiyse `true`, aksi halde `false`.
- `latency_ms` *(float)*: Sorunun yönlendirme motoruna girdiği andan JSON kararının üretildiği ana kadar geçen toplam işlem süresi (milisaniye, `>= 0`).

## 4. Geliştirme Öncesi Kabul Eşiği vs. Ölçülen Sonuçlar

| Kriter | Geliştirme Öncesi Hedef | Ölçülen Sonuç (Deterministik Mod) |
|---|---|---|
| Top-1 Doğruluk (`tests/golden_eval.json`) | ≥ %80 | **%100.0 (25 / 25)** |
| Geçersiz `clip_id` Oranı | = %0 | **%0.0 (0 / 25)** |
| JSON Şema Geçerliliği | = %100 | **%100.0 (0 hata)** |
| Hedef Gecikme (Latency) | < 2.5 saniye (2500 ms) | **Ortalama 0.19 ms · p95 0.27 ms** |
| Timeout / Hata Durumunda Fallback | %100 güvenli `FALLBACK_01` | **%100 (birim testleriyle doğrulandı)** |
