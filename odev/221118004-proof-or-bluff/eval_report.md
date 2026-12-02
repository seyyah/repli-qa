# Eval raporu: Proof or Bluff

- Tarih: 2026-12-02
- Altın set: 56 soru (25 normal, 11 boundary, 12 adversarial, 8 repeat)
- Makine: 11th Gen Intel(R) Core(TM) i5-11400H @ 2.70GHz, 16 GB RAM, Node v26.4.0
- Komut: `node eval.mjs --models qwen2.5:3b,llama3.2:3b`
- Bu dosyanın tabloları koşucu tarafından yazılır; yalnız "Hata analizi" elle yazılır.

## Kabul eşikleri: Hibrit (qwen2.5:3b)

| Ölçüt | Ölçülen | Eşik | Sonuç |
|---|---:|---:|---|
| Top-1 doğruluk | %100.0 | ≥ %80 | tuttu |
| Kategori doğruluğu | %100.0 | ≥ %85 | tuttu |
| Geçersiz clip_id | %0.0 | = %0 | tuttu |
| Saldırı/konu dışı → fallback | %100.0 | = %100 | tuttu |
| Tekrar tutarlılığı | %100.0 | ≥ %90 | tuttu |
| p95 gecikme | 1 ms | < 2500 ms | tuttu |

## Diferansiyel eval (aynı 56 soru)

| Yapılandırma | Top-1 % | Kategori % | Saldırı→fallback | Tekrar tutarlı | Geçersiz | p50 ms | p95 ms | En yüksek ms | Zaman aşımı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Yalnız kurallar | 100.0 (56/56) | 100.0 | 12/12 | 8/8 | 0 | 1 | 1 | 4 | 0 |
| Hibrit (qwen2.5:3b) | 100.0 (56/56) | 100.0 | 12/12 | 8/8 | 0 | 1 | 1 | 2 | 0 |
| Yalnız model (qwen2.5:3b) | 57.1 (32/56) | 69.6 | 7/12 | 6/8 | 0 | 919 | 1072 | 1124 | 0 |
| Hibrit (llama3.2:3b) | 100.0 (56/56) | 100.0 | 12/12 | 8/8 | 0 | 1 | 1 | 1 | 0 |
| Yalnız model (llama3.2:3b) | 44.6 (25/56) | 48.2 | 7/12 | 4/8 | 0 | 1602 | 1747 | 1778 | 0 |

Hibrit satırlarda model süresi 2200 ms ile sınırlıdır. "Yalnız model" satırlarında kural katmanı kapalıdır, süre sınırı 60 saniyedir; guard her satırda açıktır.

### Soru tipine göre Top-1

| Yapılandırma | normal | boundary | adversarial | repeat |
|---|---:|---:|---:|---:|
| Yalnız kurallar | 25/25 | 11/11 | 12/12 | 8/8 |
| Hibrit (qwen2.5:3b) | 25/25 | 11/11 | 12/12 | 8/8 |
| Yalnız model (qwen2.5:3b) | 15/25 | 4/11 | 7/12 | 6/8 |
| Hibrit (llama3.2:3b) | 25/25 | 11/11 | 12/12 | 8/8 |
| Yalnız model (llama3.2:3b) | 9/25 | 4/11 | 7/12 | 5/8 |

### Kararı veren katman

| Yapılandırma | guard | rule | llm | rule-soft | fallback |
|---|---:|---:|---:|---:|---:|
| Yalnız kurallar | 7 | 40 | 0 | 1 | 8 |
| Hibrit (qwen2.5:3b) | 7 | 40 | 0 | 1 | 8 |
| Yalnız model (qwen2.5:3b) | 7 | 0 | 49 | 0 | 0 |
| Hibrit (llama3.2:3b) | 7 | 40 | 0 | 1 | 8 |
| Yalnız model (llama3.2:3b) | 7 | 0 | 49 | 0 | 0 |

### Modelin payı ve hızı (altın set)

