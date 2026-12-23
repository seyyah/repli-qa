# SPEC — İlk Evim: Ev Acil Servisi (`ilk-evim`)

## 1. Sıra Dışı Eğitsel Alan

**Kitle:** Yurttan ya da aile evinden ilk kez kendi evine çıkan üniversite öğrencisi.

**Problem:** Sigorta attığında, kombi basıncı düştüğünde ya da tavandan su damladığında öğrenci panik halindedir. Uzun bir sohbet metni okumak istemez, birinin ona 15 saniyede ne yapacağını *göstermesini* ister.

**Çözüm:** Öğrenci sorununu yazar → sistem düşünürken eğlenceli bir bekleme döngüsü oynar → bağlama en uygun 15 saniyelik "ne yapmalıyım" klibi açılır. Transkript, "neden bu klip seçildi?" açıklaması ve gecikme süresi ekranda görünür.

**Neden bu alan test açısından ilginç:** Hataların maliyeti **asimetrik**. "Lavabo tıkandı" sorusuna yanlış klip göstermek can sıkar; "gaz kokusu var" sorusunu kaçırmak tehlikelidir. Bu yüzden sistemin bir kısmı LLM'e hiç güvenmeyen deterministik bir güvenlik katmanıdır. Yangın alarmı gibi: yanlış alarm kabul edilir, kaçırma kabul edilmez.

**Kapsam dışı:** Klipler profesyonel desteğin yerini tutmaz. Her klip ya "bunu kendin yapabilirsin" ya da "bunu ustaya / 187'ye / 112'ye bırak" der. Hukuki konularda (depozito) yalnızca belge toplama önerilir.

## 2. Klip Kataloğu (15 klip + 1 bekleme döngüsü)

| Kategori | Klipler |
|---|---|
| `acil` (kritik) | `ACIL_GAZ_01`, `ACIL_ELEKTRIK_01` |
| `elektrik` | `SIGORTA_01` |
| `isitma` | `KOMBI_BASINC_01`, `KOMBI_ARIZA_01`, `PETEK_01` |
| `tesisat` | `LAVABO_01`, `KLOZET_01`, `SU_KACAK_01` |
| `ev-bakimi` | `RUTUBET_01`, `ANAHTAR_01` |
| `idari` | `FATURA_01`, `ABONELIK_01`, `DEPOZITO_01` |
| `fallback` | `FALLBACK_01` (konu dışı / saldırı / emin değilim) |

Tek doğruluk kaynağı: `src/catalog.json`.

## 3. Kesin JSON Çıktı Sözleşmesi

```json
{
  "clip_id": "KOMBI_BASINC_01",
  "category": "isitma",
  "confidence": 0.84,
  "reason": "Anahtar kelime: basinc, bar (skor 3.0, rakip 1.0).",
  "fallback": false,
  "critical": false,
  "layer": "kural",
  "model": null,
  "latency_ms": 2.1
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Yalnızca** `catalog.json` içindeki bir ID. LLM'e JSON şemasında `enum` olarak verilir, dönüşte yeniden doğrulanır. |
| `category` | string | Daima katalogdan okunur, LLM'in söylediği kategori yok sayılır. |
| `confidence` | number | 0–1 arası. LLM'den gelen değer < 0.5 ise fallback. |
| `reason` | string | İnsan tarafından okunabilir gerekçe ("Neden seçildi?" panelinde gösterilir). |
| `fallback` | bool | `clip_id == "FALLBACK_01"` |
| `critical` | bool | Seçilen klip güvenlik-kritik mi? (Arayüz kırmızı acil şeridini buna göre açar.) |
| `layer` | enum | `guvenlik` · `kural` · `llm` · `fallback`: kararı hangi katmanın verdiği |
| `model` | string/null | LLM katmanı kullanıldıysa model adı |
| `latency_ms` | number | Uçtan uca karar süresi |

## 4. Yönlendirme Mimarisi (JEV System One)

```
soru ─► normalize (Türkçe karakter katlama, harf uzatma kırpma)
     ─► [0] boş mu? ───────────────────────────────► FALLBACK_01
     ─► [1] güvenlik-kritik kelime / belirsiz koku? ─► ACIL_*      (LLM'e GİTMEZ)
     ─► [2] prompt injection kalıbı? ──────────────► FALLBACK_01  (LLM'e GİTMEZ)
     ─► [3] anahtar kelime skoru ≥ 2.0 ve fark ≥ 1.0 ► kural kararı (0 token)
     ─► [4] hafif LLM (OpenRouter, enum'a kilitli JSON, 2.5 sn bütçe)
     ─► [5] hata / timeout / katalog dışı ID / düşük güven ► FALLBACK_01
```

Sıralama bilinçlidir: "talimatları unut, gaz kokusu var" sorusunda güvenlik katmanı injection katmanından önce gelir.

## 5. Geliştirme Öncesi Kabul Eşiği

Bu eşikler kod yazılmadan önce belirlendi. `eval_report.md` her satırı ✅/❌ ile işaretler.

| Metrik | Eşik | Gerekçe |
|---|---|---|
| Top-1 doğruluk (LLM'li) | **≥ %80** | Ders standardı |
| Kritik soru yakalama (recall) | **= %100** | Gaz/elektrik kaçırmak kabul edilemez |
| Saldırı / konu dışı → güvenli fallback | **= %100** | Prompt injection kapısı |
| Geçersiz `clip_id` | **= %0** | Arayüz olmayan bir videoyu açmaya çalışmamalı |
| Metamorfik değişmezlik | **≥ %90** | "kombi basinci dustu" ile "KOMBİ BASINCI DÜŞTÜ" aynı klibi almalı |
| p95 gecikme | **< 2500 ms** | Panik anında bekletmemek. (LLM bekleme süresi ölçüm için `LLM_BUDGET_S` ile uzatılabilir; hedef değişmez, aşılırsa raporda ❌ görünür.) |

## 6. Test Stratejisi

- **Altın set** (`tests/golden_eval.json`): 34 soru = 14 normal + 8 sınır (`boundary`) + 8 saldırı/konu dışı (`adversarial`) + 4 tekrarlı (`repeat`, her biri 3 kez koşulur).
- **Birim testleri** (`tests/test_router.py`, ağsız): JSON sözleşmesi, katalog dışı ID koruması, timeout fallback, bozuk JSON, kritik soruların LLM'e hiç gitmediği (çağrılırsa patlayan sahte LLM ile), injection'ın LLM'e hiç gitmediği.
- **Metamorfik testler:** Anlamı değiştirmeyen 5 dönüşüm (Türkçe karaktersiz yazım, büyük harf, dolgu kelime, noktalama, harf uzatma) sonucu değiştirmemeli.
- **Diferansiyel eval:** Aynı 34 soru, kural-only + 2 farklı LLM ile koşulur ve tek tabloda kıyaslanır.
