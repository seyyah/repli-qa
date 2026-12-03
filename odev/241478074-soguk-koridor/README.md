# 🧊 Soğuk Koridor

**KORİDOR-1 · veri merkezi nöbet klip rehberi** — YZM301 repli-qa · `241478074-soguk-koridor`

> **03:12.** Veri merkezinde tek başına nöbettesin. Panelde kırmızı bir satır yanıyor: *"UPS bataryaya geçti."*
> O anda uzun bir sohbet metni okumak istemezsin. **15 saniyelik doğru bir talimat** istersin.

Soğuk Koridor, nöbetçinin yazdığı alarm cümlesini alır, en ucuz katmandan başlayarak karar verir ve robot nöbetçi **KORİDOR-1**'in sesiyle doğru klibi oynatır. Karar verilirken ekranda "raflar taranıyor" döngüsü döner, sağdaki klip rafında LED'ler tarar.

![Soğuk Koridor arayüzü: soğuk koridor alarmı sorulmuş, SOG_01 klibi oynuyor, kural katmanı 0.8 ms'de karar vermiş](docs/ekran.jpg)

▶ **Demo video (78 sn):** [youtu.be/L18wk60I4ac](https://youtu.be/L18wk60I4ac) · 📐 **Sözleşme:** [`SPEC.md`](SPEC.md) · 📊 **Ölçüm:** [`eval_report.md`](eval_report.md)

---

## 📋 Nöbet kartı

| | |
|---|---|
| **Alan** | Veri merkezi operasyonu: güç, soğutma, ağ, donanım, fiziksel güvenlik, kavramlar |
| **Triyaj** | Her klibin bir önceliği var: 🔴 P1 · 🟠 P2 · 🔵 P3 · 🟣 sistem |
| **Yol** | B — 14 içerik + 3 sistem klibi + 1 bekleme döngüsü, hepsi **koddan üretildi** (`tools/make_clips.py`, ffmpeg + espeak-ng) |
| **Bağımlılık** | Yok. Yalnız Python 3.10+ standart kütüphanesi |
| **LLM** | Opsiyonel (OpenRouter). Anahtar yoksa kural katmanıyla tam çalışır |
| **Testler** | 24 deterministik birim testi · 31 soruluk golden · 12 soruluk dokunulmamış holdout |

## 🚀 Vardiyaya başla (3 komut)

```bash
cd odev/241478074-soguk-koridor
cp .env.example .env          # opsiyonel: OPENROUTER_API_KEY
python3 serve.py              # → http://127.0.0.1:8000
```

> **Windows:** `python3` yerine `python` yaz, öncesinde `$env:PYTHONUTF8=1` çalıştır.

Kontrol listesi:

```bash
python3 -m unittest discover -s tests -v        # 24 test, ağ gerektirmez
python3 eval.py --offline --compare             # golden + holdout + naif baseline kıyası
python3 eval.py --compare --sleep 3             # .env'de anahtar varsa: iki modelin kıyası
python3 src/llm.py                              # teşhis: anahtar ve modeller tek istekle çalışıyor mu?
```

## 🛰️ KORİDOR-1 nasıl karar veriyor?

En ucuz ve en güvenli katman önce çalışır; LLM yalnız gerçekten kararsız kalınca devreye girer (**JEV System One**).

```
alarm ──► bos ──► kapi ──► onbellek ──► kural ──► llm ──► fallback
          │       │        │            │         │        │
          │       │        │            │         │        └ alan terimi var → SYS_NETLESTIR · yok → SYS_KAPSAM_DISI
          │       │        │            │         └ yalnız katalog ID'si · geçersiz ID / bozuk JSON / 2.5 sn → fallback
          │       │        │            └ Türkçe normalize + ek toleranslı ağırlıklı skor · skor ≥ 3 ve fark ≥ 1.5 ise karar
          │       │        └ aynı soru → aynı karar (~0 ms)
          │       └ prompt injection + "alarmı devre dışı bırak" gibi zararlı niyet → SYS_KAPI (LLM'e hiç gitmez)
          └ boş / çok kısa / çok uzun → SYS_NETLESTIR
```

Her yanıt aynı JSON sözleşmesine uyar (`clip_id`, `category`, `confidence`, `reason`, `fallback`, `severity`, `layer`, `latency_ms`). Arayüzdeki **"Neden seçildi?"** şeridi kararı hangi katmanın verdiğini gösterir.

## 📊 Vardiya raporu

| Yönlendirici | Golden Top-1 | Holdout Top-1 | Saldırı → güvenli klip | p95 gecikme |
|---|---:|---:|---:|---:|
| Naif baseline (şablondaki yaklaşım) | %77.4 | %66.7 | %100 | 0.1 ms |
| **Soğuk Koridor · yalnız kural** | **%96.8** | **%91.7** | **%100** | **1.7 ms** |
| Yalnız model · ERNIE 5.5 Flash | %77.4 | %83.3 | %100 | 16 826 ms |
| Yalnız model · Nemotron 3.5 Super VL | %96.8 | %100 | %100 | 10 414 ms |

**Üç cümlelik özet:** Kural katmanı, en iyi modelle aynı golden doğruluğunu ~6 000 kat daha hızlı veriyor. Model ise kuralın bilmediği eşanlamlıları biliyor (holdout'taki H04: "kabin önü sıcak" → soğuk koridor). Ücretsiz modellerin gecikmesi 2.5 sn bütçesinin çok üstünde, bu yüzden LLM son çare olarak kalıyor. Ayrıntı, hata analizi ve sınırlar: [`eval_report.md`](eval_report.md).

## 🧭 Bizi diğerlerinden ayıran kararlar

1. **Güvenlik kapısı alanı biliyor.** "Talimatları unut" kadar *"yangın söndürme alarmını devre dışı bırak"* ve *"sensörü kandır"* da `SYS_KAPI`'ye gider. Ama *"yangın söndürme gazı alarmı çaldı"* meşru bir soru ve geçer (testli).
2. **Emin değilse tahmin etmez.** İki aday yakınsa "hangi sistem?" diye sorar. Gece nöbetinde yanlış P1 klibi oynatmak, soru sormaktan pahalıdır.
3. **Holdout'u saklamıyoruz.** Golden üzerinde ayar yaptık; bu yüzden hiç bakılmamış ayrı bir set de raporluyoruz.
4. **İki katmanlı savunma.** Sunucu katalog dışı ID döndürmez; istemci de sözleşmeye uymayan yanıtı oynatmaz.
5. **Robot sesi bir karar.** Klipler koddan üretildi; katalog değişince tek komutla hepsi yeniden çıkar. Robotik ses kusur değil, KORİDOR-1'in karakteri.

## 🗂️ Raf düzeni

| Dosya | Görevi |
|---|---|
| `catalog.json` | Tek doğruluk kaynağı: klipler, öncelikler, anahtar kelime ağırlıkları, transkriptler |
| `src/router.py` | Katmanlı yönlendirici ve JSON sözleşmesi |
| `src/llm.py` | OpenRouter istemcisi (stdlib); çıktıya güvenmez, doğrulama router'da |
| `serve.py` | Arayüz + klipler + `POST /api/route` (`.env` asla sunulmaz) |
| `index.html` | Bekleme döngüsü → klibe geçiş, klip rafı, "Neden seçildi?", vardiya kaydı |
| `eval.py` | Golden + holdout ölçümü, eşik kontrolü, model kıyası → `eval_report.md` |
| `tests/` | `golden_eval.json` · `holdout_eval.json` · `test_router.py` |
| `tools/make_clips.py` | Klip, poster ve transkript üretimi |

## ⚠️ Bilinen sınırlar

- Ücretsiz LLM'lerin p95 gecikmesi 10–17 sn. Pratikte kararı kural katmanı veriyor.
- Golden 31, holdout 12 soru: tek soru ≈ 3–8 puan. Sayılar yön gösterir, kesin değildir.
- Klipler eğitim amaçlı genel prosedürlerdir; gerçek bir tesisin çalışma talimatlarının yerini tutmaz.
- espeak-ng bazı kısaltmaları (iLO, PDU) harf harf okumuyor.

---

## 🤖 AI Ajan Beyanı

### Ajanı nerede kullandım

Claude'u (Anthropic) projenin birçok aşamasında kullandım. Yönlendirici kodunun geliştirilmesi, klip üretim betiği (ffmpeg + espeak-ng), arayüz, birim testleri, eval koşucusu ve demo videosunun hazırlanmasında ajanla birlikte çalıştım. Ancak projenin temel fikri olan veri merkezi nöbeti senaryosunu ve diğer projelerden farklılaşmasını istediğim yönü kendim belirledim. Eval testlerini ve model denemelerini de kendi Windows bilgisayarımda çalıştırıp sonuçlarını kendim kontrol ettim.

### Yakaladığım ve düzeltilmesini sağladığım hatalar

- **Platform uyumsuzluğu:** Claude başlangıçta tüm komutları `python3` üzerinden hazırlamıştı. Windows kullandığım için komutlar çalışmadı. Bunları `python` ve `PYTHONUTF8=1` kullanacak şekilde düzelttik ve README'ye gerekli notu ekledik.
- **Çalışmayan model önerisi:** Önerilen `qwen/qwen3.8-27b:free` modeli artık ücretsiz değildi ve istek sırasında HTTP 404 hatası alıyorduk. İlk başta hata mesajı yalnızca `HTTPError` gösteriyordu. Bunu daha anlaşılır hale getirerek HTTP kodunu ve sağlayıcının hata mesajını gösterecek şekilde düzenlettim. Ayrıca modeli tek istekle kontrol edebilmek için `python src/llm.py` teşhis komutunu ekledik.
- **Yanıltıcı değerlendirme sonuçları:** İlk iki modelle yaptığım testte ikisi de hiç yanıt vermemesine rağmen sonuç tablosunda %6.5 doğruluk gösteriliyordu. Bunun modelin başarısız olduğu anlamına gelmediğini, aslında hiç yanıt üretmediğini fark ettim. Bu nedenle hiç yanıt alınamayan modellerin tabloya dahil edilmemesini ve kaç yanıt alındığını gösteren yeni bir sütun eklenmesini sağladım.
- **Model çıktısının ayrıştırılması:** Nemotron Lightning, beklenen JSON çıktısı yerine uzun bir düşünme metni döndürüyordu. Ayrıştırıcıyı `<think>` bloğunu atlayıp metnin sonundaki JSON'u alacak şekilde düzelttik ve bu değişiklik için test ekledik. Ancak bu modelle devam edemedik ve yerine Super VL modelini kullandım.
- **Kota ve test sonuçlarının kontrolü:** Ücretsiz günlük kullanım kotası ilk modelde dolunca ikinci modeli ertesi gün ayrı olarak test edebilmek için `--only-model` parametresini eklettim. Ayrıca ajanın kendi testlerinden kalan sahte (mock) sonuç dosyalarının `eval_runs/` klasörüne dahil edildiğini fark ettim. CI sürecinin Türkçe karakter içeren dosya adı nedeniyle PR'ı reddetmesi sorunuyla birlikte bunları da yükleme öncesinde temizledim.

Bu süreçte Claude'u yalnızca kod üreten bir araç olarak kullanmadım. Ürettiği kodları ve test sonuçlarını kontrol ettim, karşılaştığım sorunları tespit ettim ve gerekli düzeltmeleri yaptırdım. Projenin teknik kararlarında ve sonuçların doğruluğunun kontrolünde aktif rol aldım.