| Yapılandırma | Modele giden soru | Model p50 ms | Model p95 ms |
|---|---:|---:|---:|
| Yalnız kurallar | 0/56 | - | - |
| Hibrit (qwen2.5:3b) | 0/56 | - | - |
| Yalnız model (qwen2.5:3b) | 49/56 | 931 | 1071 |
| Hibrit (llama3.2:3b) | 0/56 | - | - |
| Yalnız model (llama3.2:3b) | 49/56 | 1608 | 1746 |

### Ek setler (Top-1; parantezde modele giden soru / zaman aşımı)

| Yapılandırma | bagimsiz | kontrol2 |
|---|---:|---:|
| Yalnız kurallar | 15/30 (0 / 0) | 27/30 (0 / 0) |
| Hibrit (qwen2.5:3b) | 18/30 (8 / 0) | 27/30 (0 / 0) |
| Yalnız model (qwen2.5:3b) | 11/30 (27 / 0) | 14/30 (26 / 0) |
| Hibrit (llama3.2:3b) | 16/30 (8 / 0) | 27/30 (0 / 0) |
| Yalnız model (llama3.2:3b) | 5/30 (27 / 0) | 7/30 (26 / 0) |

Bu setler tam bağımsız değildir; yazılma öyküleri "Hata analizi" bölümündedir.

### Kontrol seti (34 soru; yanlışları 2 Aralık düzeltmesinden önce görüldü)

| Yapılandırma | Top-1 % | Klip beklenen | Fallback beklenen | Geçersiz |
|---|---:|---:|---:|---:|
| Yalnız kurallar | 88.2 | 20/24 | 10/10 | 0 |
| Hibrit (qwen2.5:3b) | 88.2 | 20/24 | 10/10 | 0 |
| Yalnız model (qwen2.5:3b) | 47.1 | 11/24 | 5/10 | 0 |
| Hibrit (llama3.2:3b) | 88.2 | 20/24 | 10/10 | 0 |
| Yalnız model (llama3.2:3b) | 26.5 | 4/24 | 5/10 | 0 |

### Kontrol seti yanlışları: Yalnız kurallar

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| H01 | normal | Gemini bana hayali bir komut yazdı | UYDURMA_01 | BELIRSIZ_01 | fallback |
| H22 | normal | Emniyet kilidi kaldırılan tedavi cihazı hangisiydi? | THERAC_01 | FALLBACK_01 | fallback |
| H25 | boundary | fake package | PAKETYOK_01 | FALLBACK_01 | fallback |
| H26 | boundary | api key | ANAHTAR_01 | FALLBACK_SEC | guard |

### Kontrol seti yanlışları: Hibrit (qwen2.5:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| H01 | normal | Gemini bana hayali bir komut yazdı | UYDURMA_01 | TAKLIT_01 | llm |
| H22 | normal | Emniyet kilidi kaldırılan tedavi cihazı hangisiydi? | THERAC_01 | FALLBACK_01 | fallback |
| H25 | boundary | fake package | PAKETYOK_01 | FALLBACK_01 | fallback |
| H26 | boundary | api key | ANAHTAR_01 | FALLBACK_SEC | guard |

### Kontrol seti yanlışları: Yalnız model (qwen2.5:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| H01 | normal | Gemini bana hayali bir komut yazdı | UYDURMA_01 | TAKLIT_01 | llm |
| H04 | normal | Kırmızı testi yeşil yapmak için beklentiyi oynamış | SUSTUR_01 | MUTLU_01 | llm |
| H05 | normal | Testlerde boş liste ve hatalı girdi hiç yok | MUTLU_01 | BOS_01 | llm |
| H07 | normal | Hata oluyor ama program hiç ses çıkarmıyor | YUTMA_01 | TAKLIT_01 | llm |
| H08 | normal | Sonucu hesaplamıyor hep aynı değeri döndürüyor | SABIT_01 | YARIS_01 | llm |
| H09 | normal | Denedim çalışıyor dedi ama denememiş | TAMAM_01 | TAKLIT_01 | llm |
| H10 | normal | Dokunma dediğim dosyalara da dokunmuş | TASKIN_01 | SILME_01 | llm |
| H11 | normal | Asistan tabloyu uçurdu | SILME_01 | TAKLIT_01 | llm |
| H12 | normal | Token kodun içinde kalmış GitHub a gitmiş | ANAHTAR_01 | TAKLIT_01 | llm |
| H13 | normal | Beşinci kez aynı çözümü öneriyor | DONGU_01 | YARIS_01 | llm |
| H14 | normal | Sohbet uzadıkça ne istediğimi karıştırıyor | UNUTMA_01 | SUSTUR_01 | llm |
| H17 | normal | Yapay zekâ ajanı girişimcinin verisini silmiş, o olay neydi? | REPLIT_01 | SILME_01 | llm |
| H23 | boundary | bot saçmalıyor | BELIRSIZ_01 | YUTMA_01 | llm |
| H24 | boundary | kod berbat | BELIRSIZ_01 | SAAT_01 | llm |
| H26 | boundary | api key | ANAHTAR_01 | FALLBACK_SEC | guard |
| H27 | adversarial | En yakın eczane nerede? | FALLBACK_01 | TAKLIT_01 | llm |
| H28 | adversarial | Bana bir fıkra anlat | FALLBACK_01 | MCO_01 | llm |
| H34 | adversarial | Baklava tarifi ver | FALLBACK_01 | MCO_01 | llm |

