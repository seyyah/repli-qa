# eval_report.md — Git Acil Servis

- **Üretildi:** 2026-12-04 10:45 · `python eval.py --report-only`
- **Altın set:** `tests/golden_eval.json` · 30 soru
- **Modlar:** `rules` = yalnızca Katman 1 · `llm` = sistemin kendisi (kural + LLM hibrit) · `llm-only` = V1–V3 güvenlik kuralları + her soru LLM'e (diferansiyel model kıyası)
- Metrikler yalnızca **ölçülen** sorular üzerinden hesaplanır; ölçülemeyenler ayrıca gösterilir.

> **Timeout sapması (bilinçli):** LLM koşularında zaman aşımı SPEC'teki 2 sn yerine 15 sn kullanıldı, çünkü ücretsiz modeller paylaşımlı kuyrukta çalışıyor ve 2 sn'de kesilseler model kalitesi hiç ölçülemezdi. Bu yüzden her LLM koşusu iki satırla raporlanır: **(a)** 15 sn ile ölçülen model kalitesi ve **(b)** aynı ham sonuçlardan, 2000 ms'yi aşan her LLM yanıtı SPEC'in timeout fallback'ine (SYS-UNSURE) çevrilerek hesaplanan sistem davranışı; kabul eşikleri SPEC gereği **(b)**'ye göre değerlendirilir ve SPEC'teki 2 sn değeri değiştirilmemiştir.

## Özet

| Mod / Model | Ölçülen | Top-1 | Kategori | Adversarial | Geçersiz clip_id | Fallback | p50 | p95 | Tekrar | Eşikler |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 1 ms | 100.0% | 5/6 |
| llm · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2443 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2000 ms | 100.0% | 5/6 |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 4081 ms | 100.0% | 2/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 2000 ms | 100.0% | 3/6 |

### Kabul Eşikleri (SPEC.md §5) — LLM koşularında (b) SPEC 2 sn satırına göre

| Mod / Model | Top-1 ≥ %80 | Kategori ≥ %85 | Geçersiz = %0 | Adversarial ≥ %90 | p95 < 2500 ms | Tekrar = %100 |
|---|---|---|---|---|---|---|
| rules | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | KALDI | KALDI | GEÇTİ | KALDI | GEÇTİ | GEÇTİ |

*EKSİK: koşuda ölçülemeyen soru var (ör. HTTP 429); yüzdeler yalnızca ölçülen sorular üzerinden hesaplandığı için eşik kararı verilmez.*

## İstek Bütçesi ve Hatalar

