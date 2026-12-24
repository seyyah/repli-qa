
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

const layers = {
    keyword: "Anahtar kelime",
    llm: "Gemini AI",
    fallback: "Güvenli fallback"
};

let busy = false;
let activeStart = 0;
let activeEnd = null;
let playbackVersion = 0;

async function playVideo(
    path,
    loop = false,
    start = 0,
    end = null
) {
    const version = ++playbackVersion;

    video.pause();

    activeStart = Math.max(0, Number(start) || 0);
    activeEnd = end === null ? null : Number(end);

    video.src = path;
    video.loop = loop;
    video.load();

    video.addEventListener("loadedmetadata", () => {

        if (version !== playbackVersion) {
            return;
        }

        if (activeStart < video.duration) {
            video.currentTime = activeStart;
        }

        if (activeEnd !== null) {
            activeEnd = Math.min(
                activeEnd,
                video.duration
            );
        }

    }, { once: true });

    try {
        await video.play();
    } catch (error) {
        if (version === playbackVersion) {
            message.textContent =
                "Videoyu oynatmak için oynat tuşuna basabilirsin.";
        }
    }
}

video.addEventListener("timeupdate", () => {

    if (
        activeEnd !== null &&
        video.currentTime >= activeEnd
    ) {
        video.pause();

        videoStatus.textContent =
            "Yeni bir soru sorabilirsin 🐾";
    }

});

video.addEventListener("seeking", () => {

    if (activeEnd !== null) {

        if (video.currentTime < activeStart) {
            video.currentTime = activeStart;
        }

        if (video.currentTime > activeEnd) {
            video.currentTime = activeEnd;
        }
    }

});

video.addEventListener("error", () => {
    message.textContent =
        "Video dosyası yüklenemedi.";
});

function showResult(data) {

    resultCard.hidden = false;

    document.getElementById("clipTitle").textContent =
        data.title;

    document.getElementById("category").textContent =
        categories[data.category] ||
        data.category || "-";

    document.getElementById("confidence").textContent =
        Math.round(data.confidence * 100) + "%";

    document.getElementById("latency").textContent =
        typeof data.latency_ms === "number"
            ? data.latency_ms + " ms"
            : "-";

    document.getElementById("transcript").textContent =
        data.transcript;

    document.getElementById("reason").textContent =
        data.reason;

    document.getElementById("fallbackNotice").hidden =
        !data.fallback;

    // V2: Karar katmanı

    document.getElementById("decisionLayer").textContent =
        data.layer === "llm" &&
        data.usage?.model === "gemini-decision-1"
            ? "Gemini Decision 1"
            : layers[data.layer] || "-";

    // V2: Klip zaman aralığı

    document.getElementById("clipRange").textContent =
        Number.isFinite(data.start_s) &&
        Number.isFinite(data.end_s)
            ? `${data.start_s.toFixed(2)} - ${data.end_s.toFixed(2)} sn`
            : "-";

    // V2: Token tüketimi

    const usage = data.usage;

    let tokenText = "-";

    if (usage) {

        if (!usage.llm_called) {

            tokenText = "0 token";

        } else if (usage.usage_available) {

            tokenText =
                usage.input_tokens +
                usage.output_tokens +
                " token";

        } else {

            tokenText = "Ölçülemedi";

        }
    }

    document.getElementById("tokenUsage").textContent =
        tokenText;

    // V2: Orijinal video kaynağı

    const sourceLink =
        document.getElementById("sourceLink");

    const sourceUnavailable =
        document.getElementById("sourceUnavailable");

    const sourceRangeNote =
        document.getElementById("sourceRangeNote");

    const validSource =
        typeof data.source_url === "string" &&
        /^https?:\/\//i.test(data.source_url);

    if (validSource) {

        sourceLink.href = data.source_url;
        sourceLink.hidden = false;
        sourceUnavailable.hidden = true;

    } else {

        sourceLink.removeAttribute("href");
        sourceLink.hidden = true;
        sourceUnavailable.hidden = false;
    }

    sourceRangeNote.textContent =
        data.source_range_verified
            ? "Orijinal kaynak aralığı doğrulanmıştır."
            : "Gösterilen zaman aralığı yerel klibe aittir.";

}

async function askQuestion(question) {

    if (!question.trim() || busy) {
        return;
    }

    busy = true;
    button.disabled = true;
    input.disabled = true;
    button.textContent = "Düşünüyor...";

    message.textContent =
        "Miyavca tercüme ediliyor...";

    videoStatus.textContent =
        "🐾 Analiz ediliyor...";

    resultCard.hidden = true;

    playVideo(
        "/static/clips/waiting.mp4",
        true
    );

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

        playVideo(
            "/" + data.file.replace(/^\/+/, ""),
            false,
            data.start_s,
            data.end_s
        );

    } catch (error) {

        videoStatus.textContent = "Miyav? 🐾";

        try {

            const response = await fetch(
                "/api/clips"
            );

            const catalog = await response.json();

            const fallbackClip = catalog.find(
                clip => clip.clip_id === "fallback"
            );

            if (!fallbackClip) {
                throw new Error("Fallback bulunamadı");
            }

            showResult({
                ...fallbackClip,
                confidence: 0,
                latency_ms: null,
                reason: "Sunucu bağlantısı veya yanıt hatası.",
                layer: "fallback",
                fallback: true
            });

            playVideo(
                "/" + fallbackClip.file.replace(/^\/+/, ""),
                false,
                fallbackClip.start_s,
                fallbackClip.end_s
            );

        } catch {

            resultCard.hidden = true;

            playVideo(
                "/static/clips/fallback.mp4",
                false
            );

        }

        message.textContent =
            "Bir bağlantı sorunu oluştu.";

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

    videoStatus.textContent =
        "Yeni bir soru sorabilirsin 🐾";

});
