'use strict';
/*
 * Git Acil Servisi arayüzü.
 * Akış: soru → bekleme döngüsü görünür → POST /api/route → cevap klibi yüklenir (canplay)
 *       → çapraz geçiş (opacity) → bekleme videosu durdurulur.
 * Not: API anahtarı bu dosyada yoktur; tüm LLM çağrıları sunucu tarafındadır.
 */
(() => {
  const MIN_WAIT_MS = 900;          // bekleme döngüsünün en az görünme süresi (ani sıçramayı önler)
  const ROUTE_TIMEOUT_MS = 10000;   // sunucu yanıtı için üst sınır
  const VIDEO_READY_TIMEOUT_MS = 8000;
  const FADE_MS = 450;

  const $ = (id) => document.getElementById(id);
  const el = {
    form: $('ask-form'), query: $('query'), askButton: $('ask-button'),
    stage: $('stage'), wait: $('wait-video'), answer: $('answer-video'),
    status: $('status'), error: $('error'), replay: $('replay-button'), download: $('download-link'),
    result: $('result'), title: $('clip-title'), category: $('clip-category'), clipId: $('clip-id'),
    fallbackFlag: $('fallback-flag'), confidence: $('confidence-value'), confidenceBar: $('confidence-bar'),
    latencyRouter: $('latency-router'), latencyTotal: $('latency-total'), route: $('route'),
    reason: $('reason'), transcript: $('transcript'), mode: $('mode-badge'),
    catalogList: $('catalog-list'), catalogCount: $('catalog-count'),
  };

  const ROUTE_LABELS = {
    deterministic: 'Deterministik kural',
    'deterministic-ambiguous': 'Kural (belirsiz, LLM kapalı)',
    llm: 'Hafif LLM',
    'llm-error': 'LLM hatası → fallback',
    security: 'Güvenlik kapısı',
    empty: 'Boş sorgu',
    'off-topic': 'Konu dışı',
    'no-match': 'Eşleşme yok → fallback',
    'contract-guard': 'Sözleşme koruması',
    manual: 'Katalogdan elle',
  };

  let requestSeq = 0;
  let waitBroken = false;

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  function setStatus(text) { el.status.textContent = text; }
  function showError(text) { el.error.textContent = text; el.error.hidden = !text; }

  function setStage(mode) {
    el.stage.classList.remove('idle', 'waiting', 'answering');
    el.stage.classList.add(mode);
    el.stage.setAttribute('aria-busy', String(mode === 'waiting'));
  }

  function setBusy(busy) {
    el.askButton.disabled = busy;
    el.askButton.textContent = busy ? 'Yönlendiriliyor…' : 'Sor';
  }

  // ---------------------------------------------------------------- bekleme döngüsü
  function playWait() {
    el.wait.muted = true;  // bekleme döngüsü her zaman sessiz
    const playing = el.wait.play();
    if (!playing) return;
    playing.catch((err) => {
      if (err.name === 'AbortError') return;
      waitBroken = true;
      el.stage.classList.add('wait-failed');
    });
  }

  function revealPlayer() {
    // Oynatıcı tamamen görünmüyorsa üst kenarı ekranın üstünden 16 px aşağıda olacak şekilde kaydır;
    // böylece alt kenar ve düğme çubuğu ekran kenarına yapışmaz. Zaten görünüyorsa sayfa oynamaz.
    const player = el.stage.closest('.player');
    const box = player.getBoundingClientRect();
    const margin = 16;
    if (box.top >= margin && box.bottom <= window.innerHeight - margin) return;
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: window.scrollY + box.top - margin, behavior: reduce ? 'auto' : 'smooth' });
  }

  function startWaitLoop() {
    el.answer.pause();
    setStage('waiting');
    revealPlayer();
    el.stage.classList.toggle('wait-failed', waitBroken);
    if (!waitBroken) playWait();
  }

  el.wait.addEventListener('error', () => {
    waitBroken = true;
    el.stage.classList.add('wait-failed');
  });

  // ---------------------------------------------------------------- cevap klibi
  function waitForReady(video, timeoutMs) {
    if (video.readyState >= 3) return Promise.resolve();
    return new Promise((resolve, reject) => {
      const done = (fn, arg) => { clearTimeout(timer); video.removeEventListener('canplay', onReady); video.removeEventListener('error', onError); fn(arg); };
      const onReady = () => done(resolve);
      const onError = () => done(reject, new Error('Video dosyası yüklenemedi.'));
      const timer = setTimeout(() => done(reject, new Error('Video zamanında yüklenemedi.')), timeoutMs);
      video.addEventListener('canplay', onReady);
      video.addEventListener('error', onError);
    });
  }

  async function playAnswer(clip, seq) {
    el.answer.src = clip.video;
    el.answer.load();
    el.download.href = clip.video;
    el.download.hidden = false;
    try {
      await waitForReady(el.answer, VIDEO_READY_TIMEOUT_MS);
    } catch (err) {
      if (seq !== requestSeq) return;
      el.wait.pause();
      setStage('idle');
      showError(`${err.message} Transkript aşağıda gösteriliyor; videoyu "MP4'ü indir" bağlantısıyla deneyebilirsin.`);
      setStatus('');
      return;
    }
    if (seq !== requestSeq) return;
    el.answer.currentTime = 0;
    try { await el.answer.play(); } catch (err) { /* otomatik oynatma engellendiyse kontroller görünür kalır */ }
    setStage('answering');               // CSS opacity geçişi: bekleme → cevap
    setTimeout(() => { if (seq === requestSeq) el.wait.pause(); }, FADE_MS);
    el.replay.disabled = false;
    setStatus('Klip oynatılıyor');
  }

  // ---------------------------------------------------------------- sonuç paneli
  function renderResult(data, totalMs) {
    const { decision, meta, clip } = data;
    el.result.hidden = false;
    el.title.textContent = clip.title;
    el.category.textContent = clip.category_label;
    el.category.className = `badge cat-${clip.category}`;
    el.clipId.textContent = decision ? decision.clip_id : clip.id;
    el.fallbackFlag.hidden = !(decision && decision.fallback);
    if (decision) {
      const pct = Math.round(decision.confidence * 100);
      el.confidence.textContent = `${decision.confidence.toFixed(2)} (%${pct})`;
      el.confidenceBar.style.width = `${pct}%`;
      el.confidenceBar.classList.toggle('low', decision.confidence < 0.6);
      el.reason.textContent = decision.reason;
    } else {
      el.confidence.textContent = '—';
      el.confidenceBar.style.width = '0';
      el.reason.textContent = 'Klip katalogdan elle seçildi; yönlendirici kullanılmadı.';
    }
    el.latencyRouter.textContent = meta && typeof meta.latency_ms === 'number' ? `${meta.latency_ms.toFixed(2)} ms` : '—';
    el.latencyTotal.textContent = totalMs != null ? `istek dahil ${Math.round(totalMs)} ms` : '';
    el.route.textContent = ROUTE_LABELS[meta?.route] || meta?.route || '—';
    el.transcript.textContent = clip.transcript || 'Transkript bulunamadı.';
    el.transcript.scrollTop = 0;
  }

  // ---------------------------------------------------------------- API
  async function postRoute(query) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), ROUTE_TIMEOUT_MS);
    try {
      const res = await fetch('api/route', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
        signal: ctrl.signal,
      });
      if (!res.ok) throw new Error(`Sunucu hatası (${res.status}).`);
      const data = await res.json();
      if (!data || !data.decision || !data.clip) throw new Error('Sunucu yanıtı beklenen biçimde değil.');
      return data;
    } catch (err) {
      if (err.name === 'AbortError') throw new Error('Sunucu zamanında yanıt vermedi.');
      if (err instanceof TypeError) throw new Error('Sunucuya ulaşılamadı. "python3 server.py" çalışıyor mu?');
      throw err;
    } finally {
      clearTimeout(timer);
    }
  }

  async function ask(query) {
    const seq = ++requestSeq;
    showError('');
    setBusy(true);
    el.replay.disabled = true;
    setStatus('Vakanız triyaj ediliyor…');
    startWaitLoop();
    const started = performance.now();
    try {
      const [data] = await Promise.all([postRoute(query), sleep(MIN_WAIT_MS)]);
      if (seq !== requestSeq) return;
      renderResult(data, performance.now() - started);
      setStatus('Klip yükleniyor…');
      await playAnswer(data.clip, seq);
    } catch (err) {
      if (seq !== requestSeq) return;
      el.wait.pause();
      setStage('idle');
      setStatus('');
      showError(err.message || 'Beklenmeyen bir hata oluştu.');
    } finally {
      if (seq === requestSeq) setBusy(false);
    }
  }

  async function playFromCatalog(clipId) {
    const seq = ++requestSeq;
    showError('');
    startWaitLoop();
    try {
      const res = await fetch(`api/clip/${encodeURIComponent(clipId)}`);
      if (!res.ok) throw new Error('Klip bilgisi alınamadı.');
      const clip = await res.json();
      if (seq !== requestSeq) return;
      renderResult({ decision: null, meta: { route: 'manual' }, clip }, null);
      await playAnswer(clip, seq);
    } catch (err) {
      if (seq !== requestSeq) return;
      setStage('idle');
      showError(err.message);
    }
  }

  async function loadCatalog() {
    try {
      const res = await fetch('api/catalog');
      if (!res.ok) throw new Error();
      const data = await res.json();
      el.mode.textContent = data.mode === 'hybrid' ? 'Hibrit mod · LLM açık' : 'Deterministik mod · LLM kapalı';
      el.mode.classList.toggle('hybrid', data.mode === 'hybrid');
      el.catalogCount.textContent = String(data.clips.length);
      el.catalogList.replaceChildren(...data.clips.map((clip) => {
        const li = document.createElement('li');
        const btn = document.createElement('button');
        btn.type = 'button';
        const name = document.createElement('span');
        name.textContent = clip.title;
        const id = document.createElement('small');
        id.textContent = data.categories[clip.category];
        btn.append(name, id);
        btn.addEventListener('click', () => playFromCatalog(clip.id));
        li.append(btn);
        return li;
      }));
    } catch {
      el.mode.textContent = 'Sunucuya ulaşılamadı';
      showError('Sunucuya ulaşılamadı. Uygulamayı "python3 server.py" ile başlatıp http://127.0.0.1:8000 adresini açın.');
    }
  }

  // ---------------------------------------------------------------- olaylar
  el.form.addEventListener('submit', (event) => {
    event.preventDefault();
    const query = el.query.value.trim();
    if (!query) { showError('Lütfen bir Git sorusu yaz.'); el.query.focus(); return; }
    ask(query);
  });
  for (const chip of document.querySelectorAll('.chip')) {
    // Düğmede kısa etiket gösterilir; gönderilen soru data-query içindeki tam cümledir.
    chip.addEventListener('click', () => {
      const question = chip.dataset.query || chip.textContent;
      el.query.value = question;
      ask(question);
    });
  }
  el.replay.addEventListener('click', () => {
    el.answer.currentTime = 0;
    el.answer.play().catch(() => {});
    setStage('answering');
  });
  el.answer.addEventListener('ended', () => setStatus('Klip bitti.'));
  el.answer.addEventListener('error', () => {
    if (el.stage.classList.contains('answering')) showError('Video oynatılırken hata oluştu.');
  });

  loadCatalog();
})();