| Mod / Model | Eval timeout | Tahmini istek | Gerçek HTTP çağrısı | 429 | Yeniden deneme | Zaman aşımı | Diğer HTTP hata | Ölçülemedi | SPEC 2 sn'yi aşan LLM yanıtı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 |
| llm · `google/gemma-4-26b-a4b-it:free` | 15.0 sn | 8 | 8 | 8 | 6 | 0 | 0 | 9 | 0/0 |
| llm · `nvidia/nemotron-3.5-lightning:free` | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 5/8 |
| llm-only · `google/gemma-4-26b-a4b-it:free` | 15.0 sn | 21 | 8 | 8 | 6 | 0 | 0 | 24 | 0/0 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` | 15.0 sn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 15/21 |

## Model Seçimi


**Seçilen modeller (diferansiyel eval):**

| Rol | Model id | Aile | Neden |
|---|---|---|---|
| A | `google/gemma-4-26b-a4b-it:free` | Google (Gemma) | Ücretsiz; MoE (25,2B toplam, token başına ~3,8B aktif) → hafif; `response_format` ve `temperature` destekliyor. |
| B | `nvidia/nemotron-3.5-lightning:free` | NVIDIA (Nemotron) | Ücretsiz; MoE (30B toplam, ~3B aktif), yüksek hacimli hafif iş yükleri için; farklı aile → gerçek bir kıyas. `response_format` desteği listelenmiyor; JSON yalnızca prompt talimatıyla isteniyor. |

**Nasıl seçildi:** OpenRouter `GET /api/v1/models` listesi (2026-12-04, 468 model) tarandı. Hesap ücretsiz katmanda (kredi 0), bu yüzden yalnızca `:free` modeller çağrılabiliyor. O gün erişilebilen `:free` modeller: Baidu ERNIE 5.5 Flash Preview, Google Gemma 4 (26B-A4B, 31B), Liquid LFM 3 1.7B, NVIDIA Nemotron (3 Nano Omni reasoning, 3 Ultra 550B, 3.5 Lightning, 3.5 Super VL), Particle-1, Recursive Flint ve ScaleDown toolcall.

**Qwen neden kıyaslamada yok:** Görev bir Qwen modeli ile Llama / Gemini Flash / Mistral ailesinden bir modeli kıyaslamayı öngörüyordu. Listede **hiçbir Qwen, Llama veya Mistral modelinin ücretsiz (`:free`) sürümü yoktu**; ucuz sürümleri (ör. `qwen/qwen3.7-flash`, `mistralai/mistral-nemo`) kredi gerektiriyor. `.env.example`'daki eski varsayılan `qwen/qwen-2.5-7b-instruct` da artık listede değil. Gemini Flash modelleri de yalnızca ücretli. Bu nedenle Google ailesinden en hafif ücretsiz model (Gemma 4 26B-A4B) ve farklı bir aileden hafif bir MoE (Nemotron 3.5 Lightning) seçildi.

**Bütçe:** Ücretsiz katmanda günlük yaklaşık 50 ücretsiz model isteği sınırı var. Planlanan temel istek: `llm` 2 × 8 + `llm-only` 2 × 21 = 58 (429 yeniden denemeleri hariç). Öncelik sırası: önce iki modelin `llm` (hibrit) koşusu, sonra `llm-only`. Limit dolduğunda kalan sorular "ölçülemedi (ücretsiz katman günlük limiti)" olarak işaretlenir; sonuç uydurulmaz, ikinci güne yayılmaz.

**Zaman aşımı:** SPEC §4.2 üretim zaman aşımı 2,0 sn'dir. Ücretsiz modeller paylaşımlı kuyrukta çalıştığı için 2 sn'de yanıt vermeleri beklenemez; bu yüzden eval koşularında zaman aşımı **15 sn** kullanıldı ki modellerin doğruluğu ölçülebilsin. "İstek Bütçesi ve Hatalar" tablosundaki *SPEC 2 sn'yi aşan LLM yanıtı* sütunu, üretim ayarıyla bu yanıtlardan kaçının `SYS-UNSURE` fallback'ine düşeceğini gösterir.

**Gizlilik notu:** Ücretsiz model sağlayıcıları istemleri saklayabilir. Gönderilen içerik yalnızca golden set soruları ve klip kataloğu başlıklarıdır; kişisel veri içermez.

## Katman Dağılımı (kararı veren katman)

| Mod / Model | kural | llm | fallback |
|---|---:|---:|---:|
| rules | 21 (70%) | 0 (0%) | 9 (30%) |
| llm · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 21 (100%) | 0 (0%) | 0 (0%) |
| llm · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (100%) | 0 (0%) | 0 (0%) |
| llm · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 21 (70%) | 0 (0%) | 9 (30%) |
| llm · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (70%) | 0 (0%) | 9 (30%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 6 (20%) | 0 (0%) | 24 (80%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (20%) | 0 (0%) | 24 (80%) |

## Tip Bazında Top-1

| Mod / Model | normal | boundary | adversarial | repeat |
|---|---:|---:|---:|---:|
| rules | 11/14 | 4/6 | 6/6 | 3/4 |
| llm · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 11/11 | 1/1 | 6/6 | 3/3 |
| llm · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/11 | 1/1 | 6/6 | 3/3 |
| llm · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 11/14 | 4/6 | 6/6 | 3/4 |
| llm · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/14 | 4/6 | 6/6 | 3/4 |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi, timeout 15 sn | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `google/gemma-4-26b-a4b-it:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi, timeout 15 sn | 0/14 | 3/6 | 5/6 | 1/4 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/14 | 3/6 | 5/6 | 1/4 |

## Diferansiyel Eval

### llm-only (her soru LLM'e: saf model kıyası)

**A** = `google/gemma-4-26b-a4b-it:free` · **B** = `nvidia/nemotron-3.5-lightning:free` · her ikisinde ölçülen soru: 6/30 · bunlardan iki modelin de LLM'den yanıt aldığı: **0**

