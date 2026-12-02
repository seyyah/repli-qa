# İstaBot × Recep Abiye Sor (`241478043-241478077-istabot`)

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **Yol:** Yol A (`examples/akademi-lab/` arşivi korunarak hibrit İstaBot yan paneli)  
> **Ekip:** Yasemin Artun (`241478043`) · Melike Aydemir (`241478077`)

Bu proje, `examples/akademi-lab/` içindeki **105 kliplik (13 kategori) "Recep Abiye Sor"** video arşivini ve `soru-bekleme-dongusu.mp4` bekleme döngüsünü koruyarak, **JEV System-1 (`xtatistix` Power Analysis)** hızında çalışan **hibrit bir İstaBot** ve yapılandırılmış eğitsel geri bildirim yan paneli sunar.

---

## Kurulum ve Çalıştırma (3 Komut)

Repo kök dizininden veya klasör içinden en fazla 3 komutla çalıştırabilirsiniz:

```bash
cp odev/241478043-241478077-istabot/.env.example odev/241478043-241478077-istabot/.env
python odev/241478043-241478077-istabot/eval.py
python odev/241478043-241478077-istabot/src/server.py
```

Ardından tarayıcıda açın: `http://127.0.0.1:8080/odev/241478043-241478077-istabot/`

### Test ve CI Doğrulaması
```bash
pytest -p no:cacheprovider -v odev/241478043-241478077-istabot/tests/test_router.py
python .github/scripts/evaluate_pr.py --dir odev/241478043-241478077-istabot
```

---

## Mimari Özeti

- `SPEC.md`: Kesin JSON sözleşmesi (`clip_id`, `category`, `confidence`, `reason`, `fallback`, `latency_ms`, `istabot`) ve geliştirme öncesi kabul eşikleri.
- `data/akademi_catalog.json`: `examples/akademi-lab/index.html` içinden çıkarılan 105 klip / 13 kategori meta verisi (`examples/` klasörüne dokunulmaz).
- `src/router.py`:
  1. **Katman 1 (Deterministik Ön-Filtre):** Boş girdi, prompt injection, küfür, konu dışı tuzaklar, Recep Abi özel konuları (`tavuk`, `turkcell`, `tarife`, `oyun`) ve istatistiksel test/güç analizi kuralları.
  2. **Katman 2 (Opsiyonel Hafif LLM + Katalog Doğrulama):** `GEMINI_API_KEY` (Google Gemini Flash) veya `OPENROUTER_API_KEY` tanımlıysa belirsiz sorularda hafif LLM'e danışır; katalog dışı `clip_id` veya timeout durumunda çökmeden güvenli fallback döndürür.
- `src/server.py` & `index.html`: Bekleme döngüsünden seçilen klibe kesintisiz geçiş, transkript, *"Neden seçildi?"*, gecikme (`ms`) ve **İstaBot Test/Güç Analizi Yan Paneli**.
- `tests/golden_eval.json` & `eval.py`: 28 soruluk (`normal`, `boundary`, `adversarial`, `repeat`) altın eval seti ve tek komutluk `eval_report.md` üreticisi.

---

## Demo Video

- **60–90 sn Demo Video Linki:** https://youtu.be/n4Nsyx1Z-bQ

---

## AI Ajan Beyanı

- **Kullanılan araçlar:** Antigravity kodlama ajanı (`SPEC.md`, `src/router.py`, `src/server.py`, `index.html`, `tests/` ve `eval.py` iskeletlerinin oluşturulmasında yardımcı olarak kullanıldı).
- **Ekip tarafından yakalanıp düzeltilen noktalar ve mühendislik kararları:**
  1. **Altın Kapsam Kuralı & Yol A Varlık Erişimi:** `examples/akademi-lab/` klasörüne dokunmadan videoları oynatabilmek için statik katalog meta verisi kendi klasörümüzdeki `data/akademi_catalog.json` dosyasına çıkarıldı; video ve poster yolları `src/server.py` üzerinden repo köküne göre (`../../examples/akademi-lab/...`) bağlandı.
  2. **Katalog Dışı `clip_id` ve Timeout Koruması:** LLM yanıtlarının katalogda olmayan bir `clip_id` üretmesi veya zaman aşımına uğraması ihtimaline karşı `build_response()` içinde sıkı `CATALOG["by_id"]` doğrulaması ve `tests/test_router.py` içinde mock LLM ile deterministik birim testleri eklendi.
  3. **Sınır Değer Hatalarının Dürüst Raporlanması:** `eval.py` koşumunda 28 sorudan `Q17` ve `Q18` sınır sorularının deterministik katmanda güvenli fallback (`BB01`) ile sonuçlandığı görüldü; yapay kural şişirmesi yapmak yerine `eval_report.md` içinde açıkça hata analizi olarak raporlandı ve Katman 2 LLM gereksinimi belgelendi.
  4. **Gizli Anahtar Hijyeni:** `.env` dosyası commit edilmedi, yalnızca boş `GEMINI_API_KEY=` ve `OPENROUTER_API_KEY=` içeren `.env.example` bırakıldı.

