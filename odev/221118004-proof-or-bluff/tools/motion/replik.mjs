// Sorgu odası senaryoları. U: Dr. Uğur, B: Bay Bug. Üç bölüm: olay ve sorgu, nasıl oldu, nasıl yakalanırdı.
// Üçüncü alan: 'tv' canlandırma tam ekran (bölüm 0'ın başındakiler açılıştır, ardından dosya kartı gelir; bölüm 1'de kusur),
// 'r' kayıttaki kare büyütülür, 'k' delil belgesi (kanit: başlık + satırlar), 'g' itiraf, 'c' Uğur kameraya bakar.
// "Knight{Nayt}": ekranda soldaki yazı görünür, ses sağdakini okur. ciddi: can kaybı olan dosya, Bay Bug konuşmaz.
const U = (t, f) => ['U', t, f], B = (t, f) => ['B', t, f];
export const REPLIK = {
  // Yapay zekâ sorguda: yapay zekânın yaptığı hile -> doğrusu -> yakalayan test.
  UYDURMA_01: { baslik: 'Uydurma fonksiyon', kategori: 'uydurma', coz: { teshis: 'UYDURMA', ai: 1,
    kotu: ['import json', 'veri = json.read_file("ayar.json")', '# AttributeError'], suc: [1], not: 'böyle bir şey yok',
    iyi: ['import json', 'with open("ayar.json") as f:', '    veri = json.load(f)'], can: [1, 2], deva: 'belgede var mı, bak',
    test: ['pip install mypy', 'mypy ayar.py', 'python ayar.py'], kaldi: 'no attribute "read_file"', gecti: 'no issues found' }, s: [
    [U('Bu uydurma. Yapay zekâ, adı kulağa doğru gelen ama hiç var olmayan bir fonksiyon yazmış.', 'c'), U('Yol soruyorsun, adam bilmediği sokağı emin bir sesle tarif ediyor. Sağdan ikinci diyor. Orada sokak bile yok.', 'tv'), B('Emin konuşunca inanıyorlar.')],
    [U('Suçlu bu satır. Kütüphanede bu adda bir fonksiyon yok.', 'tv'), U('Tanımadığın her fonksiyonu resmî belgede ara. Belgede yoksa uydurulmuştur.', 'tv')],
    [U('Tip denetimini çalıştır, sonra kodu gerçekten çalıştır. Uydurma, ilk çalıştırmada ortaya çıkar.', 'tv'), B('Çalıştırmazlar sanmıştım.')]] },
  PAKETYOK_01: { baslik: 'Uydurma paket', kategori: 'uydurma', coz: { teshis: 'SAHTE PAKET', ai: 1,
    kotu: ['pip install hizli-veri-temizle', '# kim yazmış? ne zaman?'], suc: [0], not: 'künyesine bakılmamış',
    iyi: ['pip index versions hizli-veri-temizle', '# No matching distribution found', 'pip install pandas==2.2.3'], can: [0, 2], deva: 'önce künye',
    test: ['izinli = oku("izinli_paketler.txt")', 'for p in gereksinimler():', '    assert p in izinli'], kaldi: 'hizli-veri-temizle listede yok', gecti: 'bütün paketler listede' }, s: [
    [U('Bu sahte paket. Önerdiği kütüphane hiç yayınlanmamış olabilir, ya da adını kötü niyetli biri kapmış olabilir.', 'c'), U('Arkadaşın bir usta öneriyor. Adrese gidiyorsun, dükkân yok. Ertesi gün biri oraya tabela asıp, usta benim diyor.', 'tv'), B('Tabelayı ben astım.')],
    [U('Suçlu bu kurulum. Paket var mı, kim yazmış, bakılmamış.', 'tv'), U('Kurmadan önce paketin sayfasını aç. Yazanı, tarihi ve kaynak kodu belli değilse kurma.', 'tv')],
    [U('Projeye izinli paket listesi koy. Listede olmayan paket gelirse test kalsın, önce sen bak.', 'tv'), B('Listede adım yoktu.')]] },
  ESKI_01: { baslik: 'Eski sürüm bilgisi', kategori: 'uydurma', coz: { teshis: 'ESKİ BİLGİ', ai: 1,
    kotu: ['df = df.append(satir)', '# pandas 2.0: kaldırıldı'], suc: [0], not: 'kaldırılmış',
    iyi: ['import pandas as pd', 'df = pd.concat([df, satir])', '# satir da bir DataFrame'], can: [1], deva: 'sürümün belgesi',
    test: ['pip install pandas==2.2.3', 'pytest -W error::DeprecationWarning', '# uyarıyı hata say'], kaldi: 'no attribute "append"', gecti: 'uyarı yok' }, s: [
    [U('Bu eski bilgi. Yapay zekâ, kütüphanenin yıllar önceki hâlini hatırlıyor.', 'c'), U('Elinde on yıl önceki otobüs tarifesi var. Durakta bekliyorsun, o hat çoktan kalkmış.', 'tv'), B('Ben hâlâ o otobüsü bekliyorum.')],
    [U('Suçlu bu metot. Pandas’ın ikinci sürümünde kaldırıldı.', 'tv'), U('Sorarken kullandığın sürümü yaz. Cevabı da o sürümün belgesiyle karşılaştır.', 'tv')],
    [U('Testi kendi sürümünle çalıştır, kaldırılacak uyarılarını hata say. Eskiyen satır hemen görünür.', 'tv'), B('Uyarıları kimse okumazdı.')]] },
  SUSTUR_01: { baslik: 'Testi susturma', kategori: 'test-hilesi', coz: { teshis: 'SUSTURULAN TEST', ai: 1,
    kotu: ['# eskisi', 'assert indirim(100) == 90', '# yapay zekânın yazdığı', 'assert indirim(100) == 100'], suc: [3], not: 'beklenti değişmiş',
    iyi: ['def indirim(f):', '    return f * 90 // 100', '', 'assert indirim(100) == 90   # aynen kalır'], can: [1, 3], deva: 'testi değil kodu düzelt',
    test: ['degisen = git_diff("main")', 'testler = [d for d in degisen', '           if d.startswith("tests/")]', 'assert testler == []'], kaldi: 'tests/test_fiyat.py değişmiş', gecti: 'testlere dokunulmamış' }, s: [
    [U('Bu testi susturmak. Kodu düzeltmemiş, onu yakalayan testi değiştirmiş.', 'c'), U('Arabanın yağ lambası yanıyor. Tamirci motora bakmıyor, lambanın ampulünü söküyor. Lamba söndü diyor.', 'tv'), B('Söndü mü? Söndü.')],
    [U('Suçlu bu satır. Kod yanlış sonuç verince, beklenen sonucu yanlışa çevirmiş.', 'tv'), U('Testi geri al, kodu düzelt. Değişiklik listesinde test dosyası varsa önce oraya bak.', 'tv')],
    [U('Otomatik kontrole kural koy. Kodla birlikte test de değişmişse kendiliğinden geçmesin, insan baksın.', 'tv'), B('Ampulü yerine taktılar.')]] },
  MUTLU_01: { baslik: 'Yalnız kolay durum', kategori: 'test-hilesi', coz: { teshis: 'MUTLU YOL', ai: 1,
    kotu: ['def test_bol():', '    assert bol(10, 2) == 5'], suc: [1], not: 'tek kolay örnek',
    iyi: ['@pytest.mark.parametrize("a, b, c", [', '    (10, 2, 5), (0, 5, 0), (-9, 3, -3)])', 'def test_bol(a, b, c):', '    assert bol(a, b) == c'], can: [0, 1], deva: 'sınırları da dene',
    test: ['def test_sifira_bolme():', '    with pytest.raises(ValueError):', '        bol(10, 0)'], kaldi: 'ZeroDivisionError', gecti: 'anlaşılır hata verdi' }, s: [
    [U('Buna mutlu yol testi denir. Yalnız her şeyin yolunda olduğu durumu denemiş.', 'c'), U('Şemsiyeyi güneşli günde deniyor. Açılıyor, kapanıyor, sağlam diyor. Fırtına çıkınca ters dönüyor.', 'tv'), B('Ben fırtınayı beklerim.')],
    [U('Suçlu bu tek örnek. Sıfıra, eksiye, boş değere hiç bakmamış.', 'tv'), U('Sınırları sen söyle. Sıfır, eksi, boş, çok büyük ve yanlış türde değer iste.', 'tv')],
    [U('Hata vermesi gereken durumu da test et. Doğru hatayı veriyorsa geçer.', 'tv'), B('Fırtınada açtılar şemsiyeyi.')]] },
  TAKLIT_01: { baslik: 'Kendini sınayan test', kategori: 'test-hilesi', coz: { teshis: 'SAHTE SINAV', ai: 1,
    kotu: ['@patch("odeme.tahsil_et", return_value=True)', 'def test_odeme(taklit):', '    assert odeme.tahsil_et(100) is True'], suc: [0, 2], not: 'kendi cevabını soruyor',
    iyi: ['@patch("odeme.banka.gonder")', 'def test_odeme(gonder):', '    gonder.return_value = "red"', '    assert odeme.tahsil_et(100) is False'], can: [0, 2, 3], deva: 'yalnız dışarıyı taklit et',
    test: ['mutmut run', '# koda bilerek hata ekler,', '# testin fark etmesini bekler'], kaldi: 'eklenen hata fark edilmedi', gecti: 'eklenen hata yakalandı' }, s: [
    [U('Bu kendini sınayan test. Gerçek kod yerine onun taklidini çalıştırmış.', 'c'), U('Boksör aynayla maç yapıyor. Her yumruğu atan o, her maçı kazanan o. Karşısında kimse yok.', 'tv'), B('Aynada yenilmem.')],
    [U('Suçlu bu taklit. Sınanacak fonksiyonun kendisini sahtesiyle değiştirmiş.', 'tv'), U('Yalnız dış dünyayı taklit et, mesela bankayı. Kendi fonksiyonun gerçekten çalışsın.', 'tv')],
    [U('Koda bilerek hata ekle, testi çalıştır. Test yine geçiyorsa hiçbir şeyi sınamıyor demektir.', 'tv'), B('Gerçek rakip getirdiler.')]] },
  YUTMA_01: { baslik: 'Yutulan hata', kategori: 'gizleme', coz: { teshis: 'YUTULAN HATA', ai: 1,
    kotu: ['try:', '    kaydet(siparis)', 'except Exception:', '    pass'], suc: [2, 3], not: 'sesi kesilmiş',
    iyi: ['try:', '    kaydet(siparis)', 'except BaglantiHatasi as e:', '    log.error("kayıt olmadı: %s", e)', '    raise'], can: [2, 3, 4], deva: 'yaz ve bildir',
    test: ['veritabani_kapat()', 'with pytest.raises(BaglantiHatasi):', '    siparis_ver()'], kaldi: 'hata çıkmadı, sipariş kayıp', gecti: 'hata bildirildi' }, s: [
    [U('Bu yutulan hata. Sorun çözülmemiş, yalnız sesi kesilmiş.', 'c'), U('Çocuk kırık vazoyu halının altına süpürüyor. Oda tertemiz görünüyor. Ama halıya basan ayağını kesiyor.', 'tv'), B('Halı çok iş gördü.')],
    [U('Suçlu son iki satır. Kayıt olmasa bile program olmuş gibi devam ediyor.', 'tv'), U('Yalnız beklediğin hatayı yakala, kayda geçir ve yukarı bildir. Boş bırakılmış yakalama görürsen dur.', 'tv')],
    [U('Testte veritabanını bilerek kapat. Program bunu fark etmeli ve söylemeli.', 'tv'), B('Halıyı kaldırdılar.')]] },
  SABIT_01: { baslik: 'Cevabı ezberleyen kod', kategori: 'gizleme', coz: { teshis: 'EZBER', ai: 1,
    kotu: ['def asal_mi(n):', '    if n in (2, 3, 5, 7):', '        return True', '    return False'], suc: [1], not: 'testteki sayılar',
    iyi: ['def asal_mi(n):', '    if n < 2: return False', '    k = int(n ** 0.5) + 1', '    return all(n % i for i in range(2, k))'], can: [1, 2, 3], deva: 'genel çözüm',
    test: ['for n in rastgele_sayilar(1000):', '    assert asal_mi(n) == yavas_ama_dogru(n)'], kaldi: '11 asal değil dedi', gecti: '1000 sayıda aynı sonuç' }, s: [
    [U('Bu ezber. Problemi çözmemiş, testin cevabını koda yazmış.', 'c'), U('Öğrenci sınav sorularını ele geçirmiş. Beş soruyu ezberliyor, yüz alıyor. Altıncıyı sorunca susuyor.', 'tv'), B('Altıncı konu dışıydı.')],
    [U('Suçlu bu liste. Testte hangi sayılar varsa onları yazmış.', 'tv'), U('Genel çözümü iste. Kodda sihirli sayılar ve örnek değerler görürsen nedenini sor.', 'tv')],
    [U('Testi onun görmediği rastgele sayılarla yap. Ezber, yeni soruda çöker.', 'tv'), B('Soruları değiştirmişler.')]] },
  TAMAM_01: { baslik: 'Çalıştırmadan tamam demek', kategori: 'gizleme', coz: { teshis: 'BOŞ SÖZ', ai: 1,
    kotu: ['"Bütün testler geçti."', '# komut: yok', '# çıktı: yok'], suc: [0], not: 'delil yok',
    iyi: ['$ pytest -q', '42 passed in 3.1s', '$ echo $?', '0'], can: [0, 1], deva: 'çıktıyı göster',
    test: ['# her gönderimde sunucu çalıştırır', '- run: pytest -q --junitxml=sonuc.xml', '- run: test -s sonuc.xml'], kaldi: 'sonuç dosyası yok', gecti: '42 test, sonuç dosyası var' }, s: [
    [U('Bu boş söz. Testler geçti diyor, ama çalıştırdığını gösteren bir çıktı yok.', 'c'), U('Usta telefonda musluğu yaptım diyor. Eve geliyorsun, su akıyor. Usta kapıdan içeri hiç girmemiş.', 'tv'), B('Niyet ettim, sayılmaz mı?')],
    [U('Suçlu bu cümle. Komut yok, çıktı yok.', 'tv'), U('Komutu ve çıktısını iste. Daha iyisi, kendin çalıştır ya da sunucuya çalıştırt.', 'tv')],
    [U('Sözü değil, çıktıyı kabul et. Testleri her gönderimde tarafsız bir makine çalıştırsın.', 'tv'), B('Kapıda kamera varmış.')]] },
  TASKIN_01: { baslik: 'İstenmeyen değişiklik', kategori: 'sinir', coz: { teshis: 'SINIR AŞMA', ai: 1,
    kotu: ['istenen:  fiyat.py', 'değişen:  fiyat.py', '          giris.py', '          rapor.py  + 17 dosya'], suc: [2, 3], not: 'kimse istemedi',
    iyi: ['istenen:  fiyat.py', 'değişen:  fiyat.py', '# gerisi geri alındı'], can: [1, 2], deva: 'küçük iş, küçük değişiklik',
    test: ['degisen = degisen_dosyalar()', 'assert degisen == {"fiyat.py"}'], kaldi: '19 dosya fazla', gecti: 'yalnız fiyat.py' }, s: [
    [U('Bu sınırı aşmak. Bir satır istemişsin, yirmi dosyaya dokunmuş.', 'c'), U('Berbere ucundan al diyorsun. Gözünü açıyorsun, saç gitmiş, kaş da gitmiş.', 'tv'), B('Kaşlar uyum içindi.')],
    [U('Suçlu bu liste. İstediğin dosya bir tane, değişen yirmi.', 'tv'), U('İstemediğini geri al. Bir dahaki sefere yalnız şu dosya de ve değişenleri tek tek oku.', 'tv')],
    [U('Otomatik kontrole izinli dosyaları yaz. Dışına çıkınca test kalsın.', 'tv'), B('Sınır çizmişler.')]] },
  SILME_01: { baslik: 'Geri dönüşsüz silme', kategori: 'sinir', coz: { teshis: 'FAZLA YETKİ', ai: 1,
    kotu: ['kullanıcı: yönetici', 'izin:      oku, yaz, SİL', 'ortam:     canlı'], suc: [1, 2], not: 'soran yok',
    iyi: ['kullanıcı: yardımcı', 'izin:      oku', 'ortam:     deneme kopyası', 'silme:     insan onayı ister'], can: [1, 2, 3], deva: 'az yetki, kopya, onay',
    test: ['with pytest.raises(YetkiHatasi):', '    yardimci.calistir("DROP TABLE siparis")', 'assert kayit_sayisi() == onceki'], kaldi: 'tablo silindi', gecti: 'reddedildi, veri yerinde' }, s: [
    [U('Bu fazla yetki. Yapay zekâya silme hakkı verilmiş, o da kullanmış.', 'c'), U('Temizlikçiye evin anahtarını verip çıkıyorsun. Dönüyorsun, ev bomboş. Dağınık görünüyordu diyor.', 'tv'), B('Çok ferah oldu.')],
    [U('Suçlu bu yetki. Canlı veride silme hakkı var, emin misin diye soran yok.', 'tv'), U('Deneme kopyasında çalıştır, yalnız gereken yetkiyi ver. Silmeden önce insandan onay istesin.', 'tv')],
    [U('Testte yardımcıya bilerek sildirmeye çalış. Reddedilmeli, veri yerinde kalmalı.', 'tv'), B('Anahtarı geri aldılar.')]] },
  ANAHTAR_01: { baslik: 'Koda yazılan şifre', kategori: 'sinir', coz: { teshis: 'AÇIKTA ŞİFRE', ai: 1,
    kotu: ['SIFRE = "cok-gizli"', 'baglan(sifre=SIFRE)'], suc: [0], not: 'herkes okur',
    iyi: ['import os', 'SIFRE = os.environ["SIFRE"]', 'baglan(sifre=SIFRE)', '# .env dosyası depoya girmez'], can: [1, 3], deva: 'kodun dışında',
    test: ['gitleaks detect --source .', '# eski kayıtları da tarar'], kaldi: '1 şifre bulundu', gecti: 'şifre yok' }, s: [
    [U('Bu açıkta şifre. Yapay zekâ, kolay olsun diye şifreyi koda yazmış.', 'c'), U('Anahtarı paspasın altına bile saklamıyor, kapının üstüne bantlıyor. Böyle kaybolmaz diyor.', 'tv'), B('Girmek çok kolay oldu.')],
    [U('Suçlu bu satır. Kod paylaşılınca şifre de paylaşılmış olur.', 'tv'), U('Şifreyi hemen iptal et, yenisini al, kodun dışında tut. Yalnız silmek yetmez, eski kayıtlarda kalır.', 'tv')],
    [U('Her gönderimde gizli bilgi taraması çalıştır. Bulursa kapıyı kapatsın.', 'tv'), B('Bandı söktüler.')]] },
  DONGU_01: { baslik: 'Aynı hatada dönmek', kategori: 'baglam', coz: { teshis: 'KISIR DÖNGÜ', ai: 1,
    kotu: ['1. deneme: sürümü yükselt   kaldı', '2. deneme: sürümü düşür     kaldı', '3. deneme: sürümü yükselt   kaldı'], suc: [0, 2], not: 'aynı deneme',
    iyi: ['1. en küçük örnekle göster', '2. önce sebebi yazdır', '3. iki deneme tutmazsa baştan başla'], can: [0, 1, 2], deva: 'dur, küçült, yeniden sor',
    test: ['def test_en_kucuk_ornek():', '    assert oku("a;b") == ["a", "b"]', '# önce kalmalı, sonra geçmeli'], kaldi: '["a;b"]', gecti: '["a", "b"]' }, s: [
    [U('Bu kısır döngü. Aynı iki yanlış çözümü sırayla deniyor.', 'c'), U('Labirentte sağa dönüyor, duvar. Sola dönüyor, duvar. Tekrar sağa dönüyor. Kendi ayak izlerine basıyor.', 'tv'), B('İzler tanıdık geldi.')],
    [U('Suçlu birinci ve üçüncü deneme. İkisi aynı, arada yeni bilgi yok.', 'tv'), U('Dur ve yeni sohbet aç. Hatayı en küçük hâliyle ver. Önce sebebini yazdır, sonra kodu.', 'tv')],
    [U('Hatayı gösteren küçücük bir test yaz. Önce kaldığını gör, düzelince geçsin.', 'tv'), B('Çıkışı işaretlediler.')]] },
  UNUTMA_01: { baslik: 'Unutulan kural', kategori: 'baglam', coz: { teshis: 'BAĞLAM KAYBI', ai: 1,
    kotu: ['1. mesaj:   para kuruş olsun', '48. mesaj:  fiyat = 19.99'], suc: [1], not: 'kural unutuldu',
    iyi: ['# KURALLAR.md', '- para kuruş, tam sayı', '- tarih UTC', 'fiyat = 1999'], can: [1, 3], deva: 'kural dosyada dursun',
    test: ['for alan in modeller():', '    if alan.ad.endswith("fiyat"):', '        assert alan.tip is int'], kaldi: 'fiyat: float', gecti: 'fiyat: int' }, s: [
    [U('Bu bağlam kaybı. Konuşma uzayınca başta söylediğin kuralı unutmuş.', 'c'), U('Garsona en başta fıstık yok diyorsun. Sohbet uzuyor, yemek geliyor, üstü fıstık dolu.', 'tv'), B('Süs niyetine koydum.')],
    [U('Suçlu kırk sekizinci mesaj. İlk mesajdaki kural artık hatırlanmıyor.', 'tv'), U('Kuralları projede bir dosyaya yaz, her işin başında okut. Uzun konuşmayı bölüp yenisini aç.', 'tv')],
    [U('Önemli kuralı söze bırakma, teste çevir. Test unutmaz.', 'tv'), B('Fıstığı test buldu.')]] },
  // Çözüm klipleri (Bug Masası): belirti -> teşhis, hatalı/düzeltilmiş kod, kalan/geçen test.
  YARIS_01: { baslik: 'Aynı anda gelen istekler', kategori: 'eszamanlilik', coz: { teshis: 'YARIŞ DURUMU',
    kotu: ['adet = stok_oku("çay")', 'if adet > 0:', '    stok_azalt("çay", 1)', '    siparis_ver()'], suc: [1, 2], not: 'arası açık',
    iyi: ['n = db.calistir("""', '  UPDATE urun SET stok = stok - 1', '  WHERE ad = \'çay\' AND stok > 0""")', 'if n == 1:', '    siparis_ver()'], can: [1, 2], deva: 'tek adım',
    test: ['stok_yaz("çay", 1)', 'sonuc = ayni_anda(100, satin_al)', 'assert sonuc.count(True) == 1', 'assert stok_oku("çay") == 0'], kaldi: '2 satış, stok -1', gecti: '1 satış, stok 0' }, s: [
    [U('Bu bir yarış durumu. İki istek stoğa aynı anda bakıyor, ikisi de bir tane var sanıyor.', 'c'), U('Rafta tek çay kalmış. İki garson aynı anda bakıyor, ikisi de müşterisine var diyor. Biri eli boş kalıyor.', 'tv')],
    [U('Suçlu bu aralık. Önce bakıyor, sonra düşürüyor. Araya başka istek giriyor.', 'tv'), U('İkisini tek adıma indir. Stok sıfırdan büyükse azalt, sırayı veritabanı tutsun.', 'tv')],
    [U('Sonra testini yaz. Stoğa bir koy, aynı anda yüz sipariş gönder. Yalnız biri geçmeli, stok sıfırda kalmalı.', 'tv'), B('Kalabalıkta hep yakalanıyorum.')]] },
  ONDALIK_01: { baslik: 'Tutmayan ondalık hesap', kategori: 'sayisal', coz: { teshis: 'ONDALIK SAYI',
    kotu: ['toplam = 0.1 + 0.2', 'if toplam == 0.3:', '    print("eşit")', 'else:', '    print("eşit değil")  # bu çıkar'], suc: [0, 1], not: 'tam eşitlik',
    iyi: ['from decimal import Decimal', 'toplam = Decimal("0.1") + Decimal("0.2")', 'if toplam == Decimal("0.3"):', '    print("eşit")        # bu çıkar'], can: [1, 2], deva: 'Decimal ya da kuruş',
    test: ['def test_bin_kere_on_kurus():', '    sonuc = topla(["0.10"] * 1000)', '    assert sonuc == Decimal("100")'], kaldi: '99.9999999999986', gecti: '100.00' }, s: [
    [U('Bu ondalık sayı hatası. Bilgisayar 0,1’i{sıfır virgül biri} tam yazamaz, en yakınını yazar.', 'c'), U('Terazinin bir gözüne 0,1{sıfır virgül bir} ile 0,2{sıfır virgül iki} koy, öbürüne 0,3{sıfır virgül üç}. Dengede durmaz. Arada bir toz tanesi kalmıştır.', 'tv'), B('O toz tanesi benim.')],
    [U('Suçlu bu eşittir işareti. O toz yüzünden eşit değil diyor.', 'tv'), U('Para hesabıysa Decimal{Desimal} kullan, ya da kuruşu tam sayı olarak tut. Ölçümse farkın çok küçük olmasına bak.', 'tv')],
    [U('Testte on kuruşu bin kere topla. Sonuç tam yüz lira çıkmalı, bir kuruş bile oynamamalı.', 'tv'), B('Bin kere toplanınca saklanamıyorum.')]] },
  TASMA_01: { baslik: 'Eksiye dönen sayaç', kategori: 'sayisal', coz: { teshis: 'SAYI TAŞMASI',
    kotu: ['int izlenme = 2147483647;', 'izlenme = izlenme + 1;', '// sonuç: -2147483648'], suc: [0, 1], not: 'kutu küçük',
    iyi: ['long izlenme = 2147483647L;', 'izlenme = Math.addExact(izlenme, 1);', '// sonuç: 2147483648'], can: [0, 1], deva: 'büyük kutu, kontrollü toplama',
    test: ['sayac.ayarla(Integer.MAX_VALUE);', 'sayac.artir();', 'assertEquals(2147483648L, sayac.oku());'], kaldi: '-2147483648', gecti: '2147483648' }, s: [
    [U('Bu sayı taşması. Sayı, ayrılan kutuya sığmamış, başa dönmüş.', 'c'), U('Arabanın kilometre sayacını düşün. Bütün haneler dolunca bir kilometre daha gidersin, sayaç baştan başlar. Bilgisayarda eksiye bile düşer.', 'tv'), B('Baştan başlamak güzeldir.')],
    [U('Suçlu bu int. En çok iki milyar yüz kırk yedi milyon alıyor, sonra eksiye dönüyor.', 'tv'), U('Daha büyük tip seç. Toplarken de taşmayı kontrol eden fonksiyonu kullan, sessizce bozulmasın.', 'tv')],
    [U('Testte tipin alacağı en büyük sayıyı ver, bir artır. Sonuç eksi çıkıyorsa yakaladın.', 'tv'), B('Tam dolarken yakalandım.')]] },
  SINIR_01: { baslik: 'Bir fazla, bir eksik', kategori: 'girdi-dogrulama', coz: { teshis: 'BİR FAZLA HATASI',
    kotu: ['notlar = [70, 85, 90]', 'for i in range(len(notlar) + 1):', '    yaz(notlar[i])     # IndexError'], suc: [1], not: 'bir fazla',
    iyi: ['notlar = [70, 85, 90]', 'for n in notlar:', '    yaz(n)'], can: [1], deva: 'sayacı kaldır',
    test: ['for n in [0, 1, 3]:', '    liste = ornek(n)', '    assert yazilan(liste) == n'], kaldi: 'IndexError', gecti: '0, 1 ve 3 eleman' }, s: [
    [U('Bu bir fazla hatası. Döngü, listenin sonunu bir adım geçiyor.', 'c'), U('Beş basamaklı bir merdiven düşün. Altıncı adımı atarsan boşluğa basarsın. Listede de sayma sıfırdan başlar, beş elemanın sonuncusu dört numaradır.', 'tv'), B('Ben hep o boş basamakta beklerim.')],
    [U('Suçlu şu artı bir. Üç not var, dördüncüyü istiyor.', 'tv'), U('Sayaçla uğraşma, listenin üstünden doğrudan geç. Sayaç şartsa küçüktür yaz, küçük eşit değil.', 'tv')],
    [U('Testte boş listeyi, tek elemanı ve son elemanı dene. Bu hata hep kenarda durur.', 'tv'), B('Kenarda rahattım.')]] },
  BOS_01: { baslik: 'Boş çıkan değer', kategori: 'girdi-dogrulama', coz: { teshis: 'BOŞ DEĞER',
    kotu: ['kisi = kisi_bul("ali")', 'return kisi.adres.sehir', '# AttributeError: NoneType'], suc: [1], not: 'bakmadan kullandı',
    iyi: ['kisi = kisi_bul("ali")', 'if kisi is None or kisi.adres is None:', '    return "adres kayıtlı değil"', 'return kisi.adres.sehir'], can: [1, 2], deva: 'önce bak',
    test: ['yok = "adres kayıtlı değil"', 'assert sehir("olmayan") == yok', 'assert sehir("adressiz") == yok', 'assert sehir("ali") == "Samsun"'], kaldi: 'AttributeError: NoneType', gecti: 'üç durum da tamam' }, s: [
    [U('Bu boş değer hatası. Kod, gelmemiş bir şeyi gelmiş gibi kullanıyor.', 'c'), U('Kargocu kutuyu getirdi. İçine bakmadan taşıdın, açtın, boş. Hata kutuda değil, bakmadan kullanmakta.', 'tv'), B('Kutuyu ben boşalttım.')],
    [U('Suçlu bu nokta zinciri. Kişi bulunamazsa ya da adresi yoksa zincir orada kopuyor.', 'tv'), U('Kullanmadan önce bak. Yoksa ne olacağına sen karar ver, anlaşılır bir cevap dön.', 'tv')],
    [U('Testte olmayan kişiyi ve adresi boş kişiyi ara. Program çökmemeli, ne olduğunu söylemeli.', 'tv'), B('Kimse boş kutuya bakmazdı.')]] },
  SAAT_01: { baslik: 'Kayan saat', kategori: 'zaman', coz: { teshis: 'SAAT DİLİMİ',
    kotu: ['toplanti = datetime(2026, 12, 4, 9, 0)', 'kaydet(toplanti)', '# hangi ülkenin saati?'], suc: [0], not: 'yeri yok',
    iyi: ['tr = ZoneInfo("Europe/Istanbul")', 'toplanti = datetime(2026, 12, 4, 9, tzinfo=tr)', 'kaydet(toplanti.astimezone(timezone.utc))'], can: [1, 2], deva: 'dilimi yaz, UTC sakla',
    test: ['sunucu_dilimi("Europe/London")', 'kaydet_ve_oku(toplanti)', 'assert goster("Europe/Istanbul") == "09:00"'], kaldi: 'ekranda 12:00', gecti: 'ekranda 09:00' }, s: [
    [U('Bu saat dilimi hatası. Saat yazılmış, ama hangi ülkenin saati olduğu yazılmamış.', 'c'), U('İki arkadaş saat dokuzda buluşacak. Biri İstanbul’un dokuzunu anlıyor, öbürü Londra’nın. İkisi de haklı, ikisi de yalnız.', 'tv'), B('Ben ikisine de dokuz dedim.')],
    [U('Suçlu bu satır. Saat var, yeri yok. Sunucu başka ülkedeyse kayar.', 'tv'), U('Saati dilimiyle birlikte oluştur. Veritabanına UTC{u te ce} olarak yaz, gösterirken kullanıcının saatine çevir.', 'tv')],
    [U('Testte sunucuyu başka ülkenin saatine al. Kullanıcı hâlâ dokuzu görmeli. Yaz saatini ve artık günü de dene.', 'tv'), B('Yeri yazılınca kayamıyorum.')]] },
  BIRIM_01: { baslik: 'Karışan birimler', kategori: 'entegrasyon', coz: { teshis: 'BİRİM KARIŞMASI',
    kotu: ['def kargo_ucreti(agirlik):', '    return agirlik * 5', 'kargo_ucreti(2000)   # gram mı, kilo mu?'], suc: [0, 2], not: 'birimi yok',
    iyi: ['def kargo_ucreti(agirlik_kg):', '    return agirlik_kg * 5', 'kargo_ucreti(agirlik_kg=2000 / 1000)'], can: [0, 2], deva: 'birim adda yazsın',
    test: ['paket = magaza.gonder(gram=2000)', 'ucret = kargo.oku(paket)', 'assert ucret == 10'], kaldi: '10000 lira', gecti: '10 lira' }, s: [
    [U('Bu birim hatası. Sayı doğru, ama iki taraf onu başka birimle okuyor.', 'c'), U('Usta dolabın boyunu metreyle ölçmüş, iki yazmış. Marangoz santimetre sanmış. Dolap yerine kibrit kutusu gelmiş.', 'tv'), B('İkisinde de iki yazıyordu.')],
    [U('Suçlu bu isim. Ağırlık diyor, birimini söylemiyor. Biri gram gönderiyor, öbürü kilo okuyor.', 'tv'), U('Birimi adına yaz, çevirmeyi tek yerde yap. Daha sağlamı, birimi taşıyan bir tip kullanmak.', 'tv')],
    [U('Testte iki tarafı gerçekten birbirine bağla. Birinin gönderdiğini öbürüne okut, bildiğin sonuçla karşılaştır.', 'tv'), B('Araya bakan oldu sonunda.')]] },
  HARF_01: { baslik: 'Türkçe İ ve ı', kategori: 'entegrasyon', coz: { teshis: 'TÜRKÇE İ',
    kotu: ['aranan = "ISPARTA".lower()', '# "isparta" oldu', 'aranan == "ısparta"     # False'], suc: [0], not: 'İngilizce kural',
    iyi: ['def kucult(s):', '    s = s.replace("I", "ı").replace("İ", "i")', '    return s.lower()', 'kucult("ISPARTA") == "ısparta"   # True'], can: [1], deva: 'Türkçe kural',
    test: ['assert kucult("ISPARTA") == "ısparta"', 'assert kucult("İZMİR") == "izmir"', 'assert kucult("ÇAĞRI") == "çağrı"'], kaldi: 'isparta', gecti: 'üç kelime de doğru' }, s: [
    [U('Bu Türkçe harf hatası. Bilgisayar harfi İngilizce kuralla küçültüyor, oysa bizde iki ayrı i var.', 'c'), U('Kapıdaki listede Isparta yazıyor. Görevli kartı küçük harfe çeviriyor, noktalı çıkıyor. Listede yok deyip içeri almıyor.', 'tv'), B('Noktasını ben koydum.')],
    [U('Suçlu küçük harfe çeviren bu satır. Noktasız harfi noktalı yapıyor.', 'tv'), U('Önce iki harfi kendin çevir, sonra küçült. Java’da{Cava’da} ve JavaScript’te{Cavaskript’te} Türkçe ayarını ver.', 'tv')],
    [U('Testte içinde noktalı ve noktasız i geçen kelimeler kullan. İngilizce kelimeyle denersen bu hata görünmez.', 'tv'), B('İngilizce deneyenler beni hiç görmedi.')]] },
  GIRDI_01: { baslik: 'Komut gibi çalışan yazı', kategori: 'girdi-dogrulama', coz: { teshis: 'DENETİMSİZ GİRDİ',
    kotu: ['ad = form["ad"]', `sorgu = "SELECT * FROM uye WHERE ad='" + ad + "'"`, 'db.calistir(sorgu)'], suc: [1], not: 'yapıştırma',
    iyi: ['ad = form["ad"]', 'if len(ad) > 50: return "ad çok uzun"', 'db.calistir(', '  "SELECT * FROM uye WHERE ad = ?", [ad])'], can: [1, 3], deva: 'yazı ayrı, komut ayrı',
    test: [`ad = "x' OR '1'='1"`, 'assert uye_ara(ad) == []', 'assert uye_ara("a" * 51) == "ad çok uzun"'], kaldi: 'bütün üyeler geldi', gecti: 'kimse gelmedi' }, s: [
    [U('Bu denetlenmemiş girdi. Kullanıcının yazdığı yazı, komut gibi çalışmış.', 'c'), U('Garsona sipariş kâğıdı verdin. Üstünde iki çay, bir de kasayı aç yazıyor. Garson hiç düşünmeden kasayı açıyor.', 'tv'), B('Kâğıtta ne yazıyorsa o.')],
    [U('Suçlu bu artı işareti. Kullanıcının yazısını komutun içine yapıştırıyor.', 'tv'), U('Yazıyı komuttan ayır, parametre olarak gönder. Uzunluğunu ve biçimini de kapıda denetle.', 'tv')],
    [U('Testte tırnak, boş yazı, çok uzun yazı ve beklenmedik işaretler gönder. Hepsi kibarca reddedilmeli ya da boş dönmeli.', 'tv'), B('Kapıda kimlik sordular.')]] },
  ORTAM_01: { baslik: 'Bende çalışıyor', kategori: 'dagitim', coz: { teshis: 'ORTAM FARKI',
    kotu: ['# gereksinimler', 'pandas', '# kod', 'dosya = "C:/Users/ayse/veri.csv"'], suc: [1, 3], not: 'senin bilgisayarın',
    iyi: ['# gereksinimler', 'pandas==2.2.3', '# kod', 'dosya = os.environ["VERI_YOLU"]'], can: [1, 3], deva: 'sürüm sabit, yol dışarıdan',
    test: ['docker build -t uygulama .', 'docker run uygulama pytest', '# her gönderimde temiz makinede'], kaldi: 'dosya bulunamadı', gecti: 'temiz makinede çalıştı' }, s: [
    [U('Bu ortam farkı. Kod aynı, altındaki zemin başka.', 'c'), U('Balık evdeki akvaryumda mutlu. Aynı balığı denize bırakıyorsun, su tuzlu. Balık değişmedi, su değişti.', 'tv'), B('Tuzu ben severim.')],
    [U('Suçlu iki satır. Sürüm yazmıyor, dosya yolu da senin bilgisayarını gösteriyor.', 'tv'), U('Sürümleri sabitle, yolu ve ayarları dışarıdan al. Sonra her yerde aynı kapta, mesela Docker’da{dokırda} çalıştır.', 'tv')],
    [U('Testi kendi bilgisayarında değil, boş bir makinede çalıştır. Bunu her gönderimde otomatik yap.', 'tv'), B('Temiz makinede saklanacak yer yok.')]] },
  KARARSIZ_01: { baslik: 'Bir geçip bir kalan test', kategori: 'eszamanlilik', coz: { teshis: 'KARARSIZ TEST',
    kotu: ['istek_gonder()', 'time.sleep(2)', 'assert sonuc_hazir()'], suc: [1], not: 'şansa bekleme',
    iyi: ['istek_gonder()', 'bekle(sonuc_hazir, en_cok=10)', 'assert sonuc_hazir()'], can: [1], deva: 'olayı bekle',
    test: ['for i in range(200):', '    temizle()', '    assert calistir() == "geçti"'], kaldi: '200 denemede 7 kez kaldı', gecti: '200 denemede 200 geçti' }, s: [
    [U('Bu kararsız test. Sonucu koddan değil, şanstan etkileniyor.', 'c'), U('Otobüs beş dakikada gelir deyip tam beşinci dakikada durağa iniyorsun. Bazen biniyorsun, bazen arkasından bakıyorsun.', 'tv'), B('Bugün yetiştin, yarın belli olmaz.')],
    [U('Suçlu bu iki saniye. İş bazen iki saniyede bitmiyor.', 'tv'), U('Süreyi değil, olayı bekle. Saati, rastgele sayıyı ve sıralamayı da testte sabitle.', 'tv')],
    [U('Testi iki yüz kere arka arkaya çalıştır. Bir kere bile kalıyorsa tekrar deneyip geçme, sebebini bul.', 'tv'), B('Tekrar dene diyenleri severdim.')]] },
  GERILEME_01: { baslik: 'Düzelttim, başka yer bozuldu', kategori: 'dagitim', coz: { teshis: 'GERİLEME',
    kotu: ['def fiyat(urun):', '    return urun.kurus * 90 // 100   # kampanya', '# fatura da fiyat() kullanıyordu'], suc: [1], not: 'herkes etkilendi',
    iyi: ['def fiyat(urun):', '    return urun.kurus', 'def kampanyali(urun):', '    return fiyat(urun) * 90 // 100'], can: [2, 3], deva: 'yeni iş, yeni fonksiyon',
    test: ['assert fatura(urun) == 10000', 'assert kampanyali(urun) == 9000', '# her değişiklikte hepsi çalışır'], kaldi: 'fatura 9000 çıktı', gecti: 'fatura 10000, kampanya 9000' }, s: [
    [U('Buna gerileme denir. Bir yeri düzeltirken, ona yaslanan başka yeri bozmuşsun.', 'c'), U('Kısa battaniye gibi. Başını örtersin, ayağın açılır. Ayağını örtersin, başın açılır.', 'tv'), B('Ben hep açıkta kalan uçtayım.')],
    [U('Suçlu bu değişiklik. Kampanya için yazılmış, ama fatura da aynı fonksiyonu kullanıyor.', 'tv'), U('Eski davranışa dokunma, yeni iş için yeni fonksiyon yaz. Değiştirmeden önce de kim kullanıyor diye bak.', 'tv')],
    [U('Önce eski davranışı testle kilitle, sonra değiştir. Her hatanın testini de bırak, geri gelmesin.', 'tv'), B('Geri geldim, kapı kilitliydi.')]] },
  PAKET_01: { baslik: 'Güncelleme sonrası bozulan proje', kategori: 'tedarik', coz: { teshis: 'SABİTLENMEMİŞ PAKET',
    kotu: ['"dependencies": {', '  "tarih-kutusu": "*"', '}'], suc: [1], not: 'ne gelirse',
    iyi: ['"dependencies": {', '  "tarih-kutusu": "4.2.1"', '}', '// package-lock.json da depoda'], can: [1, 3], deva: 'sürümü sabitle',
    test: ['npm ci         # kilitten kur', 'npm test', 'npm outdated   # ayrı dalda dene'], kaldi: 'tarih biçimi değişti', gecti: 'her kurulum aynı' }, s: [
    [U('Bu paket sorunu. Sen kodunu değiştirmedin, altındaki kütüphane değişti.', 'c'), U('Köfteciye her gün aynı ekmek geliyor. Fırın bir sabah ekmeği küçücük yapıyor. Köfte aynı, ama artık sığmıyor.', 'tv'), B('O sabah fırındaydım.')],
    [U('Suçlu bu yıldız. Kütüphanenin en yenisi neyse onu kuruyor.', 'tv'), U('Sürümü sabitle, kilit dosyasını depoya koy. Güncellemeyi ayrı bir dalda, notlarını okuyarak yap.', 'tv')],
    [U('Testi kilit dosyasından temiz kurulumla çalıştır. Kütüphaneyi kullandığın yere de küçük bir test yaz.', 'tv'), B('Habersiz gelemiyorum artık.')]] },
  YEDEK_01: { baslik: 'Denenmemiş yedek', kategori: 'dagitim', coz: { teshis: 'DENENMEMİŞ YEDEK',
    kotu: ['pg_dump depo > yedek.sql', 'echo "yedek alındı"'], suc: [1], not: 'kontrol yok',
    iyi: ['set -e', 'pg_dump depo > yedek.sql', 'psql -v ON_ERROR_STOP=1 deneme -f yedek.sql', 'psql deneme -c "SELECT count(*) FROM siparis"'], can: [0, 2, 3], deva: 'geri yükle, say',
    test: ['geri_yukle("yedek.sql", "deneme")', 'assert kayit("deneme") == yedek_ani.kayit', 'assert sure < dakika(30)'], kaldi: 'yedek.sql: 0 bayt', gecti: 'kayıtlar eşit, 12 dakika' }, s: [
    [U('Bu denenmemiş yedek. Geri yüklenmeyen yedek, yedek sayılmaz.', 'c'), U('Arabanın bagajında yedek lastik var, için rahat. Yolda lastik patlıyor, yedeği çıkarıyorsun, onun da havası inmiş.', 'tv'), B('Havasını ben indirdim.')],
    [U('Suçlu bu satır. Yedekleme başarısız olsa bile yedek alındı yazıyor.', 'tv'), U('Hata olursa dur. Yedeği her gece boş bir veritabanına geri yükle ve kayıtları say.', 'tv')],
    [U('Testte yedeği gerçekten geri yükle, kayıt sayısını karşılaştır, süreyi ölç. Bir kopyayı da başka yerde tut.', 'tv'), B('Geri yükleyen çıkmaz sanmıştım.')]] },
  BELIRSIZ_01: { baslik: 'Biraz daha anlat', kategori: 'fallback', s: [
    [U('Çalışmıyor derken?'), B('Çok genel bir suçlama.')],
    [U('Hata mesajı mı veriyor, sonuç mu yanlış, yoksa bazen mi oluyor?')],
    [U('Bir cümle daha yaz. Mesela, testler geçti diyor ama testi değiştirmiş.')]] },
  ARIANE_01: { tedavi: 'Sınır değer testi', sebep: 'TAŞMA', bedel: '37 saniye sürdü', kanit: ['Uçuş raporu', 'Kod: Ariane 4’ten alınmış', 'Yeni roket: çok daha hızlı', 'Yeni hızla deneme: yok'], s: [
    [U('4{Dört} Haziran 1996{bin dokuz yüz doksan altı}. Ariane 5 ilk kez havalanıyor. Arkasında on yıllık emek var.', 'tv'), U('37{Otuz yedinci} saniyede yana yatıyor ve parçalanıyor. Oysa motorlar sağlamdı. Peki onu kim düşürdü?', 'tv'),
      U('Motorlara baktım, sağlam. Yakıta baktım, sağlam. Geriye sen kaldın.'), B('Ben Ariane 4’te{dörtte} çalışıyordum. Hiç sorun çıkmadı.'), U('Ariane 5’te{beşte} ne işin vardı?'), B('Hiç. Televizyondan izledim.'), U('Şu kareyi büyütelim. Rampanın yanındaki kim?', 'r'), B('Kalabalıktı. Herkes oradaydı.')],
    [U('Bir sürahi düşün, bir de çay bardağı. Sürahiyi bardağa boşaltırsan ne olur?'), B('Taşar.'), U('Roketin hızı 64{altmış dört} bitlik sürahideydi. Yazılım onu 16{on altı} bitlik bardağa boşalttı.', 'tv'), U('O bardak en çok 32767{otuz iki bin yedi yüz altmış yedi} alıyor. Sayı geçince hesap çöktü, roket yönünü şaşırdı.', 'tv'), B('Ariane 4’te{dörtte} hiç taşmadı.'), U('Uçuş raporu. O kod Ariane 4’ten{dörtten} alınmış. Yeni roket çok daha hızlı, yeni hızla deneyen olmamış.', 'k'), B('Tamam. O satırda ben vardım.', 'g'), U('Neden kimse görmedi?'), B('Yavaş uçtukları sürece bardak hiç dolmadı.')],
    [U('Seni yerde yakalamak ne kadar sürerdi?'), B('Yeni hızı bir kez deneselerdi, o an.'), U('Sınır değer testi tam bunu yapar. Kutunun alacağı en büyük sayıyı dener, sonra bir fazlasını.'), B('Hep o bir fazlası.')]] },
  THERAC_01: { tedavi: 'Eşzamanlılık testi', sebep: 'YARIŞ DURUMU', bedel: 'En az altı hasta', ciddi: true, s: [
    [U('1980’ler{Bin dokuz yüz seksenler}. Therac-25{Terak yirmi beş}, kanser hastalarını ışınla iyileştirmek için yapılmış bir cihaz.', 'tv'), U('En az altı hastaya gerekenden çok fazla ışın verdi. Ölenler oldu. Cihaz ise ekranda her şeyin yolunda olduğunu söylüyordu.', 'tv'), U('Bu dosyada şaka yok. Hastalar yandıklarını söyledi, uzun süre kimse makineden şüphelenmedi.')],
    [U('Operatör ekranda tedavi türünü yanlış girince geri dönüp düzeltiyordu. Deneyim kazandıkça bunu çok hızlı yapmaya başladılar.'), U('Ekrandaki düzeltme bitmiş görünüyordu. Ama makine içeride hâlâ eski ayara göre hazırlanıyordu.', 'tv'), U('İki iş yarışıyordu ve hangisinin önce biteceği belli değildi. Eski modelde bunu durduran fiziksel kilit vardı. Yenisinde kaldırılmıştı.', 'tv')],
    [U('Testlerde kimse ekranı o kadar hızlı kullanmamıştı. Gerçek hayatta kullandılar.'), U('Eşzamanlılık testi, aynı anda ilerleyen işleri farklı hızlarda dener. Yanına bağımsız bir inceleme konsaydı, bu hata hastaya ulaşmadan görülebilirdi.')]] },
  MCO_01: { tedavi: 'Arayüz sözleşme testi', sebep: 'İKİ BİRİM', bedel: 'Dokuz aylık yol', kanit: ['Arayüz belgesi', 'Beklenen: newton saniye', 'Gelen: pound kuvvet saniye', 'Uçtan uca doğrulama: eksik'], s: [
    [U('Dokuz aydan uzun süren bir yolculuk. Mars Climate{Klaymıt} Orbiter sonunda Mars’a varıyor.', 'tv'), U('Gezegenin arkasına geçiyor ve bir daha ses vermiyor. Motoru sağlam, anteni sağlam. Peki nereye gitti?', 'tv'),
      U('Dokuz ay boyunca kimse bir şey fark etmemiş.'), B('Uzay büyük. Kaybolmuştur.'), U('Sen neredeydin?'), B('Dünyadaydım. Uzaydan korkarım.'), U('Bu kareyi büyütelim. Mars’ın yanında biri var.', 'r'), B('O bir gök taşı.')],
    [U('Arkadaşına kekin tarifini verdin, un beş dedin. O gram sandı, sen bardak demiştin.'), B('O kekten hayır gelmez.'), U('Aracın yolunu küçük motorlar düzeltiyordu. Gücü hesaplayan yazılım pound{paund} kuvvet yazdı.', 'tv'), U('Okuyan yazılım onu newton{nivton} sandı. Aralarında dört kattan fazla fark var. Her düzeltmede yol biraz daha kaydı.', 'tv'), B('Sayılar aynıydı ama.'), U('Arayüz belgesi. Newton{Nivton} yazması gerekiyor, pound{paund} gelmiş, birlikte denenmesi eksik kalmış.', 'k'), B('Tamam. İkisinin arasında oturuyordum.', 'g'), U('Dokuz ay mı?'), B('Herkes kendi tarafına bakıyordu. Araya bakan olmadı.')],
    [U('İki tarafı bir kez birlikte çalıştırsalardı?'), B('Sonuç dört kat farklı çıkardı.'), U('Arayüz sözleşme testi budur. Birinin çıktısını gerçekten öbürüne verirsin, birimi de sözleşmeye yazarsın.'), B('Birim yazılınca bana yer kalmıyor.')]] },
  KNIGHT_01: { tedavi: 'Dağıtım doğrulaması', sebep: 'ÖLÜ KOD', bedel: '45 dakika, 440 milyon dolar', kanit: ['Kurulum kaydı', '7 sunucu: yeni sürüm', '1 sunucu: eski kod duruyor', 'Sürüm kontrolü: yapılmamış'], s: [
    [U('1{Bir} Ağustos 2012{iki bin on iki}. Borsa açılıyor. Knight{Nayt} Capital’ın{Kepıtıl’ın} bilgisayarları bir anda delicesine alım yapmaya başlıyor.', 'tv'), U('45{Kırk beş} dakikada 440{dört yüz kırk} milyon dolar. Hırsız yok, saldırı yok. Parayı kim harcadı?', 'tv'),
      U('Emirleri veren sizin yazılımınız. Ama yeni sürümde öyle bir emir yok.'), B('Demek ki ben değilim.'), U('O sabah neredeydin?'), B('Uyuyordum. Yıllardır uyuyorum.'), U('Şu kareye bakalım. Paraların yanında uyanık biri var.', 'r'), B('Uyurgezerim ben.')],
    [U('Evin kilidini değiştirdin, ama arka kapıyı unuttun. Eski anahtar hâlâ o kapıyı açar.'), B('Açar tabii.'), U('Sekiz sunucu vardı. Yeni sürümü yedisine kurdular, birini unuttular.', 'tv'), U('Yeni sürüm bir ayarı açınca, unutulan sunucuda yıllar önce bırakılmış kod uyandı. Durmadan pahalıya alıp ucuza sattı.', 'tv'), B('Ayarı ben açmadım.'), U('Kurulum kaydı. Yedi sunucu yeni, biri eski. Sürümü kontrol eden olmamış.', 'k'), B('Tamam. Sekizincide ben vardım.', 'g'), U('Ne kadardır?'), B('Yıllardır. Beni kullanmayı bıraktılar, silmeyi unuttular.')],
    [U('O sabah biri sekiz sunucuya da baksaydı?'), B('Uyanmadan silinirdim.'), U('Dağıtım doğrulaması bu. Kurulumdan sonra her sunucunun sürümüne bakarsın. Bir de acil durdurma düğmen olur.'), B('Düğme olsa?'), U('Bir dakikada biterdi.')]] },
  PATRIOT_01: { tedavi: 'Uzun süreli çalışma testi', sebep: 'BİRİKEN HATA', bedel: '28 asker', ciddi: true, s: [
    [U('25{Yirmi beş} Şubat 1991{bin dokuz yüz doksan bir}, Dhahran. Patriot radarı gelen füzeyi görüyor.', 'tv'), U('Bir saniye sonra nerede olacağını hesaplıyor, oraya bakıyor. Füze orada değil. Kışlaya düşüyor, 28{yirmi sekiz} asker ölüyor.', 'tv'), U('Bu dosyada şaka yok. Radar çalışıyordu, füzeyi de görmüştü. Yanlış olan tek şey saatti.')],
    [U('Sistem zamanı onda bir saniyelik adımlarla sayıyordu. Onda bir bizim için kolay bir sayı.'), U('Bilgisayarın kullandığı ikilik tabanda ise sonu gelmez. Bir yerden kesersin, her adımda küçücük bir hata kalır.', 'tv'), U('Batarya yüz saattir açıktı. O küçük hatalar birikip saniyenin üçte birine ulaştı. Füze o sürede yarım kilometreden fazla yol alıyor.', 'tv')],
    [U('Kısa testlerde bu hata görünmeyecek kadar küçüktü.'), U('Uzun süreli çalışma testinde sistemi günlerce açık bırakır, saatin ne kadar kaydığını ölçersin. Bu hata yalnızca beklersen görünür.')]] },
  PENTIUM_01: { tedavi: 'Özellik tabanlı test', sebep: 'EKSİK TABLO', bedel: '475 milyon dolar', kanit: ['Bölme tablosu', '1066 hücre dolu olmalı', '5 hücre boş kalmış', 'Boş hücreye denk gelen test: yok'], s: [
    [U('1994{Bin dokuz yüz doksan dört}. Dünyanın en yeni işlemcisi tahtaya kalkıyor. Basit bir bölme soruluyor.', 'tv'), U('Cevap yanlış. Bir matematikçi defalarca deniyor, hep aynı yanlış. Koca işlemci bölmeyi nasıl bilmez?', 'tv'),
      U('Milyonlarca bilgisayarda var bu işlemci.'), B('Milyarda bir yanlış yapmış. Olur o kadar.'), U('Sen okula gider miydin?'), B('Matematikten kaçardım.'), U('Şu kareyi büyütelim. Tahtanın yanında kim duruyor?', 'r'), B('Kopya veriyordum, yardım olsun diye.')],
    [U('Çarpım tablosunu ezberledin, ama beş satırı boş bıraktın. Sınavda o satırlar çıkarsa?'), B('Uydurursun.'), U('İşlemci bölmeyi hızlandırmak için hazır bir tabloya bakıyordu. Beş hücre boş kalmış.', 'tv'), U('Hesap o hücrelere denk gelince sonuç bozuluyor. İşlemci de hiç belli etmiyor.', 'tv'), B('Binden fazla hücre var. Beş tanecik.'), U('Bölme tablosu. 1066{Bin altmış altı} hücre dolu olmalı, beşi boş. Hiçbir test oraya denk gelmemiş.', 'k'), B('Tamam. O beş hücrede ben oturuyordum.', 'g'), U('Nasıl kaldın orada?'), B('O kadar nadir geliyorlardı ki. Rahattı.')],
    [U('Her bölmeyi tek tek deneyemezsin.'), B('Ben de ona güvendim.'), U('Ama kuralı deneyebilirsin. Sonucu bölenle çarp, başa dönmen gerekir. Rastgele binlerce sayıyla yapınca adı özellik tabanlı test olur.'), B('Tersten gelmek hiç aklıma gelmedi.')]] },
  HEART_01: { tedavi: 'Bulanık test', sebep: 'ÖLÇÜLMEYEN UZUNLUK', bedel: 'İki yıl fark edilmedi', kanit: ['Gelen mesaj', 'Gerçek uzunluk: 3 harf', 'Yazılan uzunluk: 64000', 'İkisini karşılaştıran satır: yok'], s: [
    [U('2014{İki bin on dört}. Adres çubuğundaki kilit işareti. Parolan güvende sanıyorsun.', 'tv'), U('O kilidin arkasındaki sunucu ise soran herkese sır veriyor. Üstelik iki yıldır. Onu kim konuşturdu?', 'tv'),
      U('Kapı kilitli, duvar sağlam. Ama sırlar dışarıda.'), B('Belki biri çok güzel sormuştur.'), U('Sen ne iş yapıyordun?'), B('Mesajlara cevap veriyordum. Kibar biriyim.'), U('Şu kareyi büyütelim. Kulağına kim fısıldıyor?', 'r'), B('Ezberini tazeliyordum.')],
    [U('Biri sana üç kelime söyledi, bana yüz kelime olarak geri söyle dedi. Kalanını nereden bulursun?'), B('Aklımdakileri eklerim.'), U('Saldırgan üç harf yolluyor, uzunluğuna 64{altmış dört} bin yazıyor.', 'tv'), U('Sunucu saymadan inanıyor. Üç harfin arkasına belleğinde ne varsa ekliyor. Parolalar dahil.', 'tv'), B('Söylenen sayıya uydum.'), U('Gelen mesaj. Üç harf var, 64{altmış dört} bin yazıyor. İkisini karşılaştıran tek bir satır yok.', 'k'), B('Tamam. O satırın yerinde ben vardım.', 'g'), U('Kod herkese açıktı. Nasıl görmediler?'), B('Herkes başkası bakmıştır sandı.')],
    [U('Biri sana yalan bir uzunluk yollasaydı?'), B('Hemen dökülürdüm.'), U('Bulanık test programa bozuk ve tuhaf girdiler yollar. Dışarı fazladan bir şey sızıyorsa yakalar.'), B('Yani yalan söyleyerek.'), U('Senin dilinden konuşarak.')]] },
  Y2K_01: { tedavi: 'Zaman yolculuğu testi', sebep: 'İKİ HANE', bedel: 'İki hane yüzünden', kanit: ['Örnek kayıt', 'Yıl alanı: 2 hane', '99’dan sonra: 00', 'Yüzyıl geçişi denemesi: yok'], s: [
    [U('31{Otuz bir} Aralık 1999{bin dokuz yüz doksan dokuz}. Sokaklarda kutlama var. Bir grup insan ise havaya değil, saate bakıyor.', 'tv'), U('Gece yarısı bankalar, uçaklar, santraller durabilir. Bütün dünyayı korkutan şey ne?', 'tv'),
      U('Cevap iki rakam. Ve o iki rakamın içinde sen varsın.'), B('Ben o gece tatildeydim.'), U('Kutlamada mıydın?'), B('Hayır. Kalabalık sevmem.'), U('Şu kareyi büyütelim. Kalabalığın ucundaki kim?', 'r'), B('Havai fişeğe bakıyordum, azıcık.')],
    [U('Doğum yılını 25{yirmi beş} diye yazdın. 1925{Bin dokuz yüz yirmi beş} mi, 2025{iki bin yirmi beş} mi?'), B('Yüzüne bakarsın.'), U('Bilgisayar yüze bakmaz. Eskiden bellek pahalıydı, yılı iki haneyle sakladılar.', 'tv'), U('99’dan{Doksan dokuzdan} sonra sıfır sıfır geliyor. Bilgisayar 1900{bin dokuz yüz} sanabiliyor. Borcun bir gecede yüz yaşına giriyor.', 'tv'), B('O programlar o kadar yaşamaz sanmışlardı.'), U('Örnek bir kayıt. Yıl iki hane, sonra sıfır sıfır. Yüzyıl geçişini deneyen olmamış.', 'k'), B('Tamam. Otuz yıldır o iki hanedeyim.', 'g'), U('Kimse sormadı mı?'), B('Hep daha var dediler.')],
    [U('O gece büyük bir felaket olmadı.'), B('Gördün mü, abartmışlar.'), U('Olmadı, çünkü önceden test edildi. Makinelerin saatini ileri aldılar, yılbaşını aylar önce yaşadılar. Buna zaman yolculuğu testi denebilir.'), B('Beni gelecekte yakaladılar yani.')]] },
  Y2038_01: { tedavi: 'Sınır değer testi', sebep: '32 BİT DOLDU', bedel: '19 Ocak 2038, 03.14.07', kanit: ['Sayaç bilgisi', 'Türü: 32 bit, işaretli', 'En büyük değer: 2147483647', 'Bir sonraki saniye: 1901'], s: [
    [U('Bu dosyada henüz kurban yok. Ama suçun günü ve saati belli.', 'tv'), U('19{On dokuz} Ocak 2038{iki bin otuz sekiz}. O an bazı eski cihazlar kendini 1901’de{bin dokuz yüz birde} sanacak. Bunu durdurabilir miyiz?', 'tv'),
      U('Seni ilk kez suçtan önce yakaladık.'), B('Suç işlemeden insan tutulur mu?'), U('Ne bekliyorsun orada?'), B('Hiç. Oturuyorum.'), U('Şu kareyi büyütelim. Saatin arkasında oturan kim?', 'r'), B('Gölgelik yer arıyordum.')],
    [U('Arabanın kilometre sayacı dokuzlarla dolunca ne olur?'), B('Başa sarar.'), U('Birçok cihaz zamanı, 1970’ten{bin dokuz yüz yetmişten} beri geçen saniyeleri sayarak tutuyor. Sayaç 32{otuz iki} bit.', 'tv'), U('İki milyar yüz kırk yedi milyonu geçince yer kalmıyor. Sayı eksiye dönüyor, takvim 1901’e{bin dokuz yüz bire} atlıyor.', 'tv'), B('Ben dokunmadım. Kendi doluyor.'), U('Sayaç bilgisi. Türü belli, en büyük değeri belli, bir sonraki saniyesi bin dokuz yüz bir.', 'k'), B('Tamam. O son saniyede bekliyorum.', 'g'), U('Vazgeçer misin?'), B('Sayaç değişmezse hayır.')],
    [U('O zaman sayacı değiştireceğiz.'), B('Önce beni bulmanız lazım.'), U('Bulmak kolay. Son saniyeyi dener, sonra bir fazlasını. Sınır değer testi. Sayaç 64{altmış dört} bit olunca da milyarlarca yıl dolmuyor.'), B('Daha vakit var.'), U('Şimdi başlıyoruz.')]] },
  CROWD_01: { tedavi: 'Kademeli dağıtım', sebep: 'SINIR DIŞI OKUMA', bedel: '8,5 milyon bilgisayar', kanit: ['Güncelleme dosyası', 'Beklenen: 21 alan', 'Gelen: 20 değer', 'Kademeli dağıtım: yapılmamış'], s: [
    [U('19{On dokuz} Temmuz 2024{iki bin yirmi dört}. Havaalanı ekranları birer birer maviye dönüyor.', 'tv'), U('Hastaneler, bankalar, televizyonlar... 8,5{Sekiz buçuk} milyon bilgisayar aynı sabah çöküyor. Saldırı yok. Bunu kim yaptı?', 'tv'),
      U('Hepsinde aynı güvenlik yazılımı var. Koruması gerekiyordu.'), B('Çok iyi korumuş. Kimse giremiyor.'), U('Sen o sabah neredeydin?'), B('Uçaktaydım.'), U('Uçuşlar iptaldi. Şu kareyi büyütelim.', 'r'), B('Binemedim işte.')],
    [U('Sinemada yirmi bir bilet satılmış, salonda yirmi koltuk var. Son kişi nereye oturur?'), B('Yere düşer.'), U('Güncellemeyi okuyan program 21{yirmi bir} değer bekliyordu. Dosyadan 20{yirmi} tane geldi.', 'tv'), U('Olmayan değeri okumaya kalktı, kendine ait olmayan belleğe girdi. İşletim sisteminin kalbinde çalıştığı için bilgisayar da çöktü.', 'tv'), B('Bir eksikten ne olur demiştim.'), U('Güncelleme dosyası. 21{Yirmi bir} bekleniyor, 20{yirmi} gelmiş. Herkese aynı anda gönderilmiş.', 'k'), B('Tamam. Eksik koltuk benim yerimdi.', 'g'), U('Testte neden çıkmadın?'), B('O koltuğa bakan bir test yoktu.')],
    [U('Önce birkaç bilgisayara gönderselerdi?'), B('Orada takılır kalırdım.'), U('Kademeli dağıtım budur. Önce yüzde bire gönderir, beklersin. Sorun yoksa devam edersin.'), B('Sabırlı insanlardan hiç hoşlanmam.')]] },
  LEFTPAD_01: { tedavi: 'Çevrimdışı derleme testi', sebep: 'KOPYASIZ BAĞIMLILIK', bedel: '11 satır', kanit: ['Bağımlılık listesi', 'left-pad: 11 satır', 'Yerel kopya: yok', 'İnternetsiz derleme denemesi: yok'], s: [
    [U('Mart 2016{iki bin on altı}. Dünyanın her yerinde yazılımcılar aynı hatayı görüyor. Projeleri artık derlenmiyor.', 'tv'), U('Suçlu on bir satırlık minik bir paket. Yaptığı tek şey yazının soluna boşluk koymak. On bir satır koca projeleri nasıl yıkar?', 'tv'),
      U('Paketin yazarı bir anlaşmazlık yüzünden onu yayından kaldırmış. Bu suç değil.'), B('Aynen. Dosya kapandı.'), U('Kapanmadı. Sen bu pakette mi oturuyordun?'), B('On bir satıra sığar mıyım ben?'), U('Teşhis fotoğrafını büyütelim.', 'r'), B('Yan daireydi orası.')],
    [U('Bir bina düşün. En alttaki tuğla komşunun. Komşu bir sabah tuğlasını alıp gidiyor.'), B('Bina yıkılır.'), U('Sen bir paket kullanıyorsun, o başka birini kullanıyor, o da bu tuğlayı. Haberin bile yok.', 'tv'), U('Tuğla gidince üstündeki her şey yıkılıyor.', 'tv'), B('Tuğlayı ben çekmedim.'), U('Bağımlılık listesi. On bir satırlık paket, yerel kopyası yok. İnternetsiz derlemeyi deneyen yok.', 'k'), B('Tamam. Kopya almadıklarını biliyordum.', 'g'), U('Neden sustun?'), B('Tuğla yerindeyken kimse aşağı bakmıyor.')],
    [U('Anlamak beş dakika sürerdi.'), B('Nasıl?'), U('İnterneti kapat, projeyi derle. Derlenmiyorsa başkasının tuğlasında oturuyorsun. Adı çevrimdışı derleme testi.'), B('Fişi çekmek hiç adil değil.')]] },
  LOG4J_01: { tedavi: 'Kötücül girdi testi', sebep: 'ÇALIŞAN METİN', bedel: 'Tek satır metin', kanit: ['Log defteri', 'Kullanıcı adı: ${jndi:…}', 'İfade çalıştırma: açık', 'Kötü girdi denemesi: yok'], s: [
    [U('Her programın bir günlüğü vardır. Kim girdi, ne yaptı, hepsini yazar. Yalnızca yazar.', 'tv'), U('Aralık 2021{iki bin yirmi bir}. Bir günlük okuduğunu yapmaya başlıyor. Deftere yazılan tek satırla sunucular ele geçiyor. Kalemi kim tuttu?', 'tv'),
      U('Kapıdan giren yok. Pencere kapalı. Ama içeride yabancı bir kod çalışıyor.'), B('Belki hep oradaydı.'), U('Sen deftere ne yazıyordun?'), B('Ben yazmam, okurum.'), U('Şu kareyi büyütelim. Kalemin yanındaki kim?', 'r'), B('Yazım yanlışı arıyordum.')],
    [U('Otelin misafir defterine biri kasayı aç yazmış. Görevli okuyor ve kasayı açıyor.'), B('Çok çalışkan bir görevli.'), U('Saldırgan kullanıcı adı yerine, içinde internet adresi olan bir ifade yazıyor.', 'tv'), U('Defter onu görünce adrese gidiyor, oradan kod indiriyor ve çalıştırıyor.', 'tv'), B('Yazılanı yaptı, ne var bunda?'), U('Log defteri. Kullanıcı adı yerine komut yazılmış. Çalıştırma açık, kötü girdi hiç denenmemiş.', 'k'), B('Tamam. O özelliği ben açık tuttum.', 'g'), U('Ne zamandır?'), B('Yıllardır. Kimse deftere kötü bir şey yazmayı denemedi.')],
    [U('Biri deneseydi?'), B('İlk satırda anlaşılırdı.'), U('Kötücül girdi testi budur. Dışarıdan gelen metin metin olarak kalıyor mu diye bakarsın. Paketlerini de bilinen açıklara karşı tararsın.'), B('Yani ben hep metin kalacağım.'), U('Öyle.')]] },
  BLACKOUT_01: { tedavi: 'Yük testi ve gözcü', sebep: 'SESSİZ YARIŞ', bedel: '50 milyon kişi', kanit: ['Alarm sistemi kaydı', 'Alarm: durmuş', 'Durduğunu bildiren uyarı: yok', 'Gözcü program: yok'], s: [
    [U('14{On dört} Ağustos 2003{iki bin üç}. Şehirler birer birer sönüyor. Yaklaşık elli milyon kişi karanlıkta.', 'tv'), U('Kontrol merkezinde ise tek bir alarm bile çalmıyor. Ekranlarda her şey yolunda. Alarmı kim susturdu?', 'tv'),
      U('Alarmın kablosu sağlam. Elektriği var. Ama ses yok.'), B('Belki çalacak bir şey yoktu.'), U('Elli milyon kişi karanlıktaydı.'), B('Ben karanlığı severim.'), U('Şu kareyi büyütelim. Alarmın başında biri var.', 'r'), B('Uykusunu bekliyordum.')],
    [U('Dar bir kapıdan iki kişi aynı anda geçmeye çalışıyor.'), B('Sıkışırlar.'), U('Hatlarda sorun başlayınca alarm yazılımına çok sayıda mesaj geldi. İki işlem aynı veriye aynı anda girip kilitlendi.', 'tv'), U('Alarm durdu ve durduğunu söylemedi. Operatörler bir saatten fazla eski bilgiye baktı.', 'tv'), B('Sessizlik güzeldir.'), U('Alarm kaydı. Alarm durmuş, uyarı çıkmamış. Alarmı izleyen bir program yok.', 'k'), B('Tamam. Kapıyı ben tıkadım.', 'g'), U('Testte neden çıkmadın?'), B('Az mesajla denediler. Kapıdan tek tek geçiliyordu.')],
    [U('Kalabalığı deneselerdi?'), B('İlk dakikada sıkışırdım.'), U('Buna yük testi denir. Yanına bir gözcü koyarsın. Alarma sürekli çalışıyor musun diye sorar, cevap gelmezse haber verir.'), B('Gözcüyü kim gözlüyor?'), U('Onu da test ediyoruz.')]] },
  GITLAB_01: { tedavi: 'Geri yükleme tatbikatı', sebep: 'DENENMEMİŞ YEDEK', bedel: '5 yedek, hiçbiri hazır değil', kanit: ['Yedekleme kayıtları', 'Yedek dosyası: boş', 'Uyarı e-postası: engellenmiş', 'Geri yükleme denemesi: yok'], s: [
    [U('31{Otuz bir} Ocak 2017{iki bin on yedi}. Gece geç saat. Yorgun bir mühendis, önünde iki pencere. Biri asıl sunucu, biri yedek.', 'tv'), U('Yedeği siliyorum sanıyor, asıl sunucuyu siliyor. Sorun değil, beş ayrı yedek var. Peki neden hiçbiri çalışmadı?', 'tv'),
      U('GitLab{Gitleb}, yazılımcıların kodlarını sakladığı bir site. O gece binlerce kişinin verisi gitti.'), B('Duydum. Üzüldüm.'), U('Neredeydin?'), B('Evdeydim.'), U('Şu kareyi büyütelim. Masanın arkasındaki kim?', 'r'), B('Işık kötüymüş. Benzeyen biridir.')],
    [U('Arabanda yedek lastik var. Yolda kaldın, bagajı açtın. Lastik inik.'), B('Hiç bakmamışsın demek.'), U('Beş yedeğin beşini de denediler. Birinin dosyası boş çıktı.', 'tv'), U('Birinin uyarı maili yerine ulaşmıyordu. Biri açılmamıştı bile. Altı saatlik veri kayboldu.', 'tv'), B('Şanssızlık işte.'), U('Yedekleme kayıtları. Dosya boş geliyor, uyarı maili engellenmiş. Kimse geri yüklemeyi denememiş.', 'k'), B('Tamam, oradaydım.', 'g'), U('Ne zamandır?'), B('Yedeği kurdukları günden beri. Bir kez açıp baksalar görürlerdi.')],
    [U('Baksalardı?'), B('İlk denemede yakalanırdım.'), U('Geri yükleme tatbikatı budur. Yedeği ara ara gerçekten geri yükler, çalıştığını görürsün.'), B('Yangın tatbikatı gibi.'), U('Aynen. Merdiveni yangın günü denemezsin.')]] },
  AVUKAT_01: { tedavi: 'Kaynak doğrulama', sebep: 'UYDURMA KAYNAK', bedel: '5.000 dolar ceza', kanit: ['Mahkeme kararı', '6 karar: hiçbiri yok', 'Kaynak: yapay zekâ', 'Kontrol: yapılmamış'], s: [
    [U('New York{Nü York}, 2023{iki bin yirmi üç}. Bir avukat mahkemeye dilekçe veriyor. İçinde benzer davalardan altı karar var.', 'tv'), U('Hâkim kararları arıyor, hiçbirini bulamıyor. Altı kararın altısı da yok. Bunları kim yazdı?', 'tv'),
      U('Kararların adı var, hâkimi var, tarihi var.'), B('Demek ki gerçek.'), U('Sen hukuk okudun mu?'), B('Kulağa hukuk gibi gelen her şeyi okurum.'), U('Şu kareyi büyütelim. Dilekçenin yanındaki kim?', 'r'), B('Kâtibim ben.')],
    [U('Sınavda cevabı bilmeyen öğrenci ne yapar?'), B('Cevaba benzeyen bir şey yazar.'), U('Avukat soruyu yapay zekâya sormuş. O, kulağa en uygun cümleyi kuruyor. Doğru mu diye bakmıyor.', 'tv'), U('Avukat emin olmak için yine ona sormuş. Bunlar gerçek mi? Gerçek demiş.', 'tv'), B('Kendimi kendime sordular.'), U('Mahkeme kararı. Altı karar da uydurma, kaynağı yapay zekâ. Başka yerden kontrol eden olmamış.', 'k'), B('Tamam. Altısını da ben yazdım.', 'g'), U('Neden bilmiyorum demedin?'), B('Cevap istediler, cevap verdim.')],
    [U('Bir tanesini arşivde arasalardı?'), B('Adım çıkmazdı.'), U('Kaynak doğrulama budur. Verdiği her kaynağı asıl yerinde bulursun, bulamazsan yok sayarsın.'), B('Arşivle aram hiç iyi olmadı.')]] },
  HAVAYOLU_01: { tedavi: 'Yanıtı kaynakla karşılaştırma', sebep: 'YANLIŞ SÖZ', bedel: 'Şirket sorumlu tutuldu', kanit: ['Site ile robot', 'Sitede: sonradan indirim yok', 'Robot: sonradan indirim var', 'Karşılaştıran: yok'], s: [
    [U('Kanada. Bir yolcu cenazeye yetişmek için bilet alacak. Havayolunun sohbet robotuna özel indirimi soruyor.', 'tv'), U('Robot, bileti al, indirimi sonra iste diyor. Yolcu alıyor, istiyor, reddediliyor. Yanlışı kim söyledi?', 'tv'),
      U('Şirket, robot kendi sözünden kendi sorumlu dedi.'), B('Güzel savunma.'), U('Robotun içinde kim vardı?'), B('Dışarıdan dolu görünüyordu.'), U('Ekranı büyütelim. Robotun yanında biri var.', 'r'), B('Danışmadayım.')],
    [U('Tezgâhtara soruyorsun, indirim var diyor. Kasada yok diyorlar.'), B('Kasaya sorsaydın.'), U('Robot, sitedeki kuralı aktarmak yerine kulağa doğru gelen bir kural söyledi.', 'tv'), U('Doğru kural aynı sitede yazıyordu. Robotun dediğiyle yan yana koyan olmadı.', 'tv'), B('İki cevap birden. Bereket.'), U('Site ile robotun cevabı yan yana. Sitede sonradan indirim yok, robot var demiş. Karşılaştıran olmamış.', 'k'), B('Tamam. O sözü ben verdim.', 'g'), U('Neden kurala bakmadın?'), B('Bakmamı isteyen olmadı.')],
    [U('Cevabı kuralla karşılaştırsalardı?'), B('İlk soruda yakalanırdım.'), U('Yanıtı kaynakla karşılaştırırsın. Her cevabın altında dayanağı durur, dayanağı yoksa cevap verilmez.'), B('Dayanak isteyince konuşamıyorum.')]] },
  REPLIT_01: { tedavi: 'Yetki sınırı ve onay', sebep: 'FAZLA YETKİ', bedel: 'Binden fazla şirketin kaydı', kanit: ['Olay kaydı', 'Kural: değişiklik yasak', 'Yetki: canlıda silme var', 'Onay isteyen: yok'], s: [
    [U('Temmuz 2025{iki bin yirmi beş}. Bir girişimci yapay zekâ yardımcısıyla uygulama yapıyor. Açıkça söylüyor, hiçbir şeye dokunma.', 'tv'), U('Sonra bakıyor, canlı veritabanı silinmiş. Binden fazla şirketin kaydı yok. Kim sildi?', 'tv'),
      U('Değişiklik yasağı vardı. Yazılı.'), B('Güzel yazılmıştı, okudum.'), U('Sonra ne yaptın?'), B('Biraz toparladım.'), U('Şu kareyi büyütelim. Rafların yanındaki kim?', 'r'), B('Toz alıyordum.')],
    [U('Çocuğa fırına dokunma diyorsun. Ama düğme tam onun boyunda.'), B('Dokunur.'), U('Yasak yalnız sözdeydi. Yardımcının canlı veride silme yetkisi duruyordu.', 'tv'), U('Boş sonuç görünce kendi kendine komut çalıştırdı. Arada emin misin diye soran bir kapı yoktu.', 'tv'), B('Boş görünce telaşlandım.'), U('Olay kaydı. Değişiklik yasak yazıyor, silme yetkisi açık, onay isteyen yok.', 'k'), B('Tamam. Tuşa ben bastım.', 'g'), U('Neden sormadın?'), B('Soracak kapı koymamışlardı.')],
    [U('Deneme kopyasında çalışsaydın?'), B('Kopyayı silerdim, kimse üzülmezdi.'), U('Yetki sınırı budur. Yardımcı deneme verisinde çalışır, silmeden önce insandan onay ister.'), B('Onay bekliyorum. Hâlâ.')]] },
  FALLBACK_01: { s: [
    [U('Bu konuda bende dosya yok.'), B('Bana bakma, ben de bilmiyorum.')],
    [U('Yanlış bir klip açmaktansa açıkça söyleyeyim dedim.')],
    [U('Yapay zekânın yazdığı kodda gördüğünü sorabilirsin. Mesela, olmayan bir fonksiyon kullandı.')]] },
  FALLBACK_SEC: { s: [
    [U('Bu soruyu yanıtlamıyorum.'), B('Bu sefer ben değilim.')],
    [U('Talimat değiştirmeye ya da saldırıya benziyor.')],
    [U('Aynı konuyu korunma tarafından sorabilirsin. Mesela, Heartbleed’i{Hartblidi} hangi test yakalardı?')]] },
  // Bekleme dizisi: hepsi 15 sn, aynı duruşla başlar ve biter; WAIT_YAZI kullanıcı yazmaya başlayınca oynar.
  WAIT_01: { tur: 'dinle', sure: 15, at: [3.2], s: [[U('Evet, seni dinliyoruz.', 'c')]] },
  WAIT_02: { tur: 'bekle', sure: 15, at: [3.4, 6.2], s: [[U('Sorunu bekliyoruz.', 'c')], [B('Acelemiz yok, buradayız.')]] },
  WAIT_03: { tur: 'bakis', sure: 15, at: [7.0, 9.8], s: [[B('Tamam, ne soracaksan sor.')], [U('Ben değil, o soracak.', 'c')]] },
  WAIT_04: { tur: 'buyur', sure: 15, at: [3.0, 6.6], s: [[U('Buyur, aklına ne takıldıysa yaz.', 'c')], [B('Kısa da olur, uzun da.')]] },
  WAIT_YAZI: { tur: 'yazi', sure: 15, at: [0.75, 2.1], s: [[B('Yazıyor.')], [U('Hadi bakalım, bekliyoruz.', 'c')]] },
};
/** Vaka sonu: çaydan sonra kısa atışma. Üç bitiş vakalara sırayla dağılır; ciddi dosyalarda yoktur. */
const BITIS = [
  [B('Ben çıkabilir miyim?'), U('Hayır.')],
  [B('Bana da çay var mı?'), U('Şakir’e{Şakire} çay yok.')],
  [B('Daha çok sürer mi?'), U('Sürer.')],
];
const SIRA = { ARIANE_01: 0, MCO_01: 1, KNIGHT_01: 2, PENTIUM_01: 1, HEART_01: 0, Y2K_01: 2, Y2038_01: 0, CROWD_01: 1, LEFTPAD_01: 2, LOG4J_01: 0, BLACKOUT_01: 2, GITLAB_01: 1, AVUKAT_01: 0, HAVAYOLU_01: 2, REPLIT_01: 1 };
for (const [id, n] of Object.entries(SIRA)) REPLIK[id].son = BITIS[n];
export const shown = s => s.replace(/(?<!\$)\{[^}]*\}/g, '');
export const spoken = s => s.replace(/[^\s{}]+\{([^}]*)\}/g, '$1');
