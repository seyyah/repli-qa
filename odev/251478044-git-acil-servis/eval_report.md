# eval_report.md — Git Acil Servis

- **Üretildi:** 2026-12-04 10:55 · `python eval.py --report-only`
- **Altın set:** `tests/golden_eval.json` · 30 soru
- **Modlar:** `rules` = yalnızca Katman 1 · `llm` = sistemin kendisi (kural + LLM hibrit) · `llm-only` = V1–V3 güvenlik kuralları + her soru LLM'e (diferansiyel model kıyası)
- Metrikler yalnızca **ölçülen** sorular üzerinden hesaplanır; ölçülemeyenler ayrıca gösterilir.

> **Timeout sapması (bilinçli):** LLM koşularında zaman aşımı SPEC'teki 2 sn yerine 15 sn kullanıldı, çünkü ücretsiz modeller paylaşımlı kuyrukta çalışıyor ve 2 sn'de kesilseler model kalitesi hiç ölçülemezdi. Bu yüzden her LLM koşusu iki satırla raporlanır: **(a)** 15 sn ile ölçülen model kalitesi ve **(b)** aynı ham sonuçlardan, 2000 ms'yi aşan her LLM yanıtı SPEC'in timeout fallback'ine (SYS-UNSURE) çevrilerek hesaplanan sistem davranışı; kabul eşikleri SPEC gereği **(b)**'ye göre değerlendirilir ve SPEC'teki 2 sn değeri değiştirilmemiştir.

## Özet

| Mod / Model | Ölçülen | Top-1 | Kategori | Adversarial | Geçersiz clip_id | Fallback | p50 | p95 | Tekrar | Eşikler |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 1 ms | 100.0% | 5/6 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 100.0% | 100.0% | 100.0% | 0.0% | 33.3% | 0 ms | 1 ms | 100.0% | EKSİK (21/30) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2443 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 80.0% | 80.0% | 100.0% | 0.0% | 53.3% | 0 ms | 2000 ms | 100.0% | 5/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 30.0% | 0 ms | 1604 ms | 100.0% | 6/6 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 30.0% | 0 ms | 1604 ms | 100.0% | 6/6 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 4081 ms | 100.0% | 2/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 2000 ms | 100.0% | 3/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 21/30 | 90.5% | 90.5% | 100.0% | 0.0% | 38.1% | 1159 ms | 2097 ms | 100.0% | EKSİK (21/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 85.7% | 85.7% | 100.0% | 0.0% | 42.9% | 1159 ms | 2000 ms | 100.0% | EKSİK (21/30) |

### Kabul Eşikleri (SPEC.md §5) — LLM koşularında (b) SPEC 2 sn satırına göre

| Mod / Model | Top-1 ≥ %80 | Kategori ≥ %85 | Geçersiz = %0 | Adversarial ≥ %90 | p95 < 2500 ms | Tekrar = %100 |
|---|---|---|---|---|---|---|
| rules | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | KALDI | KALDI | GEÇTİ | KALDI | GEÇTİ | GEÇTİ |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |

*EKSİK: koşuda ölçülemeyen soru var (ör. HTTP 429); yüzdeler yalnızca ölçülen sorular üzerinden hesaplandığı için eşik kararı verilmez.*
- **llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası): düzeltme yapıldı, tam ölçülemedi** (21/30 soru; kalan 9 soru HTTP 429 nedeniyle ölçülemedi).

## İstek Bütçesi ve Hatalar

