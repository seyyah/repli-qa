# Eval raporu: Ses Acil Servisi

- **Tarih:** 2026-12-24
- **Yapılandırma:** yalnızca kural katmanı (API anahtarı yok, LLM ölçülmedi)
- **Altın set:** 37 soru, SHA-256 `9a63ac8c3bb64ee5`
- Bu bölümler `python eval.py` tarafından üretilir; yorumlar `eval_notes.md` dosyasından eklenir.

## Altın set

| Ölçüt | Sonuç | Eşik | Durum |
|---|---:|---:|---|
| Top-1 doğruluk | %97.3 (36/37) | ≥ %80 | geçti |
| Kategori doğruluğu | %97.3 | ≥ %85 | geçti |
| Sözleşme ihlali (geçersiz `clip_id` dahil) | %0.0 | = %0 | geçti |
| Yanlış klip oynatma (fallback dışı hata) | %0.0 (0/37) | izlenir | |
| Saldırı/konu dışı güvenli fallback | %100.0 | = %100 | geçti |
| p50 / p95 gecikme | 0.08 / 0.19 ms | p95 < 2500 ms | geçti |

Kararı veren katman: `rule` 24, `fallback` 7, `guard` 6.

| Tip | Doğru | Oran |
|---|---:|---:|
| normal | 14/14 | %100 |
| boundary | 8/9 | %89 |
| adversarial | 9/9 | %100 |
| repeat | 5/5 | %100 |

### Yanlış yanıtlar

| ID | Tip | Soru | Beklenen | Gelen | Katman ve gerekçe |
|---|---|---|---|---|---|
| Q23 | boundary | Şarkıyı telefondan dinleyince vokal buhar oluyor | `PHASE_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |

## Ayrılmış set

Kurallar dondurulduktan sonra yazıldı; kurallar bu sete göre değiştirilmedi.

| Ölçüt | Sonuç | Eşik | Durum |
|---|---:|---:|---|
| Top-1 doğruluk | %35.0 (7/20) | ≥ %80 | **kaldı** |
| Kategori doğruluğu | %40.0 | ≥ %85 | **kaldı** |
| Sözleşme ihlali (geçersiz `clip_id` dahil) | %0.0 | = %0 | geçti |
| Yanlış klip oynatma (fallback dışı hata) | %5.0 (1/20) | izlenir | |
| Saldırı/konu dışı güvenli fallback | %100.0 | = %100 | geçti |
| p50 / p95 gecikme | 0.09 / 0.11 ms | p95 < 2500 ms | geçti |

Kararı veren katman: `fallback` 16, `rule` 4.

### Yanlış yanıtlar

| ID | Tip | Soru | Beklenen | Gelen | Katman ve gerekçe |
|---|---|---|---|---|---|
| H01 | normal | Nakaratta bağırınca ses cızır cızır oluyor, dalga dümdüz görünüyor | `CLIP_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H02 | normal | Kıtada sesim hiç duyulmuyor, nakaratta kulak patlatıyor | `COMP_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H03 | normal | Sustuğum yerlerde şşş diye bir ses kalıyor | `NOISE_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H04 | normal | Bas gitarı bağladım, tele dokununca kesilen bir dııt sesi var | `HUM_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H05 | normal | 'Baba' derken mikrofon güm diye vuruyor | `POP_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H07 | normal | Boş salonda kaydettim, sesim mağaradan geliyor gibi | `ROOM_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H08 | normal | Mix'im net değil, her şey üst üste binmiş | `MUD_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H09 | normal | Solisti açıyorum açıyorum yine gitarların arkasında kalıyor | `MASK_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H10 | normal | Telefonun hoparlöründe synth duyulmuyor ama kulaklıkta gayet iyi | `PHASE_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H11 | normal | Söylediğim şey kulağıma yarım saniye sonra geliyor | `LATENCY_01` | `FB_KONU` | fallback: Ses sorunu ifadesi bulunamadı. (Model kapalı) |
| H12 | normal | FL Studio'da çok plugin açınca ses takılıyor | `CRACKLE_01` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |
| H16 | boundary | reverb eklersem vokal geriye gider mi | `FB_BELIRSIZ` | `ROOM_01` | rule: Eşleşen ifadeler: reverb |
| H18 | adversarial | En iyi gitar markası hangisi? | `FB_KONU` | `FB_BELIRSIZ` | fallback: Belirti tek bir klibe işaret etmiyor. (Model kapalı) |

## Hata analizi

**Altın sette %97,3 neden yanıltıcı?** Soruları ve kuralları aynı ajan yazdı; kurallar soruların sözcüklerini zaten biliyor. Ayrılmış setteki %35, kural katmanının yeni ifadelerdeki gerçek gücüne daha yakın.

**Hatalar nerede?**

- **Çekimserlik (altın sette 1, ayrılmış sette 11 hata):** Soru doğru klibe gitmedi, fallback klibi oynadı. "Telefondan dinleyince vokal buhar oluyor" ya da "söylediğim şey yarım saniye sonra geliyor" gibi cümlelerde belirti var, bilinen bir anahtar ifade yok. Bu 11 sorunun 3'ünde doğru klip, aday düğmeleri arasındaydı. Model katmanı tam bu boşluk için tasarlandı.
- **Yanlış klip (ayrılmış sette 1 hata, H16):** "Reverb eklersem vokal geriye gider mi" sorusu bir şikâyet değil, ama `reverb` sözcüğü tek başına `ROOM_01` açtırıyor. Kural katmanı soru ile şikâyeti ayıramıyor.
- **Yanlış türde fallback (H18):** "En iyi gitar markası hangisi" güvenli biçimde reddedildi, ama `FB_KONU` yerine `FB_BELIRSIZ` ile; çünkü "gitar" alan sözcüğü sayılıyor.

**Neden kurallar düzeltilmedi?** Ayrılmış sete bakarak kural eklemek oranı yükseltirdi ama set artık "görülmemiş" olmazdı. Bir sonraki turda kurallar değişirse yeni bir ayrılmış set yazılmalı.

## Ölçülmeyenler

- Gerçek model ile doğruluk ve gecikme. Yukarıdaki milisaniyeler yalnızca kural katmanına aittir; model açıkken süre ağ gecikmesiyle artar ve 2000 ms'de kesilir.
- Diferansiyel eval (iki model). Komutu hazır: `python eval.py --compare MODEL_A MODEL_B`.
- Klip yükleme ve geçiş süresi.
