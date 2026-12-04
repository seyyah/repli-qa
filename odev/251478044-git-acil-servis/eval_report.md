# eval_report.md — Git Acil Servis

- **Üretildi:** 2026-12-04 11:15 · `python eval.py --report-only`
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
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 96.7% | 96.7% | 100.0% | 0.0% | 33.3% | 0 ms | 1360 ms | 100.0% | 6/6 |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 96.7% | 96.7% | 100.0% | 0.0% | 33.3% | 0 ms | 1360 ms | 100.0% | 6/6 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6/30 | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0 ms | 0 ms | 100.0% | EKSİK (6/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 4081 ms | 100.0% | 2/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 30.0% | 33.3% | 83.3% | 0.0% | 100.0% | 1906 ms | 2000 ms | 100.0% | 3/6 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 21/30 | 90.5% | 90.5% | 100.0% | 0.0% | 38.1% | 1159 ms | 2097 ms | 100.0% | EKSİK (21/30) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21/30 | 85.7% | 85.7% | 100.0% | 0.0% | 42.9% | 1159 ms | 2000 ms | 100.0% | EKSİK (21/30) |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 36.7% | 772 ms | 1248 ms | 100.0% | 6/6 |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 30/30 | 93.3% | 93.3% | 100.0% | 0.0% | 36.7% | 772 ms | 1248 ms | 100.0% | 6/6 |

### Kabul Eşikleri (SPEC.md §5) — LLM koşularında (b) SPEC 2 sn satırına göre

| Mod / Model | Top-1 ≥ %80 | Kategori ≥ %85 | Geçersiz = %0 | Adversarial ≥ %90 | p95 < 2500 ms | Tekrar = %100 |
|---|---|---|---|---|---|---|
| rules | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | KALDI | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | KALDI | KALDI | GEÇTİ | KALDI | GEÇTİ | GEÇTİ |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK | EKSİK |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ | GEÇTİ |

*EKSİK: koşuda ölçülemeyen soru var (ör. HTTP 429); yüzdeler yalnızca ölçülen sorular üzerinden hesaplandığı için eşik kararı verilmez.*
- **llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi): modele başarılı bir LLM çağrısı hiç gitmedi.** Ölçülen 21 sorunun hepsine kural katmanı cevap verdi; LLM'e gitmesi gereken 9 soru HTTP 429 nedeniyle ölçülemedi. Bu satırın yüzdeleri modeli değil kural katmanını yansıtır.
- **llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi): modele başarılı bir LLM çağrısı hiç gitmedi.** Ölçülen 6 sorunun hepsine kural katmanı cevap verdi; LLM'e gitmesi gereken 24 soru HTTP 429 nedeniyle ölçülemedi. Bu satırın yüzdeleri modeli değil kural katmanını yansıtır.
- **llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası): düzeltme yapıldı, tam ölçülemedi** (21/30 soru; kalan 9 soru HTTP 429 nedeniyle ölçülemedi).

## İstek Bütçesi ve Hatalar

| Mod / Model | Eval timeout | Tahmini istek | Gerçek HTTP çağrısı | 429 | Yeniden deneme | Zaman aşımı | Diğer HTTP hata | Ölçülemedi | SPEC 2 sn'yi aşan LLM yanıtı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 |
| llm · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) | 15.0 sn | 8 | 8 | 8 | 6 | 0 | 0 | 9 | 0/0 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 5/8 |
| llm · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0/8 |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) | 15.0 sn | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0/8 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) | 15.0 sn | 21 | 8 | 8 | 6 | 0 | 0 | 24 | 0/0 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) | 15.0 sn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 15/21 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) | 15.0 sn | 21 | 19 | 4 | 3 | 0 | 0 | 9 | 2/15 |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) | 15.0 sn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 0/21 |

## Model Seçimi


