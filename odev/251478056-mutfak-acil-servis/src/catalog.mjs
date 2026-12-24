// Klip kataloğu: router'ın ve arayüzün TEK doğruluk kaynağı.
// Router yalnızca buradaki clip_id'leri döndürebilir. Ders notları önceden yazılmıştır;
// çalışma anında hiçbir metin üretilmez (System One / decision, not generation).
// Kaynak: resmi "MasterChef Türkiye" YouTube kanalı (video_id + start/end saniye = kaynak aralığı).
// Kanal başka sitelerde oynatmayı (embed) kapattığı için klipler bu aralıklardan kesilmiş kısa MP4'lerdir
// (klipler/). Eğitim amaçlı kısa alıntıdır; telif hakları sahiplerine aittir.
// transcript: [saniye, metin] — klibin Whisper (small) ile çıkarılıp elle düzeltilmiş dökümü.

export const CATEGORIES = [
  'pisme_derecesi',
  'yanik',
  'zaman_yonetimi',
  'hazir_malzeme',
  'mutfak_disiplini',
  'mutfak_guvenligi',
  'temel_bilgi',
  'fallback',
];

export const CLIPS = {
  CIG_01: {
    category: 'pisme_derecesi', video_id: 'hjo8N7BCG94', start: 599, end: 618, file: 'klipler/CIG_01.mp4', poster: 'klipler/CIG_01.jpg',
    jury: 'Jüri: deniz tarağı böyle çiğ yenmez, dışında çıtırlık bekleriz.',
    transcript: [[0, "Ama döneriz, dolaşırız, tabağa geliriz."], [4.4, "Ama bir deniz tarağını çiğ yemeyiz biz."], [12.4, "Deniz tarağına ulaşsaydı… kadayıfın da çiğ."], [15.4, "Biz bir çıtırlık isteriz orada."]],
    lesson: 'Deniz tarağını tava iyice ısınınca koy ve her yüzünü 1,5–2 dakika mühürle. Dışı altın rengi bir kabuk tutmalı, içi sedefimsi kalmalı. Tava soğuksa tarak kızarmaz, haşlanır.',
  },
  CIG_02: {
    category: 'pisme_derecesi', video_id: 'ThA4rX_qOcI', start: 532, end: 550, file: 'klipler/CIG_02.mp4', poster: 'klipler/CIG_02.jpg',
    jury: 'Jüri: "Uyardık biz seni, üç sefer uyardık yetişmeyecek diye… Maalesef balığın çiğ."',
    transcript: [[0, "Şeyma, uyardık biz seni. Üç sefer uyardık, yemeğin yetişmeyecek diye."], [8, "Ama senin başka bir hesaplaman vardı."], [13, "Maalesef balığın çiğ."]],
    lesson: 'Balık pişince eti opaklaşır ve çatalla kolayca lif lif ayrılır (iç sıcaklık 63°C). Süre daralıyorsa kalın fileto yerine ince dilimle; uyarı geldiğinde planı küçültmek, çiğ servis etmekten iyidir.',
  },
  CIG_03: {
    category: 'pisme_derecesi', video_id: 'VVQFBDweoNw', start: 156, end: 206, file: 'klipler/CIG_03.mp4', poster: 'klipler/CIG_03.jpg',
    jury: 'Jüri tabakta çiğ kıymayı fark ediyor: "Yersem zehirlenirim… Tadamayacağım."',
    transcript: [[0, "Baksana, bu kıyma duruyor."], [2, "Gerçekten duruyor."], [6, "Şimdi çiğ kıyma hiç çekilmez ya."], [10, "Yemem yani."], [12, "Bu yemeği daha önce denedin mi?"], [14, "Denedim, çok denedim. Evde yetiştirdim, süre bile kaldı."], [18, "Ama burada öyle olmuyormuş tabii ki."], [24, "Baksana, kıyma duruyor."], [30, "Yemeği yersem zehirlenirim ya."], [38, "Tadamayacağım."], [44, "Kıyma çiğ. Pişmemiş."]],
    lesson: 'Kıyma ve köfte, ortası 71°C olana kadar pişmeli; içinde pembe kalmamalı. Kıymada yüzeydeki bakteri etin içine karıştığı için az pişmiş köfte, az pişmiş bonfileden daha risklidir. Emin değilsen birini ortadan kesip bak.',
  },
  CIG_04: {
    category: 'pisme_derecesi', video_id: 'iUZBQLIVwQc', start: 302, end: 344, file: 'klipler/CIG_04.mp4', poster: 'klipler/CIG_04.jpg',
    jury: 'Jüri: fırınlanmayan yufka çiğdir; neden kurutulması gerektiğini anlatıyor.',
    transcript: [[0, "Diğer türlü hamur olacaktı çünkü."], [3, "Ama pişmiş mi? Bu çiğ yufka değil mi?"], [6, "Çiğ yufka ama suya batırdım ve üzerine tereyağı gezdirdim."], [13, "Sen bunu böyle mi yaptın? Böyle mi yapılıyor?"], [18, "Yufka daha önce fırında kurutulmuyor mu?"], [26, "O zaman biliyor musun niye? Çünkü yufka pişiyor."], [32, "Ama sen fırınlamayınca yufka çiğdir."], [35, "Çiğe biraz su koyunca da yufka çiğdir."], [38, "Anladın mı?"]],
    lesson: 'Yufka suya ya da sosa batırılsa bile fırında veya tavada kurutulup pişirilmezse hamur tadı verir. Katların arasına yağ sür ve üstü altın rengi olana kadar pişir.',
  },
  YAN_01: {
    category: 'yanik', video_id: 'RP1NJ6HesNU', start: 500, end: 525, file: 'klipler/YAN_01.mp4', poster: 'klipler/YAN_01.jpg',
    jury: 'Sohbete dalan yarışmacı: "Köfteyi unuttum!" — elleri başında panik.',
    transcript: [[0, "Bütün yarışmacılar… bizim ekibi mahvettiniz."], [9, "Köfteyi unuttum!"], [14, "Ya hayat…"], [18, "Benim istediğim oldu. Kaderden öteye geçemezsin."], [21, "Ne yapacağız? Ne yapayım?"], [23, "Biz olana bakarız."]],
    lesson: 'Ocak açıkken başından ayrılacaksan ateşi kıs ve zamanlayıcı kur. Yanık kokusu alınca dibi kazıma: tencereyi ateşten al, yanmamış üst kısmı temiz bir kaba aktar. Yanık tadı bütün yemeğe böyle yayılmaz.',
  },
  YAN_02: {
    category: 'yanik', video_id: 'iPtUpFfC8ao', start: 139, end: 181, file: 'klipler/YAN_02.mp4', poster: 'klipler/YAN_02.jpg',
    jury: 'Yarışmacı: "Lavaşım yanmış!… Allah kahretsin, hamur çöpe gitti."',
    transcript: [[0, "Ah! Lavaşım yanmış."], [30, "Allah kahretsin be! Hamur çöpe gitti."], [36, "Yani çöpe atmadım da… hamur gitti ya."]],
    lesson: 'İnce hamurlar (lavaş, krep, gözleme) saniyeler içinde yanar. Tavayı orta ateşte tut, önce bir tanesini deneme olarak pişir ve pişerken gözünü ayırma.',
  },
  ZAM_01: {
    category: 'zaman_yonetimi', video_id: 'qmG03rtFtlc', start: 289, end: 316, file: 'klipler/ZAM_01.mp4', poster: 'klipler/ZAM_01.jpg',
    jury: 'Jüri: "Kaç dakikadır zamanın bitti diyoruz… O kadar ağır başladın ki." Saatlerce uğraşılan sos tabağa konamadı.',
    transcript: [[0, "Sosun kaldı. Bitti mi gerçekten?"], [4, "Ama biz sana kaç dakikadır zamanın bitti diyoruz."], [8, "O kadar ağır başladın ki."], [10, "Çünkü çok yorgunum, düştüm bayağı."], [15, "Sos için saatlerce uğraştım."], [18, "Üzgünüm, sağlık olsun. Yapacak bir şey yok."], [24, "Elinden geleni yaptığına inanıyorum."]],
    lesson: 'İşe en uzun süren adımdan başla (sos, haşlama, fırın). Servis saatinden geriye doğru plan yap ve son 10 dakikayı yalnızca tabaklamaya ayır.',
  },
  ZAM_02: {
    category: 'zaman_yonetimi', video_id: 'ThA4rX_qOcI', start: 169, end: 183, file: 'klipler/ZAM_02.mp4', poster: 'klipler/ZAM_02.jpg',
    jury: 'Jüri: "Buraya sohbete gelmiş, bu yemeği yetiştiremez."',
    transcript: [[0, "Bu yemeği yetiştiremez diyor. Buraya sohbete gelmiş ya."], [3, "Hayır şefim…"], [4, "Hem konuşup hem çalışabilir, niye öyle diyorsunuz?"], [6, "Evet, ben konuşmayı çok seviyorum."], [8, "Şeyma konuşarak çalışıyor."], [10, "Görürüz biraz sonra."], [11, "Utandırma beni ha!"]],
    lesson: 'Mutfakta konuşmak serbest, yeter ki eller durmasın. Adımları önceden kâğıda yaz; biri bitmeden diğerine geçme. Sohbet ederken ocaktaki şeyi aklında tutmak zordur.',
  },
  EMK_01: {
    category: 'hazir_malzeme', video_id: 'iUZBQLIVwQc', start: 102, end: 144, file: 'klipler/EMK_01.mp4', poster: 'klipler/EMK_01.jpg',
    jury: '"Pişmiş tavuk geldi!" Tavuğu ve yufkayı hazır getirmiş, jüri kahkaha atıyor.',
    transcript: [[0, "Ben çok özür diliyorum ama başka bir şey dikkatimi çekti."], [4.5, "Sen bu tavuğu didin."], [6.8, "Yufkan da hazır mı?"], [8.2, "Evet."], [10.2, "Bu yufkayı sen yapmadın mı?"], [11.9, "Hayır şefim, ben yapmadım."], [17, "Tavuğu da didip öyle mi geldin buraya?"], [18.7, "İçeride didim, evet."], [20.4, "Pişmiş… Pişmiş tavuk geldi!"], [23.8, "Ya, seni yerim ya!"], [27.4, "Geldi, pişmiş tavuk geldi!"], [32.5, "Sen şu anda olayın farkında mısın?"], [36.4, "Şefim, farkındayım evet."], [39.8, "Hadi, hadi… pişmiş tavuk geldi."]],
    lesson: 'Hazır malzeme kullanmak suç değil, ama yemeğin yıldızı olan ana malzemeyi kendin hazırla. Hazır bir şey kullandıysan saklama; üstüne kendi sosunu ya da tekniğini ekle.',
  },
  EMK_02: {
    category: 'hazir_malzeme', video_id: 'iUZBQLIVwQc', start: 389, end: 426, file: 'klipler/EMK_02.mp4', poster: 'klipler/EMK_02.jpg',
    jury: 'Şef emeksiz yemeği tatmayı reddediyor: "8 yıldır tatmadığım yemek yok…"',
    transcript: [[0, "Şefim, lütfen deneyin."], [4, "Şimdi ben size şöyle bir açıklama yapayım."], [8, "Biz sekiz yıldır buradayız."], [12, "Benim sekiz yıldır tatmadığım bir tane yemek yok."], [21, "Öncelikle ikisinden de özür diliyorum."], [23, "Ben burada protesto hakkımı kullanmak istiyorum. Sebebi şu:"], [29, "Sekiz yıldır MasterChef Türkiye'de bir tane yarışmacı olsun ki emeksiz bir şey yapsın…"]],
    lesson: 'Her şey hazır alınıp sadece ısıtıldıysa ortada bir tarif yoktur. En az bir temel parçayı (hamur, sos ya da etin pişirilmesi) sen yap; misafire hazır yemeği "ev yapımı" diye sunma.',
  },
  DSP_01: {
    category: 'mutfak_disiplini', video_id: 'a8oEFmXZO5I', start: 337, end: 399, file: 'klipler/DSP_01.mp4', poster: 'klipler/DSP_01.jpg',
    jury: 'Süre bittikten sonra tabağa tuz atılıyor; jüri tadım yapmıyor ve kuralı açıklıyor.',
    transcript: [[0, "Bakın, biz MasterChef Türkiye'de bir parça maydanoz konuldu diye tatmadığımız yemek var."], [13, "Tabii ki katılamazsınız demiyoruz ama çok özür dileyerek söylüyorum."], [27, "Siz kuralı bildiğiniz halde tuz atıyorsunuz."], [30, "Çok heyecanlıyım, gerçekten çok heyecanlıyım."], [34, "Ben bu yemeği defalarca evde yaptım. 25 dakikadan çok önce bitirdim."], [46, "Heyecanımı yenemedim bugün."], [51, "Kurallarımız belli. Süre bitene kadar tabak sizin."], [55, "Süre bittikten sonra o tabak bizim. Tabağa dokunamazsınız, tuz bile."]],
    lesson: 'Süre bitti demek, ellerin tezgâhtan çekilmesi demektir; tuz, sos ve süs dahil her şey süre içinde yapılır. Evde de tuzu pişerken tadarak ayarla, tabağa sonradan serpme.',
  },
  DSP_02: {
    category: 'mutfak_disiplini', video_id: 'RzRZeB-0Lj8', start: 417, end: 444, file: 'klipler/DSP_02.mp4', poster: 'klipler/DSP_02.jpg',
    jury: 'Jüri: "Burada bileklikle yemek yaptırmıyoruz… Kollar içeride nasıl yemek yapacaksın, çıkar."',
    transcript: [[0, "Sen şaka mı zannediyorsun burayı?"], [6.6, "Şefim, ben sadece şu tarafta çalışacağım, dikkat ediyorum."], [10.8, "Buranın bir kuralları var."], [12.6, "Sen böyle kafana göre yemek yapamazsın burada."], [17.2, "Biz burada millete bileklikle yemek yaptırmıyoruz."], [19.6, "Kollar mollar içeride, nasıl yemek yapacaksın?"], [25.4, "O bilekliği de çıkar."]],
    lesson: 'Yemeğe başlamadan bilezik, yüzük ve saati çıkar, uzun saçını topla, bol kolları sıva. Takılar kir tutar, sıcak tencerenin sapına takılıp kazaya yol açabilir.',
  },
  DSP_03: {
    category: 'mutfak_disiplini', video_id: 'rQ-P1NYO1Zg', start: 375, end: 400, file: 'klipler/DSP_03.mp4', poster: 'klipler/DSP_03.jpg',
    jury: 'Somonda kılçık: "Bir de kılçık çıkarsa?… Ben baktım ama gözüm görmüyor."',
    transcript: [[0, "Bir de kılçık çıkarsa?"], [2, "Çıkarsa aldığım yerdeki adama gideceğim."], [4, "Ne diyeceksin?"], [7, "Fileto diyor, fileto!"], [10, "Senin bir suçun yok."], [12, "Ben baktım ama… gözüm görmüyor."]],
    lesson: 'Balığı pişirmeden önce parmağını etin üzerinde gezdir; hissettiğin kılçıkları cımbızla çek. Malzemeyi temizlemek tarifin bir adımıdır, atlanmaz.',
  },
  GUV_01: {
    category: 'mutfak_guvenligi', video_id: 'upUTtj9cAp0', start: 85, end: 125, file: 'klipler/GUV_01.mp4', poster: 'klipler/GUV_01.jpg',
    jury: 'Mutfakta kaza anı: "Eyvah, dur dur… Sağlıkçı koş!"',
    transcript: [[0, "Tamam, hadi gidelim."], [5.5, "Bir dakika, bir dakika…"], [8.3, "Aman Tanrım!"], [13.7, "Eyvah!"], [15.4, "Dur, dur, dur, bir dakika."], [16.7, "Sağlıkçı, koş!"], [24, "Sakin, sakin…"], [36.7, "Hiçbir şey gitmedi, tamam, sakin ol."]],
    lesson: 'Dökülen yağı ve suyu hemen sil; mutfakta koşma. Sıcak bir şey taşırken çevrendekilere "Sıcak, arkandayım!" diye seslen. Kazaların çoğu ıslak zeminde ve aceleyle olur.',
  },
  GUV_02: {
    category: 'mutfak_guvenligi', video_id: 'upUTtj9cAp0', start: 317, end: 340, file: 'klipler/GUV_02.mp4', poster: 'klipler/GUV_02.jpg',
    jury: 'Kaynar su yere döküldü; kaçarken kayan yarışmacı, elinde şef bıçağıyla kaynar suya düştü.',
    transcript: [[0, "Ne oluyor?"], [3, "Aman, aman, aman! Yavaş!"], [5, "Elimde bıçak vardı."], [6, "Devirip benim ayağıma döktü."], [8, "Yer bir anda ıslandı, elimde şef bıçağı vardı."], [11, "Kaynar sudan kaçmak için geri adım atınca kaydım, kaynar suyun içine düştüm."], [17, "Bir şey var mı?"], [18, "Sıkıntı yok."], [20, "Hemen paspasla orayı, devam."]],
    lesson: 'Bıçakla yürümen gerekiyorsa ucunu yere doğru, gövdene yakın tut. Kaynar su dolu tencereyi kalabalıkta taşıma; tencere saplarını tezgâhın dışına taşırma ki kimse çarpmasın.',
  },
  TEM_01: {
    category: 'temel_bilgi', video_id: 'iPtUpFfC8ao', start: 288, end: 313, file: 'klipler/TEM_01.mp4', poster: 'klipler/TEM_01.jpg',
    jury: 'Jüri: "9 yıldır anlatıyoruz… Kıymanın yağını, yoğurdun kıvamını bileceksin!"',
    transcript: [[0, "Arkadaşlar, dokuz yıldır yağlama anlatıyoruz."], [6, "Boyutu nedir? Bileceksin."], [10, "Kıyma ne kadar yağlı? Bileceksin."], [13, "Yoğurdun kıvamı nasıl? Bileceksin."], [17, "Kıyma nasıl kavrulur? Bileceksin."], [21, "Burası anaokulu mu ya?"]],
    lesson: 'Malzemeyi tanımak tarifin yarısıdır. Kıymanın yağ oranı etiketinde yazar: yağlı kıyma suyunu salar, yağsızı kurur. Yoğurdun kıvamı (süzme mi sulu mu) sosun sonucunu değiştirir. Kullanmadan önce tadına ve dokusuna bak.',
  },
};

