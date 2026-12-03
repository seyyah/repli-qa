const get = (id) => document.getElementById(id);
const form = get('question-form');
const waiting = get('waiting');
const answer = get('answer');
const vehicle = get('vehicle');
const status = get('status');

document.querySelectorAll('[data-question]').forEach((button) => {
  button.addEventListener('click', () => {
    get('question').value = button.dataset.question;
    get('question').focus();
  });
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  get('submit').disabled = true;
  answer.pause();
  answer.hidden = true;
  get('details').hidden = true;
  get('video-search').hidden = true;
  get('video-link').removeAttribute('href');
  status.textContent = 'KLİP ARANIYOR';
  get('clip-title').textContent = 'Bekleme döngüsü';
  const submittedAt = performance.now();
  const waitPlayback = waiting.play().catch(() => {});
  const body = { question: get('question').value };
  if (!vehicle.hidden) {
    body.vehicle = Object.fromEntries(new FormData(form).entries());
  }
  try {
    const response = await fetch('/api/route', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(4000)
    });
    const data = await response.json();
    const remaining = 350 - (performance.now() - submittedAt);
    if (remaining > 0) await new Promise(resolve => setTimeout(resolve, remaining));
    if (!response.ok) throw new Error(data.error);
    waiting.pause();
    waiting.currentTime = 0;
    vehicle.hidden = !data.needs_vehicle && !body.vehicle;
    vehicle.querySelectorAll('input').forEach((input) => { input.disabled = vehicle.hidden; });
    status.textContent = data.needs_vehicle ? 'ARAÇ BİLGİSİ GEREKLİ' : 'SEÇİLEN KLİP';
    get('clip-title').textContent = data.needs_vehicle ? 'Aracını belirt' : data.clip.title;
    if (data.video_search_url) {
      status.textContent = 'YOUTUBE ARAMASI';
      get('clip-title').textContent = 'Video ara';
      get('video-link').href = data.video_search_url;
      get('video-search').hidden = false;
      get('reason').textContent = data.decision.reason;
      get('details').hidden = false;
      get('transcript-section').hidden = true;
      get('latency').textContent = 'YÖNLENDİRME · ' + data.latency_ms + ' ms';
      return;
    }
    get('transcript-section').hidden = false;
    get('reason').textContent = data.decision.reason;
    get('transcript').textContent = data.clip.transcript;
    get('latency').textContent = 'YÖNLENDİRME · ' + data.latency_ms + ' ms';
    get('details').hidden = false;
    answer.src = data.clip.media;
    answer.hidden = false;
    answer.play().catch(() => {
      status.textContent += ' · OYNAT DÜĞMESİNE BAS';
    });
    if (data.needs_vehicle) vehicle.querySelector('input').focus();
  } catch (error) {
    status.textContent = 'BAĞLANTI HATASI';
    get('clip-title').textContent = 'Tekrar dener misin?';
    get('reason').textContent = error.message;
    get('details').hidden = false;
    get('transcript').textContent = '';
    get('latency').textContent = '';
  } finally {
    waiting.pause();
    waiting.currentTime = 0;
    await waitPlayback;
    get('submit').disabled = false;
  }
});
