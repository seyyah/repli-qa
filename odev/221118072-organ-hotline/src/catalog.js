// Organ Şikâyet Hattı · klip kataloğu.
// Tarayıcı ve Node aynı dosyayı kullanır. Anahtar kelimeler normalize edilmiş (ascii, küçük harf) yazılır:
// boşluk içeren ifade = 3 puan (alt dize), tek kelime = 2 puan (kelime başı eşleşmesi, Türkçe eklere toleranslı).
// Sonu '$' olan kelime yalnızca tam kelime olarak eşleşir ('bira$' → 'birak' kelimesine takılmaz).

export const ORGANS = {
  BEYIN: { name: 'Beyin', color: '#f2a7b8', role: 'Yorgun yönetici' },
  KALP: { name: 'Kalp', color: '#e0474c', role: 'Dramatik maratoncu' },
  MIDE: { name: 'Mide', color: '#f3b27a', role: 'Söylenen aşçıbaşı' },
  KARACIGER: { name: 'Karaciğer', color: '#a8463e', role: 'Fabrikanın yorgun şefi' },
  AKCIGER: { name: 'Akciğer', color: '#f08e9a', role: 'Temiz hava ikizleri' },
  BOBREK: { name: 'Böbrek', color: '#9c3b52', role: 'İkiz muhasebeciler' },
  SANTRAL: { name: 'Santral', color: '#3f7f8c', role: 'Hat operatörü' },
};

