
// ========================================
// CATDECODER - GÖRSEL EFEKTLER
// ========================================

(() => {

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );


    // ========================================
    // 1. FAREYİ TAKİP EDEN PATİLER
    // ========================================

    let lastPawTime = 0;

    const pawFilters = [
        "sepia(1) saturate(2)",
        "hue-rotate(65deg)",
        "hue-rotate(110deg)",
        "hue-rotate(180deg)",
        "hue-rotate(250deg)"
    ];

    document.addEventListener("pointermove", event => {

        // Dokunmatik ekranlarda efekt oluşturma.

        if (
            event.pointerType !== "mouse" ||
            reducedMotion.matches
        ) {
            return;
        }

        const now = performance.now();

        // Çok fazla pati oluşmasını engelle.

        if (now - lastPawTime < 85) {
            return;
        }

        lastPawTime = now;

        const paw = document.createElement("span");

        paw.className = "cursor-paw";
        paw.textContent = "🐾";

        paw.setAttribute("aria-hidden", "true");

        paw.style.left =
            event.clientX + "px";

        paw.style.top =
            event.clientY + "px";

        paw.style.fontSize =
            17 + Math.random() * 10 + "px";

        paw.style.filter = pawFilters[
            Math.floor(
                Math.random() * pawFilters.length
            )
        ];

        paw.style.setProperty(
            "--paw-angle",
            Math.random() * 90 - 45 + "deg"
        );

        document.body.appendChild(paw);

        // Patileri ekrandan ve DOM'dan kaldır.

        setTimeout(() => {
            paw.remove();
        }, 1000);

    }, { passive: true });


    // ========================================
    // 2. ŞANSLI KEDİ - SİHİRLİ ANİMASYON
    // ========================================

    const fortuneBtn =
        document.getElementById("fortuneBtn");

    const luckyCard =
        document.querySelector(".lucky-cat-card");

    const crystal =
        document.querySelector(".lucky-cat-emoji");

    const fortuneBox =
        document.querySelector(".fortune-message");


    function createMagicStars() {

        if (
            reducedMotion.matches ||
            !luckyCard ||
            !crystal
        ) {
            return;
        }

        const cardRect =
            luckyCard.getBoundingClientRect();

        const crystalRect =
            crystal.getBoundingClientRect();

        const startX =
            crystalRect.left -
            cardRect.left +
            crystalRect.width / 2;

        const startY =
            crystalRect.top -
            cardRect.top +
            crystalRect.height / 2;

        const symbols = [
            "✦", "✧", "✨", "★", "☆"
        ];

        for (let i = 0; i < 24; i++) {

            const star =
                document.createElement("span");

            star.className = "magic-star";

            star.setAttribute(
                "aria-hidden",
                "true"
            );

            star.textContent = symbols[
                Math.floor(
                    Math.random() * symbols.length
                )
            ];

            const angle =
                Math.random() * Math.PI * 2;

            const distance =
                60 + Math.random() * 170;

            const x =
                Math.cos(angle) * distance;

            const y =
                Math.sin(angle) * distance;

            star.style.left = startX + "px";
            star.style.top = startY + "px";

            star.style.fontSize =
                12 + Math.random() * 18 + "px";

            star.style.setProperty(
                "--star-x",
                x + "px"
            );

            star.style.setProperty(
                "--star-y",
                y + "px"
            );

            luckyCard.appendChild(star);

            setTimeout(() => {
                star.remove();
            }, 1000);
        }
    }


    function playFortuneAnimation() {

        if (reducedMotion.matches) {
            return;
        }

        if (crystal) {

            crystal.classList.remove(
                "magic-glow"
            );

            void crystal.offsetWidth;

            crystal.classList.add(
                "magic-glow"
            );
        }

        if (fortuneBox) {

            fortuneBox.classList.remove(
                "magic-message"
            );

            void fortuneBox.offsetWidth;

            fortuneBox.classList.add(
                "magic-message"
            );
        }

        createMagicStars();
    }


    if (fortuneBtn) {

        // Mevcut fal üretme fonksiyonunu değiştirmiyoruz.
        // Yalnızca aynı butona animasyon ekliyoruz.

        fortuneBtn.addEventListener(
            "click",
            playFortuneAnimation
        );
    }


    // ========================================
    // 3. GECE MİYAVI - TEMA SİSTEMİ
    // ========================================

    const themeToggle =
        document.getElementById("themeToggle");

    const themeIcon =
        document.getElementById("themeIcon");

    const themeLabel =
        document.getElementById("themeLabel");


    function createNightStars() {

        removeNightStars();

        if (reducedMotion.matches) {
            return;
        }

        for (let i = 0; i < 22; i++) {

            const star =
                document.createElement("span");

            star.className = "night-star";

            star.setAttribute(
                "aria-hidden",
                "true"
            );

            star.textContent =
                i % 2 === 0 ? "✦" : "✧";

            star.style.left =
                Math.random() * 97 + "%";

            star.style.top =
                Math.random() * 97 + "%";

            star.style.fontSize =
                9 + Math.random() * 17 + "px";

            star.style.animationDelay =
                -Math.random() * 5 + "s";

            star.style.animationDuration =
                2 + Math.random() * 4 + "s";

            document.body.appendChild(star);
        }
    }


    function removeNightStars() {

        document.querySelectorAll(
            ".night-star"
        ).forEach(star => {
            star.remove();
        });

    }


    function applyTheme(isNight) {

        document.body.classList.toggle(
            "night-mode",
            isNight
        );

        if (themeIcon) {

            themeIcon.textContent =
                isNight ? "☀️" : "🌙";
        }

        if (themeLabel) {

            themeLabel.textContent =
                isNight
                    ? "Gündüz Miyavı"
                    : "Gece Miyavı";
        }

        if (themeToggle) {

            themeToggle.setAttribute(
                "aria-pressed",
                String(isNight)
            );

            themeToggle.setAttribute(
                "aria-label",
                isNight
                    ? "Gündüz moduna geç"
                    : "Gece moduna geç"
            );
        }

        if (isNight) {

            createNightStars();

        } else {

            removeNightStars();
        }

        // Kullanıcı tercihinin kaydedilmesi.

        try {

            localStorage.setItem(
                "catdecoder-theme",
                isNight ? "night" : "day"
            );

        } catch (error) {
            // Depolama kapalıysa tema yine çalışır.
        }

    }


    // Sayfa açıldığında son seçilen temayı yükle.

    let savedTheme = "day";

    try {

        savedTheme =
            localStorage.getItem(
                "catdecoder-theme"
            ) || "day";

    } catch (error) {
        // Varsayılan gündüz temasını kullan.
    }

    applyTheme(savedTheme === "night");


    // Tema değiştirme butonu.

    if (themeToggle) {

        themeToggle.addEventListener(
            "click",
            () => {

                const isNight =
                    document.body.classList.contains(
                        "night-mode"
                    );

                applyTheme(!isNight);

            }
        );
    }

})();