**İlk tur — OpenRouter ücretsiz modelleri:** (son diferansiyel kıyas Nemotron v2 ile Groq Qwen arasındadır; bkz. aşağıdaki Groq bölümü)

| Rol | Model id | Aile | Neden |
|---|---|---|---|
| A | `google/gemma-4-26b-a4b-it:free` | Google (Gemma) | Ücretsiz; MoE (25,2B toplam, token başına ~3,8B aktif) → hafif; `response_format` ve `temperature` destekliyor. |
| B | `nvidia/nemotron-3.5-lightning:free` | NVIDIA (Nemotron) | Ücretsiz; MoE (30B toplam, ~3B aktif), yüksek hacimli hafif iş yükleri için; farklı aile → gerçek bir kıyas. `response_format` desteği listelenmiyor; JSON yalnızca prompt talimatıyla isteniyor. |

**Nasıl seçildi:** OpenRouter `GET /api/v1/models` listesi (2026-12-04, 468 model) tarandı. Hesap ücretsiz katmanda (kredi 0), bu yüzden yalnızca `:free` modeller çağrılabiliyor. O gün erişilebilen `:free` modeller: Baidu ERNIE 5.5 Flash Preview, Google Gemma 4 (26B-A4B, 31B), Liquid LFM 3 1.7B, NVIDIA Nemotron (3 Nano Omni reasoning, 3 Ultra 550B, 3.5 Lightning, 3.5 Super VL), Particle-1, Recursive Flint ve ScaleDown toolcall.

**Qwen neden OpenRouter üzerinden kıyaslanamadı (Groq üzerinden ölçüldü, aşağıya bkz.):** Görev bir Qwen modeli ile Llama / Gemini Flash / Mistral ailesinden bir modeli kıyaslamayı öngörüyordu. Listede **hiçbir Qwen, Llama veya Mistral modelinin ücretsiz (`:free`) sürümü yoktu**; ucuz sürümleri (ör. `qwen/qwen3.7-flash`, `mistralai/mistral-nemo`) kredi gerektiriyor. `.env.example`'daki eski varsayılan `qwen/qwen-2.5-7b-instruct` da artık listede değil. Gemini Flash modelleri de yalnızca ücretli. Bu nedenle Google ailesinden en hafif ücretsiz model (Gemma 4 26B-A4B) ve farklı bir aileden hafif bir MoE (Nemotron 3.5 Lightning) seçildi.

**Bütçe:** Ücretsiz katmanda günlük yaklaşık 50 ücretsiz model isteği sınırı var. Planlanan temel istek: `llm` 2 × 8 + `llm-only` 2 × 21 = 58 (429 yeniden denemeleri hariç). Öncelik sırası: önce iki modelin `llm` (hibrit) koşusu, sonra `llm-only`. Limit dolduğunda kalan sorular "ölçülemedi (ücretsiz katman günlük limiti)" olarak işaretlenir; sonuç uydurulmaz, ikinci güne yayılmaz.

**Zaman aşımı:** SPEC §4.2 üretim zaman aşımı 2,0 sn'dir. Ücretsiz modeller paylaşımlı kuyrukta çalıştığı için 2 sn'de yanıt vermeleri beklenemez; bu yüzden eval koşularında zaman aşımı **15 sn** kullanıldı ki modellerin doğruluğu ölçülebilsin. "İstek Bütçesi ve Hatalar" tablosundaki *SPEC 2 sn'yi aşan LLM yanıtı* sütunu, üretim ayarıyla bu yanıtlardan kaçının `SYS-UNSURE` fallback'ine düşeceğini gösterir.

**Gizlilik notu:** Ücretsiz model sağlayıcıları istemleri saklayabilir. Gönderilen içerik yalnızca golden set soruları ve klip kataloğu başlıklarıdır; kişisel veri içermez.

### Groq (Bonus 1: ikinci model, ücretsiz katman)

**Seçilen model:** `qwen/qwen3.8-27b` (sağlayıcı: Groq, `LLM_PROVIDER=groq`).

