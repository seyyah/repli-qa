(() => {
  const form = document.getElementById("question-form");
  const input = document.getElementById("question-input");
  const resetBtn = document.getElementById("reset-btn");
  const menuToggle = document.getElementById("menu-toggle");
  const sidebar = document.getElementById("sidebar");

  const healthDot = document.getElementById("health-dot");
  const healthText = document.getElementById("health-text");

  const waitingVideo = document.getElementById("waiting-video");
  const answerVideo = document.getElementById("answer-video");
  const placeholder = document.getElementById("stage-placeholder");
  const waitingBanner = document.getElementById("waiting-banner");
  const waitingText = document.getElementById("waiting-text");
  const playerError = document.getElementById("player-error");

  const clipIdBadge = document.getElementById("clip-id-badge");
  const clipTitle = document.getElementById("clip-title");
  const metaCategory = document.getElementById("meta-category");
  const metaConfidence = document.getElementById("meta-confidence");
  const metaLatency = document.getElementById("meta-latency");
  const metaFallback = document.getElementById("meta-fallback");
  const metaReason = document.getElementById("meta-reason");
  const transcriptText = document.getElementById("transcript-text");

  let appConfig = null;
  let activeController = null;
  let requestToken = 0;
  let waitTimer = null;

  async function initHealthAndConfig() {
    try {
      const hRes = await fetch("/api/health");
      const hData = await hRes.json();
      if (hRes.ok && hData.status === "ok") {
        healthDot.classList.add("online");
        healthText.textContent = `Çevrimiçi (${hData.clips_count} klip)`;
      } else {
        throw new Error("Health check başarısız");
      }
    } catch {
      healthDot.classList.add("offline");
      healthText.textContent = "Sunucu erişilemiyor";
    }

    try {
      const cRes = await fetch("/api/config");
      if (cRes.ok) {
        appConfig = await cRes.json();
        if (appConfig.waiting_clip) {
          waitingVideo.poster = appConfig.waiting_clip.poster_url;
          waitingVideo.src = appConfig.waiting_clip.video_url;
        }
      }
    } catch {
      // Config yüklenemezse bekleme videosu olmadan devam et
    }
  }

  function showWaitingLoop() {
    placeholder.classList.add("is-hidden");
    playerError.classList.add("is-hidden");
    playerError.textContent = "";
    answerVideo.classList.add("is-hidden");
    answerVideo.pause();

    if (appConfig && appConfig.waiting_clip) {
      waitingVideo.classList.remove("is-hidden");
      waitingVideo.currentTime = 0;
      waitingVideo.play().catch(() => {});
    }
    waitingText.textContent = "JEV System One soruyu analiz ediyor, lütfen bekleyin...";
    waitingBanner.classList.remove("is-hidden");

    clearTimeout(waitTimer);
    waitTimer = setTimeout(() => {
      waitingText.textContent = "Analiz devam ediyor, en uygun klip hazırlanıyor...";
    }, 2200);
  }

  function hideWaitingLoop() {
    clearTimeout(waitTimer);
    waitingBanner.classList.add("is-hidden");
    waitingVideo.classList.add("is-hidden");
    waitingVideo.pause();
  }

  function updateExplanation(data) {
    clipIdBadge.textContent = data.clip_id || "—";
    clipTitle.textContent = data.title || "Bilinmeyen Klip";
    metaCategory.textContent = data.category || "—";
    const pct = typeof data.confidence === "number" ? Math.round(data.confidence * 100) : 0;
    metaConfidence.textContent = `%${pct}`;
    metaLatency.textContent = `${data.latency_ms ?? 0} ms`;
    metaFallback.textContent = data.fallback ? "Evet" : "Hayır";
    metaReason.textContent = data.reason || "";
    transcriptText.textContent = data.transcript || "Transkript bulunamadı.";
  }

  function swapToAnswerVideo(data, myToken) {
    if (myToken !== requestToken) return;
    updateExplanation(data);

    let switched = false;
    const finishSwap = () => {
      if (switched || myToken !== requestToken) return;
      switched = true;
      answerVideo.classList.remove("is-hidden");
      hideWaitingLoop();
      answerVideo.play().catch(() => {});
    };

    const onCanPlay = () => {
      answerVideo.removeEventListener("canplay", onCanPlay);
      finishSwap();
    };

    const onError = () => {
      answerVideo.removeEventListener("error", onError);
      if (myToken !== requestToken) return;
      hideWaitingLoop();
      playerError.textContent = "Video yüklenirken bir hata oluştu. Lütfen tekrar deneyin.";
      playerError.classList.remove("is-hidden");
    };

    answerVideo.addEventListener("canplay", onCanPlay, { once: true });
    answerVideo.addEventListener("error", onError, { once: true });
    answerVideo.poster = data.poster_url || "";
    answerVideo.src = data.video_url || "";
    answerVideo.load();

    // Tarayıcı canplay olayını geciktirirse boş ekranda kalmamak için güvenlik geçişi
    setTimeout(finishSwap, 1500);
  }

  async function submitQuestion(questionText) {
    const q = (questionText || "").trim();
    if (!q) return;

    if (activeController) {
      activeController.abort();
    }
    activeController = new AbortController();
    requestToken += 1;
    const myToken = requestToken;

    showWaitingLoop();

    try {
      const res = await fetch("/api/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
        signal: activeController.signal,
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const data = await res.json();
      swapToAnswerVideo(data, myToken);
    } catch (err) {
      if (err && err.name === "AbortError") return;
      if (myToken !== requestToken) return;

      if (appConfig && appConfig.fallback_clip) {
        swapToAnswerVideo({
          ...appConfig.fallback_clip,
          confidence: 0.4,
          reason: "Sunucuya bağlanılamadı; güvenli fallback klibi gösteriliyor.",
          fallback: true,
          latency_ms: 0,
        }, myToken);
      } else {
        hideWaitingLoop();
        playerError.textContent = "Sunucuya bağlanılamadı. Lütfen sunucunun çalıştığını kontrol edin.";
        playerError.classList.remove("is-hidden");
      }
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    submitQuestion(input.value);
  });

  resetBtn.addEventListener("click", () => {
    if (activeController) activeController.abort();
    requestToken += 1;
    hideWaitingLoop();
    answerVideo.pause();
    answerVideo.classList.add("is-hidden");
    placeholder.classList.remove("is-hidden");
    input.value = "";
    input.focus();
  });

  document.querySelectorAll("[data-question]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.getAttribute("data-question") || "";
      input.value = q;
      sidebar.classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");
      submitQuestion(q);
    });
  });

  menuToggle.addEventListener("click", () => {
    const isOpen = sidebar.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });

  initHealthAndConfig();
})();
