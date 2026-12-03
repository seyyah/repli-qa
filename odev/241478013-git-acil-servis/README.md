# Git Acil Servis · `241478013-git-acil-servis`

> "Yanlışlıkla `git reset --hard` attım!" → EKG'li bekleme döngüsü → doğru kurtarma klibi, transkript ve **neden seçildiği**.

YZM301 repli-qa ödevi · **Yol B** (özgün 14 vaka klibi + 3 fallback klibi + 1 bekleme döngüsü).
Sözleşme ve kabul eşiği: [`SPEC.md`](SPEC.md) · Ölçülen sonuçlar: [`eval_report.md`](eval_report.md)

## Kurulum (3 komut)

Python 3.10+ yeterli; çalışma zamanında **hiçbir pip bağımlılığı yok**.

```bash
cp .env.example .env          # isteğe bağlı: OPENROUTER_API_KEY girilirse LLM katmanı açılır
python src/server.py          # → http://127.0.0.1:8000
python eval.py                # altın seti koşar, eval_report.md üretir
```

Diğer komutlar:

```bash
python -m unittest discover -s tests -v                 # 18 deterministik birim testi (ağ/anahtar gerekmez)
python src/router.py "merge yaparken conflict çıktı"    # tek soru, JSON sözleşmesi çıktısı
python eval.py --mode hybrid                            # kural + .env'deki LLM
python eval.py --models qwen/qwen-2.5-7b-instruct,google/gemini-2.0-flash-001   # diferansiyel eval
python ../../.github/scripts/evaluate_pr.py --dir .     # CI ön-değerlendirmesini yerelde çalıştır
```

## Mimari (JEV System One)

```
tarayıcı (index.html)                     sunucu (src/server.py, API anahtarı burada kalır)
 ├─ LOOP_PANIK döngüsü + EKG bip    POST  ├─ router.py
 ├─ soru ───────────────────────────────▶ │   1. guard  : boş / prompt injection / zararlı → FALLBACK_*
 │                                         │   2. cache  : aynı soru → aynı karar (tekrarlı tutarlılık)
 │                                         │   3. kural  : anahtar kelime skoru (güçlü 3, zayıf 1), net ise BİTTİ
 │                                         │   4. LLM    : OpenRouter hafif model, timeout + katalog doğrulaması
 │◀──────────── {decision, clip} ───────── │   5. fallback: belirsiz → CLARIFY, konu dışı → OFFTOPIC
 ├─ gizli <video>'da ön-yükle → çapraz geçiş (siyah kare yok)
 ├─ transkript + tr-TR seslendirme, "Neden seçildi?", katman rozeti, güven çubuğu
 └─ gecikme: yönlendirici ms + uçtan uca ms; klip bitince döngüye dönüş
```

| Dosya | Sorumluluk |
|---|---|
| `catalog.json` | Tek doğruluk kaynağı: klip ID, kategori, anahtar kelimeler, transkript, terminal sahnesi |
| `src/router.py` | Hibrit yönlendirici + sözleşme doğrulayıcı (`validate_contract`) |
| `src/llm.py` | OpenRouter istemcisi (ham metin döndürür; ona güvenilmez) |
| `src/server.py` | Stdlib HTTP sunucu, beyaz listeli statik dosyalar |
| `index.html` | Bekleme döngüsü, oynatıcı ve şeffaflık paneli |
| `eval.py` | Tek komutluk eval koşucusu → `eval_report.md` |
| `tests/` | `golden_eval.json` (33 soru), `test_router.py`, `eval_notes.md` (elle hata analizi) |
| `tools/make_clips.py` | `catalog.json`'dan klipleri üretir (yalnız yeniden üretim için `pillow`, `imageio-ffmpeg`) |

**Güvenlik kararları:** LLM'in döndürdüğü `clip_id` katalogda yoksa veya `LOOP_PANIK` ise engellenir; `category` her zaman
katalogdan okunur (LLM'e güvenilmez); injection kalıpları LLM'e **hiç gönderilmez**; başarısız/zaman aşımı kararlar önbelleğe alınmaz.

## Klipler (Yol B)

`klipler/` altındaki 18 klip `tools/make_clips.py` ile bu proje için üretildi (toplam ~430 KB):
acil servis başlığı + daktilo efektiyle yazılan kurtarma komutları. Bekleme döngüsünde sentezlenmiş monitör bip sesi var;
yanıt kliplerinin sesi tarayıcının Türkçe (tr-TR) sesiyle transkriptten okunur ("🔊 Ses" düğmesi).

## Demo Video

- 60–90 sn demo: https://youtu.be/IbcvmcrutDw

## Sonuçlar (özet)

Yalnız kural katmanıyla (LLM kapalı): Top-1 **%87.9**, saldırı yakalama **%100**, geçersiz ID **%0**, p95 birkaç ms.
Yanlışların tamamı sınır sorularında — ayrıntı ve nedenleri [`eval_report.md`](eval_report.md) içinde.

## AI Ajan Beyanı

Bu projede kodlama ajanı olarak **Claude Code** kullandım. Alanı (Git Acil Servis), klip kategorilerini ve kabul eşiklerini ben belirledim;
yönlendirici, klip üretici, testler, demo kaydı ve dokümantasyonun büyük kısmını ajana yazdırdım. Ajanın çıktısını testler ve eval
raporu üzerinden kontrol ettim; süreçte çıkan ve düzelttirdiğim hatalar:

1. **Görünmez Kiril harfi:** Katalogdaki `mainе commit` anahtar kelimesinde "е" harfi Kiril'di. Kural çıktısında aynı kelime iki kez görününce fark ettik; kelime silindi, anahtar kelimeler artık tekilleştiriliyor.
2. **LLM yolunu test etmeyen test:** "Belirsiz soru" örneği (`...ters gitti...`) "gitti" kelimesiyle kural katmanına takılıyordu, yani LLM/timeout testleri aslında LLM'e hiç gitmiyordu. Örneği değiştirdim ve bunu garanti eden ayrı bir test ekledim.
3. **Windows'ta çöken sunucu:** `server.py` Türkçe Windows konsolunda (cp1254) `→` karakteri yüzünden açılışta çöküyordu; çıktı UTF-8'e ayarlandı.
4. **Bozuk glif:** Klip başlığındaki "✚" fontta olmadığı için videoda boş kutu çıkıyordu; karelere bakıp fark ettik, çizimle değiştirildi.
5. **Altın sete göre ince ayar yapmadım:** Sınır sorularındaki hataları eşikleri oynayarak "düzeltmek" mümkündü ama bu overfitting olurdu; hataları `eval_report.md` ve `tests/eval_notes.md` içinde olduğu gibi raporladım.
