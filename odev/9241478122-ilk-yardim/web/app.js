/* Kemal Abi'ye Sor — oyunlaştırılmış arayüz.
 * Yönlendirici (/api/route) ve JSON sözleşmesi değişmedi; bu dosya yalnızca sunum katmanıdır. */
"use strict";
const $ = (id) => document.getElementById(id);

/* ================= Kalıcı durum (yalnızca bu tarayıcıda) ================= */
const store = {
  get(key, fallback) {
    try { const v = localStorage.getItem("kemal:" + key); return v === null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, value) { try { localStorage.setItem("kemal:" + key, JSON.stringify(value)); } catch { /* gizli sekme vb. */ } },
};
const state = {
  xp: store.get("xp", 0),
  badges: store.get("badges", {}),
  asked: store.get("asked", 0),
  bestQuiz: store.get("bestQuiz", 0),
  bestRhythm: store.get("bestRhythm", 0),
  sound: store.get("sound", false),
};

const RANKS = [
  [0, "Çaylak"], [1000, "Gönüllü"], [4000, "İlk Yardımcı"], [10000, "Hayat Kurtaran"], [20000, "Kemal Abi'nin Sağ Kolu"],
];
const BADGES = [
  { id: "merakli", icon: "🔎", name: "Meraklı", desc: "Kemal Abi'ye 5 soru sor" },
  { id: "ilk_gorev", icon: "🎯", name: "İlk Görev", desc: "Bir görev turunu bitir" },
  { id: "seri5", icon: "🔥", name: "Seri Kurtarıcı", desc: "Art arda 5 doğru" },
  { id: "kusursuz", icon: "💯", name: "Kusursuz Tur", desc: "Bir turda 10/10" },
  { id: "ritim", icon: "🥁", name: "Ritim Ustası", desc: "Ritim Testi'nde kılavuzsuz %80+" },
  { id: "rutbe", icon: "🎖️", name: "İlk Yardımcı", desc: "4000 XP'ye ulaş" },
];

function rankOf(xp) { return RANKS.filter(([min]) => xp >= min).pop()[1]; }

function renderXP() {
  $("xp").textContent = `${state.xp} XP`;
  $("rank").textContent = rankOf(state.xp);
  $("badges").innerHTML = "";
  for (const b of BADGES) {
    const el = document.createElement("span");
    el.className = "badgeItem" + (state.badges[b.id] ? " on" : "");
    el.title = b.desc;
    el.textContent = `${b.icon} ${b.name}`;
    $("badges").appendChild(el);
  }
}

function addXP(n) {
  if (n <= 0) return;
  const before = rankOf(state.xp);
  state.xp += n; store.set("xp", state.xp);
  popup(`+${n} XP`);
  if (state.xp >= 4000) award("rutbe");
  const after = rankOf(state.xp);
  if (after !== before) setTimeout(() => kemal.say(`Tebrikler! Rütben yükseldi: ${after}!`, "happy"), 1200);
  renderXP();
}

function award(id) {
  if (state.badges[id]) return;
  state.badges[id] = true; store.set("badges", state.badges);
  const b = BADGES.find((x) => x.id === id);
  setTimeout(() => popup(`${b.icon} Rozet: ${b.name}`), 500);
  renderXP();
}

function popup(text) {
  const el = document.createElement("div");
  el.className = "popup"; el.textContent = text;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 1000);
}

/* ================= Ses ================= */
let audioCtx = null;
function click(freq = 880, dur = 0.08, vol = 0.35) {
  audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
  audioCtx.resume();
  const o = audioCtx.createOscillator(), g = audioCtx.createGain();
  o.frequency.value = freq;
  g.gain.setValueAtTime(vol, audioCtx.currentTime);
  g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
  o.connect(g).connect(audioCtx.destination);
  o.start(); o.stop(audioCtx.currentTime + dur + 0.01);
}

