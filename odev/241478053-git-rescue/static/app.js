'use strict';

const byId = id => document.getElementById(id);
const player = byId('player');
const form = byId('question-form');
const query = byId('query');
const submitButton = byId('submit');
const status = byId('request-status');
const mediaStatus = byId('media-status');
const format = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 3 });
const categories = {
  status: 'Durum', merge: 'Birleştirme', branch: 'Dal', reflog: 'Kurtarma',
  reset: 'Yerel geçmiş', revert: 'Geri alma', stash: 'Geçici saklama',
  remote: 'Uzak depo', commit: 'Commit', restore: 'Dosya', transfer: 'Aktarım', fallback: 'Güvenli yardım'
};
const sources = { deterministic: 'Yerel kural', llm: 'OpenRouter', fallback: 'Güvenli klip' };
let active;
let mediaVersion = 0;

const catalogReady = fetch('/api/catalog', { signal: AbortSignal.timeout(3500) })
  .then(response => {
    if (!response.ok) throw new Error('catalog');
    return response.json();
  })
  .then(items => new Map(items.map(clip => [clip.clip_id, clip])))
  .catch(() => null);

function updateInput() {
  byId('counter').textContent = query.value.length + ' / 500';
  submitButton.disabled = active?.text === query.value;
}

function playClip(clip, waiting) {
  const version = ++mediaVersion;
  player.pause();
  player.replaceChildren();
  player.loop = waiting && !matchMedia('(prefers-reduced-motion: reduce)').matches;
  player.muted = waiting;
  player.poster = clip.poster_path;
  player.src = clip.media_path;
  const captions = document.createElement('track');
  captions.kind = 'captions';
  captions.src = clip.captions_path;
  captions.srclang = 'tr';
  captions.label = 'Türkçe';
  player.append(captions);
  mediaStatus.hidden = true;
  player.hidden = false;
  byId('standby').hidden = true;
  byId('player-label').textContent = waiting ? 'KLİP ARANIYOR' : 'YANIT KLİBİ';
  player.play().catch(error => {
    if (version !== mediaVersion || error.name === 'AbortError') return;
    mediaStatus.textContent = error.name === 'NotAllowedError'
      ? 'Klibi başlatmak için oynatıcının oynat düğmesini kullanın.'
      : 'Klip başlatılamadı. Transkripti aşağıda okuyabilirsiniz.';
    mediaStatus.hidden = false;
  });
}

player.addEventListener('playing', () => { mediaStatus.hidden = true; });
player.addEventListener('error', () => {
  if (!player.error) return;
  mediaStatus.textContent = 'Medya okunamadı. Klip seçildiğinde transkripti aşağıda görebilirsiniz.';
  mediaStatus.hidden = false;
});

function showResult(clip, result, meta) {
  playClip(clip, false);
  byId('clip-title').textContent = clip.title;
  byId('reason').textContent = result.reason;
  byId('category').textContent = categories[result.category];
  byId('confidence').textContent = '%' + format.format(result.confidence * 100);
  byId('latency').textContent = format.format(meta.latency_ms) + ' ms';
  byId('source').textContent = sources[meta.source];
  byId('metrics').hidden = false;
  showTranscript(clip);
}

function showTranscript(clip) {
  byId('transcript').textContent = clip.transcript;
  byId('transcript-panel').hidden = false;
  byId('transcript-panel').open = true;
}

async function ask(event) {
  event.preventDefault();
  const text = query.value;
  if (active?.text === text) return;
  active?.controller.abort();
  const request = { text, controller: new AbortController() };
  active = request;
  updateInput();
  status.textContent = 'Klip aranıyor…';
  form.setAttribute('aria-busy', 'true');
  byId('clip-title').textContent = 'Klip seçiliyor';
  byId('reason').textContent = 'Sorunuz işleniyor.';
  byId('metrics').hidden = true;
  byId('transcript-panel').hidden = true;

  let catalog;
  let timer;
  try {
    catalog = await catalogReady;
    if (active !== request) return;
    if (!catalog) throw new Error('catalog');
    playClip(catalog.get('waiting-loop'), true);
    const visibleUntil = performance.now() + 400;
    timer = setTimeout(() => request.controller.abort(), 3500);
    const response = await fetch('/api/route', {
      method: 'POST', signal: request.controller.signal,
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query: text })
    });
    if (!response.ok) throw new Error('routing');
    const { result, meta } = await response.json();
    const clip = catalog.get(result.clip_id);
    if (!clip || clip.clip_id === 'waiting-loop') throw new Error('clip');
    await new Promise(resolve => setTimeout(resolve, Math.max(0, visibleUntil - performance.now())));
    if (active !== request) return;
    showResult(clip, result, meta);
    status.textContent = result.fallback ? 'Güvenli yardım klibi seçildi.' : 'Çözüm klibi hazır.';
  } catch {
    if (active !== request) return;
    const fallback = catalog?.get('git-fallback');
    byId('clip-title').textContent = fallback?.title ?? 'Bağlantı hatası';
    byId('reason').textContent = 'Sunucu yanıtı alınamadı. Tekrar deneyin.';
    if (fallback) {
      playClip(fallback, false);
      showTranscript(fallback);
    } else {
      player.pause();
      byId('standby').hidden = false;
      player.hidden = true;
      byId('player-label').textContent = 'BAĞLANTI HATASI';
    }
    status.textContent = 'İstek tamamlanamadı.';
  } finally {
    clearTimeout(timer);
    if (active === request) {
      active = undefined;
      form.removeAttribute('aria-busy');
      updateInput();
    }
  }
}

query.addEventListener('input', updateInput);
form.addEventListener('submit', ask);
document.querySelectorAll('.example').forEach(button => {
  button.addEventListener('click', () => {
    query.value = button.textContent.trim();
    updateInput();
    if (!submitButton.disabled) form.requestSubmit();
  });
});
