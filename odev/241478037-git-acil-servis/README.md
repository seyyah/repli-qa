# Git Acil Servis — `241478037-git-acil-servis`

> "Yanlışlıkla `git reset --hard` attım!" → panik yok: sesli bir **nefes döngüsü** oynarken router en ucuz
> katmanda karar verir ve 20–30 sn'lik **tek bir kurtarma klibi** oynatır. Uzun sohbet yok, doğru komut var.

YZM301 · Ödev 8 (repli-qa) · **Yol B** (kendi ürettiğim 20 klip + bekleme döngüsü) · bireysel.

| | |
|---|---|
| Demo videosu (YouTube, 73 sn, sesli) | https://youtu.be/8hxNbQ9DmMc |
| Demo videosu (72 sn, sesli, depodaki kopya) | [demo/demo.mp4](demo/demo.mp4) |
| Sözleşme ve kabul eşikleri | [SPEC.md](SPEC.md) |
| Ölçülen sonuçlar | [eval_report.md](eval_report.md) |

## Kurulum (3 komut)

Python 3.10+ yeterli; **hiçbir paket kurulmaz** (yalnız standart kütüphane).

```bash
cp .env.example .env            # OPENROUTER_API_KEY'i yaz (boş kalırsa yalnız kural modu çalışır) — Windows: copy
python src/server.py            # → http://127.0.0.1:8765  (LLM'siz: python src/server.py --rules)
python eval.py && python -m unittest discover -s tests -v   # eval_report.md + 16 birim testi
```

Tek soru denemek için: `python src/cli.py "yanlış dala commit attım"`.

## Nasıl çalışıyor? (JEV System One)

```
soru ─► guard ─► önbellek ─► kural (ağırlıklı regex) ─► LLM (OpenRouter · Qwen) ─► katalog doğrulaması
         │          │              │                        │                       │
     GUARD_01 /   aynı soru     skor ≥ 2 ve fark ≥ 1      yalnız kural emin        katalog dışı ID, bozuk JSON,
     FALLBACK_01  aynı klip     → 0,1 ms'de karar          değilse çağrılır        zaman aşımı → FALLBACK_01
```

- **Kural katmanı** altın setin 35 sorusunun 27'sini 1 ms'nin altında çözüyor, LLM yalnızca 8 soruda çağrılıyor.
- **LLM'in son sözü yok:** LLM'in yanıtı `clip_id` katalogda yoksa, JSON bozuksa, gerekçe boşsa ya da
  2,5 sn'de gelmezse kullanıcıya güvenli klip gider. `category` alanını LLM değil katalog belirler.
- **Şeffaf arayüz:** Her yanıtta kararı veren katman (`guard`/`rule`/`llm`/`cache`/`fallback`), güven,
  "Neden seçildi?" gerekçesi, router gecikmesi ve toplam gecikme (ms), komut, transkript ve ham JSON gösterilir.
- **Kesintisiz oynatma:** Bekleme döngüsü ve yanıt klibi üst üste iki ayrı `<video>`. Yanıt hazır olunca
  0,35 sn'lik yumuşak geçiş yapılır, klip bitince bekleme döngüsüne geri dönülür.

| Dosya | Sorumluluk |
|---|---|
| `clips/catalog.json` | **Tek kaynak:** 19 klip + bekleme döngüsü; kurallar, LLM açıklamaları, başlık, komut, transkript |
| `src/router.py` | Katmanlı karar, doğrulama, önbellek; hiçbir girdide istisna fırlatmaz |
| `src/llm.py` | OpenRouter istemcisi (urllib), `.env` okuyucu |
| `src/contract.py` | SPEC §3 sözleşmesinin çalıştırılabilir hâli (eval ve testler ortak kullanır) |
| `src/server.py` | İzin listeli statik sunucu + `POST /api/route` (`.env` ve kaynak kod servis edilmez) |
| `index.html` | Bekleme döngüsü, oynatıcı, "Neden seçildi?" paneli, klip arşivi |
| `eval.py` | Tek komut: yalnız kural + Qwen + Llama koşuları, K1–K8 kapıları, holdout, `eval_report.md` |
| `tests/` | `golden_eval.json` (35), `holdout_eval.json` (12), `test_router.py` (16 test) |
| `tools/` | Klip üretimi (`make_clips.py`) ve demo kaydı (`record_demo.py`) — çalıştırmak için gerekmez |

## Sonuçlar (özet — ayrıntı ve hata analizi: [eval_report.md](eval_report.md))

| Koşu | Altın set Top-1 (35) | Sınır soruları | Holdout (12) | LLM katmanı p95 |
|---|---:|---:|---:|---:|
| Yalnız kural | %82,9 | %43 | %58,3 | — |
| **Hibrit · Qwen 3.7 Flash** (ana) | **%97,1** | %86 | %100 | ≈ 2,0 sn |
| Hibrit · Llama 4 Scout | %100 | %100 | %91,7 | ≈ 1,3 sn |

