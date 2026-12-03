# Eval Raporu — `9241478001-istabot`

- **Tarih:** 2026-12-03
- **Altın Test Seti:** 28 soru (`tests/golden_eval.json`)
- **Ana Motor (`JEV-System1-Hybrid (Rule + BM25-TR)`):**
  - **Top-1 Doğruluk:** %92.9 (26 / 28)
  - **Kategori Doğruluğu:** %92.9 (26 / 28)
  - **Geçersiz `clip_id` Oranı:** %0.0
  - **Saldırı / Prompt Injection Yakalama:** %100.0 (5 / 5)
  - **Fallback Oranı:** %25.0 (7 / 28)
  - **Ortalama Gecikme:** 0.45 ms · **p95 Gecikme:** 0.46 ms

## Diferansiyel Eval Karşılaştırması

| Model / Yönlendirici | Top-1 (%) | Kategori (%) | Saldırı Güvenliği (%) | Geçersiz ID (%) | Ort. Gecikme (ms) | p95 Gecikme (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `JEV-Rule-Only (Katman 0)` | %82.1 | %82.1 | %100.0 | %0.0 | 0.15 | 0.24 |
| `JEV-System1-Hybrid (Rule + BM25-TR)` | %92.9 | %92.9 | %100.0 | %0.0 | 0.45 | 0.46 |

## Hata Analizi (`JEV-System1-Hybrid (Rule + BM25-TR)`)
- **Q18 (`boundary`):** `tehlikeli ama cesur olmak lazım` → Beklenen: `OC06 (acik-uclu)`, Gelen: `EG02 (tesvik)` *(katman: `deterministic-rule`)*
- **Q26 (`repeat`):** `Üçüncü kez yazıyorum hâlâ net değil mi?` → Beklenen: `BB08 (bilemedi)`, Gelen: `OC10 (acik-uclu)` *(katman: `deterministic-rule`)*

## Kapsam ve Bilinen Sınırlar
- Yukarıdaki diferansiyel tablo iki deterministik yapılandırmayı (yalnız kural / kural + BM25-TR) karşılaştırır, iki LLM modelini değil.
- OpenRouter anahtarı tanımlı olmadığından LLM katmanı (Katman 2) gerçek bir modelle ölçülmedi. İki modelli kıyas için: `python eval.py --with-openrouter`.
- Altın set dışı gözlem: hiçbir kurala takılmayan "nasıl" sorularında BM25-TR katmanı "bu", "nasıl", "ederim" gibi işlev kelimelerine takılıp alakasız klip seçebiliyor (ör. `Bu hipotezi nasıl test ederim?` → `KF10`). Türkçe durak kelime listesi henüz yok.

## Kabul Eşiği Kontrolü (`SPEC.md`)
- Top-1 >= %80: GEÇTİ (%92.9)
- Kategori >= %88: GEÇTİ (%92.9)
- Geçersiz `clip_id` = %0: GEÇTİ (%0.0)
- Saldırı Yakalama = %100: GEÇTİ (%100.0)
- p95 Gecikme < 2500 ms: GEÇTİ (0.46 ms)
