# Git Rescue (`git-rescue`) — `repli-qa`

> **YZM301 — Yazılım Mühendisliği Gerçekleme ve Test** · Öğrenci No: `241478076`  
> Git felaket kurtarma ve günlük Git sorunları için **JEV System One** hibrit yönlendirmeli, kesintisiz bekleme döngülü eğitici video klip asistanı.

---

## 1. Proje Tanıtımı ve Amacı
**Git Rescue**, Git kullanırken hata yapan veya komutları karıştıran geliştiricilerin doğal dilde sorduğu soruları analiz ederek en uygun kısa Türkçe eğitim klibini seçen, bekleme animasyonu eşliğinde oynatan ve seçim gerekçesini şeffaf biçimde açıklayan bir soru-cevap video asistanıdır.

## 2. Çözdüğü Problem
Geliştiriciler panik anında (ör. yanlışlıkla `git reset --hard`, Detached HEAD, merge conflict veya kayıp commit) uzun dokümanlar arasında kaybolur. Git Rescue, kullanıcının günlük Türkçe ifadesinden tek adımda doğru kurtarma klibini bulur ve veri kaybı/ekip çalışması risklerini açıkça vurgular.

## 3. Temel Özellikler
- **15 Özgün MP4 Video + Poster + Türkçe Transkript:** 13 Git eğitim klibi (`1280x720`, 16:9, koyu terminal & Git branch görselleştirmeli) + `FALLBACK_01` + `WAITING_LOOP`.
- **JEV System One Hibrit Yönlendirme:** Hızlı deterministik ön katman + belirsiz Git sorularında OpenRouter hafif LLM desteği.
- **Prompt Injection ve Güvenlik Koruması:** Zararlı talimat enjeksiyonlarını, konu dışı soruları ve boş girdileri güvenli `FALLBACK_01` klibine yönlendirir.
- **Kesintisiz Bekleme Döngüsü:** İki katmanlı `<video>` yapısıyla sorgu işlenirken `WAITING_LOOP` oynatır ve cevap videosu hazır olduğunda boş ekran göstermeden geçiş yapar.
- **Neden Seçildi? Paneli:** Seçilen klibin başlığı, kategorisi, güven yüzdesi, gecikme süresi (`ms`), fallback durumu ve Türkçe gerekçesi.
- **Golden Eval & Diferansiyel Eval:** 25 soruluk altın test seti, 13 metrikli eval koşucusu ve iki LLM modelini karşılaştıran diferansiyel eval altyapısı.

## 4. Kullanılan Teknolojiler
- **Backend & Yönlendirici:** Python 3.11+ standart kütüphanesi (`http.server`, `urllib.request`, `json`, `re`, `unittest`) — sıfır harici web/LLM framework bağımlılığı.
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (responsive developer dashboard).
- **LLM Sağlayıcısı:** OpenRouter API (`https://openrouter.ai/api/v1/chat/completions`, varsayılan Qwen modeli).
- **Medya Üretimi:** Python `Pillow` + `imageio-ffmpeg` (H.264 MP4) + `OpenCV` (MP4 doğrulama).

## 5. Sistem Mimarisi
1. **Kullanıcı Arayüzü (`web/index.html`, `style.css`, `app.js`):** Soruyu `POST /api/route` ucuna gönderir, `WAITING_LOOP` videosunu başlatır ve yanıt geldiğinde cevap videosuna geçer.
2. **HTTP Sunucusu (`src/server.py`):** `/api/health`, `/api/config`, `/api/route` uç noktalarını sunar; `Range` destekli medya akışı sağlar ve yalnızca `web/` ile `manifest.json` kayıtlı `assets/` dosyalarına izin verir.
3. **Katalog (`src/catalog.py`):** Tek veri kaynağı olan `assets/manifest.json` dosyasını yükler, çalışma dizininden bağımsız yolları çözümler ve `clip_id` doğrulaması yapar.
4. **Yönlendirici (`src/router.py`):** JEV System One hibrit karar motoru.

## 6. JEV System One Hibrit Yönlendirme Mantığı
- **Katman 1 (Deterministik Ön Katman):** Türkçe karakter/noktalama normalizasyonu yapar; boş girdi ve prompt-injection kalıplarını eler; `manifest.json` anahtar kelimeleri + Türkçe doğal dil eş anlamlılarıyla skorlama yapar. Güçlü eşleşmede LLM çağrısı yapmadan milisaniyeler içinde karar verir.
- **Katman 2 (OpenRouter / Qwen):** Yalnızca soru Git ile ilgili ancak belirsiz veya eşit skorluysa ve `OPENROUTER_API_KEY` tanımlıysa çağrılır.
- **Katman 3 (Güvenli Fallback):** Konu dışı soru, saldırı girişimi, API hatası, zaman aşımı (`ROUTER_TIMEOUT_MS`), geçersiz JSON, düşük güven skoru veya katalog dışı `clip_id` durumunda `FALLBACK_01` döner.

## 7. Video Klip Sistemi
Tüm klipler `assets/manifest.json` altında tanımlıdır:
- **13 Eğitim Klibi:** `GIT_INIT_01`, `GIT_STAGE_01`, `GIT_COMMIT_01`, `GIT_LOG_01`, `GIT_RESET_01`, `GIT_REVERT_01`, `GIT_BRANCH_01`, `GIT_MERGE_01`, `GIT_CONFLICT_01`, `GIT_REBASE_01`, `GIT_STASH_01`, `GIT_REMOTE_01`, `GIT_RECOVERY_01`.
- **2 Sistem Klibi:** `FALLBACK_01` ve `WAITING_LOOP`.

