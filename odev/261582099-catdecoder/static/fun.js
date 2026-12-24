
/* CATDECODER V2 - FUN MODULES */

(() => {

    const $ = id => document.getElementById(id);

    // ========================================
    // 1. KEDININ GOZUNDEKI SEN
    // ========================================

    const questions = [

        {
            text: "Kedin sabah seni neden uyandırıyor?",
            answers: [
                ["Mama vermem için", "food"],
                ["Beni sevdiği için", "love"],
                ["Kapıyı açmam için", "servant"]
            ]
        },

        {
            text: "Bilgisayar başındayken kedin ne yapıyor?",
            answers: [
                ["Klavyemin üzerine yatıyor", "servant"],
                ["Kucağıma gelip uyuyor", "warm"],
                ["Bana uzaktan bakıyor", "royal"]
            ]
        },

        {
            text: "Kedin sana miyavladığında ne yaparsın?",
            answers: [
                ["Hemen mama veririm", "food"],
                ["Onunla konuşurum", "love"],
                ["Emirlerini yerine getiririm", "servant"]
            ]
        },

        {
            text: "Kedin yatağın tamamını kaplarsa?",
            answers: [
                ["Kenarında uyurum", "royal"],
                ["Ona sarılırım", "love"],
                ["Battaniyemi paylaşırım", "warm"]
            ]
        }

    ];

    const identities = {

        food: {
            emoji: "🍗",
            title: "Mama Bakanı",
            description:
                "Kedinin gözünde en önemli görevin " +
                "mama ekonomisini yönetmek. " +
                "Bakanlığın 7/24 açık."
        },

        love: {
            emoji: "💗",
            title: "Baş Sevgi Memuru",
            description:
                "Kedinin özel insanısın. " +
                "Sevilme hizmetlerin oldukça başarılı."
        },

        servant: {
            emoji: "🛎️",
            title: "Kraliyet Hizmetkârı",
            description:
                "Kapıları açmak, oyuncakları bulmak " +
                "ve bütün miyavlara cevap vermek " +
                "senin resmi görevin."
        },

        warm: {
            emoji: "☀️",
            title: "Yürüyen Isıtıcı",
            description:
                "Kedinin en sevdiği taşınabilir " +
                "ısıtma cihazısın. " +
                "Konfor seviyen beş yıldız."
        },

        royal: {
            emoji: "👑",
            title: "Kraliyet Hanedanı Üyesi",
            description:
                "Kedin seni ailesine kabul etmiş. " +
                "Ancak evin gerçek sahibi hâlâ kendisi."
        }

    };

    questions.forEach((question, index) => {

        const group = document.createElement("fieldset");

        group.className = "identity-question";

        const legend = document.createElement("legend");

        legend.textContent =
            `${index + 1}. ${question.text}`;

        group.appendChild(legend);

        question.answers.forEach(([label, value]) => {

            const option = document.createElement("label");

            const radio = document.createElement("input");

            radio.type = "radio";
            radio.name = `identity-${index}`;
            radio.value = value;

            option.appendChild(radio);

            option.appendChild(
                document.createTextNode(label)
            );

            group.appendChild(option);

        });

        $("identityQuestions").appendChild(group);

    });

    $("identityBtn").addEventListener("click", () => {

        const scores = {};

        for (let i = 0; i < questions.length; i++) {

            const selected = document.querySelector(
                `input[name="identity-${i}"]:checked`
            );

            if (!selected) {

                $("identityResult").hidden = false;
                $("identityEmoji").textContent = "🐱";

                $("identityTitle").textContent =
                    "Bir saniye!";

                $("identityDescription").textContent =
                    "Kedin karar vermeden önce " +
                    "bütün soruları cevaplamalısın.";

                return;
            }

            scores[selected.value] =
                (scores[selected.value] || 0) + 1;

        }

        const winner = Object.keys(scores).sort(
            (a, b) => scores[b] - scores[a]
        )[0];

        const identity = identities[winner];

        $("identityEmoji").textContent = identity.emoji;
        $("identityTitle").textContent = identity.title;

        $("identityDescription").textContent =
            identity.description;

        $("identityResult").hidden = false;

        celebrate($("identityResult"));

    });


    // ========================================
    // 2. GIZLI MIYAV
    // ========================================

    const STORAGE_KEY = "catdecoder-v2-secret-paws";

    const MAX_PAWS = 10;

    let count = 0;

    try {

        const saved = Number(
            localStorage.getItem(STORAGE_KEY)
        );

        count = Number.isFinite(saved)
            ? Math.max(0, Math.min(MAX_PAWS, Math.floor(saved)))
            : 0;

    } catch {}

    const achievements = [

        "İlk pati! Miyav dedektifliğine hoş geldin.",
        "İkinci pati! Kediler seni izliyor.",
        "Üç pati! Pati avcısı oldun.",
        "Dört pati! Gizli kedi birimine kabul edildin.",
        "Beş pati! Profesyonel Miyav Dedektifi.",
        "Altı pati! Kediler senden şüpheleniyor.",
        "Yedi pati! Gizli Pati Ajanı.",
        "Sekiz pati! Miyav istihbarat uzmanı.",
        "Dokuz pati! Son bir pati kaldı.",
        "EFSANEVİ PATİ AVCISI! Koleksiyon tamamlandı."

    ];

    let spawnTimer;
    let hideTimer;
    let toastTimer;

    function updateCollection() {

        $("secretCount").textContent =
            `${count} / ${MAX_PAWS}`;

        $("secretProgressBar").style.width =
            `${count / MAX_PAWS * 100}%`;

        $("pawCollection").replaceChildren();

        for (let i = 0; i < MAX_PAWS; i++) {

            const paw = document.createElement("span");

            paw.textContent = "🐾";

            paw.className =
                i < count ? "collected" : "uncollected";

            $("pawCollection").appendChild(paw);

        }

        $("secretAchievement").textContent =
            count > 0
                ? achievements[count - 1]
                : "Henüz bir başarım kazanmadın.";

    }

    function saveCollection() {

        try {

            localStorage.setItem(STORAGE_KEY, count);

        } catch {}

    }

    function schedulePaw() {

        clearTimeout(spawnTimer);

        if (count >= MAX_PAWS) {
            return;
        }

        spawnTimer = setTimeout(
            spawnPaw,
            7000 + Math.random() * 8000
        );

    }

    function spawnPaw() {

        if (count >= MAX_PAWS) {
            return;
        }

        if (document.hidden) {
            schedulePaw();
            return;
        }

        const paw = $("hiddenPaw");

        const positions = [
            {left: "12px", top: "25%"},
            {left: "12px", top: "70%"},
            {left: "calc(100% - 64px)", top: "25%"},
            {left: "calc(100% - 64px)", top: "70%"}
        ];

        const position = positions[
            Math.floor(Math.random() * positions.length)
        ];

        paw.style.left = position.left;
        paw.style.top = position.top;

        paw.hidden = false;

        hideTimer = setTimeout(() => {

            paw.hidden = true;

            schedulePaw();

        }, 7000);

    }

    $("hiddenPaw").addEventListener("click", () => {

        if (count >= MAX_PAWS) {
            return;
        }

        clearTimeout(hideTimer);

        count++;

        $("hiddenPaw").hidden = true;

        saveCollection();
        updateCollection();

        $("secretToast").textContent =
            achievements[count - 1];

        $("secretToast").hidden = false;

        clearTimeout(toastTimer);

        toastTimer = setTimeout(() => {

            $("secretToast").hidden = true;

        }, 4500);

        celebrate($("secretToast"));

        schedulePaw();

    });

    $("secretReset").addEventListener("click", () => {

        if (!confirm("Pati koleksiyonu sıfırlansın mı?")) {
            return;
        }

        clearTimeout(spawnTimer);
        clearTimeout(hideTimer);
        clearTimeout(toastTimer);

        count = 0;

        $("hiddenPaw").hidden = true;
        $("secretToast").hidden = true;

        saveCollection();
        updateCollection();
        schedulePaw();

    });

    updateCollection();
    schedulePaw();


    // ========================================
    // 3. KEDI SABIKA KAYDI
    // ========================================

    const crimes = [

        "Gece 03.00'te evde koşmak",
        "Bardakları masadan aşağı atmak",
        "Klavye işgali",
        "Mama hırsızlığı",
        "Tuvalete yalnız girmeme izin vermemek",
        "Saksıları kazmak",
        "Yeni alınan yatağı reddedip kutuda uyumak",
        "Kapıyı açtırıp içeri girmemek",
        "Uyuyan insanı patiyle uyandırmak",
        "Koltuğu tırmalamak"

    ];

    crimes.forEach((crime, index) => {

        const label = document.createElement("label");

        label.className = "crime-option";

        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.value = String(index);

        label.appendChild(checkbox);

        label.appendChild(
            document.createTextNode(crime)
        );

        $("crimeList").appendChild(label);

    });

    const verdicts = [

        {
            min: 0,
            rank: "Masum Pati",
            verdict:
                "Şüpheli hakkında yeterli delil bulunamadı. " +
                "Dava düşürüldü."
        },

        {
            min: 1,
            rank: "Ufak Çaplı Miyav Suçlusu",
            verdict:
                "Şüpheliye sözlü uyarı verildi. " +
                "Bir daha yapmayacağına dair " +
                "hiçbir güvence alınamadı."
        },

        {
            min: 3,
            rank: "Mahalle Pati Mafyası",
            verdict:
                "Şüphelinin evde organize " +
                "yaramazlık faaliyetleri tespit edildi."
        },

        {
            min: 6,
            rank: "Azılı Pati Suçlusu",
            verdict:
                "Şüpheliye oyuncakla oynama " +
                "ve bolca sevgi tavsiye edildi. " +
                "Gerçek ceza uygulanmayacaktır."
        },

        {
            min: 9,
            rank: "Uluslararası Miyav Suçlusu",
            verdict:
                "Şüpheli bütün evi ele geçirmiştir. " +
                "Ev halkı teslim olmuş, " +
                "yönetim tamamen kediye geçmiştir."
        }

    ];

    $("crimeBtn").addEventListener("click", () => {

        const total = document.querySelectorAll(
            "#crimeList input:checked"
        ).length;

        const verdict = [...verdicts].reverse().find(
            item => total >= item.min
        );

        $("crimeRank").textContent = verdict.rank;

        $("crimeScore").textContent =
            `Suç sayısı: ${total} / ${crimes.length}`;

        $("crimeVerdict").textContent =
            verdict.verdict;

        $("crimeResult").hidden = false;

        celebrate($("crimeResult"));

    });


    // ========================================
    // ORTAK KUTLAMA ANIMASYONU
    // ========================================

    function celebrate(element) {

        if (window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches) {
            return;
        }

        const rect = element.getBoundingClientRect();

        const emojis = ["✨", "🐾", "💗", "⭐"];

        for (let i = 0; i < 12; i++) {

            const particle = document.createElement("span");

            particle.className = "fun-particle";

            particle.textContent =
                emojis[i % emojis.length];

            particle.style.left =
                `${rect.left + rect.width / 2}px`;

            particle.style.top =
                `${rect.top + rect.height / 2}px`;

            particle.style.setProperty(
                "--dx",
                `${Math.random() * 180 - 90}px`
            );

            particle.style.setProperty(
                "--dy",
                `${-40 - Math.random() * 120}px`
            );

            document.body.appendChild(particle);

            setTimeout(() => particle.remove(), 1000);

        }

    }

})();
