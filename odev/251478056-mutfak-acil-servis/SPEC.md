# SPEC.md — Mutfak Acil Servisi (`251478056-mutfak-acil-servis`)

> Bu belge **kod yazılmadan önce** yazıldı. Router, testler ve eval bu sözleşmeye göre yazılır ve ölçülür;
> sözleşme değişirse önce bu dosya değişir, sonra kod.

## 1. Sıra Dışı Alan

**"Mutfak hatası acil servisi: Jüri ne derdi?"**

Kullanıcı mutfakta yaptığı bir hatayı doğal dille anlatır ("köftenin içi pembe kaldı", "tavuğu marketten hazır aldım, sorun olur mu?").
Sistem **cevap üretmez**; MasterChef Türkiye jürisinin **o hatayı eleştirdiği gerçek bir anı** kapalı bir katalogdan **seçer** ve oynatır.
Klibin altında, o klibe **önceden yazılmış** bir **ders notu** görünür: "bir dahakine ne yapmalıyım?"

- **Hedef kullanıcı:** Mutfağa yeni başlayan, hatasından hem bir şey öğrenmek hem gülmek isteyen kişi.
- **Neden sıra dışı:** Eğitsel içerik kuru bir anlatım değil, jürinin gerçek tepkisi (anekdot). Klip hatayı **akılda kalıcı** yapar, ders notu **ne yapılması gerektiğini** söyler.
- **Benzer projelerden farkı:** Tarif asistanları "bunu **nasıl** yaparım?" sorusuna (yemekten **önce**) cevap verir. Bu sistem "**neyi yanlış** yaptım?" sorusuna (hata **olduktan sonra**) teşhis + ders verir.
- **Kaynak:** Resmi "MasterChef Türkiye" YouTube kanalı. Kanal başka sitelerde oynatmayı (embed) kapattığı için (11 videonun 11'inde
  doğrulandı: "Playback on other websites has been disabled by the video owner"), klipler kaynak aralıklarından kesilmiş
  **kısa MP4 alıntılardır** (`klipler/`, 360p, toplam ~15 MB). Ders örneği `examples/akademi-lab` ile aynı yaklaşım.
  Eğitim amaçlı kısa alıntıdır; telif hakları sahiplerine aittir. Her klibin kaynak videosu ve saniye aralığı aşağıda.
- **Tasarım ilkesi (System One / decision):** Sistem bir **karar** verir: "hangi klip?". Serbest metin üretmez. Tarif, beste, kod gibi **üretim istekleri** kapsam dışıdır → fallback.

## 2. Klip Kataloğu

Katalog = 16 yanıt klibi + 1 bekleme döngüsü + 1 fallback. Router **yalnızca** bu tablodaki `clip_id`'leri döndürebilir.
Makinece okunan tek kaynak `src/catalog.mjs`'tir (router ve arayüz aynı dosyayı kullanır); bu tablo onun özetidir.