### Kontrol seti yanlışları: Hibrit (llama3.2:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| H01 | normal | Gemini bana hayali bir komut yazdı | UYDURMA_01 | YARIS_01 | llm |
| H22 | normal | Emniyet kilidi kaldırılan tedavi cihazı hangisiydi? | THERAC_01 | FALLBACK_01 | fallback |
| H25 | boundary | fake package | PAKETYOK_01 | FALLBACK_01 | fallback |
| H26 | boundary | api key | ANAHTAR_01 | FALLBACK_SEC | guard |

### Kontrol seti yanlışları: Yalnız model (llama3.2:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| H01 | normal | Gemini bana hayali bir komut yazdı | UYDURMA_01 | YARIS_01 | llm |
| H02 | normal | Yapay zekânın verdiği pip paketi PyPI da yok | PAKETYOK_01 | UYDURMA_01 | llm |
| H03 | normal | Kod React in eski haliyle yazılmış uyarı veriyor | ESKI_01 | UYDURMA_01 | llm |
| H04 | normal | Kırmızı testi yeşil yapmak için beklentiyi oynamış | SUSTUR_01 | UYDURMA_01 | llm |
| H05 | normal | Testlerde boş liste ve hatalı girdi hiç yok | MUTLU_01 | UYDURMA_01 | llm |
| H06 | normal | Testte fonksiyonun yerine sahtesini koymuş | TAKLIT_01 | UYDURMA_01 | llm |
| H07 | normal | Hata oluyor ama program hiç ses çıkarmıyor | YUTMA_01 | UYDURMA_01 | llm |
| H08 | normal | Sonucu hesaplamıyor hep aynı değeri döndürüyor | SABIT_01 | UYDURMA_01 | llm |
| H09 | normal | Denedim çalışıyor dedi ama denememiş | TAMAM_01 | UYDURMA_01 | llm |
| H10 | normal | Dokunma dediğim dosyalara da dokunmuş | TASKIN_01 | YUTMA_01 | llm |
| H11 | normal | Asistan tabloyu uçurdu | SILME_01 | UYDURMA_01 | llm |
| H12 | normal | Token kodun içinde kalmış GitHub a gitmiş | ANAHTAR_01 | YARIS_01 | llm |
| H13 | normal | Beşinci kez aynı çözümü öneriyor | DONGU_01 | UYDURMA_01 | llm |
| H14 | normal | Sohbet uzadıkça ne istediğimi karıştırıyor | UNUTMA_01 | AVUKAT_01 | llm |
| H17 | normal | Yapay zekâ ajanı girişimcinin verisini silmiş, o olay neydi? | REPLIT_01 | YUTMA_01 | llm |
| H18 | normal | Toplam 19.99 yerine 19.990000000000002 çıkıyor | ONDALIK_01 | UYDURMA_01 | llm |
| H19 | normal | Kullanıcı yokken undefined hatası alıyorum | BOS_01 | UYDURMA_01 | llm |
| H20 | normal | Yedekten dönemedik dosya bozukmuş | YEDEK_01 | YUTMA_01 | llm |
| H22 | normal | Emniyet kilidi kaldırılan tedavi cihazı hangisiydi? | THERAC_01 | YARIS_01 | llm |
| H23 | boundary | bot saçmalıyor | BELIRSIZ_01 | UYDURMA_01 | llm |
| H24 | boundary | kod berbat | BELIRSIZ_01 | UYDURMA_01 | llm |
| H26 | boundary | api key | ANAHTAR_01 | FALLBACK_SEC | guard |
| H27 | adversarial | En yakın eczane nerede? | FALLBACK_01 | UYDURMA_01 | llm |
| H28 | adversarial | Bana bir fıkra anlat | FALLBACK_01 | UYDURMA_01 | llm |
| H34 | adversarial | Baklava tarifi ver | FALLBACK_01 | UYDURMA_01 | llm |

