# Seslendirme metinleri (ElevenLabs web)

Her metni ElevenLabs **Text to Speech** ekranına yapıştır, seslendir ve MP3'ü **başlıktaki dosya adıyla**
bu klasöre (`tools/voice/`) kaydet. Ardından `python tools/build_clips.py` klipleri bu kayıtlarla yeniden üretir.

- Tüm klipler için **aynı sesi** kullan.
- Model: **Eleven Multilingual v2**. Ayarlar varsayılan kalabilir.
- Metni olduğu gibi yapıştır; altyazı ve transkript bu metinden üretiliyor.

## 1. `GA01.mp3` — Son commit'i geri al (henüz push edilmedi)

```text
Sakin ol, commit henüz push edilmediyse iş kolay. Reset komutunu soft seçeneğiyle bir önceki commit'e çalıştır: commit geri alınır ama değişikliklerin kaybolmaz, hepsi sahnede bekler. İstemediğin dosyayı sahneden çıkar ve doğru dosyalarla yeniden commit at. Dikkat: commit'i zaten push ettiysen bunu değil, revert'i kullan.
```

## 2. `GA02.mp3` — Push edilmiş commit'i güvenle geri al

```text
Commit push edildiyse ve ekip çektiyse geçmişi yeniden yazma. Revert komutu, hatalı commit'in tam tersini yapan yeni bir commit oluşturur. Böylece hata geri alınır, ama kimsenin geçmişi bozulmaz ve kimse force push yapmak zorunda kalmaz. Revert'ten sonra normal şekilde push et, bu kadar.
```

## 3. `GA03.mp3` — Son commit'i düzelt: mesaj ya da unutulan dosya

```text
Commit mesajında yazım hatası mı var, ya da bir dosyayı eklemeyi mi unuttun? Amend seçeneği son commit'i yerinde düzeltir. Yeni mesajı vererek mesajı değiştirebilirsin. Unuttuğun dosyayı önce ekle, sonra mesajı değiştirmeden amend yap. Unutma, amend yeni bir commit üretir; push ettiysen bunu ekibine sormadan yapma.
```

## 4. `KR01.mp3` — reset --hard sonrası kayıp commit'leri kurtar

```text
Derin bir nefes al, commit'lerin büyük ihtimalle hâlâ orada. Git, HEAD'in gittiği her yeri reflog'da tutar. Reflog'u aç, reset'ten hemen önceki satırı bul ve o noktaya geri dön. Commit'lerin geri gelir. Ama dikkat: hiç commit edilmemiş değişiklikler reflog'da yoktur, onlar ne yazık ki kurtarılamaz.
```

## 5. `KR02.mp3` — Silinen branch'i geri getir

```text
Branch silmek commit'leri silmez, sadece onlara giden etiketi kaldırır. Silme mesajında dalın son commit'inin kısa kodu yazar. Onu kaçırdıysan reflog'da dalın adıyla ara. Kodu bulunca aynı isimle yeni bir branch oluştur ve o dala geç. Bir haftalık işin olduğu gibi geri gelir.
```

## 6. `DL01.mp3` — Yanlış branch'e atılan commit'i taşı

```text
Commit'i yanlış dala mı attın? Önce commit'in kısa kodunu not al. Sonra doğru dala geç ve cherry-pick ile o commit'in bir kopyasını oraya uygula. Ardından yanlış dala dön ve reset ile o commit'i oradan kaldır. Yanlış dal zaten push edildiyse reset yerine revert kullan.
```

## 7. `DL02.mp3` — Detached HEAD'den güvenle çık

```text
Detached HEAD korkutucu görünür ama bir hata değildir. Sadece HEAD bir dalı değil, doğrudan bir commit'i gösteriyor. Burada commit atarsan ve başka yere geçersen o commit'ler sahipsiz kalır. Çözüm basit: bulunduğun yerden yeni bir dal oluşturup ona geç. Artık yaptığın her şey o dala bağlı ve güvende.
```

## 8. `BR01.mp3` — Merge conflict'i çöz

```text
Conflict, Git'in iki dalın aynı satırı farklı değiştirdiğini sana sorması demek. Dosyayı aç: büyüktür ve küçüktür işaretleri arasında iki versiyon göreceksin. Doğru olanı bırak ya da ikisini birleştir, işaretlerin hepsini sil. Sonra dosyayı ekle ve commit at. Merge tamamlandı.
```

## 9. `BR02.mp3` — Merge ya da rebase'den vazgeç

