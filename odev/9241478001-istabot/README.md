# İstaBot × Akademi-Lab (`9241478001-istabot`)

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **Yol:** Yol A (`examples/akademi-lab/` klip arşivini koruyarak yan panelde yapılandırılmış eğitsel geri bildirim ve test önerisi sunan hibrit İstaBot)

## Kurulum ve Çalıştırma (3 Komut)

```bash
cp .env.example .env
python eval.py
python -m src.server
```

Tarayıcıda açın: `http://127.0.0.1:8765/odev/9241478001-istabot/`

> **Not:** `examples/akademi-lab/` klasörü olduğu gibi korunmuştur; video ve poster dosyaları `../../examples/akademi-lab/` üzerinden yüklenir.

## Özellikler
- **JEV System One Hibrit Yönlendirici (`src/router.py`):**
  1. **Katman 0:** Boş girdi, prompt injection (`SYSTEM OVERRIDE`, talimat sıfırlama) ve kapsam dışı sorular için deterministik güvenlik filtresi + hızlı niyet kuralları.
  2. **Katman 1:** Türkçe karakter normalizasyonlu (`İ/ı/ç/ğ/ö/ş/ü`) BM25 transkript skorlayıcısı.
  3. **Katman 2 (Opsiyonel):** `.env` içinde `OPENROUTER_API_KEY` tanımlandığında hafif LLM (`qwen/qwen-2.5-7b-instruct` vb.) + katalog dışı `clip_id` ve zaman aşımı korumalı güvenli fallback.
- **Kesintisiz Bekleme Döngüsü & Şeffaf Yan Panel (`index.html`):**
  - Açılışta ve soru beklerken `soru-bekleme-dongusu.mp4` oynatılır.
  - Soru sorulduğunda yanıt klibine temiz geçiş yapılır; yan panelde **Neden seçildi?**, **gecikme (ms)**, **karar katmanı**, **önerilen istatistik/yazılım testi** ve **transkript** gösterilir.
- **Testler & Diferansiyel Eval:**
  - Birim testleri: `python -m unittest discover -s tests -v`
  - Altın set eval (28 soru): `python eval.py`
  - OpenRouter üzerinden 2 LLM kıyaslaması için: `python eval.py --with-openrouter`

## Demo Video (60–90 sn)
- **Demo Video (66 sn, H.264 MP4):** [Tarayıcıda izle](https://github.com/user-attachments/assets/bfc1d6b6-209e-4f7f-885b-586742695eeb) · [Depodaki dosya](demo/istabot_demo.mp4)
  *(Bekleme döngüsü, Normal / Sınır / Prompt Injection senaryoları, İstaBot yan paneli ve `eval.py` çıktısı. Sessiz; tarayıcı kareleri Antigravity tarafından otomatik çekilip videoya dönüştürüldü.)*

## AI Ajan Beyanı
- **Antigravity (Gemini):** Klasörün ilk sürümünü yazdı: `SPEC.md`, `src/` (yönlendirici, sunucu, katalog), `index.html`, 28 soruluk altın set, birim testleri, `eval.py` ve 66 sn'lik demo videosu. PR'ı taslak olarak açtı.
- **Claude Code:** Antigravity'nin kullanım limiti dolunca işi devraldı; kodu ve PR'ı yeniden inceledi, aşağıdaki 2–4. maddeleri buldu ve düzeltti.
- **Yakalanan ve düzeltilen hatalar:**
  1. **Ajan sessizce durmuştu (kendim fark ettim):** Antigravity, PR'ı taslaktan çıkaran `gh pr ready` adımında kısıtlı ortamının verdiği `config.yml: Access is denied` hatasıyla takıldı ve yanıt vermeyi bıraktı. PR'ın hâlâ taslakta olduğunu görüp işi Claude Code'a devrettim. CI'daki otomatik merge adımı yalnız `draft == false` iken ve yalnız push'ta çalıştığı için PR önce hazır duruma alındı, sonra yeni commit push edildi.
  2. **"nasıl" → "Ctrl+Alt+Delete":** Kural katmanı anahtar kelimeleri kelimelerin içinde de arıyordu; "nasıl" içindeki "sil" KH17'yi tetikliyor, "Bu hipotezi nasıl test ederim?" sorusu "Sil bu formatı… Ctrl+Alt+Delete" klibine gidiyordu. Altın sette bunu yakalayan soru yoktu. Eşleşme kelime başına bağlandı (ekli biçimler hâlâ yakalanıyor: "silmeli" → KH17) ve iki regresyon testi eklendi.
  3. **Video tarayıcıda açılmıyordu:** Demo videosu MPEG-4 Part 2 kodekiyle yazılmıştı; Chrome/Edge bu kodeği oynatamıyor, GitHub da dosyayı önizlemiyordu. Video H.264'e çevrildi ve tarayıcıda açılan bir link eklendi.
  4. **Beyan gerçeği yansıtmıyordu:** Antigravity'nin ilk beyanında "`İ` harfi hatası tespit edildi" yazıyordu; oturum kaydına bakınca bu düzeltmenin ilk yazılan kodda zaten bulunduğu, gerçekte bir hatanın yakalanmadığı görüldü. Beyan gerçekte olanlara göre yeniden yazıldı.
- **Ölçülen ama düzeltilmeyenler:** Q18 ve Q26 hâlâ yanlış klibe gidiyor. Hiçbir kurala takılmayan "nasıl" sorularında BM25 katmanı "bu", "ederim" gibi işlev kelimelerine takılıp alakasız klip seçebiliyor. OpenRouter anahtarı olmadığı için LLM katmanı gerçek bir modelle ölçülmedi; diferansiyel tablo iki LLM modelini değil, iki deterministik yapılandırmayı karşılaştırıyor (ayrıntı: `eval_report.md`).