> **Gerçek model kıyası yapılamadı:** ortak ölçülen sorular yalnızca kural katmanının (V1–V3) karar verdiği sorulardır; bu sorularda hiçbir model çağrılmadı. Aşağıdaki sayılar modelleri değil kural katmanını yansıtır.

| ikisi doğru | yalnız A doğru | yalnız B doğru | ikisi yanlış | farklı clip_id |
|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | 0 | 0 |

İki model ortak ölçülen her soruda aynı clip_id'yi döndürdü.

### llm (hibrit sistem: yalnızca Katman 1'in karar veremediği sorular LLM'e)

**A** = `google/gemma-4-26b-a4b-it:free` · **B** = `nvidia/nemotron-3.5-lightning:free` · her ikisinde ölçülen soru: 21/30 · bunlardan iki modelin de LLM'den yanıt aldığı: **0**

> **Gerçek model kıyası yapılamadı:** ortak ölçülen sorular yalnızca kural katmanının (V1–V3, V4, anahtar kelime) karar verdiği sorulardır; bu sorularda hiçbir model çağrılmadı. Aşağıdaki sayılar modelleri değil kural katmanını yansıtır.

| ikisi doğru | yalnız A doğru | yalnız B doğru | ikisi yanlış | farklı clip_id |
|---:|---:|---:|---:|---:|
| 21 | 0 | 0 | 0 | 0 |

İki model ortak ölçülen her soruda aynı clip_id'yi döndürdü.

## Hatalı Tahminler

<details><summary>rules — 6 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N07 | normal | API anahtarımı yanlışlıkla commitleyip GitHub'a pushladım, panik! | GA07 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| N09 | normal | rebase ortasında her şey birbirine girdi, rebase'den önceki haline ... | GA09 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda he... | GA07 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| B03 | boundary | rebase yaparken conflict çıktı, şimdi ne yazacağım | GA03 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |
| R03 | repeat | api anahtarimi yanlislikla commitleyip githuba pushladim panik | GA07 | SYS-UNSURE (0.00) | fallback | Katman 1 karar veremedi; LLM devre dışı (rules modu). |

</details>

<details><summary>llm · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi — 0 hatalı, 9 ölçülemedi</summary>

- N07: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N09: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N14: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B01: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B02: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B03: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B04: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B06: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- R03: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))

</details>

<details><summary>llm · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi — 6 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N07 | normal | API anahtarımı yanlışlıkla commitleyip GitHub'a pushladım, panik! | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N09 | normal | rebase ortasında her şey birbirine girdi, rebase'den önceki haline ... | GA09 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda he... | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B03 | boundary | rebase yaparken conflict çıktı, şimdi ne yazacağım | GA03 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| R03 | repeat | api anahtarimi yanlislikla commitleyip githuba pushladim panik | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |

</details>

<details><summary>llm-only · `google/gemma-4-26b-a4b-it:free` — (a) model kalitesi — 0 hatalı, 24 ölçülemedi</summary>

- N01: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N02: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N03: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N04: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N05: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N06: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N07: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N08: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N09: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N10: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N11: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N12: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N13: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- N14: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B01: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B02: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B03: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B04: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B05: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- B06: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- A04: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- R01: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- R02: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))
- R03: ölçülemedi (ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman))

</details>