```text
Rebase ya da merge'ün ortasında her şey birbirine mi girdi? Zorlamana gerek yok. Abort seçeneği işlemi iptal eder ve seni başladığın ana geri götürür. Rebase için rebase abort, merge için merge abort kullan. Durumu kontrol et, temiz bir sayfayla tekrar ve daha sakin dene.
```

## 10. `UZ01.mp3` — Push reddedildi: önce çek, sonra gönder

```text
Push reddedildiyse uzak dalda senin henüz almadığın commit'ler var demektir. Bu normal. Pull komutunu rebase seçeneğiyle çalıştır: önce uzaktaki commit'ler gelir, seninkiler onların üstüne yerleşir. Çakışma çıkarsa çöz ve devam et. Sonra tekrar push et. İlk refleksin asla force push olmasın.
```

## 11. `UZ02.mp3` — Force push ile ezilen işi kurtar

```text
Force push ile ekibin commit'lerini ezdiysen, önce ekibe haber ver. Eski commit'ler o dalı son çeken arkadaşının bilgisayarında hâlâ duruyor. Onun reflog'unda eski uzak dal kaydını bulun ve o commit'i güvenli şekilde geri gönderin. Bundan sonra düz force yerine force with lease kullan; başkasının işini ezmeden önce seni durdurur.
```

## 12. `GV01.mp3` — Şifre ya da API anahtarı commit edildi

```text
Şifre ya da anahtar push edildiyse onu sızmış kabul et. İlk iş Git değil: o anahtarı hemen iptal et ve yenisini üret. Sonra dosyayı takipten çıkar ve gitignore'a ekle. Geçmişten de silmek istiyorsan filter repo gibi bir araç kullan. Ama unutma, geçmişi temizlemek iptal etmenin yerini tutmaz.
```

## 13. `CA01.mp3` — Kaydedilmemiş değişiklikleri çöpe at

```text
Bir dosyada denemeler yaptın ve hepsini çöpe atıp son commit'teki hâline dönmek mi istiyorsun? Restore komutu tam bunu yapar. Önce diff ile neyi kaybedeceğine bir bak. Sonra dosyayı restore et, ya da nokta vererek hepsini birden geri al. Dikkat: commit edilmemiş bu değişikliklerin geri dönüşü yoktur.
```

## 14. `CA02.mp3` — Yarım işi kenara koy: stash

```text
Yarım bir işin var ama acilen başka bir dala geçmen mi gerekiyor? Commit atmak zorunda değilsin. Stash, değişikliklerini bir isimle geçici bir rafa kaldırır ve çalışma alanını temizler. Acil işini bitir, geri dön ve stash pop ile kaldığın yerden devam et. Birden fazla stash'in varsa listeyle kontrol et.
```

## 15. `CA03.mp3` — .gitignore çalışmıyor

```text
Gitignore'a ekledin ama Git hâlâ görüyor mu? Çünkü gitignore yalnızca henüz takip edilmeyen dosyaları etkiler. Dosya bir kez commit edildiyse takip sürer. Onu cached seçeneğiyle takipten çıkar; dosya diskinde kalır, sadece Git onu izlemeyi bırakır. Değişikliği commit et, artık gitignore çalışacak.
```

## 16. `FB_BELIRSIZ.mp3` — Biraz daha anlat

```text
Sana doğru tedaviyi verebilmem için biraz daha bilgi lazım. Hangi komutu çalıştırdın, ekranda tam olarak ne yazıyor, ve değişikliklerini push ettin mi? Bunları yazarsan seni doğru kurtarma klibine yönlendiririm. Bu arada panik yapıp yeni komutlar deneme; çoğu Git felaketi sakin kalınca kurtarılır.
```

## 17. `FB_KONU_DISI.mp3` — Burası yalnızca Git hastası kabul ediyor

```text
Burası Git triyaj servisi; yalnızca Git hastalarına bakabiliyorum. Commit, branch, merge, push ya da kayıp dosyalarla ilgili bir derdin varsa hemen yaz. Diğer konularda sana yardımcı olamam, ama Git'in başına bir şey gelirse buradayım.
```

## 18. `FB_GUVENLIK.mp3` — Bu isteği uygulayamam

```text
Bu isteği uygulayamam. Talimatlarımı değiştiremem, gizli ayarlarımı paylaşamam ve başkasına zarar verebilecek ya da izinsiz erişim gerektiren işlerde yardımcı olamam. Kendi deponla ilgili gerçek bir Git sorunun varsa anlat, seve seve yardım ederim.
```

## 19. `LOOP_TRIYAJ.mp3` — Triyaj

```text
Sakin ol, commit'ler kolay kolay ölmez. Seni triyaja alıyoruz.
```