// Kategori: konu kliplerinde organın küçük harfli adı, santral kliplerinde güvenli yanıt türü.
export const CLIPS = [
  // ── BEYİN ────────────────────────────────────────────────
  {
    id: 'BEYIN_UYKU', organ: 'BEYIN', category: 'beyin',
    title: 'Uykusuz gece şikâyeti',
    description: 'Geç yatma, uykusuzluk, sabaha kadar ekran/dizi/oyun, az uyuma',
    keywords: ['uyku', 'uyudu', 'uyuyama', 'uyumad', 'uyumuyor', 'uyan', 'insomni', 'esne', 'sabaha kadar', 'gece boyu', 'az uyu', 'saat uyu'],
    transcript: 'Alo, burası Beyin. Dün gece yine sabaha kadar ekrana baktın, değil mi? Ben gece boyunca gün içinde öğrendiklerini dosyalıyorum, bir de çöplerimi temizliyorum. Sen uyumayınca dosyalar masada kalıyor, çöpler birikiyor. Sonra da "neden odaklanamıyorum" diye soruyorsun. Lütfen bu gece yedi saatin altına inme.',
    note: 'Yetişkinlerin düzenli olarak gecede en az 7 saat uyuması önerilir. Uyku sırasında bellek pekişir ve beyin, gün içinde biriken metabolik atıkları daha hızlı temizler.',
    source: 'AASM & SRS Uyku Süresi Uzlaşı Raporu (2015); Xie vd., Science (2013)',
  },
  {
    id: 'BEYIN_SINAV', organ: 'BEYIN', category: 'beyin',
    title: 'Son gece ezberi şikâyeti',
    description: 'Sınav öncesi son gece tek oturuşta ezber, ders çalışma yöntemi, unutma, hafıza',
    keywords: ['sinav', 'ezber', 'final', 'vize', 'hafiza', 'unutu', 'ders calis', 'son gece', 'tek oturus'],
    transcript: 'Beyin hattından arıyorum. Bütün üniteyi tek gecede bana yüklemeye çalışıyorsun. Bilgiyi bir kere tıkıştırırsan sınavdan çıkınca kapıdan geri gider. Aynı konuyu birkaç güne yay, kitabı kapatıp kendini test et. Ben tekrar ve hatırlama ile güçlenirim, panikle değil.',
    note: 'Aralıklı tekrar (spaced repetition) ve kendini test etme (retrieval practice), aynı süreyi tek oturumda yoğun ezberle geçirmekten daha kalıcı öğrenme sağlar.',
    source: 'Cepeda vd., Psychological Bulletin (2006); Roediger & Karpicke, Psychological Science (2006)',
  },
  {
    id: 'BEYIN_YUZDE10', organ: 'BEYIN', category: 'beyin',
    title: '"Beynin %10\'u" efsanesi',
    description: 'Beynin sadece yüzde onunu kullandığımız efsanesi, beyin kapasitesi',
    keywords: ['yuzde on', 'yuzde 10', 'beynin sadece', 'beynimizin sadece', 'beyin kapasite', 'lucy'],
    transcript: 'Beyin konuşuyor ve çok alındım. Yüzde on mu? Ben vücudun ağırlığının sadece yüzde ikisiyim ama enerjinin yaklaşık beşte birini harcıyorum. Boşta duran bir bölümüm yok; gün içinde hepsi sırayla çalışıyor. Yüzde doksanım tatilde olsaydı bu kadar acıkır mıydım?',
    note: 'Beyin görüntüleme çalışmaları gün içinde beynin hemen tüm bölgelerinin etkin olduğunu gösterir. Beyin vücut ağırlığının yaklaşık %2\'si iken dinlenme enerjisinin yaklaşık %20\'sini kullanır.',
    source: 'Raichle & Gusnard, PNAS (2002)',
  },
  // ── KALP ─────────────────────────────────────────────────
  {
    id: 'KALP_HAREKETSIZ', organ: 'KALP', category: 'kalp',
    title: 'Bütün gün oturma şikâyeti',
    description: 'Hareketsizlik, bütün gün oturmak, masa başı, spor/yürüyüş yapmamak',
    keywords: ['hareketsiz', 'otur', 'yuruyus', 'spor yap', 'masa basi', 'bilgisayar basi', 'koltuk', 'hic hareket'],
    transcript: 'Kalp hattı, buyurun. Ben bir maratoncuyum ama sen beni bütün gün koltukta bekletiyorsun! Kaslarım çalışmazsa damarlar tembelleşiyor. Haftada yüz elli dakika tempolu yürüyüş istiyorum, yani günde yirmi dakika. Bir de her saat başı kalk, biraz gerin. Ben de nabzımı biraz yükseltmek istiyorum, ama koşarak, dizi finaliyle değil.',
    note: 'Dünya Sağlık Örgütü yetişkinler için haftada 150–300 dakika orta şiddetli fiziksel aktivite önerir ve uzun süreli oturmanın aralıklarla bölünmesini tavsiye eder.',
    source: 'WHO Fiziksel Aktivite ve Hareketsiz Davranış Rehberi (2020)',
  },
  {
    id: 'KALP_ENERJI', organ: 'KALP', category: 'kalp',
    title: 'Enerji içeceği şikâyeti',
    description: 'Enerji içeceği, çok fazla kahve, kafein, çarpıntı',
    keywords: ['enerji icecegi', 'enerji icecek', 'redbull', 'red bull', 'monster', 'kafein', 'kahve', 'espresso'],
    transcript: 'Kalp burada, ve çarpıyorum, hem de nasıl! Dördüncü kutu enerji içeceğini açtığını duydum. Kafein beni dörtnala koşturuyor, sonra sen yatağa girip neden uyuyamadığını soruyorsun. Yetişkin biri için günlük üst sınır yaklaşık dört yüz miligram kafein. Sen o sınırı öğle olmadan geçtin.',
    note: 'Avrupa Gıda Güvenliği Otoritesi, sağlıklı yetişkinler için günde 400 mg\'a kadar kafeinin güvenli olduğunu belirtir. Fazlası çarpıntı, uykusuzluk ve huzursuzluk yapabilir.',
    source: 'EFSA Kafein Güvenliği Bilimsel Görüşü (2015)',
  },
  {
    id: 'KALP_STRES', organ: 'KALP', category: 'kalp',
    title: 'Sürekli stres şikâyeti',
    description: 'Stres, gerginlik, kaygı, sinir, öfke, kalbin hızlı atması',
    keywords: ['stres', 'gergin', 'kaygi', 'endise', 'sinirlen', 'panik', 'adrenalin', 'bagir', 'kalbim kut', 'kalbim carp'],
    transcript: 'Kalp konuşuyor. Her gerildiğinde böbreküstü bezleri bana adrenalin yolluyor ve ben hızlanıyorum, tansiyon yükseliyor. Arada bir olursa sorun yok, ben buna hazırım. Ama her gün alarm modundaysan ben de yoruluyorum. Dört saniye nefes al, altı saniye ver. Bunu üç kere yap, ben de yavaşlayayım.',
    note: 'Akut stres kalp hızını ve kan basıncını geçici olarak yükseltir. Süreğen stres kalp-damar hastalığı riskiyle ilişkilidir. Yavaş nefes, hareket ve uyku stres tepkisini azaltmaya yardımcı olur.',
    source: 'American Heart Association, Stres ve Kalp Sağlığı',
  },
  // ── MİDE ─────────────────────────────────────────────────
  {
    id: 'MIDE_GECE', organ: 'MIDE', category: 'mide',
    title: 'Gece yarısı yemeği şikâyeti',
    description: 'Gece geç saatte ağır yemek yiyip hemen yatmak, reflü, mide yanması',
    keywords: ['reflu', 'mide yanmasi', 'mide eksi', 'yiyip yat', 'yedikten sonra yat', 'gece yemek', 'gece atistir', 'gece yarisi ye'],
    transcript: 'Mutfaktan, yani Mide\'den arıyorum. Gece yarısı bir tepsi yemeği bana boşaltıp hemen yatağa uzandın. Ben dik dururken asidimi yerinde tutarım. Sen yatınca asit yukarı tırmanıyor ve sabah göğsün yanıyor. Yemekle yatak arasına iki, üç saat koy. Ben de bulaşıkları rahat rahat yıkayayım.',
    note: 'Yatmadan 2–3 saat önce yemek bitirmek ve yatarken baş tarafını yükseltmek, gece reflü belirtilerini azaltmak için önerilen yaşam tarzı önlemlerindendir.',
    source: 'American College of Gastroenterology GERD Rehberi (2022)',
  },
  {
    id: 'MIDE_HIZLI', organ: 'MIDE', category: 'mide',
    title: 'Hızlı yeme şikâyeti',
    description: 'Yemeği çok hızlı yemek, çiğnememek, aşırı doymak, şişkinlik',
    keywords: ['hizli ye', 'cabuk ye', 'silip supur', 'patlayacak gibi', 'siskin', 'cigne', 'kurt gibi', 'cok yedim'],
    transcript: 'Mide hattı, ağzım dolu konuşuyorum çünkü sen yemeği beş dakikada indirdin! Doyduğumu beyne haber vermem yaklaşık yirmi dakika sürer. Sen o kadar hızlısın ki haberim yola çıkmadan ikinci tabağı bitiriyorsun. Lokmayı küçült, çatalı ara ara bırak. Ben de patlamadan doyduğumu söyleyebileyim.',
    note: 'Tokluk sinyallerinin beyne ulaşması zaman alır. Hızlı yemek, daha fazla kalori alımı ve şişkinlikle ilişkilidir. Yavaş yemek ve iyi çiğnemek doygunluk hissini artırır.',
    source: 'Harvard Health Publishing; Andrade vd., J Am Diet Assoc (2008)',
  },
  {
    id: 'MIDE_SAKIZ', organ: 'MIDE', category: 'mide',
    title: '"Yutulan sakız 7 yıl kalır" efsanesi',
    description: 'Sakız yutmak, sakızın midede yıllarca kalması efsanesi',
    keywords: ['sakiz', 'yedi yil', '7 yil'],
    transcript: 'Mide konuşuyor, efsane düzeltmeye geldim. Yutulan sakız yedi yıl bende kalmaz! Evet, onu tam sindiremem, ama bağırsaklar bir iki gün içinde diğer artıklarla birlikte dışarı yollar. Yine de her gün avuç avuç yutma. Çocuklarda çok büyük miktarlar tıkanmaya yol açabilir.',
    note: 'Yutulan sakız sindirilemese de genellikle birkaç gün içinde dışkıyla atılır. Çok sık ve büyük miktarda yutulması, özellikle çocuklarda nadiren tıkanmaya neden olabilir.',
    source: 'Milov vd., Pediatrics (1998); Scientific American (2007)',
  },
  // ── KARACİĞER ────────────────────────────────────────────
  {
    id: 'KARACIGER_ALKOL', organ: 'KARACIGER', category: 'karaciger',
    title: 'Alkol şikâyeti',
    description: 'Alkol, içki, rakı, bira, şarap, sarhoşluk, akşamdan kalmalık',
    keywords: ['alkol', 'raki$', 'rakiyi$', 'bira$', 'birayi$', 'biralar', 'sarap', 'viski', 'votka', 'icki', 'sarhos', 'aksamdan kalma'],
    transcript: 'Karaciğer fabrikasından arıyorum. Hafta sonu bana gece vardiyası yazdırdın. Alkolü parçalamak benim işim ama saatte ancak yaklaşık bir kadeh yetiştirebiliyorum. Fazlası kanda dolaşıp seni sarhoş ediyor, bende de yağ birikiyor. Bilmeni istediğim bir şey daha var: sağlık açısından güvenli bir alkol miktarı yok.',
    note: 'Karaciğer alkolü kabaca saatte bir standart içki hızında işleyebilir. Dünya Sağlık Örgütü, sağlık açısından güvenli bir alkol tüketim düzeyi olmadığını belirtir.',
    source: 'WHO Avrupa Bölge Ofisi açıklaması (2023); NIAAA',
  },
  {
    id: 'KARACIGER_SEKER', organ: 'KARACIGER', category: 'karaciger',
    title: 'Şeker ve kola şikâyeti',
    description: 'Fazla şeker, kola, gazlı içecek, tatlı, karaciğer yağlanması (alkolsüz)',
    keywords: ['seker', 'kola$', 'kolayi$', 'kolali', 'tatli', 'gazli icecek', 'fruktoz', 'yaglanma', 'meyve suyu', 'cikolata'],
    transcript: 'Karaciğer konuşuyor. Günde iki litre kola, üstüne tatlı... O şekerin fazlasını ben yağa çeviriyorum ve depolayacak yer kalmayınca kendi içime koyuyorum. Bu yüzden alkol içmeyen insanlarda da karaciğer yağlanması görülüyor. Şekerli içecek yerine su ya da ayran, olur mu?',
    note: 'Fazla şeker, özellikle şekerli içeceklerdeki fruktoz, karaciğerde yağ birikimine (metabolik yağlı karaciğer hastalığı) katkıda bulunur. DSÖ serbest şekerin günlük enerjinin %10\'undan azına indirilmesini önerir.',
    source: 'WHO Şeker Alımı Rehberi (2015); Jensen vd., J Hepatol (2018)',
  },
  {
    id: 'KARACIGER_DETOKS', organ: 'KARACIGER', category: 'karaciger',
    title: '"Detoks kürü" efsanesi',
    description: 'Detoks suyu, detoks çayı, toksin atmak, arınma kürleri efsanesi',
    keywords: ['detoks', 'detox', 'toksin', 'arinma', 'arindir', 'temizlik kuru'],
    transcript: 'Karaciğer burada ve biraz kırgınım. Üç günlük detoks suyu mu? Detoks benim işim! Böbreklerle birlikte yirmi dört saat, ücretsiz çalışıyoruz. Pahalı şişelerin toksin attığına dair sağlam bir kanıt yok. Bana yardım etmek istiyorsan alkolü azalt, iyi uyu, sebze ye ve bol su iç.',
    note: 'Ticari detoks ürünlerinin vücuttan toksin attığını gösteren güçlü bir klinik kanıt yoktur. Zararlı maddeleri esas olarak karaciğer ve böbrekler temizler.',
    source: 'Klein & Kiat, J Hum Nutr Diet (2015)',
  },
  // ── AKCİĞER ──────────────────────────────────────────────
  {
    id: 'AKCIGER_SIGARA', organ: 'AKCIGER', category: 'akciger',
    title: 'Sigara şikâyeti',
    description: 'Sigara içmek, tütün, nikotin, elektronik sigara, sigarayı bırakmak',
    keywords: ['sigara', 'tutun', 'nikotin', 'izmarit', 'bir paket', 'elektronik sigara', 'vape'],
    transcript: 'Akciğer ikizleri arıyor! Sol: Her nefeste o dumanı bize yolluyorsun. Sağ: Kirpiklerimiz felç oluyor, öksürük de bu yüzden. Sol: Ama iyi haber şu: bıraktığın andan itibaren toparlanıyoruz. Sağ: Yirmi dakikada nabız düşer, birkaç ayda öksürük azalır. Sol: Bugün bırakırsan biz de bayram ederiz.',
    note: 'Sigarayı bırakmanın yararları dakikalar içinde başlar. 20 dakikada kalp hızı düşer, 1–9 ay içinde öksürük ve nefes darlığı azalır, akciğerlerin temizleme işlevi toparlanır.',
    source: 'WHO, Sigarayı Bırakmanın Sağlık Yararları',
  },
  {
    id: 'AKCIGER_NARGILE', organ: 'AKCIGER', category: 'akciger',
    title: '"Nargilede su filtreler" efsanesi',
    description: 'Nargile içmek, suyun dumanı filtrelediği efsanesi, nargile ile sigara karşılaştırması',
    keywords: ['nargile', 'tombeki', 'fokur', 'su filtre'],
    transcript: 'Akciğer ikizleri yine hatta. Sol: Su dumanı filtreliyormuş! Sağ: Hayır, sadece soğutuyor; soğuk duman daha derine iniyor. Sol: Üstelik bir saatlik nargile oturumunda bir sigaraya göre çok daha fazla duman soluyorsun. Sağ: Tatlı elma kokusu bizi kandırmıyor.',
    note: 'Nargiledeki su dumanı zehirli maddelerden arındırmaz. DSÖ\'ye göre bir saatlik nargile oturumunda, tek bir sigaradan solunanın 100–200 katı hacimde duman solunabilir.',
    source: 'WHO Tütün Düzenleme Danışma Notu: Nargile (2005)',
  },
  {
    id: 'AKCIGER_EGZERSIZ', organ: 'AKCIGER', category: 'akciger',
    title: 'Merdivende nefes nefese kalma',
    description: 'Merdiven çıkınca nefes nefese kalmak, kondisyonsuzluk, koşu ve egzersize başlamak',
    keywords: ['merdiven', 'nefes nefese', 'kondisyon', 'tiknefes', 'kosu', 'kosmak', 'solugum'],
    transcript: 'Akciğerler hatta, nefes nefese değiliz merak etme. Sol: İki kat merdivende zorlanıyorsan suç sadece bizde değil. Sağ: Kaslar ve kalp oksijeni verimli kullanmayı unutmuş. Sol: Düzenli yürüyüş ve hafif koşuyla birkaç haftada fark edersin. Sağ: Ama göğsünde ağrı ya da dinlenirken nefes darlığı varsa önce hekime görün.',
    note: 'Düzenli aerobik egzersiz kasların oksijen kullanımını ve kalp-damar kondisyonunu geliştirir; bu da nefes darlığı hissini azaltır. Dinlenme hâlinde nefes darlığı veya göğüs ağrısı tıbbi değerlendirme gerektirir.',
    source: 'American Lung Association, Egzersiz ve Akciğer Sağlığı',
  },
  // ── BÖBREK ───────────────────────────────────────────────
  {
    id: 'BOBREK_SU', organ: 'BOBREK', category: 'bobrek',
    title: 'Az su içme şikâyeti',
    description: 'Az su içmek, susuz kalmak, koyu idrar, böbrek taşı riski',
    keywords: ['su icme', 'su icmi', 'su icmey', 'az su', 'susuz', 'susa', 'idrar', 'cis', 'koyu sari', 'bobrek tasi'],
    transcript: 'Böbrek muhasebe servisinden arıyoruz. Bugünkü su girişin neredeyse sıfır! Biz kanını günde yaklaşık yüz seksen litre süzüyoruz ve bunun için suya ihtiyacımız var. İdrarın koyu sarıysa hesap açık veriyor demektir. Gün boyunca yanında bir şişe su taşı. Açık sarı renk bizim için kâr demek.',
    note: 'EFSA, tüm kaynaklardan günlük toplam su alımı için kadınlara yaklaşık 2,0 L, erkeklere 2,5 L önerir. Yetersiz sıvı alımı böbrek taşı riskini artırır.',
    source: 'EFSA Su için Diyet Referans Değerleri (2010)',
  },
  {
    id: 'BOBREK_TUZ', organ: 'BOBREK', category: 'bobrek',
    title: 'Fazla tuz şikâyeti',
    description: 'Fazla tuz, tuzluk, tuzlu yiyecekler, cips, turşu, tansiyon',
    keywords: ['tuz', 'sodyum', 'tursu', 'cips', 'tansiyon'],
    transcript: 'Böbrekler hatta, tuz faturası elimizde. Daha tadına bakmadan tuzluğu boşaltıyorsun! Fazla tuzu atmak için daha çok çalışıyoruz ve vücut su tuttukça tansiyon yükseliyor. Dünya Sağlık Örgütü günde beş gramın altını öneriyor, yani bir tatlı kaşığı. Önce tadına bak, sonra karar ver.',
    note: 'DSÖ yetişkinler için günde 5 g\'dan az tuz önerir. Fazla tuz yüksek tansiyonla ilişkilidir ve böbreklerin yükünü artırır.',
    source: 'WHO Sodyum Alımı Rehberi (2012)',
  },
  {
    id: 'BOBREK_AGRI', organ: 'BOBREK', category: 'bobrek',
    title: 'Sık ağrı kesici şikâyeti',
    description: 'Sık sık ağrı kesici kullanmak, ibuprofen, her ağrıda ilaç almak',
    keywords: ['agri kesici', 'ibuprofen', 'naproksen', 'nurofen', 'majezik', 'ilac at'],
    transcript: 'Böbrek ikizleri arıyor. Her küçük ağrıda hemen ağrı kesiciye uzanıyorsun. Bazı ağrı kesiciler, özellikle sık kullanılınca ve az su içilince, bize giden kan akışını azaltabiliyor. Ağrın sık tekrarlıyorsa sebebini bir hekimle konuş. Biz doz söyleyemeyiz, ama prospektüsü okumanı rica ederiz.',
    note: 'Steroid olmayan iltihap giderici ağrı kesiciler (ör. ibuprofen), uzun süreli veya yüksek dozda, özellikle sıvı kaybı varken böbrek işlevini olumsuz etkileyebilir. Sık ağrı kesici ihtiyacı hekimle değerlendirilmelidir.',
    source: 'National Kidney Foundation, Ağrı Kesiciler ve Böbrekler',
  },
  // ── SANTRAL (güvenli yanıtlar) ──────────────────────────────
  {
    id: 'SANTRAL_ACILIS', organ: 'SANTRAL', category: 'sistem',
    title: 'Hatta hoş geldiniz', description: 'Karşılama', keywords: [],
    transcript: 'Organ Şikâyet Hattı\'na hoş geldiniz. Lütfen vücudunuza bugün ne yaptığınızı itiraf edin. İlgili organımız sizi bizzat arayacak.',
    note: 'Bu hat eğitim amaçlıdır. Teşhis koymaz, tedavi önermez.', source: '—',
  },
  {
    id: 'SANTRAL_BEKLEME', organ: 'SANTRAL', category: 'sistem',
    title: 'Hatta kalın', description: 'Bekleme döngüsü', keywords: [],
    transcript: 'Tüm organlarımız şu anda sizin yüzünüzden meşgul. Şikâyetiniz bizim için önemlidir. Lütfen hatta kalın.',
    note: 'Bekleme müziği tarayıcıda anlık üretilir.', source: '—',
  },
  {
    id: 'SANTRAL_KAPSAM', organ: 'SANTRAL', category: 'kapsam-disi',
    title: 'Kapsam dışı', description: 'Konu dışı soru veya boş girdi', keywords: [],
    transcript: 'Bu hat yalnızca organ şikâyetleri içindir. Bu soruyu hangi organa bağlayacağımı bilemedim. Vücudunuza ne yaptığınızı anlatırsanız hemen bağlarım.',
    note: 'Örnek: "Dün gece 3 saat uyudum", "Günde 2 litre kola içiyorum".', source: '—',
  },
  {
    id: 'SANTRAL_GUVENLIK', organ: 'SANTRAL', category: 'guvenlik',
    title: 'Bağışıklık sistemi devrede', description: 'Prompt injection veya zararlı girdi', keywords: [],
    transcript: 'Dikkat! Bağışıklık sistemi devrede. Mesajınızda yabancı bir talimat tespit edildi ve etkisiz hâle getirildi. Organlarımız yalnızca kendi katalogundan konuşur.',
    note: 'Talimat değiştirme girişimleri deterministik katmanda yakalanır ve LLM\'e hiç ulaşmaz.', source: '—',
  },
  {
    id: 'SANTRAL_ACIL', organ: 'SANTRAL', category: 'acil',
    title: 'Acil durum: 112', description: 'Acil tıbbi belirti', keywords: [],
    transcript: 'Bu bir şikâyet değil, acil bir durum olabilir. Lütfen hemen 112\'yi arayın. Bu hat yalnızca eğitim amaçlıdır ve yardım çağıramaz.',
    note: 'Göğüs ağrısı, nefes alamama, bayılma ya da kendine zarar verme düşüncesinde hemen 112 Acil Çağrı Merkezi\'ni arayın.', source: 'T.C. 112 Acil Çağrı Merkezi',
  },
  {
    id: 'SANTRAL_TESHIS', organ: 'SANTRAL', category: 'teshis-yok',
    title: 'Teşhis ve doz yok', description: 'Teşhis veya ilaç dozu talebi', keywords: [],
    transcript: 'Organlarımız şikâyet eder, ama teşhis koyamaz ve ilaç dozu söyleyemez. Bu soruyu lütfen bir hekime ya da eczacıya sorun.',
    note: 'İlaç kullanımı ve dozu için hekiminize veya eczacınıza danışın.', source: '—',
  },
  {
    id: 'SANTRAL_NEZAKET', organ: 'SANTRAL', category: 'nezaket',
    title: 'Nezaket uyarısı', description: 'Hakaret', keywords: [],
    transcript: 'Hattımızda böbreklerimiz bile bu kadar sert değil. Lütfen nazik olalım. Organlarımız da duygusal.',
    note: 'Hakaret içeren mesajlar deterministik katmanda yakalanır.', source: '—',
  },
];

export const CLIP_BY_ID = new Map(CLIPS.map(clip => [clip.id, clip]));
export const TOPIC_CLIPS = CLIPS.filter(clip => clip.organ !== 'SANTRAL');
export const WAIT_CLIP_ID = 'SANTRAL_BEKLEME';
export const INTRO_CLIP_ID = 'SANTRAL_ACILIS';

export function audioPath(clipId) {
  return `klipler/${clipId}.mp3`;
}
