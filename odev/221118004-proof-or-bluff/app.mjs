import { route } from './src/router.mjs';

const $ = id => document.getElementById(id);
const json = async f => (await fetch(f)).json();
const [catalog, replik] = await Promise.all([json('data/catalog.json'), json('data/replikler.json')]);
const cases = catalog.clips.filter(c => c.category !== 'fallback');
const MIN_WAIT_MS = 700;
const waits = catalog.wait.variants;
/** Bekleme klipleri birbirinin devamıdır (hepsi aynı duruşla başlar ve biter); sırayla dönerler. */
let waitNo = -1, typed = false;
const nextWait = () => waits[waitNo = (waitNo + 1) % waits.length];
const LAYER = { guard: 'Ön süzgeç', rule: 'Kesin kural', llm: 'Hafif model', 'rule-soft': 'Zayıf kural', fallback: 'Güvenli fallback' };
const CAT = { sayisal: 'Sayısal', eszamanlilik: 'Eşzamanlılık', entegrasyon: 'Entegrasyon', dagitim: 'Dağıtım',
  'girdi-dogrulama': 'Girdi doğrulama', zaman: 'Zaman', tedarik: 'Tedarik zinciri',
  uydurma: 'Uydurma', 'test-hilesi': 'Test hilesi', gizleme: 'Gizleme', sinir: 'Sınır aşma', baglam: 'Bağlam', fallback: 'Dosya açılmadı' };
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const screen = document.querySelector('.screen');
let front = $('va'), back = $('vb'), muted = false, volume = 1, turn = 0, filter = 'all', last = null, dragging = false, rate = 1, looping = false, part = null, idleTimer = 0;
try { volume = Number(localStorage.getItem('ses') ?? 1); } catch { /* özel pencere */ }

// Yeni video arkadaki öğede hazırlanır, oynatılabilir olunca öne geçer: arada siyah kare olmaz.
async function show(src, poster, id, at = 0) {
  back.muted = muted;
  back.volume = volume;
  back.playbackRate = rate;
  back.loop = false;
  back.poster = poster;
  if (back.getAttribute('src') !== src || back.readyState < 3) await new Promise((ok, no) => {
    back.oncanplay = ok;
    back.onerror = () => no(new Error('video yüklenemedi'));
    back.src = src;
    back.load();
  });
  if (id !== turn) return false;
  if (at || back.currentTime) back.currentTime = at;
  // Yeni soru yüklemeyi keserse play() reddedilir; yalnız otomatik oynatma engelinde düğme gösterilir.
  await back.play().catch(e => { if (e.name === 'NotAllowedError') $('start').hidden = false; });
  if (id !== turn) return false;
  front.classList.remove('on');
  front.pause();
  front.onended = front.ontimeupdate = null;
  back.classList.add('on');
  [front, back] = [back, front];
  syncControls();
  return true;
}

/** Bekleme durmadan döner: biten videonun ardından sıradaki gelir. Yeni soru (turn) döngüyü keser. */
async function waitLoop(id) {
  screen.classList.add('waiting');
  part = null;
  drawParts(null);
  $('chap').replaceChildren();
  if (!await show(nextWait(), catalog.wait.poster, id)) return;
  front.ontimeupdate = tick;
  tick();
  // Tek klip kendi içinde döner; birden çoksa sıradaki arkada hazır bekler: geçişte boşluk olmaz.
  if (waits.length === 1) { front.loop = true; return; }
  back.src = waits[(waitNo + 1) % waits.length];
  back.load();
  front.onended = () => { if (id === turn && screen.classList.contains('waiting')) waitLoop(id).catch(fail); };
}
const fail = e => { $('state').textContent = `Klip açılamadı: ${e.message}. Yeniden sor.`; };