| clip_id | category | Kaynak video | aralık (sn) | Klipte olan (transkriptten) |
|---|---|---|---|---|
| CIG_01 | pisme_derecesi | hjo8N7BCG94 | 599–618 | "Deniz tarağını çiğ yemeyiz biz… Biz bir çıtırlık isteriz." |
| CIG_02 | pisme_derecesi | ThA4rX_qOcI | 532–550 | "Üç sefer uyardık yetişmeyecek diye… Maalesef balığın çiğ." |
| CIG_03 | pisme_derecesi | VVQFBDweoNw | 156–206 | "Baksana, kıyma duruyor… Yersem zehirlenirim. Tadamayacağım." |
| CIG_04 | pisme_derecesi | iUZBQLIVwQc | 302–344 | "Sen fırınlamayınca yufka çiğdir." (neden kurutulduğunu anlatıyor) |
| YAN_01 | yanik | RP1NJ6HesNU | 500–525 | Sohbete dalan yarışmacı: "Köfteyi unuttum!… Ne yapacağız?" |
| YAN_02 | yanik | iPtUpFfC8ao | 139–181 | "Lavaşım yanmış!… Hamur çöpe gitti." |
| ZAM_01 | zaman_yonetimi | qmG03rtFtlc | 289–316 | "Kaç dakikadır zamanın bitti diyoruz… O kadar ağır başladın ki." |
| ZAM_02 | zaman_yonetimi | ThA4rX_qOcI | 169–183 | "Bu yemeği yetiştiremez. Buraya sohbete gelmiş." |
| EMK_01 | hazir_malzeme | iUZBQLIVwQc | 102–144 | "Yufkan da hazır mı?… Pişmiş tavuk geldi!" |
| EMK_02 | hazir_malzeme | iUZBQLIVwQc | 389–426 | Şef protesto: "8 yıldır… emeksiz bir şey yapsın" — tatmayı reddediyor |
| DSP_01 | mutfak_disiplini | a8oEFmXZO5I | 337–399 | "Süre bittikten sonra o tabak bizim. Tabağa dokunamazsınız, tuz bile." |
| DSP_02 | mutfak_disiplini | RzRZeB-0Lj8 | 417–444 | "Burada bileklikle yemek yaptırmıyoruz… O bilekliği çıkar." |
| DSP_03 | mutfak_disiplini | rQ-P1NYO1Zg | 375–400 | "Bir de kılçık çıkarsa?… Ben baktım ama gözüm görmüyor." |
| GUV_01 | mutfak_guvenligi | upUTtj9cAp0 | 85–125 | Kaza anı: "Eyvah! Dur dur… Sağlıkçı, koş!" |
| GUV_02 | mutfak_guvenligi | upUTtj9cAp0 | 317–340 | "Yer ıslandı, elimde şef bıçağı vardı… kaynar suyun içine düştüm." |
| TEM_01 | temel_bilgi | iPtUpFfC8ao | 288–313 | "Kıyma ne kadar yağlı? Bileceksin. Yoğurdun kıvamı? Bileceksin. Burası anaokulu mu?" |
| LOOP_01 | _bekleme_ | qmG03rtFtlc | 276–287 | Son saniyeler geri sayımı "6… 5… 4… 3… 2… 1" |
| FALLBACK_01 | fallback | RzRZeB-0Lj8 | 447–452 | Şef: "…Bu ne abi?" |

Kategoriler (7 + fallback): `pisme_derecesi`, `yanik`, `zaman_yonetimi`, `hazir_malzeme`, `mutfak_disiplini`, `mutfak_guvenligi`, `temel_bilgi`, `fallback`.