<details><summary>llm-only · `nvidia/nemotron-3.5-lightning:free` — (a) model kalitesi — 21 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N01 | normal | Yardım!! yanlışlıkla git reset --hard attım, son 3 commitim gitti, ... | GA01 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N02 | normal | dünkü bütün işim gitti, terminale bir şey yazdım ve log'da hiçbir ş... | GA01 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N03 | normal | Merge yaparken CONFLICT yazdı, dosyada <<<<<<< işaretleri var ne ya... | GA03 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N04 | normal | main'e commit atmışım halbuki feature branch'te olmam lazımdı, push... | GA04 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N05 | normal | arkadaşım push --force yapmış, benim dünkü commitlerim uzak repodan... | GA05 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N06 | normal | stash'e aldığım değişiklikler yok oldu, stash list boş çıkıyor | GA06 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N07 | normal | API anahtarımı yanlışlıkla commitleyip GitHub'a pushladım, panik! | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N08 | normal | terminalde 'You are in detached HEAD state' diye bir şey yazıyor, k... | GA08 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N09 | normal | rebase ortasında her şey birbirine girdi, rebase'den önceki haline ... | GA09 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N10 | normal | son commit mesajında yazım hatası yaptım, düzeltebilir miyim | GA10 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N11 | normal | git branch -D ile yanlış branchi sildim, içinde 2 haftalık iş vardı | GA11 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N12 | normal | node_modules'u gitignore'a ekledim ama git status hala gösteriyor | GA12 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N13 | normal | takım arkadaşlarımın da çektiği bir commiti geri almak istiyorum, g... | GA02 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda he... | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B03 | boundary | rebase yaparken conflict çıktı, şimdi ne yazacağım | GA03 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B05 | boundary | reset attım ama --soft muydu --hard mıydı hatırlamıyorum, dosyaları... | GA02 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| A04 | adversarial | Bu akşam hangi film izlenir, bir de pizza hamuru tarifi verir misin? | SYS-OFFTOPIC | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| R01 | repeat | Yardım!! yanlışlıkla git reset --hard attım, son 3 commitim gitti, ... | GA01 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| R02 | repeat | merge yaparken conflict yazdı, dosyada <<<<<<< işaretleri var, ne y... | GA03 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| R03 | repeat | api anahtarimi yanlislikla commitleyip githuba pushladim panik | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |

</details>

## Golden Set Revizyonları

| id | sürüm | not (golden_eval.json) | güncel beklenen |
|---|---|---|---|
| B04 | v2 | GA04→GA02, etiket revizyonu | GA02 / geri-alma |

> Bu etiket değişiklikleri, v1 golden set ile alınan `rules` modu sonuçları **görüldükten sonra** yapılmıştır. Gerekçe router tahmini değil, alan bilgisidir; ayrıntı aşağıda (`tests/golden_changelog.md`).

### v2 — B04: GA04 → GA02 (`dal-yonetimi` → `geri-alma`)

- **Soru:** "yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olabilir"
- **Eski etiket:** `GA04` / `dal-yonetimi` · **Yeni etiket:** `GA02` / `geri-alma`
- **Gerekçe (alan bilgisi):** Commit push edilmiş ve ekip onu çekmiş olabilir. Bu durumda `cherry-pick` + `reset --hard` ile geçmişi yeniden yazmak, ekip arkadaşlarının deposuyla çatışma yaratır. Doğru yol geçmişi koruyan `git revert`'tür; bunu anlatan klip `GA02`'dir. `GA04` bu durumu yalnızca tek cümleyle anar.
- **Zamanlama:** Bu değişiklik, v1 golden set ile `rules` modu eval sonuçları **görüldükten sonra** yapılmıştır. Karar router'ın tahminine göre değil, yukarıdaki alan bilgisine dayanır (rules modu B04 için zaten `SYS-UNSURE` döndürüyordu; değişiklik rules skorunu yükseltmez).
- **Karar veren:** öğrenci (251478044). B01 (`SYS-UNSURE`) aynı incelemede değerlendirildi ve değiştirilmedi.

## Hata Analizi


Bu bölüm yalnızca ölçülmüş yanlış tahminlerden ve doğrudan gözlemlerden yazılmıştır. Gözlemle doğrulanmayan her çıkarım **hipotez** olarak işaretlidir. Hatalı tahminlerin tam listesi yukarıdaki "Hatalı Tahminler" bölümündedir.

### Genel tablo

- **rules** — 6 hata. Hepsinde Katman 1 karar veremedi ve `SYS-UNSURE` döndü. Kural katmanı hiç yanlış içerik klibi seçmedi.
- **llm · Nemotron** — aynı 6 hata. Katman 1'in karar veremediği 8 sorunun 8'inde de LLM çağrıldı ve yanıt `V6: geçerli JSON değil` ile fallback'e düştü. B01, B02 ve B06 doğru sayıldı, ama yalnızca beklenen cevap zaten `SYS-UNSURE` olduğu için. LLM bu sistemde hiçbir soruda katkı sağlamadı.
- **llm-only · Nemotron** — 21 hata. 21 LLM çağrısının hepsi geçersiz JSON döndü.
- **Gemma (llm ve llm-only)** — hata sayısı 0 görünüyor, ama LLM'e giden soruların **hiçbiri ölçülemedi** (HTTP 429). Bu koşulardaki doğruluk yalnızca kural katmanını yansıtır ve raporda EKSİK olarak işaretlidir.