**Nasıl seçildi:** OpenRouter hesabına kredi yüklenemediği için ikinci model Groq'un ücretsiz katmanıyla ölçüldü. Groq `GET /openai/v1/models` listesi (2026-12-04) tarandı. Listede metin üreten modeller: `allam-2-7b`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `openai/gpt-oss-safeguard-20b` ve `qwen/qwen3.8-27b`. Kalanlar ses (whisper, orpheus) ve güvenlik sınıflandırıcısı (llama-prompt-guard) modelleriydi. Görevin öncelik verdiği Qwen ailesinden bir model mevcuttu, bu yüzden Llama'ya geçmeye gerek kalmadı.

**Gerekçe:**
- Qwen ailesinden; asıl plandaki "bir Qwen modeli" şartını karşılıyor.
- Nemotron'dan (NVIDIA) farklı bir aile → gerçek bir diferansiyel kıyas.
- 131k bağlam, JSON çıktı modu destekleniyor.
- Qwen3 bir reasoning ailesi olduğu için Nemotron'daki hatanın tekrarlanmaması amacıyla istek gövdesine `reasoning_effort: "none"` eklendi. Tek bir deneme isteğinde model düşünme adımı olmadan doğrudan geçerli JSON döndürdü (`finish_reason: stop`, 68 token).

**Limitler ve bütçe:** Yanıt başlıklarına göre ücretsiz katman günde 1000 istek ve dakikada 8000 token veriyor. Bir istek yaklaşık 630 token tuttuğu için istekler arasına 8 sn bekleme konuldu. Plan 8 (llm) + 21 (llm-only) = 29 istekti; 429 almadan tamamlandı.

