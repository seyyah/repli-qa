const $ = (id) => document.getElementById(id);
const loop = $("loop"), clip = $("clip"), screen = $("screen");
const LAYERS = { guard: "güvenlik süzgeci", rule: "kural", llm: "dil modeli", fallback: "güvenli yedek", manual: "elle seçildi" };
const EXAMPLES = ["Vokal kaydım patlıyor", "Gitarı takınca vınlama geliyor", "Parçayı mono dinleyince gitarlar yok oluyor", "cızırtı"];
let clips = {}, request = 0;

function setSound(on) {
  loop.muted = clip.muted = !on;
  $("sound").textContent = on ? "Sesi kapat" : "Sesi aç";
  $("sound").setAttribute("aria-pressed", on);
}

function showLoop(text) {
  screen.classList.remove("playing");
  clip.pause();
  $("stop").hidden = true;
  $("state").textContent = text;
  loop.play().catch(() => {});
}

// Klip oynatılmaya hazır olana kadar bekleme döngüsü ekranda kalır: arada siyah kare olmaz.
function play(id) {
  const mine = ++request;
  clip.oncanplay = async () => {
    clip.oncanplay = null;
    if (mine !== request) return;
    try { await clip.play(); } catch { setSound(false); await clip.play().catch(() => {}); }
    if (mine !== request) return;
    loop.pause();
    screen.classList.add("playing");
    $("state").textContent = clips[id].title;
    $("stop").hidden = $("replay").hidden = false;
    $("replay").onclick = () => play(id);
  };
  clip.onerror = () => { if (mine === request) showLoop("Klip yüklenemedi; transkripti aşağıda okuyabilirsiniz"); };
  clip.src = clips[id].video;
}

function show(r) {
  const c = clips[r.clip_id];
  $("result").hidden = false;
  $("title").textContent = c.title;
  $("transcript").textContent = c.transcript;
  $("reason").textContent = r.reason;
  $("facts").replaceChildren(...Object.entries({
    Karar: LAYERS[r.layer], Kategori: r.category, Güven: r.confidence.toFixed(2),
    Gecikme: r.latency_ms === null ? "yok" : `${r.latency_ms} ms`,
  }).map(([k, v]) => {
    const row = document.createElement("div"), dt = document.createElement("dt"), dd = document.createElement("dd");
    dt.textContent = k; dd.textContent = v; row.append(dt, dd);
    return row;
  }));
  $("json").textContent = JSON.stringify(r, null, 2);
  $("suggest").hidden = !r.suggestions.length;
  chips("suggestions", r.suggestions.map((id) => [clips[id].title, () => pick(id)]));
  play(r.clip_id);
}

function pick(id) {
  show({ clip_id: id, category: clips[id].category, confidence: 1, reason: "Bu klibi siz seçtiniz.", fallback: id.startsWith("FB_"), layer: "manual", suggestions: [], latency_ms: null });
}

async function ask(query) {
  const mine = ++request;
  showLoop("Şikâyetinizi inceliyorum");
  try {
    const res = await fetch("api/route", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query }) });
    if (!res.ok) throw new Error(res.status);
    const r = await res.json();
    if (mine === request) show(r);
  } catch {
    if (mine === request) showLoop("Sunucuya ulaşılamadı. Sunucunun açık olduğunu kontrol edip yeniden deneyin");
  }
}

function chips(id, items) {
  $(id).replaceChildren(...items.map(([text, onclick]) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = text; b.onclick = onclick;
    return b;
  }));
}

$("form").onsubmit = (e) => { e.preventDefault(); setSound(true); ask($("q").value); };
$("sound").onclick = () => { setSound(loop.muted); };
$("stop").onclick = () => { request++; showLoop("Sizi dinliyorum"); };
clip.onended = () => showLoop("Başka bir sorun var mı?");
$("q").oninput = () => { if (!screen.classList.contains("playing")) $("state").textContent = "Sizi dinliyorum"; };

fetch("api/catalog").then((r) => r.json()).then((data) => {
  clips = Object.fromEntries(data.clips.map((c) => [c.id, c]));
  chips("examples", EXAMPLES.map((t) => [t, () => { $("q").value = t; setSound(true); ask(t); }]));
  chips("all", data.clips.filter((c) => !c.id.startsWith("FB_")).map((c) => [c.title, () => { setSound(true); pick(c.id); }]));
}).catch(() => showLoop("Klip listesi yüklenemedi. Sayfayı yenileyin"));
