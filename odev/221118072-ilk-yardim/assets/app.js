// Arayüz: soru → bekleme döngüsü → /api/decide → seçilen klip tam aralığında oynar.
// Sunucuya ulaşılamazsa (ör. statik barındırma) aynı karar motoru tarayıcıda, LLM'siz çalışır.
import { decide } from '../src/decide.js';

const MIN_WAIT_MS = 900; // bekleme döngüsü en az bir "nabız" görünsün
const API_TIMEOUT_MS = 4000;
const LAYER_LABEL = { keyword: 'Katman: anahtar kelime', llm: 'Katman: LLM seçici', fallback: 'Katman: fallback' };
const $ = id => document.getElementById(id);

let catalog;
let byId;

const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

async function loadCatalog() {
  catalog = await (await fetch('catalog.json')).json();
  byId = new Map(catalog.clips.map(c => [c.clip_id, c]));
  $('count').textContent = catalog.clips.length;
  $('catalogList').innerHTML = '';
  for (const c of catalog.clips) {
    const li = document.createElement('li');
    li.innerHTML = `<code></code> <span></span> <small></small>`;
    li.querySelector('code').textContent = c.clip_id;
    li.querySelector('span').textContent = c.title;
    li.querySelector('small').textContent = `${c.channel} · ${fmt(c.start_s)}–${fmt(c.end_s)}`;
    $('catalogList').append(li);
  }
}

// Bekleme döngüsü: EKG çizgisi + WebAudio ile kısa monitör bipi (dosya yok, anında sentezlenir).
let audio;
let beepTimer;
function startWaiting() {
  $('idle').hidden = true;
  $('result').hidden = true;
  $('waiting').hidden = false;
  $('player').src = 'about:blank';
  const texts = ['Katalog taranıyor…', 'Anahtar kelimeler eşleniyor…', 'Klip seçiliyor…'];
  let i = 0;
  $('waitText').textContent = texts[0];
  try {
    audio ||= new AudioContext();
    const beep = () => {
      const osc = audio.createOscillator();
      const gain = audio.createGain();
      osc.frequency.value = 880;
      gain.gain.setValueAtTime(0.0001, audio.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.08, audio.currentTime + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, audio.currentTime + 0.12);
      osc.connect(gain).connect(audio.destination);
      osc.start();
      osc.stop(audio.currentTime + 0.13);
      $('waitText').textContent = texts[Math.min(++i, texts.length) - 1];
    };
    beep();
    beepTimer = setInterval(beep, 700);
  } catch { /* ses yoksa görsel döngü yeter */ }
}
function stopWaiting() {
  clearInterval(beepTimer);
  $('waiting').hidden = true;
}

async function askServer(query) {
  const response = await fetch('api/decide', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
    signal: AbortSignal.timeout(API_TIMEOUT_MS),
  });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return { result: await response.json(), offline: false };
}

async function ask(query) {
  startWaiting();
  const t0 = performance.now();
  let decision;
  try {
    decision = await askServer(query);
  } catch {
    decision = { result: await decide(query, { catalog }), offline: true };
  }
  const roundTrip = Math.round(performance.now() - t0);
  await new Promise(r => setTimeout(r, Math.max(0, MIN_WAIT_MS - roundTrip)));
  stopWaiting();
  show(decision.result, decision.offline, roundTrip);
}

function show(result, offline, roundTrip) {
  // Oynatılan şey her zaman katalog kaydıdır; sunucu katalog dışı kimlik dönse bile fallback oynar.
  const clip = byId.get(result.clip_id) || byId.get(catalog.fallback_clip_id);
  const params = new URLSearchParams({ start: clip.start_s, end: clip.end_s, autoplay: 1, rel: 0, modestbranding: 1 });
  $('player').src = `https://www.youtube.com/embed/${clip.video_id}?${params}`;
  $('title').textContent = clip.title;
  $('source').href = `${clip.source_url}&t=${clip.start_s}s`;
  $('source').textContent = `${clip.channel} — ${clip.video_title}`;
  $('range').textContent = `${fmt(clip.start_s)}–${fmt(clip.end_s)} (${clip.end_s - clip.start_s} sn)`;
  $('reason').textContent = result.reason || '—';
  const layer = $('layer');
  layer.textContent = LAYER_LABEL[result.layer] + (offline ? ' (çevrimdışı)' : '');
  layer.dataset.layer = result.layer;
  $('latency').textContent = `Karar: ${result.latency_ms} ms · uçtan uca: ${roundTrip} ms`;
  $('confidence').textContent = `Güven: ${Number(result.confidence).toFixed(2)}`;
  const u = result.usage || {};
  $('cost').textContent = u.prompt_tokens ? `${u.prompt_tokens + u.completion_tokens} token · $${u.cost_usd.toFixed(6)}` : 'LLM yok · $0';
  $('transcript').textContent = clip.transcript;
  $('json').textContent = JSON.stringify(result, null, 2);
  $('result').hidden = false;
}

$('ask').addEventListener('submit', event => {
  event.preventDefault();
  ask($('q').value);
});
$('chips').addEventListener('click', event => {
  const q = event.target.closest('button')?.dataset.q;
  if (!q) return;
  $('q').value = q;
  ask(q);
});

loadCatalog();