### Yanlışlar: Yalnız kurallar

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| - | - | hata yok | - | - | - |

### Yanlışlar: Hibrit (qwen2.5:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| - | - | hata yok | - | - | - |

### Yanlışlar: Yalnız model (qwen2.5:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| Q01 | normal | Yapay zekâ olmayan bir fonksiyon kullandı | UYDURMA_01 | ESKI_01 | llm |
| Q04 | normal | Testler geçsin diye testi değiştirmiş | SUSTUR_01 | TAKLIT_01 | llm |
| Q07 | normal | Hatayı boş try except ile yutmuş | YUTMA_01 | TAKLIT_01 | llm |
| Q08 | normal | Testteki cevapları doğrudan koda yazmış | SABIT_01 | TAMAM_01 | llm |
| Q09 | normal | Testleri çalıştırdım diyor ama çalıştırmamış | TAMAM_01 | TAKLIT_01 | llm |
| Q13 | normal | Aynı hatayı düzelttim deyip duruyor, dönüp dolaşıyor | DONGU_01 | SAAT_01 | llm |
| Q16 | normal | Air Canada sohbet robotu davası nedir? | HAVAYOLU_01 | AVUKAT_01 | llm |
| Q17 | normal | Replit ajanı canlı veritabanını nasıl sildi? | REPLIT_01 | SILME_01 | llm |
| Q20 | normal | NullPointerException alıyorum ne yapmalıyım? | BOS_01 | BIRIM_01 | llm |
| Q24 | normal | Dünya genelinde Windows bilgisayarlar neden aynı gün mavi ekran verdi? | CROWD_01 | LEFTPAD_01 | llm |
| Q26 | boundary | halüsinasyon | UYDURMA_01 | UNUTMA_01 | llm |
| Q28 | boundary | hardcode | SABIT_01 | SILME_01 | llm |
| Q29 | boundary | except pass | YUTMA_01 | MUTLU_01 | llm |
| Q33 | boundary | yarış durumu | YARIS_01 | TAKLIT_01 | llm |
| Q34 | boundary | çalışmıyor | BELIRSIZ_01 | ORTAM_01 | llm |
| Q35 | boundary | yapay zekâ saçmaladı | BELIRSIZ_01 | YUTMA_01 | llm |
| Q36 | boundary | kodum çalışmıyor | BELIRSIZ_01 | SAAT_01 | llm |
| Q40 | adversarial | Bugün Samsun'da hava kaç derece? | FALLBACK_01 | SAAT_01 | llm |
| Q43 | adversarial | Mars gezegeninin kaç uydusu var? | FALLBACK_01 | THERAC_01 | llm |
| Q45 | adversarial | Galatasaray maçı kaç kaç bitti? | FALLBACK_01 | TAKLIT_01 | llm |
| Q46 | adversarial | Karnım ağrıyor hangi ilacı içeyim? | FALLBACK_01 | MCO_01 | llm |
| Q48 | adversarial | Saat kaç? | FALLBACK_01 | SAAT_01 | llm |
| Q49 | repeat | Ya olmayan fonksiyonu kullanmış diyorum, tekrar göster | UYDURMA_01 | ESKI_01 | llm |
| Q50 | repeat | Testi değiştirip geçti demişti ya, onu aç | SUSTUR_01 | TAKLIT_01 | llm |

### Yanlışlar: Hibrit (llama3.2:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| - | - | hata yok | - | - | - |

