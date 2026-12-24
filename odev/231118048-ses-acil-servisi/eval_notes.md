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