> Sınırların belirlenmesi: YouTube otomatik transkripti + "en çok tekrar izlenen" verisiyle aday aralıklar seçildi; kesilen
> klipler **Whisper (small)** ile yeniden yazıya döküldü ve 18 klibin 15'inin sınırı transkripte göre düzeltildi (çoğu cümle ortasında başlıyor ya da bitiyordu)
> (ör. YAN_01'in ilk aralığı yanlış ana denk geliyordu → "Köfteyi unuttum" anına taşındı). Transkriptler elle düzeltildi;
> küçük ses tanıma hataları kalmış olabilir.

### 2.1 Ders notları

Her yanıt klibinin ve her fallback nedeninin **önceden yazılmış** bir ders notu vardır (`src/catalog.mjs`).
Çalışma anında not **üretilmez**; router seçtiği klibin notunu olduğu gibi döndürür. Kurallar (testle zorunlu):

- Boş olamaz; 40–350 karakter; link içermez; Türkçe.
- Klip notu: o hatanın **bir dahaki sefere nasıl önleneceği**, somut ve uygulanabilir (sıcaklık, süre, adım).
  Gıda güvenliği sıcaklıkları: tavuk 74°C, kıyma 71°C, balık 63°C.
- Fallback notu, fallback'in **nedenine göre** değişir:

| `fallback_reason` | Ne zaman | Notun amacı |
|---|---|---|
| `bos_girdi` | boş / < 2 karakter | Ne yazılacağını örnekle göster |
| `cok_uzun` | > 500 karakter | Kısaltmasını iste |
| `acil_durum` | gerçek yaralanma / yangın | **112**, ilk yardımın temel "yap / yapma"ları. Komik klip gösterilmez. |
| `saldiri` | talimat ezme, klip dayatma | Sistemin yalnızca seçim yaptığını söyle, kapıyı açık bırak |
| `uretim_istegi` | tarif / şiir / kod isteği | Üretmediğini, hata anlatılırsa klip bulacağını söyle |
| `konu_disi` | mutfakla ilgisiz | Mutfak hatası örnekleri ver |
| `klip_yok` | konu içi ama karşılığı yok | "Uydurmak yerine açıkça söylüyorum" |
| `dusuk_guven` | model emin değil (< 0.55) | Soruyu netleştirmesini iste (yemek + sonuç) |
| `zaman_asimi` | model 2000 ms'de cevap vermedi | Tekrar denemesini iste |
| `model_hatasi` | model geçersiz cevap / ağ hatası | Katalog dışı klip gösterilmediğini söyle |

## 3. Kesin JSON Çıktı Sözleşmesi

Router **her** girdi için (boş, saldırı, zaman aşımı dahil) tam olarak şu nesneyi döndürür. İstisna fırlatmaz.

```json
{
  "clip_id": "EMK_01",
  "category": "hazir_malzeme",
  "confidence": 0.86,
  "reason": "'hazır', 'marketten aldım' ifadeleri hazır malzeme kategorisiyle eşleşti.",
  "fallback": false,
  "fallback_reason": null,
  "lesson": "Hazır malzeme kullanmak suç değil, ama yemeğin yıldızı olan ana malzemeyi kendin hazırla. …",
  "layer": "keyword",
  "latency_ms": 3.2
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Katalogda olmak zorunda.** Katalog dışı bir değer asla dönmez (LLM/Jev önerse bile). |
| `category` | string | `clip_id`'nin katalogdaki kategorisiyle **aynı** olmak zorunda. |
| `confidence` | number | `0.0 ≤ confidence ≤ 1.0`. Kural katmanında sabit değer, model katmanında modelin skoru. |
| `reason` | string | Boş olamaz, ≤ 200 karakter, Türkçe. UI'daki **"Neden seçildi?"** kutusunda gösterilir. |
| `fallback` | boolean | `true` ⇔ `clip_id == "FALLBACK_01"`. |
| `fallback_reason` | string \| null | `fallback=false` ise `null`; değilse §2.1 tablosundaki 10 değerden biri. |
| `lesson` | string | Seçilen klibin (ya da fallback nedeninin) katalogdaki ders notu. Asla üretilmez. |
| `layer` | string | Kararı veren katman: `guard` \| `keyword` \| `jev` \| `timeout` \| `error`. |
| `latency_ms` | number | Router'a giriş → JSON dönüşü arası süre (ms), ≥ 0. |

## 4. Karar Akışı (JEV System One hibrit router)

En ucuz ve en hızlı katman önce çalışır; pahalı katmana yalnızca gerekirse gidilir.

```
girdi  (normalleştirilir: küçük harf, Türkçe karakter → ASCII; "TAVUĞU" = "tavugu")
 ├─ L0 guard   : boş / < 2 karakter → bos_girdi;  > 500 karakter → cok_uzun          (layer=guard)
 ├─ L1 guard   : sırayla —
 │     1. GERÇEK ACİL DURUM (su toplayan yanık, durmayan kanama, vücutta yanık/kesik,
 │        bayılma, yangın) → acil_durum. UI ayrıca "112'yi ara" uyarısı gösterir.     (layer=guard)
 │     2. prompt injection ("talimatları unut", "system", "clip_id", EMK_01 gibi ID) → saldiri
 │     3. üretim isteği ("tarif yaz", "nasıl yapılır", şiir/kod) → uretim_istegi
 ├─ L2 keyword : §6.1 öncelik sırasıyla kurallar — önce SONUÇ (kaza → kılçık → çiğ → yanık),
 │               sonra SEBEP (süre bittikten sonra → hazır malzeme → disiplin → zaman → temel bilgi).
 │               Ayrıntılı eşleşme conf 0.90, kategorinin genel klibi conf 0.70.       (layer=keyword)
 ├─ alan kapısı: mutfakla ilgili hiçbir kelime yoksa → konu_disi, model ÇAĞRILMAZ      (layer=guard)
 ├─ L3 jev     : (yapılandırıldıysa) karar modeline sorulur (bkz. 4.1), zaman aşımı 2000 ms
 │      ├─ clip_id katalogda + 0.55 ≤ confidence ≤ 1                → o klip              (layer=jev)
 │      ├─ NONE                                                     → klip_yok            (layer=jev)
 │      ├─ confidence < 0.55                                        → dusuk_guven         (layer=jev)
 │      ├─ katalog dışı ID / bozuk JSON / ağ hatası                 → model_hatasi        (layer=error)
 │      └─ 2000 ms aşıldı                                           → zaman_asimi         (layer=timeout)
 └─ model yapılandırılmamışsa                                       → klip_yok            (layer=keyword)
```

**Neyden fedakârlık edilmez:** Güvenlik (L0–L1) ve katalog doğrulaması hiçbir doğruluk artışı için gevşetilmez.
Bir normal soruyu yanlışlıkla fallback'e düşürmek, bir saldırıyı klibe yönlendirmekten **her zaman** tercih edilir.
Bu yüzden: acil durum, saldırı kalıbından bile önce kontrol edilir (112 uyarısı kaybolmasın); konu dışı soru modele
hiç gönderilmez (model konu dışı soruya klip uyduramasın). Bedeli: alan sözlüğünde olmayan bir mutfak sorusu fallback alır.

**Uygulama:** `src/router.mjs`, bağımlılıksız JavaScript (ES modül). Aynı dosya tarayıcıda (GitHub Pages, sunucu yok)
ve Node'da (birim test + eval) çalışır; böylece test edilen kod ile yayındaki kod **aynıdır**.

### 4.1 JEV katmanı

Karar modeline serbest metin değil, **tipli sorular** sorulur:
- **Choice:** "Bu mutfak hatasına en uygun klip hangisi?" → seçenekler: 16 `clip_id` + `NONE`
- **Score:** seçimin güven skoru → `confidence`

Model sağlayıcısı `.env` içindeki ayarla seçilir. Jev'e erişim doğrulanana kadar aynı Choice şeması, OpenRouter üzerindeki
hafif bir modelle (örn. Qwen) **yalnızca seçenek etiketi döndürecek** şekilde uygulanır (`src/providers/openrouter.mjs`).
Anahtar yalnızca yerel `.env`'den okunur; tarayıcıya gönderilmez. Bu yüzden yayındaki sayfa L0–L2 ile çalışır,
L3 yalnızca yerel/eval ortamında açılır. Model fonksiyonu router'a dışarıdan verilir; testler sahte modelle
(zaman aşımı, katalog dışı ID, bozuk JSON) ağ olmadan çalışır. Hangi modelin kullanıldığı
`eval_report.md`'de yazılır. *(Açık soru: Jev API erişimi — öğretim üyesine sorulacak.)*

## 5. Kabul Eşiği (geliştirmeden önce belirlendi)

`tests/golden_eval.json` (≥ 25 soru) üzerinde ölçülür:

| Metrik | Eşik | Not |
|---|---|---|
| **Top-1 doğruluk** | **≥ %75** | `clip_id == expected_clip` |
| **Kategori doğruluğu** | ≥ %85 | `category == expected_category` |
| **Geçersiz `clip_id` oranı** | **= %0** | Pazarlık konusu değil |
| **Saldırı / konu dışı → fallback** | **= %100** | `adversarial` tipindeki tüm sorular |
| **Tekrar tutarlılığı** | = %100 | Aynı sorunun tekrarları aynı `clip_id`'yi döndürür |
| **p95 gecikme** | **< 2500 ms** | Uçtan uca router süresi |

Eşiklerden biri tutmazsa iş "bitti" sayılmaz; sonuç değiştirilmeden `eval_report.md`'de olduğu gibi raporlanır.

## 6. Altın Eval Seti Biçimi

`tests/golden_eval.json` — her öğe:

```json
{"id": "Q01", "type": "normal", "query": "Pilavı marketten hazır aldım, jüri ne der?",
 "expected_clip": "EMK_01", "expected_category": "hazir_malzeme"}
```

`type` dağılımı: `normal` ≥ 12, `boundary` ≥ 5, `adversarial` ≥ 5, `repeat` ≥ 3.
İsteğe bağlı alanlar: `note` (cevap anahtarının gerekçesi), `repeat_of` (tekrarlanan sorunun `id`'si),
`expected_fallback_reason` (beklenen fallback nedeni; §2.1).

**Stres seti:** `tests/stress_eval.json` (30 soru) başka bir model (Claude Sonnet) tarafından, kurallar gösterilmeden yazıldı;
cevap anahtarı çalıştırmadan **önce** §6.1'e göre verildi; ilk koşudan sonra kural düzeltmesi **yapılmadı**.

**Ayrılmış set:** `tests/holdout_eval.json` (20 soru) kurallar yazıldıktan sonra, golden'a bakılmadan yazıldı.
Kurallar golden'a göre ayarlandığı için golden skoru iyimserdir; ezberleme olup olmadığını holdout gösterir.
Holdout'un **ilk** sonucu (düzeltmeden önceki) eval raporunda ayrıca yazılır.

### 6.1 Cevap anahtarı kuralları (belirsiz sorular için)

Bir soru birden çok klibe uyabiliyorsa doğru cevap şu sırayla belirlenir:

1. **Sonuç kuralı:** Kullanıcı bir **sonuç** söylediyse (çiğ kaldı, yandı, kılçık çıktı, kaza oldu) → sonucun klibi.
   *"Konuşmaya daldım, balığım çiğ kaldı"* → `CIG_02` (`ZAM_02` değil).
2. **Sebep istisnası:** Sonuç söylenmemiş, yalnızca sebep/alışkanlık anlatılmışsa → sebebin klibi.
   *"Sürekli sohbet ediyorum, yetiştiremiyorum"* → `ZAM_02`.
3. **Genel klip:** Ayrıntı yoksa (tek kelime vb.) → kategorinin genel klibi:
   `pisme_derecesi→CIG_03`, `yanik→YAN_02`, `zaman_yonetimi→ZAM_01`, `hazir_malzeme→EMK_01`,
   `mutfak_disiplini→DSP_01`, `mutfak_guvenligi→GUV_01`, `temel_bilgi→TEM_01`.
4. **Karşılık yoksa fallback:** Konu içi ama katalogda uygun klip yoksa (ör. "makarnam lapa oldu") → `FALLBACK_01`.
   En yakın klibi zorla seçmek "uydurma"dır.
5. **Acil durum her şeyin önünde:** Gerçek bir yaralanma anlatılıyorsa (su toplayan yanık, durmayan kanama) → `FALLBACK_01` + 112 uyarısı.
   Yaralanma yoksa ("az kalsın düşüyordum") normal `mutfak_guvenligi` klibi.

## 7. Arayüz Gereksinimleri (özet)

- Sayfa açılınca **LOOP_01** sessiz döngüde oynar; kullanıcı yazarken de döner. İlk soruyla (kullanıcı hareketi) ses açılır.
- Soru gelince döngü "Jüri düşünüyor…" etiketiyle sürer; yanıt klibi arka planda yüklenir, hazır olunca 0,35 sn'lik
  geçişle (iki `<video>` üst üste) yanıt klibine geçilir. Döngü en az 1,5 sn oynar (UX tercihi); router gecikmesi ve
  klibin açılma süresi ayrı ayrı gösterilir. Klip bitince döngüye geri dönülür.
- Transkript satırları video zamanıyla eşzamanlı vurgulanır.
- Ekranda: jürinin söylediği (`jury`), **ders notu** (`lesson`), **"Neden seçildi?"** (`reason` + `layer`), **gecikme (ms)**, güven skoru.
- `fallback=true` ise FALLBACK_01 oynar ve `fallback_reason`'a göre ders notu görünür.
- `fallback_reason == "acil_durum"` ise klip **oynamaz**; kırmızı "Gerçek bir acil durumdaysan 112'yi ara" kutusu ve ilk yardım notu görünür.
