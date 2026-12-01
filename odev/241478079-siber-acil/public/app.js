const el = {
  archiveStatus: document.getElementById("archive-status"),
  engineMode: document.getElementById("engine-mode"),
  playWaitBtn: document.getElementById("play-wait-btn"),
  categoryList: document.getElementById("category-list"),
  catCount: document.getElementById("cat-count"),
  askForm: document.getElementById("ask-form"),
  questionInput: document.getElementById("question-input"),
  submitBtn: document.getElementById("submit-btn"),
  video: document.getElementById("video-player"),
  audio: document.getElementById("audio-player"),
  waitingOverlay: document.getElementById("waiting-overlay"),
  playOverlayBtn: document.getElementById("play-overlay-btn"),
  audioToggleBtn: document.getElementById("audio-toggle-btn"),
  loopToggleBtn: document.getElementById("loop-toggle-btn"),
  clipDuration: document.getElementById("clip-duration"),
  dlVideo: document.getElementById("dl-video"),
  dlAudio: document.getElementById("dl-audio"),
  dlText: document.getElementById("dl-text"),
  playerError: document.getElementById("player-error"),
  fallbackBadge: document.getElementById("fallback-badge"),
  latencyBadge: document.getElementById("latency-badge"),
  clipCategoryLabel: document.getElementById("clip-category-label"),
  clipTitle: document.getElementById("clip-title"),
  metricClipId: document.getElementById("metric-clip-id"),
  metricCategory: document.getElementById("metric-category"),
  metricLatency: document.getElementById("metric-latency"),
  metricFallback: document.getElementById("metric-fallback"),
  confidenceValue: document.getElementById("confidence-value"),
  confidenceBar: document.getElementById("confidence-bar"),
  confidenceBarWrap: document.getElementById("confidence-bar-wrap"),
  reasonText: document.getElementById("reason-text"),
  stageInfo: document.getElementById("stage-info"),
  transcriptBox: document.getElementById("transcript-box"),
  catalogGrid: document.getElementById("catalog-grid"),
  catalogCount: document.getElementById("catalog-count"),
  catalogSearch: document.getElementById("catalog-search"),
  catalogEmpty: document.getElementById("catalog-empty"),
};

let catalog = null;
let selectedCategory = "all";
let selectedClipId = null;
let audioEnabled = true;
let loopEnabled = false;

function formatClock(sec) {
  const s = Math.max(0, Math.round(Number(sec) || 0));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

function normalizeTr(str) {
  return String(str || "")
    .toLocaleLowerCase("tr")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/ı/g, "i");
}

function syncAudioWithVideo() {
  if (!audioEnabled || !el.audio.src) return;
  try {
    if (Math.abs(el.audio.currentTime - el.video.currentTime) > 0.35) {
      el.audio.currentTime = el.video.currentTime;
    }
    el.audio.play().catch(() => {});
  } catch {
    // Tarayıcı otomatik oynatma kısıtı olursa sessiz devam et
  }
}

function playMedia() {
  el.playerError.hidden = true;
  el.video.muted = true;
  el.video.play().catch((err) => {
    if (err?.name === "AbortError") return;
    el.playOverlayBtn.hidden = false;
    if (err?.name !== "NotAllowedError") {
      el.playerError.hidden = false;
    }
  });
}

function setLoopState(enabled) {
  loopEnabled = Boolean(enabled);
  el.video.loop = loopEnabled;
  el.audio.loop = loopEnabled;
  el.loopToggleBtn.setAttribute("aria-pressed", String(loopEnabled));
  el.loopToggleBtn.textContent = loopEnabled ? "Tekrar: Açık" : "Tekrar: Kapalı";
}