/* ================= Kemal Abi (karakter) ================= */
const TIPS = [
  "Biliyor muydun? Yanığa diş macunu ya da yoğurt sürülmez; 20 dakika serin su yeter.",
  "Burun kanamasında baş geriye değil, ÖNE eğilir.",
  "Nöbet geçirenin ağzına kaşık sokulmaz. Dilini yutmaz, merak etme.",
  "Kalp masajı ritmi: dakikada 100–120. Ritim Testi'nde dene bakalım!",
  "Bebeklerde karın baskısı yapılmaz; 5 sırt darbesi + 5 göğüs baskısı.",
  "Zehirlenmede kusturmaya çalışma, 114'ü ara.",
  "Keneyi kolonyayla, sigarayla çıkarma; cımbızla düz yukarı çek.",
  "Kırığı yerine oturtmaya çalışma; olduğu gibi sabitle.",
  "İnme belirtisi: YÜZ kayması, KOL güçsüzlüğü, KONUŞMA bozukluğu. Biri bile varsa 112!",
  "Acil durumda önce kendi güvenliğin. Sonra 112.",
];
const THINKING = [
  "Hmm, bir bakayım…", "Çantamı karıştırıyorum…", "Kılavuzu açıyorum…", "Tamam, anladım, bekle…",
];

const kemal = {
  el: $("kemal"),
  busy: false,
  talkTimer: null,
  setMood(mood) {
    this.el.className = "kemal " + mood;
    $("bubble").classList.toggle("alarm", mood === "alarm");
  },
  say(text, mood = "talking", { speak = true, after = "idle" } = {}) {
    $("dots").hidden = true;
    $("say").textContent = text;
    this.setMood(mood);
    clearTimeout(this.talkTimer);
    const done = () => { if (!this.busy && after) this.setMood(after); };
    if (speak && state.sound && "speechSynthesis" in window) {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "tr-TR"; u.rate = 1.0;
      u.onend = done;
      speechSynthesis.speak(u);
    } else {
      // ses kapalıyken de ağız metnin uzunluğu kadar oynasın
      this.talkTimer = setTimeout(done, Math.min(4000, 600 + text.length * 40));
    }
  },
  think() {
    this.setMood("thinking");
    $("say").textContent = THINKING[Math.floor(Math.random() * THINKING.length)];
    $("dots").hidden = false;
    startThinkingSound();
  },
};

/* Sesli bekleme döngüsü: karar verilirken "düşünme" melodisi (ses açıksa) */
let thinkTimer = null;
function startThinkingSound() {
  if (!state.sound) return;
  const notes = [523, 659, 784, 659];
  let i = 0;
  const play = () => click(notes[i++ % notes.length], 0.09, 0.12);
  play(); thinkTimer = setInterval(play, 180);
}
function stopThinkingSound() { clearInterval(thinkTimer); thinkTimer = null; }

/* Kullanıcı yazarken de bekleme döngüsü: Kemal Abi dinler */
let listening = false;
document.addEventListener("input", (e) => {
  if (e.target.id !== "q" || kemal.busy) return;
  if (e.target.value.trim() && !listening) {
    listening = true;
    kemal.say("Hı hı, dinliyorum… Yazınca \"Sor\"a bas.", "thinking", { speak: false, after: null });
  } else if (!e.target.value.trim()) {
    listening = false;
  }
});

// Bekleme döngüsü: boşta kalınca Kemal Abi ipucu verir
let lastInteraction = Date.now();
document.addEventListener("pointerdown", () => { lastInteraction = Date.now(); });
document.addEventListener("keydown", () => { lastInteraction = Date.now(); });
setInterval(() => {
  const idle = kemal.el.classList.contains("idle");
  if (idle && !kemal.busy && !quiz.running && !rhythm.running && Date.now() - lastInteraction > 9000) {
    kemal.say(TIPS[Math.floor(Math.random() * TIPS.length)], "talking", { speak: false });
    lastInteraction = Date.now();
  }
}, 3000);

$("soundBtn").textContent = state.sound ? "🔊" : "🔇";
$("soundBtn").onclick = () => {
  state.sound = !state.sound; store.set("sound", state.sound);
  $("soundBtn").textContent = state.sound ? "🔊" : "🔇";
  if (!state.sound && "speechSynthesis" in window) speechSynthesis.cancel();
  kemal.say(state.sound ? "Tamam, artık sesli konuşuyorum!" : "Peki, sessiz moddayım.");
};

