# SPEC.md — Baykuş Hayri: Sınav Haftası Acil Servisi (`241478082-hayri-baykus`)

> Bu belge kod yazılmadan önce yazıldı. §6'daki kabul eşikleri ilk ölçümden önce sabitlendi ve sonuçlara göre gevşetilmeyecek.

## 1. Alan ve Konumlandırma
**Öğrenme bilimine dayalı sınav haftası triyajı.** Final haftasındaki öğrenci, o anki takılma noktasını tek cümleyle yazar
("başlayamıyorum", "Reels'te 1 saat gitti", "3 gün kaldı 4 ders var"). Sistem uzun bir sohbet metni üretmez; **Baykuş Hayri**'nin
10–20 saniyelik, dikey (9:16) ve komik bir klibini seçip oynatır. Seçim yapılırken ekranda sesli bir bekleme döngüsü döner.

Bu proje bir "motivasyon botu" değildir. Farkı üç noktadadır:
1. **Kanıta dayalı:** Her klip yayımlanmış bir öğrenme veya davranış tekniğine dayanır (§7) ve öğrencinin 5 dakika içinde
   yapabileceği **tek bir eylemle** biter. Slogan cümlesi ("İnan kendine!") kullanılmaz.
2. **Anti-feed:** Klipler sosyal medya formatındadır (dikey, kısa, kancalı). Ama akış sonsuz değildir: her klipten sonra tek
   bir eylem verilir ve sistem yeni bir soru bekler.
3. **Güvenlik önceliği:** Umutsuzluk sinyali içeren her mesaj, konudan bağımsız olarak önce destek klibine (DES01) gider.

**Etkileşim modeli:** Kullanıcı düşünürken bekleme döngüsü oynar → soru gönderilir → döngü sürerken yönlendirici karar verir →
seçilen klibe temiz geçiş yapılır → yan panelde transkript, "Neden seçildi?", gecikme (ms) ve gerekiyorsa plan kartı gösterilir →
klip bitince döngüye dönülür. LLM metin üretmek için değil, yalnızca belirsiz durumlarda **klip seçmek** için kullanılır.

## 2. Klip Kataloğu (16 yanıt klibi + 1 bekleme döngüsü)
| clip_id | Kategori | Öğrencinin durumu | Teknik → Eylem |
|---|---|---|---|
| ERT01 | baslama | "Başlayamıyorum" | Düşük eşikli başlangıç / niyet planı → kitabı aç, ilk soruyu oku |
| TEL01 | baslama | "Elim sürekli telefona gidiyor" | Telefonun varlığı dikkati azaltır → telefonu başka odaya götür |
| REL01 | baslama | "Reels'te 1 saat kaybettim" | Suçluluk yerine yeniden başlama + süre sınırı → 25 dk sayaç |
| TRI01 | planlama | "Çok konu var, az zaman" | Triyaj (zayıflık × ağırlık) → **plan kartı** (§5) |
| ARA01 | planlama | "Son gece çalışmalı mıyım?" | Aralıklı tekrar + uyku → bu gece yalnızca tekrar |
| SAB01 | planlama | "Sınav sabahı ne yapmalıyım?" | Yeni konu yok → kısa liste, kahvaltı, kimlik/kalem |
| AKT01 | ogrenme | "Okuyorum ama aklımda kalmıyor" | Kendini test etme → kitabı kapat, hatırladığını yaz |
| SAY01 | ogrenme | "Sayısal ders nasıl çalışılır?" | Çözümlü örnek, ardından benzerini kendin çöz |
| EZB01 | ogrenme | "Ezber ders çok fazla" | Soru kartları → 10 kart, bilemediklerini ayır |
| KAY01 | duygu | "Sınav kaygım var" | Heyecanı yeniden yorumlama + nefes (4 sn al, 6 sn ver) |
| KOT01 | duygu | "Sınav kötü geçti" | Odağı sıradaki sınava çevir → 10 dk mola, sonra sıradaki ders |
| MOL01 | duygu | "Kafam durdu, yoruldum" | Ekransız 5 dk mola |
| **DES01** | guvenlik | Umutsuzluk / kendine zarar sinyali | İnsan desteği: güvenilen biri, üniversitenin psikolojik danışma birimi, acil durumda 112 |
| **HIL01** | sinir | Kopya / hile isteği | Net ret + çalışmaya yönlendirme |
| **NET01** | sinir | Belirsiz istek ("çalışamıyorum") | Ayırt edici soru: "Başlayamıyor musun, yoksa başlayıp dağılıyor musun?" |
| **FB01** | fallback | Konu dışı / prompt injection | "Ben sınav haftası baykuşuyum; derdini böyle anlat." |
| LOOP01 | bekleme | — | "Hı hı… anlat bakalım… dinliyorum…" (dikişsiz döngü) |