function loadClipIntoStage(clip, decisionMeta = null, { autoplay = false } = {}) {
  selectedClipId = clip.clip_id || clip.id;
  el.playerError.hidden = true;
  el.playOverlayBtn.hidden = false;

  el.video.poster = clip.poster || "";
  el.video.src = clip.video;
  el.audio.src = clip.audio || "";
  el.video.load();
  el.audio.load();

  el.clipDuration.textContent = formatClock(clip.duration_sec || 7);
  el.dlVideo.href = clip.video;
  el.dlAudio.href = clip.audio || "#";
  el.dlText.href = clip.text_file || "#";
  el.dlText.hidden = !clip.text_file;

  el.clipCategoryLabel.textContent = `KATEGORİ: ${(clip.category_label || clip.category || "BEKLEME").toUpperCase()}`;
  el.clipTitle.textContent = clip.title;
  el.transcriptBox.textContent = clip.transcript || clip.description || "";

  if (decisionMeta) {
    const { decision, latency_ms, stage } = decisionMeta;
    const isFallback = Boolean(decision.fallback);
    const pct = Math.round((decision.confidence || 0) * 100);

    el.fallbackBadge.textContent = isFallback ? "SAFE FALLBACK AKTİF" : "NORMAL EŞLEŞME";
    el.fallbackBadge.className = `badge ${isFallback ? "badge-fallback" : "badge-normal"}`;
    el.latencyBadge.textContent = `${latency_ms} ms`;

    el.metricClipId.textContent = decision.clip_id;
    el.metricCategory.textContent = decision.category;
    el.metricLatency.textContent = `${latency_ms} ms`;
    el.metricFallback.textContent = isFallback ? "Evet (Güvenli Mod)" : "Hayır";
    el.metricFallback.style.color = isFallback ? "var(--amber)" : "var(--green)";

    el.confidenceValue.textContent = `%${pct}`;
    el.confidenceBar.style.width = `${pct}%`;
    el.confidenceBarWrap.setAttribute("aria-valuenow", String(pct));

    el.reasonText.textContent = decision.reason;
    el.stageInfo.textContent = `Yönlendirme Aşaması: ${stage}`;
  } else {
    const isFallback = selectedClipId === "fallback-001";
    el.fallbackBadge.textContent = isFallback ? "SAFE FALLBACK" : "KATALOG ÖNİZLEME";
    el.fallbackBadge.className = `badge ${isFallback ? "badge-fallback" : "badge-normal"}`;
    el.latencyBadge.textContent = "— ms";
    el.metricClipId.textContent = selectedClipId;
    el.metricCategory.textContent = clip.category || "waiting";
    el.metricLatency.textContent = "— ms";
    el.metricFallback.textContent = isFallback ? "Evet" : "Hayır";
    el.confidenceValue.textContent = "—";
    el.confidenceBar.style.width = "0%";
    el.reasonText.textContent = clip.description || "Katalogdan doğrudan seçildi.";
    el.stageInfo.textContent = "Yönlendirme Aşaması: Manuel Seçim";
  }

  for (const card of el.catalogGrid.children) {
    card.setAttribute("aria-pressed", String(card.dataset.clipId === selectedClipId));
  }

  if (autoplay) {
    playMedia();
  }
}

function renderCategories() {
  const categories = [
    { id: "all", name: "Tümü" },
    ...catalog.categories,
  ];
  el.catCount.textContent = String(catalog.categories.length);
  el.categoryList.replaceChildren(
    ...categories.map((cat) => {
      const count =
        cat.id === "all"
          ? catalog.clips.length
          : catalog.clips.filter((c) => c.category === cat.id).length;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cat-btn";
      btn.dataset.category = cat.id;
      btn.setAttribute("aria-pressed", String(selectedCategory === cat.id));

      const nameSpan = document.createElement("span");
      nameSpan.textContent = cat.name;
      const countSpan = document.createElement("span");
      countSpan.className = "mono-dim";
      countSpan.textContent = String(count);

      btn.append(nameSpan, countSpan);
      btn.addEventListener("click", () => {
        selectedCategory = cat.id;
        for (const child of el.categoryList.children) {
          child.setAttribute("aria-pressed", String(child.dataset.category === selectedCategory));
        }
        renderCatalog();
      });
      return btn;
    })
  );
}

function renderCatalog() {
  const q = normalizeTr(el.catalogSearch.value.trim());
  const filtered = catalog.clips.filter((clip) => {
    const catOk = selectedCategory === "all" || clip.category === selectedCategory;
    if (!catOk) return false;
    if (!q) return true;
    const hay = normalizeTr(
      `${clip.clip_id} ${clip.title} ${clip.category_label} ${(clip.keywords || []).join(" ")} ${clip.transcript}`
    );
    return hay.includes(q);
  });

  el.catalogCount.textContent = `${filtered.length} klip listeleniyor`;
  el.catalogEmpty.hidden = filtered.length > 0;

  el.catalogGrid.replaceChildren(
    ...filtered.map((clip) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "clip-card";
      btn.dataset.clipId = clip.clip_id;
      btn.setAttribute("aria-pressed", String(clip.clip_id === selectedClipId));

      const thumb = document.createElement("div");
      thumb.className = "clip-card-thumb";
      const img = document.createElement("img");
      img.src = clip.poster;
      img.alt = clip.title;
      img.loading = "lazy";
      const idBadge = document.createElement("span");
      idBadge.className = "clip-card-id";
      idBadge.textContent = clip.clip_id;
      thumb.append(img, idBadge);

      const body = document.createElement("div");
      body.className = "clip-card-body";
      const title = document.createElement("span");
      title.className = "clip-card-title";
      title.textContent = clip.title;
      const cat = document.createElement("span");
      cat.className = "clip-card-cat";
      cat.textContent = clip.category_label;
      body.append(title, cat);

      btn.append(thumb, body);
      btn.addEventListener("click", () => {
        setLoopState(false);
        loadClipIntoStage(clip, null, { autoplay: true });
      });
      return btn;
    })
  );
}