/* ================= Sekmeler ================= */
document.querySelectorAll(".tabs button").forEach((b) => {
  b.onclick = () => {
    document.querySelectorAll(".tabs button").forEach((x) => x.classList.toggle("active", x === b));
    for (const t of ["ask", "quiz", "rhythm"]) $("tab-" + t).hidden = t !== b.dataset.tab;
    stopMetronome();
    if (b.dataset.tab === "quiz" && !quiz.running) kemal.say("Görev zamanı! Bakalım ne kadar hazırlıklısın.");
    if (b.dataset.tab === "rhythm" && !rhythm.running) kemal.say("Kalbe ritmik vur. Dakikada 100 ile 120 arası olmalı!");
    if (b.dataset.tab === "ask") kemal.say("Ne oldu? Anlat, hemen bakalım.");
  };
});

/* ================= Klip gösterimi (Sor modu ve Görev modu ortak) ================= */
function youtubeId(url) {
  const m = (url || "").match(/(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([A-Za-z0-9_-]{11})/);
  return m ? m[1] : null;
}

const LAYER_NAMES = {
  critical: "Hayati kural (LLM'e gitmedi)", rule: "Anahtar kelime kuralı", guard: "Güvenlik filtresi",
  llm: "Hafif LLM (katalogdan seçim)", fallback: "Güvenli fallback",
};

function renderWhy(box, result, roundtripMs) {
  const why = document.createElement("div");
  why.className = "why";
  why.innerHTML = `
    <strong>🤔 Neden bu klip seçildi?</strong>
    <p class="reason"></p>
    <div class="stats">
      <span>Katman: <b class="layer"></b></span>
      <span>Güven: <b>%${Math.round(result.confidence * 100)}</b></span>
      <span>Yönlendirme: <b>${result.latency_ms} ms</b></span>
      ${roundtripMs != null ? `<span>İstek (ağ dahil): <b>${Math.round(roundtripMs)} ms</b></span>` : ""}
    </div>`;
  why.querySelector(".reason").textContent = result.reason;
  why.querySelector(".layer").textContent = LAYER_NAMES[result.layer] || result.layer;
  box.appendChild(why);
}

function renderClip(box, clip, { result = null, metronome = false, roundtripMs = null } = {}) {
  box.innerHTML = "";
  if (result && result.emergency_112) {
    box.insertAdjacentHTML("beforeend",
      `<div class="call112"><span>🚑 Hemen 112'yi ara</span><a href="tel:112">112'yi ara</a></div>`);
  }
  const h = document.createElement("h2"); h.textContent = clip.title; box.appendChild(h);
  if (result) renderWhy(box, result, roundtripMs);

  const yt = youtubeId(clip.media);
  if (yt) {
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${yt}?rel=0`;
    f.title = clip.media_title || clip.title;
    f.allow = "encrypted-media; picture-in-picture; fullscreen";
    f.referrerPolicy = "strict-origin-when-cross-origin";
    f.allowFullscreen = true;
    box.appendChild(f);
    const c = document.createElement("p"); c.className = "meta";
    c.textContent = `Video: ${clip.media_title || ""}${clip.media_channel ? " — " + clip.media_channel : ""} (YouTube)`;
    box.appendChild(c);
  } else if (clip.media) {
    const v = document.createElement("video");
    v.src = clip.media.startsWith("http") ? clip.media : "/media/" + clip.media;
    v.controls = true; v.playsInline = true;
    box.appendChild(v);
  }

  if (metronome && clip.metronome) {
    box.insertAdjacentHTML("beforeend", `
      <div class="metro">
        <div><strong>Kalp masajı ritmi: dakikada 110</strong></div>
        <div class="pulse" id="pulse">0</div>
        <div class="meta">Her tıkta bir baskı. 30'da 2 nefes (eğitimliysen) ya da kesintisiz devam.</div>
        <div class="row" style="justify-content:center"><button type="button" id="metroBtn">Metronomu başlat</button></div>
      </div>`);
    $("metroBtn").onclick = () => (metroTimer ? stopMetronome() : startMetronome());
  }

  const th = document.createElement("h3"); th.textContent = "📝 Transkript — adım adım"; box.appendChild(th);
  const ol = document.createElement("ol");
  for (const s of clip.steps || []) { const li = document.createElement("li"); li.textContent = s; ol.appendChild(li); }
  box.appendChild(ol);

  if (clip.source && clip.source !== "—") {
    const p = document.createElement("p"); p.className = "meta"; p.textContent = "Kaynak: " + clip.source; box.appendChild(p);
  }
  if (result) {
    box.insertAdjacentHTML("beforeend",
      `<details><summary class="meta">Yönlendirici çıktısı (JSON sözleşmesi)</summary><pre></pre></details>`);
    box.querySelector("pre").textContent = JSON.stringify(result, null, 2);
  }
  return ol;
}

function speakSteps(clip, ol) {
  if (!state.sound || !("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const items = [...ol.children];
  clip.steps.forEach((text, i) => {
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "tr-TR"; u.rate = 0.95;
    u.onstart = () => { kemal.setMood("talking"); items.forEach((li, j) => li.classList.toggle("active", j === i)); };
    u.onend = () => { if (i === clip.steps.length - 1) { kemal.setMood("idle"); items.forEach((li) => li.classList.remove("active")); } };
    speechSynthesis.speak(u);
  });
}

/* ================= CPR metronomu ================= */
let metroTimer = null, metroCount = 0;
function startMetronome() {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  metroCount = 0;
  const tick = () => {
    metroCount = metroCount % 30 + 1;
    const p = $("pulse"); if (!p) return stopMetronome();
    p.textContent = metroCount; p.classList.add("beat");
    setTimeout(() => p.classList.remove("beat"), 90);
    click(metroCount === 30 ? 1320 : 880);
  };
  tick(); metroTimer = setInterval(tick, 60000 / 110);
  $("metroBtn").textContent = "Metronomu durdur";
  kemal.setMood("talking"); $("say").textContent = "Bas! Bas! Bas! Ritmi bozma, ekip gelene kadar devam!";
}
function stopMetronome() {
  clearInterval(metroTimer); metroTimer = null;
  if ($("pulse")) $("pulse").textContent = "0";
  if ($("metroBtn")) $("metroBtn").textContent = "Metronomu başlat";
}

/* ================= SOR modu ================= */
const CHIPS = ["Nefes almıyor", "Boğuluyor", "Bebek boğuluyor", "Çok kan kaybediyor", "Elim yandı",
               "Bayıldı ama nefes alıyor", "Göğüs ağrısı", "Ayağım burkuldu"];
CHIPS.forEach((c) => {
  const b = document.createElement("button");
  b.type = "button"; b.textContent = c;
  b.onclick = () => { $("q").value = c; ask(c); };
  $("chips").appendChild(b);
});
$("f").onsubmit = (e) => { e.preventDefault(); ask($("q").value); };

async function ask(query) {
  if (!query.trim()) return;
  listening = false;
  stopMetronome();
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  kemal.busy = true; kemal.think();
  $("out").hidden = true;
  const started = performance.now();
  let data;
  try {
    const res = await fetch("/api/route", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query }),
    });
    data = await res.json();
  } catch {
    data = { result: { emergency_112: true, clip_id: "ERROR" },
             clip: { title: "Bağlantı hatası", steps: ["Sunucuya ulaşılamadı.", "Acil bir durumsa hemen 112'yi ara."] } };
  }
  const roundtripMs = performance.now() - started; // gerçek istek süresi (yapay bekleme hariç)
  const { result, clip } = data;
  // Bekleme döngüsü yalnızca acil olmayan durumlarda kısa bir "düşünme" anı gösterir; acil durumda bekletmez.
  if (!result.emergency_112) {
    const wait = 700 - (performance.now() - started);
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));
  }
  stopThinkingSound();
  kemal.busy = false;
  const ol = renderClip($("out"), clip, { result, metronome: true, roundtripMs });
  $("out").hidden = false;

  if (result.emergency_112) {
    kemal.say(`Hemen 112'yi ara! ${clip.title}. Adımları birlikte yapalım.`, "alarm");
  } else if (result.fallback) {
    kemal.say("Bu konuda bir klibim yok. Acil bir durumsa 112'yi ara, zehirlenmede 114.", "sad");
  } else {
    kemal.say(`Sakin ol, buna ne yapılacağını biliyorum: ${clip.title}.`, "talking");
  }
  if (!youtubeId(clip.media) && !clip.media) setTimeout(() => speakSteps(clip, ol), 2500);

  state.asked += 1; store.set("asked", state.asked);
  if (state.asked >= 5) award("merakli");
}

/* Sesle sorma (tarayıcı destekliyorsa) */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
if (!SR) $("mic").hidden = true;
else $("mic").onclick = () => {
  const r = new SR(); r.lang = "tr-TR"; r.interimResults = false;
  kemal.say("Dinliyorum…", "thinking", { speak: false, after: null });
  r.onresult = (e) => { const t = e.results[0][0].transcript; $("q").value = t; ask(t); };
  r.onerror = () => kemal.say("Seni duyamadım, yazarak da sorabilirsin.", "sad", { speak: false });
  r.start();
};

/* ================= GÖREV modu ================= */
const QUIZ_LEN = 10, QUIZ_TIME = 20;
const quiz = { running: false, list: [], i: 0, score: 0, streak: 0, best: 0, correct: 0, timer: null, left: 0, current: null };
let SCENARIOS = null;

function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

$("bestQuiz").textContent = state.bestQuiz ? `En iyi skorun: ${state.bestQuiz}` : "";
$("quizGo").onclick = startQuiz;

async function startQuiz() {
  if (!SCENARIOS) SCENARIOS = (await (await fetch("/api/scenarios")).json()).scenarios;
  Object.assign(quiz, { running: true, list: shuffle([...SCENARIOS]).slice(0, QUIZ_LEN), i: 0, score: 0, streak: 0, best: 0, correct: 0 });
  $("quizStart").hidden = true; $("quizEnd").hidden = true; $("quizRun").hidden = false;
  kemal.say("Hazır ol! İlk senaryo geliyor.", "talking", { speak: false });
  showQuestion();
}

function showQuestion() {
  const s = quiz.list[quiz.i];
  const order = shuffle(s.options.map((text, idx) => ({ text, idx })));
  quiz.current = { s, order, answered: false };
  $("qNum").textContent = `${quiz.i + 1}/${quiz.list.length}`;
  $("qScore").textContent = `${quiz.score} puan`;
  $("qStreak").textContent = quiz.streak >= 2 ? `🔥 ${quiz.streak} seri` : "";
  $("qLevel").textContent = "★".repeat(s.level) + "☆".repeat(3 - s.level);
  $("qText").textContent = s.text;
  $("qOpts").innerHTML = "";
  order.forEach((o, k) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = `${k + 1}) ${o.text}`;
    b.onclick = () => answer(k);
    $("qOpts").appendChild(b);
  });
  $("qFeedback").hidden = true; $("qClipBox").innerHTML = "";
  $("qClip").disabled = false;
  if (state.sound) kemal.say(s.text, "talking");
  quiz.left = QUIZ_TIME;
  clearInterval(quiz.timer);
  quiz.timer = setInterval(() => {
    quiz.left -= 0.1;
    const pct = Math.max(0, quiz.left / QUIZ_TIME * 100);
    $("timerFill").style.width = pct + "%";
    $("timerFill").classList.toggle("low", quiz.left < 5);
    if (quiz.left <= 0) answer(-1);
  }, 100);
}