**Kıyas koşulu:** Groq koşuları ve Nemotron'un v2 koşuları aynı router sürümüyle (`v2 (düzeltme sonrası)`) yapıldı. Gemma'nın sonuçları v1 router'la alındığı için diferansiyel kıyasa dahil edilmedi.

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
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 21 (70%) | 8 (27%) | 1 (3%) |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 21 (70%) | 8 (27%) | 1 (3%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (100%) | 0 (0%) | 0 (0%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 6 (20%) | 0 (0%) | 24 (80%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (20%) | 0 (0%) | 24 (80%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 6 (29%) | 13 (62%) | 2 (10%) |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (29%) | 12 (57%) | 3 (14%) |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 6 (20%) | 22 (73%) | 2 (7%) |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 6 (20%) | 22 (73%) | 2 (7%) |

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
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 14/14 | 5/6 | 6/6 | 4/4 |
| llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 14/14 | 5/6 | 6/6 | 4/4 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `google/gemma-4-26b-a4b-it:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/0 | 0/0 | 5/5 | 1/1 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (a) model kalitesi, timeout 15 sn | 0/14 | 3/6 | 5/6 | 1/4 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v1 (düzeltme öncesi) — (b) sistem davranışı, SPEC 2 sn (sim.) | 0/14 | 3/6 | 5/6 | 1/4 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 12/14 | 1/1 | 5/5 | 1/1 |
| llm-only · `nvidia/nemotron-3.5-lightning:free` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 11/14 | 1/1 | 5/5 | 1/1 |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi, timeout 15 sn | 13/14 | 5/6 | 6/6 | 4/4 |
| llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (b) sistem davranışı, SPEC 2 sn (sim.) | 13/14 | 5/6 | 6/6 | 4/4 |

## Diferansiyel Eval

### llm-only (her soru LLM'e: saf model kıyası)

Router sürümü: **v2 (düzeltme sonrası)** — iki koşu da aynı sürümle yapıldı.

**A** = `nvidia/nemotron-3.5-lightning:free` · **B** = `groq:qwen/qwen3.8-27b` · her ikisinde ölçülen soru: 21/30 · bunlardan iki model için de LLM'e çağrı yapıldığı: **15**

| ikisi doğru | yalnız A doğru | yalnız B doğru | ikisi yanlış | farklı clip_id |
|---:|---:|---:|---:|---:|
| 18 | 1 | 2 | 0 | 3 |

| id | tip | soru | beklenen | A tahmini | B tahmini | doğru olan |
|---|---|---|---|---|---|---|
| N02 | normal | dünkü bütün işim gitti, terminale bir şey yazdım ve log'd... | GA01 | GA01 (llm) | SYS-UNSURE (fallback) | A |
| N11 | normal | git branch -D ile yanlış branchi sildim, içinde 2 haftalı... | GA11 | GA04 (llm) | GA11 (llm) | B |
| N14 | normal | hocam proje klasörüne şifrelerin olduğu dosyayı koymuşum,... | GA07 | SYS-UNSURE (fallback) | GA07 (llm) | B |

### llm (hibrit sistem: yalnızca Katman 1'in karar veremediği sorular LLM'e)

Router sürümü: **v2 (düzeltme sonrası)** — iki koşu da aynı sürümle yapıldı.

**A** = `nvidia/nemotron-3.5-lightning:free` · **B** = `groq:qwen/qwen3.8-27b` · her ikisinde ölçülen soru: 30/30 · bunlardan iki model için de LLM'e çağrı yapıldığı: **8**

| ikisi doğru | yalnız A doğru | yalnız B doğru | ikisi yanlış | farklı clip_id |
|---:|---:|---:|---:|---:|
| 28 | 0 | 1 | 1 | 1 |

| id | tip | soru | beklenen | A tahmini | B tahmini | doğru olan |
|---|---|---|---|---|---|---|
| B01 | boundary | commitimi geri almak istiyorum | SYS-UNSURE | GA10 (llm) | SYS-UNSURE (fallback) | B |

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

<details><summary>llm · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi — 1 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | GA04 (0.95) | llm | V8: Kullanıcı yanlış branch'e commit attığını ve pushladığını belirtiyor; bu durum GA04 (Yanlış branch'e co... |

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

<details><summary>llm-only · `groq:qwen/qwen3.8-27b` · v2 (düzeltme sonrası) — (a) model kalitesi — 2 hatalı, 0 ölçülemedi</summary>

| id | tip | soru | beklenen | tahmin | katman | reason |
|---|---|---|---|---|---|---|
| N02 | normal | dünkü bütün işim gitti, terminale bir şey yazdım ve log'da hiçbir ş... | GA01 | SYS-UNSURE (0.00) | fallback | V7: düşük güven (0.40 < 0.55). |
| B04 | boundary | yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olab... | GA02 | GA04 (0.95) | llm | V8: Kullanıcı yanlış branch'e commit attığını ve pushladığını belirtiyor; bu durum GA04 (Yanlış branch'e co... |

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
- **llm · Groq Qwen (`qwen/qwen3.8-27b`) · v2** — 1 hata (B04). Top-1 %96,7, p95 1360 ms; 8 LLM çağrısının hiçbiri 429 almadı, zaman aşımına düşmedi ya da kesilmedi.
- **llm-only · Groq Qwen · v2** — 30/30 ölçüldü, 2 hata (N02, B04). Top-1 %93,3, p95 1248 ms.
- **Gemma (v1, llm ve llm-only)** — modele başarılı bir LLM çağrısı hiç gitmedi. Ölçülen 21 sorunun (llm) hepsine kural katmanı cevap verdi; LLM'e gitmesi gereken 9 soru (llm-only'de 24) HTTP 429 nedeniyle ölçülemedi. Düzeltmeden sonra yeniden koşulmadı; bu yüzden diferansiyel kıyasa alınmadı.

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
| B01 "commitimi geri almak istiyorum" | SYS-UNSURE | Nemotron: GA10 (llm, conf ≥ 0,55) | "commit'i geri alma → amend" | Golden set bu soruyu bilerek belirsiz sayıyor (GA02/GA10/GA01). Nemotron soru sormak yerine bir klip seçti. Groq Qwen aynı soruda düşük güven (0,40) verdi ve V7 kuralı cevabı `SYS-UNSURE`'a çevirdi. **Hipotez:** "emin değilsen SYS-UNSURE seç" kuralı, modelin kendi güveni 0,55'i aştığında yetersiz kalıyor. |
| B04 "yanlış branch'e commit attım ve pushladım" | GA02 (v2 etiketi) | Nemotron ve Groq Qwen: GA04 (llm) | "yanlış branch + push; cherry-pick veya reset" | **İki model de** golden v1 etiketini (GA04) seçti. Push bilgisini gördüler ama revert'e (GA02) yönelmediler. Soru tasarım gereği iki klip arasında; iki farklı ailenin aynı cevabı vermesi, v2 etiketinin modeller için sezgisel olmadığını gösteriyor. |

### Model yanlış sınıflandırdı (llm-only: N11)

- N11 "git branch -D ile yanlış branchi sildim": beklenen GA11, tahmin GA04.
- Modelin gerekçesi ("branch silme ile commit kaybı… cherry-pick veya reflog") silmeyi doğru anlıyor, ama kataloğun "yanlış branch'e commit" başlığını seçiyor.
- **Hipotez:** sorudaki "yanlış branch" ifadesi GA04'ün başlığıyla birebir örtüşüyor. Prompt'ta yalnızca `clip_id | category | title` olduğu için model başlık eşleşmesine kapılıyor.
- Hibrit sistemde bu soruyu kural katmanı doğru çözüyor (GA11).

### Ağ hatası (Nemotron llm-only: N14, B01)

- İki çağrı `V6: LLM ağ/HTTP hatası (ConnectionError)` ile fallback'e düştü (N14 18,2 sn sonra, B01 hemen).
- Bu, modelin değil bağlantının hatası. Sistem SPEC'e uygun davrandı.

### Şans eseri doğruluk: Nemotron llm-only v2'de B01

- B01'in llm-only v2 koşusunda Nemotron'a giden çağrı `ConnectionError` aldı ve fallback `SYS-UNSURE` döndürdü.
- Beklenen cevap da `SYS-UNSURE` olduğu için **doğru sayıldı**. Bu şans eseri bir doğruluk: model soruyu hiç görmedi.
- Aynı soru **hibrit koşuda Nemotron'a ulaştığında GA10 dönüyor, yani yanlış**. Modelin gerçek davranışı yanlış cevap.
- Karşılaştırma için Groq Qwen'deki B01 doğruluğu da fallback'ten geliyor (V7 düşük güven), ama orada model düşük güvenini kendisi bildirdi ve SPEC'in tasarlanmış mekanizması devreye girdi. Bu tasarlanmış bir doğruluk; Nemotron'unki tesadüf.

### Groq Qwen'in hataları

- **N02 (llm-only)** "dünkü bütün işim gitti, terminale bir şey yazdım": beklenen GA01, tahmin `SYS-UNSURE` (V7: güven 0,40). Komut adı geçmeyen panik sorusunda model emin olamadı. Nemotron bu soruyu doğru (GA01) cevapladı. Hibrit sistemde bu soruyu kural katmanı doğru çözüyor (`bütün işim gitti` → GA01).
- **B04:** yukarıdaki belirsiz soru tablosunda.

### Ölçülemedi (HTTP 429)

- **llm-only · Nemotron · v2:** B02'de dört denemenin dördü de 429 aldı; B02–B06, A04 ve R01–R03 ölçülemedi.
- **Gemma (v1):** 16 isteğin 16'sı 429. Tanı isteğine göre neden, Google AI Studio sağlayıcısındaki geçici hız sınırı (*temporarily rate-limited upstream*).
- **Sonuç:** Gemma ile gerçek bir kıyas yapılamadı. Diferansiyel eval bu yüzden aynı router sürümüyle (v2) koşmuş Nemotron ve Groq Qwen arasında yapıldı.

### Diferansiyel eval bulguları (Nemotron v2 ve Groq Qwen v2)

- **llm-only:** İkisinde de ölçülen 21 soru var; bunların 15'inde iki model için de LLM'e çağrı yapıldı.
  - 18 soruda ikisi de doğru.
  - Yalnız Nemotron doğru: N02.
  - Yalnız Qwen doğru: N11 ve N14. N11'de Nemotron başlık karışmasıyla GA04 seçti. N14'te Nemotron'un çağrısı ağ hatası aldı, yani bu bir model hatası değil.
- **Hibrit:** 30 sorunun 28'inde iki sistem aynı ve doğru.
  - Tek fark B01: Qwen V7 ile `SYS-UNSURE`, Nemotron GA10.
  - B04'te ikisi de yanlış (GA04).
- **Gecikme:** Groq Qwen belirgin şekilde daha hızlı. llm-only p50/p95 772/1248 ms; Nemotron v2'de 1159/2097 ms.
- **Kayıt:** Ölçüm kayıplarında Groq'ta hiç 429 yok; Nemotron llm-only v2'de 9 soru ölçülemedi.

### Gecikme (SPEC 2 sn)

- **v1:** Nemotron yanıtlarının hibritte 8'de 5'i, llm-only'de 21'de 15'i 2000 ms'yi aşıyordu; llm-only p95 4081 ms.
- **v2:**
  - Hibrit: p95 1604 ms, 2000 ms'yi aşan yanıt yok.
  - llm-only: 2000 ms'yi aşan iki çağrı var. Biri N03 (2097 ms, geçerli yanıt), diğeri N14 (18 235 ms, ağ hatası; zaten fallback). SPEC simülasyonunda (b) N03 `SYS-UNSURE`'a çevrildi, Top-1 %90,5'ten %85,7'ye düştü.
- **Hipotez:** Gecikmedeki düşüş büyük ölçüde reasoning token'larının artık üretilmemesinden geliyor. Ücretsiz kuyruk yükü ölçülmedi.

### Bundan sonra ne yapardım

1. **Fallback'ten gelen cevapları doğruluk hesabında ayrı tutmak:** Top-1'i "model cevabıyla doğru" ve "fallback ile doğru" olarak ikiye ayırmak; ConnectionError/429/timeout kaynaklı doğruları ayrıca işaretlemek. Nemotron llm-only v2'deki B01 gibi şans eseri doğrular metriği şişirmemeli.
2. **Nemotron llm-only v2'yi tamamlamak:** Kota yenilendiğinde kalan 9 soruyu koşmak. Koşucu kaldığı yerden devam eder. Ardından diferansiyel kıyası 30/30 ortak soruyla tekrarlamak.
3. **Belirsiz sorularda soru sorma:** Prompt'a "birden çok klip makulse SYS-UNSURE" örnekleri eklemek ya da LLM için güven eşiğini (V7) belirsiz kategorilerde yükseltmek. Bunu ayrı bir doğrulama setiyle ölçmek (B01 tipi hatalar).
4. **Prompt'a kısa açıklamalar:** Katalog satırlarına bir cümlelik ayırt edici ipucu eklemek (ör. GA04 "commit yanlış dalda" / GA11 "dal silindi"). Hipotez: N11 tipi başlık karışmasını azaltır.
5. **K1 anahtar kelime boşlukları:** GA07 ve GA09'a panik dili ifadeleri eklemek (rules modundaki N07, N09, N14). Golden set'e bakarak eklemek aşırı uyum riski taşır; ayrı bir setle ölçmek gerekir.
6. **Tekrar tutarlılığı metriği:** Doğrulukla birlikte raporlamak. R03 gibi "tutarlı ama yanlış" durumları ayrı göstermek.