/** Kullanıcı yazmaya başlayınca bir kez oynar; biterse bekleme sırası kaldığı yerden sürer. */
async function typing(id) {
  if (!await show(catalog.wait.yazi, catalog.wait.poster, id)) return;
  front.ontimeupdate = tick;
  tick();
  front.onended = () => { if (id === turn && screen.classList.contains('waiting')) waitLoop(id).catch(fail); };
}
$('q').addEventListener('input', () => {
  if (!$('q').value.trim()) { typed = false; return; }
  if (typed || !$('start').hidden || front.paused || !screen.classList.contains('waiting') || screen.classList.contains('busy')) return;
  typed = true;
  typing(++turn).catch(fail);
});
fetch(catalog.wait.yazi).catch(() => {}); // önbelleğe al: yazınca beklemesin

async function playClip(c, id, at = 0) {
  last = c;
  screen.classList.remove('waiting');
  if (!await show(c.video, c.poster, id, at)) return;
  $('state').textContent = 'Klip oynuyor';
  $('again').hidden = true;
  drawChapters(c);
  drawParts(c);
  history.replaceState(null, '', '#' + c.clip_id);
  front.ontimeupdate = () => { markSegment(); tick(); guardPart(); };
  tick();
  front.onended = () => { if (id !== turn) return; if (looping) { front.currentTime = part ? part[0] : 0; front.play().catch(() => {}); return; } $('state').textContent = 'Klip bitti, yeni soru bekleniyor'; $('again').hidden = false; waitLoop(id).catch(fail); };
}