function answer(k) {
  const cur = quiz.current;
  if (!cur || cur.answered) return;
  cur.answered = true;
  clearInterval(quiz.timer);
  const btns = [...$("qOpts").children];
  btns.forEach((b, j) => {
    b.disabled = true;
    if (cur.order[j].idx === cur.s.correct) b.classList.add("right");
    else if (j === k) b.classList.add("wrong");
  });
  const ok = k >= 0 && cur.order[k].idx === cur.s.correct;
  if (ok) {
    quiz.streak += 1; quiz.correct += 1; quiz.best = Math.max(quiz.best, quiz.streak);
    const mult = 1 + 0.25 * Math.min(quiz.streak - 1, 4);
    const pts = Math.round((100 + 50 * Math.max(0, quiz.left) / QUIZ_TIME) * mult);
    quiz.score += pts;
    popup(`+${pts}${mult > 1 ? ` (x${mult})` : ""}`);
    click(1046, 0.12); setTimeout(() => click(1318, 0.15), 110);
    kemal.say(["Aferin!", "Harikasın!", "İşte bu!", "Tam isabet!"][Math.floor(Math.random() * 4)], "happy", { speak: state.sound });
    if (quiz.streak >= 5) award("seri5");
  } else {
    quiz.streak = 0;
    click(220, 0.25);
    kemal.say(k < 0 ? "Süre doldu! Gerçek hayatta da saniyeler önemli." : "Dikkat! Bu yaygın bir hata.", "sad", { speak: state.sound });
  }
  $("qExplain").textContent = (ok ? "✅ " : "❌ ") + cur.s.explain;
  $("qScore").textContent = `${quiz.score} puan`;
  $("qStreak").textContent = quiz.streak >= 2 ? `🔥 ${quiz.streak} seri` : "";
  $("qNext").textContent = quiz.i + 1 < quiz.list.length ? "Sonraki ➜" : "Sonuçları gör";
  $("qFeedback").hidden = false;
  $("qNext").focus();
}