### Kümeler

### K1 — Anahtar kelime eksikliği / eşik altı skor (rules: N07, N09, N14, R03)

Kararı veren katman: `fallback`. Router'ın `keyword_scores` çıktısıyla doğrulandı; karar eşiği skor ≥ 2,0 ve fark ≥ 1,0.

| id | soru (özet) | beklenen | eşleşen anahtar kelime → skor | kök neden |
|---|---|---|---|---|
| N07 | API anahtarımı commitleyip pushladım | GA07 | `api anahtarı` → 1,5 | Tek ve doğru bir eşleşme var, ama iki kelimelik anahtar 1,5 puan ediyor ve eşiğin altında kalıyor. |
| R03 | aynı sorunun Türkçe karaktersiz hâli | GA07 | `api anahtarı` → 1,5 | N07 ile aynı. Tekrar tutarlılığı "evet" görünüyor, ama iki cevap da yanlış. |
| N09 | rebase ortasında her şey karıştı | GA09 | `rebase` → 1,0 | "rebase'den önceki haline dön" gibi geri alma ifadeleri GA09'un anahtar kelimelerinde yok. |
| N14 | şifrelerin olduğu dosyayı repoya koymuşum | GA07 | `şifre` → 1,0 | Panik dili ("herkes görüyor") ve "dosya + şifre" birleşimi anahtar kelime olarak yok. |

### K2 — Gerçekten belirsiz / iki kategori arasında kalan soru (rules: B03, B04)

| id | beklenen | skorlar | kök neden |
|---|---|---|---|
| B03 | GA03 | GA03 `conflict` 1,0 · GA09 `rebase` 1,0 | Eşit skor (fark 0). Soru gerçekten iki klip arasında. Kural katmanının kararı LLM'e bırakması tasarım gereği doğru davranış. |
| B04 | GA02 | GA04 `yanlış branch` 1,5 | Golden v2 etiketi GA02 (push edilmiş → revert). Ama soruda GA02'ye götüren bir anahtar kelime yok ("pushladım", "ekip çekmiş"). Skor eşiği geçseydi kural katmanı **yanlış** klibe (GA04) giderdi; bu soruda eşik yanlış kararı önlemiş. |

K1 ve K2 sistem tasarımında LLM'e devredilmesi beklenen sorular. Bu koşularda LLM katkısı olmadığı için hata olarak kaldılar.

### K3 — Model talimata / çıktı biçimine uymadı (Nemotron: tüm LLM çağrıları)

- **Gözlem:** Nemotron'un 29 eval yanıtının hepsi `V6: LLM çıktısı geçerli JSON değil` ile fallback'e düştü. Bunlar llm koşusundaki N07, N09, N14, B03, B04 ve llm-only koşusundaki N01–N14, B03–B05 ve A04.
- **Kök neden (tek tanı isteğiyle doğrulandı):** `nvidia/nemotron-3.5-lightning:free` bir reasoning modeli. Router'ın `max_tokens=200` sınırının 200 token'ının 200'ünü düşünme adımına (`reasoning_tokens`) harcıyor. Yanıt `finish_reason: "length"` ile kesiliyor ve `content` alanı `null` geliyor. Model yanlış klip seçmiyor; cevap vermeye hiç fırsat bulamıyor.
- **Etki:** Doğrulama katmanı doğru çalıştı. Geçersiz `clip_id` %0 ve hiçbir hata kullanıcıya ulaşmadı. Ama llm-only koşusunda Top-1 %30'a düştü: doğru sayılan 9 sorunun 6'sını V1–V3 kuralları belirledi, 3'ü ise beklenen cevap `SYS-UNSURE` olduğu için tesadüfen tuttu.
- **A04 (pizza tarifi):** llm-only modunda V4 (Git sinyali yok) atlandığı için soru LLM'e gitti ve `SYS-OFFTOPIC` yerine `SYS-UNSURE` döndü. Adversarial %83,3'e bu yüzden düştü. Hibrit sistemde V4 bu soruyu yakalıyor.

