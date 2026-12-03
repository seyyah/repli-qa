// SketchMate arayüzü. İki ayrı bölüm, iki ayrı oynatıcı:
//   Öğren  : soru → router (src/router.js) → tek klip. Rastgelelik yok.
//   Keşfet : şu anki konu + Yakın/Orta/Uzak → src/explore.js → seviyeye uyan rastgele klip + mini görev.
import {prepareCatalog, route} from './src/router.js';
import {createRemoteSelector} from './src/remote.js';
import {explore, LEVELS, targetAreas} from './src/explore.js';

const EXAMPLES = [
  'Göz çiziyorum ama gerçekçi görünmüyor.',
  'At kafası çizmeye nereden başlamalıyım?',
  'Bir küpün gölgelendirmesini nasıl yaparım?',
  'Perspektif konusunda zorlanıyorum.',
  'El çizerken parmakların oranlarını nasıl ayarlamalıyım?',
];
const MIN_WAIT_MS = 1200;   // bekleme animasyonu en az bu kadar görünür
const LEVEL_ORDER = ['yakin', 'orta', 'uzak'];
const DIAL_ANGLE = {yakin: -50, orta: 0, uzak: 50};
const LANG = {tr: 'TR · Türkçe', en: 'EN · İngilizce'};
const LEGACY_KEYS = ['sketchmate.llmKey', 'sketchmate.llmModel']; // eski sürüm anahtarı tarayıcıda saklıyordu
// Teknik ayrıntılar (router kararı, LLM durumu) yalnızca adres ?debug ile açıldığında gösterilir.
const DEBUG = new URLSearchParams(location.search).has('debug');

// Router'ın teknik gerekçesi kullanıcıya gösterilmez; yerine sade bir açıklama seçilir.
function friendlyMiss(reason = '') {
  if (reason.startsWith('Kapsam dışı')) return 'SketchMate karakalem çizime odaklanıyor; bu konuda bir dersim yok. Kalemle çizimle ilgili takıldığın bir yeri sorabilirsin.';
  if (reason.startsWith('Geçersiz girdi')) return 'Takıldığın yeri birkaç kelimeyle yazar mısın? Örneğin: "Kulak nasıl çizilir?"';
  if (reason.startsWith('Güvenlik')) return 'Bu isteği anlayamadım. Çizimde takıldığın yeri yazmayı dener misin?';
  return 'Arşivimde bu konuya uygun bir ders henüz yok. Sorunu farklı kelimelerle yazabilir ya da aşağıdaki konulardan birini seçebilirsin.';
}

const $ = id => document.getElementById(id);
const el = (tag, className, text) => Object.assign(document.createElement(tag), className ? {className} : {}, text !== undefined ? {textContent: text} : {});
const clock = s => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));

let catalog;
let busy = false;
let llm = null;
const cache = new Map();
const learn = {clipId: null};                                     // Öğren'de en son açılan klip
const discover = {home: null, level: 'orta', clipId: null, history: []}; // Keşfet durumu

const alanAd = id => catalog.kadran.find(k => k.id === id)?.ad ?? 'Fallback';
const alanNo = id => String(catalog.kadran.findIndex(k => k.id === id) + 1).padStart(2, '0');

function flashStatic(id) {
  const s = $(id);
  s.classList.remove('on');
  void s.offsetWidth; // animasyonu yeniden başlat
  s.classList.add('on');
}

function embedUrl(clip, autoplay = 1) {
  const params = new URLSearchParams({start: clip.start, autoplay, rel: 0, playsinline: 1, modestbranding: 1});
  if (clip.end) params.set('end', clip.end);
  return `https://www.youtube-nocookie.com/embed/${clip.youtube_id}?${params}`;
}

function videoMeta(clip) {
  const meta = [[clip.kanal], [LANG[clip.dil] ?? clip.dil, 'lang']];
  meta.push([clip.zaman_kaynagi === 'uretici_bolumu' ? `▶ ${clock(clip.start)}–${clock(clip.end)} · üretici bölümü` : `Tüm video · ${clock(clip.sure)}`]);
  // Yalnızca bir insan izleyip kontrol ettiyse "doğrulandı" denir; aksi her zaman açıkça belirtilir.
  meta.push(clip.izlenerek_dogrulandi === true ? ['✓ İzlenerek doğrulandı', 'verified'] : ['İzlenerek doğrulanmadı', 'unverified']);
  return meta;
}
const metaItems = list => list.map(([text, cls]) => el('li', cls, text));