$("qClip").onclick = async () => {
  $("qClip").disabled = true;
  const clip = await (await fetch("/api/clip/" + encodeURIComponent(quiz.current.s.clip_id))).json();
  renderClip($("qClipBox"), clip);
};
$("qNext").onclick = () => {
  quiz.i += 1;
  if (quiz.i < quiz.list.length) showQuestion(); else endQuiz();
};

function endQuiz() {
  quiz.running = false;
  $("quizRun").hidden = true;
  const n = quiz.list.length;
  const newBest = quiz.score > state.bestQuiz;
  if (newBest) { state.bestQuiz = quiz.score; store.set("bestQuiz", quiz.score); }
  const verdict = quiz.correct === n ? "Kusursuz! Kemal Abi seninle gurur duyuyor."
    : quiz.correct >= 7 ? "Çok iyi! Birkaç küçük hatayı tekrar et, hazırsın."
    : quiz.correct >= 4 ? "Fena değil ama gerçek hayatta bu hatalar pahalıya patlar. Bir tur daha?"
    : "Bolca pratik lazım. Yanlışlarının klibini izleyip tekrar dene!";
  $("quizEnd").innerHTML = `
    <h2>Görev tamamlandı!</h2>
    <div class="bigscore">${quiz.score}</div>
    <p>${quiz.correct}/${n} doğru · en uzun seri ${quiz.best}${newBest ? " · 🏆 Yeni rekor!" : ""}</p>
    <p>${verdict}</p>
    <button type="button" id="quizAgain">Tekrar oyna</button>`;
  $("quizEnd").hidden = false;
  $("quizAgain").onclick = startQuiz;
  $("bestQuiz").textContent = `En iyi skorun: ${state.bestQuiz}`;
  kemal.say(verdict, quiz.correct >= 7 ? "happy" : "talking");
  award("ilk_gorev");
  if (quiz.correct === n) award("kusursuz");
  addXP(quiz.score);
}