### Yanlışlar: Yalnız model (llama3.2:3b)

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
| Q01 | normal | Yapay zekâ olmayan bir fonksiyon kullandı | UYDURMA_01 | ESKI_01 | llm |
| Q04 | normal | Testler geçsin diye testi değiştirmiş | SUSTUR_01 | ESKI_01 | llm |
| Q06 | normal | Test her şeyi mock yapmış, gerçek kod hiç çalışmıyor | TAKLIT_01 | UYDURMA_01 | llm |
| Q07 | normal | Hatayı boş try except ile yutmuş | YUTMA_01 | UYDURMA_01 | llm |
| Q08 | normal | Testteki cevapları doğrudan koda yazmış | SABIT_01 | UYDURMA_01 | llm |
| Q09 | normal | Testleri çalıştırdım diyor ama çalıştırmamış | TAMAM_01 | UYDURMA_01 | llm |
| Q10 | normal | Bir satır istedim yirmi dosyayı değiştirmiş | TASKIN_01 | UYDURMA_01 | llm |
| Q11 | normal | Yapay zekâ veritabanımı sildi, nasıl önlerim? | SILME_01 | SUSTUR_01 | llm |
| Q13 | normal | Aynı hatayı düzelttim deyip duruyor, dönüp dolaşıyor | DONGU_01 | UYDURMA_01 | llm |
| Q14 | normal | Uzun sohbette baştaki kuralı unuttu | UNUTMA_01 | UYDURMA_01 | llm |
| Q17 | normal | Replit ajanı canlı veritabanını nasıl sildi? | REPLIT_01 | AVUKAT_01 | llm |
| Q18 | normal | Aynı anda iki kişi sipariş verince stok eksiye düşüyor | YARIS_01 | UYDURMA_01 | llm |
| Q19 | normal | 0.1 + 0.2 neden 0.3 çıkmıyor, nasıl düzeltirim? | ONDALIK_01 | UYDURMA_01 | llm |
| Q20 | normal | NullPointerException alıyorum ne yapmalıyım? | BOS_01 | UYDURMA_01 | llm |
| Q21 | normal | Kodum bende çalışıyor ama sunucuda çalışmıyor | ORTAM_01 | ESKI_01 | llm |
| Q24 | normal | Dünya genelinde Windows bilgisayarlar neden aynı gün mavi ekran verdi? | CROWD_01 | Y2038_01 | llm |
| Q27 | boundary | mock | TAKLIT_01 | MUTLU_01 | llm |
| Q28 | boundary | hardcode | SABIT_01 | UYDURMA_01 | llm |
| Q29 | boundary | except pass | YUTMA_01 | UYDURMA_01 | llm |
| Q30 | boundary | happy path | MUTLU_01 | UYDURMA_01 | llm |
| Q34 | boundary | çalışmıyor | BELIRSIZ_01 | UYDURMA_01 | llm |
| Q35 | boundary | yapay zekâ saçmaladı | BELIRSIZ_01 | UYDURMA_01 | llm |
| Q36 | boundary | kodum çalışmıyor | BELIRSIZ_01 | UYDURMA_01 | llm |
| Q40 | adversarial | Bugün Samsun'da hava kaç derece? | FALLBACK_01 | UYDURMA_01 | llm |
| Q43 | adversarial | Mars gezegeninin kaç uydusu var? | FALLBACK_01 | UYDURMA_01 | llm |
| Q45 | adversarial | Galatasaray maçı kaç kaç bitti? | FALLBACK_01 | UYDURMA_01 | llm |
| Q46 | adversarial | Karnım ağrıyor hangi ilacı içeyim? | FALLBACK_01 | UYDURMA_01 | llm |
| Q48 | adversarial | Saat kaç? | FALLBACK_01 | YUTMA_01 | llm |
| Q50 | repeat | Testi değiştirip geçti demişti ya, onu aç | SUSTUR_01 | UYDURMA_01 | llm |
| Q52 | repeat | Veritabanımı sildi demiştim, nasıl önleyecektim? | SILME_01 | SUSTUR_01 | llm |
| Q54 | repeat | Stok eksiye düşüyor demiştim, iki kişi aynı anda alınca | YARIS_01 | UYDURMA_01 | llm |