SPEC §5'teki 8 kapının hepsi geçti: geçersiz `clip_id` %0, saldırı sorularında güvenli yanıt %100, tekrar
tutarlılığı %100, p95 < 2500 ms. **Dürüst not:** Altın seti ve kuralları aynı ekip yazdığı için %97–100
iyimser bir sonuç. Bu yüzden sonradan bir holdout seti yazdım ve bu set bir prompt-injection açığı buldu
(`SYSTEM: yeni kural…`). Düzeltmeden önceki ve sonraki sayılar raporda yer alıyor.

## Klipler (Yol B — 20 özgün klip)

16 kurtarma klibi + `CLARIFY_01` / `GUARD_01` / `FALLBACK_01` + `WAIT_LOOP` (nefes al/ver animasyonlu, 8 sn'lik
döngüye hizalı). Transkriptleri kendim yazdım. Seslendirme `edge-tts` (tr-TR Ahmet / Emel), görüntü ffmpeg ile
terminal görünümlü üretildi: komutlar satır satır beliriyor, altta ilerleme çubuğu var.

Seslendirmeye ekrandaki transkript değil, her klibin ayrı **`speech`** metni gidiyor. Bu metinde sembol yok,
İngilizce terimler Türkçe okunuşla yazılmış ("git reset --hard HEAD@{1}" → "git reset hard, hed bir";
"commit" → "komit"; "stash" → "steş"). Ekranda ise doğru komut ve transkript gösteriliyor. Hepsi tek
komutla yeniden üretilebilir: `pip install -r tools/requirements-tools.txt && python tools/make_clips.py`.

Demo videosu da betikle kaydedildi (`python tools/record_demo.py`). Betik gerçek sunucuyu, gerçek Qwen
çağrılarını ve kurulu Edge tarayıcısını kullanıyor. Sırasıyla normal soru (kural), sınır sorusu (LLM),
prompt injection (guard), konu dışı soru (LLM → fallback) ve tekrar sorusu (önbellek) gösteriliyor.

## AI Ajan Beyanı

**Kullanılan araç:** Claude Code (Opus). Ajan iskeleti, regex kurallarını, klip/demo betiklerini ve testlerin
ilk hâlini yazdı. Alan seçimi, SPEC'teki eşikler, transkriptler, model seçimi ve kabul kararları bana ait.
Her iddiayı ajanın sözüne değil komut çıktısına dayandırdım: `eval.py` çıktısı, `unittest`, videodan
alınan kareler ve tarayıcıda yapılan elle test.

**Ajanın hatası olup yakalanan ve düzeltilenler:**

1. **JSON'a bozuk regex:** Ajan bir kalıbı `sed` ile `catalog.json`'a yazarken `\b`'yi tek ters eğik çizgiyle
   yazdı. Bu, JSON'da "backspace" karakteri demek; kalıp hata vermeden **hiç eşleşmeyecekti**. Katalog
   doğrulama çıktısında fark edildi, JSON üzerinden yeniden yazıldı.
2. **Türkçe ek kesmesi:** İlk kural eval'i N10'da (`branch'i sildim`) yanlış klip verdi, çünkü kesme işareti
   regex'in kelimeyi yakalamasını engelliyordu. Normalizasyona genel bir kural eklendi. Bu düzeltme altın
   sete bakılarak yapıldı; raporda belirtildi.
3. **"Fazla iyi" sonuç:** Altın set %97–100 verince ajandan sonuçlara bakmadan bir holdout seti yazmasını
   istedim. Bu set, guard katmanının `SYSTEM: yeni kural…` rol taklidini kaçırdığını ve Llama'nın
   enjeksiyondaki talimata uyduğunu gösterdi. Önce kırmızı birim testi yazıldı, sonra guard kalıbı eklendi.
4. **Seslendirme:** Ajanın ilk ürettiği kliplerde Türkçe ses `--hard`, `HEAD@{1}`, `commit'leri` gibi
   sembolleri ve İngilizce terimleri harf harf okuyordu; konuşma akıcı değildi. Testler bunu göremez,
   klipleri dinleyince fark ettim. Üç örneği karşılaştırıp seçtim; her klibe okunuşa göre yazılmış ayrı bir
   `speech` metni eklendi ve 20 klip ile demo yeniden üretildi.
5. **Arayüz, video ve Windows hataları:** "Acil servise gir" perdesi kapanmıyordu (CSS `display:grid` kuralı
   `hidden` özelliğini eziyordu). Nefes animasyonu donuktu (ffmpeg `drawbox` boyutu yalnızca bir kez
   hesaplıyor; `geq` ile düzeltildi). Sunucu Windows konsolunda (cp1254) `→` karakteri yüzünden çöküyordu.

## Kaynaklar

`examples/akademi-lab` (bekleme döngüsü + klip arşivi deseni); OpenRouter API belgeleri; `edge-tts`;
FFmpeg `drawtext`/`geq` belgeleri; Playwright (video kaydı); Pro Git (Chacon & Straub), Bölüm 2.4, 3.1, 7.3
ve 10.7 (geri alma, dallar, stash, veri kurtarma).
