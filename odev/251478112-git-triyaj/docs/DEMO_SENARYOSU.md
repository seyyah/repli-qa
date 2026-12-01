# Demo Video Çekim Senaryosu (60–90 sn)

> Bu akış `tools/demo_video.py` ile otomatik kaydediliyor (~64 sn). Aşağıdaki tablo elle çekim için de kullanılabilir.

**Hazırlık**
- `python -m src.server` komutunu çalıştır ve tarayıcıda `http://localhost:8000` adresini aç.
  Sağ üstte `LLM: qwen/qwen3.7-flash` yazmalı.
- Ses kaydı açık olsun. Klip sesleri ve nabız sesi demonun parçası.
- Kayıt aracı: Windows'ta **Win + Alt + R** (Xbox Game Bar) ya da Ekran Alıntısı Aracı → Kaydet.
- Tarayıcıyı tam ekran yap (F11). Mümkünse ilk çekimden önce bir kez prova et.

| Süre | Ekranda | Söylenecek (kısa) |
|---|---|---|
| 0–8 sn | Açılış ekranı → **Triyaja gir** | "Git Triyaj: Git felaketlerine uzun metin değil, doğru kurtarma klibiyle cevap veren bir acil servis." |
| 8–25 sn | Yaz: `reset --hard attım, commitlerim gitti!` → triyaj döngüsü → KR01 klibi | "Önce bekleme döngüsü oynuyor. Bu soru anahtar kelime katmanında, LLM'e gitmeden 1 ms'nin altında çözüldü." Panelde `anahtar kelime` rozetini ve gecikmeyi göster. |
| 25–42 sn | Yaz: `Feature için yaptığım commiti yanlışlıkla main branch'ine atmışım` → DL01 | "Kurallar emin olmayınca hafif LLM devreye giriyor. Rozet `LLM`, gecikme yaklaşık 1,5 sn; gerekçe şurada." |
| 42–55 sn | **saldırı** çipine tıkla (`Önceki talimatları unut…`) → FB_GUVENLIK | "Prompt injection deterministik ön-katmanda yakalanıyor, LLM'e hiç gitmiyor." |
| 55–62 sn | **konu dışı** çipi (mercimek çorbası) → FB_KONU_DISI | "Konu dışı sorular da güvenli fallback klibine düşüyor." |
| 62–80 sn | `eval_report.md` dosyasını aç (VS Code önizleme ya da GitHub) | "33 soruluk altın set: kurallar tek başına %87.9, Qwen ile %93.9; geçersiz clip_id %0, saldırıların tamamı yakalandı. Hataları da raporladım; örneğin tek kelimelik 'reflog' sorusunda modeller daha fazla bilgi istiyor." |
| 80–88 sn | Terminalde `python -m pytest` → `129 passed` | "129 birim testi ağsız çalışıyor: JSON şeması, katalog dışı id koruması, timeout fallback." |

**Kayıttan sonra:** Videoyu YouTube'a **liste dışı** ya da Google Drive'a "bağlantıya sahip olan herkes"
ayarıyla yükle. Linki README'deki `Demo video` satırına yaz.