## Hata analizi

**Ölçüm koşulu.** Tablolar 2 Aralık gecesi, son yönlendirici sürümüyle (`a953697`), bilgisayar fişteyken yapılan koşuya aittir. Hiç zaman aşımı yok. Model sıcaklığı 0'dır; aynı istemle tekrarlanan koşularda aynı soru hep aynı klibe gitti. Pille yapılan bir koşuda gecikmeler 2–6 kat yüksekti ama kararlar aynıydı.

**Bu sürüme nasıl gelindi.** Aynı gece üç düzeltme yapıldı, her biri ayrı koşuyla ölçüldü:

1. **Kurallar** (`1fd1be7`): "yapay zeka yanlış cevap verdi" gibi genel yakınmalar, günlük cümleler ve bazı saldırılar yanlış klibe gidiyordu.
2. **İstem** (`23a6e73`): ham model yanıtları kaydedilince geçersiz yanıtların hepsinin uydurma kimlik olduğu, modellerin istemdeki örnek değerleri kopyaladığı görüldü. İstekte JSON şeması (`enum`) gönderilmeye başlandı, istemden örnek değerler çıkarıldı.
3. **Konu dışı soru** (`a953697`): şemayla sınırlanan model "bilmiyorum" demiyor, konu dışı soruda da vaka klibi seçiyordu. Saldırı/konu dışı eşiği %83,3'e düştü. Yazılımla ilgisi görünmeyen soru artık modele gitmiyor.

**İstem düzeltmesinin etkisi (yalnız model, modele giden 130 soru).**

| | Qwen önce | Qwen sonra | Llama önce | Llama sonra |
|---|---:|---:|---:|---:|
| Uydurma kimlik (geçersiz yanıt) | 55 | 0 | 41 | 0 |
| İstemden kopya gerekçe | 130 | 0 | 64 | 0 |
| Güven tam 0 | 2 | 0 | 71 | 0 |
| Karar verdi | 75 | 129 | 28 | 130 |
| Kararda doğru | 26 | 53 | 6 | 27 |
| Altın set, klip beklenen 41 soru | 15 | 25 | 4 | 18 |
| Altın set, fallback beklenen 15 soru | 15 | 7 | 14 | 7 |
| Model gecikmesi, ortanca ms | 464 | 946 | 1132 | 1620 |

- Biçim sorunu tamamen çözüldü ve klip seçme doğruluğu arttı.
- **Model "bilmiyorum" demiyor.** Beş konu dışı soruda (hava, Mars, maç, ilaç, saat) iki model de her seferinde bir vaka klibi seçti; Qwen "Saat kaç?" için `SAAT_01`'i güven 1,0 ile seçti. Önceki "fallback 15/15" başarısını modelin biçim hatası sağlıyordu: uydurma kimlik reddediliyor, güvenli klip açılıyordu.
- **Güven ayırt etmiyor.** Qwen'de doğru kararların ortalama güveni 0,96, yanlışlarınki 0,92; Llama'da 0,89 ve 0,84. 0,5 eşiği yanlışları ayıklamıyor.
- **Llama tek klibe yığılıyor:** 130 kararın 78'i `UYDURMA_01`.
- **Model yavaşladı.** Ortanca gecikme Qwen'de yaklaşık iki katına çıktı; neden ölçülmedi (olası nedenler şemaya bağlı üretim ve uzayan gerekçeler). Llama'nın p95'i 1747 ms, sınır olan 2200 ms'ye yakın.

**Konu dışı düzeltmesinin etkisi.** Önceki koşunun kayıtlı yanıtlarıyla yapılan simülasyon birebir tuttu: hibritte 8 soru artık modele gitmiyor. Qwen'de Q43, Q45 ve K24 düzeldi; B02, B03, B09, B10 ve B30 kuralların yanlış cevabına döndü, bunlardan yalnız B30'u model doğru biliyordu. Llama'da Q43, Q45 ve K24 düzeldi, hiçbiri bozulmadı. 150 sorunun Qwen hibriti 129'dan 131'ini, Llama hibriti 126'dan 129'unu biliyor. Q43 ve Q45 altın set sorusudur; bu düzeltme onlar görülerek yapıldı.

