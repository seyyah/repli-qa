# Model Seçimi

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

## Groq (Bonus 1: ikinci model, ücretsiz katman)

**Seçilen model:** `qwen/qwen3.8-27b` (sağlayıcı: Groq, `LLM_PROVIDER=groq`).

**Nasıl seçildi:** OpenRouter hesabına kredi yüklenemediği için ikinci model Groq'un ücretsiz katmanıyla ölçüldü. Groq `GET /openai/v1/models` listesi (2026-12-04) tarandı. Listede metin üreten modeller: `allam-2-7b`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `openai/gpt-oss-safeguard-20b` ve `qwen/qwen3.8-27b`. Kalanlar ses (whisper, orpheus) ve güvenlik sınıflandırıcısı (llama-prompt-guard) modelleriydi. Görevin öncelik verdiği Qwen ailesinden bir model mevcuttu, bu yüzden Llama'ya geçmeye gerek kalmadı.

**Gerekçe:**
- Qwen ailesinden; asıl plandaki "bir Qwen modeli" şartını karşılıyor.
- Nemotron'dan (NVIDIA) farklı bir aile → gerçek bir diferansiyel kıyas.
- 131k bağlam, JSON çıktı modu destekleniyor.
- Qwen3 bir reasoning ailesi olduğu için Nemotron'daki hatanın tekrarlanmaması amacıyla istek gövdesine `reasoning_effort: "none"` eklendi. Tek bir deneme isteğinde model düşünme adımı olmadan doğrudan geçerli JSON döndürdü (`finish_reason: stop`, 68 token).

**Limitler ve bütçe:** Yanıt başlıklarına göre ücretsiz katman günde 1000 istek ve dakikada 8000 token veriyor. Bir istek yaklaşık 630 token tuttuğu için istekler arasına 8 sn bekleme konuldu. Plan 8 (llm) + 21 (llm-only) = 29 istekti; 429 almadan tamamlandı.

**Kıyas koşulu:** Groq koşuları ve Nemotron'un v2 koşuları aynı router sürümüyle (`v2 (düzeltme sonrası)`) yapıldı. Gemma'nın sonuçları v1 router'la alındığı için diferansiyel kıyasa dahil edilmedi.
