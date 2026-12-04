// repli-qa | 241478022-git-acil-servis | Git-112 Acil Repo Kurtarma Hattı — istemci mantığı.
// Kesintisiz bekleme döngüsü <-> cevap klibi geçişini ve "neden bu klip seçildi?" panelini yönetir.

const stage = document.getElementById("stage");
const unmuteBtn = document.getElementById("unmuteBtn");
const clipBadge = document.getElementById("clipBadge");
const transcriptEl = document.getElementById("transcript");
const connStatus = document.getElementById("connStatus");
const form = document.getElementById("queryForm");
const input = document.getElementById("queryInput");
const sendBtn = document.getElementById("sendBtn");
const decisionCard = document.getElementById("decisionCard");
const errorCard = document.getElementById("errorCard");
const decClip = document.getElementById("decClip");
const decCategory = document.getElementById("decCategory");
const decLayer = document.getElementById("decLayer");
const decConfidence = document.getElementById("decConfidence");
const decLatency = document.getElementById("decLatency");
const decReason = document.getElementById("decReason");

let CATALOG = null;
let LOOP = null;
let CLIPS_BY_ID = new Map();
let showingAnswer = false;

function mediaUrl(path) {
  return "/" + path.replace(/^\/+/, "");
}

function playIdleLoop() {
  showingAnswer = false;
  stage.loop = true;
  stage.src = mediaUrl(LOOP.media.video);
  clipBadge.textContent = `${LOOP.clip_id} · ${LOOP.category}`;
  transcriptEl.textContent = LOOP.transcript;
  stage.play().catch(() => {});
}

function playAnswerClip(clipInfo) {
  showingAnswer = true;
  stage.loop = false;
  stage.src = mediaUrl(clipInfo.media.video);
  clipBadge.textContent = `${clipInfo.clip_id} · ${clipInfo.category}`;
  transcriptEl.textContent = clipInfo.transcript;
  stage.play().catch(() => {});
}

stage.addEventListener("ended", () => {
  if (showingAnswer) playIdleLoop();
});

unmuteBtn.addEventListener("click", () => {
  stage.muted = !stage.muted;
  unmuteBtn.textContent = stage.muted ? "🔇" : "🔊";
  unmuteBtn.title = stage.muted ? "Sesi aç" : "Sesi kapat";
});

function layerTurkish(layer) {
  const map = {
    layer1_safety: "Katman 1 · Güvenlik Filtresi",
    layer1_keyword: "Katman 1 · Anahtar Kelime",
    layer2_llm: "Katman 2 · LLM Yönlendirici",
    layer3_fallback: "Katman 3 · Güvenli Fallback",
  };
  return map[layer] || layer;
}

function renderDecision(result) {
  decisionCard.hidden = false;
  errorCard.hidden = true;
  decClip.textContent = result.clip_id;
  decCategory.textContent = result.category;
  decLayer.textContent = result.layer_label || layerTurkish(result.layer);
  decLayer.className = `layer-${result.layer}`;
  decConfidence.textContent = `${Math.round(result.confidence * 100)}%`;
  decLatency.textContent = `${result.latency_ms} ms`;
  decReason.textContent = result.reason;
}

function renderError(message) {
  errorCard.hidden = false;
  errorCard.textContent = `⚠ ${message}`;
}

async function loadCatalog() {
  const res = await fetch("/api/catalog");
  if (!res.ok) throw new Error("Katalog yüklenemedi.");
  CATALOG = await res.json();
  LOOP = CATALOG.loop;
  CLIPS_BY_ID = new Map(CATALOG.clips.map((c) => [c.clip_id, c]));
  connStatus.textContent = "● bağlı";
  connStatus.classList.remove("offline");
  playIdleLoop();
}

async function submitQuery(query) {
  sendBtn.disabled = true;
  sendBtn.textContent = "Hatta kalın…";
  try {
    const res = await fetch("/api/route", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    if (!res.ok) throw new Error(`Sunucu hatası (HTTP ${res.status}).`);
    const result = await res.json();
    const clipInfo = CLIPS_BY_ID.get(result.clip_id);
    if (!clipInfo) {
      renderError(`Yönlendirici katalog dışı bir clip_id döndürdü: ${result.clip_id}`);
      return;
    }
    renderDecision(result);
    playAnswerClip(clipInfo);
  } catch (err) {
    renderError(err.message || "Beklenmeyen bir hata oluştu.");
    connStatus.textContent = "● bağlantı sorunu";
    connStatus.classList.add("offline");
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "🚨 Yardım İste";
  }
}

form.addEventListener("submit", (ev) => {
  ev.preventDefault();
  const query = input.value.trim();
  if (!query) return;
  submitQuery(query);
});

loadCatalog().catch((err) => {
  connStatus.textContent = "● bağlantı sorunu";
  connStatus.classList.add("offline");
  renderError(err.message || "Katalog yüklenemedi.");
});