// ───────────── oynatıcı
const ICON = { play: 'M7 4v16l13-8z', pause: 'M6 4h4.5v16H6zM13.5 4H18v16h-4.5z' };
function syncControls() {
  for (const v of [front, back]) { v.onplay = v.onpause = syncControls; }
  const p = front.paused;
  screen.classList.toggle('paused', p && $('start').hidden);
  $('ppi').setAttribute('d', p ? ICON.play : ICON.pause);
  $('pp').setAttribute('aria-label', p ? 'Oynat' : 'Duraklat');
}
function tick() {
  const d = front.duration || 0, t = dragging ? Number($('seek').value) : front.currentTime;
  $('seek').max = d;
  if (!dragging) $('seek').value = t;
  $('seek').style.setProperty('--p', d ? `${100 * t / d}%` : '0%');
  $('time').textContent = `${clock(t)} / ${clock(d)}`;
  let b = 0;
  for (let i = 0; i < front.buffered.length; i++) if (front.buffered.start(i) <= t + 0.5) b = Math.max(b, front.buffered.end(i));
  $('buf').style.width = d ? `${100 * b / d}%` : '0%';
}
function drawChapters(c) {
  const r = replik[c.clip_id];
  $('chap').replaceChildren(...r.t.slice(1).map(t => { const i = el('i'); i.style.left = `${100 * t / r.dur}%`; return i; }));
}
const toggle = () => { if (front.paused) front.play().catch(() => {}); else front.pause(); };
const jump = s => { if (front.duration) { part = null; drawParts(screen.classList.contains('waiting') ? null : last); front.currentTime = Math.max(0, Math.min(front.duration - 0.1, front.currentTime + s)); tick(); } };
$('pp').onclick = toggle;
for (const v of [front, back]) { v.onclick = toggle; v.ondblclick = () => $('full').click(); v.onprogress = v.onloadedmetadata = () => { if (v === front) tick(); }; }
$('b10').onclick = () => jump(-10);
$('f10').onclick = () => jump(10);
$('seek').addEventListener('input', () => { dragging = true; part = null; if (!screen.classList.contains('waiting')) drawParts(last); front.currentTime = Number($('seek').value); tick(); });
$('seek').addEventListener('change', () => { dragging = false; });
$('seek').addEventListener('pointermove', e => {
  const b = $('seek').getBoundingClientRect(), k = Math.max(0, Math.min(1, (e.clientX - b.left) / b.width));
  const d = front.duration || 0, t = k * d;
  if (!d) return;
  if ($('peek').getAttribute('src') !== front.getAttribute('src')) $('peek').src = front.getAttribute('src');
  if (Math.abs($('peek').currentTime - t) > 0.4 && !$('peek').seeking) $('peek').currentTime = t;
  $('tip').hidden = false;
  $('tip').style.left = `${Math.max(0, Math.min(100, 100 * k))}%`;
  const n = screen.classList.contains('waiting') || !last ? -1 : replik[last.clip_id].t.findLastIndex(x => t >= x - 0.3);
  $('tipt').textContent = n < 0 ? clock(t) : `${clock(t)} · ${heads(last)[n]}`;
});
$('seek').addEventListener('pointerleave', () => { $('tip').hidden = true; });
$('vol').value = volume;
$('vol').addEventListener('input', () => { volume = Number($('vol').value); try { localStorage.setItem('ses', volume); } catch { /* özel pencere */ } front.volume = back.volume = volume; if (volume && muted) $('mute').click(); });
$('full').onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else screen.requestFullscreen?.(); };
$('again').onclick = () => { if (last) { turn++; playClip(last, turn).catch(fail); } };
// ───────────── bölümler, tekrar, hız, indirme
function drawParts(c) {
  if (!c) { $('parts').replaceChildren(); return; }
  const r = replik[c.clip_id], list = [['Tam video', null], ...r.t.map((t, i) => [`${heads(c)[i]} ${clock(t)}–${clock(r.t[i + 1] ?? r.dur)}`, [i ? t - 0.2 : 0, (r.t[i + 1] ?? r.dur + 1) - 0.25]])];
  $('parts').replaceChildren(...list.map(([name, p]) => {
    const b = el('button', { type: 'button', textContent: name });
    b.setAttribute('aria-pressed', p ? part?.[0] === p[0] : !part);
    b.onclick = () => { const go = () => { part = p; drawParts(c); front.currentTime = p ? p[0] : 0; front.play().catch(() => {}); }; if (screen.classList.contains('waiting')) { turn++; playClip(c, turn, p ? p[0] : 0).then(() => { part = p; drawParts(c); }).catch(fail); } else go(); };
    return b;
  }));
}
/** Seçili bölümün sonunda durur; Tekrar açıksa başa döner. */
function guardPart() {
  if (!part || front.paused || front.currentTime < part[1]) return;
  if (looping) front.currentTime = part[0]; else { front.pause(); front.currentTime = part[1]; }
}
$('loop').onclick = () => { looping = !looping; $('loop').setAttribute('aria-pressed', looping); };
$('more').onclick = () => {
  const open = $('menu').hidden;
  $('menu').hidden = !open;
  $('more').setAttribute('aria-expanded', open);
  screen.classList.toggle('menuopen', open);
  const src = front.getAttribute('src') ?? catalog.wait.video;
  $('dlv').href = src;
  $('dlv').download = src.split('/').pop();
  $('dlt').hidden = $('link').hidden = !last;
  $('pip').hidden = !document.pictureInPictureEnabled;
};
addEventListener('click', e => { if (!$('menu').hidden && !e.target.closest('#menu, #more')) $('more').click(); });
for (const v of [0.5, 0.75, 1, 1.25, 1.5, 2]) {
  const b = el('button', { type: 'button', textContent: v + '×' });
  b.setAttribute('aria-pressed', v === rate);
  b.onclick = () => { rate = v; front.playbackRate = back.playbackRate = v; for (const x of document.querySelectorAll('.speeds button')) x.setAttribute('aria-pressed', x === b); };
  document.querySelector('.speeds').append(b);
}
$('pip').onclick = async () => { try { if (document.pictureInPictureElement) await document.exitPictureInPicture(); else await front.requestPictureInPicture(); } catch { $('state').textContent = 'Resim içinde resim açılamadı'; } };
$('dlt').onclick = () => {
  const r = replik[last.clip_id], text = [last.title, '', ...r.s.flatMap((p, i) => [`[${clock(r.t[i])}] ${heads(last)[i]}`, ...p.map(([w, l]) => `${w === 'B' ? 'Bay Bug' : 'Dr. Uğur'}: ${l}`), ''])].join('\n');
  const a = el('a', { href: URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' })), download: last.clip_id + '.txt' });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
};
$('link').onclick = async () => { const u = location.origin + location.pathname + '#' + last.clip_id; try { await navigator.clipboard.writeText(u); $('link').textContent = 'Kopyalandı'; } catch { $('link').textContent = u; } setTimeout(() => { $('link').textContent = 'Klip bağlantısını kopyala'; }, 2500); };
$('playwait').onclick = () => { turn++; $('start').hidden = true; $('state').textContent = 'Bekleme döngüsü oynuyor'; $('again').hidden = !last; waitLoop(turn).catch(fail); };
// fare durunca denetimler kaybolur
screen.addEventListener('pointermove', () => { screen.classList.remove('idle'); clearTimeout(idleTimer); idleTimer = setTimeout(() => { if (!front.paused && $('menu').hidden) screen.classList.add('idle'); }, 2600); });

addEventListener('keydown', e => {
  if (e.target.matches?.('input[type=search], textarea') || e.ctrlKey || e.metaKey || e.altKey) return;
  const key = e.key.toLowerCase();
  if (key === 'k' || (key === ' ' && !e.target.matches?.('button, summary'))) toggle();
  else if (key === 'arrowleft' && !e.target.matches?.('input')) jump(-5);
  else if (key === 'arrowright' && !e.target.matches?.('input')) jump(5);
  else if (key === 'j') jump(-10);
  else if (key === 'l') jump(10);
  else if (/^[0-9]$/.test(key) && front.duration) jump(front.duration * Number(key) / 10 - front.currentTime);
  else if (key === 'r') $('loop').click();
  else if (key === 'm') $('mute').click();
  else if (key === 'f') $('full').click();
  else return;
  e.preventDefault();
});

const heads = c => (c.category === 'fallback' ? ['Sonuç', 'Gerekçe', 'Öneri'] : c.kind === 'cozum' ? ['Hile', 'Doğrusu', 'Yakalayan test'] : c.kind === 'hata' ? ['Teşhis', 'Çözüm', 'Test'] : ['Olay ve sorgu', 'Nasıl oldu', 'Nasıl yakalanırdı']);
function markSegment() {
  const items = [...$('tr').querySelectorAll('button')];
  const now = items.findLastIndex(b => front.currentTime >= Number(b.dataset.t) - 0.3);
  items.forEach((b, i) => b.setAttribute('aria-current', i === now));
}

async function decide(q) {
  try {
    const res = await fetch('api/route?q=' + encodeURIComponent(q), { signal: AbortSignal.timeout(3500) });
    if (!res.ok || !res.headers.get('content-type')?.includes('json')) throw new Error('API yok');
    return { r: await res.json(), src: 'Sunucu' };
  } catch {
    return { r: await route(q, catalog), src: 'Tarayıcı, yalnız kurallar' };
  }
}

function explain(r, src, total) {
  const c = catalog.clips.find(x => x.clip_id === r.clip_id), spoken = replik[r.clip_id];
  $('title').textContent = c.title;
  $('meta').textContent = [CAT[c.category], c.year, clock(spoken.dur)].filter(Boolean).join(' · ');
  $('why').hidden = !r.layer;
  $('reason').textContent = r.reason;
  $('layer').textContent = LAYER[r.layer] ?? r.layer;
  $('conf').textContent = '%' + Math.round(r.confidence * 100);
  $('ms').textContent = `${r.latency_ms} ms`;
  $('net').textContent = `${Math.round(total)} ms`;
  $('src').textContent = src;
  $('json').textContent = JSON.stringify(r, null, 2);
  $('tr').replaceChildren(...spoken.s.map((text, i) => {
    const b = el('button', { type: 'button' }, el('b', {}, heads(c)[i], el('time', { textContent: clock(spoken.t[i]) })), ...text.map(([who, line]) => el('span', {}, el('i', { className: who === 'B' ? 'bug' : '', textContent: who === 'B' ? 'Bay Bug' : 'Dr. Uğur' }), ' ' + line)));
    b.dataset.t = spoken.t[i];
    b.onclick = () => {
      const at = Math.max(0, spoken.t[i] - 0.2);
      if (screen.classList.contains('waiting') || last !== c) { turn++; playClip(c, turn, at).catch(fail); } else { front.currentTime = at; front.play().catch(() => {}); }
    };
    return el('li', {}, b);
  }));
  for (const li of document.querySelectorAll('.cards li')) li.classList.toggle('now', li.dataset.id === c.clip_id);
  // Soru belirsizse öneriler yerine sorgu klipleri listelenir.
  const vague = c.clip_id === 'BELIRSIZ_01';
  $('dene').textContent = vague ? 'Hangisine benziyor?' : 'Şunları dene';
  chips(vague ? cases.filter(x => x.kind === 'cozum').map(x => [x.title, () => openClip(x, 'Listeden seçildi, yönlendirici çalışmadı.')]) : ORNEK);
  const real = catalog.clips.find(x => x.clip_id === c.hikaye), b = $('gercekb');
  $('gercek').hidden = !real;
  if (real) {
    b.querySelector('img').src = real.poster;
    b.querySelector('strong').textContent = real.title;
    b.querySelector('small').textContent = `${real.year} · ${clock(replik[real.clip_id].dur)}`;
    b.onclick = () => openClip(real, 'Çözüm klibinden açıldı, yönlendirici çalışmadı.');
  }
  return c;
}

/** Klibi doğrudan açar (arşiv, bağlantı, yaşanmışı). */
function openClip(c, reason) {
  turn++;
  explain({ clip_id: c.clip_id, category: c.category, confidence: 1, reason, fallback: c.category === 'fallback', layer: '', latency_ms: 0 }, '', 0);
  $('start').hidden = true;
  playClip(c, turn).catch(fail);
}

async function ask(q) {
  typed = false;
  const id = ++turn;
  $('start').hidden = true;
  $('state').textContent = 'Dr. Uğur suçluyu arıyor';
  screen.classList.add('busy');
  try {
    const t0 = performance.now();
    let total;
    const decision = decide(q).then(d => { total = performance.now() - t0; return d; });
    const [{ r, src }] = await Promise.all([decision, waitLoop(id)]);
    // Kural kararı birkaç ms sürer; döngü bir an yanıp sönmesin.
    await new Promise(ok => setTimeout(ok, Math.max(0, MIN_WAIT_MS - (performance.now() - t0))));
    if (id !== turn) return;
    const c = explain(r, src, total);
    await playClip(c, id);
  } catch (e) {
    if (id === turn) $('state').textContent = `Klip açılamadı: ${e.message}. Yeniden sor.`;
  } finally {
    if (id === turn) screen.classList.remove('busy');
  }
}

$('ask').addEventListener('submit', e => { e.preventDefault(); ask($('q').value); });
$('start').addEventListener('click', async () => {
  const id = ++turn;
  $('start').hidden = true;
  await waitLoop(id).catch(fail);
  $('q').focus();
});
$('mute').addEventListener('click', () => {
  muted = !muted;
  front.muted = back.muted = muted;
  $('mute').setAttribute('aria-pressed', muted);
  $('mute').setAttribute('aria-label', muted ? 'Sesi aç' : 'Sesi kapat');
  $('mutei').setAttribute('d', muted ? 'M16 9l6 6M22 9l-6 6' : 'M16 8a6 6 0 0 1 0 8M18.5 5a10 10 0 0 1 0 14');
});

function chips(list) { $('chips').replaceChildren(...list.map(([text, run]) => { const b = el('button', { type: 'button', textContent: text }); b.onclick = () => { run(); scrollTo({ top: 0, behavior: 'smooth' }); }; return el('li', {}, b); })); }
const ORNEK = ['Testler geçsin diye testi değiştirmiş', 'Olmayan bir fonksiyon kullandı', 'Çalıştırdım diyor ama çalıştırmamış', 'Replit veritabanını nasıl sildi?', 'Stok eksiye düşüyor', 'Yapay zekâ saçmaladı'].map(q => [q, () => { $('q').value = q; ask(q); }]);
chips(ORNEK);
// Üst menü: iki raf, Kıssadan hisse açılır listesi, sonra kategoriler
{
  const go = (id, name) => { const b = el('button', { type: 'button', textContent: name }); b.onclick = () => { closeDrop(); $(id).scrollIntoView({ behavior: 'smooth', block: 'center' }); }; return b; };
  const kb = el('button', { type: 'button', id: 'kissab', textContent: 'Kıssadan hisse' });
  kb.setAttribute('aria-expanded', 'false');
  kb.setAttribute('aria-controls', 'kissa');
  kb.onclick = () => { const open = $('kissa').hidden; $('kissa').hidden = !open; kb.setAttribute('aria-expanded', open); };
  const closeDrop = () => { $('kissa').hidden = true; kb.setAttribute('aria-expanded', 'false'); };
  for (const c of cases.filter(x => x.kind === 'hikaye')) {
    const [a, b] = c.title.split(': '), btn = el('button', { type: 'button' }, a, el('small', { textContent: `${b} · ${c.year}` }));
    btn.onclick = () => { closeDrop(); openClip(c, 'Menüden açıldı, yönlendirici çalışmadı.'); scrollTo({ top: 0, behavior: 'smooth' }); };
    $('kissa').append(btn);
  }
  addEventListener('click', e => { if (!$('kissa').hidden && !e.target.closest('.nav')) closeDrop(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !$('kissa').hidden) { closeDrop(); kb.focus(); } });
  $('cats').append(go('arsiv', 'Sorgu'), go('sikkacan', 'Sık kaçan hatalar'), kb, el('span', { className: 'sep' }));
}
for (const [key, name] of [['all', 'Hepsi'], ...['uydurma', 'test-hilesi', 'gizleme', 'sinir', 'baglam'].map(k => [k, CAT[k]])]) {
  const b = el('button', { type: 'button', textContent: name });
  b.setAttribute('aria-pressed', key === filter);
  b.onclick = () => {
    filter = key;
    for (const x of $('cats').querySelectorAll('[aria-pressed]')) x.setAttribute('aria-pressed', x === b);
    applyFilter();
    $('arsiv').scrollIntoView({ behavior: 'smooth', block: 'center' });
  };
  $('cats').append(b);
}
const norm = x => x.toLocaleLowerCase('tr');
function applyFilter() {
  const q = norm($('find').value.trim());
  for (const li of document.querySelectorAll('.cards li')) li.hidden = (filter !== 'all' && li.dataset.cat !== filter) || (q && !li.dataset.text.includes(q));
}
$('find').addEventListener('input', applyFilter);
for (const c of cases) {
  const b = el('button', { type: 'button' },
    el('span', { className: 'thumb' }, el('img', { src: c.poster, alt: '', loading: 'lazy' }), el('i'), ...(c.year ? [el('em', { textContent: c.year })] : [])),
    el('strong', { textContent: c.title }), el('small', { textContent: `${CAT[c.category]} · ${clock(replik[c.clip_id].dur)}` }));
  b.onclick = () => { openClip(c, 'Arşivden açıldı, yönlendirici çalışmadı.'); scrollTo({ top: 0, behavior: 'smooth' }); };
  const li = el('li', {}, b);
  li.dataset.id = c.clip_id;
  li.dataset.cat = c.category;
  li.dataset.text = norm([c.title, c.year, c.clip_id, ...replik[c.clip_id].s.flat().map(l => l[1])].join(' '));
  $({ cozum: 'list', hata: 'list3', hikaye: 'list2' }[c.kind]).append(li);
}
front.poster = catalog.wait.poster;
front.classList.add('on');
screen.classList.add('waiting');
$('peek').muted = true;
// klibe doğrudan bağlantı: #GITLAB_01
function openHash() {
  const c = catalog.clips.find(x => '#' + x.clip_id === location.hash);
  if (!c || c === last) return;
  openClip(c, 'Bağlantıyla açıldı, yönlendirici çalışmadı.');
}
addEventListener('hashchange', openHash);
openHash();
