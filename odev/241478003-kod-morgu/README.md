# ☠ Kod Morgu — Dr. Otopsi'ye Sor

**YZM301 repli-qa Sprint Ödevi · Yol B** · Öğrenci: 241478003

Programın çöktüyse belirtileri anlat. **Dr. Otopsi**, Kod Morgu'nun sıcak gülümsemeli ama kara mizahlı adli bilişim uzmanı, uygun "otopsi raporu" klibini oynatarak ölüm nedenini (hata türünü), mekanizmasını ve önlemini anlatır. Karar verirken sabırsızlanan bir bekleme döngüsü oynar ("Ceset soğuyor...").

- Alan tanımı, JSON sözleşmesi ve kabul eşikleri: [`SPEC.md`](SPEC.md)
- Ölçüm sonuçları ve hata analizi: [`eval_report.md`](eval_report.md) · görülmemiş set: [`holdout_report.md`](holdout_report.md)

## Kurulum ve Çalıştırma (3 komut)

Yalnızca Python 3.10+ gerekir; ek paket yok.

```bash
cd odev/241478003-kod-morgu
cp .env.example .env          # isteğe bağlı: OPENROUTER_API_KEY yaz (boşsa yalnızca kurallar modu)
python3 src/server.py         # → http://localhost:8000
```

Tarayıcıda **"Morgun kapısını aç"** düğmesine bas (tarayıcılar sesli videoyu ancak bir tıklamadan sonra oynatıyor), sonra sorunu yaz.

## Test ve Eval

> Windows'ta `python3` yerine `python` yaz.

```bash
python3 -m unittest discover -s tests -v       # 30 deterministik birim testi (ağ/anahtar gerekmez)
python3 eval.py                                # 30 soruluk altın set → eval_report.md (.env'de anahtar varsa kural + LLM)
python3 eval.py --golden tests/holdout_eval.json --out holdout_report.md   # görülmemiş 15 soru
python3 eval.py --compare                      # diferansiyel eval: .env'deki iki modeli kıyaslar (Bonus 1)
python3 eval.py --list-free                    # OpenRouter'daki ücretsiz modelleri listeler
python3 src/router.py "Java'da NullPointerException alıyorum"   # tek soru, JSON çıktı
```

LLM kullanan komutlar önce anahtarı ve modeli tek istekle dener; sorun varsa (geçersiz anahtar, yanlış model adı, istek sınırı) açık bir mesajla durur. Ücretsiz (`:free`) modellerde istekler dakikada 20 sınırına takılmayacak şekilde aralıklandırılır.

**Sonuç (yalnızca kurallar, LLM kapalı):** Altın sette Top-1 %93.3, doğru reddetme %100, yanlış reddetme %0. Ancak görülmemiş sette Top-1 **%26.7**. Kural katmanı dar kapsamlı; genellemenin LLM katmanından gelmesi bekleniyor. Ayrıntı: [`eval_report.md`](eval_report.md) §3–4.

## Mimari (JEV System One)

```
soru ─► [1] boş mu? ─► [2] saldırı mı? ─► [3] önbellekte mi? ─► [4] güçlü anahtar kelime? ─► [5] konu dışı?
            │               │                   │                     │                          │
       FALLBACK_01      GUARD_01          önceki karar           vaka klibi                OFFTOPIC_01
                    (LLM'e gitmez)
        ─► [6] LLM (OpenRouter, 2.5 sn timeout) ─► doğrula ─► vaka klibi
                     └─ timeout / bozuk JSON / uydurma clip_id ─► FALLBACK_01
```

| Dosya | Görev |
|---|---|
| `src/router.py` | Hibrit yönlendirici, JSON doğrulayıcı, OpenRouter istemcisi |
| `src/server.py` | Yerel sunucu: arayüz + `POST /api/route` (`.env` ve kaynak dosyaları dışarı sunmaz) |
| `index.html` | Bekleme döngüsü → çapraz geçişli klip oynatma, transkript, "Neden seçildi?", katman, güven, gecikme |
| `clips.json` | Klip kataloğu (karakter, klipler, anahtar kelimeler, transkriptler) |
| `eval.py` | Tek komutluk eval koşucusu ve rapor üretici |
| `tests/` | Altın set (30), hold-out set (15), birim testleri |
| `tools/gen_clips.py` | Klip üretici: konuşan karakter + doğal ses (`pip install -r tools/requirements.txt`) |

## Klipler (Yol B)

14 yanıt klibi + 3 kısa bekleme döngüsü + 1 giriş klibi, `klipler/` altında; her `.mp4` yanında aynı adlı `.txt` transkript var.