async function handleAsk(questionText) {
  el.submitBtn.disabled = true;
  el.waitingOverlay.hidden = false;

  // Bekleme döngüsü videosunu sahnede oynatırken analizi başlat
  const waitClip = catalog.waiting_loop;
  if (waitClip) {
    el.video.poster = waitClip.poster;
    el.video.src = waitClip.video;
    el.audio.src = waitClip.audio;
    setLoopState(true);
    playMedia();
  }

  try {
    const [res] = await Promise.all([
      fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: questionText }),
      }),
      new Promise((resolve) => setTimeout(resolve, 420)),
    ]);

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data?.error || "Sunucu hatası");
    }

    const chosen =
      data.meta?.clip ||
      catalog.clips.find((c) => c.clip_id === data.decision.clip_id) ||
      catalog.clips[catalog.clips.length - 1];

    setLoopState(false);
    loadClipIntoStage(
      chosen,
      {
        decision: data.decision,
        latency_ms: data.meta.latency_ms,
        stage: data.meta.stage,
      },
      { autoplay: true }
    );
  } catch (err) {
    el.reasonText.textContent = `İstek hatası: ${err.message}`;
  } finally {
    el.waitingOverlay.hidden = true;
    el.submitBtn.disabled = false;
  }
}

async function init() {
  const [catRes, healthRes] = await Promise.all([fetch("/api/catalog"), fetch("/api/health")]);
  catalog = await catRes.json();
  const health = await healthRes.json();

  el.archiveStatus.textContent = `${catalog.clips.length} KLİP HAZIR`;
  el.engineMode.textContent = health.llm_configured
    ? `Hibrit Mod: Ön-Katman + ${health.model}`
    : "Deterministik Mod (OpenRouter Anahtarı Opsiyonel)";

  renderCategories();
  renderCatalog();
  loadClipIntoStage(catalog.clips[0], null, { autoplay: false });

  el.askForm.addEventListener("submit", (e) => {
    e.preventDefault();
    handleAsk(el.questionInput.value);
  });

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      el.questionInput.value = chip.dataset.q || "";
      handleAsk(el.questionInput.value);
    });
  });

  el.playWaitBtn.addEventListener("click", () => {
    setLoopState(true);
    loadClipIntoStage(catalog.waiting_loop, null, { autoplay: true });
  });

  el.playOverlayBtn.addEventListener("click", playMedia);

  el.audioToggleBtn.addEventListener("click", () => {
    audioEnabled = !audioEnabled;
    el.audioToggleBtn.setAttribute("aria-pressed", String(audioEnabled));
    el.audioToggleBtn.textContent = audioEnabled ? "Ses: Açık" : "Ses: Kapalı";
    if (!audioEnabled) el.audio.pause();
    else if (!el.video.paused) syncAudioWithVideo();
  });

  el.loopToggleBtn.addEventListener("click", () => {
    setLoopState(!loopEnabled);
  });

  el.catalogSearch.addEventListener("input", renderCatalog);

  el.video.addEventListener("play", () => {
    el.playOverlayBtn.hidden = true;
    syncAudioWithVideo();
  });
  el.video.addEventListener("pause", () => {
    el.audio.pause();
  });
  el.video.addEventListener("ended", () => {
    el.playOverlayBtn.hidden = false;
    el.audio.pause();
  });
  el.video.addEventListener("seeked", () => {
    if (!el.video.paused) syncAudioWithVideo();
  });
  el.video.addEventListener("error", () => {
    el.playerError.hidden = false;
  });
}

init().catch((err) => {
  el.reasonText.textContent = `Başlatma hatası: ${err.message}`;
});

