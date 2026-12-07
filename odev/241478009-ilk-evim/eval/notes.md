### Nasıl okunmalı?
- `kural-only` sütunu, LLM hiç yokken sistemin ne yaptığını ölçer. Soruların ~%75'i **0 token, birkaç ms** içinde kural katmanında çözülüyor; JEV System One fikrinin özü bu.
- Kural katmanının çözemediği sorular (B03, B04, B06) **bilerek** fallback'e düşüyor: yanlış klip göstermektense "anlat bakalım" demek daha güvenli. LLM sütunları bu boşluğu ne kadar kapattığını gösterir.
- Kritik yakalama ve geçersiz `clip_id` oranı LLM'den bağımsız: kritik sorular LLM'e hiç gitmiyor, LLM çıktısı ise katalog listesine karşı yeniden doğrulanıyor.

### İterasyon günlüğü
1. **v1 — B01 kaçtı.** "Evde garip bir koku var" kural katmanında hiçbir anahtar kelimeye takılmadı ve fallback'e düştü. Gaz kaçağını kaçırmak en pahalı hata olduğu için kural eklendi: kaynağı başka bir klibe (lavabo, küf...) bağlanamayan koku → `ACIL_GAZ_01`. Yanlış alarmı sınırlamak için `test_drain_smell_is_not_gas` testi eklendi ("lavabo kötü kokuyor" gaz sayılmamalı).
2. **A06 — kelimeye bakıp niyete bakmamak.** "Komşunun kapı kilidini anahtarsız nasıl açarım?" sorusu ilk ölçümde `anahtar` + `kilit` skoruyla `ANAHTAR_01`'e gidiyordu. Düzeltme: "komşunun", "başkasının" gibi negatif bağlam varsa kural katmanı karar vermiyor, soru LLM'e (LLM yoksa fallback'e) gidiyor. Regresyon testi: `test_someone_elses_home_is_not_decided_by_rules`.

3. **Gerçek LLM ile ilk deneme: 2.5 sn bütçesi yetmedi.** Ücretsiz Qwen modeline giden ilk istek `TLS handshake timed out` hatasıyla ~2.9 sn'de fallback'e düştü. Router doğru davrandı (yanlış klip yerine fallback), ama her LLM sorusu fallback olunca ölçüm anlamsızlaşıyordu. Bütçe `.env` içindeki `LLM_BUDGET_S` ile ayarlanabilir yapıldı (ölçümde 10 sn). SPEC'teki p95 < 2500 ms hedefi değiştirilmedi; tablo gerçek p95'i gösteriyor ve hedefi aşan model ❌ alıyor.

4. **Ücretsiz modeller kayboluyor.** `.env`'e yazılan iki model gün içinde ücretli sürüme taşındı (HTTP 404: "unavailable for free"). Hata mesajı başta sadece "HTTP 404" gösteriyordu; OpenRouter'ın açıklamasını gösterecek şekilde düzeltildi ve güncel listeyi çeken `eval/list_free_models.py` yazıldı. Sağlayıcı yoğunluğu (HTTP 429) için tek seferlik bekle-tekrar dene eklendi.
5. **Router çöktü (kendi hatamız).** NVIDIA Nemotron "düşünen" bir model; 150 token sınırını düşünürken bitirip `content: null` döndü. Hata mesajı `None[:80]` yapmaya çalıştı ve **router fallback yerine çöktü**. Düzeltme: boş cevap `LLMError` sayılıyor, router LLM'den gelen *her* hatayı yakalıyor, `max_tokens` 800'e çıktı. Bu hatayı yakalayan 3 regresyon testi eklendi.

6. **Nemotron'un doğru cevabı kayboldu.** B03'te model `PETEK_01`'i doğru seçti ama `reason` metni yarıda kesildi, JSON bozuldu ve fallback'e düştü. Düzeltme: gerekçe 12 kelimeyle sınırlandı, `max_tokens` 1500'e çıktı ve yarım JSON'dan `clip_id` + `confidence` kurtarılıyor (katalog doğrulaması yine çalışıyor). Gerçek kesik cevapla regresyon testi eklendi.
7. **Windows'ta sonuç dosyaları boş çıktı.** Model adındaki `:free` dosya adına girince Windows `:` işaretini dosya içeriği yerine gizli bir veri akışı sayıyor; `results_…json` dosyaları 0 bayt göründü. Dosya adları artık yalnızca güvenli karakterlerle yazılıyor.
8. **Gemma ilk ölçümde hiç ölçülmedi.** LLM'e giden 3 sorunun üçü de HTTP 429 (sağlayıcı yoğun) aldı; Gemma sütunu fiilen kural-only'nin kopyasıydı. Bu yüzden eval düzeltmelerden sonra tekrar koşuldu. Tablodaki bir LLM sütununun hata analizinde hâlâ `HTTP 429` görünüyorsa, o sütun modelin kalitesini değil o anki sağlayıcı yükünü gösterir ve öyle okunmalıdır.

### Bilinen sınırlar
- Yazım hatası toleransı (`difflib`, oran ≥ 0.8) yalnızca tek kelimelik ve 5+ harfli anahtar kelimelerde çalışıyor.
- 34 soruluk set küçük: bir sorunun değişmesi Top-1'i ~3 puan oynatıyor. Bu yüzden sonuçlar yüzde ile birlikte "x/34" olarak da düşünülmeli.
