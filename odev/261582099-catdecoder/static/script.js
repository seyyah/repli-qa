
const form = document.getElementById("questionForm");
const input = document.getElementById("questionInput");
const button = document.getElementById("askButton");
const video = document.getElementById("catVideo");

const videoStatus = document.getElementById("videoStatus");
const resultCard = document.getElementById("resultCard");
const message = document.getElementById("message");

const categories = {
    behavior: "Davranış",
    body_language: "Beden dili",
    vocalization: "Sesli iletişim",
    fallback: "Eşleşme bulunamadı"
};

let busy = false;

async function playVideo(path, loop = false) {
    video.pause();

    video.src = path;
    video.loop = loop;
    video.load();

    try {
        await video.play();
    } catch (error) {
        message.textContent =
            "Videoyu oynatmak için oynat tuşuna basabilirsin.";
    }
}

video.addEventListener("error", () => {
    message.textContent =
        "Video dosyası yüklenemedi. Dosya yolunu kontrol et.";
});

function showResult(data) {
    resultCard.hidden = false;

    document.getElementById("clipTitle").textContent =
        data.title;

    document.getElementById("category").textContent =
        categories[data.category] || data.category || "-";

    document.getElementById("confidence").textContent =
        Math.round(data.confidence * 100) + "%";

    document.getElementById("latency").textContent =
        data.latency_ms + " ms";

    document.getElementById("transcript").textContent =
        data.transcript;

    document.getElementById("reason").textContent =
        data.reason;

    document.getElementById("fallbackNotice").hidden =
        !data.fallback;
}

async function askQuestion(question) {

    if (!question.trim() || busy) {
        return;
    }

    busy = true;
    button.disabled = true;
    input.disabled = true;
    button.textContent = "Düşünüyor...";

    message.textContent = "Miyavca tercüme ediliyor...";
    videoStatus.textContent = "🐾 Analiz ediliyor...";
    resultCard.hidden = true;

    playVideo("/static/clips/waiting.mp4", true);

    const controller = new AbortController();

    const timeout = setTimeout(() => {
        controller.abort();
    }, 10000);

    try {

        const response = await fetch("/api/ask", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            }),

            signal: controller.signal
        });

        if (!response.ok) {
            throw new Error("Sunucu hatası");
        }

        const data = await response.json();

        if (!data.clip_id || !data.file) {
            throw new Error("Geçersiz yanıt");
        }

        message.textContent = "";

        showResult(data);

        videoStatus.textContent = data.title;

        playVideo("/" + data.file.replace(/^\/+/, ""), false);

    } catch (error) {

        videoStatus.textContent = "Miyav? 🐾";

        showResult({
            title: "Bağlantı sorunu",
            category: "fallback",
            confidence: 0,
            latency_ms: "-",
            transcript:
                "Şu anda sorunu değerlendiremiyorum. " +
                "Lütfen tekrar dene.",
            reason: "Sunucu bağlantısı veya yanıt hatası.",
            fallback: true
        });

        document.getElementById("latency").textContent = "-";

        message.textContent =
            "Bir bağlantı sorunu oluştu.";

        playVideo("/static/clips/fallback.mp4", false);

    } finally {

        clearTimeout(timeout);

        busy = false;
        button.disabled = false;
        input.disabled = false;
        button.textContent = "Sor ↗";
    }
}

form.addEventListener("submit", (event) => {

    event.preventDefault();

    askQuestion(input.value.trim());

});

document.querySelectorAll(".example").forEach((example) => {

    example.addEventListener("click", () => {

        if (busy) {
            return;
        }

        input.value = example.textContent.trim();

        askQuestion(input.value);

    });

});

video.addEventListener("ended", () => {
    videoStatus.textContent = "Yeni bir soru sorabilirsin 🐾";
});