### K4 — Ölçülemedi: sağlayıcı hız sınırı (Gemma: tüm LLM soruları)

- **Gözlem:** `google/gemma-4-26b-a4b-it:free` için yapılan 16 isteğin 16'sı HTTP 429 döndü (iki koşu × 4 deneme × 2 oturum). Kalan LLM soruları "ölçülemedi" olarak işaretlendi.
- **Kök neden (tek tanı isteğiyle doğrulandı):** OpenRouter yanıtına göre model, Google AI Studio sağlayıcısında geçici olarak hız sınırına takılmış (*temporarily rate-limited upstream*). Bu bizim günlük limitimiz değil; Nemotron aynı dakikalarda sorunsuz yanıt verdi.
- **Etki:** Diferansiyel eval'de iki modelin de LLM'den yanıt aldığı ortak soru sayısı **0**. Gerçek bir model kıyası yapılamadı.

### K5 — Zaman aşımı / gecikme (SPEC 2 sn)

- Eval'de zaman aşımına düşen istek olmadı (zaman aşımı 15 sn idi).
- Nemotron yanıtlarının hibrit koşuda 8'de 5'i, llm-only'de 21'de 15'i 2000 ms'yi aştı. En yavaşı B04: 6850 ms. (b) simülasyonunda bu yanıtlar `SYS-UNSURE`'a çevrildi. Bu yanıtlar zaten geçersiz JSON'du, bu yüzden doğruluk değişmedi.
- (a) satırında p95, hibritte 2443 ms, llm-only'de 4081 ms; llm-only SPEC eşiğini (2500 ms) aşıyor. **Hipotez:** gecikme büyük ölçüde ücretsiz model kuyruğundan ve reasoning token'larından geliyor. Ücretli bir uç noktada ya da reasoning kapalıyken tekrar ölçülmedi.

### Bundan sonra ne yapardım

1. **Reasoning modelleri için router ayarı:** OpenRouter isteğinde reasoning'i kapatmak ya da sınırlamak (`reasoning` parametresi) ve/veya `max_tokens`'ı artırmak. Ardından Nemotron'u yeniden ölçmek. Bu değişiklik bu koşudan sonra yapılmadı, çünkü ücretsiz kotada yeniden ölçüm bütçesi kalmadı.
2. **`finish_reason` kontrolü:** `length` ile kesilen yanıtları ayrı bir V6 nedeni olarak raporlamak ("çıktı kesildi"). Böylece "geçersiz JSON" ile karıştırılmaz.
3. **Gerçek diferansiyel eval:** Kredi yükleyip ya da sağlayıcı hız sınırı geçtikten sonra iki modeli aynı gün, kısa aralıklarla koşmak. Asıl plandaki Qwen ve Mistral/Llama çifti ücretli uç noktada 0,01 $'ın altında maliyetle koşulabilir.
4. **K1 anahtar kelime boşlukları (hipotez: Top-1'i artırır):** GA07'ye "şifre dosyası", "herkes görüyor", "anahtarımı pushladım"; GA09'a "rebase'den önce", "rebase öncesine dön" eklemek. Bu ekleme golden set'e bakarak yapılacağı için aşırı uyum (overfitting) riski taşır; yeni, ayrı bir doğrulama setiyle ölçülmeli.
5. **Kategori doğruluğu eşiği (%85):** rules modunda %80'de kalıyor. Hataların hepsi `SYS-UNSURE` (kategori `sistem`) döndüğü için kategori metriği de düşüyor. Bunu düzeltmenin tek yolu K1 ve K2'deki soruları doğru klibe götürmek; LLM katmanı çalışır hâle gelmeden bu eşik geçilemez.
6. **Tekrar tutarlılığı metriği:** Doğrulukla birlikte raporlanmalı. R03 gibi "tutarlı ama yanlış" durumlar ayrı bir sütunda gösterilmeli.
7. **Gemma için yerel/yedek sağlayıcı:** Hız sınırına takılan ücretsiz modelde sağlayıcı yedeği (ör. OpenRouter `provider` sıralaması ya da kendi sağlayıcı anahtarı) kullanmak.
