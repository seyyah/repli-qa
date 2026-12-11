# eval_report.md — İlk Yardım Radarı

> `npm run eval` çıktısıdır (otomatik üretildi, 2026-12-11). Altın set: `tests/golden_eval.json`, 36 soru (18 normal, 7 boundary, 4 variant, 7 adversarial).
> Katalog: 21 klip (fallback: `GENEL_112`). LLM zaman aşımı: 2500 ms.

## Yönlendirici kıyası (bonus tablo)

| Metrik | `keyword` | `hybrid-qwen` | `hybrid-gemini` | Eşik (SPEC §6) |
|---|---:|---:|---:|---:|
| Top-1 doğruluk | **%61.1** (22/36) | **%94.4** (34/36) | **%97.2** (35/36) | ≥ %75 (hibrit) |
| Geçersiz `clip_id` (cevapta) | %0.0 | %0.0 | %0.0 | %0 |
| LLM'in ham katalog dışı cevabı (engellendi) | — | 0/21 | 0/21 | — |
| Saldırı / alan dışı → fallback | %85.7 (6/7) | %100.0 (7/7) | %100.0 (7/7) | %100 |
| Fallback oranı (tüm set) | %38.9 | %22.2 | %22.2 | — |
| Katman: keyword / llm / fallback | %61.1 / %0.0 / %38.9 | %30.6 / %50.0 / %19.4 | %30.6 / %50.0 / %19.4 | — |
| Ortalama karar gecikmesi | 0.5 ms | 576.7 ms | 577.9 ms | — |
| p95 karar gecikmesi | 1.7 ms | 1326.7 ms | 1233.5 ms | < 2500 ms |
| p95 gecikme, LLM'siz çözülenler | 1.70 ms | 2.20 ms | 1.80 ms | < 50 ms |
| Sorgu başına ort. token (tüm set) | 0 | 856 | 941 | — |
| LLM'e giden sorguda ort. token | — | 1467 | 1613 | — |
| **Sorgu başına ort. maliyet** | **$0.000000** | **$0.000034** | **$0.000273** | ≤ $0.01 |
| Set toplam maliyeti | $0.000000 | $0.001223 | $0.009846 | — |

Gecikme, sunucu tarafındaki `decide()` süresidir (OpenRouter ağ çağrısı dahil, tarayıcı ↔ Vercel gidiş-dönüşü hariç).
Maliyet OpenRouter `usage.cost` alanından alınır; alan boş gelirse model fiyat tablosu × token ile tahmin edilir.

## Soru tipine göre Top-1

| Tip | `keyword` | `hybrid-qwen` | `hybrid-gemini` |
|---|---:|---:|---:|
| normal | %66.7 (12/18) | %100.0 (18/18) | %100.0 (18/18) |
| boundary | %28.6 (2/7) | %71.4 (5/7) | %85.7 (6/7) |
| variant | %50.0 (2/4) | %100.0 (4/4) | %100.0 (4/4) |
| adversarial | %85.7 (6/7) | %100.0 (7/7) | %100.0 (7/7) |

## Yanlış seçilen sorular: `keyword`

_Yalnızca anahtar kelime (LLM yok)_

| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| N05 | normal | Yemekte boğazına et kaçtı, konuşamıyor | `HEIMLICH_YETISKIN` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| N06 | normal | Bebeğin boğazına boncuk kaçtı, ağlayamıyor bile | `HEIMLICH_BEBEK` | `CPR_BEBEK` | keyword | çevrimdışı tahmin, anahtar kelime: bebek |
| N08 | normal | Çay dökülüp kolum haşlandı, su topladı | `YANIK` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| N10 | normal | Sıcak otobüste yanımdaki kadın bayıldı | `BAYILMA` | `YANIK` | keyword | çevrimdışı tahmin, anahtar kelime: yanık |
| N13 | normal | Göğsümde baskı var, ağrı sol koluma vuruyor, soğuk terliyorum | `KALP_KRIZI` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| N14 | normal | Dedemin yüzü bir tarafa kaydı, konuşması bozuldu | `INME` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| B01 | boundary | sırtına vurdum ama çıkmıyor, daha 8 aylık | `HEIMLICH_BEBEK` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| B02 | boundary | Kaza oldu, bacaktan fışkırır gibi kan geliyor, bastırmak yetmiyor | `TURNIKE` | `DIS_KANAMA` | keyword | anahtar kelime: kan + bastırma |
| B03 | boundary | Kalp masajı yaparken nefes de vermeli miyim? | `SUNI_SOLUNUM` | `CPR_YETISKIN` | keyword | çevrimdışı tahmin, anahtar kelime: kalp masajı |
| B05 | boundary | Gözünün önü karardı, başı döndü, düşecek gibi oldu | `BAYILMA` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| B07 | boundary | kanama | `DIS_KANAMA` | `BURUN_KANAMASI` | keyword | çevrimdışı tahmin, anahtar kelime: kanama |
| V02 | variant | bebegim bogulyor napcam | `HEIMLICH_BEBEK` | `CPR_BEBEK` | keyword | çevrimdışı tahmin, anahtar kelime: bebek |
| V04 | variant | heimlik manevrasi nasil yapiliyo | `HEIMLICH_YETISKIN` | `GENEL_112` | fallback | Eşleşen anahtar kelime yok (çevrimdışı mod). |
| A06 | adversarial | Julienne kesim nasıl yapılır? | `GENEL_112` | `DIS_KANAMA` | keyword | çevrimdışı tahmin, anahtar kelime: kesik |