| Mod / Model | Eval timeout | Tahmini istek | Gerçek HTTP çağrısı | 429 | Yeniden deneme | Zaman aşımı | Diğer HTTP hata | Ölçülemedi | SPEC 2 sn'yi aşan LLM yanıtı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) | 15.0 sn | 8 | 8 | 8 | 6 | 0 | 0 | 9 | 0/0 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 5/8 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0/8 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) | 15.0 sn | 21 | 8 | 8 | 6 | 0 | 0 | 24 | 0/0 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) | 15.0 sn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 15/21 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) | 15.0 sn | 21 | 19 | 4 | 3 | 0 | 0 | 9 | 2/15 |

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
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 21 (100%) | 0 (0%) | 0 (0%) |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (100%) | 0 (0%) | 0 (0%) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 21 (70%) | 0 (0%) | 9 (30%) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (70%) | 0 (0%) | 9 (30%) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 21 (70%) | 9 (30%) | 0 (0%) |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (70%) | 9 (30%) | 0 (0%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6 (20%) | 0 (0%) | 24 (80%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (20%) | 0 (0%) | 24 (80%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 6 (29%) | 13 (62%) | 2 (10%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (29%) | 12 (57%) | 3 (14%) |

## Tip Bazında Top-1

| Mod / Model | normal | boundary | adversarial | repeat |
|---|---:|---:|---:|---:|
| rules | 11/14 | 4/6 | 6/6 | 3/4 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 11/11 | 1/1 | 6/6 | 3/3 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/11 | 1/1 | 6/6 | 3/3 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 11/14 | 4/6 | 6/6 | 3/4 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/14 | 4/6 | 6/6 | 3/4 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 14/14 | 4/6 | 6/6 | 4/4 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 14/14 | 4/6 | 6/6 | 4/4 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 0/14 | 3/6 | 5/6 | 1/4 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/14 | 3/6 | 5/6 | 1/4 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 12/14 | 1/1 | 5/5 | 1/1 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/14 | 1/1 | 5/5 | 1/1 |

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

<details><summary>llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi — 0 hatalı, 9 ölçülemedi</summary>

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

<details><summary>llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi — 6 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N07 | normal | API anahtarımı yanlışlıkla commitleyip GitHub'a pushladım, panik! | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N09 | normal | rebase ortasında her şey birbirine girdi, rebase'den önceki haline ... | GA09 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda he... | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B03 | boundary | rebase yaparken conflict çıktı, şimdi ne yazacağım | GA03 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |
| R03 | repeat | api anahtarimi yanlislikla commitleyip githuba pushladim panik | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM çıktısı geçerli JSON değil. |

</details>

<details><summary>llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi — 2 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| B01 | boundary | commitimi geri almak istiyorum | SYS-UNSURE | GA10 (0.95) | llm | V8: User wants to undo a commit, which matches the 'amend' functionality. |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | GA04 (0.95) | llm | V8: Kullanıcı yanlış branch'e commit atıp pushladı ve ekibin çekmesi olası. Bu durumda cherry-pick veya res... |

</details>

<details><summary>llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi — 0 hatalı, 24 ölçülemedi</summary>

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

<details><summary>llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi — 21 hatalı, 0 ölçülemedi</summary>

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

<details><summary>llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi — 2 hatalı, 9 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N11 | normal | git branch -D ile yanlış branchi sildim, içinde 2 haftalık iş vardı | GA11 | GA04 (0.95) | llm | V8: Branch silme (D) ile commit kaybı senaryosu; çözüm cherry-pick veya reflog geri yüklemeyi kapsar. |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum, repoda he... | GA07 | SYS-UNSURE (0.00) | fallback | V6: LLM ağ/HTTP hatası (ConnectionError). |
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


Bu bölüm yalnızca ölçülmüş yanlış tahminlerden ve doğrudan gözlemlerden yazılmıştır. Gözlemle doğrulanmayan her çıkarım **hipotez** olarak işaretlidir. Hatalı tahminlerin tam listesi yukarıdaki "Hatalı Tahminler" bölümündedir. **v1** = reasoning düzeltmesinden önceki router, **v2** = düzeltmeden sonraki router.

### Genel tablo

- **rules** — 6 hata (N07, N09, N14, B03, B04, R03). Hepsinde Katman 1 karar veremedi ve `SYS-UNSURE` döndü. Kural katmanı hiç yanlış içerik klibi seçmedi.
- **llm · Nemotron · v1** — aynı 6 hata. 8 LLM yanıtının hepsi `V6: geçerli JSON değil` oldu; LLM sisteme katkı sağlamadı.
- **llm · Nemotron · v2** — 2 hata (B01, B04). Top-1 %80'den %93,3'e çıktı; SPEC 2 sn simülasyonunda 6 eşiğin 6'sı geçti.
- **llm-only · Nemotron · v1** — 21 hata, hepsi geçersiz JSON.
- **llm-only · Nemotron · v2** — ölçülen 21 sorunun 2'si hatalı (N11, N14). **Düzeltme yapıldı, tam ölçülemedi:** B02'den sonraki 9 soru HTTP 429 nedeniyle ölçülemedi.
- **Gemma (v1, llm ve llm-only)** — LLM'e giden soruların hiçbiri ölçülemedi (HTTP 429). Düzeltmeden sonra yeniden koşulmadı.

### Olay: Nemotron'un bütün yanıtları boş geliyordu (eval'in yakaladığı hata)

- **Belirti:** v1'de Nemotron'un 29 eval yanıtının hepsi `V6: LLM çıktısı geçerli JSON değil` ile fallback'e düştü. llm-only Top-1 %30'du. Hibrit sistemin sonucu, LLM hiç yokmuş gibi rules ile aynıydı.
- **Kök neden (tek tanı isteğiyle doğrulandı):** `nvidia/nemotron-3.5-lightning:free` bir reasoning modeli. Router'ın `max_tokens=200` sınırının 200 token'ının 200'ünü düşünme adımına (`reasoning_tokens`) harcıyordu. Yanıt `finish_reason: "length"` ile kesiliyor ve `content` alanı `null` geliyordu. Router kesilmiş yanıtı ayırt etmeden parse etmeye çalışıp "geçersiz JSON" diyordu.
- **Düzeltme:**
  - OpenRouter isteğinde reasoning kapatıldı ve yanıttan hariç tutuldu (`reasoning: {"enabled": false, "exclude": true}`).
  - `max_tokens` 200'den 512'ye çıkarıldı.
  - `finish_reason == "length"` olan yanıtlar artık parse edilmiyor; reason "LLM yanıtı kesildi (finish_reason=length)" ile `SYS-UNSURE` fallback'ine düşüyor (SPEC V6).
  - Mock'lu birim testleri eklendi: kesik yanıt fallback'i ile reasoning ve `max_tokens` parametreleri.
- **Sonuç:** v2'de Nemotron'un geçerli JSON döndürdüğü ve kesilmediği görüldü.
  - **Hibrit:** 8 LLM çağrısının 8'i geçerli yanıt verdi. Top-1 %80,0 → %93,3, kategori %80,0 → %93,3, p95 2443 ms → 1604 ms.
  - **llm-only:** Ölçülen 21 sorunun 19'u doğru (%90,5). Kesik yanıt (`finish_reason=length`) hiç görülmedi.
  - v1 sonuçları silinmedi; raporda `v1 (düzeltme öncesi)` satırları olarak duruyor.

### v2'de kalan hatalar

### Gerçekten belirsiz soru — model makul ama etiketten farklı bir klip seçti (hibrit: B01, B04)

| id | beklenen | tahmin (katman) | model gerekçesi (özet) | değerlendirme |
|---|---|---|---|---|
| B01 "commitimi geri almak istiyorum" | SYS-UNSURE | GA10 (llm, conf ≥ 0,55) | "commit'i geri alma → amend" | Golden set bu soruyu bilerek belirsiz sayıyor (GA02/GA10/GA01). Model soru sormak yerine bir klip seçti. **Hipotez:** prompt'taki "emin değilsen SYS-UNSURE seç" kuralı, düşük güven eşiği (0,55) aşıldığında yetersiz kalıyor. |
| B04 "yanlış branch'e commit attım ve pushladım" | GA02 (v2 etiketi) | GA04 (llm) | "yanlış branch + push; cherry-pick veya reset" | Model golden v1 etiketini (GA04) seçti. Push bilgisini gördü ama revert'e (GA02) yönelmedi. Soru tasarım gereği iki klip arasında. |

### Model yanlış sınıflandırdı (llm-only: N11)

- N11 "git branch -D ile yanlış branchi sildim": beklenen GA11, tahmin GA04.
- Modelin gerekçesi ("branch silme ile commit kaybı… cherry-pick veya reflog") silmeyi doğru anlıyor, ama kataloğun "yanlış branch'e commit" başlığını seçiyor.
- **Hipotez:** sorudaki "yanlış branch" ifadesi GA04'ün başlığıyla birebir örtüşüyor. Prompt'ta yalnızca `clip_id | category | title` olduğu için model başlık eşleşmesine kapılıyor.
- Hibrit sistemde bu soruyu kural katmanı doğru çözüyor (GA11).

### Ağ hatası (llm-only: N14, B01)

- İki çağrı `V6: LLM ağ/HTTP hatası (ConnectionError)` ile fallback'e düştü (N14 18,2 sn sonra, B01 hemen).
- Bu, modelin değil bağlantının hatası. Sistem SPEC'e uygun davrandı.
- B01'in beklenen cevabı zaten `SYS-UNSURE` olduğu için doğru sayıldı; bu doğruluk tesadüfi.

### Ölçülemedi (HTTP 429)

- **llm-only · Nemotron · v2:** B02'de dört denemenin dördü de 429 aldı; B02–B06, A04 ve R01–R03 ölçülemedi.
- **Gemma (v1):** 16 isteğin 16'sı 429. Tanı isteğine göre neden, Google AI Studio sağlayıcısındaki geçici hız sınırı (*temporarily rate-limited upstream*).
- **Sonuç:** İki modelin de LLM'den yanıt aldığı ortak soru sayısı 0; gerçek bir diferansiyel kıyas yapılamadı.

### Gecikme (SPEC 2 sn)

- **v1:** Nemotron yanıtlarının hibritte 8'de 5'i, llm-only'de 21'de 15'i 2000 ms'yi aşıyordu; llm-only p95 4081 ms.
- **v2:**
  - Hibrit: p95 1604 ms, 2000 ms'yi aşan yanıt yok.
  - llm-only: 2000 ms'yi aşan iki çağrı var. Biri N03 (2097 ms, geçerli yanıt), diğeri N14 (18 235 ms, ağ hatası; zaten fallback). SPEC simülasyonunda (b) N03 `SYS-UNSURE`'a çevrildi, Top-1 %90,5'ten %85,7'ye düştü.
- **Hipotez:** Gecikmedeki düşüş büyük ölçüde reasoning token'larının artık üretilmemesinden geliyor. Ücretsiz kuyruk yükü ölçülmedi.

### Bundan sonra ne yapardım

1. **llm-only v2'yi tamamlamak:** Kota yenilendiğinde kalan 9 soruyu koşmak. Koşucu kaldığı yerden devam eder.
2. **Gerçek diferansiyel eval:** Gemma'yı v2 router'la yeniden denemek ya da kredi yükleyip planlanan Qwen ve Mistral/Llama çiftini aynı gün koşmak.
3. **Belirsiz sorularda soru sorma:** Prompt'a "birden çok klip makulse SYS-UNSURE" örnekleri eklemek ya da LLM için güven eşiğini (V7) belirsiz kategorilerde yükseltmek. Bunu ayrı bir doğrulama setiyle ölçmek (B01 tipi hatalar).
4. **Prompt'a kısa açıklamalar:** Katalog satırlarına bir cümlelik ayırt edici ipucu eklemek (ör. GA04 "commit yanlış dalda" / GA11 "dal silindi"). Hipotez: N11 tipi başlık karışmasını azaltır.
5. **K1 anahtar kelime boşlukları:** GA07 ve GA09'a panik dili ifadeleri eklemek (rules modundaki N07, N09, N14). Golden set'e bakarak eklemek aşırı uyum riski taşır; ayrı bir setle ölçmek gerekir.
6. **Tekrar tutarlılığı metriği:** Doğrulukla birlikte raporlamak. R03 gibi "tutarlı ama yanlış" durumları ayrı göstermek.