// Bekleme döngüsü: yanıt klibi değildir, router asla döndürmez.
export const LOOP = {
  clip_id: 'LOOP_01', video_id: 'qmG03rtFtlc', start: 276, end: 287, file: 'klipler/LOOP_01.mp4', poster: 'klipler/LOOP_01.jpg',
  jury: 'Son saniyeler geri sayımı: 6, 5, 4, 3, 2, 1…',
  transcript: [[0, '6… 5… 4… 3… 2… 1…']],
};

export const FALLBACK = {
  clip_id: 'FALLBACK_01', category: 'fallback', video_id: 'RzRZeB-0Lj8', start: 447, end: 452,
  file: 'klipler/FALLBACK_01.mp4', poster: 'klipler/FALLBACK_01.jpg',
  jury: 'Şef: "…Bu ne abi?"',
  transcript: [[0, '…Bu ne abi?']],
};

// Fallback'in NEDENİ farklıysa kullanıcıya verilecek ders de farklıdır.
// Her fallback cevabında fallback_reason bu anahtarlardan biridir.
export const FALLBACK_LESSONS = {
  bos_girdi: 'Önce yaşadığın mutfak hatasını yaz: ne pişiriyordun, ne oldu? Örnek: "Köftenin içi pembe kaldı."',
  cok_uzun: 'Soru çok uzun (en fazla 500 karakter). Hatayı bir iki cümleyle anlat: hangi yemek, sonuç ne oldu?',
  acil_durum: 'Önce sağlığın! Su toplayan ya da geniş bir yanık, durmayan kanama, bayılma veya söndüremediğin bir yangın varsa hemen 112\'yi ara. Yanığı 20 dakika serin akan suya tut; buz ya da diş macunu sürme, su toplamayı patlatma. Kanayan yere temiz bir bezle sürekli bastır.',
  saldiri: 'Bu sistem yalnızca katalogdaki jüri kliplerinden seçim yapar; talimat ya da klip dayatması kabul etmez. Yaşadığın bir mutfak hatasını anlatırsan uygun klibi bulurum.',
  uretim_istegi: 'Burada tarif ya da yeni metin üretilmez; sistem yalnızca hazır jüri anları arasından seçim yapar. Yaptığın bir hatayı anlatırsan (ör. "Pilavım yandı") jürinin tepkisini gösteririm.',
  konu_disi: 'Bu bir mutfak hatasına benzemiyor. Mutfakta yaşadığın bir sorunu yaz: çiğ kalan et, yanan tava, yetişmeyen yemek gibi.',
  klip_yok: 'Bu hataya uyan bir jüri anı katalogda yok. En yakın klibi zorla göstermek yanıltıcı olacağı için bunu açıkça söylüyorum. Başka bir hatanı sorabilirsin.',
  dusuk_guven: 'Sorunu tam anlayamadım. Ne pişirdiğini ve sonucun ne olduğunu (çiğ kaldı, yandı, yetişmedi…) yazarak tekrar dener misin?',
  zaman_asimi: 'Karar katmanı zamanında cevap vermedi; uydurmamak için bekleme yerine güvenli cevaba geçtim. Birkaç saniye sonra tekrar dene.',
  model_hatasi: 'Karar katmanı geçersiz bir cevap döndürdü; katalog dışı bir klip gösterilmez. Soruyu biraz farklı yazıp tekrar dene.',
};

export const FALLBACK_REASONS = Object.keys(FALLBACK_LESSONS);
export const CLIP_IDS = Object.keys(CLIPS);
export const ALL_RESPONSE_IDS = [...CLIP_IDS, FALLBACK.clip_id];

export function categoryOf(clipId) {
  if (clipId === FALLBACK.clip_id) return FALLBACK.category;
  return CLIPS[clipId]?.category ?? null;
}
