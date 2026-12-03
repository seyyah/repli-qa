const element = id => document.getElementById(id);
const form = element('question-form');
const query = element('query');
const submit = element('submit');
const audio = element('audio');
const wait = element('wait');
const answer = element('answer');
const stage = element('stage');
const caption = element('stage-caption');
const play = element('play');
const status = element('status');
const result = element('result');
const latency = element('latency');
let catalog;
let controller;

async function readJson(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}

function setStage(state, message) {
  stage.dataset.state = state;
  caption.textContent = message;
  caption.hidden = !message;
}

function waitForVideo(video, signal) {
  if (signal.aborted) return Promise.resolve(false);
  if (video.readyState >= HTMLMediaElement.HAVE_FUTURE_DATA) return Promise.resolve(true);
  return new Promise(resolve => {
    const onReady = () => finish(true);
    const onError = () => finish(false);
    const timer = setTimeout(onError, 8000);
    function finish(ready) {
      clearTimeout(timer);
      video.removeEventListener('canplay', onReady);
      video.removeEventListener('error', onError);
      signal.removeEventListener('abort', onError);
      resolve(ready);
    }
    video.addEventListener('canplay', onReady, { once: true });
    video.addEventListener('error', onError, { once: true });
    signal.addEventListener('abort', onError, { once: true });
  });
}

function showResult(decision, clip) {
  element('clip-id').textContent = clip.id;
  element('topic').textContent = clip.title;
  element('reason').textContent = decision.reason;
  element('transcript').textContent = clip.transcript;
  element('test-case').hidden = !clip.example;
  element('clarification').hidden = Boolean(clip.example);
  if (clip.example) {
    element('case-input').textContent = clip.example.input;
    element('case-expected').textContent = clip.example.expected;
    element('case-next').textContent = clip.example.next;
  } else {
    element('clarification').textContent = clip.description;
  }
  latency.textContent = `${decision.latency_ms} ms`;
  latency.hidden = false;
  result.hidden = false;
  status.textContent = '';
}

audio.addEventListener('change', () => {
  wait.muted = !audio.checked;
  answer.muted = !audio.checked;
});

element('examples').addEventListener('click', event => {
  const button = event.target.closest('button[data-question]');
  if (!button) return;
  query.value = button.dataset.question;
  query.focus();
});

play.addEventListener('click', async () => {
  try {
    await answer.play();
    play.hidden = true;
  } catch {
    status.textContent = 'Tarayıcı bu klibi oynatamadı. Transkripti okuyabilirsin.';
  }
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  if (!catalog) return;
  controller?.abort();
  controller = new AbortController();
  const { signal } = controller;
  const requestSignal = AbortSignal.any([signal, AbortSignal.timeout(5000)]);
  answer.pause();
  answer.hidden = true;
  play.hidden = true;
  wait.hidden = false;
  wait.muted = !audio.checked;
  wait.currentTime = 0;
  wait.play().catch(() => {});
  setStage('waiting', 'Klip seçiliyor…');
  status.textContent = 'Soru değerlendiriliyor.';
  result.hidden = true;
  latency.hidden = true;

  try {
    const decision = await readJson('/api/route', {
      method: 'POST', signal: requestSignal,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query.value }),
    });
    if (signal.aborted) return;
    const clip = catalog.replies.find(item => item.id === decision.clip_id);
    if (!clip) throw new Error('Katalogda olmayan klip');
    showResult(decision, clip);
    answer.poster = clip.poster || '';
    answer.src = clip.video;
    answer.load();
    const ready = await waitForVideo(answer, signal);
    if (signal.aborted) return;
    wait.pause();
    wait.hidden = true;
    answer.hidden = false;
    answer.muted = !audio.checked;
    setStage('answer', '');
    if (ready) {
      try {
        await answer.play();
      } catch {
        if (!signal.aborted) play.hidden = false;
      }
    } else {
      status.textContent = 'Klip yüklenemedi. Transkripti okuyabilir veya tekrar deneyebilirsin.';
      play.hidden = false;
    }
  } catch {
    if (signal.aborted) return;
    wait.pause();
    setStage('idle', 'Klip yüklenemedi');
    status.textContent = 'Yanıt alınamadı. Soruyu tekrar göndermeyi dene.';
  }
});

try {
  catalog = await readJson('/api/catalog');
  wait.poster = catalog.wait.poster || '';
  wait.src = catalog.wait.video;
  submit.disabled = false;
} catch {
  status.textContent = 'Klip arşivi açılmadı. Sayfayı yenileyip tekrar dene.';
}
