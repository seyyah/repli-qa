const byId = (id) => document.getElementById(id);
const clips = new Map(JSON.parse(byId("clips").textContent).map((clip) => [clip.id, clip]));
const form = byId("ask");
const question = byId("question");
const submit = byId("submit");
const portal = byId("portal");
const status = byId("status");
const player = byId("player");
const sound = byId("sound");
const result = byId("result");
let currentClip;
let state = "idle";

function updateSound() {
  sound.textContent = player.paused ? "Sesi aç" : "Sesi duraklat";
  sound.setAttribute("aria-pressed", String(!player.paused));
}

async function playAudio() {
  try {
    await player.play();
  } catch (error) {
    if (error.name !== "AbortError") {
      status.textContent = error.name === "NotAllowedError"
        ? "Oynatmak için Sesi aç düğmesine bas."
        : "Ses yüklenemedi. Yanıtı aşağıdan okuyabilirsin.";
    }
  }
  updateSound();
}

function loadClip(id, loop = false, autoplay = true) {
  if (currentClip !== id) {
    currentClip = id;
    player.src = "/static/media/" + clips.get(id).audio;
  }
  player.loop = loop;
  if (autoplay) void playAudio();
  else updateSound();
}

function startWaiting() {
  if (state === "waiting") return;
  state = "waiting";
  portal.dataset.mode = "waiting";
  status.textContent = "Kronos bekliyor…";
  loadClip("WAIT_01", true);
}

question.addEventListener("input", () => {
  if (question.value.trim()) startWaiting();
  else if (state === "waiting") {
    player.pause();
    delete portal.dataset.mode;
    state = "idle";
    status.textContent = "Portal hazır.";
  }
});

sound.addEventListener("click", () => {
  if (!currentClip) loadClip("WAIT_01", true, false);
  if (player.paused) void playAudio();
  else player.pause();
});
for (const event of ["play", "pause", "ended"]) player.addEventListener(event, updateSound);
player.addEventListener("ended", () => {
  status.textContent = "Yeni bir soru sorabilirsin.";
});
player.addEventListener("error", () => {
  status.textContent = "Ses yüklenemedi. Yanıtı aşağıdan okuyabilirsin.";
});

document.querySelectorAll(".examples button").forEach((button) => {
  button.addEventListener("click", () => {
    if (submit.disabled) return;
    question.value = button.textContent;
    question.focus();
    startWaiting();
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (submit.disabled) return;
  startWaiting();
  submit.disabled = true;
  question.readOnly = true;
  status.textContent = "Klip seçiliyor…";
  const started = performance.now();
  let selection;
  let routeMs;
  try {
    const response = await fetch("/api/route", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: question.value}),
      signal: AbortSignal.timeout(4000),
    });
    selection = await response.json();
    routeMs = response.headers.get("X-Route-Ms");
    if (!clips.has(selection.clip_id) || selection.clip_id === "WAIT_01") throw new Error();
  } catch {
    selection = {clip_id: "FALLBACK_01", reason: "Sunucudan geçerli bir seçim alınamadı."};
    routeMs = (performance.now() - started).toFixed(2) + " (istemci)";
  }

  const clip = clips.get(selection.clip_id);
  player.pause();
  portal.dataset.mode = "opening";
  status.textContent = "Portal açılıyor…";
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  await new Promise((resolve) => setTimeout(resolve, reducedMotion ? 60 : 700));

  byId("clip-title").textContent = clip.title;
  byId("transcript").textContent = clip.transcript;
  byId("reason").textContent = selection.reason;
  byId("duration").textContent = routeMs ? routeMs.replace(" (istemci)", "") + " ms"
    + (routeMs.includes("(istemci)") ? " (istemci)" : "") : "";
  byId("sources").replaceChildren(...(clip.sources || []).map((source) => {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = source.url;
    link.textContent = source.title;
    item.append(link);
    return item;
  }));
  result.hidden = false;
  delete portal.dataset.mode;
  state = "answer";
  status.textContent = selection.fallback ? "Kronos’un yedek klibi hazır." : "Klip hazır.";
  loadClip(clip.id);
  submit.disabled = false;
  question.readOnly = false;
});