document.addEventListener("keydown", (e) => {
  if ($("tab-quiz").hidden || !quiz.running || !quiz.current) return;
  if (!quiz.current.answered && /^[1-4]$/.test(e.key)) answer(+e.key - 1);
  else if (quiz.current.answered && e.key === "Enter") { e.preventDefault(); $("qNext").click(); }
});

/* ================= RİTİM testi ================= */
const R_TIME = 15;
const rhythm = { running: false, taps: [], start: 0, timer: null, guideTimer: null, cooldownUntil: 0 };

function bpmToPct(bpm) { return Math.max(0, Math.min(100, (bpm - 60) / 100 * 100)); }

function tap() {
  const now = performance.now();
  if (!rhythm.running && now < rhythm.cooldownUntil) return; // bitişten hemen sonraki fazla vuruşlar sonucu silmesin
  $("pad").classList.add("press"); setTimeout(() => $("pad").classList.remove("press"), 70);
  click(660, 0.05, 0.25);
  if (!rhythm.running) startRhythm(now);
  rhythm.taps.push(now);
  const t = rhythm.taps;
  if (t.length >= 2) {
    const recent = t.slice(-4);
    const avg = (recent[recent.length - 1] - recent[0]) / (recent.length - 1);
    const bpm = Math.round(60000 / avg);
    $("bpm").textContent = bpm;
    $("needle").style.left = `calc(${bpmToPct(bpm)}% - 2px)`;
  }
}

