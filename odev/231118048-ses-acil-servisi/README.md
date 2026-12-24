# Ses Acil Servisi

Kayıtta, mikste ya da sahnede duyduğunuz sorunu kendi cümlenizle yazın; sistem 14 kısa klipten doğru olanı oynatsın. Her klipte önce **bozuk**, sonra **düzeltilmiş** ses duyulur.

## Kurulum

Python 3.9 ya da üstü yeterli; paket kurulmaz. Bu klasörde:

```bash
cp .env.example .env      # isteğe bağlı: OpenRouter anahtarı eklenirse model katmanı açılır
python src/server.py      # http://localhost:8000
```

Testler ve ölçüm:

```bash
python -m unittest discover tests
python eval.py
```

İki modeli aynı altın sette kıyaslamak için (anahtar gerekir): `python eval.py --compare qwen/qwen3-30b-a3b-instruct-2507 google/gemini-2.5-flash-lite`

## Demo videosu

[demo/demo.mp4](demo/demo.mp4): normal soru, belirsiz soru ve saldırı denemesi (yaklaşık 75 saniye, sesli).

## Nasıl çalışır?

```
soru -> guard -> rule -> llm (yalnızca kural kararsızsa) -> fallback
```

- **guard:** boş girdi, talimat enjeksiyonu ve gizli dinleme isteği modele gitmeden durur.
- **rule:** Türkçe belirti ifadelerini puanlar. "Patlıyor" gibi genel sözcükler, yanında ses alanından bir sözcük yoksa sayılmaz; bu yüzden "telefonum patladı" klip açmaz.
- **llm:** OpenRouter üzerinden hafif model. Toplam 2 saniyelik kesin süre sınırı vardır ve çıktısı katalogla doğrulanır.
- **fallback:** sorun belirsizse en fazla üç aday düğmesi gösterilir; yanlış klip tahmin edilmez.

| Yer | İçerik |
|---|---|
| `SPEC.md` | Sözleşme ve kabul eşikleri |
| `src/router.py`, `rules.py`, `llm.py`, `server.py` | Yönlendirici, kurallar, model istemcisi, yerel sunucu |
| `web/` | Arayüz |
| `klipler/` | 14 konu klibi, 2 fallback klibi, bekleme döngüsü |
| `tests/` | Birim testleri, 37 soruluk altın set, 20 soruluk ayrılmış set |
| `tools/build_clips.py` | Klipleri sıfırdan üretir (yalnızca Windows; Pillow ve imageio-ffmpeg ister) |

Klipler bu proje için üretildi: metinler özgün, bozuk sesler gerçek sinyal işlemeyle (kırpma, 50 Hz, yankı, faz iptali), konuşma Windows'un Türkçe sesiyle oluşturuldu.

## Bilinen sınırlar

- **Model katmanı gerçek bir modelle henüz ölçülmedi.** Yalnızca sahte bir sağlayıcıyla (başarılı yanıt, zaman aşımı, 429, bozuk çıktı) test edildi.
- Yalnız kurallarla altın sette %97,3, önceden görülmemiş ifadelerde %35 doğruluk var. Ayrıntı: [eval_report.md](eval_report.md).
- `confidence`, kural katmanında puandan türetilen sezgisel bir değerdir; olasılık değildir.

## AI Ajan Beyanı

Kod, klipler, sorular ve bu belge **Claude Code** ile hazırlandı. Geliştirme sırasında ortaya çıkan ajan hataları ve nasıl yakalandıkları:

1. **Şişkin doğruluk:** Ajan altın seti de kuralları da kendisi yazdı ve %97,3 aldı. Kurallar dondurulup 20 yeni soru yazılınca oran %35'e düştü. İki sonuç da raporda duruyor.
2. **Kapatılmayan bağlantı:** Model 429 döndürdüğünde HTTP yanıtı açık kalıyordu. Birim testinin `ResourceWarning` çıktısı gösterdi; `llm.py` düzeltildi.
3. **Yanlış transkript:** Türkçe ses "de-esser" sözcüğünü okuyamadığı için ajan ekrandaki yazıyı da okunuşuyla yazmıştı. Yazım ile okunuş ayrıldı.
4. **Kaymış demo sesi:** İlk demo kaydında görüntü sesten yarım saniyeden fazla öndeydi. Kare kare kontrolde görüldü ve kayıt yenilendi.

Bu dört hatayı öğrenci değil, testler ve ajanın kendi kontrolleri yakaladı. Klipler insan kulağıyla ayrıca denetlenmedi.
