# 🏠 İlk Evim — Ev Acil Servisi (`ilk-evim`)

İlk kez kendi evine çıkan öğrenci için klip seçen soru-cevap motoru. "Sigorta attı", "kombi basıncı düştü", "tavandan su damlıyor" gibi panik anlarında uzun metin yerine **15 saniyelik "ne yapmalıyım" klibi** açar. Gaz kokusu ve kıvılcım gibi güvenlik-kritik soruları LLM'e hiç sormadan, deterministik bir katmanda milisaniyeler içinde yakalar.

- **Demo videosu (60–90 sn):** ✍️ _LİNKİ BURAYA EKLE_
- **Sözleşme ve kabul eşikleri:** [`SPEC.md`](SPEC.md) · **Ölçüm sonuçları:** [`eval_report.md`](eval_report.md)

## Kurulum (3 komut)

Gereksinim: Python 3.10+. Hiçbir paket kurulmaz (`pip install` yok, yalnızca standart kütüphane).

```bash
cd odev/241478009-ilk-evim
cp .env.example .env          # LLM için OPENROUTER_API_KEY yaz (boş kalırsa yalnızca kural katmanı çalışır)
python3 src/server.py         # → http://localhost:8000
```

## Test ve Eval

```bash
python3 -m unittest discover -s tests -v   # 24 deterministik test, ağ/anahtar gerekmez
python3 eval/run_eval.py                   # 34 soruluk altın set → eval_report.md (kural-only + her LLM yan yana)
python3 src/router.py "kombi basinci dustu"  # tek soru, JSON çıktısı
python3 eval/list_free_models.py            # OpenRouter'da şu an ücretsiz olan modeller (liste sık değişiyor)
```

## Mimari (JEV System One)

```
soru → normalize → [güvenlik-kritik?] → [prompt injection?] → [anahtar kelime skoru emin mi?] → [hafif LLM] → [fallback]
                      LLM'e gitmez          LLM'e gitmez          0 token, ~2 ms             enum'a kilitli JSON
```

| Dosya | Sorumluluk |
|---|---|
| `src/catalog.json` | Klip kataloğu, tek doğruluk kaynağı (ID, kategori, anahtar kelimeler, transkript) |
| `src/normalize.py` | Türkçe karakter katlama, harf uzatma kırpma ("DÜŞTÜÜÜ" → "dustu") |
| `src/router.py` | Katmanlı karar motoru + LLM çıktısı doğrulama |
| `src/llm.py` | OpenRouter istemcisi (JSON şema + enum) ve testler için `MockLLM` |
| `src/server.py` | Bağımlılıksız web sunucusu, `/api/route` |
| `web/index.html` | Bekleme döngüsü → klip geçişi, transkript, "Neden seçildi?", gecikme, acil şeridi |
| `tests/` | Altın set + birim/metamorfik testler |
| `eval/run_eval.py` | Tek komutluk eval + diferansiyel tablo |
| `klipler/` | 15 klip + bekleme döngüsü (MP4) ve onları üreten `uret_klipler.py` |

**Farklı yaptıklarımız**
- **Asimetrik hata maliyeti:** Gaz/elektrik soruları kural katmanında yakalanır. Yanlış alarm kabul, kaçırma yok (`critical_recall = %100` kabul eşiği).
- **LLM'e güvenme, doğrula:** `clip_id` JSON şemasında enum'a kilitli; dönüşte yine katalogla karşılaştırılıyor, kategori her zaman katalogdan okunuyor.
- **Metamorfik test:** "kombi basinci dustu", "KOMBİ BASINCI DÜŞTÜ", "abi acil kombi basıncı düştü ne yapayım" aynı klibi almalı.
- **Kod ile üretilmiş özgün klipler:** 15 klip + bekleme döngüsü `klipler/uret_klipler.py` ile üretildi (kategoriye özel animasyonlu çizim + adım adım talimat). Videolar sessiz; arayüz transkripti tarayıcının Türkçe sesiyle okur. **En doğal ses için demo Microsoft Edge'de açılmalı.** Katalogdaki metin değişirse `python3 klipler/uret_klipler.py` ile klipler yeniden üretilir, metin ile video hiç ayrışmaz.
- **Klip yoksa da çalışır:** Video dosyası eksikse arayüz transkripti ekranda gösterir.

## AI Ajan Beyanı

Kullanılan ajan: ✍️ _(ör. Claude)_. Ajanın ürettiği kodu satır satır okuyup çalıştırdım. Yakaladığım ve düzelttiğim hatalar:

- ✍️ _KENDİN YAZ: ajanın yaptığı bir hata ve senin düzeltmen_
- ✍️ _KENDİN YAZ_
- ✍️ _KENDİN YAZ_
