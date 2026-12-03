# Çevrimdışı eval

26 etiketli soru, her biri bir kez, dosya sırasında. Tekrarlı sorular dahildir.

| Ölçüt | Sonuç |
|---|---:|
| Top-1 | %96.15 (25/26) |
| Kategori doğruluğu | %96.15 (25/26) |
| Geçersiz sözleşme veya kimlik | %0.00 |
| p95 yönlendirme | 0.152 ms |

Gecikme, aynı Python sürecinde yönlendirici çağrısını kapsar. En yakın üst sıra yöntemi kullanıldı. HTTP, oynatma ve canlı model gecikmesi bu ölçümün dışındadır.

## Hata analizi

- Metronomun tıkları giderek sıklaşıyor, buna ne denir? → beklenen hizlan, seçilen yardim. Sözlükte eşleşme yok. Bir ritim terimiyle yeniden sor.

Küçük set, terim içeren sorulara ağırlık verir. Dolaylı anlatımlarda sözlük eşleşmesi azalır. Model yolu birim testinde denetimli yanıtla sınanır.
