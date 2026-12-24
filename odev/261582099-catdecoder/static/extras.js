
// ========================================
// CATDECODER - EXTRA FEATURES
// ========================================

(() => {

    // 1. ŞANSLI KEDİ - 20 FARKLI MESAJ

    const catFortunes = [
        "Bugün kötü bir gün olabilir ama biraz uyku her şeyi çözer. Miyavca şanslar! 🐾",

        "Harika bir gün olacak! Kuyruğunu dik tut! ☀️",

        "Bugün evren senin için mırlıyor. ✨",

        "Bir kutu kadar küçük bir mutluluk seni bekliyor. 📦",

        "Bugün hiçbir şey yapmamak da bir başarıdır. Biraz uyu. 😴",

        "Kedi şansın bugün zirvede! Hayallerinin peşinden koş! 🍀",

        "Biraz kaos, biraz mama, bolca mutluluk! 🐟",

        "Bugün dokuz canından birini maceraya ayır. 🌈",

        "Sorunlarını masanın üzerinden aşağı it. Kediler böyle yapıyor. 😼",

        "Bugün çok çalışmana gerek yok. Zaten yeterince tatlısın. 💗",

        "Yıldızlar bugün sana bir kutu ve sınırsız mama vaat ediyor. ⭐",

        "Birisi seni sinirlendirirse ona uzun uzun bak ve uzaklaş. 👀",

        "Bugün seni bekleyen güzel bir sürpriz olabilir. Mama kabını kontrol et! 🐱",

        "Kendine güven! Kediler hiçbir zaman düştüklerini kabul etmez. 😎",

        "Bugün sosyal pilin bitmiş olabilir. Bir köşeye kıvrılmak serbest. 💤",

        "Şans bugün senden yana ama önce kahvaltı yapmalısın. 🍳",

        "Planların bozulursa yeni bir plan yap: Güneşin altında uyu. 🌞",

        "Bugün biraz yaramazlık yapabilirsin. Kimse bu kadar tatlı birine kızamaz. 😽",

        "Hayat kısa, mama kabı küçük. Güzel anların tadını çıkar! 💖",

        "Bugün tüm negatif enerjilere tısla! Miyavsal güç seninle olsun. 🔮"
    ];

    const fortuneText =
        document.getElementById("catFortune");

    const fortuneButton =
        document.getElementById("fortuneBtn");

    let currentFortune = -1;

    // Yerel tarihe göre günlük fal

    function getToday() {

        const now = new Date();

        return [
            now.getFullYear(),
            now.getMonth() + 1,
            now.getDate()
        ].join("-");
    }

    function randomFortune() {

        let index;

        do {
            index = Math.floor(
                Math.random() * catFortunes.length
            );
        } while (
            index === currentFortune
        );

        return index;
    }

    function showFortune(index) {

        currentFortune = index;

        fortuneText.textContent =
            catFortunes[index];

        fortuneText.classList.remove(
            "fortune-animation"
        );

        void fortuneText.offsetWidth;

        fortuneText.classList.add(
            "fortune-animation"
        );

        // Günün mesajını tarayıcıya kaydet

        try {

            localStorage.setItem(
                "catdecoder-fortune",
                JSON.stringify({
                    date: getToday(),
                    index: index
                })
            );

        } catch (error) {
            // Depolama kapalı olsa da özellik çalışır.
        }
    }

    function loadDailyFortune() {

        try {

            const saved = JSON.parse(
                localStorage.getItem(
                    "catdecoder-fortune"
                )
            );

            if (
                saved &&
                saved.date === getToday() &&
                Number.isInteger(saved.index) &&
                saved.index >= 0 &&
                saved.index < catFortunes.length
            ) {

                showFortune(saved.index);
                return;
            }

        } catch (error) {
            // Yeni fal oluştur.
        }

        showFortune(randomFortune());
    }

    if (fortuneText && fortuneButton) {

        loadDailyFortune();

        fortuneButton.addEventListener(
            "click",
            () => showFortune(randomFortune())
        );
    }


    // ========================================
    // 2. YENİ DAVRANIŞ KEŞFET
    // ========================================

    const discoverBtn =
        document.getElementById("discoverBtn");

    const discoveryResult =
        document.getElementById("discoveryResult");

    const discoveryVideo =
        document.getElementById("discoveryVideo");

    const discoveryTitle =
        document.getElementById("discoveryTitle");

    const discoveryCategory =
        document.getElementById("discoveryCategory");

    const discoveryTranscript =
        document.getElementById("discoveryTranscript");

    const categoryNames = {
        behavior: "Davranış",
        body_language: "Beden Dili",
        vocalization: "Sesler"
    };

    let behaviorClips = [];

    let lastClipId = null;


    async function loadBehaviorClips() {

        const response = await fetch("/api/clips");

        if (!response.ok) {
            throw new Error("Klipler yüklenemedi.");
        }

        const clips = await response.json();

        // Bekleme ve fallback videolarını çıkar.

        behaviorClips = clips.filter(clip =>
            clip.clip_id !== "waiting" &&
            clip.clip_id !== "fallback"
        );
    }


    async function discoverBehavior() {

        discoverBtn.disabled = true;

        try {

            if (behaviorClips.length === 0) {
                await loadBehaviorClips();
            }

            // Aynı davranışın art arda gelmesini önle.

            let available = behaviorClips.filter(
                clip => clip.clip_id !== lastClipId
            );

            if (available.length === 0) {
                available = behaviorClips;
            }

            if (available.length === 0) {
                throw new Error("Davranış bulunamadı.");
            }

            const randomIndex = Math.floor(
                Math.random() * available.length
            );

            const clip = available[randomIndex];

            lastClipId = clip.clip_id;

            // Ana videoyu durdur.

            const mainVideo =
                document.getElementById("catVideo");

            if (mainVideo) {
                mainVideo.pause();
            }

            discoveryVideo.pause();

            discoveryVideo.src =
                "/" + clip.file.replace(/^\/+/, "");

            discoveryVideo.load();

            discoveryTitle.textContent =
                clip.title;

            discoveryCategory.textContent =
                categoryNames[clip.category] ||
                clip.category;

            discoveryTranscript.textContent =
                clip.transcript;

            discoveryVideo.hidden = false;

            discoveryResult.hidden = false;

            discoveryVideo.play().catch(() => {
                // Kullanıcı oynatma tuşuna basabilir.
            });

        } catch (error) {

            discoveryVideo.pause();
            discoveryVideo.hidden = true;
            discoveryResult.hidden = false;

            discoveryCategory.textContent = "";
            discoveryTitle.textContent =
                "Minik bir pati sorunu!";

            discoveryTranscript.textContent =
                "Davranış şu anda yüklenemedi. Tekrar deneyebilirsin.";

        } finally {

            discoverBtn.disabled = false;
        }
    }

    if (discoverBtn && discoveryVideo) {

        discoverBtn.addEventListener(
            "click",
            discoverBehavior
        );

        // Ana video başladığında keşif videosunu durdur.

        const mainVideo =
            document.getElementById("catVideo");

        if (mainVideo) {

            mainVideo.addEventListener("play", () => {
                discoveryVideo.pause();
            });
        }
    }

})();