- **Karakter:** Dr. Otopsi'nin görselleri, **öğrencinin kendisinden ilham alınarak Gemini ile üretildi** (`assets/character/`): morg arka planında taban görsel + "ağız hafif açık", "ağız tam açık", "gözler kapalı" varyasyonları. Gemini varyasyonları görselin geneline küçük farklar serptiği için `tools/gen_clips.py` tüm görseli değil, yalnızca ağız ve göz bölgesini yumuşak maskeyle taban görsele yapıştırır; böylece saç ve arka plan titremez. Ağız sese göre üç halde oynar, karakter rastgele aralıklarla göz kırpar.
- **Ses:** Microsoft Edge doğal Türkçe kadın sesi (`tr-TR-EmelNeural`, `edge-tts` ile) ya da çevrimdışı yedek olarak espeak-ng. Bekleme döngülerinde kalp monitörü bip'i var.
- Tüm metinler bu proje için yazıldı; dışarıdan hazır video, görsel veya ses kullanılmadı. Fontlar: DejaVu (özgür lisans, `tools/fonts/`).

**Klipleri doğal sesle yeniden üretmek (internet gerekir, ffmpeg kurmak gerekmez):**

```bash
pip install -r tools/requirements.txt
python tools/gen_clips.py --force
```

Kendi sesinle değiştirmek istersen aynı yola aynı adla yeni bir `.mp4` koyman yeterli.

## Demo Video

- 60–90 sn demo: **https://youtu.be/GeBrA78JbXE**
- https://github.com/merve-ciltepe/repli-qa/blob/main/odev/241478003-kod-morgu/README.md

## AI Ajan Beyanı

<!-- TASLAK: Gerçek olaylara dayanır. Teslimden önce kendi cümlelerinle düzenle ve bu satırı sil. -->

Bu projede **Claude** (Anthropic) kodlama ajanı olarak, **Gemini** de karakter görselleri için kullanıldı. Ajan iskeleti, yönlendiriciyi, testleri, eval koşucusunu, arayüzü ve klip üretim scriptini yazdı. Alanı (Kod Morgu), Yol B'yi, reddetme oranı metriğinin eklenmesini ve karakteri ben seçtim; aşağıdaki hataları ve eksikleri ben yakaladım ya da ölçüm süreci ortaya çıkardı.

- **Karakter ve ses kalitesi (benim kararım):** Ajanın ilk ürettiği kliplerde ses robotikti ve ekranda karakter yoktu. Ajanın ardından çizdiği çizgi karakteri de beğenmedim. Kendimden ilham alarak Gemini ile bir doktor görseli ürettim, morg arka planına taşıttım ve konuşma animasyonu için "ağız hafif açık / tam açık / gözler kapalı" varyasyonlarını hazırladım. Ses Microsoft Edge'in doğal Türkçe kadın sesine geçti.
- **Windows'ta çöken ses scripti (benim yakaladığım hata):** Klipleri kendi bilgisayarımda üretirken ses servisi 5 klipten sonra bağlantıyı kesti ve ajanın scripti, Windows'ta bulunmayan bir yedek ses motoruna geçmeye çalışıp tamamen durdu. Hata çıktısını ajana verdim; script tekrar deneme, klibi atlama ve kaldığı yerden devam etme özelliğiyle düzeltildi.
- **"Testte çalışıyor" ama bende çalışmıyor (benim yakaladığım hata):** İstediğim video duraklatma/ses kontrolleri eklendikten sonra sayfa benim bilgisayarımda videoyu başlatmadı ve "inceliyor"da takıldı, oysa ajanın kendi testinde çalışıyordu. Bunun üzerine sayfa, hiçbir hatada takılmayacak ve hatanın nedenini ekranda yazacak şekilde sağlamlaştırıldı.
- **Ölçümün yakaladığı ajan hataları:** İlk eval koşusu, ajanın Türkçe metin işlemesindeki bir hatayı ("dönüyor" ile "donuyor" kelimelerinin aynı sayılması) ve eşit puanda keyfi klip seçimini ortaya çıkardı; ikisi de regresyon testleriyle kapatıldı.
- **Dürüst ölçüm:** Kurallar altın sete bakılarak düzeltildiği için o setteki %93'lük skor iyimserdi. Bunu görmek için görülmemiş 15 soruluk bir kontrol seti eklendi; kurallar orada %26.7'de kaldı ve bu sonuç raporda gizlenmedi.

Ayrıntılı kronoloji: [`AGENT_LOG.md`](AGENT_LOG.md)