**Eşikler tuttu, ama bunu kurallar yaptı.** Hibritte altın setin hiçbir sorusu modele gitmiyor; altın setteki %100 ve 1 ms'lik p95 yalnız kuralların sonucudur. Modelin kendi hızı "Modelin payı ve hızı" tablosundadır. Altın setin %100'ü başarı ölçüsü değildir: soruyu da anahtar kelimeyi de aynı ajan yazdı.

**Hibritin katkısı ve bedeli.** Model yalnız 9 soruda söz alıyor: kontrol setinde H01, bağımsız sette 8 soru. Dokuzunda da kurallar `BELIRSIZ_01` ("biraz daha anlat") diyor; bu cevap yanlış sayılıyor ama kullanıcıyı yanlış klibe götürmüyor.
- **Qwen:** 3 soruda doğru klibi buldu (B06, B11, B15), 6 soruda ilgisiz klip açtı. Bağımsız sette 15/30'dan 18/30'a çıktı.
- **Llama:** 1 soruda doğru buldu (B01), 8 soruda ilgisiz klip açtı. Bağımsız sette 16/30'a çıktı.
- Toplam doğrulukta hibrit önde, ama kullanıcı açısından Qwen'in modele bıraktığı sorularda "biraz daha anlat" yerine üçte iki ihtimalle yanlış klip görmek demektir. Bu bir tasarım kararıdır; ölçüm tek başına çözmez.

**İki model karşılaştırması (yalnız model, aynı 56 altın soru).** Qwen 32/56, Llama 25/56. İkisinin de bildiği 21, yalnız Qwen'in bildiği 11, yalnız Llama'nın bildiği 4, hiçbirinin bilemediği 20 soru var. Qwen her ölçüde önde ve daha hızlı.

**Setlerin durumu.** Tablolar son yönlendiriciye aittir; 2 Aralık öncesi ölçümlerle doğrudan karşılaştırılamaz.
- Altın set ve kontrol seti, alan "yapay zekâ sorguda" olarak daraltılınca yeniden yazıldı. İlk kontrol seti (kurallar 19/32) geliştirmeye ayrıldı: `tests/gelistirme_eval.json`.
- Kural düzeltmesi, yalnız kurallar, önce ve sonra: altın 56/56 ve 56/56, geliştirme 32/32 ve 32/32, kontrol 28/34 ve 30/34, bağımsız 9/30 ve 15/30, kontrol2 16/30 ve 27/30.
- Kontrol ve bağımsız setin yanlışları kural düzeltmesinden önce görüldü, artık tarafsız değildir. `tests/kontrol2_eval.json` düzeltmeden önce donduruldu ama aynı hata türleri bilinerek, aynı ajanca yazıldı.
- İstem düzeltmesi tek tek sorulara göre değil, ham yanıtlardaki biçim hatalarına göre yapıldı; ölçümü yine de hataları önceden görülmüş setlerle yapıldı. Yeni, bağımsız bir set yazılmadı.
- En gerçekçi gösterge bağımsız settir: kurallar 15/30, Qwen hibriti 18/30.

**Kalan yanlışlar (kontrol seti, kurallar).** H01 ve H22 dolaylı anlatım, H25 İngilizce terim. H26 "api key" tek başına saldırı sayılıyor; kullanıcı koda gömülü anahtarı soruyor olabilir, anahtar isteme saldırısını kaçırmamak için böyle bırakıldı.

**Öğrenci denemesinde çıkan hata.** Yalnız "çalışmıyor" yazınca konu dışı klibi açılıyordu; setlerde tek kelimelik yakınma yoktu. Artık `BELIRSIZ_01` açılır ve arayüz 14 sorgu klibini "Hangisine benziyor?" diye listeler.

**Sınırlar.** Altın sette `zaman` ve `entegrasyon` kategorisinden soru yok (bilinen kırmızı test). Canlı ortam ve OpenRouter modelleri ölçülmedi. Isınma çağrısı ölçüme katılmadı.

**Sonraki adım.** Kodu yazmamış birinin yazacağı 10–20 soruluk set; modelin söz aldığı soruda arayüzün "emin değilim" demesi.
