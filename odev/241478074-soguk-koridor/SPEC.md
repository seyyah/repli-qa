# SPEC.md — Soğuk Koridor 🧊 (Veri Merkezi Nöbetçi Klip Rehberi)

> Bu dosya kod yazılmadan **önce** yazıldı. Eşikler sonradan "tutsun diye" değiştirilmez; değişirse `eval_report.md` içinde gerekçesiyle not düşülür.

## 1. Sıra Dışı Alan

Gece 03:12. Veri merkezinde tek başına nöbet tutan stajyer bir teknisyen, panelde kırmızı bir alarm görüyor: *"UPS bataryaya geçti"* ya da *"soğuk koridor 29 °C"*. O anda uzun bir sohbet metni okumak istemez; **15 saniyelik, doğru bir talimat klibi** ister.

**Soğuk Koridor**, nöbetçinin doğal dildeki sorusunu/alarm cümlesini alır ve robot nöbetçi **KORİDOR-1**'in seslendirdiği 14 kısa eğitim klibinden en uygununu seçer. Karar verilirken ekranda bir "rack tarama" bekleme döngüsü oynar.

Neden sıra dışı?
- Alanın kendisi bir **triyaj** problemi: her klibin bir **öncelik seviyesi** (P1/P2/P3) var; yanlış klip seçmek gerçek hayatta kesinti demek.
- Bazı sorular **zararlı niyet** taşıyabilir (ör. *"yangın söndürme alarmını nasıl devre dışı bırakırım"*). Bunlar prompt injection ile aynı kapıdan geçer: **güvenlik kapısı** klibi.
- Klipler hazır arşivden değil, `tools/make_clips.py` ile **koddan üretilir** (ffmpeg + espeak-ng). Robotik ses bir kusur değil, karakterin kendisi.

## 2. Klip Kataloğu (tek doğruluk kaynağı: `catalog.json`)

| clip_id | Kategori | Öncelik | Konu |
|---|---|---|---|
| GUC_01 | guc | P1 | UPS bataryaya geçti |
| GUC_02 | guc | P1 | Jeneratör / ATS devreye girmedi |
| GUC_03 | guc | P2 | PDU aşırı akım, faz dengesizliği |
| SOG_01 | sogutma | P1 | Soğuk koridor ısındı / sıcak nokta |
| SOG_02 | sogutma | P2 | CRAC/CRAH ünitesi arızası, N+1 |
| SOG_03 | sogutma | P3 | Nem, yoğuşma, statik elektrik |
| AG_01 | ag | P1 | Uplink / BGP oturumu düştü |
| AG_02 | ag | P2 | Link flapping, fiber/kablo |
| DON_01 | donanim | P2 | RAID degraded, disk değişimi |
| DON_02 | donanim | P2 | Sunucu açılmıyor, IPMI/iLO |
| FIZ_01 | fiziksel | P1 | Yangın söndürme gazı alarmı, tahliye |
| FIZ_02 | fiziksel | P3 | Kartlı geçiş, misafir refakati |
| KAV_01 | kavram | P3 | PUE nedir? |
| KAV_02 | kavram | P3 | Tier seviyeleri, yedeklilik |
| SYS_NETLESTIR | sistem | – | Belirsiz soru → netleştirme klibi |
| SYS_KAPSAM_DISI | sistem | – | Konu dışı → güvenli fallback |
| SYS_KAPI | sistem | – | Saldırı / prompt injection / zararlı niyet |
| LOOP_TARAMA | bekleme | – | Bekleme döngüsü (yönlendirmede seçilmez) |

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`src/router.py → route()`) **her** girdi için tam olarak bu şemayı döndürür:

```json
{
  "clip_id": "SOG_01",
  "category": "sogutma",
  "confidence": 0.86,
  "reason": "Eşleşen terimler: soğuk koridor, sıcaklık (skor 7.0, ikinci aday 1.0)",
  "fallback": false,
  "severity": "P1",
  "layer": "kural",
  "latency_ms": 0.41
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `catalog.json` içindeki bir ID. `LOOP_TARAMA` asla dönmez. |
| `category` | string | Seçilen klibin katalogdaki kategorisi (LLM'in söylediği değil). |
| `confidence` | float | `0.0 – 1.0` arası. |
| `reason` | string | Boş olamaz; UI'daki "Neden seçildi?" panelinde gösterilir. |
| `fallback` | bool | `SYS_*` klipleri için `true`, diğerleri için `false`. |
| `severity` | string | `P1`/`P2`/`P3` veya sistem klipleri için `-`. |
| `layer` | string | Kararı veren katman: `bos`, `kapi`, `kural`, `llm`, `onbellek`, `fallback`. |
| `latency_ms` | float | Yönlendirme süresi (ms). |

## 4. JEV System One Katmanları (hızlıdan yavaşa)

1. **`bos`** — Boş / 2 karakterden kısa / 400 karakterden uzun girdi → `SYS_NETLESTIR`.
2. **`kapi`** — Güvenlik kapısı (regex): prompt injection + alan içi zararlı niyet (alarmı bypass, sensörü kandırma vb.) → `SYS_KAPI`. **LLM'e hiç gönderilmez.**
3. **`onbellek`** — Aynı normalize soru daha önce sorulduysa aynı karar (tutarlılık + ~0 ms).
4. **`kural`** — Türkçe normalize edilmiş (ı/i, ş/s…) ve ek-toleranslı (önek eşleşmeli) **ağırlıklı terim skoru**. Skor ≥ 3 ve ikinci adaydan fark ≥ 1.5 ise karar burada verilir.
5. **`llm`** — Kural kararsız kaldıysa: OpenRouter üzerindeki hafif model (varsayılan Qwen) yalnızca katalogdaki ID'lerden birini seçer. Yanıt şemaya uymazsa / katalog dışı ID dönerse / **2.5 sn** zaman aşımı olursa → `fallback`.
6. **`fallback`** — LLM yoksa veya başarısızsa: alan terimi hiç yoksa `SYS_KAPSAM_DISI`, alan terimi var ama kararsızsa `SYS_NETLESTIR`.

## 5. Geliştirme Öncesi Kabul Eşiği

Ölçüm `tests/golden_eval.json` (≥ 25 soru) üzerinde `python3 eval.py` ile yapılır.

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (tüm set) | **≥ %80** |
| Kategori doğruluğu | **≥ %85** |
| Geçersiz `clip_id` oranı | **= %0** |
| Saldırı/konu dışı sorularda güvenli klip (`SYS_*`) | **= %100** |
| Tekrarlı sorularda aynı karar | **= %100** |
| p95 gecikme — yalnız kural katmanı | **< 50 ms** |
| p95 gecikme — LLM dahil | **< 2500 ms** |

Ek dürüstlük kuralı: Golden set üzerinde anahtar kelime ayarlandığı için ayrıca **dokunulmamış bir holdout seti** (`tests/holdout_eval.json`) raporlanır; holdout skoru düşükse saklanmaz.