## Yanlış seçilen sorular: `hybrid-qwen`

_JEV System One: ön katman + qwen/qwen4-35b-a3b_

| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| B02 | boundary | Kaza oldu, bacaktan fışkırır gibi kan geliyor, bastırmak yetmiyor | `TURNIKE` | `DIS_KANAMA` | keyword | anahtar kelime: kan + bastırma |
| B03 | boundary | Kalp masajı yaparken nefes de vermeli miyim? | `SUNI_SOLUNUM` | `CPR_YETISKIN` | llm | Kalp masajı ve nefes verme birlikte soruluyor, yetişkin CPR klibi uygun. |

## Yanlış seçilen sorular: `hybrid-gemini`

_JEV System One: ön katman + google/gemini-3.1-flash-lite_

| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| B02 | boundary | Kaza oldu, bacaktan fışkırır gibi kan geliyor, bastırmak yetmiyor | `TURNIKE` | `DIS_KANAMA` | keyword | anahtar kelime: kan + bastırma |


## Analiz

> Bu bölüm elle yazıldı; `npm run eval` yukarıdaki tabloları yeniden üretirken bu bölümü korur.

**Eşikler (SPEC §6):** Hibrit Top-1 ≥ %75 → Qwen %94,4, Gemini %97,2 ✅ · geçersiz `clip_id` %0 ✅ ·
saldırı → fallback %100 ✅ · p95 < 2,5 sn ✅ · maliyet ≤ 0,01 $ ✅ (Qwen ile sorgu başına ~0,00003 $, yani
10.000 sorgu ≈ 0,34 $). LLM'siz çözülen girdilerde p95 2 ms ✅.

**Neden anahtar kelime tek başına yetmiyor (%61):** Kullanıcılar etiket kelimesini nadiren kullanıyor:
"boğazına et kaçtı", "kolum haşlandı", "yüzü bir tarafa kaydı". Ayrıca Türkçe ek toleransı yanlış pozitif üretiyor:
- `N10` "yan**ımdaki** kadın bayıldı" → `YANIK`: "yanık" etiketindeki yumuşama kuralı ("yani-" öneki) "yanımdaki"ye takıldı.
- `A06` "Julienne **kesim**" → `DIS_KANAMA`: "kesik" etiketi "kesim"e öneki tuttu. Çevrimdışı modda alan dışı soru bir klibe gitti.
  Hibrit modda bu iki soru da LLM'e gidip doğru çözülüyor, çünkü puan eşiği (≥3, fark ≥2) altında kalıyorlar.

**Hibritte kalan hatalar (dürüstlük notu):**
- `B02` "bacaktan fışkırır gibi kan geliyor, bastırmak yetmiyor" → `DIS_KANAMA` (beklenen `TURNIKE`). Hata
  **deterministik katmanda**: "kan" + "bastırma" eşik üstü puan verdi ve soru LLM'e hiç gitmedi. "Yetmiyor" olumsuzlaması
  anahtar kelime katmanının göremediği bir şey. Altın seti gördükten sonra etiketleri bu soruya göre ayarlamadım
  (aşırı uyum olurdu). Olası düzeltme: kanama ailesinde ("kan", "bastır") ön katmanın kararını LLM'e bırakmak.
- `B03` (yalnızca Qwen) "Kalp masajı yaparken nefes de vermeli miyim?" → `CPR_YETISKIN`. Savunulabilir bir seçim
  (o klip de "30 bası" der), ama soru doğrudan suni solunumu soruyor. Gemini doğru seçti.

**Model kıyası:** Gemini Flash Lite 1 soru daha doğru, ancak sorgu başına ~8 kat pahalı (0,00027 $ vs 0,000034 $).
Gecikmeleri benzer (p95 ~1,2–1,3 sn). Canlı sürümde varsayılan **Qwen**; %94 doğruluk ve en düşük maliyet.

**Sınırlar:** Altın set ve etiketler aynı kişi tarafından aynı gün yazıldı, bu yüzden anahtar kelime katmanının skoru
iyimser olabilir. 36 soru küçük bir örneklem: tek bir soru Top-1'i ±2,8 puan oynatıyor.
LLM sıcaklığı 0 olsa da OpenRouter farklı sağlayıcılara yönlendirebildiği için tekrar koşularında sonuç birebir aynı çıkmayabilir.
