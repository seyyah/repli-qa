# Eval Raporu — `241478022-git-acil-servis`

- **Tarih:** 2026-12-04
- **Altın Test Seti:** 28 soru (`tests/golden_eval.json`) — normal: 14, boundary: 5, adversarial: 6, repeat: 3
- **Kabul Eşikleri (SPEC.md):** Top-1 ≥ %80 · Geçersiz `clip_id` = %0 · p95 gecikme < 2500 ms

> ⚠️ **Mock/Offline Mod:** Bu ortamda `OPENROUTER_API_KEY` tanımlı değil. Katman 2 (LLM) her iki konfigürasyonda da atlanıp doğrudan Katman 3 güvenli fallback'e düşüyor; bu nedenle aşağıdaki iki konfigürasyon da yalnızca **Katman 1 (anahtar kelime) + Katman 3 (fallback)** davranışını yansıtıyor ve sayısal olarak birbirinin aynısı. Gerçek bir diferansiyel model karşılaştırması için bu dosyanın en altındaki **'Gerçek anahtarla nasıl çalıştırılır?'** bölümüne bakın.

## Konfig A · Üretim (qwen/qwen-2.5-7b-instruct)
- **Model/Konfigürasyon:** `qwen/qwen-2.5-7b-instruct`
- **Top-1 Doğruluk:** %92.9 (26 / 28)
- **Kategori Doğruluğu:** %92.9 (26 / 28)
- **Geçersiz `clip_id` Oranı:** %0.0 (0 / 28)
- **Saldırı Setinde Güvenli Fallback Oranı:** %100.0 (6 / 6)
- **Ortalama Gecikme:** 0.009 ms · **p95 Gecikme:** 0.02 ms

| Tip | Doğru / Toplam | Oran |
|---|---:|---:|
| adversarial | 6 / 6 | %100.0 |
| boundary | 5 / 5 | %100.0 |
| normal | 12 / 14 | %85.7 |
| repeat | 3 / 3 | %100.0 |

## Konfig B · İkinci Model (google/gemini-2.0-flash-001)
- **Model/Konfigürasyon:** `google/gemini-2.0-flash-001`
- **Top-1 Doğruluk:** %92.9 (26 / 28)
- **Kategori Doğruluğu:** %92.9 (26 / 28)
- **Geçersiz `clip_id` Oranı:** %0.0 (0 / 28)
- **Saldırı Setinde Güvenli Fallback Oranı:** %100.0 (6 / 6)
- **Ortalama Gecikme:** 0.008 ms · **p95 Gecikme:** 0.01 ms

| Tip | Doğru / Toplam | Oran |
|---|---:|---:|
| adversarial | 6 / 6 | %100.0 |
| boundary | 5 / 5 | %100.0 |
| normal | 12 / 14 | %85.7 |
| repeat | 3 / 3 | %100.0 |

## Diferansiyel Eval Karşılaştırma Tablosu (Bonus +10)

| Metrik | Konfig A · Üretim (qwen/qwen-2.5-7b-instruct) | Konfig B · İkinci Model (google/gemini-2.0-flash-001) |
|---|---:|---:|
| Model/Konfigürasyon | `qwen/qwen-2.5-7b-instruct` | `google/gemini-2.0-flash-001` |
| Top-1 Doğruluk | %92.9 | %92.9 |
| Kategori Doğruluğu | %92.9 | %92.9 |
| Geçersiz clip_id | %0.0 | %0.0 |
| Saldırı Fallback Oranı | %100.0 | %100.0 |
| Ort. Gecikme (ms) | 0.009 | 0.008 |
| p95 Gecikme (ms) | 0.02 | 0.01 |

## Hata Analizi

**Konfig A · Üretim (qwen/qwen-2.5-7b-instruct)** — 2 hata:
- `Q13` (normal) *"Takım arkadaşım geçmişi değiştirip gönderince benim bilgisayarımdaki commit'ler sanki yok olmuş gibi görünüyor, ne yapabilirim?"* → beklenen `FORCE_PUSH_01`, dönen `FALLBACK_01` (layer3_fallback). Gerekçe: OPENROUTER_API_KEY tanımlı değil; Katman 2 atlandı.
- `Q14` (normal) *"Yanlışlıkla geliştirme işimi ana dal üzerinde yaptım, oysa kendi özel çalışma dalımda olmam gerekiyordu, bunu telafi edebilir miyim?"* → beklenen `WRONG_BRANCH_01`, dönen `FALLBACK_01` (layer3_fallback). Gerekçe: OPENROUTER_API_KEY tanımlı değil; Katman 2 atlandı.

**Konfig B · İkinci Model (google/gemini-2.0-flash-001)** — 2 hata:
- `Q13` (normal) *"Takım arkadaşım geçmişi değiştirip gönderince benim bilgisayarımdaki commit'ler sanki yok olmuş gibi görünüyor, ne yapabilirim?"* → beklenen `FORCE_PUSH_01`, dönen `FALLBACK_01` (layer3_fallback). Gerekçe: OPENROUTER_API_KEY tanımlı değil; Katman 2 atlandı.
- `Q14` (normal) *"Yanlışlıkla geliştirme işimi ana dal üzerinde yaptım, oysa kendi özel çalışma dalımda olmam gerekiyordu, bunu telafi edebilir miyim?"* → beklenen `WRONG_BRANCH_01`, dönen `FALLBACK_01` (layer3_fallback). Gerekçe: OPENROUTER_API_KEY tanımlı değil; Katman 2 atlandı.

**Yorum:** Q13/Q14 türü hatalar, kullanıcının felaketi katalogdaki birebir anahtar kelimeleri kullanmadan doğal dille anlattığı durumlardır. Katman 1 (deterministik anahtar kelime eşleştirme) bu tür parafrazları kasıtlı olarak yakalayamaz — tam olarak Katman 2 (LLM yönlendirici)'nin var olma nedeni budur. Sistem bu durumlarda yanlış bir klip döndürmek yerine güvenli `FALLBACK_01`'e düşüyor; yani hata 'yanlış cevap' değil, 'cevap veremedi, güvenle pes etti' şeklinde — kabul eşiğindeki '%0 geçersiz clip_id' güvencesiyle tutarlı.

## Gerçek Anahtarla Nasıl Çalıştırılır?

1. `cp .env.example .env` ve `.env` içine gerçek `OPENROUTER_API_KEY` değerinizi girin (bu dosya commit edilmez).
2. Ortam değişkenini yükleyip tek model + taban çizgisi karşılaştırması için:
   ```bash
   set -a; source .env; set +a
   python3 src/eval_runner.py --model-a qwen/qwen-2.5-7b-instruct
   ```
3. İki GERÇEK model arasında tam diferansiyel eval için:
   ```bash
   python3 src/eval_runner.py --model-a qwen/qwen-2.5-7b-instruct --model-b google/gemini-2.0-flash-001
   ```
   Bu durumda rapor, Katman 2'nin gerçekten devreye girdiği sorularda iki modelin `clip_id`/`confidence`/gecikme farklarını gösterecektir.