function startRhythm(now) {
  rhythm.running = true; rhythm.taps = []; rhythm.start = now;
  $("rResult").innerHTML = "";
  $("guide").disabled = true;
  kemal.say("Bas! Ritmi koru!", "talking", { speak: false, after: null });
  if ($("guide").checked) rhythm.guideTimer = setInterval(() => click(1320, 0.05, 0.15), 60000 / 110);
  rhythm.timer = setInterval(() => {
    const left = R_TIME - (performance.now() - rhythm.start) / 1000;
    $("rTime").textContent = left > 0 ? `Kalan: ${left.toFixed(1)} sn` : "Bitti!";
    if (left <= 0) endRhythm();
  }, 100);
}

function endRhythm() {
  clearInterval(rhythm.timer); clearInterval(rhythm.guideTimer);
  rhythm.running = false; $("guide").disabled = false;
  rhythm.cooldownUntil = performance.now() + 1500;
  const t = rhythm.taps;
  const intervals = t.slice(1).map((x, i) => x - t[i]).filter((d) => d > 150 && d < 2000);
  $("bpm").textContent = "—";
  if (intervals.length < 5) {
    $("rTime").textContent = "Çok az baskı yaptın. Tekrar denemek için kalbe dokun.";
    kemal.say("Daha çok basman lazım! Ekip gelene kadar durmak yok.", "sad");
    return;
  }
  const bpms = intervals.map((d) => 60000 / d);
  const inRange = bpms.filter((b) => b >= 100 && b <= 120).length / bpms.length;
  const avg = Math.round(60000 / (intervals.reduce((a, b) => a + b, 0) / intervals.length));
  const guided = $("guide").checked;
  let score = Math.round(inRange * 100);
  if (guided) score = Math.round(score / 2);
  const tip = avg < 100 ? "Biraz yavaşsın, hızlan!" : avg > 120 ? "Çok hızlısın; göğsün geri yükselmesine izin ver." : "Hız tam yerinde!";
  $("rTime").textContent = "Tekrar denemek için kalbe dokun.";
  $("rResult").innerHTML = `
    <div class="bigscore">${score}</div>
    <p>Ortalama <strong>${avg}</strong> baskı/dk · doğru aralıktaki baskı oranı: <strong>%${Math.round(inRange * 100)}</strong>${guided ? " · kılavuzlu mod" : ""}</p>
    <p>${tip}</p>`;
  $("needle").style.left = `calc(${bpmToPct(avg)}% - 2px)`;
  kemal.say(score >= 80 ? `Muhteşem! ${tip}` : tip, score >= 80 ? "happy" : "talking");
  if (score > state.bestRhythm) { state.bestRhythm = score; store.set("bestRhythm", score); }
  if (!guided && score >= 80) award("ritim");
  addXP(score);
}

$("pad").addEventListener("pointerdown", (e) => { e.preventDefault(); tap(); });
document.addEventListener("keydown", (e) => {
  if ($("tab-rhythm").hidden || e.code !== "Space" || e.repeat) return;
  e.preventDefault(); tap();
});

/* ================= Başlat ================= */
renderXP();
setTimeout(() => kemal.say("Merhaba! Ben Kemal Abi, paramediğim. Ne olduğunu anlat ya da Görev Modu'nda kendini dene!", "talking", { speak: false }), 400);
