// Git Acil Servis arayüzü: bekleme döngüsü -> yanıt klibi -> bekleme döngüsü.
// İki <video> üst üste durur; yanıt klibi arka planda "canplay" olana kadar
// bekleme döngüsü oynamaya devam eder, sonra opaklık geçişiyle değişir (siyah kare yok).
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const idle = $("idle"), answer = $("answer"), caption = $("caption");
  const form = $("ask"), input = $("q"), send = $("send");
  const LOAD_TIMEOUT_MS = 6000;

  let catalog = { by_id: {} };
  let reqSeq = 0;           // eski isteklerin geç gelen yanıtlarını yok saymak için
  let started = false;
  let muted = false;

  // ---------------------------------------------------------- yardımcılar
  function showCaption(text, isErr = false) {
    caption.textContent = text;
    caption.classList.toggle("err", isErr);
    caption.hidden = !text;
  }

  function toIdle() {
    answer.pause();
    idle.muted = muted;
    idle.play().catch(() => {});
    idle.classList.add("visible");
    answer.classList.remove("visible");
  }

  function playAnswer(clip, seq) {
    return new Promise((resolve) => {
      let done = false;
      const finish = (ok, msg) => {
        if (done) return;
        done = true;
        clearTimeout(timer);
        answer.removeEventListener("canplay", onReady);
        answer.removeEventListener("error", onError);
        if (!ok) { showCaption(msg, true); toIdle(); }
        resolve(ok);
      };
      const onReady = () => {
        if (seq !== reqSeq) return finish(false, "");
        answer.muted = muted;
        answer.currentTime = 0;
        answer.play().then(() => {
          answer.classList.add("visible");
          idle.classList.remove("visible");
          setTimeout(() => idle.pause(), 300); // geçiş bitince döngüyü durdur
          showCaption("");
          finish(true);
        }).catch(() => finish(false, "Tarayıcı oynatmayı engelledi; transkript panelde."));
      };
      const onError = () => finish(false, `Klip dosyası yüklenemedi (${clip.video}); transkript panelde.`);
      const timer = setTimeout(() => finish(false, "Klip zamanında yüklenemedi; transkript panelde."), LOAD_TIMEOUT_MS);
      answer.addEventListener("canplay", onReady);
      answer.addEventListener("error", onError);
      answer.src = clip.video;
      answer.load();
    });
  }

  answer.addEventListener("ended", toIdle);

  function render(d, rttMs) {
    const clip = catalog.by_id[d.clip_id] || {};
    $("empty").hidden = true;
    $("card").hidden = false;
    $("c-title").textContent = clip.title || d.clip_id;
    $("c-cat").textContent = d.category + (d.fallback ? " · fallback" : "");
    $("c-layer").textContent = "katman: " + d.layer;
    $("c-layer").dataset.layer = d.layer;
    $("c-id").textContent = d.clip_id;
    $("c-conf").textContent = d.confidence.toFixed(2);
    $("c-conf-bar").style.width = Math.round(d.confidence * 100) + "%";
    $("c-lat").textContent = d.latency_ms.toFixed(1) + " ms";
    $("c-rtt").textContent = Math.round(rttMs) + " ms";
    $("c-reason").textContent = d.reason;
    const cmds = clip.commands || [];
    $("c-cmd-h").hidden = $("c-cmds").hidden = cmds.length === 0;
    $("c-cmds").textContent = cmds.map((c) => (c.startsWith("#") ? c : "$ " + c)).join("\n");
    $("c-transcript").textContent = clip.transcript || "";
    renderAlternatives(d.alternatives || []);
  }

  // FALLBACK_UNSURE: "Bunu mu demek istedin?" — tıklanan klip router'a sorulmadan oynar
  function renderAlternatives(ids) {
    const list = $("alts-list");
    list.replaceChildren();
    ids.filter((id) => catalog.by_id[id]).forEach((id) => {
      const c = catalog.by_id[id];
      const b = document.createElement("button");
      b.type = "button";
      const small = document.createElement("small");
      small.textContent = `${id} · ${c.category}`;
      b.append(c.title, small);
      b.addEventListener("click", () => chooseClip(id));
      list.append(b);
    });
    $("alts").hidden = list.children.length === 0;
  }

  async function chooseClip(id) {
    const c = catalog.by_id[id];
    const seq = ++reqSeq;
    const d = { clip_id: id, category: c.category, confidence: 1, fallback: false, layer: "kullanıcı",
                reason: "Kullanıcı önerilen teşhislerden bunu seçti.", latency_ms: 0, alternatives: [] };
    render(d, 0);
    addHistory("(öneriden seçildi)", d, 0);
    await playAnswer(c, seq);
  }

  function addHistory(q, d, rttMs) {
    const li = document.createElement("li");
    const code = document.createElement("code");
    code.textContent = d.clip_id;
    li.append(code, ` · ${d.layer} · ${Math.round(rttMs)} ms — `, q.length > 60 ? q.slice(0, 60) + "…" : q);
    const list = $("history");
    list.prepend(li);
    while (list.children.length > 6) list.lastChild.remove();
  }

  function start() {
    if (started) return;
    started = true;
    $("enter").remove();
    toIdle();
  }

  // ---------------------------------------------------------------- akış
  async function ask(q) {
    start();
    const seq = ++reqSeq;
    toIdle(); // düşünürken bekleme döngüsü oynar (spinner yok)
    send.disabled = true;
    const t0 = performance.now();
    const tick = setInterval(() => showCaption(`Triyaj yapılıyor… ${Math.round(performance.now() - t0)} ms`), 50);
    let d;
    try {
      const res = await fetch("api/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q }),
      });
      if (!res.ok) throw new Error("HTTP " + res.status);
      d = await res.json();
    } catch (e) {
      clearInterval(tick);
      send.disabled = false;
      showCaption("Sunucuya ulaşılamadı: " + e.message, true);
      return;
    }
    clearInterval(tick);
    send.disabled = false;
    if (seq !== reqSeq) return;
    const rtt = performance.now() - t0;
    render(d, rtt);
    addHistory(q, d, rtt);
    const clip = catalog.by_id[d.clip_id];
    if (clip) await playAnswer(clip, seq);
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = input.value.trim();
    if (q) ask(q);
  });
  document.querySelectorAll(".chips [data-q]").forEach((b) =>
    b.addEventListener("click", () => { input.value = b.dataset.q; ask(b.dataset.q); }));
  $("enter").addEventListener("click", start);
  $("mute").addEventListener("click", (e) => {
    muted = !muted;
    idle.muted = answer.muted = muted;
    e.currentTarget.textContent = muted ? "🔇 Ses kapalı" : "🔊 Ses açık";
    e.currentTarget.setAttribute("aria-pressed", String(muted));
  });

  // ---------------------------------------------------------- başlangıç
  fetch("clips.json").then((r) => r.json()).then((data) => {
    data.clips.forEach((c) => (catalog.by_id[c.id] = c));
    const idleClip = catalog.by_id[data.idle_clip_id];
    if (idleClip) idle.src = idleClip.video;
  });
  fetch("api/health").then((r) => r.json()).then((h) => {
    const m = $("mode");
    m.textContent = h.llm ? "LLM: " + h.model : "çevrimdışı: guard + kural";
    m.classList.toggle("on", !!h.llm);
  }).catch(() => ($("mode").textContent = "sunucu yok"));
})();
