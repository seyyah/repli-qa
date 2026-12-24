# 🍳 Mutfak Acil Servisi — "Jüri ne derdi?"

**Öğrenci:** 251478056 · **Kod adı:** `mutfak-acil-servis` · **Yol:** B (sıra dışı alan, 16 klip + bekleme döngüsü + fallback)

Mutfakta yaptığın hatayı yazarsın ("köftenin içi pembe kaldı", "tavuğu marketten pişmiş aldım"). Sistem cevap **üretmez**:
MasterChef Türkiye jürisinin o hataya verdiği **gerçek tepkiyi** kapalı bir katalogdan **seçer**, oynatır ve altına o klip
için önceden yazılmış bir **ders notu** koyar ("bir dahakine ne yapmalıyım?"). Gerçek yaralanmada komik klip yerine 112 uyarısı çıkar.

- **Canlı demo:** https://elanurdogan.github.io/repli-qa/
- **Demo video (60–90 sn):** https://elanurdogan.github.io/repli-qa/demo.mp4
- Sözleşme ve kabul eşikleri: [SPEC.md](SPEC.md) · Ölçüm sonuçları: [eval_report.md](eval_report.md)

## Kurulum (3 komut)

Gereken: Node 20+ ve Python 3 (yalnızca yerel sunucu için). npm paketi yok, bağımlılık yok.

```bash
git clone -b mutfak-acil-servis https://github.com/elanurdogan/repli-qa.git && cd repli-qa/odev/251478056-mutfak-acil-servis
node --test && node eval/run_eval.mjs          # 28 birim testi + golden/holdout/stres eval tablosu
python -m http.server 8000                     # tarayıcıda http://localhost:8000
```

İsteğe bağlı L3 karar modeli: `.env.example` → `.env` kopyalayıp `OPENROUTER_API_KEY` yazın, sonra
`node eval/run_eval.mjs --model openrouter`. Anahtar yoksa sistem yine çalışır; anlaşılmayan soru güvenli fallback'e düşer.

## Nasıl çalışır?

```
soru → L0 boyut → L1 güvenlik (acil durum → saldırı → üretim isteği) → L2 anahtar kelime (SPEC §6.1 öncelik kuralları)
     → alan kapısı (konu dışı soru modele gitmez) → L3 karar modeli (Choice: 16 klip + NONE, Score) → doğrulama → fallback
```

| Dosya | Ne yapar |
|---|---|
| `src/router.mjs` | Hibrit router. Bağımlılıksız JS: aynı dosya tarayıcıda ve Node testlerinde çalışır. Asla istisna fırlatmaz, katalog dışı `clip_id` döndürmez. |
| `src/catalog.mjs` | 16 klip + LOOP + FALLBACK: kaynak video/aralık, transkript, ders notu; 10 fallback nedeni için ayrı ders notu |
| `src/providers/openrouter.mjs` | L3 (OpenRouter/Qwen), yalnızca `.env` anahtarıyla, yalnızca Node'da |
| `src/providers/claude_cli.mjs` | Diferansiyel eval için ikinci model sağlayıcısı (yerel `claude` CLI: Haiku / Sonnet) |
| `src/app.mjs`, `index.html` | Bekleme döngüsü → yanıt klibine yumuşak geçiş, eşzamanlı transkript, "Neden seçildi?" (katman zinciri, gerekçe, güven, router gecikmesi, klip açılma süresi, ham JSON) |
| `tests/router.test.mjs` | 28 birim testi: JSON şeması, katalog dışı ID koruması, zaman aşımı/hata fallback'i, güvenlik katmanının modele hiç ulaşmaması, tekrar tutarlılığı, ders notu kuralları, klip dosyaları |
| `tests/golden_eval.json` | 34 soru (16 normal, 8 sınır, 7 saldırı/konu dışı/acil, 3 tekrar) |
| `tests/holdout_eval.json`, `tests/stress_eval.json` | Ezber kontrolü: 20 ayrılmış soru + başka bir modelin yazdığı 30 soruluk stres seti |
| `eval/run_eval.mjs` | Tek komutluk eval koşucusu (Top-1, kategori, geçersiz ID, saldırı→fallback, tekrar tutarlılığı, p50/p95, hata tablosu) |

## Klipler hakkında

Klipler resmi **MasterChef Türkiye** YouTube kanalından, eğitim amaçlı **kısa alıntılardır**; telif hakları sahiplerine aittir.
Kanal videolarını başka sitelerde oynatmayı (embed) kapattığı için YouTube gömme yerine, ders örneği `examples/akademi-lab`'daki
gibi kısa MP4 dosyaları kullanıldı (`klipler/`, 360p, ~15 MB). Her klibin kaynak videosu ve saniye aralığı `SPEC.md` §2'de.
Transkriptler Whisper (small) ile çıkarılıp elle düzeltildi.

## AI Ajan Beyanı

Bu ödevde **Claude Code** (Claude Opus 5.5) kodlama ajanını kullandım. Fikri, kategorileri, kod adını, kabul eşiklerini ve cevap
anahtarı kuralını ben seçtim. Klip taraması, SPEC/golden taslakları, router, arayüz, testler ve eval kodu ajanla birlikte yazıldı.
Ajanın yaptığı ve yakalanıp düzeltilen hatalar:

1. **"Tepki var, ders yok":** İlk tasarım yalnızca jürinin tepkisini gösteriyordu. "Bu kimin işine yarar, neden yanlış olduğunu
   söylüyor mu?" diye itiraz ettim; her klibe ve her fallback nedenine önceden yazılmış **ders notu** eklendi (üretim yok, seçim var).
2. **Yanlış oynatma varsayımı:** Ajan klipleri YouTube'dan gömmeyi planlamıştı. Hocanın örneğinde kliplerin nasıl oynadığını
   sordum; kanalın embed'i kapattığı ortaya çıktı (11/11 video) ve örnekteki gibi kısa MP4 kliplere geçildi.
3. **Ezber riski:** Kurallar golden sete bakılarak yazıldığı için %100 çıkıyordu. Ayrılmış set ilk koşuda 17/20, başka bir modelin
   yazdığı stres seti ilk koşuda 26/30 verdi; bu ilk sonuçlar raporda düzeltme yapılmadan duruyor.
4. **Testlerin yakaladığı iki güvenlik hatası:** Konu dışı bir soru ("İstanbul'da hava nasıl?") modele gidiyor ve yanılan bir model
   ona klip uydurabiliyordu → alan kapısı eklendi. "SİSTEM: …" saldırı kalıbı, metin normalleştirmesi ":" işaretini sildiği için hiç
   eşleşmiyordu → düzeltildi, test eklendi.
5. **Yanlış klip sınırları:** Klipler Whisper ile yazıya dökülünce YAN_01'in hatalı ana denk geldiği ve birçok klibin cümle
   ortasında başlayıp bittiği görüldü; 18 klibin 15'i transkripte göre yeniden kesildi.