/* ---------- Sekmeler ---------- */

function showView(view, {focus = false} = {}) {
  for (const tab of document.querySelectorAll('.tab')) {
    const on = tab.dataset.view === view;
    tab.setAttribute('aria-selected', String(on));
    tab.tabIndex = on ? 0 : -1;
    if (on && focus) tab.focus();
    $(tab.getAttribute('aria-controls')).hidden = !on;
  }
  document.body.dataset.view = view;
  // Gizlenen bölümdeki video durdurulur (iki video aynı anda çalmaz); geri dönülünce kaldığı klip yeniden yüklenir.
  pausePlayer(view === 'ogren' ? 'explore-player' : 'player');
  resumePlayer(view === 'ogren' ? 'player' : 'explore-player');
  if (view === 'kesfet') renderExploreSetup();
  if (location.hash !== '#' + view) history.replaceState(null, '', '#' + view);
}

function pausePlayer(id) {
  const p = $(id);
  if (p.src) { p.dataset.src = p.src; p.removeAttribute('src'); }
}
function resumePlayer(id) {
  const p = $(id);
  if (!p.hidden && p.dataset.src && !p.src) p.src = p.dataset.src.replace('autoplay=1', 'autoplay=0');
}

function setupTabs() {
  const tabs = [...document.querySelectorAll('.tab')];
  for (const tab of tabs) {
    tab.addEventListener('click', () => showView(tab.dataset.view));
    tab.addEventListener('keydown', e => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const next = tabs[(tabs.indexOf(tab) + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
      showView(next.dataset.view, {focus: true});
    });
  }
  window.addEventListener('hashchange', () => showView(location.hash === '#kesfet' ? 'kesfet' : 'ogren'));
  showView(location.hash === '#kesfet' ? 'kesfet' : 'ogren');
}

/* ---------- Öğren ---------- */

function setScreen(state) {
  for (const id of ['screen-idle', 'screen-wait', 'screen-nosignal']) $(id).hidden = id !== state;
  const player = $('player');
  if (state) { player.hidden = true; player.removeAttribute('src'); delete player.dataset.src; }
  $('learn-led').classList.toggle('on', !state);
}

function renderChannel(clip) {
  const real = clip && clip.alan !== 'fallback';
  $('ch-num').textContent = real ? alanNo(clip.alan) : '--';
  $('ch-name').textContent = real ? alanAd(clip.alan) : 'Konu seçilmedi';
  for (const chip of $('topics').children) chip.setAttribute('aria-current', String(real && chip.dataset.alan === clip.alan));
}

function clipButton(clip) {
  const b = el('button', 'chip', clip.title);
  b.type = 'button';
  b.addEventListener('click', () => playLearn(clip, {kaynak: 'kullanici_secimi', clip_id: clip.clip_id, category: clip.alan}));
  return b;
}

function renderInfo(clip, decision) {
  $('info').hidden = false;
  $('info-category').textContent = alanAd(clip.alan) + (clip.alt_konu ? ' · ' + clip.alt_konu : '');
  $('info-title').textContent = clip.title;

  $('info-meta').replaceChildren(...metaItems(videoMeta(clip)));
  $('info-verify').textContent = clip.zaman_kaynagi === 'uretici_bolumu' ? `Videonun yalnızca ilgili bölümü oynar: ${clip.bolum}.` : '';
  $('info-summary').textContent = clip.ozet;
  $('info-summary-title').hidden = false;

  const alts = (decision.alternatives ?? []).map(id => catalog.clips.find(c => c.clip_id === id)).filter(Boolean);
  $('info-alternatives').hidden = !alts.length;
  $('alt-list').replaceChildren(...alts.map(clipButton));

  const next = catalog.clips.find(c => c.clip_id === clip.next_clip);
  $('info-next').hidden = !next;
  if (next) {
    $('next-btn').textContent = `${next.title} →`;
    $('next-btn').onclick = () => playLearn(next, {kaynak: 'sonraki_adim', clip_id: next.clip_id, category: next.alan});
  }

  $('yt-link').hidden = false;
  $('yt-link').href = `https://www.youtube.com/watch?v=${clip.youtube_id}&t=${clip.start}s`;
  showDecision(decision);
}

// Ders bulunamadığında: teknik gerekçe yerine sade bir mesaj ve konu önerileri.
function renderMiss(decision) {
  const text = friendlyMiss(decision.reason);
  $('nosignal-text').textContent = text;
  $('info').hidden = false;
  $('info-category').textContent = 'Ders bulunamadı';
  $('info-title').textContent = 'Bu konuda bir ders bulamadım';
  $('info-meta').replaceChildren();
  $('info-verify').textContent = '';
  $('info-summary-title').hidden = true;
  $('info-summary').textContent = text;
  $('info-alternatives').hidden = true;
  $('info-next').hidden = true;
  $('yt-link').hidden = true;
  showDecision(decision);
}

function showDecision(decision) {
  $('decision-json').textContent = JSON.stringify(decision, null, 2);
  if (DEBUG) console.info('[SketchMate] karar', decision);
}

function playLearn(clip, decision) {
  flashStatic('learn-static');
  setScreen(null);
  const player = $('player');
  player.src = embedUrl(clip);
  player.title = `Eğitim videosu: ${clip.title} (${clip.kanal})`;
  player.hidden = false;
  learn.clipId = clip.clip_id;
  renderChannel(clip);
  renderInfo(clip, decision);
}

async function ask(query) {
  if (busy) return;
  busy = true;
  $('ask-btn').disabled = true;
  setScreen('screen-wait');
  try {
    const [decision] = await Promise.all([route(query, catalog, {llm, cache}), delay(MIN_WAIT_MS)]);
    if (decision.fallback) {
      flashStatic('learn-static');
      setScreen('screen-nosignal');
      renderChannel(null);
      renderMiss(decision);
    } else {
      playLearn(catalog.clips.find(c => c.clip_id === decision.clip_id), decision);
    }
  } finally {
    busy = false;
    $('ask-btn').disabled = false;
  }
}

/* ---------- Keşfet ---------- */

function setHome(alan) {
  discover.home = alan;
  renderExploreSetup();
}

function setLevel(level) {
  discover.level = level;
  renderExploreSetup();
}

// Konu ve seviye seçimlerini, her seviyenin gerçekten hangi alanlara gideceğiyle birlikte çizer.
function renderExploreSetup() {
  if (!catalog) return;
  // Kullanıcı konu seçmediyse Öğren'de en son izlediği konu varsayılan olur.
  const learned = catalog.clips.find(c => c.clip_id === learn.clipId)?.alan;
  if (!discover.home && learned) discover.home = learned;
  $('home-note').textContent = !discover.home
    ? 'Bir konu seç; mesafe bu konuya göre ölçülür.'
    : learned === discover.home ? 'Öğren\'de en son izlediğin konu seçili; istersen değiştir.' : '';

  for (const chip of $('home-list').children) chip.setAttribute('aria-checked', String(chip.dataset.alan === discover.home));
  for (const card of $('level-list').children) {
    const level = card.dataset.level;
    card.setAttribute('aria-checked', String(level === discover.level));
    card.querySelector('.level-targets').textContent = discover.home
      ? '→ ' + targetAreas(catalog.kadran, discover.home, level).map(k => k.ad).join(' · ')
      : '→ önce konunu seç';
  }
  for (const label of document.querySelectorAll('.dial-label')) label.classList.toggle('on', label.dataset.level === discover.level);
  $('dial-pointer').style.transform = `rotate(${DIAL_ANGLE[discover.level]}deg)`;
  $('explore-btn').disabled = !discover.home;
}

function doExplore() {
  if (!catalog || !discover.home) return;
  const btn = $('explore-btn');
  btn.classList.add('pressed');
  setTimeout(() => btn.classList.remove('pressed'), 140);

  const {clip, distance, task, relaxed} = explore(catalog, discover.home, discover.level, {exclude: discover.clipId, history: discover.history});
  discover.history.push(clip.clip_id);
  discover.clipId = clip.clip_id;

  flashStatic('explore-static');
  $('explore-idle').hidden = true;
  const player = $('explore-player');
  player.src = embedUrl(clip);
  player.title = `Keşif videosu: ${clip.title} (${clip.kanal})`;
  player.hidden = false;

  $('ex-num').textContent = String(distance);
  $('ex-name').textContent = `${LEVELS[discover.level].ad} · ${alanAd(clip.alan)}`;

  $('explore-info').hidden = false;
  const steps = distance === 0 ? 'aynı konu' : `kadranda ${distance} adım`;
  $('ex-route').textContent = `${alanAd(discover.home)} → ${alanAd(clip.alan)} · ${steps}`;
  $('ex-title').textContent = clip.title;
  const meta = videoMeta(clip);
  if (relaxed) meta.push(['Bu mesafedeki dersleri yakın zamanda gördün; biri tekrar geldi']);
  $('ex-meta').replaceChildren(...metaItems(meta));
  $('ex-summary').textContent = clip.ozet;
  $('ex-task').hidden = !task;
  if (task) $('ex-task-text').textContent = task.metin;
  $('ex-yt-link').href = `https://www.youtube.com/watch?v=${clip.youtube_id}&t=${clip.start}s`;
}

function setupExplore() {
  $('home-list').replaceChildren(...catalog.kadran.map(k => {
    const b = el('button', 'chip', k.ad);
    b.type = 'button';
    b.setAttribute('role', 'radio');
    b.dataset.alan = k.id;
    b.addEventListener('click', () => setHome(k.id));
    return b;
  }));
  $('level-list').replaceChildren(...LEVEL_ORDER.map((level, i) => {
    const b = el('button', 'level');
    b.type = 'button';
    b.setAttribute('role', 'radio');
    b.dataset.level = level;
    b.append(
      el('span', 'level-scale', '●'.repeat(i + 1) + '○'.repeat(2 - i)),
      el('span', 'level-name', LEVELS[level].ad),
      el('span', 'level-desc', LEVELS[level].ozet),
      el('span', 'level-targets'),
    );
    b.addEventListener('click', () => setLevel(level));
    return b;
  }));
  $('dial-btn').addEventListener('click', () => setLevel(LEVEL_ORDER[(LEVEL_ORDER.indexOf(discover.level) + 1) % LEVEL_ORDER.length]));
  $('explore-btn').addEventListener('click', doExplore);
}

/* ---------- LLM (kullanıcıya görünmez; durum yalnızca geliştirici panelinde) ---------- */

const LLM_STATUS = {
  enabled: 'açık: belirsiz sorularda sunucudaki ücretsiz modele danışılır',
  disabled: 'kapalı: sunucuda API anahtarı tanımlı değil',
  missing: 'kapalı: /api/select bu sunucuda yok (yalnızca statik sunucu)',
  cooldown: 'beklemede: OpenRouter 429 (kota/sağlayıcı sınırı); Retry-After süresince kurallar kullanılır',
  error: 'beklemede: son çağrı hata verdi ya da zaman aşımına uğradı; kurallar kullanılır',
};

function setupLlm() {
  for (const k of LEGACY_KEYS) { try { localStorage.removeItem(k); } catch { /* gizli sekme vb. */ } }
  const remote = createRemoteSelector({onStatus: ({state}) => {
    $('debug-llm').textContent = 'LLM ' + LLM_STATUS[state];
    if (DEBUG) console.info('[SketchMate] LLM', state);
  }});
  llm = remote.select;
  remote.probe();
}

/* ---------- Başlangıç ---------- */

async function init() {
  $('debug').hidden = !DEBUG;
  setupTabs();
  try {
    const res = await fetch('data/catalog.json');
    if (!res.ok) throw new Error(res.status);
    catalog = prepareCatalog(await res.json());
  } catch {
    setScreen('screen-nosignal');
    $('nosignal-title').textContent = 'Ders arşivi şu an açılamadı';
    $('nosignal-text').textContent = 'Sayfayı birazdan yenilemeyi dener misin?';
    return;
  }

  $('examples').replaceChildren(...EXAMPLES.map(q => {
    const b = el('button', 'chip', q);
    b.type = 'button';
    b.addEventListener('click', () => { $('q').value = q; ask(q); });
    return b;
  }));
  $('topics').replaceChildren(...catalog.kadran.map(k => {
    const b = el('button', 'chip', `${alanNo(k.id)} · ${k.ad}`);
    b.type = 'button';
    b.dataset.alan = k.id;
    b.addEventListener('click', () => {
      const clip = catalog.clips.find(c => c.alan === k.id);
      playLearn(clip, {kaynak: 'konu_secimi', clip_id: clip.clip_id, category: clip.alan});
    });
    return b;
  }));
  $('ask-form').addEventListener('submit', e => { e.preventDefault(); ask($('q').value); });

  setupExplore();
  renderChannel(null);
  renderExploreSetup();
  setupLlm();
}

init();