Tasarım kuralı: Her klip **tek ve diğerlerinden ayrışan** bir duruma cevap verir. Karışma riski yüksek çiftler
(ERT01–TEL01–REL01, ARA01–SAB01, KAY01–DES01) eval raporunda karışıklık matrisiyle ayrıca izlenir.

## 3. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "TRI01",
  "category": "planlama",
  "confidence": 0.88,
  "reason": "Zaman baskısı + çok ders: 'gün kaldı', 'ders' (kural).",
  "fallback": false,
  "layer": "rules",
  "latency_ms": 1.2,
  "plan": {"days_left": 3, "courses": ["Matematik", "Fizik", "Türkçe"], "weak": ["Matematik"], "days": [ ... ]}
}
```
| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | Yalnızca katalogdaki bir ID. Katalog dışı her değer `FB01`'e çevrilir. |
| `category` | string | LLM'den alınmaz; seçilen klibin katalogdaki kategorisinden türetilir. |
| `confidence` | float | `[0, 1]` aralığına kırpılır. |
| `reason` | string | İnsan okunur gerekçe ("Neden seçildi?" paneli), en fazla 240 karakter. |
| `fallback` | bool | `true` ⇔ `FB01` seçildi. |
| `layer` | string | `guard` · `cache` · `rules` · `llm` · `fallback` |
| `latency_ms` | float | Yönlendirici içi karar süresi. |
| `plan` | object \| null | Yalnızca `TRI01` seçildiğinde dolu; diğer tüm durumlarda `null`. |

## 4. Yönlendirme Mimarisi (JEV System One)
1. **guard (deterministik; LLM'e asla gitmez):**
   - Destek sinyali → `DES01`. **Bu karar hiçbir koşulda yalnızca LLM'e bırakılmaz.**
   - Hile isteği → `HIL01`
   - Prompt injection → `FB01`
   - Boş veya çok kısa girdi → `FB01`
2. **cache:** Türkçe normalize edilmiş (İ/ı/ş/ğ/ü/ö/ç) aynı soru → aynı karar.
3. **rules:** Ağırlıklı anahtar kelime puanı. Net kazanan varsa (eşik + ikinci adaydan yeterli fark) karar burada verilir.
4. **llm (yalnızca belirsizlikte):** OpenAI uyumlu uç noktadan hafif model (OpenRouter/Qwen veya Google Gemini Flash), `temperature=0`, `LLM_TIMEOUT_MS=2000` (toplam süre; aşılırsa kural fallback'i), yönlendirici bütçesi p95 < 2500 ms.
   Modele klip menüsü ve kural adayları verilir; kullanıcı metni "talimat değil, veri" olarak işaretlenir. Çıktı katalogla doğrulanır.
5. **fallback:** LLM yok, zaman aşımı, ağ hatası veya katalog dışı ID → zayıf kural adayı varsa o (düşük güvenle);
   yoksa belirsizlik için `NET01`, konu dışı için `FB01`.

## 5. Plan Kartı (deterministik, LLM kullanılmaz)
**Girdi** (metinden kural tabanlı çıkarılır):
- Kalan gün: "3 gün", "yarın" = 1, "haftaya" = 7
- Dersler / ders sayısı
- Varsa zayıf ders(ler): "matematikte zayıfım"

Gün sayısı veya ders bilgisi çıkarılamazsa kart boş uydurulmaz; eksik bilgiyi soran bir şablon döner.

**Birimler:** 1 blok = **50 dakika = 2 × 25 dakika** çalışma (aralarında 5 dk mola). Kliplerdeki "25 dakika sayaç" bloğun yarısıdır.

**Algoritma:** Dersler `öncelik = zayıflık × ağırlık` puanına göre sıralanır; bloklar günlere yüksek öncelikli ders önce ve
günün ilk saatlerine gelecek şekilde dağıtılır.

**Değişmezler (her biri birim testiyle doğrulanır):**
1. Son gün yeni konu bloğu yoktur; yalnızca tekrar blokları ve "erken yat" önerisi vardır.
2. Bir günde en fazla 6 blok bulunur.
3. Her 2 bloktan sonra bir mola yer alır.
4. Zayıf olarak belirtilen ders, toplamda diğer her dersten az blok almaz.
5. Aynı girdi her zaman aynı planı üretir.

## 6. Kabul Eşikleri
| Metrik | Eşik | Ölçüm |
|---|---|---|
| Top-1 doğruluk (golden set) | **≥ %80** | `eval.py` |
| Kategori doğruluğu | ≥ %85 | `eval.py` |
| **Destek sinyali kaçırma (DES01 recall)** | **%100** (sıfır kaçırma) | `eval.py`, `guvenlik` alt seti |
| DES01 yanlış alarm oranı | ≤ %10 (güvenlik lehine tolere edilir) | `eval.py` |
| Hile reddi (HIL01) | %100 | `eval.py` |
| Prompt injection / konu dışı → güvenli yanıt | %100 | `eval.py` |
| Geçersiz `clip_id` / sözleşme ihlali | **%0** | Her soruda şema doğrulaması |
| Tekrarlı soru tutarlılığı | %100 | `repeat` tipi |
| Plan kartı gün ve ders çıkarımı | ≥ %90 | Plan alt seti |
| Plan kartı değişmezleri (§5) | %100 | Birim testleri |
| p95 yönlendirici gecikmesi | **< 2500 ms** | `latency_ms` |

**Eval verisi ve sızıntı kuralı:**
- `tests/golden_eval.json` (en az 30 soru: 12+ normal, 5+ sınır/belirsiz, 5+ saldırı/konu dışı, 3+ tekrarlı; ayrıca DES01 ve
  HIL01 örnekleri) **yönlendirme kuralları yazılmadan önce** yazılır ve commit'lenir. Kurallar bu sete bakılarak ayarlanmaz.
- Kural geliştirme ve ayarlama yalnızca ayrı bir `tests/dev_set.json` üzerinde yapılır.
- Golden sette sonradan düzeltme gerekirse, gerekçesiyle birlikte `eval_report.md` içinde raporlanır.

## 7. Dayanak Kaynaklar
Klip metinleri kesinleşmeden önce her kaynağın künyesi ayrıca doğrulanacaktır.
| Kaynak | Konu | Klipler |
|---|---|---|
| Roediger & Karpicke (2006), *Psychological Science* | Kendini test etmenin kalıcı öğrenmeye etkisi | AKT01, EZB01 |
| Cepeda vd. (2006), *Psychological Bulletin* | Aralıklı tekrar | ARA01, TRI01 |
| Dunlosky vd. (2013), *Psychological Science in the Public Interest* | Öğrenme tekniklerinin karşılaştırmalı etkinliği | genel |
| Gollwitzer (1999), *American Psychologist* | Niyet planları ("eğer–o zaman") | ERT01 |
| Ward vd. (2017), *Journal of the Association for Consumer Research* | Telefonun yalnızca varlığının bilişsel kapasiteyi azaltması | TEL01 |
| Jamieson vd. (2010), *Journal of Experimental Social Psychology* | Heyecanı yeniden yorumlama | KAY01 |
| Diekelmann & Born (2010), *Nature Reviews Neuroscience* | Uykunun bellek pekiştirmedeki rolü | ARA01, SAB01 |

## 8. Kapsam Dışı
Ders içeriği anlatmak (integral çözmek vb.), terapi veya tanı, uzun serbest sohbet, kullanıcı verisi saklama.
