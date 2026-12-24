# 📊 İstaBot × Recep Abiye Sor

> **YZM301 · Yol A — Hibrit İstaBot**  
> **Ekip** Yasemin Artun (`241478043`) · Melike Aydemir (`241478077`)  
> **Proje klasörü** `odev/241478043-241478077-istabot/`

İstaBot’ta istatistik ve güç analizi sorularını mevcut video arşiviyle buluşturduk. Sistem, `examples/akademi-lab/` içindeki 105 kliplik ve 13 kategorilik arşivi kullanıyor. Seçilen klip oynarken yan panelde test önerisi, varsayımlar ve sonraki adım gösteriliyor.

[🎬 60–90 saniyelik demo videosu](https://youtu.be/n4Nsyx1Z-bQ)

## 🎯 Kullanım akışı

1. Kullanıcı doğal dilde bir soru yazar.
2. Bekleme döngüsü oynarken deterministik yönlendirici soruyu değerlendirir.
3. Gerekirse yapılandırılmış hafif model seçicisi kullanılır. Geçerli seçim alınamazsa katalogdaki yedek klibe dönülür.
4. Seçilen klip, transkript, gerekçe, gecikme ve İstaBot analiz kartıyla birlikte gösterilir.

```text
Soru → JEV System-1 ön katmanı → İsteğe bağlı LLM seçimi
     → Katalog seçimi → Video + İstaBot yan paneli
```

## 📐 Mimari

| Dosya | Görev |
| --- | --- |
| [SPEC.md](SPEC.md) | JSON sözleşmesi ve kabul eşikleri |
| [data/akademi_catalog.json](data/akademi_catalog.json) | Arşivden çıkarılan klip meta verisi |
| [src/router.py](src/router.py) | Yönlendirme, seçim ve yedek davranışı |
| [src/server.py](src/server.py) · [index.html](index.html) | Oynatma ve eğitsel yan panel |
| [tests/golden_eval.json](tests/golden_eval.json) · [eval.py](eval.py) | Altın set ve değerlendirme |

Yan panelde `recommended_test`, `assumptions`, `power_note` ve `next_step` alanları kullanılır. Ayrıntılı sözleşme SPEC dosyasındadır.

## 💻 Yerelde çalıştırma

Repo kökünden:

```bash
cp odev/241478043-241478077-istabot/.env.example odev/241478043-241478077-istabot/.env
python odev/241478043-241478077-istabot/eval.py
python odev/241478043-241478077-istabot/src/server.py
```

Tarayıcıda `http://127.0.0.1:8080/odev/241478043-241478077-istabot/` adresini aç. İsteğe bağlı model seçimi için `.env` içindeki ilgili Gemini veya OpenRouter değişkenini doldur.

## 🧪 Testler ve sonuçlar

[eval_report.md](eval_report.md) dosyasındaki 2 Aralık tarihli **deterministik** koşum 28 soruda şu sonuçları kaydetti.

| Metrik | Sonuç |
| --- | ---: |
| Top-1 | %92,9 (26/28) |
| Kategori doğruluğu | %92,9 (26/28) |
| Geçersiz kimlik | %0 |
| Ortalama / p95 gecikme | 0,83 / 7,62 ms |
| Fallback | %28,6 (8/28) |

Sınır sorularından Q17 ve Q18 yedek klibe düştü. Bu iki örneğin gerekçeleri raporda bulunuyor. Sonuçlar deterministik koşuma aittir.

```bash
pytest -p no:cacheprovider -v odev/241478043-241478077-istabot/tests/test_router.py
python .github/scripts/evaluate_pr.py --dir odev/241478043-241478077-istabot
```

## 🤖 AI Ajan Beyanı

- Antigravity, SPEC, yönlendirici, sunucu, arayüz ve test iskeletlerinin hazırlanmasında kullanıldı.
- Ortak arşivi değiştirmeden kullanmak için klip meta verisi proje klasörüne çıkarıldı ve medya yolları ortak arşive bağlandı.
- Katalog dışı seçim ve zaman aşımı durumları için deterministik testler eklendi.
- Eval koşumunda Q17 ve Q18’in yedek klibe düştüğü görüldü. Bu sonuçlar hata analizi olarak rapora yazıldı.
