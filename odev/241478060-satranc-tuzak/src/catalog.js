// OTOMATİK ÜRETİLDİ: elle düzenleme. Kaynak: tools/traps.json · Üretici: npm run build
(function (g) {
  var DATA = {
    "category_keywords": {
      "hizli-matlar": [
        "hizli mat",
        "en kisa mat",
        "erken mat",
        "acemi"
      ],
      "acik-oyunlar": [
        "italyan",
        "italian",
        "giuoco",
        "iki at",
        "two knights",
        "acik oyun",
        "e4 e5",
        "philidor",
        "petrov",
        "rus savunmasi"
      ],
      "vezir-piyonu": [
        "vezir gambiti",
        "queens gambit",
        "vezir piyonu",
        "d4 d5",
        "d4 e5",
        "londra"
      ],
      "ispanyol": [
        "ispanyol",
        "ruy lopez",
        "lopez",
        "fb5",
        "bb5",
        "berlin"
      ],
      "yari-acik": [
        "sicilya",
        "sicilian",
        "caro kann",
        "caro",
        "kann",
        "e4 c5",
        "e4 c6",
        "yari acik"
      ],
      "gambitler": [
        "gambit",
        "gambitler",
        "piyon feda",
        "piyon fedasi"
      ],
      "temel-matlar": [
        "mat kalibi",
        "mat kaliplari",
        "temel mat",
        "temel matlar",
        "mat deseni",
        "checkmate pattern",
        "oyun sonu mati"
      ],
      "hint-kanat": [
        "hint",
        "indian",
        "kanat acilisi",
        "fianketto",
        "fianchetto",
        "kapali oyun",
        "kapali acilis"
      ]
    },
    "clips": [
      {
        "id": "APTAL_MATI_01",
        "category": "hizli-matlar",
        "title": "Aptal Matı (Fool's Mate)",
        "summary": "Beyaz f ve g piyonlarını açarsa siyah vezir h4'ten 2. hamlede mat eder.",
        "keywords": [
          "aptal mati",
          "aptal",
          "fools mate",
          "fool mate",
          "fool",
          "en hizli mat",
          "2 hamlede mat",
          "iki hamlede mat",
          "vh4",
          "qh4",
          "f3 g4",
          "g4 vh4"
        ],
        "moves": [
          {
            "san": "f3",
            "label": "1. ",
            "from": "f2",
            "to": "f3",
            "fen": "rnbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz f3 oynuyor: şahın önündeki çapraz zayıflıyor."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah merkezi alıyor, vezirin önü açılıyor."
          },
          {
            "san": "g4",
            "label": "2. ",
            "from": "g2",
            "to": "g4",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2",
            "caption": "g4?? İkinci büyük hata, e1-h4 çaprazı tamamen açıldı."
          },
          {
            "san": "Qh4#",
            "label": "2… ",
            "from": "d8",
            "to": "h4",
            "fen": "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3",
            "caption": "Vh4#! Satranç tarihinin en kısa matı."
          }
        ],
        "lesson": "Açılışta şahın önündeki f ve g piyonlarını boş yere oynama.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "COBAN_MATI_01",
        "category": "hizli-matlar",
        "title": "Çoban Matı (Scholar's Mate)",
        "summary": "Vezir ve fil f7 karesine birlikte saldırır; savunulmazsa 4 hamlede mat.",
        "keywords": [
          "coban mati",
          "coban",
          "scholars mate",
          "scholar",
          "4 hamlede mat",
          "dort hamlede mat",
          "vh5",
          "qh5",
          "vxf7",
          "qxf7",
          "f7 karesi",
          "f7 piyon",
          "f7",
          "vezir erken",
          "erken vezir"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon sürüyor."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah da aynı şekilde karşılık veriyor."
          },
          {
            "san": "Bc4",
            "label": "2. ",
            "from": "f1",
            "to": "c4",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/2B1P3/8/PPPP1PPP/RNBQK1NR b KQkq - 1 2",
            "caption": "Fc4: fil, f7'deki zayıf piyona nişan alıyor."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/8/PPPP1PPP/RNBQK1NR w KQkq - 2 3",
            "caption": "Siyah doğal bir gelişim hamlesi yapıyor."
          },
          {
            "san": "Qh5",
            "label": "3. ",
            "from": "d1",
            "to": "h5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3",
            "caption": "Vh5: vezir de f7'ye saldırıyor. İki taş tek kareye!"
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",
            "caption": "Af6?? Saldırıyı görmedi, vezire saldırmaya çalışıyor."
          },
          {
            "san": "Qxf7#",
            "label": "4. ",
            "from": "h5",
            "to": "f7",
            "fen": "r1bqkb1r/pppp1Qpp/2n2n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4",
            "caption": "Vxf7#! Fil destekli vezir f7'de mat ediyor."
          }
        ],
        "lesson": "f7 (beyaz için f2) açılışta sadece şahın koruduğu en zayıf karedir. Vh5 görünce ...g6 ya da ...Ve7 ile savun.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "FRIED_LIVER_01",
        "category": "acik-oyunlar",
        "title": "Kızarmış Ciğer (Fried Liver) Saldırısı",
        "summary": "İki At Savunmasında ...Axd5?? sonrası beyaz f7'ye at feda ederek şahı merkeze çeker.",
        "keywords": [
          "kizarmis ciger",
          "ciger",
          "fried liver",
          "fegatello",
          "ag5",
          "ng5",
          "axf7",
          "nxf7",
          "at fedasi",
          "at feda",
          "atini feda",
          "f7 feda",
          "f7 ye feda",
          "f7 ye at",
          "vf3",
          "qf3",
          "sah ortada",
          "sahim ortada"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun başlıyor."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap veriyor."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişiyor, e5'e baskı."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i koruyor."
          },
          {
            "san": "Bc4",
            "label": "3. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İtalyan: fil f7'ye bakıyor."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "İki At Savunması."
          },
          {
            "san": "Ng5",
            "label": "4. ",
            "from": "f3",
            "to": "g5",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p1N1/2B1P3/8/PPPP1PPP/RNBQK2R b KQkq - 5 4",
            "caption": "Ag5! Fil ve at f7'ye birlikte saldırıyor."
          },
          {
            "san": "d5",
            "label": "4… ",
            "from": "d7",
            "to": "d5",
            "fen": "r1bqkb1r/ppp2ppp/2n2n2/3pp1N1/2B1P3/8/PPPP1PPP/RNBQK2R w KQkq - 0 5",
            "caption": "...d5 doğru fikir: çaprazı kapat."
          },
          {
            "san": "exd5",
            "label": "5. ",
            "from": "e4",
            "to": "d5",
            "fen": "r1bqkb1r/ppp2ppp/2n2n2/3Pp1N1/2B5/8/PPPP1PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Beyaz piyonu alıyor."
          },
          {
            "san": "Nxd5",
            "label": "5… ",
            "from": "f6",
            "to": "d5",
            "fen": "r1bqkb1r/ppp2ppp/2n5/3np1N1/2B5/8/PPPP1PPP/RNBQK2R w KQkq - 0 6",
            "caption": "...Axd5?? İşte hata! (...Aa5 gerekiyordu.)"
          },
          {
            "san": "Nxf7",
            "label": "6. ",
            "from": "g5",
            "to": "f7",
            "fen": "r1bqkb1r/ppp2Npp/2n5/3np3/2B5/8/PPPP1PPP/RNBQK2R b KQkq - 0 6",
            "caption": "Axf7!! At feda ediliyor, şah ve vezir çatalda."
          },
          {
            "san": "Kxf7",
            "label": "6… ",
            "from": "e8",
            "to": "f7",
            "fen": "r1bq1b1r/ppp2kpp/2n5/3np3/2B5/8/PPPP1PPP/RNBQK2R w KQ - 0 7",
            "caption": "Şah atı almak zorunda."
          },
          {
            "san": "Qf3+",
            "label": "7. ",
            "from": "d1",
            "to": "f3",
            "fen": "r1bq1b1r/ppp2kpp/2n5/3np3/2B5/5Q2/PPPP1PPP/RNB1K2R b KQ - 1 7",
            "caption": "Vf3+! Şah hem d5'teki atı korumak zorunda hem de açıkta."
          },
          {
            "san": "Ke6",
            "label": "7… ",
            "from": "f7",
            "to": "e6",
            "fen": "r1bq1b1r/ppp3pp/2n1k3/3np3/2B5/5Q2/PPPP1PPP/RNB1K2R w KQ - 2 8",
            "caption": "...Şe6: şah tahtanın ortasında kızarıyor."
          },
          {
            "san": "Nc3",
            "label": "8. ",
            "from": "b1",
            "to": "c3",
            "fen": "r1bq1b1r/ppp3pp/2n1k3/3np3/2B5/2N2Q2/PPPP1PPP/R1B1K2R b KQ - 3 8",
            "caption": "Ac3: d5'e bir saldırgan daha. Beyazın saldırısı çok güçlü."
          }
        ],
        "lesson": "İki At Savunmasında 4.Ag5 d5 5.exd5 sonrası ...Axd5 yerine ...Aa5 oyna.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "LEGAL_MATI_01",
        "category": "acik-oyunlar",
        "title": "Legal Matı",
        "summary": "Beyaz vezirini feda eder; siyah veziri alırsa atlar ve fil ile mat gelir.",
        "keywords": [
          "legal mati",
          "legal",
          "de legal",
          "kermur",
          "vezir fedasi",
          "vezir feda",
          "fg4",
          "bg4",
          "ad5",
          "nd5",
          "bxd1",
          "fxd1",
          "veziri birakti",
          "vezir alirsa",
          "vezir bedava",
          "vezir verdi",
          "cividen kurtul",
          "civi sahte"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah e5'te."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e baskı yapıyor."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Philidor Savunması: ...d6."
          },
          {
            "san": "Bc4",
            "label": "3. ",
            "from": "f1",
            "to": "c4",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3",
            "caption": "Fil f7'ye bakıyor."
          },
          {
            "san": "Bg4",
            "label": "3… ",
            "from": "c8",
            "to": "g4",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4p3/2B1P1b1/5N2/PPPP1PPP/RNBQK2R w KQkq - 2 4",
            "caption": "...Fg4: f3'teki atı vezire çiviliyor (pin)."
          },
          {
            "san": "Nc3",
            "label": "4. ",
            "from": "b1",
            "to": "c3",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4p3/2B1P1b1/2N2N2/PPPP1PPP/R1BQK2R b KQkq - 3 4",
            "caption": "Ac3: gelişim."
          },
          {
            "san": "g6",
            "label": "4… ",
            "from": "g7",
            "to": "g6",
            "fen": "rn1qkbnr/ppp2p1p/3p2p1/4p3/2B1P1b1/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 5",
            "caption": "...g6? Yavaş bir hamle."
          },
          {
            "san": "Nxe5",
            "label": "5. ",
            "from": "f3",
            "to": "e5",
            "fen": "rn1qkbnr/ppp2p1p/3p2p1/4N3/2B1P1b1/2N5/PPPP1PPP/R1BQK2R b KQkq - 0 5",
            "caption": "Axe5!! Çivi sahte: at e5'e atlıyor, vezir feda!"
          },
          {
            "san": "Bxd1",
            "label": "5… ",
            "from": "g4",
            "to": "d1",
            "fen": "rn1qkbnr/ppp2p1p/3p2p1/4N3/2B1P3/2N5/PPPP1PPP/R1BbK2R w KQkq - 0 6",
            "caption": "...Fxd1?? Veziri almak açgözlülük."
          },
          {
            "san": "Bxf7+",
            "label": "6. ",
            "from": "c4",
            "to": "f7",
            "fen": "rn1qkbnr/ppp2B1p/3p2p1/4N3/4P3/2N5/PPPP1PPP/R1BbK2R b KQkq - 0 6",
            "caption": "Fxf7+! Şah kaçmak zorunda."
          },
          {
            "san": "Ke7",
            "label": "6… ",
            "from": "e8",
            "to": "e7",
            "fen": "rn1q1bnr/ppp1kB1p/3p2p1/4N3/4P3/2N5/PPPP1PPP/R1BbK2R w KQ - 1 7",
            "caption": "...Şe7 tek kare."
          },
          {
            "san": "Nd5#",
            "label": "7. ",
            "from": "c3",
            "to": "d5",
            "fen": "rn1q1bnr/ppp1kB1p/3p2p1/3NN3/4P3/8/PPPP1PPP/R1BbK2R b KQ - 2 7",
            "caption": "Ad5#! Üç küçük taş mat ediyor."
          }
        ],
        "lesson": "Bir çivi (pin) her zaman gerçek değildir. Vezir 'bedava' görünüyorsa önce mat tehditlerini kontrol et.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "BLACKBURNE_SHILLING_01",
        "category": "acik-oyunlar",
        "title": "Blackburne–Shilling Tuzağı",
        "summary": "Siyah 3...Ad4 ile e5'i bırakır; beyaz açgözlüce Axe5 oynarsa siyah vezirle mat eder.",
        "keywords": [
          "blackburne",
          "shilling",
          "kostic",
          "ad4",
          "nd4",
          "vg5",
          "qg5",
          "vxg2",
          "qxg2",
          "af3",
          "nf3 mat",
          "e5 bedava"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişiyor."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i koruyor."
          },
          {
            "san": "Bc4",
            "label": "3. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İtalyan."
          },
          {
            "san": "Nd4",
            "label": "3… ",
            "from": "c6",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/8/4p3/2BnP3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "...Ad4!? Kural dışı görünen bir hamle: e5 bedava mı?"
          },
          {
            "san": "Nxe5",
            "label": "4. ",
            "from": "f3",
            "to": "e5",
            "fen": "r1bqkbnr/pppp1ppp/8/4N3/2BnP3/8/PPPP1PPP/RNBQK2R b KQkq - 0 4",
            "caption": "Axe5? Açgözlü! Yem alındı."
          },
          {
            "san": "Qg5",
            "label": "4… ",
            "from": "d8",
            "to": "g5",
            "fen": "r1b1kbnr/pppp1ppp/8/4N1q1/2BnP3/8/PPPP1PPP/RNBQK2R w KQkq - 1 5",
            "caption": "...Vg5! Hem atı hem g2'yi vuruyor."
          },
          {
            "san": "Nxf7",
            "label": "5. ",
            "from": "e5",
            "to": "f7",
            "fen": "r1b1kbnr/pppp1Npp/8/6q1/2BnP3/8/PPPP1PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Axf7? Beyaz kaleyi kovalıyor."
          },
          {
            "san": "Qxg2",
            "label": "5… ",
            "from": "g5",
            "to": "g2",
            "fen": "r1b1kbnr/pppp1Npp/8/8/2BnP3/8/PPPP1PqP/RNBQK2R w KQkq - 0 6",
            "caption": "...Vxg2: kale tehdidi."
          },
          {
            "san": "Rf1",
            "label": "6. ",
            "from": "h1",
            "to": "f1",
            "fen": "r1b1kbnr/pppp1Npp/8/8/2BnP3/8/PPPP1PqP/RNBQKR2 b Qkq - 1 6",
            "caption": "Kf1 tek savunma."
          },
          {
            "san": "Qxe4+",
            "label": "6… ",
            "from": "g2",
            "to": "e4",
            "fen": "r1b1kbnr/pppp1Npp/8/8/2Bnq3/8/PPPP1P1P/RNBQKR2 w Qkq - 0 7",
            "caption": "...Vxe4+! Şah çeken vezir."
          },
          {
            "san": "Be2",
            "label": "7. ",
            "from": "c4",
            "to": "e2",
            "fen": "r1b1kbnr/pppp1Npp/8/8/3nq3/8/PPPPBP1P/RNBQKR2 b Qkq - 1 7",
            "caption": "Fe2 araya giriyor."
          },
          {
            "san": "Nf3#",
            "label": "7… ",
            "from": "d4",
            "to": "f3",
            "fen": "r1b1kbnr/pppp1Npp/8/8/4q3/5n2/PPPPBP1P/RNBQKR2 w Qkq - 2 8",
            "caption": "...Af3#! Boğulmuş mata yakın bir bitiş."
          }
        ],
        "lesson": "Bedava piyon bazen yemdir. Almadan önce rakibin vezir hamlelerini kontrol et.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "PETROV_TUZAK_01",
        "category": "acik-oyunlar",
        "title": "Petrov (Rus) Savunması Vezir Tuzağı",
        "summary": "Petrov'da simetriyi bozmadan ...Axe4 oynayan siyah, Ve2 ve açık şahla vezirini kaybeder.",
        "keywords": [
          "petrov tuzagi",
          "rus tuzagi",
          "russian",
          "ve2",
          "qe2",
          "ac6+",
          "nc6+",
          "acik sah",
          "discovered check",
          "simetri"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah e5'te."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırıyor."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Petrov: siyah karşı saldırı yapıyor."
          },
          {
            "san": "Nxe5",
            "label": "3. ",
            "from": "f3",
            "to": "e5",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4N3/4P3/8/PPPP1PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Axe5: piyonu aldı."
          },
          {
            "san": "Nxe4",
            "label": "3… ",
            "from": "f6",
            "to": "e4",
            "fen": "rnbqkb1r/pppp1ppp/8/4N3/4n3/8/PPPP1PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "...Axe4? Simetriyi korumak tuzaktır (...d6 gerekiyordu)."
          },
          {
            "san": "Qe2",
            "label": "4. ",
            "from": "d1",
            "to": "e2",
            "fen": "rnbqkb1r/pppp1ppp/8/4N3/4n3/8/PPPPQPPP/RNB1KB1R b KQkq - 1 4",
            "caption": "Ve2! e-hattında bir şey olacak."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "e4",
            "to": "f6",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4N3/8/8/PPPPQPPP/RNB1KB1R w KQkq - 2 5",
            "caption": "...Af6?? Veziri görmedi."
          },
          {
            "san": "Nc6+",
            "label": "5. ",
            "from": "e5",
            "to": "c6",
            "fen": "rnbqkb1r/pppp1ppp/2N2n2/8/8/8/PPPPQPPP/RNB1KB1R b KQkq - 3 5",
            "caption": "Ac6+!! Açık şah: at hem şaha yol açıyor hem d8'deki veziri vuruyor."
          }
        ],
        "lesson": "Petrov'da 3.Axe5 sonrası önce ...d6 ile atı kov, sonra e4'ü al.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "FIL_TUZAGI_01",
        "category": "vezir-piyonu",
        "title": "Fil Tuzağı (Elephant Trap)",
        "summary": "Vezir Gambiti Reddinde beyaz d5'i alırsa ...Fb4+ ile vezir kaybeder.",
        "keywords": [
          "fil tuzagi",
          "elephant",
          "elephant trap",
          "vezir gambiti reddi",
          "queens gambit declined",
          "fg5",
          "bg5",
          "axd5",
          "nxd5",
          "abd7",
          "nbd7",
          "fb4+",
          "bb4+",
          "cxd5",
          "civili",
          "civili at",
          "d5 civili"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Vezir piyonu açılışı."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah merkezde."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir Gambiti!"
          },
          {
            "san": "e6",
            "label": "2… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "...e6: gambiti reddediyor."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Gelişim."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Siyah da gelişiyor."
          },
          {
            "san": "Bg5",
            "label": "4. ",
            "from": "c1",
            "to": "g5",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p2B1/2PP4/2N5/PP2PPPP/R2QKBNR b KQkq - 3 4",
            "caption": "Fg5: f6'daki atı çiviliyor."
          },
          {
            "san": "Nbd7",
            "label": "4… ",
            "from": "b8",
            "to": "d7",
            "fen": "r1bqkb1r/pppn1ppp/4pn2/3p2B1/2PP4/2N5/PP2PPPP/R2QKBNR w KQkq - 4 5",
            "caption": "...Abd7: yem burada kuruluyor."
          },
          {
            "san": "cxd5",
            "label": "5. ",
            "from": "c4",
            "to": "d5",
            "fen": "r1bqkb1r/pppn1ppp/4pn2/3P2B1/3P4/2N5/PP2PPPP/R2QKBNR b KQkq - 0 5",
            "caption": "Beyaz merkezde değişiyor."
          },
          {
            "san": "exd5",
            "label": "5… ",
            "from": "e6",
            "to": "d5",
            "fen": "r1bqkb1r/pppn1ppp/5n2/3p2B1/3P4/2N5/PP2PPPP/R2QKBNR w KQkq - 0 6",
            "caption": "Siyah geri alıyor."
          },
          {
            "san": "Nxd5",
            "label": "6. ",
            "from": "c3",
            "to": "d5",
            "fen": "r1bqkb1r/pppn1ppp/5n2/3N2B1/3P4/8/PP2PPPP/R2QKBNR b KQkq - 0 6",
            "caption": "Axd5?? Çivili at 'bedava' gibi görünüyor..."
          },
          {
            "san": "Nxd5",
            "label": "6… ",
            "from": "f6",
            "to": "d5",
            "fen": "r1bqkb1r/pppn1ppp/8/3n2B1/3P4/8/PP2PPPP/R2QKBNR w KQkq - 0 7",
            "caption": "...Axd5! Siyah veziri feda ediyor!"
          },
          {
            "san": "Bxd8",
            "label": "7. ",
            "from": "g5",
            "to": "d8",
            "fen": "r1bBkb1r/pppn1ppp/8/3n4/3P4/8/PP2PPPP/R2QKBNR b KQkq - 0 7",
            "caption": "Fxd8 vezir alındı. Ama..."
          },
          {
            "san": "Bb4+",
            "label": "7… ",
            "from": "f8",
            "to": "b4",
            "fen": "r1bBk2r/pppn1ppp/8/3n4/1b1P4/8/PP2PPPP/R2QKBNR w KQkq - 1 8",
            "caption": "...Fb4+! Şah çekip beyaz veziri vuruyor."
          },
          {
            "san": "Qd2",
            "label": "8. ",
            "from": "d1",
            "to": "d2",
            "fen": "r1bBk2r/pppn1ppp/8/3n4/1b1P4/8/PP1QPPPP/R3KBNR b KQkq - 2 8",
            "caption": "Vd2 tek savunma."
          },
          {
            "san": "Bxd2+",
            "label": "8… ",
            "from": "b4",
            "to": "d2",
            "fen": "r1bBk2r/pppn1ppp/8/3n4/3P4/8/PP1bPPPP/R3KBNR w KQkq - 0 9",
            "caption": "...Fxd2+ vezir geri."
          },
          {
            "san": "Kxd2",
            "label": "9. ",
            "from": "e1",
            "to": "d2",
            "fen": "r1bBk2r/pppn1ppp/8/3n4/3P4/8/PP1KPPPP/R4BNR b kq - 0 9",
            "caption": "Şxd2."
          },
          {
            "san": "Kxd8",
            "label": "9… ",
            "from": "e8",
            "to": "d8",
            "fen": "r1bk3r/pppn1ppp/8/3n4/3P4/8/PP1KPPPP/R4BNR w - - 0 10",
            "caption": "...Şxd8: siyah bir taş önde."
          }
        ],
        "lesson": "Çivili bir atı almadan önce, çivinin bozulmasıyla gelen şahları hesapla.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "LASKER_TUZAGI_01",
        "category": "vezir-piyonu",
        "title": "Lasker Tuzağı (Albin Karşı Gambiti)",
        "summary": "Siyah piyonu g1'de ATA terfi ettirerek şah çeker ve kazanır. Nadir bir alt terfi!",
        "keywords": [
          "lasker",
          "lasker tuzagi",
          "albin",
          "karsi gambit",
          "counter gambit",
          "alt terfi",
          "at terfi",
          "ata terfi",
          "underpromotion",
          "fxg1",
          "terfi",
          "son sira",
          "vezir degil at",
          "fb4+",
          "bb4+"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Vezir piyonu."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah merkezde."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir Gambiti."
          },
          {
            "san": "e5",
            "label": "2… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/ppp2ppp/8/3pp3/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "...e5!? Albin Karşı Gambiti."
          },
          {
            "san": "dxe5",
            "label": "3. ",
            "from": "d4",
            "to": "e5",
            "fen": "rnbqkbnr/ppp2ppp/8/3pP3/2P5/8/PP2PPPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz piyonu alıyor."
          },
          {
            "san": "d4",
            "label": "3… ",
            "from": "d5",
            "to": "d4",
            "fen": "rnbqkbnr/ppp2ppp/8/4P3/2Pp4/8/PP2PPPP/RNBQKBNR w KQkq - 0 4",
            "caption": "...d4: piyon beyazın içine giriyor."
          },
          {
            "san": "e3",
            "label": "4. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqkbnr/ppp2ppp/8/4P3/2Pp4/4P3/PP3PPP/RNBQKBNR b KQkq - 0 4",
            "caption": "e3? Doğal görünen ama hatalı bir hamle."
          },
          {
            "san": "Bb4+",
            "label": "4… ",
            "from": "f8",
            "to": "b4",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1bPp4/4P3/PP3PPP/RNBQKBNR w KQkq - 1 5",
            "caption": "...Fb4+!"
          },
          {
            "san": "Bd2",
            "label": "5. ",
            "from": "c1",
            "to": "d2",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1bPp4/4P3/PP1B1PPP/RN1QKBNR b KQkq - 2 5",
            "caption": "Fd2."
          },
          {
            "san": "dxe3",
            "label": "5… ",
            "from": "d4",
            "to": "e3",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1bP5/4p3/PP1B1PPP/RN1QKBNR w KQkq - 0 6",
            "caption": "...dxe3! Siyah fil vermeye hazır."
          },
          {
            "san": "Bxb4",
            "label": "6. ",
            "from": "d2",
            "to": "b4",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1BP5/4p3/PP3PPP/RN1QKBNR b KQkq - 0 6",
            "caption": "Fxb4?? Fil alındı."
          },
          {
            "san": "exf2+",
            "label": "6… ",
            "from": "e3",
            "to": "f2",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1BP5/8/PP3pPP/RN1QKBNR w KQkq - 0 7",
            "caption": "...exf2+ şah çekiyor."
          },
          {
            "san": "Ke2",
            "label": "7. ",
            "from": "e1",
            "to": "e2",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1BP5/8/PP2KpPP/RN1Q1BNR b kq - 1 7",
            "caption": "Şe2."
          },
          {
            "san": "fxg1=N+",
            "label": "7… ",
            "from": "f2",
            "to": "g1",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1BP5/8/PP2K1PP/RN1Q1BnR w kq - 0 8",
            "caption": "...fxg1=A+!! Vezir değil ATA terfi, çünkü şah çekiyor!"
          },
          {
            "san": "Ke1",
            "label": "8. ",
            "from": "e2",
            "to": "e1",
            "fen": "rnbqk1nr/ppp2ppp/8/4P3/1BP5/8/PP4PP/RN1QKBnR b kq - 1 8",
            "caption": "Şe1."
          },
          {
            "san": "Qh4+",
            "label": "8… ",
            "from": "d8",
            "to": "h4",
            "fen": "rnb1k1nr/ppp2ppp/8/4P3/1BP4q/8/PP4PP/RN1QKBnR w kq - 2 9",
            "caption": "...Vh4+ ve siyah saldırısı ezici."
          }
        ],
        "lesson": "Albin'de 4.e3? yerine 4.Af3 oyna. Terfide her zaman vezir en iyisi değildir!",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ENGLUND_TUZAGI_01",
        "category": "vezir-piyonu",
        "title": "Englund Gambiti Tuzağı",
        "summary": "1.d4 e5 sonrası beyaz b2'yi bırakırsa siyah vezir c1'de mat eder.",
        "keywords": [
          "englund",
          "englund gambiti",
          "ve7",
          "qe7",
          "vb4",
          "qb4",
          "vxb2",
          "qxb2",
          "vc1",
          "qc1",
          "b2 piyonu"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz d4."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "...e5?! Englund Gambiti: şüpheli ama tuzaklı."
          },
          {
            "san": "dxe5",
            "label": "2. ",
            "from": "d4",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4P3/8/8/PPP1PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz piyonu alıyor."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4P3/8/8/PPP1PPPP/RNBQKBNR w KQkq - 1 3",
            "caption": "...Ac6: e5'e baskı."
          },
          {
            "san": "Nf3",
            "label": "3. ",
            "from": "g1",
            "to": "f3",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4P3/8/5N2/PPP1PPPP/RNBQKB1R b KQkq - 2 3",
            "caption": "Af3 piyonu koruyor."
          },
          {
            "san": "Qe7",
            "label": "3… ",
            "from": "d8",
            "to": "e7",
            "fen": "r1b1kbnr/ppppqppp/2n5/4P3/8/5N2/PPP1PPPP/RNBQKB1R w KQkq - 3 4",
            "caption": "...Ve7: vezir e5'e bakıyor."
          },
          {
            "san": "Bf4",
            "label": "4. ",
            "from": "c1",
            "to": "f4",
            "fen": "r1b1kbnr/ppppqppp/2n5/4P3/5B2/5N2/PPP1PPPP/RN1QKB1R b KQkq - 4 4",
            "caption": "Ff4 de koruyor."
          },
          {
            "san": "Qb4+",
            "label": "4… ",
            "from": "e7",
            "to": "b4",
            "fen": "r1b1kbnr/pppp1ppp/2n5/4P3/1q3B2/5N2/PPP1PPPP/RN1QKB1R w KQkq - 5 5",
            "caption": "...Vb4+! Çatal: şah ve b2."
          },
          {
            "san": "Bd2",
            "label": "5. ",
            "from": "f4",
            "to": "d2",
            "fen": "r1b1kbnr/pppp1ppp/2n5/4P3/1q6/5N2/PPPBPPPP/RN1QKB1R b KQkq - 6 5",
            "caption": "Fd2."
          },
          {
            "san": "Qxb2",
            "label": "5… ",
            "from": "b4",
            "to": "b2",
            "fen": "r1b1kbnr/pppp1ppp/2n5/4P3/8/5N2/PqPBPPPP/RN1QKB1R w KQkq - 0 6",
            "caption": "...Vxb2: kale tehdidi."
          },
          {
            "san": "Bc3",
            "label": "6. ",
            "from": "d2",
            "to": "c3",
            "fen": "r1b1kbnr/pppp1ppp/2n5/4P3/8/2B2N2/PqP1PPPP/RN1QKB1R b KQkq - 1 6",
            "caption": "Fc3? Doğal ama hatalı."
          },
          {
            "san": "Bb4",
            "label": "6… ",
            "from": "f8",
            "to": "b4",
            "fen": "r1b1k1nr/pppp1ppp/2n5/4P3/1b6/2B2N2/PqP1PPPP/RN1QKB1R w KQkq - 2 7",
            "caption": "...Fb4! Çivi."
          },
          {
            "san": "Qd2",
            "label": "7. ",
            "from": "d1",
            "to": "d2",
            "fen": "r1b1k1nr/pppp1ppp/2n5/4P3/1b6/2B2N2/PqPQPPPP/RN2KB1R b KQkq - 3 7",
            "caption": "Vd2??"
          },
          {
            "san": "Bxc3",
            "label": "7… ",
            "from": "b4",
            "to": "c3",
            "fen": "r1b1k1nr/pppp1ppp/2n5/4P3/8/2b2N2/PqPQPPPP/RN2KB1R w KQkq - 0 8",
            "caption": "...Fxc3!"
          },
          {
            "san": "Qxc3",
            "label": "8. ",
            "from": "d2",
            "to": "c3",
            "fen": "r1b1k1nr/pppp1ppp/2n5/4P3/8/2Q2N2/PqP1PPPP/RN2KB1R b KQkq - 0 8",
            "caption": "Vxc3."
          },
          {
            "san": "Qc1#",
            "label": "8… ",
            "from": "b2",
            "to": "c1",
            "fen": "r1b1k1nr/pppp1ppp/2n5/4P3/8/2Q2N2/P1P1PPPP/RNq1KB1R w KQkq - 1 9",
            "caption": "...Vc1#! Kale ve şah aynı hatta kaldı."
          }
        ],
        "lesson": "Englund'da beyaz için en güvenli yol 5.Vd2 veya 5.Ac3 ile sakin gelişmektir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "NUH_GEMISI_01",
        "category": "ispanyol",
        "title": "Nuh'un Gemisi Tuzağı (Noah's Ark)",
        "summary": "İspanyol'da b3'teki beyaz fil ...c5-c4 piyon zinciriyle hapsedilir.",
        "keywords": [
          "nuh",
          "nuhun gemisi",
          "noah",
          "noahs ark",
          "fil hapsi",
          "fil kapani",
          "hapsolan fil",
          "haps",
          "fb3",
          "bb3",
          "a6 b5",
          "c5 c4",
          "piyon zinciri"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah e5."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişiyor."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah koruyor."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol (Ruy Lopez)!"
          },
          {
            "san": "a6",
            "label": "3… ",
            "from": "a7",
            "to": "a6",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
            "caption": "...a6: fili soruyor."
          },
          {
            "san": "Ba4",
            "label": "4. ",
            "from": "b5",
            "to": "a4",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 4",
            "caption": "Fa4."
          },
          {
            "san": "d6",
            "label": "4… ",
            "from": "d7",
            "to": "d6",
            "fen": "r1bqkbnr/1pp2ppp/p1np4/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 5",
            "caption": "...d6: Steinitz savunması."
          },
          {
            "san": "d4",
            "label": "5. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkbnr/1pp2ppp/p1np4/4p3/B2PP3/5N2/PPP2PPP/RNBQK2R b KQkq - 0 5",
            "caption": "d4: merkezi açıyor."
          },
          {
            "san": "b5",
            "label": "5… ",
            "from": "b7",
            "to": "b5",
            "fen": "r1bqkbnr/2p2ppp/p1np4/1p2p3/B2PP3/5N2/PPP2PPP/RNBQK2R w KQkq - 0 6",
            "caption": "...b5: fili kovalamaya devam."
          },
          {
            "san": "Bb3",
            "label": "6. ",
            "from": "a4",
            "to": "b3",
            "fen": "r1bqkbnr/2p2ppp/p1np4/1p2p3/3PP3/1B3N2/PPP2PPP/RNBQK2R b KQkq - 1 6",
            "caption": "Fb3."
          },
          {
            "san": "Nxd4",
            "label": "6… ",
            "from": "c6",
            "to": "d4",
            "fen": "r1bqkbnr/2p2ppp/p2p4/1p2p3/3nP3/1B3N2/PPP2PPP/RNBQK2R w KQkq - 0 7",
            "caption": "...Axd4!"
          },
          {
            "san": "Nxd4",
            "label": "7. ",
            "from": "f3",
            "to": "d4",
            "fen": "r1bqkbnr/2p2ppp/p2p4/1p2p3/3NP3/1B6/PPP2PPP/RNBQK2R b KQkq - 0 7",
            "caption": "Axd4."
          },
          {
            "san": "exd4",
            "label": "7… ",
            "from": "e5",
            "to": "d4",
            "fen": "r1bqkbnr/2p2ppp/p2p4/1p6/3pP3/1B6/PPP2PPP/RNBQK2R w KQkq - 0 8",
            "caption": "...exd4."
          },
          {
            "san": "Qxd4",
            "label": "8. ",
            "from": "d1",
            "to": "d4",
            "fen": "r1bqkbnr/2p2ppp/p2p4/1p6/3QP3/1B6/PPP2PPP/RNB1K2R b KQkq - 0 8",
            "caption": "Vxd4?? Piyonu vezirle aldı."
          },
          {
            "san": "c5",
            "label": "8… ",
            "from": "c7",
            "to": "c5",
            "fen": "r1bqkbnr/5ppp/p2p4/1pp5/3QP3/1B6/PPP2PPP/RNB1K2R w KQkq - 0 9",
            "caption": "...c5! Vezir kovalanıyor."
          },
          {
            "san": "Qd5",
            "label": "9. ",
            "from": "d4",
            "to": "d5",
            "fen": "r1bqkbnr/5ppp/p2p4/1ppQ4/4P3/1B6/PPP2PPP/RNB1K2R b KQkq - 1 9",
            "caption": "Vd5."
          },
          {
            "san": "Be6",
            "label": "9… ",
            "from": "c8",
            "to": "e6",
            "fen": "r2qkbnr/5ppp/p2pb3/1ppQ4/4P3/1B6/PPP2PPP/RNB1K2R w KQkq - 2 10",
            "caption": "...Fe6 tempo kazanıyor."
          },
          {
            "san": "Qc6+",
            "label": "10. ",
            "from": "d5",
            "to": "c6",
            "fen": "r2qkbnr/5ppp/p1Qpb3/1pp5/4P3/1B6/PPP2PPP/RNB1K2R b KQkq - 3 10",
            "caption": "Vc6+."
          },
          {
            "san": "Bd7",
            "label": "10… ",
            "from": "e6",
            "to": "d7",
            "fen": "r2qkbnr/3b1ppp/p1Qp4/1pp5/4P3/1B6/PPP2PPP/RNB1K2R w KQkq - 4 11",
            "caption": "...Fd7."
          },
          {
            "san": "Qd5",
            "label": "11. ",
            "from": "c6",
            "to": "d5",
            "fen": "r2qkbnr/3b1ppp/p2p4/1ppQ4/4P3/1B6/PPP2PPP/RNB1K2R b KQkq - 5 11",
            "caption": "Vd5."
          },
          {
            "san": "c4",
            "label": "11… ",
            "from": "c5",
            "to": "c4",
            "fen": "r2qkbnr/3b1ppp/p2p4/1p1Q4/2p1P3/1B6/PPP2PPP/RNB1K2R w KQkq - 0 12",
            "caption": "...c4! Fil a2-b3'te hapsoldu. Nuh'un gemisi kapandı!"
          }
        ],
        "lesson": "İspanyol'da filini b3'te bırakırken ...a6-b5-c5-c4 piyon zincirine dikkat et.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "OLTA_TUZAGI_01",
        "category": "ispanyol",
        "title": "Olta Tuzağı (Fishing Pole)",
        "summary": "Siyah g4'e atını yem olarak koyar; hxg4 alınırsa h-hattı açılır ve mat gelir.",
        "keywords": [
          "olta",
          "olta tuzagi",
          "fishing pole",
          "fishing",
          "ag4",
          "ng4",
          "h5",
          "h hatti",
          "h sutunu",
          "h piyonu",
          "rok h",
          "hxg4",
          "at yemi",
          "vh4 h2"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah e5."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah at."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "...Af6: Berlin."
          },
          {
            "san": "O-O",
            "label": "4. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 5 4",
            "caption": "Kısa rok."
          },
          {
            "san": "Ng4",
            "label": "4… ",
            "from": "f6",
            "to": "g4",
            "fen": "r1bqkb1r/pppp1ppp/2n5/1B2p3/4P1n1/5N2/PPPP1PPP/RNBQ1RK1 w kq - 6 5",
            "caption": "...Ag4!? Olta atıldı."
          },
          {
            "san": "h3",
            "label": "5. ",
            "from": "h2",
            "to": "h3",
            "fen": "r1bqkb1r/pppp1ppp/2n5/1B2p3/4P1n1/5N1P/PPPP1PP1/RNBQ1RK1 b kq - 0 5",
            "caption": "h3: 'At nereye gidiyor?'"
          },
          {
            "san": "h5",
            "label": "5… ",
            "from": "h7",
            "to": "h5",
            "fen": "r1bqkb1r/pppp1pp1/2n5/1B2p2p/4P1n1/5N1P/PPPP1PP1/RNBQ1RK1 w kq - 0 6",
            "caption": "...h5!! At bırakılıyor!"
          },
          {
            "san": "hxg4",
            "label": "6. ",
            "from": "h3",
            "to": "g4",
            "fen": "r1bqkb1r/pppp1pp1/2n5/1B2p2p/4P1P1/5N2/PPPP1PP1/RNBQ1RK1 b kq - 0 6",
            "caption": "hxg4?? Yem yutuldu."
          },
          {
            "san": "hxg4",
            "label": "6… ",
            "from": "h5",
            "to": "g4",
            "fen": "r1bqkb1r/pppp1pp1/2n5/1B2p3/4P1p1/5N2/PPPP1PP1/RNBQ1RK1 w kq - 0 7",
            "caption": "...hxg4: h-hattı açıldı, kale h8'de bekliyor."
          },
          {
            "san": "Ne1",
            "label": "7. ",
            "from": "f3",
            "to": "e1",
            "fen": "r1bqkb1r/pppp1pp1/2n5/1B2p3/4P1p1/8/PPPP1PP1/RNBQNRK1 b kq - 1 7",
            "caption": "Ae1: g4 tehdidinden kaçış."
          },
          {
            "san": "Qh4",
            "label": "7… ",
            "from": "d8",
            "to": "h4",
            "fen": "r1b1kb1r/pppp1pp1/2n5/1B2p3/4P1pq/8/PPPP1PP1/RNBQNRK1 w kq - 2 8",
            "caption": "...Vh4: h2 tehdidi."
          },
          {
            "san": "f3",
            "label": "8. ",
            "from": "f2",
            "to": "f3",
            "fen": "r1b1kb1r/pppp1pp1/2n5/1B2p3/4P1pq/5P2/PPPP2P1/RNBQNRK1 b kq - 0 8",
            "caption": "f3: şaha nefes vermek istiyor."
          },
          {
            "san": "g3",
            "label": "8… ",
            "from": "g4",
            "to": "g3",
            "fen": "r1b1kb1r/pppp1pp1/2n5/1B2p3/4P2q/5Pp1/PPPP2P1/RNBQNRK1 w kq - 0 9",
            "caption": "...g3! Vh2# tehdidi durdurulamıyor."
          }
        ],
        "lesson": "Rok yapılmış şahın önünde açılan h-hattı ölümcüldür. Olta atını almak yerine Te1 veya c3 oyna.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "MORTIMER_TUZAGI_01",
        "category": "ispanyol",
        "title": "Mortimer Tuzağı",
        "summary": "Siyah ...Ae7 ile e5'i bırakır; Axe5? sonrası ...c6 ve ...Va5+ çatalı kazanır.",
        "keywords": [
          "mortimer",
          "mortimer tuzagi",
          "ae7",
          "ne7",
          "va5+",
          "qa5+",
          "va5",
          "qa5",
          "c6 fil",
          "berlin d3",
          "catal"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Açık oyun."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah e5."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah at."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "...Af6: Berlin."
          },
          {
            "san": "d3",
            "label": "4. ",
            "from": "d2",
            "to": "d3",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/3P1N2/PPP2PPP/RNBQK2R b KQkq - 0 4",
            "caption": "d3: sakin."
          },
          {
            "san": "Ne7",
            "label": "4… ",
            "from": "c6",
            "to": "e7",
            "fen": "r1bqkb1r/ppppnppp/5n2/1B2p3/4P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 1 5",
            "caption": "...Ae7!? e5 yalnız bırakıldı. Bu bir davet."
          },
          {
            "san": "Nxe5",
            "label": "5. ",
            "from": "f3",
            "to": "e5",
            "fen": "r1bqkb1r/ppppnppp/5n2/1B2N3/4P3/3P4/PPP2PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Axe5? Davet kabul edildi."
          },
          {
            "san": "c6",
            "label": "5… ",
            "from": "c7",
            "to": "c6",
            "fen": "r1bqkb1r/pp1pnppp/2p2n2/1B2N3/4P3/3P4/PPP2PPP/RNBQK2R w KQkq - 0 6",
            "caption": "...c6! Fil kovalanıyor."
          },
          {
            "san": "Ba4",
            "label": "6. ",
            "from": "b5",
            "to": "a4",
            "fen": "r1bqkb1r/pp1pnppp/2p2n2/4N3/B3P3/3P4/PPP2PPP/RNBQK2R b KQkq - 1 6",
            "caption": "Fa4."
          },
          {
            "san": "Qa5+",
            "label": "6… ",
            "from": "d8",
            "to": "a5",
            "fen": "r1b1kb1r/pp1pnppp/2p2n2/q3N3/B3P3/3P4/PPP2PPP/RNBQK2R w KQkq - 2 7",
            "caption": "...Va5+! Çatal: şah ve e5'teki at."
          },
          {
            "san": "c3",
            "label": "7. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1b1kb1r/pp1pnppp/2p2n2/q3N3/B3P3/2PP4/PP3PPP/RNBQK2R b KQkq - 0 7",
            "caption": "c3."
          },
          {
            "san": "Qxe5",
            "label": "7… ",
            "from": "a5",
            "to": "e5",
            "fen": "r1b1kb1r/pp1pnppp/2p2n2/4q3/B3P3/2PP4/PP3PPP/RNBQK2R w KQkq - 0 8",
            "caption": "...Vxe5: siyah bir taş önde."
          }
        ],
        "lesson": "Çaprazlarda şah çeken vezir çatallarına dikkat et: a5-e1 çaprazı açıkken atı merkeze atma.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "SIBIRYA_TUZAGI_01",
        "category": "yari-acik",
        "title": "Sibirya Tuzağı (Smith-Morra)",
        "summary": "Smith-Morra Gambitinde beyaz h3?? oynarsa ...Ad4! ile vezir ya da mat kazanılır.",
        "keywords": [
          "sibirya",
          "siberian",
          "smith morra",
          "morra",
          "morra gambit",
          "ad4",
          "nd4",
          "vh2",
          "qh2",
          "h3 hatasi",
          "vc7",
          "qc7"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz e4."
          },
          {
            "san": "c5",
            "label": "1… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "...c5: Sicilya."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "d4."
          },
          {
            "san": "cxd4",
            "label": "2… ",
            "from": "c5",
            "to": "d4",
            "fen": "rnbqkbnr/pp1ppppp/8/8/3pP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "...cxd4."
          },
          {
            "san": "c3",
            "label": "3. ",
            "from": "c2",
            "to": "c3",
            "fen": "rnbqkbnr/pp1ppppp/8/8/3pP3/2P5/PP3PPP/RNBQKBNR b KQkq - 0 3",
            "caption": "c3: Smith-Morra Gambiti!"
          },
          {
            "san": "dxc3",
            "label": "3… ",
            "from": "d4",
            "to": "c3",
            "fen": "rnbqkbnr/pp1ppppp/8/8/4P3/2p5/PP3PPP/RNBQKBNR w KQkq - 0 4",
            "caption": "...dxc3: gambit kabul."
          },
          {
            "san": "Nxc3",
            "label": "4. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pp1ppppp/8/8/4P3/2N5/PP3PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "Axc3: hızlı gelişim."
          },
          {
            "san": "Nc6",
            "label": "4… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pp1ppppp/2n5/8/4P3/2N5/PP3PPP/R1BQKBNR w KQkq - 1 5",
            "caption": "...Ac6."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "r1bqkbnr/pp1ppppp/2n5/8/4P3/2N2N2/PP3PPP/R1BQKB1R b KQkq - 2 5",
            "caption": "Af3."
          },
          {
            "san": "e6",
            "label": "5… ",
            "from": "e7",
            "to": "e6",
            "fen": "r1bqkbnr/pp1p1ppp/2n1p3/8/4P3/2N2N2/PP3PPP/R1BQKB1R w KQkq - 0 6",
            "caption": "...e6."
          },
          {
            "san": "Bc4",
            "label": "6. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pp1p1ppp/2n1p3/8/2B1P3/2N2N2/PP3PPP/R1BQK2R b KQkq - 1 6",
            "caption": "Fc4."
          },
          {
            "san": "Qc7",
            "label": "6… ",
            "from": "d8",
            "to": "c7",
            "fen": "r1b1kbnr/ppqp1ppp/2n1p3/8/2B1P3/2N2N2/PP3PPP/R1BQK2R w KQkq - 2 7",
            "caption": "...Vc7: vezir h2'ye bakan çaprazda."
          },
          {
            "san": "O-O",
            "label": "7. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1b1kbnr/ppqp1ppp/2n1p3/8/2B1P3/2N2N2/PP3PPP/R1BQ1RK1 b kq - 3 7",
            "caption": "Rok."
          },
          {
            "san": "Nf6",
            "label": "7… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1b1kb1r/ppqp1ppp/2n1pn2/8/2B1P3/2N2N2/PP3PPP/R1BQ1RK1 w kq - 4 8",
            "caption": "...Af6."
          },
          {
            "san": "Qe2",
            "label": "8. ",
            "from": "d1",
            "to": "e2",
            "fen": "r1b1kb1r/ppqp1ppp/2n1pn2/8/2B1P3/2N2N2/PP2QPPP/R1B2RK1 b kq - 5 8",
            "caption": "Ve2."
          },
          {
            "san": "Ng4",
            "label": "8… ",
            "from": "f6",
            "to": "g4",
            "fen": "r1b1kb1r/ppqp1ppp/2n1p3/8/2B1P1n1/2N2N2/PP2QPPP/R1B2RK1 w kq - 6 9",
            "caption": "...Ag4!? h2'ye ikinci saldırgan."
          },
          {
            "san": "h3",
            "label": "9. ",
            "from": "h2",
            "to": "h3",
            "fen": "r1b1kb1r/ppqp1ppp/2n1p3/8/2B1P1n1/2N2N1P/PP2QPP1/R1B2RK1 b kq - 0 9",
            "caption": "h3?? Atı kovalamak istedi..."
          },
          {
            "san": "Nd4",
            "label": "9… ",
            "from": "c6",
            "to": "d4",
            "fen": "r1b1kb1r/ppqp1ppp/4p3/8/2BnP1n1/2N2N1P/PP2QPP1/R1B2RK1 w kq - 1 10",
            "caption": "...Ad4!! Vezir saldırı altında."
          },
          {
            "san": "Nxd4",
            "label": "10. ",
            "from": "f3",
            "to": "d4",
            "fen": "r1b1kb1r/ppqp1ppp/4p3/8/2BNP1n1/2N4P/PP2QPP1/R1B2RK1 b kq - 0 10",
            "caption": "Axd4??"
          },
          {
            "san": "Qh2#",
            "label": "10… ",
            "from": "c7",
            "to": "h2",
            "fen": "r1b1kb1r/pp1p1ppp/4p3/8/2BNP1n1/2N4P/PP2QPPq/R1B2RK1 w kq - 1 11",
            "caption": "...Vh2#! Sibirya soğuğu."
          }
        ],
        "lesson": "Rakibin vezir ve atı h2'ye bakıyorsa h3 ile atı kovalamadan önce tüm tehditleri say.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "MAGNUS_SMITH_01",
        "category": "yari-acik",
        "title": "Magnus Smith Tuzağı",
        "summary": "Sicilya'da beyaz e5 ile merkezi patlatır; ...dxe5?? sonrası Fxf7+ ile siyah vezir düşer.",
        "keywords": [
          "magnus smith",
          "magnus",
          "sozin",
          "fc4 g6",
          "bc4 g6",
          "dragon fc4",
          "e5 dxe5",
          "fxf7+",
          "bxf7+",
          "vxd8",
          "qxd8"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "e4."
          },
          {
            "san": "c5",
            "label": "1… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "...c5: Sicilya."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "Af3."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "...d6."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "d4."
          },
          {
            "san": "cxd4",
            "label": "3… ",
            "from": "c5",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3pP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "...cxd4."
          },
          {
            "san": "Nxd4",
            "label": "4. ",
            "from": "f3",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3NP3/8/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Axd4."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/8/PPP2PPP/RNBQKB1R w KQkq - 1 5",
            "caption": "...Af6."
          },
          {
            "san": "Nc3",
            "label": "5. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R b KQkq - 2 5",
            "caption": "Ac3."
          },
          {
            "san": "Nc6",
            "label": "5… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkb1r/pp2pppp/2np1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 3 6",
            "caption": "...Ac6."
          },
          {
            "san": "Bc4",
            "label": "6. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkb1r/pp2pppp/2np1n2/8/2BNP3/2N5/PPP2PPP/R1BQK2R b KQkq - 4 6",
            "caption": "Fc4: Sozin tarzı."
          },
          {
            "san": "g6",
            "label": "6… ",
            "from": "g7",
            "to": "g6",
            "fen": "r1bqkb1r/pp2pp1p/2np1np1/8/2BNP3/2N5/PPP2PPP/R1BQK2R w KQkq - 0 7",
            "caption": "...g6?! Ejder kurulumu, ama burada riskli."
          },
          {
            "san": "Nxc6",
            "label": "7. ",
            "from": "d4",
            "to": "c6",
            "fen": "r1bqkb1r/pp2pp1p/2Np1np1/8/2B1P3/2N5/PPP2PPP/R1BQK2R b KQkq - 0 7",
            "caption": "Axc6."
          },
          {
            "san": "bxc6",
            "label": "7… ",
            "from": "b7",
            "to": "c6",
            "fen": "r1bqkb1r/p3pp1p/2pp1np1/8/2B1P3/2N5/PPP2PPP/R1BQK2R w KQkq - 0 8",
            "caption": "...bxc6."
          },
          {
            "san": "e5",
            "label": "8. ",
            "from": "e4",
            "to": "e5",
            "fen": "r1bqkb1r/p3pp1p/2pp1np1/4P3/2B5/2N5/PPP2PPP/R1BQK2R b KQkq - 0 8",
            "caption": "e5! Merkez patlıyor."
          },
          {
            "san": "dxe5",
            "label": "8… ",
            "from": "d6",
            "to": "e5",
            "fen": "r1bqkb1r/p3pp1p/2p2np1/4p3/2B5/2N5/PPP2PPP/R1BQK2R w KQkq - 0 9",
            "caption": "...dxe5?? d-hattı açıldı."
          },
          {
            "san": "Bxf7+",
            "label": "9. ",
            "from": "c4",
            "to": "f7",
            "fen": "r1bqkb1r/p3pB1p/2p2np1/4p3/8/2N5/PPP2PPP/R1BQK2R b KQkq - 0 9",
            "caption": "Fxf7+! Şah çekiyor."
          },
          {
            "san": "Kxf7",
            "label": "9… ",
            "from": "e8",
            "to": "f7",
            "fen": "r1bq1b1r/p3pk1p/2p2np1/4p3/8/2N5/PPP2PPP/R1BQK2R w KQ - 0 10",
            "caption": "...Şxf7."
          },
          {
            "san": "Qxd8",
            "label": "10. ",
            "from": "d1",
            "to": "d8",
            "fen": "r1bQ1b1r/p3pk1p/2p2np1/4p3/8/2N5/PPP2PPP/R1B1K2R b KQ - 0 10",
            "caption": "Vxd8: vezir düştü."
          }
        ],
        "lesson": "Sicilya'da Fc4 varken ...g6 sonrası e5 hamlesine ...dxe5 ile cevap verme.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "CARO_BOGULMUS_01",
        "category": "yari-acik",
        "title": "Caro-Kann Boğulmuş Mat Tuzağı",
        "summary": "Caro-Kann'da siyah ...Agf6?? oynarsa beyaz at d6'da boğulmuş mat yapar.",
        "keywords": [
          "bogulmus mat",
          "bogulmus",
          "smothered",
          "smothered mate",
          "ad6",
          "nd6",
          "ad6#",
          "nd6#",
          "agf6",
          "ngf6",
          "caro tuzagi"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "e4."
          },
          {
            "san": "c6",
            "label": "1… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "...c6: Caro-Kann."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "d4."
          },
          {
            "san": "d5",
            "label": "2… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "...d5."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Ac3."
          },
          {
            "san": "dxe4",
            "label": "3… ",
            "from": "d5",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3Pp3/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 4",
            "caption": "...dxe4."
          },
          {
            "san": "Nxe4",
            "label": "4. ",
            "from": "c3",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3PN3/8/PPP2PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "Axe4."
          },
          {
            "san": "Nd7",
            "label": "4… ",
            "from": "b8",
            "to": "d7",
            "fen": "r1bqkbnr/pp1npppp/2p5/8/3PN3/8/PPP2PPP/R1BQKBNR w KQkq - 1 5",
            "caption": "...Ad7."
          },
          {
            "san": "Qe2",
            "label": "5. ",
            "from": "d1",
            "to": "e2",
            "fen": "r1bqkbnr/pp1npppp/2p5/8/3PN3/8/PPP1QPPP/R1B1KBNR b KQkq - 2 5",
            "caption": "Ve2!? Masum görünen, tuzak kuran bir hamle."
          },
          {
            "san": "Ngf6",
            "label": "5… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pp1npppp/2p2n2/8/3PN3/8/PPP1QPPP/R1B1KBNR w KQkq - 3 6",
            "caption": "...Agf6?? Doğal gelişim hamlesi..."
          },
          {
            "san": "Nd6#",
            "label": "6. ",
            "from": "e4",
            "to": "d6",
            "fen": "r1bqkb1r/pp1npppp/2pN1n2/8/3P4/8/PPP1QPPP/R1B1KBNR b KQkq - 4 6",
            "caption": "Ad6#! e7 piyonu çivili, şah kendi taşlarıyla boğuldu."
          }
        ],
        "lesson": "Kendi şahının etrafını taşlarınla kapatma. Ve2 varken e7 piyonu çivilidir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ITALYAN_ACILIS_01",
        "category": "acik-oyunlar",
        "title": "İtalyan Açılışı (Giuoco Piano)",
        "summary": "En klasik açılışlardan: filler c4 ve c5'te f7/f2 karelerine bakar, iki taraf da sakin bir gelişim kurar.",
        "keywords": [
          "giuoco piano",
          "sakin oyun",
          "piano",
          "italyan acilisi",
          "italyan acilis",
          "c3 d3",
          "fc5",
          "bc5"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar ve fil ile vezirin yolunu açar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir, merkezde eşit pay."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5 piyonuna saldırır ve şah kanadını geliştirir."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i atla korur."
          },
          {
            "san": "Bc4",
            "label": "3. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İtalyan fili: zayıf f7 karesine nişan alır."
          },
          {
            "san": "Bc5",
            "label": "3… ",
            "from": "f8",
            "to": "c5",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "Siyah aynısını yapar, fili f2'ye bakar."
          },
          {
            "san": "c3",
            "label": "4. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/2P2N2/PP1P1PPP/RNBQK2R b KQkq - 0 4",
            "caption": "Beyaz d4 ile merkezi büyütmeye hazırlanır."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2P2N2/PP1P1PPP/RNBQK2R w KQkq - 1 5",
            "caption": "Siyah e4 piyonuna baskı kurar."
          },
          {
            "san": "d3",
            "label": "5. ",
            "from": "d2",
            "to": "d3",
            "fen": "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2PP1N2/PP3PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Sakin yol (Giuoco Pianissimo): e4 sağlam korunur."
          },
          {
            "san": "d6",
            "label": "5… ",
            "from": "d7",
            "to": "d6",
            "fen": "r1bqk2r/ppp2ppp/2np1n2/2b1p3/2B1P3/2PP1N2/PP3PPP/RNBQK2R w KQkq - 0 6",
            "caption": "Siyah da e5'i sağlamlaştırır."
          },
          {
            "san": "O-O",
            "label": "6. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqk2r/ppp2ppp/2np1n2/2b1p3/2B1P3/2PP1N2/PP3PPP/RNBQ1RK1 b kq - 1 6",
            "caption": "Beyaz şahını güvene alır."
          },
          {
            "san": "O-O",
            "label": "6… ",
            "from": "e8",
            "to": "g8",
            "fen": "r1bq1rk1/ppp2ppp/2np1n2/2b1p3/2B1P3/2PP1N2/PP3PPP/RNBQ1RK1 w - - 2 7",
            "caption": "Siyah da rok yapar; uzun bir manevra oyunu başlar."
          }
        ],
        "lesson": "Açılışta üç kural: merkeze piyon, hafif taşları geliştir, erken rok yap.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ISKOC_ACILIS_01",
        "category": "acik-oyunlar",
        "title": "İskoç Açılışı (Scotch)",
        "summary": "Beyaz üçüncü hamlede d4 ile merkezi hemen açar; açık ve taktik bir oyun çıkar.",
        "keywords": [
          "iskoc",
          "scotch",
          "iskoc acilisi",
          "e4 e5 d4",
          "nf3 nc6 d4",
          "af3 ac6 d4",
          "vf6",
          "qf6"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "İskoç: merkez hemen açılır."
          },
          {
            "san": "exd4",
            "label": "3… ",
            "from": "e5",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/8/3pP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "Siyah merkez piyonunu alır."
          },
          {
            "san": "Nxd4",
            "label": "4. ",
            "from": "f3",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/8/3NP3/8/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Beyaz piyonu atla geri alır, at merkezde güçlü."
          },
          {
            "san": "Bc5",
            "label": "4… ",
            "from": "f8",
            "to": "c5",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b5/3NP3/8/PPP2PPP/RNBQKB1R w KQkq - 1 5",
            "caption": "Siyah fil ile d4'teki ata baskı kurar."
          },
          {
            "san": "Be3",
            "label": "5. ",
            "from": "c1",
            "to": "e3",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b5/3NP3/4B3/PPP2PPP/RN1QKB1R b KQkq - 2 5",
            "caption": "Beyaz atı filiyle korur."
          },
          {
            "san": "Qf6",
            "label": "5… ",
            "from": "d8",
            "to": "f6",
            "fen": "r1b1k1nr/pppp1ppp/2n2q2/2b5/3NP3/4B3/PPP2PPP/RN1QKB1R w KQkq - 3 6",
            "caption": "Siyah d4'e üçüncü kez saldırır."
          },
          {
            "san": "c3",
            "label": "6. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1b1k1nr/pppp1ppp/2n2q2/2b5/3NP3/2P1B3/PP3PPP/RN1QKB1R b KQkq - 0 6",
            "caption": "Beyaz d4'ü piyonla da korur."
          },
          {
            "san": "Nge7",
            "label": "6… ",
            "from": "g8",
            "to": "e7",
            "fen": "r1b1k2r/ppppnppp/2n2q2/2b5/3NP3/2P1B3/PP3PPP/RN1QKB1R w KQkq - 1 7",
            "caption": "Siyah gelişimini tamamlıyor; dengeli ama keskin bir oyun."
          }
        ],
        "lesson": "Merkezi erken açarsan gelişimde öne geçmeye bak; açık oyunda tempo her şeydir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "PHILIDOR_ACILIS_01",
        "category": "acik-oyunlar",
        "title": "Philidor Savunması",
        "summary": "Siyah 2...d6 ile e5'i sağlam ama pasif biçimde korur; Beyaz alan üstünlüğü alır.",
        "keywords": [
          "philidor savunmasi",
          "philidor acilisi",
          "philidor defense",
          "e5 d6",
          "nbd7",
          "abd7",
          "hanham"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Philidor: e5 piyonla korunur, ama f8 fili içeride kalır."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Beyaz merkezde hemen baskı kurar."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp2ppp/3p1n2/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 1 4",
            "caption": "Siyah e4'e karşı saldırıyla cevap verir."
          },
          {
            "san": "Nc3",
            "label": "4. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/ppp2ppp/3p1n2/4p3/3PP3/2N2N2/PPP2PPP/R1BQKB1R b KQkq - 2 4",
            "caption": "Beyaz e4'ü korur ve gelişir."
          },
          {
            "san": "Nbd7",
            "label": "4… ",
            "from": "b8",
            "to": "d7",
            "fen": "r1bqkb1r/pppn1ppp/3p1n2/4p3/3PP3/2N2N2/PPP2PPP/R1BQKB1R w KQkq - 3 5",
            "caption": "Hanham sistemi: e5 ne pahasına olursa olsun tutulur."
          }
        ],
        "lesson": "Pasif ama sağlam açılışlarda alan azdır; taşları sabırla yerleştirmek gerekir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "DAMIANO_TUZAGI_01",
        "category": "acik-oyunlar",
        "title": "Damiano Savunması Tuzağı",
        "summary": "2...f6?? ile e5'i korumaya çalışan Siyah, Axe5! fedasından sonra kalesini kaybeder.",
        "keywords": [
          "damiano savunmasi",
          "damiano tuzagi",
          "damiano defense",
          "e5 f6",
          "nf3 f6",
          "af3 f6",
          "vxh8",
          "qxh8"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "f6",
            "label": "2… ",
            "from": "f7",
            "to": "f6",
            "fen": "rnbqkbnr/pppp2pp/5p2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Damiano: e5 piyonla korunuyor gibi, ama şahın çaprazı açıldı."
          },
          {
            "san": "Nxe5",
            "label": "3. ",
            "from": "f3",
            "to": "e5",
            "fen": "rnbqkbnr/pppp2pp/5p2/4N3/4P3/8/PPPP1PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "At feda! f6 piyonu atı alırsa h5'ten şah gelir."
          },
          {
            "san": "fxe5",
            "label": "3… ",
            "from": "f6",
            "to": "e5",
            "fen": "rnbqkbnr/pppp2pp/8/4p3/4P3/8/PPPP1PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "Siyah atı alır, bu hata."
          },
          {
            "san": "Qh5+",
            "label": "4. ",
            "from": "d1",
            "to": "h5",
            "fen": "rnbqkbnr/pppp2pp/8/4p2Q/4P3/8/PPPP1PPP/RNB1KB1R b KQkq - 1 4",
            "caption": "Vezir şah çeker: g6 ya da Şe7 dışında yol yok."
          },
          {
            "san": "g6",
            "label": "4… ",
            "from": "g7",
            "to": "g6",
            "fen": "rnbqkbnr/pppp3p/6p1/4p2Q/4P3/8/PPPP1PPP/RNB1KB1R w KQkq - 0 5",
            "caption": "Siyah araya piyon koyar."
          },
          {
            "san": "Qxe5+",
            "label": "5. ",
            "from": "h5",
            "to": "e5",
            "fen": "rnbqkbnr/pppp3p/6p1/4Q3/4P3/8/PPPP1PPP/RNB1KB1R b KQkq - 0 5",
            "caption": "Vezir şah çekerek e5'i alır ve h8 kalesine de bakar."
          },
          {
            "san": "Qe7",
            "label": "5… ",
            "from": "d8",
            "to": "e7",
            "fen": "rnb1kbnr/ppppq2p/6p1/4Q3/4P3/8/PPPP1PPP/RNB1KB1R w KQkq - 1 6",
            "caption": "Siyah şahı vezirle kapatır."
          },
          {
            "san": "Qxh8",
            "label": "6. ",
            "from": "e5",
            "to": "h8",
            "fen": "rnb1kbnQ/ppppq2p/6p1/8/4P3/8/PPPP1PPP/RNB1KB1R b KQq - 0 6",
            "caption": "Kale düştü; Beyaz bir kale ve piyon fazlası ile kazanır."
          }
        ],
        "lesson": "e5'i f6 ile koruma: şahın önündeki f piyonu açılınca h5-e8 çaprazı tehlikeye girer.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ISPANYOL_ANA_HAT_01",
        "category": "ispanyol",
        "title": "İspanyol Açılışı Ana Hattı (Kapalı İspanyol)",
        "summary": "Fb5 ile c6'daki at baskı altına alınır; Siyah a6-b5 ile fili geri iter ve kapalı, uzun bir oyun başlar.",
        "keywords": [
          "kapali ispanyol",
          "ispanyol ana hat",
          "morphy savunmasi",
          "closed ruy",
          "re1 b5",
          "ke1 b5",
          "c3 o o"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i atla korur."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol: e5'in koruyucusu c6 atına baskı."
          },
          {
            "san": "a6",
            "label": "3… ",
            "from": "a7",
            "to": "a6",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
            "caption": "Morphy savunması: fil soruya çekilir."
          },
          {
            "san": "Ba4",
            "label": "4. ",
            "from": "b5",
            "to": "a4",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 4",
            "caption": "Fil bağı korur."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 2 5",
            "caption": "Siyah e4'e saldırır."
          },
          {
            "san": "O-O",
            "label": "5. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 3 5",
            "caption": "Beyaz rok yapar, e4'ü taktikle korur."
          },
          {
            "san": "Be7",
            "label": "5… ",
            "from": "f8",
            "to": "e7",
            "fen": "r1bqk2r/1pppbppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQ1RK1 w kq - 4 6",
            "caption": "Kapalı İspanyol: Siyah sağlam gelişir."
          },
          {
            "san": "Re1",
            "label": "6. ",
            "from": "f1",
            "to": "e1",
            "fen": "r1bqk2r/1pppbppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQR1K1 b kq - 5 6",
            "caption": "Kale e4'ü korur."
          },
          {
            "san": "b5",
            "label": "6… ",
            "from": "b7",
            "to": "b5",
            "fen": "r1bqk2r/2ppbppp/p1n2n2/1p2p3/B3P3/5N2/PPPP1PPP/RNBQR1K1 w kq - 0 7",
            "caption": "Siyah fili geri iter."
          },
          {
            "san": "Bb3",
            "label": "7. ",
            "from": "a4",
            "to": "b3",
            "fen": "r1bqk2r/2ppbppp/p1n2n2/1p2p3/4P3/1B3N2/PPPP1PPP/RNBQR1K1 b kq - 1 7",
            "caption": "Fil a2-g8 çaprazına yerleşir."
          },
          {
            "san": "d6",
            "label": "7… ",
            "from": "d7",
            "to": "d6",
            "fen": "r1bqk2r/2p1bppp/p1np1n2/1p2p3/4P3/1B3N2/PPPP1PPP/RNBQR1K1 w kq - 0 8",
            "caption": "Siyah merkezi sağlamlaştırır."
          },
          {
            "san": "c3",
            "label": "8. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1bqk2r/2p1bppp/p1np1n2/1p2p3/4P3/1BP2N2/PP1P1PPP/RNBQR1K1 b kq - 0 8",
            "caption": "Beyaz d4'e hazırlanır ve fil için b3-c2 kaçış yolu açar."
          },
          {
            "san": "O-O",
            "label": "8… ",
            "from": "e8",
            "to": "g8",
            "fen": "r1bq1rk1/2p1bppp/p1np1n2/1p2p3/4P3/1BP2N2/PP1P1PPP/RNBQR1K1 w - - 1 9",
            "caption": "İki taraf da hazır: yüzlerce yıllık ana hat."
          }
        ],
        "lesson": "İspanyol'da Beyaz hızlı saldırı değil, uzun vadeli merkez baskısı kurar.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "BERLIN_SAVUNMASI_01",
        "category": "ispanyol",
        "title": "Berlin Savunması (Berlin Duvarı)",
        "summary": "Siyah 3...Af6 ile vezirleri erkenden değiştiren sağlam Berlin oyun sonuna gider.",
        "keywords": [
          "berlin savunmasi",
          "berlin duvari",
          "berlin wall",
          "berlin endgame",
          "berlin oyun sonu",
          "nxe4 d4",
          "axe4 d4",
          "vxd8",
          "qxd8+"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol açılışı."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "Berlin: a6 yerine e4'e karşı saldırı."
          },
          {
            "san": "O-O",
            "label": "4. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 5 4",
            "caption": "Beyaz e4'ü umursamadan rok yapar."
          },
          {
            "san": "Nxe4",
            "label": "4… ",
            "from": "f6",
            "to": "e4",
            "fen": "r1bqkb1r/pppp1ppp/2n5/1B2p3/4n3/5N2/PPPP1PPP/RNBQ1RK1 w kq - 0 5",
            "caption": "Siyah piyonu alır."
          },
          {
            "san": "d4",
            "label": "5. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkb1r/pppp1ppp/2n5/1B2p3/3Pn3/5N2/PPP2PPP/RNBQ1RK1 b kq - 0 5",
            "caption": "Beyaz merkezi açar, piyonu geri alacak."
          },
          {
            "san": "Nd6",
            "label": "5… ",
            "from": "e4",
            "to": "d6",
            "fen": "r1bqkb1r/pppp1ppp/2nn4/1B2p3/3P4/5N2/PPP2PPP/RNBQ1RK1 w kq - 1 6",
            "caption": "At geri çekilir ve b5 filine saldırır."
          },
          {
            "san": "Bxc6",
            "label": "6. ",
            "from": "b5",
            "to": "c6",
            "fen": "r1bqkb1r/pppp1ppp/2Bn4/4p3/3P4/5N2/PPP2PPP/RNBQ1RK1 b kq - 0 6",
            "caption": "Beyaz fili atla değiştirir."
          },
          {
            "san": "dxc6",
            "label": "6… ",
            "from": "d7",
            "to": "c6",
            "fen": "r1bqkb1r/ppp2ppp/2pn4/4p3/3P4/5N2/PPP2PPP/RNBQ1RK1 w kq - 0 7",
            "caption": "Siyah piyonla alır, filleri açılır."
          },
          {
            "san": "dxe5",
            "label": "7. ",
            "from": "d4",
            "to": "e5",
            "fen": "r1bqkb1r/ppp2ppp/2pn4/4P3/8/5N2/PPP2PPP/RNBQ1RK1 b kq - 0 7",
            "caption": "Beyaz piyonu geri alır."
          },
          {
            "san": "Nf5",
            "label": "7… ",
            "from": "d6",
            "to": "f5",
            "fen": "r1bqkb1r/ppp2ppp/2p5/4Pn2/8/5N2/PPP2PPP/RNBQ1RK1 w kq - 1 8",
            "caption": "At iyi bir kareye geçer."
          },
          {
            "san": "Qxd8+",
            "label": "8. ",
            "from": "d1",
            "to": "d8",
            "fen": "r1bQkb1r/ppp2ppp/2p5/4Pn2/8/5N2/PPP2PPP/RNB2RK1 b kq - 0 8",
            "caption": "Vezirler değişiyor."
          },
          {
            "san": "Kxd8",
            "label": "8… ",
            "from": "e8",
            "to": "d8",
            "fen": "r1bk1b1r/ppp2ppp/2p5/4Pn2/8/5N2/PPP2PPP/RNB2RK1 w - - 0 9",
            "caption": "Berlin duvarı: Siyah rok hakkını kaybetti ama çok sağlam bir oyun sonu kurdu."
          }
        ],
        "lesson": "Her açılış saldırı değildir: Berlin, vezirleri değiştirip sağlam bir oyun sonuna girer.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "TARRASCH_TUZAGI_01",
        "category": "ispanyol",
        "title": "Tarrasch Tuzağı (Açık İspanyol)",
        "summary": "Açık İspanyol'da 11...Vd7?? hatasından sonra Kxe4! ve Fxe6+ çivi ile Siyah veziri kaybeder.",
        "keywords": [
          "tarrasch tuzagi",
          "tarrasch",
          "acik ispanyol",
          "open ruy",
          "open spanish",
          "vd7",
          "qd7",
          "rxe4",
          "kxe4"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol açılışı."
          },
          {
            "san": "a6",
            "label": "3… ",
            "from": "a7",
            "to": "a6",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
            "caption": "Fil soruya çekilir."
          },
          {
            "san": "Ba4",
            "label": "4. ",
            "from": "b5",
            "to": "a4",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 4",
            "caption": "Fil bağı korur."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 2 5",
            "caption": "Siyah e4'e saldırır."
          },
          {
            "san": "O-O",
            "label": "5. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 3 5",
            "caption": "Beyaz rok yapar."
          },
          {
            "san": "Nxe4",
            "label": "5… ",
            "from": "f6",
            "to": "e4",
            "fen": "r1bqkb1r/1ppp1ppp/p1n5/4p3/B3n3/5N2/PPPP1PPP/RNBQ1RK1 w kq - 0 6",
            "caption": "Açık İspanyol: Siyah piyonu alır."
          },
          {
            "san": "d4",
            "label": "6. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkb1r/1ppp1ppp/p1n5/4p3/B2Pn3/5N2/PPP2PPP/RNBQ1RK1 b kq - 0 6",
            "caption": "Beyaz merkezi açar."
          },
          {
            "san": "b5",
            "label": "6… ",
            "from": "b7",
            "to": "b5",
            "fen": "r1bqkb1r/2pp1ppp/p1n5/1p2p3/B2Pn3/5N2/PPP2PPP/RNBQ1RK1 w kq - 0 7",
            "caption": "Siyah fili iter."
          },
          {
            "san": "Bb3",
            "label": "7. ",
            "from": "a4",
            "to": "b3",
            "fen": "r1bqkb1r/2pp1ppp/p1n5/1p2p3/3Pn3/1B3N2/PPP2PPP/RNBQ1RK1 b kq - 1 7",
            "caption": "Fil a2-g8 çaprazına döner."
          },
          {
            "san": "d5",
            "label": "7… ",
            "from": "d7",
            "to": "d5",
            "fen": "r1bqkb1r/2p2ppp/p1n5/1p1pp3/3Pn3/1B3N2/PPP2PPP/RNBQ1RK1 w kq - 0 8",
            "caption": "Siyah e4 atını destekler."
          },
          {
            "san": "dxe5",
            "label": "8. ",
            "from": "d4",
            "to": "e5",
            "fen": "r1bqkb1r/2p2ppp/p1n5/1p1pP3/4n3/1B3N2/PPP2PPP/RNBQ1RK1 b kq - 0 8",
            "caption": "Beyaz piyonu geri alır."
          },
          {
            "san": "Be6",
            "label": "8… ",
            "from": "c8",
            "to": "e6",
            "fen": "r2qkb1r/2p2ppp/p1n1b3/1p1pP3/4n3/1B3N2/PPP2PPP/RNBQ1RK1 w kq - 1 9",
            "caption": "Fil d5'i korur."
          },
          {
            "san": "c3",
            "label": "9. ",
            "from": "c2",
            "to": "c3",
            "fen": "r2qkb1r/2p2ppp/p1n1b3/1p1pP3/4n3/1BP2N2/PP3PPP/RNBQ1RK1 b kq - 0 9",
            "caption": "Beyaz fili için kaçış yolu açar."
          },
          {
            "san": "Be7",
            "label": "9… ",
            "from": "f8",
            "to": "e7",
            "fen": "r2qk2r/2p1bppp/p1n1b3/1p1pP3/4n3/1BP2N2/PP3PPP/RNBQ1RK1 w kq - 1 10",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Re1",
            "label": "10. ",
            "from": "f1",
            "to": "e1",
            "fen": "r2qk2r/2p1bppp/p1n1b3/1p1pP3/4n3/1BP2N2/PP3PPP/RNBQR1K1 b kq - 2 10",
            "caption": "Kale e4 atına bakar."
          },
          {
            "san": "O-O",
            "label": "10… ",
            "from": "e8",
            "to": "g8",
            "fen": "r2q1rk1/2p1bppp/p1n1b3/1p1pP3/4n3/1BP2N2/PP3PPP/RNBQR1K1 w - - 3 11",
            "caption": "Siyah rok yapar."
          },
          {
            "san": "Nd4",
            "label": "11. ",
            "from": "f3",
            "to": "d4",
            "fen": "r2q1rk1/2p1bppp/p1n1b3/1p1pP3/3Nn3/1BP5/PP3PPP/RNBQR1K1 b - - 4 11",
            "caption": "At e6 filine saldırır."
          },
          {
            "san": "Qd7",
            "label": "11… ",
            "from": "d8",
            "to": "d7",
            "fen": "r4rk1/2pqbppp/p1n1b3/1p1pP3/3Nn3/1BP5/PP3PPP/RNBQR1K1 w - - 5 12",
            "caption": "Hata! f7 açılırsa b3 fili e6'dan hem şaha hem d7 vezirine vurur."
          },
          {
            "san": "Nxe6",
            "label": "12. ",
            "from": "d4",
            "to": "e6",
            "fen": "r4rk1/2pqbppp/p1n1N3/1p1pP3/4n3/1BP5/PP3PPP/RNBQR1K1 b - - 0 12",
            "caption": "At fili alır."
          },
          {
            "san": "fxe6",
            "label": "12… ",
            "from": "f7",
            "to": "e6",
            "fen": "r4rk1/2pqb1pp/p1n1p3/1p1pP3/4n3/1BP5/PP3PPP/RNBQR1K1 w - - 0 13",
            "caption": "f piyonu alır, ama f7 boşaldı."
          },
          {
            "san": "Rxe4",
            "label": "13. ",
            "from": "e1",
            "to": "e4",
            "fen": "r4rk1/2pqb1pp/p1n1p3/1p1pP3/4R3/1BP5/PP3PPP/RNBQ2K1 b - - 0 13",
            "caption": "Kale atı alır: d5 piyonu kaleyi alırsa çapraz açılır."
          },
          {
            "san": "dxe4",
            "label": "13… ",
            "from": "d5",
            "to": "e4",
            "fen": "r4rk1/2pqb1pp/p1n1p3/1p2P3/4p3/1BP5/PP3PPP/RNBQ2K1 w - - 0 14",
            "caption": "Siyah kaleyi alır."
          },
          {
            "san": "Bxe6+",
            "label": "14. ",
            "from": "b3",
            "to": "e6",
            "fen": "r4rk1/2pqb1pp/p1n1B3/1p2P3/4p3/2P5/PP3PPP/RNBQ2K1 b - - 0 14",
            "caption": "Fil şah çeker ve aynı anda d7'deki veziri alır."
          }
        ],
        "lesson": "Şahın ve vezirin aynı çaprazda dizilmesi çivi ve çatal davetiyesidir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "MARSHALL_GAMBITI_01",
        "category": "ispanyol",
        "title": "Marshall Saldırısı (Marshall Gambiti)",
        "summary": "Kapalı İspanyol'da Siyah 8...d5 ile bir piyon feda eder ve Beyaz şaha hızlı bir saldırı kurar.",
        "keywords": [
          "marshall",
          "marshall gambiti",
          "marshall saldirisi",
          "marshall attack",
          "c3 d5",
          "nxe5 nxe5",
          "axe5 axe5"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "Bb5",
            "label": "3. ",
            "from": "f1",
            "to": "b5",
            "fen": "r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İspanyol açılışı."
          },
          {
            "san": "a6",
            "label": "3… ",
            "from": "a7",
            "to": "a6",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
            "caption": "Fil soruya çekilir."
          },
          {
            "san": "Ba4",
            "label": "4. ",
            "from": "b5",
            "to": "a4",
            "fen": "r1bqkbnr/1ppp1ppp/p1n5/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 4",
            "caption": "Fil bağı korur."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 2 5",
            "caption": "Siyah e4'e saldırır."
          },
          {
            "san": "O-O",
            "label": "5. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqkb1r/1ppp1ppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQ1RK1 b kq - 3 5",
            "caption": "Beyaz rok yapar."
          },
          {
            "san": "Be7",
            "label": "5… ",
            "from": "f8",
            "to": "e7",
            "fen": "r1bqk2r/1pppbppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQ1RK1 w kq - 4 6",
            "caption": "Kapalı İspanyol."
          },
          {
            "san": "Re1",
            "label": "6. ",
            "from": "f1",
            "to": "e1",
            "fen": "r1bqk2r/1pppbppp/p1n2n2/4p3/B3P3/5N2/PPPP1PPP/RNBQR1K1 b kq - 5 6",
            "caption": "Kale e4'ü korur."
          },
          {
            "san": "b5",
            "label": "6… ",
            "from": "b7",
            "to": "b5",
            "fen": "r1bqk2r/2ppbppp/p1n2n2/1p2p3/B3P3/5N2/PPPP1PPP/RNBQR1K1 w kq - 0 7",
            "caption": "Siyah fili iter."
          },
          {
            "san": "Bb3",
            "label": "7. ",
            "from": "a4",
            "to": "b3",
            "fen": "r1bqk2r/2ppbppp/p1n2n2/1p2p3/4P3/1B3N2/PPPP1PPP/RNBQR1K1 b kq - 1 7",
            "caption": "Fil geri çekilir."
          },
          {
            "san": "O-O",
            "label": "7… ",
            "from": "e8",
            "to": "g8",
            "fen": "r1bq1rk1/2ppbppp/p1n2n2/1p2p3/4P3/1B3N2/PPPP1PPP/RNBQR1K1 w - - 2 8",
            "caption": "Siyah rok yapar."
          },
          {
            "san": "c3",
            "label": "8. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1bq1rk1/2ppbppp/p1n2n2/1p2p3/4P3/1BP2N2/PP1P1PPP/RNBQR1K1 b - - 0 8",
            "caption": "Beyaz d4'e hazırlanıyor."
          },
          {
            "san": "d5",
            "label": "8… ",
            "from": "d7",
            "to": "d5",
            "fen": "r1bq1rk1/2p1bppp/p1n2n2/1p1pp3/4P3/1BP2N2/PP1P1PPP/RNBQR1K1 w - - 0 9",
            "caption": "Marshall gambiti: Siyah bir piyon feda eder."
          },
          {
            "san": "exd5",
            "label": "9. ",
            "from": "e4",
            "to": "d5",
            "fen": "r1bq1rk1/2p1bppp/p1n2n2/1p1Pp3/8/1BP2N2/PP1P1PPP/RNBQR1K1 b - - 0 9",
            "caption": "Beyaz feda edilen piyonu alır."
          },
          {
            "san": "Nxd5",
            "label": "9… ",
            "from": "f6",
            "to": "d5",
            "fen": "r1bq1rk1/2p1bppp/p1n5/1p1np3/8/1BP2N2/PP1P1PPP/RNBQR1K1 w - - 0 10",
            "caption": "At merkeze gelir."
          },
          {
            "san": "Nxe5",
            "label": "10. ",
            "from": "f3",
            "to": "e5",
            "fen": "r1bq1rk1/2p1bppp/p1n5/1p1nN3/8/1BP5/PP1P1PPP/RNBQR1K1 b - - 0 10",
            "caption": "Beyaz e5'i de alır, artık bir piyon önde."
          },
          {
            "san": "Nxe5",
            "label": "10… ",
            "from": "c6",
            "to": "e5",
            "fen": "r1bq1rk1/2p1bppp/p7/1p1nn3/8/1BP5/PP1P1PPP/RNBQR1K1 w - - 0 11",
            "caption": "Atlar değişir."
          },
          {
            "san": "Rxe5",
            "label": "11. ",
            "from": "e1",
            "to": "e5",
            "fen": "r1bq1rk1/2p1bppp/p7/1p1nR3/8/1BP5/PP1P1PPP/RNBQ2K1 b - - 0 11",
            "caption": "Kale atı geri alır."
          },
          {
            "san": "c6",
            "label": "11… ",
            "from": "c7",
            "to": "c6",
            "fen": "r1bq1rk1/4bppp/p1p5/1p1nR3/8/1BP5/PP1P1PPP/RNBQ2K1 w - - 0 12",
            "caption": "Siyah sağlam kalır; ardından Fd6 ve Vh4 ile şaha saldıracak."
          }
        ],
        "lesson": "Gambitte feda edilen piyon karşılığında gelişim ve saldırı alırsın; zamanı boşa harcama.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "NAJDORF_01",
        "category": "yari-acik",
        "title": "Sicilya Najdorf Varyantı",
        "summary": "Sicilya'nın en popüler kolu: 5...a6 ile b5 karesi kontrol edilir ve esnek bir yapı kurulur.",
        "keywords": [
          "najdorf",
          "najdorf varyanti",
          "a6 sicilya",
          "nc3 a6",
          "ac3 a6",
          "fischer",
          "kasparov"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "c5",
            "label": "1… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Sicilya: Siyah kanattan merkeze karşı çıkar."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişir ve d4'e hazırlanır."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Siyah e5 karesini kontrol eder."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Açık Sicilya: merkez açılıyor."
          },
          {
            "san": "cxd4",
            "label": "3… ",
            "from": "c5",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3pP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "Siyah kanat piyonunu merkez piyonuyla değiştirir."
          },
          {
            "san": "Nxd4",
            "label": "4. ",
            "from": "f3",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3NP3/8/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "At merkezde güçlü."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/8/PPP2PPP/RNBQKB1R w KQkq - 1 5",
            "caption": "Siyah e4'e saldırır."
          },
          {
            "san": "Nc3",
            "label": "5. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R b KQkq - 2 5",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "a6",
            "label": "5… ",
            "from": "a7",
            "to": "a6",
            "fen": "rnbqkb1r/1p2pppp/p2p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 0 6",
            "caption": "Najdorf: b5 karesi kontrol edildi, Ab5 sıçramaları engellendi."
          }
        ],
        "lesson": "Sicilya'da Siyah dengesiz ama kazanma şansı yüksek bir yapı alır; d ve c hatları çok önemlidir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "EJDER_SICILYA_01",
        "category": "yari-acik",
        "title": "Sicilya Ejder (Dragon) Varyantı",
        "summary": "Siyah fili g7'ye fianketto yapar; uzun çaprazdaki fil ejderin ağzı gibi Beyaz vezir kanadına bakar.",
        "keywords": [
          "ejder",
          "dragon",
          "ejder varyanti",
          "dragon variation",
          "yugoslav",
          "yugoslav saldirisi",
          "nc3 g6",
          "ac3 g6"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "c5",
            "label": "1… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Sicilya savunması."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişir."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Siyah e5 karesine bakar."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/2p5/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Açık Sicilya."
          },
          {
            "san": "cxd4",
            "label": "3… ",
            "from": "c5",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3pP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "Merkez açılır."
          },
          {
            "san": "Nxd4",
            "label": "4. ",
            "from": "f3",
            "to": "d4",
            "fen": "rnbqkbnr/pp2pppp/3p4/8/3NP3/8/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "At merkezde."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/8/PPP2PPP/RNBQKB1R w KQkq - 1 5",
            "caption": "Siyah e4'e saldırır."
          },
          {
            "san": "Nc3",
            "label": "5. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pp2pppp/3p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R b KQkq - 2 5",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "g6",
            "label": "5… ",
            "from": "g7",
            "to": "g6",
            "fen": "rnbqkb1r/pp2pp1p/3p1np1/8/3NP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 0 6",
            "caption": "Ejder: fil g7'ye gelecek, a1-h8 çaprazı Siyah'ın."
          }
        ],
        "lesson": "Ejder'de iki taraf ters kanatlara rok yapıp birbirinin şahına koşar; tempo her şeydir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "FRANSIZ_SAVUNMASI_01",
        "category": "yari-acik",
        "title": "Fransız Savunması",
        "summary": "Siyah 1...e6 ve 2...d5 ile sağlam bir piyon zinciri kurar; karşılığında c8 fili içeride kalır.",
        "keywords": [
          "fransiz",
          "french",
          "french defense",
          "fransiz savunmasi",
          "e4 e6",
          "e5 afd7",
          "e5 nfd7",
          "kapali fil"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e6",
            "label": "1… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkbnr/pppp1ppp/4p3/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Fransız: Siyah önce d5'i hazırlar."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppp1ppp/4p3/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz iki piyonla merkezi alır."
          },
          {
            "san": "d5",
            "label": "2… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/3PP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah e4'e karşı çıkar."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Klasik Fransız: e4'e ikinci baskı."
          },
          {
            "san": "Bg5",
            "label": "4. ",
            "from": "c1",
            "to": "g5",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p2B1/3PP3/2N5/PPP2PPP/R2QKBNR b KQkq - 3 4",
            "caption": "Fil f6 atını çiviler."
          },
          {
            "san": "Be7",
            "label": "4… ",
            "from": "f8",
            "to": "e7",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3p2B1/3PP3/2N5/PPP2PPP/R2QKBNR w KQkq - 4 5",
            "caption": "Siyah çiviyi kaldırır."
          },
          {
            "san": "e5",
            "label": "5. ",
            "from": "e4",
            "to": "e5",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3pP1B1/3P4/2N5/PPP2PPP/R2QKBNR b KQkq - 0 5",
            "caption": "Beyaz piyonu ilerletir, atı geri iter."
          },
          {
            "san": "Nfd7",
            "label": "5… ",
            "from": "f6",
            "to": "d7",
            "fen": "rnbqk2r/pppnbppp/4p3/3pP1B1/3P4/2N5/PPP2PPP/R2QKBNR w KQkq - 1 6",
            "caption": "Zincir oluştu: Siyah c5 ve f6 ile zincirin tabanına vuracak."
          }
        ],
        "lesson": "Piyon zincirine her zaman tabanından saldır: Fransız'da c5 ve f6 bu yüzden oynanır.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "CARO_KANN_KLASIK_01",
        "category": "yari-acik",
        "title": "Caro-Kann Klasik Varyant",
        "summary": "Siyah 1...c6 ile d5'i destekler, fili zincirin dışına (f5) çıkarır; sağlam ve az riskli bir savunma.",
        "keywords": [
          "caro kann klasik",
          "klasik caro",
          "caro kann savunmasi",
          "ff5",
          "bf5",
          "ag3 fg6",
          "ng3 bg6",
          "h4 h6"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "c6",
            "label": "1… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Caro-Kann: d5 hazırlanıyor."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi alır."
          },
          {
            "san": "d5",
            "label": "2… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah e4'e karşı çıkar."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "dxe4",
            "label": "3… ",
            "from": "d5",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3Pp3/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 4",
            "caption": "Siyah merkezi değiştirir."
          },
          {
            "san": "Nxe4",
            "label": "4. ",
            "from": "c3",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3PN3/8/PPP2PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "At merkezde."
          },
          {
            "san": "Bf5",
            "label": "4… ",
            "from": "c8",
            "to": "f5",
            "fen": "rn1qkbnr/pp2pppp/2p5/5b2/3PN3/8/PPP2PPP/R1BQKBNR w KQkq - 1 5",
            "caption": "Klasik: fil zincirin dışına, aktif kareye çıkar."
          },
          {
            "san": "Ng3",
            "label": "5. ",
            "from": "e4",
            "to": "g3",
            "fen": "rn1qkbnr/pp2pppp/2p5/5b2/3P4/6N1/PPP2PPP/R1BQKBNR b KQkq - 2 5",
            "caption": "At file saldırır."
          },
          {
            "san": "Bg6",
            "label": "5… ",
            "from": "f5",
            "to": "g6",
            "fen": "rn1qkbnr/pp2pppp/2p3b1/8/3P4/6N1/PPP2PPP/R1BQKBNR w KQkq - 3 6",
            "caption": "Fil geri çekilir."
          },
          {
            "san": "h4",
            "label": "6. ",
            "from": "h2",
            "to": "h4",
            "fen": "rn1qkbnr/pp2pppp/2p3b1/8/3P3P/6N1/PPP2PP1/R1BQKBNR b KQkq - 0 6",
            "caption": "Beyaz h5 ile fili rahatsız etmek ister."
          },
          {
            "san": "h6",
            "label": "6… ",
            "from": "h7",
            "to": "h6",
            "fen": "rn1qkbnr/pp2ppp1/2p3bp/8/3P3P/6N1/PPP2PP1/R1BQKBNR w KQkq - 0 7",
            "caption": "Siyah fil için h7 karesini açık tutar."
          }
        ],
        "lesson": "Caro-Kann'da fili piyon zincirinin önüne çıkarmak Fransız'daki kötü fil sorununu çözer.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ISKANDINAV_01",
        "category": "yari-acik",
        "title": "İskandinav Savunması (Orta Oyun)",
        "summary": "Siyah 1...d5 ile hemen merkeze vurur; vezir erken çıkar ama a5'te güvenli bir kare bulur.",
        "keywords": [
          "iskandinav",
          "scandinavian",
          "orta savunma",
          "center counter",
          "e4 d5",
          "vxd5",
          "qxd5",
          "va5",
          "qa5 d4"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "İskandinav: Siyah anında merkeze vurur."
          },
          {
            "san": "exd5",
            "label": "2. ",
            "from": "e4",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3P4/8/8/PPPP1PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz piyonu alır."
          },
          {
            "san": "Qxd5",
            "label": "2… ",
            "from": "d8",
            "to": "d5",
            "fen": "rnb1kbnr/ppp1pppp/8/3q4/8/8/PPPP1PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Vezir piyonu geri alır, ama erken çıktı."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnb1kbnr/ppp1pppp/8/3q4/8/2N5/PPPP1PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz veziri tempo ile kovalar."
          },
          {
            "san": "Qa5",
            "label": "3… ",
            "from": "d5",
            "to": "a5",
            "fen": "rnb1kbnr/ppp1pppp/8/q7/8/2N5/PPPP1PPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Vezir a5'e çekilir, e1-a5 çaprazında çivi kurabilir."
          },
          {
            "san": "d4",
            "label": "4. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnb1kbnr/ppp1pppp/8/q7/3P4/2N5/PPP2PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "Beyaz merkezi alır."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnb1kb1r/ppp1pppp/5n2/q7/3P4/2N5/PPP2PPP/R1BQKBNR w KQkq - 1 5",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnb1kb1r/ppp1pppp/5n2/q7/3P4/2N2N2/PPP2PPP/R1BQKB1R b KQkq - 2 5",
            "caption": "Beyaz da gelişir."
          },
          {
            "san": "c6",
            "label": "5… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnb1kb1r/pp2pppp/2p2n2/q7/3P4/2N2N2/PPP2PPP/R1BQKB1R w KQkq - 0 6",
            "caption": "Vezir için b6/c7 kaçış yolu açıldı; sağlam bir yapı."
          }
        ],
        "lesson": "Veziri erken çıkarırsan rakip onu tempo kazanarak kovalar; güvenli bir kare önceden düşün.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "PIRC_01",
        "category": "yari-acik",
        "title": "Pirc Savunması",
        "summary": "Siyah merkezi piyonlarla tutmak yerine taşlarla kontrol eder; fil g7'den merkeze bakar.",
        "keywords": [
          "pirc",
          "pirc savunmasi",
          "pirc defense",
          "e4 d6",
          "avusturya saldirisi",
          "austrian attack",
          "f4 fg7",
          "f4 bg7"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "d6",
            "label": "1… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/ppp1pppp/3p4/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Pirc: Siyah merkezi uzaktan kontrol edecek."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/ppp1pppp/3p4/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz iki piyonla merkezi alır."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp1pppp/3p1n2/8/3PP3/8/PPP2PPP/RNBQKBNR w KQkq - 1 3",
            "caption": "At e4'e saldırır."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/ppp1pppp/3p1n2/8/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 2 3",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "g6",
            "label": "3… ",
            "from": "g7",
            "to": "g6",
            "fen": "rnbqkb1r/ppp1pp1p/3p1np1/8/3PP3/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 4",
            "caption": "Fil g7'ye gelecek."
          },
          {
            "san": "f4",
            "label": "4. ",
            "from": "f2",
            "to": "f4",
            "fen": "rnbqkb1r/ppp1pp1p/3p1np1/8/3PPP2/2N5/PPP3PP/R1BQKBNR b KQkq - 0 4",
            "caption": "Avusturya saldırısı: Beyaz üç piyonla merkezi kaplar."
          },
          {
            "san": "Bg7",
            "label": "4… ",
            "from": "f8",
            "to": "g7",
            "fen": "rnbqk2r/ppp1ppbp/3p1np1/8/3PPP2/2N5/PPP3PP/R1BQKBNR w KQkq - 1 5",
            "caption": "Fil uzun çapraza yerleşir."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqk2r/ppp1ppbp/3p1np1/8/3PPP2/2N2N2/PPP3PP/R1BQKB1R b KQkq - 2 5",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "O-O",
            "label": "5… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/ppp1ppbp/3p1np1/8/3PPP2/2N2N2/PPP3PP/R1BQKB1R w KQ - 3 6",
            "caption": "Siyah rok yaptı; c5 veya e5 ile merkeze vuracak."
          }
        ],
        "lesson": "Hipermodern fikir: merkezi işgal etmek yerine uzaktan baskı kurup sonra kır.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ALEKHINE_01",
        "category": "yari-acik",
        "title": "Alekhine Savunması (Dört Piyon Saldırısı)",
        "summary": "Siyah atı erken çıkarıp Beyaz piyonlarını ileri çeker, sonra bu aşırı genişlemiş merkeze vurur.",
        "keywords": [
          "alekhine",
          "alekhine savunmasi",
          "alekhine defense",
          "dort piyon",
          "four pawns",
          "e4 af6",
          "e4 nf6",
          "ab6",
          "nb6"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Alekhine: at hemen e4'e saldırır."
          },
          {
            "san": "e5",
            "label": "2. ",
            "from": "e4",
            "to": "e5",
            "fen": "rnbqkb1r/pppppppp/5n2/4P3/8/8/PPPP1PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Piyon atı kovalar."
          },
          {
            "san": "Nd5",
            "label": "2… ",
            "from": "f6",
            "to": "d5",
            "fen": "rnbqkb1r/pppppppp/8/3nP3/8/8/PPPP1PPP/RNBQKBNR w KQkq - 1 3",
            "caption": "At merkeze çekilir."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkb1r/pppppppp/8/3nP3/3P4/8/PPP2PPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz merkezi büyütür."
          },
          {
            "san": "d6",
            "label": "3… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkb1r/ppp1pppp/3p4/3nP3/3P4/8/PPP2PPP/RNBQKBNR w KQkq - 0 4",
            "caption": "Siyah e5'e saldırır."
          },
          {
            "san": "c4",
            "label": "4. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/ppp1pppp/3p4/3nP3/2PP4/8/PP3PPP/RNBQKBNR b KQkq - 0 4",
            "caption": "Piyon atı yeniden kovalar."
          },
          {
            "san": "Nb6",
            "label": "4… ",
            "from": "d5",
            "to": "b6",
            "fen": "rnbqkb1r/ppp1pppp/1n1p4/4P3/2PP4/8/PP3PPP/RNBQKBNR w KQkq - 1 5",
            "caption": "At b6'ya çekilir."
          },
          {
            "san": "f4",
            "label": "5. ",
            "from": "f2",
            "to": "f4",
            "fen": "rnbqkb1r/ppp1pppp/1n1p4/4P3/2PP1P2/8/PP4PP/RNBQKBNR b KQkq - 0 5",
            "caption": "Dört piyon saldırısı: devasa bir merkez."
          },
          {
            "san": "dxe5",
            "label": "5… ",
            "from": "d6",
            "to": "e5",
            "fen": "rnbqkb1r/ppp1pppp/1n6/4p3/2PP1P2/8/PP4PP/RNBQKBNR w KQkq - 0 6",
            "caption": "Siyah merkeze vurmaya başlar."
          },
          {
            "san": "fxe5",
            "label": "6. ",
            "from": "f4",
            "to": "e5",
            "fen": "rnbqkb1r/ppp1pppp/1n6/4P3/2PP4/8/PP4PP/RNBQKBNR b KQkq - 0 6",
            "caption": "Beyaz piyonla alır; merkez büyük ama hedef de oldu."
          }
        ],
        "lesson": "Büyük merkez güçlüdür ama aşırı genişlerse zayıflığa dönüşür; arkasını taşlarla destekle.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "VEZIR_GAMBITI_REDDI_01",
        "category": "vezir-piyonu",
        "title": "Vezir Gambiti Reddi (Ortodoks Savunma)",
        "summary": "Siyah c4 piyonunu almaz, e6 ile d5'i korur; sağlam ama c8 fili biraz kapalı kalır.",
        "keywords": [
          "ortodoks savunma",
          "qgd",
          "vezir gambiti reddi ana hat",
          "c4 e6",
          "fe7",
          "be7 e3",
          "orthodox"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir gambiti: Beyaz kanat piyonunu teklif eder."
          },
          {
            "san": "e6",
            "label": "2… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Ret: Siyah d5'i piyonla destekler."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/ppp2ppp/4p3/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR b KQkq - 1 3",
            "caption": "At d5'e baskı kurar."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Siyah d5'i atla da korur."
          },
          {
            "san": "Bg5",
            "label": "4. ",
            "from": "c1",
            "to": "g5",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p2B1/2PP4/2N5/PP2PPPP/R2QKBNR b KQkq - 3 4",
            "caption": "Fil atı çiviler."
          },
          {
            "san": "Be7",
            "label": "4… ",
            "from": "f8",
            "to": "e7",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3p2B1/2PP4/2N5/PP2PPPP/R2QKBNR w KQkq - 4 5",
            "caption": "Siyah çiviyi kaldırır."
          },
          {
            "san": "e3",
            "label": "5. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3p2B1/2PP4/2N1P3/PP3PPP/R2QKBNR b KQkq - 0 5",
            "caption": "Beyaz f1 filini açar."
          },
          {
            "san": "O-O",
            "label": "5… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/ppp1bppp/4pn2/3p2B1/2PP4/2N1P3/PP3PPP/R2QKBNR w KQ - 1 6",
            "caption": "Siyah rok yapar."
          },
          {
            "san": "Nf3",
            "label": "6. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbq1rk1/ppp1bppp/4pn2/3p2B1/2PP4/2N1PN2/PP3PPP/R2QKB1R b KQ - 2 6",
            "caption": "Ortodoks savunmanın klasik yapısı oluştu."
          }
        ],
        "lesson": "Vezir gambitinde piyon gerçek bir feda değildir; Beyaz onu çoğu zaman geri alır.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "VEZIR_GAMBITI_KABULU_01",
        "category": "vezir-piyonu",
        "title": "Vezir Gambiti Kabulü",
        "summary": "Siyah c4 piyonunu alır ama tutmaya çalışmaz; merkezde serbestçe gelişip c5 ile karşı oyun kurar.",
        "keywords": [
          "vezir gambiti kabulu",
          "qga",
          "queens gambit accepted",
          "dxc4",
          "c4 dxc4",
          "fxc4 c5",
          "bxc4 c5"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir gambiti."
          },
          {
            "san": "dxc4",
            "label": "2… ",
            "from": "d5",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/8/2pP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Kabul: Siyah piyonu alır."
          },
          {
            "san": "Nf3",
            "label": "3. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/ppp1pppp/8/8/2pP4/5N2/PP2PPPP/RNBQKB1R b KQkq - 1 3",
            "caption": "Beyaz e5'i engeller ve gelişir."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/2pP4/5N2/PP2PPPP/RNBQKB1R w KQkq - 2 4",
            "caption": "Siyah gelişir."
          },
          {
            "san": "e3",
            "label": "4. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/2pP4/4PN2/PP3PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Fil c4 piyonunu geri almaya hazırlanır."
          },
          {
            "san": "e6",
            "label": "4… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/8/2pP4/4PN2/PP3PPP/RNBQKB1R w KQkq - 0 5",
            "caption": "Siyah da filini açar."
          },
          {
            "san": "Bxc4",
            "label": "5. ",
            "from": "f1",
            "to": "c4",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/8/2BP4/4PN2/PP3PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Piyon geri alındı."
          },
          {
            "san": "c5",
            "label": "5… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkb1r/pp3ppp/4pn2/2p5/2BP4/4PN2/PP3PPP/RNBQK2R w KQkq - 0 6",
            "caption": "Siyah merkeze vurur; dengeli bir oyun."
          }
        ],
        "lesson": "Gambiti kabul edersen piyonu tutmaya çalışmak yerine gelişimini tamamla.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "VGK_TUZAGI_01",
        "category": "vezir-piyonu",
        "title": "Vezir Gambiti Kabulü Tuzağı (b5 ile Piyonu Tutmak)",
        "summary": "Siyah c4 piyonunu b5 ile tutmaya çalışırsa a4 ve Vf3 ile a8 kalesi düşer.",
        "keywords": [
          "c4 piyonunu tut",
          "piyonu tut",
          "b5 ile tut",
          "kabul tuzagi",
          "vf3 a8",
          "qf3",
          "vf3",
          "axb5"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir gambiti."
          },
          {
            "san": "dxc4",
            "label": "2… ",
            "from": "d5",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/8/2pP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah piyonu alır."
          },
          {
            "san": "e3",
            "label": "3. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqkbnr/ppp1pppp/8/8/2pP4/4P3/PP3PPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz f1 filini açar."
          },
          {
            "san": "b5",
            "label": "3… ",
            "from": "b7",
            "to": "b5",
            "fen": "rnbqkbnr/p1p1pppp/8/1p6/2pP4/4P3/PP3PPP/RNBQKBNR w KQkq - 0 4",
            "caption": "Siyah piyonu tutmaya çalışır; bu açgözlülük."
          },
          {
            "san": "a4",
            "label": "4. ",
            "from": "a2",
            "to": "a4",
            "fen": "rnbqkbnr/p1p1pppp/8/1p6/P1pP4/4P3/1P3PPP/RNBQKBNR b KQkq - 0 4",
            "caption": "Beyaz b5 piyonuna vurur."
          },
          {
            "san": "c6",
            "label": "4… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnbqkbnr/p3pppp/2p5/1p6/P1pP4/4P3/1P3PPP/RNBQKBNR w KQkq - 0 5",
            "caption": "Siyah b5'i korur."
          },
          {
            "san": "axb5",
            "label": "5. ",
            "from": "a4",
            "to": "b5",
            "fen": "rnbqkbnr/p3pppp/2p5/1P6/2pP4/4P3/1P3PPP/RNBQKBNR b KQkq - 0 5",
            "caption": "Beyaz alır."
          },
          {
            "san": "cxb5",
            "label": "5… ",
            "from": "c6",
            "to": "b5",
            "fen": "rnbqkbnr/p3pppp/8/1p6/2pP4/4P3/1P3PPP/RNBQKBNR w KQkq - 0 6",
            "caption": "Siyah geri alır, ama uzun çapraz açıldı."
          },
          {
            "san": "Qf3",
            "label": "6. ",
            "from": "d1",
            "to": "f3",
            "fen": "rnbqkbnr/p3pppp/8/1p6/2pP4/4PQ2/1P3PPP/RNB1KBNR b KQkq - 1 6",
            "caption": "Vezir f3-a8 çaprazında a8 kalesine ve kalesizleşen vezir kanadına saldırır."
          }
        ],
        "lesson": "Gambit piyonunu her ne pahasına tutmaya çalışma; kanat piyonları zayıflar, çaprazlar açılır.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "SLAV_01",
        "category": "vezir-piyonu",
        "title": "Slav Savunması",
        "summary": "Siyah d5'i c6 ile korur, böylece c8 fili e6 arkasında hapsolmaz.",
        "keywords": [
          "slav",
          "slav savunmasi",
          "slav defense",
          "c4 c6",
          "a4 ff5",
          "a4 bf5"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Vezir gambiti."
          },
          {
            "san": "c6",
            "label": "2… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Slav: d5 c piyonuyla korunuyor."
          },
          {
            "san": "Nf3",
            "label": "3. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/2PP4/5N2/PP2PPPP/RNBQKB1R b KQkq - 1 3",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/3p4/2PP4/5N2/PP2PPPP/RNBQKB1R w KQkq - 2 4",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Nc3",
            "label": "4. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/3p4/2PP4/2N2N2/PP2PPPP/R1BQKB1R b KQkq - 3 4",
            "caption": "Beyaz d5'e baskıyı artırır."
          },
          {
            "san": "dxc4",
            "label": "4… ",
            "from": "d5",
            "to": "c4",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/8/2pP4/2N2N2/PP2PPPP/R1BQKB1R w KQkq - 0 5",
            "caption": "Siyah şimdi piyonu alır."
          },
          {
            "san": "a4",
            "label": "5. ",
            "from": "a2",
            "to": "a4",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/8/P1pP4/2N2N2/1P2PPPP/R1BQKB1R b KQkq - 0 5",
            "caption": "Beyaz b5 ile piyonu tutmayı engeller."
          },
          {
            "san": "Bf5",
            "label": "5… ",
            "from": "c8",
            "to": "f5",
            "fen": "rn1qkb1r/pp2pppp/2p2n2/5b2/P1pP4/2N2N2/1P2PPPP/R1BQKB1R w KQkq - 1 6",
            "caption": "Fil zincirin dışında, aktif bir karede."
          }
        ],
        "lesson": "Kötü filin yoksa planların daha rahattır: Slav'ın fikri budur.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "LONDRA_SISTEMI_01",
        "category": "vezir-piyonu",
        "title": "Londra Sistemi",
        "summary": "Beyaz her şeye karşı aynı kurulumu yapar: d4, Ff4, e3, Af3, c3. Öğrenmesi kolay, sağlam bir sistem.",
        "keywords": [
          "londra sistemi",
          "london system",
          "london",
          "ff4",
          "bf4",
          "d4 ff4",
          "d4 bf4",
          "fg3",
          "bg3",
          "sistem acilisi"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Bf4",
            "label": "2. ",
            "from": "c1",
            "to": "f4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P1B2/8/PPP1PPPP/RN1QKBNR b KQkq - 1 2",
            "caption": "Londra: fil piyon zincirinin dışına çıkar."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp1pppp/5n2/3p4/3P1B2/8/PPP1PPPP/RN1QKBNR w KQkq - 2 3",
            "caption": "Siyah gelişir."
          },
          {
            "san": "e3",
            "label": "3. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqkb1r/ppp1pppp/5n2/3p4/3P1B2/4P3/PPP2PPP/RN1QKBNR b KQkq - 0 3",
            "caption": "Piyon yapısı: d4-e3."
          },
          {
            "san": "e6",
            "label": "3… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/3P1B2/4P3/PPP2PPP/RN1QKBNR w KQkq - 0 4",
            "caption": "Siyah da sağlam kurar."
          },
          {
            "san": "Nf3",
            "label": "4. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/3P1B2/4PN2/PPP2PPP/RN1QKB1R b KQkq - 1 4",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "c5",
            "label": "4… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkb1r/pp3ppp/4pn2/2pp4/3P1B2/4PN2/PPP2PPP/RN1QKB1R w KQkq - 0 5",
            "caption": "Siyah merkeze vurur."
          },
          {
            "san": "c3",
            "label": "5. ",
            "from": "c2",
            "to": "c3",
            "fen": "rnbqkb1r/pp3ppp/4pn2/2pp4/3P1B2/2P1PN2/PP3PPP/RN1QKB1R b KQkq - 0 5",
            "caption": "Londra üçgeni: c3-d4-e3."
          },
          {
            "san": "Nc6",
            "label": "5… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkb1r/pp3ppp/2n1pn2/2pp4/3P1B2/2P1PN2/PP3PPP/RN1QKB1R w KQkq - 1 6",
            "caption": "Siyah baskıyı artırır."
          },
          {
            "san": "Nbd2",
            "label": "6. ",
            "from": "b1",
            "to": "d2",
            "fen": "r1bqkb1r/pp3ppp/2n1pn2/2pp4/3P1B2/2P1PN2/PP1N1PPP/R2QKB1R b KQkq - 2 6",
            "caption": "At e4 karesine bakar."
          },
          {
            "san": "Bd6",
            "label": "6… ",
            "from": "f8",
            "to": "d6",
            "fen": "r1bqk2r/pp3ppp/2nbpn2/2pp4/3P1B2/2P1PN2/PP1N1PPP/R2QKB1R w KQkq - 3 7",
            "caption": "Siyah filleri değiştirmek ister."
          },
          {
            "san": "Bg3",
            "label": "7. ",
            "from": "f4",
            "to": "g3",
            "fen": "r1bqk2r/pp3ppp/2nbpn2/2pp4/3P4/2P1PNB1/PP1N1PPP/R2QKB1R b KQkq - 4 7",
            "caption": "Fil korunur; Beyaz sağlam bir yapıyla oyuna girdi."
          }
        ],
        "lesson": "Sistem açılışları ezberi azaltır ama planı anlamadan oynanırsa pasifleşir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "SAH_HINT_01",
        "category": "hint-kanat",
        "title": "Şah Hint Savunması",
        "summary": "Siyah merkezi Beyaz'a bırakır, fianketto yapar ve sonra e5 ile merkezle şah kanadına saldırır.",
        "keywords": [
          "sah hint",
          "kings indian",
          "kid",
          "sah hint savunmasi",
          "king s indian",
          "be2 e5",
          "fe2 e5"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Hint savunmaları: at önce gelir."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/pppppppp/5n2/8/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi genişletir."
          },
          {
            "san": "g6",
            "label": "2… ",
            "from": "g7",
            "to": "g6",
            "fen": "rnbqkb1r/pppppp1p/5np1/8/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Şah Hint: fil g7'ye gelecek."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pppppp1p/5np1/8/2PP4/2N5/PP2PPPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "Bg7",
            "label": "3… ",
            "from": "f8",
            "to": "g7",
            "fen": "rnbqk2r/ppppppbp/5np1/8/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Fil uzun çaprazda."
          },
          {
            "san": "e4",
            "label": "4. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqk2r/ppppppbp/5np1/8/2PPP3/2N5/PP3PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "Beyaz büyük bir merkez kurar."
          },
          {
            "san": "d6",
            "label": "4… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqk2r/ppp1ppbp/3p1np1/8/2PPP3/2N5/PP3PPP/R1BQKBNR w KQkq - 0 5",
            "caption": "Siyah e5'i hazırlar."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqk2r/ppp1ppbp/3p1np1/8/2PPP3/2N2N2/PP3PPP/R1BQKB1R b KQkq - 1 5",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "O-O",
            "label": "5… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/ppp1ppbp/3p1np1/8/2PPP3/2N2N2/PP3PPP/R1BQKB1R w KQ - 2 6",
            "caption": "Siyah rok yapar."
          },
          {
            "san": "Be2",
            "label": "6. ",
            "from": "f1",
            "to": "e2",
            "fen": "rnbq1rk1/ppp1ppbp/3p1np1/8/2PPP3/2N2N2/PP2BPPP/R1BQK2R b KQ - 3 6",
            "caption": "Klasik sistem."
          },
          {
            "san": "e5",
            "label": "6… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbq1rk1/ppp2pbp/3p1np1/4p3/2PPP3/2N2N2/PP2BPPP/R1BQK2R w KQ - 0 7",
            "caption": "Siyah merkeze vurdu; ileride f5 ile şah kanadına saldıracak."
          }
        ],
        "lesson": "Rakibe merkezi bırakmak, ona saldırmak için zaman kazanmaktır; planın hazır olsun.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "NIMZO_HINT_01",
        "category": "hint-kanat",
        "title": "Nimzo-Hint Savunması",
        "summary": "Siyah Fb4 ile c3 atını çiviler, Beyaz'ın e4 oynamasını engeller.",
        "keywords": [
          "nimzo",
          "nimzo hint",
          "nimzo indian",
          "nimzowitsch",
          "fb4",
          "bb4",
          "nc3 bb4",
          "ac3 fb4",
          "rubinstein sistemi"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Hint savunması."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/pppppppp/5n2/8/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi genişletir."
          },
          {
            "san": "e6",
            "label": "2… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkb1r/pppp1ppp/4pn2/8/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah d5 veya Fb4 seçeneklerini açık tutar."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkb1r/pppp1ppp/4pn2/8/2PP4/2N5/PP2PPPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz e4'e hazırlanır."
          },
          {
            "san": "Bb4",
            "label": "3… ",
            "from": "f8",
            "to": "b4",
            "fen": "rnbqk2r/pppp1ppp/4pn2/8/1bPP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Nimzo-Hint: at çivilendi, e4 zorlaştı."
          },
          {
            "san": "e3",
            "label": "4. ",
            "from": "e2",
            "to": "e3",
            "fen": "rnbqk2r/pppp1ppp/4pn2/8/1bPP4/2N1P3/PP3PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "Rubinstein sistemi: sağlam gelişim."
          },
          {
            "san": "O-O",
            "label": "4… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/pppp1ppp/4pn2/8/1bPP4/2N1P3/PP3PPP/R1BQKBNR w KQ - 1 5",
            "caption": "Siyah rok yaptı; gerekirse Fxc3 ile Beyaz piyonlarını katlayacak."
          }
        ],
        "lesson": "Çivi bir taşı hareketsiz bırakır; Nimzo'da c3 atı e4'ü destekleyemez.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "KATALAN_01",
        "category": "hint-kanat",
        "title": "Katalan Açılışı",
        "summary": "Beyaz d4-c4'ü g3 ve Fg2 fianketto ile birleştirir; uzun çapraz b7 ve a8'e baskı kurar.",
        "keywords": [
          "katalan",
          "catalan",
          "g3 fg2",
          "g3 bg2",
          "c4 g3"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Hint savunması."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/pppppppp/5n2/8/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi genişletir."
          },
          {
            "san": "e6",
            "label": "2… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkb1r/pppp1ppp/4pn2/8/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah d5'e hazırlanır."
          },
          {
            "san": "g3",
            "label": "3. ",
            "from": "g2",
            "to": "g3",
            "fen": "rnbqkb1r/pppp1ppp/4pn2/8/2PP4/6P1/PP2PP1P/RNBQKBNR b KQkq - 0 3",
            "caption": "Katalan: fil g2'ye gelecek."
          },
          {
            "san": "d5",
            "label": "3… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/6P1/PP2PP1P/RNBQKBNR w KQkq - 0 4",
            "caption": "Siyah merkezi alır."
          },
          {
            "san": "Bg2",
            "label": "4. ",
            "from": "f1",
            "to": "g2",
            "fen": "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/6P1/PP2PPBP/RNBQK1NR b KQkq - 1 4",
            "caption": "Fil uzun çaprazdan d5 ve b7'ye bakar."
          },
          {
            "san": "Be7",
            "label": "4… ",
            "from": "f8",
            "to": "e7",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3p4/2PP4/6P1/PP2PPBP/RNBQK1NR w KQkq - 2 5",
            "caption": "Siyah sağlam gelişir."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqk2r/ppp1bppp/4pn2/3p4/2PP4/5NP1/PP2PPBP/RNBQK2R b KQkq - 3 5",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "O-O",
            "label": "5… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/ppp1bppp/4pn2/3p4/2PP4/5NP1/PP2PPBP/RNBQK2R w KQ - 4 6",
            "caption": "Siyah rok yaptı; Beyaz da rok yapıp vezir kanadında baskı kuracak."
          }
        ],
        "lesson": "Fianketto fili uzun çaprazda yıllarca çalışır; önündeki piyonları açmak ona güç verir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "HOLLANDA_01",
        "category": "hint-kanat",
        "title": "Hollanda Savunması (Dutch)",
        "summary": "Siyah 1...f5 ile e4 karesini kontrol eder ve şah kanadında saldırı planlar; karşılığında şahı biraz açılır.",
        "keywords": [
          "hollanda",
          "dutch",
          "hollanda savunmasi",
          "dutch defense",
          "d4 f5",
          "stonewall",
          "tas duvar"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "f5",
            "label": "1… ",
            "from": "f7",
            "to": "f5",
            "fen": "rnbqkbnr/ppppp1pp/8/5p2/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Hollanda: Siyah e4 karesini kanattan kontrol eder."
          },
          {
            "san": "g3",
            "label": "2. ",
            "from": "g2",
            "to": "g3",
            "fen": "rnbqkbnr/ppppp1pp/8/5p2/3P4/6P1/PPP1PP1P/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz fianketto yapar."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppppp1pp/5n2/5p2/3P4/6P1/PPP1PP1P/RNBQKBNR w KQkq - 1 3",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Bg2",
            "label": "3. ",
            "from": "f1",
            "to": "g2",
            "fen": "rnbqkb1r/ppppp1pp/5n2/5p2/3P4/6P1/PPP1PPBP/RNBQK1NR b KQkq - 2 3",
            "caption": "Fil uzun çaprazda, e4'e de bakar."
          },
          {
            "san": "e6",
            "label": "3… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbqkb1r/pppp2pp/4pn2/5p2/3P4/6P1/PPP1PPBP/RNBQK1NR w KQkq - 0 4",
            "caption": "Siyah sağlam bir yapı kurar."
          },
          {
            "san": "Nf3",
            "label": "4. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkb1r/pppp2pp/4pn2/5p2/3P4/5NP1/PPP1PPBP/RNBQK2R b KQkq - 1 4",
            "caption": "Beyaz gelişir."
          },
          {
            "san": "Be7",
            "label": "4… ",
            "from": "f8",
            "to": "e7",
            "fen": "rnbqk2r/ppppb1pp/4pn2/5p2/3P4/5NP1/PPP1PPBP/RNBQK2R w KQkq - 2 5",
            "caption": "Siyah gelişir."
          },
          {
            "san": "O-O",
            "label": "5. ",
            "from": "e1",
            "to": "g1",
            "fen": "rnbqk2r/ppppb1pp/4pn2/5p2/3P4/5NP1/PPP1PPBP/RNBQ1RK1 b kq - 3 5",
            "caption": "Beyaz rok yapar."
          },
          {
            "san": "O-O",
            "label": "5… ",
            "from": "e8",
            "to": "g8",
            "fen": "rnbq1rk1/ppppb1pp/4pn2/5p2/3P4/5NP1/PPP1PPBP/RNBQ1RK1 w - - 4 6",
            "caption": "Siyah rok yaptı; e8-h5 çaprazına dikkat etmeli."
          }
        ],
        "lesson": "f piyonunu erken oynamak alan kazandırır ama şahın çaprazını zayıflatır.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "INGILIZ_ACILIS_01",
        "category": "hint-kanat",
        "title": "İngiliz Açılışı",
        "summary": "Beyaz 1.c4 ile merkezi kanattan kontrol eder; ters Sicilya yapısı ortaya çıkar.",
        "keywords": [
          "ingiliz",
          "english",
          "ingiliz acilisi",
          "english opening",
          "c4 e5",
          "1 c4",
          "c4 ile basla",
          "ters sicilya",
          "reversed sicilian"
        ],
        "moves": [
          {
            "san": "c4",
            "label": "1. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkbnr/pppppppp/8/8/2P5/8/PP1PPPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "İngiliz: Beyaz d5 karesini kanattan kontrol eder."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/2P5/8/PP1PPPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah merkezi alır."
          },
          {
            "san": "Nc3",
            "label": "2. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/2P5/2N5/PP1PPPPP/R1BQKBNR b KQkq - 1 2",
            "caption": "Beyaz d5 ve e4'e bakar."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/2P5/2N5/PP1PPPPP/R1BQKBNR w KQkq - 2 3",
            "caption": "Siyah gelişir."
          },
          {
            "san": "g3",
            "label": "3. ",
            "from": "g2",
            "to": "g3",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/2P5/2N3P1/PP1PPP1P/R1BQKBNR b KQkq - 0 3",
            "caption": "Fianketto hazırlığı."
          },
          {
            "san": "d5",
            "label": "3… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkb1r/ppp2ppp/5n2/3pp3/2P5/2N3P1/PP1PPP1P/R1BQKBNR w KQkq - 0 4",
            "caption": "Siyah merkeze vurur: ters Sicilya."
          },
          {
            "san": "cxd5",
            "label": "4. ",
            "from": "c4",
            "to": "d5",
            "fen": "rnbqkb1r/ppp2ppp/5n2/3Pp3/8/2N3P1/PP1PPP1P/R1BQKBNR b KQkq - 0 4",
            "caption": "Beyaz alır."
          },
          {
            "san": "Nxd5",
            "label": "4… ",
            "from": "f6",
            "to": "d5",
            "fen": "rnbqkb1r/ppp2ppp/8/3np3/8/2N3P1/PP1PPP1P/R1BQKBNR w KQkq - 0 5",
            "caption": "At merkezde."
          },
          {
            "san": "Bg2",
            "label": "5. ",
            "from": "f1",
            "to": "g2",
            "fen": "rnbqkb1r/ppp2ppp/8/3np3/8/2N3P1/PP1PPPBP/R1BQK1NR b KQkq - 1 5",
            "caption": "Fil uzun çaprazdan d5 atına baskı kurar."
          }
        ],
        "lesson": "Kanattan merkez kontrolü, piyonla işgal kadar değerlidir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ALIEN_GAMBITI_01",
        "category": "gambitler",
        "title": "Uzaylı Gambiti (Alien Gambit)",
        "summary": "Caro-Kann'a karşı 5.Ag5!? ve 6.Axf7 at fedası: Siyah şahı ortada kalır. Teoride sağlıksız ama pratikte çok tehlikeli.",
        "keywords": [
          "alien",
          "alien gambit",
          "alien gambiti",
          "uzayli",
          "uzayli gambiti",
          "uzayli gambit",
          "witty alien",
          "ag5 h6",
          "ng5 h6",
          "caro kann gambiti",
          "at g5"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "c6",
            "label": "1… ",
            "from": "c7",
            "to": "c6",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Caro-Kann savunması."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pp1ppppp/2p5/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi alır."
          },
          {
            "san": "d5",
            "label": "2… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah e4'e karşı çıkar."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pp2pppp/2p5/3p4/3PP3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "dxe4",
            "label": "3… ",
            "from": "d5",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3Pp3/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 4",
            "caption": "Siyah merkezi değiştirir."
          },
          {
            "san": "Nxe4",
            "label": "4. ",
            "from": "c3",
            "to": "e4",
            "fen": "rnbqkbnr/pp2pppp/2p5/8/3PN3/8/PPP2PPP/R1BQKBNR b KQkq - 0 4",
            "caption": "At merkezde."
          },
          {
            "san": "Nf6",
            "label": "4… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/8/3PN3/8/PPP2PPP/R1BQKBNR w KQkq - 1 5",
            "caption": "Siyah atı değiştirmek ister."
          },
          {
            "san": "Ng5",
            "label": "5. ",
            "from": "e4",
            "to": "g5",
            "fen": "rnbqkb1r/pp2pppp/2p2n2/6N1/3P4/8/PPP2PPP/R1BQKBNR b KQkq - 2 5",
            "caption": "Uzaylı gambiti: at f7'ye bakıyor."
          },
          {
            "san": "h6",
            "label": "5… ",
            "from": "h7",
            "to": "h6",
            "fen": "rnbqkb1r/pp2ppp1/2p2n1p/6N1/3P4/8/PPP2PPP/R1BQKBNR w KQkq - 0 6",
            "caption": "Siyah atı kovalar; bu tam olarak Beyaz'ın istediği. En iyisi Ff5."
          },
          {
            "san": "Nxf7",
            "label": "6. ",
            "from": "g5",
            "to": "f7",
            "fen": "rnbqkb1r/pp2pNp1/2p2n1p/8/3P4/8/PPP2PPP/R1BQKBNR b KQkq - 0 6",
            "caption": "At feda! Siyah şahı ortaya çekiliyor."
          },
          {
            "san": "Kxf7",
            "label": "6… ",
            "from": "e8",
            "to": "f7",
            "fen": "rnbq1b1r/pp2pkp1/2p2n1p/8/3P4/8/PPP2PPP/R1BQKBNR w KQ - 0 7",
            "caption": "Siyah atı alır, bir taş önde."
          },
          {
            "san": "Bc4+",
            "label": "7. ",
            "from": "f1",
            "to": "c4",
            "fen": "rnbq1b1r/pp2pkp1/2p2n1p/8/2BP4/8/PPP2PPP/R1BQK1NR b KQ - 1 7",
            "caption": "Fil şah çeker; şah güvende değil."
          },
          {
            "san": "e6",
            "label": "7… ",
            "from": "e7",
            "to": "e6",
            "fen": "rnbq1b1r/pp3kp1/2p1pn1p/8/2BP4/8/PPP2PPP/R1BQK1NR w KQ - 0 8",
            "caption": "Siyah araya piyon koyar."
          },
          {
            "san": "Nf3",
            "label": "8. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbq1b1r/pp3kp1/2p1pn1p/8/2BP4/5N2/PPP2PPP/R1BQK2R b KQ - 1 8",
            "caption": "Beyaz gelişir; Ae5 ve Vf3/Vh5 ile saldırı gelecek."
          }
        ],
        "lesson": "Gambitlere karşı en iyi savunma gelişimdir: Ag5'e karşı Ff5 ile f7'yi korumayı unutma.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "SAH_GAMBITI_01",
        "category": "gambitler",
        "title": "Şah Gambiti (King's Gambit)",
        "summary": "Beyaz 2.f4 ile f piyonunu feda eder; açılan f hattı ve merkez karşılığında hızlı saldırı ister.",
        "keywords": [
          "sah gambiti",
          "kings gambit",
          "king s gambit",
          "e5 f4",
          "exf4",
          "kieseritzky",
          "g5 h4",
          "romantik"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "f4",
            "label": "2. ",
            "from": "f2",
            "to": "f4",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4PP2/8/PPPP2PP/RNBQKBNR b KQkq - 0 2",
            "caption": "Şah gambiti: f piyonu feda ediliyor."
          },
          {
            "san": "exf4",
            "label": "2… ",
            "from": "e5",
            "to": "f4",
            "fen": "rnbqkbnr/pppp1ppp/8/8/4Pp2/8/PPPP2PP/RNBQKBNR w KQkq - 0 3",
            "caption": "Kabul: Siyah piyonu alır."
          },
          {
            "san": "Nf3",
            "label": "3. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/8/4Pp2/5N2/PPPP2PP/RNBQKB1R b KQkq - 1 3",
            "caption": "At Vh4+ şahını engeller."
          },
          {
            "san": "g5",
            "label": "3… ",
            "from": "g7",
            "to": "g5",
            "fen": "rnbqkbnr/pppp1p1p/8/6p1/4Pp2/5N2/PPPP2PP/RNBQKB1R w KQkq - 0 4",
            "caption": "Siyah f4 piyonunu tutmaya çalışır."
          },
          {
            "san": "h4",
            "label": "4. ",
            "from": "h2",
            "to": "h4",
            "fen": "rnbqkbnr/pppp1p1p/8/6p1/4Pp1P/5N2/PPPP2P1/RNBQKB1R b KQkq - 0 4",
            "caption": "Beyaz g5 zincirini hemen sarsar."
          },
          {
            "san": "g4",
            "label": "4… ",
            "from": "g5",
            "to": "g4",
            "fen": "rnbqkbnr/pppp1p1p/8/8/4PppP/5N2/PPPP2P1/RNBQKB1R w KQkq - 0 5",
            "caption": "Piyon atı kovalar."
          },
          {
            "san": "Ne5",
            "label": "5. ",
            "from": "f3",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1p1p/8/4N3/4PppP/8/PPPP2P1/RNBQKB1R b KQkq - 1 5",
            "caption": "Kieseritzky gambiti: at merkezde, f7'ye bakıyor."
          }
        ],
        "lesson": "Romantik dönemin açılışı: piyon karşılığında gelişim ve açık hat.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "EVANS_GAMBITI_01",
        "category": "gambitler",
        "title": "Evans Gambiti",
        "summary": "İtalyan açılışında 4.b4 ile piyon feda edilir; Beyaz c3 ve d4 ile tempo kazanarak merkezi kurar.",
        "keywords": [
          "evans",
          "evans gambiti",
          "evans gambit",
          "b4 fxb4",
          "b4 bxb4",
          "fc5 b4",
          "bc5 b4"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "Bc4",
            "label": "3. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3",
            "caption": "İtalyan."
          },
          {
            "san": "Bc5",
            "label": "3… ",
            "from": "f8",
            "to": "c5",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
            "caption": "Siyah fili c5'e."
          },
          {
            "san": "b4",
            "label": "4. ",
            "from": "b2",
            "to": "b4",
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/1PB1P3/5N2/P1PP1PPP/RNBQK2R b KQkq - 0 4",
            "caption": "Evans gambiti: b piyonu feda."
          },
          {
            "san": "Bxb4",
            "label": "4… ",
            "from": "c5",
            "to": "b4",
            "fen": "r1bqk1nr/pppp1ppp/2n5/4p3/1bB1P3/5N2/P1PP1PPP/RNBQK2R w KQkq - 0 5",
            "caption": "Siyah alır."
          },
          {
            "san": "c3",
            "label": "5. ",
            "from": "c2",
            "to": "c3",
            "fen": "r1bqk1nr/pppp1ppp/2n5/4p3/1bB1P3/2P2N2/P2P1PPP/RNBQK2R b KQkq - 0 5",
            "caption": "Tempo ile fili kovalar, d4'e hazırlanır."
          },
          {
            "san": "Ba5",
            "label": "5… ",
            "from": "b4",
            "to": "a5",
            "fen": "r1bqk1nr/pppp1ppp/2n5/b3p3/2B1P3/2P2N2/P2P1PPP/RNBQK2R w KQkq - 1 6",
            "caption": "Fil çekilir."
          },
          {
            "san": "d4",
            "label": "6. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqk1nr/pppp1ppp/2n5/b3p3/2BPP3/2P2N2/P4PPP/RNBQK2R b KQkq - 0 6",
            "caption": "Beyaz merkezi açar."
          },
          {
            "san": "exd4",
            "label": "6… ",
            "from": "e5",
            "to": "d4",
            "fen": "r1bqk1nr/pppp1ppp/2n5/b7/2BpP3/2P2N2/P4PPP/RNBQK2R w KQkq - 0 7",
            "caption": "Siyah alır."
          },
          {
            "san": "O-O",
            "label": "7. ",
            "from": "e1",
            "to": "g1",
            "fen": "r1bqk1nr/pppp1ppp/2n5/b7/2BpP3/2P2N2/P4PPP/RNBQ1RK1 b kq - 1 7",
            "caption": "Beyaz piyon eksik ama gelişimde çok önde."
          }
        ],
        "lesson": "Gambitte kaybettiğin piyonu tempo ile geri öde: her hamle bir tehdit olsun.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "DANIMARKA_GAMBITI_01",
        "category": "gambitler",
        "title": "Danimarka Gambiti",
        "summary": "Beyaz iki piyon birden feda eder; karşılığında iki fil a3-f8 ve a2-g8 çaprazlarından Siyah şaha bakar.",
        "keywords": [
          "danimarka",
          "danish",
          "danimarka gambiti",
          "danish gambit",
          "iki piyon feda",
          "cxb2",
          "fxb2",
          "bxb2"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "d4",
            "label": "2. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Merkez oyunu."
          },
          {
            "san": "exd4",
            "label": "2… ",
            "from": "e5",
            "to": "d4",
            "fen": "rnbqkbnr/pppp1ppp/8/8/3pP3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah alır."
          },
          {
            "san": "c3",
            "label": "3. ",
            "from": "c2",
            "to": "c3",
            "fen": "rnbqkbnr/pppp1ppp/8/8/3pP3/2P5/PP3PPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Danimarka: ikinci piyon da feda."
          },
          {
            "san": "dxc3",
            "label": "3… ",
            "from": "d4",
            "to": "c3",
            "fen": "rnbqkbnr/pppp1ppp/8/8/4P3/2p5/PP3PPP/RNBQKBNR w KQkq - 0 4",
            "caption": "Siyah alır."
          },
          {
            "san": "Bc4",
            "label": "4. ",
            "from": "f1",
            "to": "c4",
            "fen": "rnbqkbnr/pppp1ppp/8/8/2B1P3/2p5/PP3PPP/RNBQK1NR b KQkq - 1 4",
            "caption": "Üçüncüyü de teklif eder, f7'ye bakar."
          },
          {
            "san": "cxb2",
            "label": "4… ",
            "from": "c3",
            "to": "b2",
            "fen": "rnbqkbnr/pppp1ppp/8/8/2B1P3/8/Pp3PPP/RNBQK1NR w KQkq - 0 5",
            "caption": "Siyah b2'yi de alır."
          },
          {
            "san": "Bxb2",
            "label": "5. ",
            "from": "c1",
            "to": "b2",
            "fen": "rnbqkbnr/pppp1ppp/8/8/2B1P3/8/PB3PPP/RN1QK1NR b KQkq - 0 5",
            "caption": "İki fil iki uzun çaprazda: f7 ve g7 hedefte."
          }
        ],
        "lesson": "Gambiti kabul edersen d5 ile bir piyonu geri vererek gelişimini yakala.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "ISKOC_GAMBITI_01",
        "category": "gambitler",
        "title": "İskoç Gambiti",
        "summary": "İskoç açılışında Beyaz d4 piyonunu hemen geri almaz, Fc4 ile gelişip f7'ye baskı kurar.",
        "keywords": [
          "iskoc gambiti",
          "scotch gambit",
          "d4 exd4 fc4",
          "d4 exd4 bc4"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah e5'i korur."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Merkez açılır."
          },
          {
            "san": "exd4",
            "label": "3… ",
            "from": "e5",
            "to": "d4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/8/3pP3/5N2/PPP2PPP/RNBQKB1R w KQkq - 0 4",
            "caption": "Siyah alır."
          },
          {
            "san": "Bc4",
            "label": "4. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/2n5/8/2BpP3/5N2/PPP2PPP/RNBQK2R b KQkq - 1 4",
            "caption": "Gambit: piyon yerine gelişim; f7 hedefte."
          }
        ],
        "lesson": "Piyonu hemen geri almak zorunda değilsin; önce taşlarını çıkar.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "VIYANA_GAMBITI_01",
        "category": "gambitler",
        "title": "Viyana Gambiti",
        "summary": "Viyana oyununda Beyaz f4 ile şah gambiti fikrini daha hazırlıklı oynar.",
        "keywords": [
          "viyana",
          "vienna",
          "viyana gambiti",
          "vienna gambit",
          "ac3 af6 f4",
          "nc3 nf6 f4",
          "viyana oyunu"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nc3",
            "label": "2. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/2N5/PPPP1PPP/R1BQKBNR b KQkq - 1 2",
            "caption": "Viyana: önce at, sonra f4."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/4P3/2N5/PPPP1PPP/R1BQKBNR w KQkq - 2 3",
            "caption": "Siyah gelişir."
          },
          {
            "san": "f4",
            "label": "3. ",
            "from": "f2",
            "to": "f4",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/4PP2/2N5/PPPP2PP/R1BQKBNR b KQkq - 0 3",
            "caption": "Viyana gambiti."
          },
          {
            "san": "d5",
            "label": "3… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkb1r/ppp2ppp/5n2/3pp3/4PP2/2N5/PPPP2PP/R1BQKBNR w KQkq - 0 4",
            "caption": "Siyah merkeze en güçlü cevabı verir."
          },
          {
            "san": "fxe5",
            "label": "4. ",
            "from": "f4",
            "to": "e5",
            "fen": "rnbqkb1r/ppp2ppp/5n2/3pP3/4P3/2N5/PPPP2PP/R1BQKBNR b KQkq - 0 4",
            "caption": "Beyaz alır."
          },
          {
            "san": "Nxe4",
            "label": "4… ",
            "from": "f6",
            "to": "e4",
            "fen": "rnbqkb1r/ppp2ppp/8/3pP3/4n3/2N5/PPPP2PP/R1BQKBNR w KQkq - 0 5",
            "caption": "At merkezde aktif."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkb1r/ppp2ppp/8/3pP3/4n3/2N2N2/PPPP2PP/R1BQKB1R b KQkq - 1 5",
            "caption": "Beyaz gelişir; d3 ile atı kovalayacak."
          }
        ],
        "lesson": "Gambite merkezde karşı vuruşla cevap vermek çoğu zaman en iyisidir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "CADILAR_BAYRAMI_01",
        "category": "gambitler",
        "title": "Cadılar Bayramı Gambiti (Halloween)",
        "summary": "Dört at oyununda Beyaz 4.Axe5?! ile bir atı merkez piyonları için feda eder.",
        "keywords": [
          "cadilar bayrami",
          "halloween",
          "halloween gambit",
          "muller schulze",
          "dort at",
          "four knights",
          "axe5 axe5",
          "nxe5 nxe5"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At gelişir."
          },
          {
            "san": "Nc6",
            "label": "2… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/2N2N2/PPPP1PPP/R1BQKB1R b KQkq - 3 3",
            "caption": "Dört at oyunu."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/4P3/2N2N2/PPPP1PPP/R1BQKB1R w KQkq - 4 4",
            "caption": "Siyah gelişir."
          },
          {
            "san": "Nxe5",
            "label": "4. ",
            "from": "f3",
            "to": "e5",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4N3/4P3/2N5/PPPP1PPP/R1BQKB1R b KQkq - 0 4",
            "caption": "Cadılar Bayramı: at bir piyon için feda!"
          },
          {
            "san": "Nxe5",
            "label": "4… ",
            "from": "c6",
            "to": "e5",
            "fen": "r1bqkb1r/pppp1ppp/5n2/4n3/4P3/2N5/PPPP1PPP/R1BQKB1R w KQkq - 0 5",
            "caption": "Siyah atı alır."
          },
          {
            "san": "d4",
            "label": "5. ",
            "from": "d2",
            "to": "d4",
            "fen": "r1bqkb1r/pppp1ppp/5n2/4n3/3PP3/2N5/PPP2PPP/R1BQKB1R b KQkq - 0 5",
            "caption": "Beyaz piyonlarla atı kovalar."
          },
          {
            "san": "Ng6",
            "label": "5… ",
            "from": "e5",
            "to": "g6",
            "fen": "r1bqkb1r/pppp1ppp/5nn1/8/3PP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 1 6",
            "caption": "At çekilir."
          },
          {
            "san": "e5",
            "label": "6. ",
            "from": "e4",
            "to": "e5",
            "fen": "r1bqkb1r/pppp1ppp/5nn1/4P3/3P4/2N5/PPP2PPP/R1BQKB1R b KQkq - 0 6",
            "caption": "Diğer at da kovalanıyor."
          },
          {
            "san": "Ng8",
            "label": "6… ",
            "from": "f6",
            "to": "g8",
            "fen": "r1bqkbnr/pppp1ppp/6n1/4P3/3P4/2N5/PPP2PPP/R1BQKB1R w KQkq - 1 7",
            "caption": "At geri dönmek zorunda."
          },
          {
            "san": "Bc4",
            "label": "7. ",
            "from": "f1",
            "to": "c4",
            "fen": "r1bqkbnr/pppp1ppp/6n1/4P3/2BP4/2N5/PPP2PPP/R1BQK2R b KQkq - 2 7",
            "caption": "Beyaz bir taş eksik ama merkez ve gelişim onun."
          }
        ],
        "lesson": "Rakip taş feda edip piyonlarla kovaladığında, taşı geri vererek gelişimini tamamlayabilirsin.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "LETONYA_GAMBITI_01",
        "category": "gambitler",
        "title": "Letonya Gambiti",
        "summary": "Siyah 2...f5 ile Şah gambitini ters renkle oynar; riskli ve keskin.",
        "keywords": [
          "letonya",
          "latvian",
          "letonya gambiti",
          "latvian gambit",
          "af3 f5",
          "nf3 f5",
          "greco karsi gambiti"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "f5",
            "label": "2… ",
            "from": "f7",
            "to": "f5",
            "fen": "rnbqkbnr/pppp2pp/8/4pp2/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Letonya gambiti: Siyah karşı saldırıya geçer."
          },
          {
            "san": "Nxe5",
            "label": "3. ",
            "from": "f3",
            "to": "e5",
            "fen": "rnbqkbnr/pppp2pp/8/4Np2/4P3/8/PPPP1PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Beyaz piyonu alır."
          },
          {
            "san": "Qf6",
            "label": "3… ",
            "from": "d8",
            "to": "f6",
            "fen": "rnb1kbnr/pppp2pp/5q2/4Np2/4P3/8/PPPP1PPP/RNBQKB1R w KQkq - 1 4",
            "caption": "Vezir atı kovalar."
          },
          {
            "san": "d4",
            "label": "4. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnb1kbnr/pppp2pp/5q2/4Np2/3PP3/8/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Beyaz merkezi sağlamlaştırır."
          },
          {
            "san": "d6",
            "label": "4… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnb1kbnr/ppp3pp/3p1q2/4Np2/3PP3/8/PPP2PPP/RNBQKB1R w KQkq - 0 5",
            "caption": "Siyah atı kovalar."
          },
          {
            "san": "Nc4",
            "label": "5. ",
            "from": "e5",
            "to": "c4",
            "fen": "rnb1kbnr/ppp3pp/3p1q2/5p2/2NPP3/8/PPP2PPP/RNBQKB1R b KQkq - 1 5",
            "caption": "At çekilir."
          },
          {
            "san": "fxe4",
            "label": "5… ",
            "from": "f5",
            "to": "e4",
            "fen": "rnb1kbnr/ppp3pp/3p1q2/8/2NPp3/8/PPP2PPP/RNBQKB1R w KQkq - 0 6",
            "caption": "Siyah e4'ü aldı; şahının önü çok açık."
          }
        ],
        "lesson": "Tempo kaybettiren riskli gambitler, rakip sakin gelişirse geri teper.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "BENKO_GAMBITI_01",
        "category": "gambitler",
        "title": "Benko Gambiti",
        "summary": "Siyah b piyonunu feda ederek a ve b hatlarını açar; uzun vadeli vezir kanadı baskısı alır.",
        "keywords": [
          "benko",
          "benko gambiti",
          "benko gambit",
          "volga",
          "c5 d5 b5",
          "bxa6",
          "fxa6",
          "bxa6 bxa6"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Hint savunması."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/pppppppp/5n2/8/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi genişletir."
          },
          {
            "san": "c5",
            "label": "2… ",
            "from": "c7",
            "to": "c5",
            "fen": "rnbqkb1r/pp1ppppp/5n2/2p5/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah merkeze vurur."
          },
          {
            "san": "d5",
            "label": "3. ",
            "from": "d4",
            "to": "d5",
            "fen": "rnbqkb1r/pp1ppppp/5n2/2pP4/2P5/8/PP2PPPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz piyonu ilerletir."
          },
          {
            "san": "b5",
            "label": "3… ",
            "from": "b7",
            "to": "b5",
            "fen": "rnbqkb1r/p2ppppp/5n2/1ppP4/2P5/8/PP2PPPP/RNBQKBNR w KQkq - 0 4",
            "caption": "Benko gambiti: b piyonu feda."
          },
          {
            "san": "cxb5",
            "label": "4. ",
            "from": "c4",
            "to": "b5",
            "fen": "rnbqkb1r/p2ppppp/5n2/1PpP4/8/8/PP2PPPP/RNBQKBNR b KQkq - 0 4",
            "caption": "Beyaz alır."
          },
          {
            "san": "a6",
            "label": "4… ",
            "from": "a7",
            "to": "a6",
            "fen": "rnbqkb1r/3ppppp/p4n2/1PpP4/8/8/PP2PPPP/RNBQKBNR w KQkq - 0 5",
            "caption": "Siyah ikinci piyonu da teklif eder."
          },
          {
            "san": "bxa6",
            "label": "5. ",
            "from": "b5",
            "to": "a6",
            "fen": "rnbqkb1r/3ppppp/P4n2/2pP4/8/8/PP2PPPP/RNBQKBNR b KQkq - 0 5",
            "caption": "Beyaz alır."
          },
          {
            "san": "Bxa6",
            "label": "5… ",
            "from": "c8",
            "to": "a6",
            "fen": "rn1qkb1r/3ppppp/b4n2/2pP4/8/8/PP2PPPP/RNBQKBNR w KQkq - 0 6",
            "caption": "Fil a6'da; a ve b hatları Siyah kalelerine açıldı."
          }
        ],
        "lesson": "Bazı gambitler hızlı mat için değil, uzun vadeli pozisyon baskısı içindir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "KIENINGER_TUZAGI_01",
        "category": "gambitler",
        "title": "Budapeşte Gambiti: Kieninger Tuzağı",
        "summary": "Budapeşte gambitinde Beyaz 8.axb4?? oynarsa Ad3# çivili e2 piyonu yüzünden mattır.",
        "keywords": [
          "budapeste",
          "budapest",
          "budapeste gambiti",
          "budapest gambit",
          "kieninger",
          "kieninger tuzagi",
          "ad3",
          "nd3",
          "ag4",
          "ng4",
          "c4 e5"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "Nf6",
            "label": "1… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2",
            "caption": "Hint savunması."
          },
          {
            "san": "c4",
            "label": "2. ",
            "from": "c2",
            "to": "c4",
            "fen": "rnbqkb1r/pppppppp/5n2/8/2PP4/8/PP2PPPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz merkezi genişletir."
          },
          {
            "san": "e5",
            "label": "2… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/2PP4/8/PP2PPPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Budapeşte gambiti: e piyonu feda."
          },
          {
            "san": "dxe5",
            "label": "3. ",
            "from": "d4",
            "to": "e5",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4P3/2P5/8/PP2PPPP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz alır."
          },
          {
            "san": "Ng4",
            "label": "3… ",
            "from": "f6",
            "to": "g4",
            "fen": "rnbqkb1r/pppp1ppp/8/4P3/2P3n1/8/PP2PPPP/RNBQKBNR w KQkq - 1 4",
            "caption": "At e5 piyonunu geri almaya gider."
          },
          {
            "san": "Bf4",
            "label": "4. ",
            "from": "c1",
            "to": "f4",
            "fen": "rnbqkb1r/pppp1ppp/8/4P3/2P2Bn1/8/PP2PPPP/RN1QKBNR b KQkq - 2 4",
            "caption": "Fil e5'i korur."
          },
          {
            "san": "Nc6",
            "label": "4… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkb1r/pppp1ppp/2n5/4P3/2P2Bn1/8/PP2PPPP/RN1QKBNR w KQkq - 3 5",
            "caption": "Siyah e5'e ikinci kez saldırır."
          },
          {
            "san": "Nf3",
            "label": "5. ",
            "from": "g1",
            "to": "f3",
            "fen": "r1bqkb1r/pppp1ppp/2n5/4P3/2P2Bn1/5N2/PP2PPPP/RN1QKB1R b KQkq - 4 5",
            "caption": "Beyaz e5'i üçüncü kez korur."
          },
          {
            "san": "Bb4+",
            "label": "5… ",
            "from": "f8",
            "to": "b4",
            "fen": "r1bqk2r/pppp1ppp/2n5/4P3/1bP2Bn1/5N2/PP2PPPP/RN1QKB1R w KQkq - 5 6",
            "caption": "Fil şah çeker."
          },
          {
            "san": "Nbd2",
            "label": "6. ",
            "from": "b1",
            "to": "d2",
            "fen": "r1bqk2r/pppp1ppp/2n5/4P3/1bP2Bn1/5N2/PP1NPPPP/R2QKB1R b KQkq - 6 6",
            "caption": "Beyaz araya at koyar."
          },
          {
            "san": "Qe7",
            "label": "6… ",
            "from": "d8",
            "to": "e7",
            "fen": "r1b1k2r/ppppqppp/2n5/4P3/1bP2Bn1/5N2/PP1NPPPP/R2QKB1R w KQkq - 7 7",
            "caption": "Vezir e hattına gelir: e2 piyonu artık çivili olabilir."
          },
          {
            "san": "a3",
            "label": "7. ",
            "from": "a2",
            "to": "a3",
            "fen": "r1b1k2r/ppppqppp/2n5/4P3/1bP2Bn1/P4N2/1P1NPPPP/R2QKB1R b KQkq - 0 7",
            "caption": "Beyaz fili kovalar."
          },
          {
            "san": "Ngxe5",
            "label": "7… ",
            "from": "g4",
            "to": "e5",
            "fen": "r1b1k2r/ppppqppp/2n5/4n3/1bP2B2/P4N2/1P1NPPPP/R2QKB1R w KQkq - 0 8",
            "caption": "Siyah piyonu geri alır."
          },
          {
            "san": "axb4",
            "label": "8. ",
            "from": "a3",
            "to": "b4",
            "fen": "r1b1k2r/ppppqppp/2n5/4n3/1PP2B2/5N2/1P1NPPPP/R2QKB1R b KQkq - 0 8",
            "caption": "Fili alır ama mat görmedi."
          },
          {
            "san": "Nd3#",
            "label": "8… ",
            "from": "e5",
            "to": "d3",
            "fen": "r1b1k2r/ppppqppp/2n5/8/1PP2B2/3n1N2/1P1NPPPP/R2QKB1R w KQkq - 1 9",
            "caption": "Mat! e2 piyonu e7 vezirine çivili olduğu için atı alamaz."
          }
        ],
        "lesson": "Kendi şahının önündeki piyon çiviliyken o kareyi koruyor sanma.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "STAFFORD_GAMBITI_01",
        "category": "gambitler",
        "title": "Stafford Gambiti (\"Oh no my queen\")",
        "summary": "Petrov'da Siyah e5'i feda eder; 6.Fg5?? Axe4! sonrası Beyaz veziri alırsa Fg4# ile mat olur.",
        "keywords": [
          "stafford",
          "stafford gambiti",
          "stafford gambit",
          "oh no my queen",
          "eric rosen",
          "fg5 axe4",
          "bg5 nxe4",
          "fg4",
          "bg4"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "Nf6",
            "label": "2… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
            "caption": "Petrov savunması."
          },
          {
            "san": "Nxe5",
            "label": "3. ",
            "from": "f3",
            "to": "e5",
            "fen": "rnbqkb1r/pppp1ppp/5n2/4N3/4P3/8/PPPP1PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Beyaz piyonu alır."
          },
          {
            "san": "Nc6",
            "label": "3… ",
            "from": "b8",
            "to": "c6",
            "fen": "r1bqkb1r/pppp1ppp/2n2n2/4N3/4P3/8/PPPP1PPP/RNBQKB1R w KQkq - 1 4",
            "caption": "Stafford gambiti: piyon feda, hızlı gelişim."
          },
          {
            "san": "Nxc6",
            "label": "4. ",
            "from": "e5",
            "to": "c6",
            "fen": "r1bqkb1r/pppp1ppp/2N2n2/8/4P3/8/PPPP1PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Beyaz atı değiştirir."
          },
          {
            "san": "dxc6",
            "label": "4… ",
            "from": "d7",
            "to": "c6",
            "fen": "r1bqkb1r/ppp2ppp/2p2n2/8/4P3/8/PPPP1PPP/RNBQKB1R w KQkq - 0 5",
            "caption": "Siyah alır; d hattı ve fillerin çaprazı açıldı."
          },
          {
            "san": "d3",
            "label": "5. ",
            "from": "d2",
            "to": "d3",
            "fen": "r1bqkb1r/ppp2ppp/2p2n2/8/4P3/3P4/PPP2PPP/RNBQKB1R b KQkq - 0 5",
            "caption": "Beyaz e4'ü korur."
          },
          {
            "san": "Bc5",
            "label": "5… ",
            "from": "f8",
            "to": "c5",
            "fen": "r1bqk2r/ppp2ppp/2p2n2/2b5/4P3/3P4/PPP2PPP/RNBQKB1R w KQkq - 1 6",
            "caption": "Fil f2'ye bakar."
          },
          {
            "san": "Bg5",
            "label": "6. ",
            "from": "c1",
            "to": "g5",
            "fen": "r1bqk2r/ppp2ppp/2p2n2/2b3B1/4P3/3P4/PPP2PPP/RN1QKB1R b KQkq - 2 6",
            "caption": "Beyaz atı çivilediğini sanıyor."
          },
          {
            "san": "Nxe4",
            "label": "6… ",
            "from": "f6",
            "to": "e4",
            "fen": "r1bqk2r/ppp2ppp/2p5/2b3B1/4n3/3P4/PPP2PPP/RN1QKB1R w KQkq - 0 7",
            "caption": "Oh no my queen! Vezir feda gibi görünüyor."
          },
          {
            "san": "Bxd8",
            "label": "7. ",
            "from": "g5",
            "to": "d8",
            "fen": "r1bBk2r/ppp2ppp/2p5/2b5/4n3/3P4/PPP2PPP/RN1QKB1R b KQkq - 0 7",
            "caption": "Beyaz veziri alır."
          },
          {
            "san": "Bxf2+",
            "label": "7… ",
            "from": "c5",
            "to": "f2",
            "fen": "r1bBk2r/ppp2ppp/2p5/8/4n3/3P4/PPP2bPP/RN1QKB1R w KQkq - 0 8",
            "caption": "Fil şah çeker."
          },
          {
            "san": "Ke2",
            "label": "8. ",
            "from": "e1",
            "to": "e2",
            "fen": "r1bBk2r/ppp2ppp/2p5/8/4n3/3P4/PPP1KbPP/RN1Q1B1R b kq - 1 8",
            "caption": "Tek kare."
          },
          {
            "san": "Bg4#",
            "label": "8… ",
            "from": "c8",
            "to": "g4",
            "fen": "r2Bk2r/ppp2ppp/2p5/8/4n1b1/3P4/PPP1KbPP/RN1Q1B1R w kq - 2 9",
            "caption": "Mat! Şahın kaçacak karesi yok."
          }
        ],
        "lesson": "Rakip bir taşı bedava bırakıyorsa önce şahın güvenliğini kontrol et.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "HALOSAR_TUZAGI_01",
        "category": "gambitler",
        "title": "Blackmar-Diemer Gambiti: Halosar Tuzağı",
        "summary": "Blackmar-Diemer'de d4 piyonunu açgözlülükle alan Siyah, 8.Ab5! sonrası Axc7# ile mat olabilir.",
        "keywords": [
          "blackmar",
          "diemer",
          "blackmar diemer",
          "bdg",
          "halosar",
          "halosar tuzagi",
          "ab5",
          "nb5",
          "axc7",
          "nxc7",
          "d4 e4",
          "d4 d5 e4"
        ],
        "moves": [
          {
            "san": "d4",
            "label": "1. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz vezir piyonuyla açar."
          },
          {
            "san": "d5",
            "label": "1… ",
            "from": "d7",
            "to": "d5",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "e4",
            "label": "2. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/ppp1pppp/8/3p4/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2",
            "caption": "Blackmar-Diemer gambiti: e piyonu feda."
          },
          {
            "san": "dxe4",
            "label": "2… ",
            "from": "d5",
            "to": "e4",
            "fen": "rnbqkbnr/ppp1pppp/8/8/3Pp3/8/PPP2PPP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah alır."
          },
          {
            "san": "Nc3",
            "label": "3. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqkbnr/ppp1pppp/8/8/3Pp3/2N5/PPP2PPP/R1BQKBNR b KQkq - 1 3",
            "caption": "Beyaz e4'e saldırır."
          },
          {
            "san": "Nf6",
            "label": "3… ",
            "from": "g8",
            "to": "f6",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/3Pp3/2N5/PPP2PPP/R1BQKBNR w KQkq - 2 4",
            "caption": "Siyah e4'ü korur."
          },
          {
            "san": "f3",
            "label": "4. ",
            "from": "f2",
            "to": "f3",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/3Pp3/2N2P2/PPP3PP/R1BQKBNR b KQkq - 0 4",
            "caption": "İkinci piyon feda: f hattı açılacak."
          },
          {
            "san": "exf3",
            "label": "4… ",
            "from": "e4",
            "to": "f3",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/3P4/2N2p2/PPP3PP/R1BQKBNR w KQkq - 0 5",
            "caption": "Siyah alır."
          },
          {
            "san": "Qxf3",
            "label": "5. ",
            "from": "d1",
            "to": "f3",
            "fen": "rnbqkb1r/ppp1pppp/5n2/8/3P4/2N2Q2/PPP3PP/R1B1KBNR b KQkq - 0 5",
            "caption": "Vezir f hattında ve uzun çaprazda."
          },
          {
            "san": "Qxd4",
            "label": "5… ",
            "from": "d8",
            "to": "d4",
            "fen": "rnb1kb1r/ppp1pppp/5n2/8/3q4/2N2Q2/PPP3PP/R1B1KBNR w KQkq - 0 6",
            "caption": "Siyah d4'ü de alır; açgözlülük."
          },
          {
            "san": "Be3",
            "label": "6. ",
            "from": "c1",
            "to": "e3",
            "fen": "rnb1kb1r/ppp1pppp/5n2/8/3q4/2N1BQ2/PPP3PP/R3KBNR b KQkq - 1 6",
            "caption": "Tempo ile vezir kovalanır."
          },
          {
            "san": "Qb4",
            "label": "6… ",
            "from": "d4",
            "to": "b4",
            "fen": "rnb1kb1r/ppp1pppp/5n2/8/1q6/2N1BQ2/PPP3PP/R3KBNR w KQkq - 2 7",
            "caption": "Vezir b2'ye bakıyor."
          },
          {
            "san": "O-O-O",
            "label": "7. ",
            "from": "e1",
            "to": "c1",
            "fen": "rnb1kb1r/ppp1pppp/5n2/8/1q6/2N1BQ2/PPP3PP/2KR1BNR b kq - 3 7",
            "caption": "Uzun rok: kale d hattına geldi."
          },
          {
            "san": "Bg4",
            "label": "7… ",
            "from": "c8",
            "to": "g4",
            "fen": "rn2kb1r/ppp1pppp/5n2/8/1q4b1/2N1BQ2/PPP3PP/2KR1BNR w kq - 4 8",
            "caption": "Siyah vezire saldırır."
          },
          {
            "san": "Nb5",
            "label": "8. ",
            "from": "c3",
            "to": "b5",
            "fen": "rn2kb1r/ppp1pppp/5n2/1N6/1q4b1/4BQ2/PPP3PP/2KR1BNR b kq - 5 8",
            "caption": "Vezir feda! Tehdit Axc7#."
          },
          {
            "san": "Bxf3",
            "label": "8… ",
            "from": "g4",
            "to": "f3",
            "fen": "rn2kb1r/ppp1pppp/5n2/1N6/1q6/4Bb2/PPP3PP/2KR1BNR w kq - 0 9",
            "caption": "Siyah veziri alır."
          },
          {
            "san": "Nxc7#",
            "label": "9. ",
            "from": "b5",
            "to": "c7",
            "fen": "rn2kb1r/ppN1pppp/5n2/8/1q6/4Bb2/PPP3PP/2KR1BNR b kq - 0 9",
            "caption": "Mat! d7 ve d8 kale tarafından kontrol ediliyor."
          }
        ],
        "lesson": "Gambit piyonlarını almak bedava değildir: gelişim farkı mat getirebilir.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "FROM_GAMBITI_01",
        "category": "gambitler",
        "title": "From Gambiti Tuzağı",
        "summary": "Bird açılışına (1.f4) karşı From gambitinde 4.Ac3?? Vh4+ ve Fxg3# ile Beyaz mat olur.",
        "keywords": [
          "from gambiti",
          "froms gambit",
          "from gambit",
          "bird",
          "bird acilisi",
          "f4 e5",
          "fxe5 d6",
          "fxg3"
        ],
        "moves": [
          {
            "san": "f4",
            "label": "1. ",
            "from": "f2",
            "to": "f4",
            "fen": "rnbqkbnr/pppppppp/8/8/5P2/8/PPPPP1PP/RNBQKBNR b KQkq - 0 1",
            "caption": "Bird açılışı."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/5P2/8/PPPPP1PP/RNBQKBNR w KQkq - 0 2",
            "caption": "From gambiti: Siyah e piyonunu feda eder."
          },
          {
            "san": "fxe5",
            "label": "2. ",
            "from": "f4",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4P3/8/8/PPPPP1PP/RNBQKBNR b KQkq - 0 2",
            "caption": "Beyaz alır."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4P3/8/8/PPPPP1PP/RNBQKBNR w KQkq - 0 3",
            "caption": "Siyah ikinci piyonu da teklif eder."
          },
          {
            "san": "exd6",
            "label": "3. ",
            "from": "e5",
            "to": "d6",
            "fen": "rnbqkbnr/ppp2ppp/3P4/8/8/8/PPPPP1PP/RNBQKBNR b KQkq - 0 3",
            "caption": "Beyaz alır."
          },
          {
            "san": "Bxd6",
            "label": "3… ",
            "from": "f8",
            "to": "d6",
            "fen": "rnbqk1nr/ppp2ppp/3b4/8/8/8/PPPPP1PP/RNBQKBNR w KQkq - 0 4",
            "caption": "Fil g3 karesine bakıyor."
          },
          {
            "san": "Nc3",
            "label": "4. ",
            "from": "b1",
            "to": "c3",
            "fen": "rnbqk1nr/ppp2ppp/3b4/8/8/2N5/PPPPP1PP/R1BQKBNR b KQkq - 1 4",
            "caption": "Beyaz Af3 oynamalıydı; h4 karesi korumasız."
          },
          {
            "san": "Qh4+",
            "label": "4… ",
            "from": "d8",
            "to": "h4",
            "fen": "rnb1k1nr/ppp2ppp/3b4/8/7q/2N5/PPPPP1PP/R1BQKBNR w KQkq - 2 5",
            "caption": "Vezir şah çeker."
          },
          {
            "san": "g3",
            "label": "5. ",
            "from": "g2",
            "to": "g3",
            "fen": "rnb1k1nr/ppp2ppp/3b4/8/7q/2N3P1/PPPPP2P/R1BQKBNR b KQkq - 0 5",
            "caption": "Tek savunma."
          },
          {
            "san": "Qxg3+",
            "label": "5… ",
            "from": "h4",
            "to": "g3",
            "fen": "rnb1k1nr/ppp2ppp/3b4/8/8/2N3q1/PPPPP2P/R1BQKBNR w KQkq - 0 6",
            "caption": "Vezir feda!"
          },
          {
            "san": "hxg3",
            "label": "6. ",
            "from": "h2",
            "to": "g3",
            "fen": "rnb1k1nr/ppp2ppp/3b4/8/8/2N3P1/PPPPP3/R1BQKBNR b KQkq - 0 6",
            "caption": "Beyaz veziri alır."
          },
          {
            "san": "Bxg3#",
            "label": "6… ",
            "from": "d6",
            "to": "g3",
            "fen": "rnb1k1nr/ppp2ppp/8/8/8/2N3b1/PPPPP3/R1BQKBNR w KQkq - 0 7",
            "caption": "Mat! f2 açılmış şah kaçamıyor."
          }
        ],
        "lesson": "f piyonunu erken oynamak e1-h4 çaprazını açar; h4'ü kontrol et.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "KORIDOR_MATI_01",
        "category": "temel-matlar",
        "title": "Koridor Matı (Arka Sıra Matı)",
        "summary": "Rok yapmış şahın önündeki piyonlar kaçış yolunu kapatır; arka sıraya gelen kale mat eder.",
        "keywords": [
          "koridor mati",
          "koridor",
          "arka sira",
          "arka sira mati",
          "son sira mati",
          "back rank",
          "back rank mate",
          "luft",
          "kacis karesi"
        ],
        "moves": [
          {
            "san": "Qe8+",
            "label": "1. ",
            "from": "e2",
            "to": "e8",
            "fen": "r3Q1k1/5ppp/8/8/8/8/5PPP/4R1K1 b - - 1 1",
            "caption": "Vezir feda: e8'e şah."
          },
          {
            "san": "Rxe8",
            "label": "1… ",
            "from": "a8",
            "to": "e8",
            "fen": "4r1k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 2",
            "caption": "Siyah veziri almak zorunda."
          },
          {
            "san": "Rxe8#",
            "label": "2. ",
            "from": "e1",
            "to": "e8",
            "fen": "4R1k1/5ppp/8/8/8/8/5PPP/6K1 b - - 0 2",
            "caption": "Mat! f7, g7, h7 piyonları şahı kendi evinde hapsetti."
          }
        ],
        "lesson": "Rok sonrası h3 veya g3 gibi bir kaçış karesi (luft) aç.",
        "start_fen": "r5k1/5ppp/8/8/8/8/4QPPP/4R1K1 w - - 0 1"
      },
      {
        "id": "BOGMACA_MATI_01",
        "category": "temel-matlar",
        "title": "Boğmaca Matı (Philidor'un Mirası)",
        "summary": "Şah kendi taşlarıyla çevriliyken tek bir at onu köşede mat eder; vezir fedası kaleyi g8'e çeker.",
        "keywords": [
          "bogmaca",
          "bogmaca mati",
          "bogmaci",
          "bogmaci mati",
          "bogucu mat",
          "tek at",
          "kendi tas",
          "philidor mirasi",
          "philidors legacy",
          "philidor legacy",
          "at ile mat",
          "vg8",
          "qg8"
        ],
        "moves": [
          {
            "san": "Qb3+",
            "label": "1. ",
            "from": "d1",
            "to": "b3",
            "fen": "r5k1/pp4pp/8/6N1/8/BQ6/1P4PP/6K1 b - - 1 1",
            "caption": "Vezir a2-g8 çaprazından şah çeker."
          },
          {
            "san": "Kh8",
            "label": "1… ",
            "from": "g8",
            "to": "h8",
            "fen": "r6k/pp4pp/8/6N1/8/BQ6/1P4PP/6K1 w - - 2 2",
            "caption": "Şah köşeye çekilir."
          },
          {
            "san": "Nf7+",
            "label": "2. ",
            "from": "g5",
            "to": "f7",
            "fen": "r6k/pp3Npp/8/8/8/BQ6/1P4PP/6K1 b - - 3 2",
            "caption": "At şah çeker."
          },
          {
            "san": "Kg8",
            "label": "2… ",
            "from": "h8",
            "to": "g8",
            "fen": "r5k1/pp3Npp/8/8/8/BQ6/1P4PP/6K1 w - - 4 3",
            "caption": "Şah geri döner."
          },
          {
            "san": "Nh6+",
            "label": "3. ",
            "from": "f7",
            "to": "h6",
            "fen": "r5k1/pp4pp/7N/8/8/BQ6/1P4PP/6K1 b - - 5 3",
            "caption": "Çifte şah! At ve vezir aynı anda."
          },
          {
            "san": "Kh8",
            "label": "3… ",
            "from": "g8",
            "to": "h8",
            "fen": "r6k/pp4pp/7N/8/8/BQ6/1P4PP/6K1 w - - 6 4",
            "caption": "Şah yine köşeye."
          },
          {
            "san": "Qg8+",
            "label": "4. ",
            "from": "b3",
            "to": "g8",
            "fen": "r5Qk/pp4pp/7N/8/8/B7/1P4PP/6K1 b - - 7 4",
            "caption": "Vezir feda: g8'e kale çekiliyor."
          },
          {
            "san": "Rxg8",
            "label": "4… ",
            "from": "a8",
            "to": "g8",
            "fen": "6rk/pp4pp/7N/8/8/B7/1P4PP/6K1 w - - 0 5",
            "caption": "Siyah veziri kaleyle almak zorunda."
          },
          {
            "san": "Nf7#",
            "label": "5. ",
            "from": "h6",
            "to": "f7",
            "fen": "6rk/pp3Npp/8/8/8/B7/1P4PP/6K1 b - - 1 5",
            "caption": "Boğmaca matı! Şah kendi taşlarıyla çevrili."
          }
        ],
        "lesson": "Köşedeki şahın etrafı kendi taşlarıyla doluysa tek at mat edebilir.",
        "start_fen": "r5k1/pp4pp/8/6N1/8/B7/1P4PP/3Q2K1 w - - 0 1"
      },
      {
        "id": "ANASTASIA_MATI_01",
        "category": "temel-matlar",
        "title": "Anastasia Matı",
        "summary": "e7'deki at g6 ve g8'i kapatır, kale h hattından mat eder.",
        "keywords": [
          "anastasia",
          "anastasia mati",
          "anastasias mate",
          "ae7",
          "ne7",
          "kh3",
          "rh3",
          "vxh7",
          "qxh7"
        ],
        "moves": [
          {
            "san": "Ne7+",
            "label": "1. ",
            "from": "d5",
            "to": "e7",
            "fen": "5rk1/4Nppp/8/7Q/8/4R3/5PPP/6K1 b - - 1 1",
            "caption": "At şah çeker ve g8, g6 karelerini kapatır."
          },
          {
            "san": "Kh8",
            "label": "1… ",
            "from": "g8",
            "to": "h8",
            "fen": "5r1k/4Nppp/8/7Q/8/4R3/5PPP/6K1 w - - 2 2",
            "caption": "Tek kare."
          },
          {
            "san": "Qxh7+",
            "label": "2. ",
            "from": "h5",
            "to": "h7",
            "fen": "5r1k/4NppQ/8/8/8/4R3/5PPP/6K1 b - - 0 2",
            "caption": "Vezir feda: h hattı açılıyor."
          },
          {
            "san": "Kxh7",
            "label": "2… ",
            "from": "h8",
            "to": "h7",
            "fen": "5r2/4Nppk/8/8/8/4R3/5PPP/6K1 w - - 0 3",
            "caption": "Şah veziri almak zorunda."
          },
          {
            "san": "Rh3#",
            "label": "3. ",
            "from": "e3",
            "to": "h3",
            "fen": "5r2/4Nppk/8/8/8/7R/5PPP/6K1 b - - 1 3",
            "caption": "Anastasia matı: at ve kale birlikte."
          }
        ],
        "lesson": "Şah kanadında h hattı açılırsa at+kale ikilisi ölümcül olur.",
        "start_fen": "5rk1/5ppp/8/3N3Q/8/4R3/5PPP/6K1 w - - 0 1"
      },
      {
        "id": "ARAP_MATI_01",
        "category": "temel-matlar",
        "title": "Arap Matı",
        "summary": "Kale ve at köşedeki şahı mat eder: at kaleyi korur, kale şahın kaçış yollarını keser.",
        "keywords": [
          "arap mati",
          "arap",
          "arabian",
          "arabian mate",
          "kale ve at",
          "kale at mati",
          "kh7",
          "rh7"
        ],
        "moves": [
          {
            "san": "Kh8",
            "label": "1… ",
            "from": "g8",
            "to": "h8",
            "fen": "7k/R7/5N2/8/8/8/6PP/6K1 w - - 1 2",
            "caption": "Şah köşeye gider; Şf8 gerekirdi."
          },
          {
            "san": "Rh7#",
            "label": "2. ",
            "from": "a7",
            "to": "h7",
            "fen": "7k/7R/5N2/8/8/8/6PP/6K1 b - - 2 2",
            "caption": "Arap matı: f6'daki at kaleyi korur, g8'i de kapatır."
          }
        ],
        "lesson": "Kale ve at köşede birlikte çok güçlüdür; şahını köşeye sokma.",
        "start_fen": "6k1/R7/5N2/8/8/8/6PP/6K1 b - - 0 1"
      },
      {
        "id": "BODEN_MATI_01",
        "category": "temel-matlar",
        "title": "Boden Matı",
        "summary": "Uzun rok yapmış şaha iki fil çapraz ateşle mat eder; vezir fedası çaprazı açar.",
        "keywords": [
          "boden",
          "boden mati",
          "bodens mate",
          "iki fil",
          "iki fil mati",
          "capraz ates",
          "fa6",
          "ba6",
          "vxc6",
          "qxc6"
        ],
        "moves": [
          {
            "san": "Qxc6+",
            "label": "1. ",
            "from": "f3",
            "to": "c6",
            "fen": "2kr4/pp1n1ppp/2Q5/8/5B2/8/4BPPP/6K1 b - - 0 1",
            "caption": "Vezir feda: b7 piyonu c6'ya çekiliyor."
          },
          {
            "san": "bxc6",
            "label": "1… ",
            "from": "b7",
            "to": "c6",
            "fen": "2kr4/p2n1ppp/2p5/8/5B2/8/4BPPP/6K1 w - - 0 2",
            "caption": "Siyah veziri almak zorunda."
          },
          {
            "san": "Ba6#",
            "label": "2. ",
            "from": "e2",
            "to": "a6",
            "fen": "2kr4/p2n1ppp/B1p5/8/5B2/8/5PPP/6K1 b - - 1 2",
            "caption": "Boden matı: iki fil çapraz ateşle şahı kilitledi."
          }
        ],
        "lesson": "Uzun rokta b7 piyonu çok önemlidir; çaprazları açık bırakma.",
        "start_fen": "2kr4/pp1n1ppp/2n5/8/5B2/5Q2/4BPPP/6K1 w - - 0 1"
      },
      {
        "id": "DAMIANO_MATI_01",
        "category": "temel-matlar",
        "title": "Damiano Matı",
        "summary": "g6 piyonunun koruduğu vezir h7'de mat eder; kale fedası h hattını açar.",
        "keywords": [
          "damiano mati",
          "damianos mate",
          "g6 piyonu",
          "rh8",
          "kh8+",
          "vh7",
          "qh7",
          "kale feda"
        ],
        "moves": [
          {
            "san": "Rh8+",
            "label": "1. ",
            "from": "h1",
            "to": "h8",
            "fen": "5rkR/pp3p2/5PP1/8/8/8/P7/2KQ4 b - - 1 1",
            "caption": "Kale feda: şah h8'e çekiliyor."
          },
          {
            "san": "Kxh8",
            "label": "1… ",
            "from": "g8",
            "to": "h8",
            "fen": "5r1k/pp3p2/5PP1/8/8/8/P7/2KQ4 w - - 0 2",
            "caption": "Siyah kaleyi almak zorunda (g7'yi f6 piyonu tutuyor)."
          },
          {
            "san": "Qh5+",
            "label": "2. ",
            "from": "d1",
            "to": "h5",
            "fen": "5r1k/pp3p2/5PP1/7Q/8/8/P7/2K5 b - - 1 2",
            "caption": "Vezir h hattından şah çeker."
          },
          {
            "san": "Kg8",
            "label": "2… ",
            "from": "h8",
            "to": "g8",
            "fen": "5rk1/pp3p2/5PP1/7Q/8/8/P7/2K5 w - - 2 3",
            "caption": "Tek kare."
          },
          {
            "san": "Qh7#",
            "label": "3. ",
            "from": "h5",
            "to": "h7",
            "fen": "5rk1/pp3p1Q/5PP1/8/8/8/P7/2K5 b - - 3 3",
            "caption": "Damiano matı: vezir g6 piyonuyla korunuyor."
          }
        ],
        "lesson": "Şahın önüne gelen bir piyon, vezir için mükemmel bir destek noktasıdır.",
        "start_fen": "5rk1/pp3p2/5PP1/8/8/8/P7/2KQ3R w - - 0 1"
      },
      {
        "id": "EPOLET_MATI_01",
        "category": "temel-matlar",
        "title": "Epolet Matı (Epaulette)",
        "summary": "Şahın iki yanındaki kendi kaleleri omuz apoletleri gibi kaçışı kapatır; vezir karşıdan mat eder.",
        "keywords": [
          "epolet",
          "epolet mati",
          "epaulette",
          "epaulette mate",
          "apolet",
          "omuz",
          "ve6",
          "qe6"
        ],
        "moves": [
          {
            "san": "Rd8",
            "label": "1… ",
            "from": "a8",
            "to": "d8",
            "fen": "3rkr2/pp4pp/8/8/8/1Q6/PP3PPP/6K1 w - - 1 2",
            "caption": "Kale şahın yanına gelir ve d8 kaçış karesini kapatır."
          },
          {
            "san": "Qe6#",
            "label": "2. ",
            "from": "b3",
            "to": "e6",
            "fen": "3rkr2/pp4pp/4Q3/8/8/8/PP3PPP/6K1 b - - 2 2",
            "caption": "Epolet matı: şahın iki yanındaki kaleler kaçışı engelliyor."
          }
        ],
        "lesson": "Taşlarını şahın yanına yığma; kaçış karelerini kendin kapatırsın.",
        "start_fen": "r3kr2/pp4pp/8/8/8/1Q6/PP3PPP/6K1 b - - 0 1"
      },
      {
        "id": "OPERA_MATI_01",
        "category": "temel-matlar",
        "title": "Opera Matı (Morphy, 1858)",
        "summary": "Morphy'nin Paris operasında oynadığı ünlü oyun: gelişim farkı, fedalar ve kale+fil ile son sıra matı.",
        "keywords": [
          "opera",
          "opera mati",
          "opera game",
          "opera oyunu",
          "morphy",
          "paul morphy",
          "rd8",
          "kd8",
          "1858"
        ],
        "moves": [
          {
            "san": "e4",
            "label": "1. ",
            "from": "e2",
            "to": "e4",
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1",
            "caption": "Beyaz merkeze piyon koyar."
          },
          {
            "san": "e5",
            "label": "1… ",
            "from": "e7",
            "to": "e5",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
            "caption": "Siyah simetrik cevap verir."
          },
          {
            "san": "Nf3",
            "label": "2. ",
            "from": "g1",
            "to": "f3",
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2",
            "caption": "At e5'e saldırır."
          },
          {
            "san": "d6",
            "label": "2… ",
            "from": "d7",
            "to": "d6",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3",
            "caption": "Philidor savunması."
          },
          {
            "san": "d4",
            "label": "3. ",
            "from": "d2",
            "to": "d4",
            "fen": "rnbqkbnr/ppp2ppp/3p4/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3",
            "caption": "Morphy merkezi açar."
          },
          {
            "san": "Bg4",
            "label": "3… ",
            "from": "c8",
            "to": "g4",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4p3/3PP1b1/5N2/PPP2PPP/RNBQKB1R w KQkq - 1 4",
            "caption": "Siyah atı çiviler."
          },
          {
            "san": "dxe5",
            "label": "4. ",
            "from": "d4",
            "to": "e5",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4P3/4P1b1/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 4",
            "caption": "Beyaz piyonu alır."
          },
          {
            "san": "Bxf3",
            "label": "4… ",
            "from": "g4",
            "to": "f3",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4P3/4P3/5b2/PPP2PPP/RNBQKB1R w KQkq - 0 5",
            "caption": "Siyah fili verip atı alır."
          },
          {
            "san": "Qxf3",
            "label": "5. ",
            "from": "d1",
            "to": "f3",
            "fen": "rn1qkbnr/ppp2ppp/3p4/4P3/4P3/5Q2/PPP2PPP/RNB1KB1R b KQkq - 0 5",
            "caption": "Vezir oyuna girer."
          },
          {
            "san": "dxe5",
            "label": "5… ",
            "from": "d6",
            "to": "e5",
            "fen": "rn1qkbnr/ppp2ppp/8/4p3/4P3/5Q2/PPP2PPP/RNB1KB1R w KQkq - 0 6",
            "caption": "Siyah piyonu geri alır."
          },
          {
            "san": "Bc4",
            "label": "6. ",
            "from": "f1",
            "to": "c4",
            "fen": "rn1qkbnr/ppp2ppp/8/4p3/2B1P3/5Q2/PPP2PPP/RNB1K2R b KQkq - 1 6",
            "caption": "Fil f7'ye bakar; tehdit Vb7'yi de kapsıyor."
          },
          {
            "san": "Nf6",
            "label": "6… ",
            "from": "g8",
            "to": "f6",
            "fen": "rn1qkb1r/ppp2ppp/5n2/4p3/2B1P3/5Q2/PPP2PPP/RNB1K2R w KQkq - 2 7",
            "caption": "Siyah f7'yi korumaya çalışır."
          },
          {
            "san": "Qb3",
            "label": "7. ",
            "from": "f3",
            "to": "b3",
            "fen": "rn1qkb1r/ppp2ppp/5n2/4p3/2B1P3/1Q6/PPP2PPP/RNB1K2R b KQkq - 3 7",
            "caption": "Çifte tehdit: f7 ve b7."
          },
          {
            "san": "Qe7",
            "label": "7… ",
            "from": "d8",
            "to": "e7",
            "fen": "rn2kb1r/ppp1qppp/5n2/4p3/2B1P3/1Q6/PPP2PPP/RNB1K2R w KQkq - 4 8",
            "caption": "Siyah f7'yi korur."
          },
          {
            "san": "Nc3",
            "label": "8. ",
            "from": "b1",
            "to": "c3",
            "fen": "rn2kb1r/ppp1qppp/5n2/4p3/2B1P3/1QN5/PPP2PPP/R1B1K2R b KQkq - 5 8",
            "caption": "Morphy piyon almaz, gelişir."
          },
          {
            "san": "c6",
            "label": "8… ",
            "from": "c7",
            "to": "c6",
            "fen": "rn2kb1r/pp2qppp/2p2n2/4p3/2B1P3/1QN5/PPP2PPP/R1B1K2R w KQkq - 0 9",
            "caption": "Siyah b5 ile fil yolunu kapatmak ister."
          },
          {
            "san": "Bg5",
            "label": "9. ",
            "from": "c1",
            "to": "g5",
            "fen": "rn2kb1r/pp2qppp/2p2n2/4p1B1/2B1P3/1QN5/PPP2PPP/R3K2R b KQkq - 1 9",
            "caption": "Fil f6 atını çiviler."
          },
          {
            "san": "b5",
            "label": "9… ",
            "from": "b7",
            "to": "b5",
            "fen": "rn2kb1r/p3qppp/2p2n2/1p2p1B1/2B1P3/1QN5/PPP2PPP/R3K2R w KQkq - 0 10",
            "caption": "Siyah fili kovalar."
          },
          {
            "san": "Nxb5",
            "label": "10. ",
            "from": "c3",
            "to": "b5",
            "fen": "rn2kb1r/p3qppp/2p2n2/1N2p1B1/2B1P3/1Q6/PPP2PPP/R3K2R b KQkq - 0 10",
            "caption": "At feda: gelişim farkı her şey."
          },
          {
            "san": "cxb5",
            "label": "10… ",
            "from": "c6",
            "to": "b5",
            "fen": "rn2kb1r/p3qppp/5n2/1p2p1B1/2B1P3/1Q6/PPP2PPP/R3K2R w KQkq - 0 11",
            "caption": "Siyah alır."
          },
          {
            "san": "Bxb5+",
            "label": "11. ",
            "from": "c4",
            "to": "b5",
            "fen": "rn2kb1r/p3qppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/R3K2R b KQkq - 0 11",
            "caption": "Fil şah çeker."
          },
          {
            "san": "Nbd7",
            "label": "11… ",
            "from": "b8",
            "to": "d7",
            "fen": "r3kb1r/p2nqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/R3K2R w KQkq - 1 12",
            "caption": "Siyah araya at koyar; d7 çivili."
          },
          {
            "san": "O-O-O",
            "label": "12. ",
            "from": "e1",
            "to": "c1",
            "fen": "r3kb1r/p2nqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/2KR3R b kq - 2 12",
            "caption": "Uzun rok: kale d hattında."
          },
          {
            "san": "Rd8",
            "label": "12… ",
            "from": "a8",
            "to": "d8",
            "fen": "3rkb1r/p2nqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/2KR3R w k - 3 13",
            "caption": "Siyah d7'yi korur."
          },
          {
            "san": "Rxd7",
            "label": "13. ",
            "from": "d1",
            "to": "d7",
            "fen": "3rkb1r/p2Rqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/2K4R b k - 0 13",
            "caption": "Kale feda."
          },
          {
            "san": "Rxd7",
            "label": "13… ",
            "from": "d8",
            "to": "d7",
            "fen": "4kb1r/p2rqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/2K4R w k - 0 14",
            "caption": "Siyah alır."
          },
          {
            "san": "Rd1",
            "label": "14. ",
            "from": "h1",
            "to": "d1",
            "fen": "4kb1r/p2rqppp/5n2/1B2p1B1/4P3/1Q6/PPP2PPP/2KR4 b k - 1 14",
            "caption": "Diğer kale de d hattına gelir."
          },
          {
            "san": "Qe6",
            "label": "14… ",
            "from": "e7",
            "to": "e6",
            "fen": "4kb1r/p2r1ppp/4qn2/1B2p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 2 15",
            "caption": "Siyah vezir değişimi ister."
          },
          {
            "san": "Bxd7+",
            "label": "15. ",
            "from": "b5",
            "to": "d7",
            "fen": "4kb1r/p2B1ppp/4qn2/4p1B1/4P3/1Q6/PPP2PPP/2KR4 b k - 0 15",
            "caption": "Fil şah çekerek kaleyi alır."
          },
          {
            "san": "Nxd7",
            "label": "15… ",
            "from": "f6",
            "to": "d7",
            "fen": "4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16",
            "caption": "Siyah alır."
          },
          {
            "san": "Qb8+",
            "label": "16. ",
            "from": "b3",
            "to": "b8",
            "fen": "1Q2kb1r/p2n1ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 b k - 1 16",
            "caption": "Vezir feda!"
          },
          {
            "san": "Nxb8",
            "label": "16… ",
            "from": "d7",
            "to": "b8",
            "fen": "1n2kb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 w k - 0 17",
            "caption": "Siyah veziri almak zorunda."
          },
          {
            "san": "Rd8#",
            "label": "17. ",
            "from": "d1",
            "to": "d8",
            "fen": "1n1Rkb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2K5 b k - 1 17",
            "caption": "Opera matı: g5 fili d8 kalesini korur."
          }
        ],
        "lesson": "Gelişim farkı taş fazlasından önemlidir: Morphy her hamlede yeni bir taşı oyuna soktu.",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      },
      {
        "id": "GRECO_MATI_01",
        "category": "temel-matlar",
        "title": "Greco Matı",
        "summary": "c4 fili g8'i kapatır; at fedası h hattını açar ve vezir h4'ten mat eder.",
        "keywords": [
          "greco",
          "greco mati",
          "grecos mate",
          "ag6",
          "ng6",
          "hxg6",
          "vh4#",
          "fil g8"
        ],
        "moves": [
          {
            "san": "Ng6+",
            "label": "1. ",
            "from": "e5",
            "to": "g6",
            "fen": "5r1k/6pp/6N1/8/2B5/8/PP4PP/4Q1K1 b - - 1 1",
            "caption": "At feda ve şah: h7 piyonu atı almak zorunda."
          },
          {
            "san": "hxg6",
            "label": "1… ",
            "from": "h7",
            "to": "g6",
            "fen": "5r1k/6p1/6p1/8/2B5/8/PP4PP/4Q1K1 w - - 0 2",
            "caption": "Tek hamle; g8'i c4 fili tutuyor."
          },
          {
            "san": "Qh4#",
            "label": "2. ",
            "from": "e1",
            "to": "h4",
            "fen": "5r1k/6p1/6p1/8/2B4Q/8/PP4PP/6K1 b - - 1 2",
            "caption": "Greco matı: h hattı açıldı, g8 fil kontrolünde."
          }
        ],
        "lesson": "Şahın önündeki h piyonu yer değiştirirse h hattı açılır; çapraz fillere dikkat.",
        "start_fen": "5r1k/6pp/8/4N3/2B5/8/PP4PP/4Q1K1 w - - 0 1"
      },
      {
        "id": "MERDIVEN_MATI_01",
        "category": "temel-matlar",
        "title": "Merdiven Matı (İki Kale ile Mat)",
        "summary": "İki kale sırayla şah çekerek şahı tahtanın kenarına iter; en temel oyun sonu matı.",
        "keywords": [
          "merdiven",
          "merdiven mati",
          "iki kale",
          "iki kale ile mat",
          "ladder mate",
          "lawnmower",
          "cim bicme",
          "kale kale"
        ],
        "moves": [
          {
            "san": "Rb6+",
            "label": "1. ",
            "from": "b1",
            "to": "b6",
            "fen": "8/8/1R2k3/R7/8/8/8/7K b - - 1 1",
            "caption": "Birinci kale şah çeker, şah 7. sıraya iniyor."
          },
          {
            "san": "Kf7",
            "label": "1… ",
            "from": "e6",
            "to": "f7",
            "fen": "8/5k2/1R6/R7/8/8/8/7K w - - 2 2",
            "caption": "Şah yukarı itildi."
          },
          {
            "san": "Ra7+",
            "label": "2. ",
            "from": "a5",
            "to": "a7",
            "fen": "8/R4k2/1R6/8/8/8/8/7K b - - 3 2",
            "caption": "İkinci kale 7. sırayı kapatır."
          },
          {
            "san": "Kg8",
            "label": "2… ",
            "from": "f7",
            "to": "g8",
            "fen": "6k1/R7/1R6/8/8/8/8/7K w - - 4 3",
            "caption": "Şah son sıraya itildi."
          },
          {
            "san": "Rb8#",
            "label": "3. ",
            "from": "b6",
            "to": "b8",
            "fen": "1R4k1/R7/8/8/8/8/8/7K b - - 5 3",
            "caption": "Merdiven matı: kaleler sırayla basamak gibi ilerledi."
          }
        ],
        "lesson": "İki kale ile mat için şahı yaklaştırmaya gerek yok; kaleler birbirini korur ve şahı iter.",
        "start_fen": "8/8/4k3/R7/8/8/8/1R5K w - - 0 1"
      },
      {
        "id": "VEZIR_MATI_01",
        "category": "temel-matlar",
        "title": "Vezir ve Şah ile Mat",
        "summary": "Tek vezirle mat: şah vezirini korur, vezir rakip şahın yanına yerleşir.",
        "keywords": [
          "vezir ile mat",
          "vezir sah mat",
          "vezir ve sah",
          "queen mate",
          "kq vs k",
          "tek vezir",
          "vg7",
          "qg7"
        ],
        "moves": [
          {
            "san": "Kf6",
            "label": "1. ",
            "from": "f5",
            "to": "f6",
            "fen": "7k/8/5K2/8/8/8/8/6Q1 b - - 1 1",
            "caption": "Beyaz şah yaklaşır; vezir yalnız mat edemez."
          },
          {
            "san": "Kh7",
            "label": "1… ",
            "from": "h8",
            "to": "h7",
            "fen": "8/7k/5K2/8/8/8/8/6Q1 w - - 2 2",
            "caption": "Siyah şah köşede dolaşıyor."
          },
          {
            "san": "Qg7#",
            "label": "2. ",
            "from": "g1",
            "to": "g7",
            "fen": "8/6Qk/5K2/8/8/8/8/8 b - - 3 2",
            "caption": "Mat! Vezir şah tarafından korunuyor."
          }
        ],
        "lesson": "Vezirle matta pat tehlikesine dikkat: rakip şaha her zaman bir kare bırak.",
        "start_fen": "7k/8/8/5K2/8/8/8/6Q1 w - - 0 1"
      },
      {
        "id": "KALE_MATI_01",
        "category": "temel-matlar",
        "title": "Kale ve Şah ile Mat",
        "summary": "Tek kaleyle mat: şahlar karşı karşıya gelince kale son sıradan mat eder.",
        "keywords": [
          "kale ile mat",
          "kale sah mat",
          "kale ve sah",
          "rook mate",
          "kr vs k",
          "tek kale",
          "ka8",
          "ra8"
        ],
        "moves": [
          {
            "san": "Kh8",
            "label": "1… ",
            "from": "g8",
            "to": "h8",
            "fen": "7k/8/6K1/8/8/8/8/R7 w - - 1 2",
            "caption": "Siyah şah köşeye gider."
          },
          {
            "san": "Ra8#",
            "label": "2. ",
            "from": "a1",
            "to": "a8",
            "fen": "R6k/8/6K1/8/8/8/8/8 b - - 2 2",
            "caption": "Mat! Şah g7 ve h7'ye çıkamıyor, son sıra kalede."
          }
        ],
        "lesson": "Kale ile matta şahını rakip şahın karşısına getir, kale son sırayı kapatsın.",
        "start_fen": "6k1/8/6K1/8/8/8/8/R7 b - - 0 1"
      },
      {
        "id": "FALLBACK_01",
        "category": "fallback",
        "title": "Bu soruyu tanımadım",
        "summary": "Sorunu katalogdaki bir tuzakla eşleştiremedim. Tuzak adını, açılışı veya hamleleri (ör. 'Vh5 Fc4') yazmayı dene.",
        "keywords": [],
        "moves": [],
        "lesson": "Örnek sorular: 'Çoban matından nasıl korunurum?', 'Kızarmış ciğer nedir?', 'Caro-Kann'da hangi tuzak var?'",
        "start_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
      }
    ]
  };
  g.SATRANC_CATALOG = DATA;
  if (typeof module !== "undefined" && module.exports) module.exports = DATA;
})(typeof globalThis !== "undefined" ? globalThis : this);