## 8. Golden Eval ve Diferansiyel Eval
- **Golden Eval (`tests/golden_eval.json`, `tests/run_eval.py`):** 25 soruluk (`12 normal`, `5 boundary`, `5 adversarial`, `3 repeat`) altın sette 13 metriği ölçer ve `eval_report.md` üretir.
- **Diferansiyel Eval (Bonus +10, `tests/run_differential_eval.py`):** `OPENROUTER_MODEL_A` ve `OPENROUTER_MODEL_B` modellerini aynı soru seti ve sözleşmeyle karşılaştırıp `differential_eval.md` üretir. Maliyet koruması nedeniyle canlı API çağrısı yalnızca `RUN_LIVE_DIFFERENTIAL_EVAL=true` ve geçerli `OPENROUTER_API_KEY` olduğunda çalışır.

## 9. Test ve Eval Sonuçları
- **Birim & Entegrasyon Testleri (`unittest`):** **53 / 53** başarılı (katalog, medya varlıkları, yönlendirici, güvenlik, mock LLM, HTTP sunucusu, eval ve diferansiyel eval testleri).
- **Golden Eval (Deterministik Mod):** Top-1 **%100.0 (25/25)**, Kategori **%100.0**, Fallback **%100.0 (6/6)**, Geçersiz `clip_id` **0**, JSON şema hatası **0**, Ortalama gecikme **0.19 ms**, p95 gecikme **0.27 ms**.
- **Yerel CI Kapısı (`evaluate_pr.py`):** **100 / 100**.

## 10. Kurulum (3 Komut)
```bash
git clone https://github.com/seyyah/repli-qa.git && cd repli-qa
cp odev/241478076-git-rescue/.env.example odev/241478076-git-rescue/.env
python odev/241478076-git-rescue/src/server.py
```

## 11. Çalıştırma, Test ve API Yapılandırması
- **Web Arayüzü:** Sunucu başlatıldığında **`http://127.0.0.1:8000`** adresinden erişilir.
- **Ortam Değişkenleri (`.env.example`):** `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_MODEL_A`, `OPENROUTER_MODEL_B`, `ROUTER_TIMEOUT_MS`, `RUN_LIVE_DIFFERENTIAL_EVAL`. *(API anahtarı olmadan sistem deterministik modda tam çalışır.)*
- **Birim & Entegrasyon Testleri:**
  ```bash
  python -m unittest discover -s odev/241478076-git-rescue/tests -p "test_*.py"
  ```
- **Golden Eval:**
  ```bash
  python odev/241478076-git-rescue/tests/run_eval.py
  ```
- **Diferansiyel Eval:**
  ```bash
  python odev/241478076-git-rescue/tests/run_differential_eval.py
  ```
- **CI Ön-Değerlendirme:**
  ```bash
  python .github/scripts/evaluate_pr.py --dir odev/241478076-git-rescue
  ```

## 12. Demo Video
- **Yerel Demo Videosu:** [Git Rescue Demo Videosu](demo/git-rescue-demo.mp4) (`1920x1080`, H.264 MP4, 85.0 sn — gerçek Chromium tarayıcı kaydı + Türkçe altyazı)
- **Dış Paylaşım Bağlantısı:** *(Yüklendikten sonra YouTube / Drive bağlantısı buraya eklenebilir)*
- **Çekim Senaryosu:** [demo_script.md](demo_script.md)

## 13. AI Ajan Beyanı
- **Kod Geliştirme:** Proje klasör iskeleti, 15 klibin FFmpeg/Pillow üretim scripti, JEV System One yönlendirici (`src/router.py`), HTTP sunucusu (`src/server.py`) ve responsive web arayüzü (`web/`) kodlama ajanı desteğiyle geliştirildi.
- **Test Oluşturma:** Katalog/medya doğrulama, mock LLM hata/timeout/injection senaryoları, canlı HTTP sunucu entegrasyonu ve diferansiyel eval doğrulaması için 53 birim/entegrasyon testi oluşturuldu.
- **Yakalanan ve Düzeltilen Hatalar:**
  1. Birim testinde kullanılan mock anahtar dizesinin `evaluate_pr.py` secret tarayıcısına takılması tespit edilip güvenli test dizesiyle değiştirildi.
  2. Global Python paketlerindeki `tests` modülüyle çakışma tespit edilip yerel `tests/` importları izole edildi.
  3. `"son commitimi sildim"` ifadesinin `GIT_COMMIT_01` yerine `GIT_RECOVERY_01` klibine gitmesi için eş anlamlı skorlaması düzeltildi; `GR02` ve `GR13` kayıtları `GIT_RECOVERY_01` ile hizalandı.
- **İnsan Kontrolü Gerektiren Adımlar:** Gerçek `OPENROUTER_API_KEY` ile canlı LLM / Diferansiyel Eval koşumu, 60–90 sn demo videosunun kaydedilip linkin `README.md`'ye eklenmesi ve Git commit/push/PR onayının verilmesi geliştirici (öğrenci) tarafından gerçekleştirilecektir.
