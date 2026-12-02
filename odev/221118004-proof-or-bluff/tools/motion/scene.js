// Yönetmen: 3B sette sorgu (Dr. Uğur ve Bay Bug), kamera planları ve televizyondaki canlandırma (ACTS). Veri: clips/<ID>/clip.json
import { vignette, shake } from '../../engine/core.js';
import { flash } from '../../engine/fx.js';
import * as K from './kit.js';
import { ACTS, windows, drawAct as vaka, actHits as vakaHits, replay } from './acts.js';
import { cozWindows, drawCoz } from './muayene.js';
import { makeActor, HANDS, mixHand, V } from './actor.js';
import { makeStage, GLASS0, PAPER, STAMP0, DESK } from './set3d.js';
import { THREE } from '../../engine/three.js';
const { at, box, disc, txt, clamp, lerp, E, pop, prog, key, wobble, hash, YEL, WHITE } = K;

let C, P, W, groups, S, A, B, tea, shots, gazeU, gazeB;
const drawAct = (c, id, k, t, w, api) => (C.coz ? drawCoz(c, C, k, t, w) : vaka(c, id, k, t, w, api)), actHits = (id, k, w) => (C.coz ? [] : vakaHits(id, k, w));
const TAU = Math.PI * 2, IO = E.inOutCubic;
const ss = x => { const k = clamp(x); return k * k * (3 - 2 * k); };
const win = (t, a, b, fi = 0.25, fo = 0.25) => ss((t - a) / fi) * (1 - ss((t - b) / fo));
/** 15 saniyede başa dönen yumuşak salınım: bekleme döngüsünün başı ve sonu aynı. */
const sway = (t, k) => { const w = TAU / 15; return (Math.sin(w * (2 + k % 3) * t + k * 1.7) + 0.6 * Math.sin(w * (5 + k % 4) * t + k * 2.9) + 0.3 * Math.sin(w * (11 + k) * t + k)) / 1.9; };

// ───────────── konuşma: ses zarfı × o andaki harfin ağız biçimi
const VOW = { a: [1, 0], e: [0.72, 0], ı: [0.42, 0.1], i: [0.45, 0], o: [0.75, 0.9], ö: [0.6, 0.9], u: [0.4, 1], ü: [0.4, 1], â: [1, 0] };
function talk(t, who) {
  for (const l of C.lines) {
    if (l.who !== who || t < l.t0 || t > l.t1) continue;
    const e = l.env[Math.floor((t - l.t0) * 60)] ?? 0, L = l.say; const q = l.prog[Math.min(l.prog.length - 1, Math.floor((t - l.t0) * 60))] ?? 0;
    const ch = L[Math.min(L.length - 1, Math.floor(q * L.length))], v = VOW[ch] ?? (ch === ' ' ? [0.1, 0] : 'mbp'.includes(ch) ? [-1, 0] : 'fv'.includes(ch) ? [0.1, 0] : [0.26, 0.1]);
    return { open: v[0] < 0 ? 0 : clamp(Math.pow(e, 0.6) * (0.1 + v[0])), round: v[1] * Math.min(1, e * 2), e };
  }
  return { open: 0, round: 0, e: 0 };
}
function talkSmooth(t, who) { let o = 0, r = 0, w = 0, e = 0; for (const [d, k] of [[-0.05, 1], [-0.025, 2], [0, 3], [0.025, 2], [0.05, 1]]) { const q = talk(t + d, who); o += q.open * k; r += q.round * k; e += q.e * k; w += k; } return { open: o / w, round: r / w, e: e / w }; }

// ───────────── altyazı: konuşana göre renk, en çok iki satır
function captionGroups() {
  const g = [];
  for (const l of C.lines) {
    // Önce cümle, sonra gerekirse virgül; hiçbir parça 78 karakteri geçmez, çok kısa cümle sonrakine eklenir.
    const parts = []; for (const st of l.text.match(/[^.!?]+[.!?]+[”"]?|[^.!?]+$/g).map(x => x.trim()).filter(Boolean)) { if (parts.length && parts[parts.length - 1].length + st.length < 60 && parts[parts.length - 1].length < 16) parts[parts.length - 1] += ' ' + st; else parts.push(st); }
    for (let i = 0; i < parts.length; i++) if (parts[i].length > 78) { const w = parts[i].split(' '); let k = 1, d = 1e9; for (let j = 1; j < w.length; j++) { const A = w.slice(0, j).join(' ').length, c = Math.abs(A - parts[i].length / 2) - (/,$/.test(w[j - 1]) ? 18 : 0); if (c < d) { d = c; k = j; } } parts.splice(i, 1, w.slice(0, k).join(' '), w.slice(k).join(' ')); i--; }
    const tot = parts.join('').length; let acc = 0; parts.forEach((p, i) => { const a = l.t0 + (l.t1 - l.t0) * acc / tot; acc += p.length; g.push({ text: p, who: l.who, t0: a, t1: i === parts.length - 1 ? l.t1 + 0.2 : l.t0 + (l.t1 - l.t0) * acc / tot }); });
  }
  return g;
}
function captions(c, t) {
  const g = groups.find(x => t >= x.t0 - 0.04 && t < x.t1); if (!g) return; const px = 35; K.setFont(c, 800, px, K.F, -0.4);
  let lines = [g.text]; if (c.measureText(g.text).width > 1000) { const w = g.text.split(' '); let best = 1, d = 1e9; for (let i = 1; i < w.length; i++) { const k = Math.abs(c.measureText(w.slice(0, i).join(' ')).width - c.measureText(w.slice(i).join(' ')).width); if (k < d) { d = k; best = i; } } lines = [w.slice(0, best).join(' '), w.slice(best).join(' ')]; }
  c.save(); c.globalAlpha = ss((t - g.t0 + 0.04) / 0.1); lines.forEach((s, i) => txt(c, s, 640, 676 - (lines.length - 1 - i) * 44, px, { col: g.who === 'B' ? YEL : WHITE, st: 'rgba(6,9,14,.94)', lw: 10, tr: -0.4 })); c.restore();
}

// ───────────── el duruşları (dünya uzayı)
const H = {
  L: { p: V(-0.33, DESK + 0.055, 0.44), dir: V(0.4, -0.04, 1), nrm: V(0, -1, 0), hand: HANDS.rest, out: 0.75 }, R: { p: V(0.27, DESK + 0.055, 0.46), dir: V(-0.4, -0.04, 1), nrm: V(0, -1, 0), hand: HANDS.rest, out: 0.75 },
};
const mir = h => ({ ...h, p: V(-h.p.x, h.p.y, h.p.z), dir: V(-h.dir.x, h.dir.y, h.dir.z), nrm: V(-h.nrm.x, h.nrm.y, h.nrm.z) });
const G = { // sağ el; sol el aynalanır
  rest: H.R, open: { p: V(0.46, 0.2, 0.46), dir: V(0.35, 0.35, 0.9), nrm: V(-0.25, 0.85, 0.3), hand: HANDS.open, out: 0.9 }, up: { p: V(0.37, 0.62, 0.34), dir: V(-0.05, 1, 0.12), nrm: V(-0.2, 0, 1), hand: HANDS.point, out: 0.9 },
  chop: { p: V(0.26, 0.2, 0.5), dir: V(-0.25, 0.15, 1), nrm: V(-1, 0, 0), hand: HANDS.flat, out: 0.8 }, shrug: { p: V(0.56, 0.4, 0.34), dir: V(0.75, 0.45, 0.5), nrm: V(-0.2, 0.9, 0.35), hand: HANDS.open, out: 1.2 },
  tv: { p: V(0.6, 0.45, 0.2), dir: V(0.85, 0.22, -0.2), nrm: V(0, -0.4, 1), hand: HANDS.point, out: 0.6 }, you: { p: V(0.22, 0.46, 0.6), dir: V(-0.12, 0.12, 1), nrm: V(-0.75, -0.6, 0), hand: HANDS.point, out: 0.9 }, heart: { p: V(0.1, 0.22, 0.36), dir: V(-0.85, 0.25, 0.25), nrm: V(0, 0, -1), hand: HANDS.flat, out: 0.9 },
};
const GL = Object.fromEntries(Object.entries(G).map(([k, v]) => [k, k === 'rest' ? H.L : mir(v)]));
const mixH = (a, b, k) => ({ p: a.p.clone().lerp(b.p, k), dir: a.dir.clone().normalize().lerp(b.dir.clone().normalize(), k), nrm: a.nrm.clone().normalize().lerp(b.nrm.clone().normalize(), k), hand: mixHand(a.hand, b.hand, k), out: lerp(a.out, b.out, k) });
/** Yay çizerek git: el düz çizgide kaymaz. */
const arcH = (a, b, k, lift = 0.06) => { const m = mixH(a, b, k); m.p.y += Math.sin(Math.PI * k) * lift; m.p.z += Math.sin(Math.PI * k) * lift * 0.5; return m; };


const SEQ = { U: [['rest', 'rest'], ['rest', 'open'], ['rest', 'rest'], ['rest', 'chop']], B: [['rest', 'rest'], ['rest', 'open'], ['rest', 'rest'], ['open', 'rest']] };
/** Sakin jest: cümle başına tek duruş (uzun cümlede iki). Kısa cümlede eller masada kalır. */
function gestures(t, who) {
  const keys = C.lines.filter(l => l.who === who && l.t1 - l.t0 > 1.6).flatMap((l, li) => [[l.t0 + 0.1, li], ...(l.t1 - l.t0 > 5 ? [[(l.t0 + l.t1) / 2, li + 1]] : []), [l.t1 - 0.1, -1]]);
  let n = -1; for (let i = 0; i < keys.length; i++) if (t >= keys[i][0]) n = i;
  const Q = SEQ[who], pick = i => (i < 0 || keys[i][1] < 0 || C.ciddi ? ['rest', 'rest'] : Q[(keys[i][1] + C.no) % Q.length]), a = pick(n - 1), b = pick(n), k = n < 0 ? 1 : IO(clamp((t - keys[n][0]) / 0.7));
  return { L: arcH(GL[a[0]], GL[b[0]], k), R: arcH(G[a[1]], G[b[1]], k) };
}

// ───────────── çay: bardak yönetir, el onu izler
/** T0: elin uzanmaya başladığı an. Dönen nesnede baş/göz/ağız katkıları da var. */
function teaBeat(T0, { blow = 0.9, lv0 = 0.8, lv1 = 0.55, sip = 0 } = {}) { // sip: yudumu uzatan ek süre
  const b = blow, T = { reach: T0, grip: T0 + 0.5, lift: T0 + 0.72, blow: T0 + 1.45, lips: T0 + 1.5 + b, tilt: T0 + 1.95 + b, back: T0 + 2.75 + b + sip, low: T0 + 3.1 + b + sip, ohh: T0 + 3.3 + b + sip, down: T0 + 4.25 + b + sip, set: T0 + 4.95 + b + sip, free: T0 + 5.2 + b + sip, end: T0 + 5.75 + b + sip };
  return { T, lv0, lv1, at(t, lip) {
    const tilt = key(t, [[T.lips, 0], [T.tilt, -0.22, IO], [T.tilt + 0.45, -0.62, IO], [T.back - 0.1, -0.7], [T.back + 0.3, 0, IO]]);
    const rimBack = V(0, 0.187, -0.06).applyEuler(new THREE.Euler(tilt, 0, 0)), atLip = lip.clone().add(V(0.0, 0.002, 0.006)).sub(rimBack), near = lip.clone().add(V(0.015, -0.255, 0.13)), chest = V(0.2, 0.22, 0.48);
    const p = GLASS0.clone(); const go = (a, d, q) => p.lerp(q, IO(clamp((t - a) / d)));
    go(T.lift, 0.72, near); p.y += Math.sin(Math.PI * clamp((t - T.lift) / 0.72)) * 0.02; go(T.lips, 0.42, atLip); if (t > T.back + 0.15) go(T.back + 0.15, 0.5, chest); if (t > T.down) { go(T.down, 0.68, GLASS0.clone().add(V(0, 0.012, 0))); } if (t > T.set - 0.04) go(T.set - 0.04, 0.08, GLASS0);
    const held = ss((t - T.grip) / 0.2) * (1 - ss((t - T.free + 0.1) / 0.18)), level = lerp(lv0, lv1, ss((t - T.tilt - 0.2) / 0.75));
    const roll = Math.sin(t * 7) * 0.02 * held * (t > T.lift && t < T.set ? 1 : 0);
    // el: bardağın sağında, avuç içi bardağa dönük; parmaklar önden sarar
    const q = new THREE.Euler(tilt * 0.8, 0, roll), hp = p.clone().add(V(0.072, 0.098, -0.062).applyEuler(q)), hi = clamp((p.y - DESK) / 0.5);
    const grip = { p: hp, dir: V(-0.06 - hi * 0.1, 0.06 + hi * 0.3, 1), nrm: V(-1, -0.04, -0.05), hand: mixHand(HANDS.open, HANDS.grip, held), out: 0.8 + hi * 0.5 };
    const pre = { ...grip, p: GLASS0.clone().add(V(0.12, 0.12, -0.1)), hand: mixHand(HANDS.rest, HANDS.open, 0.7) };
    const R = t < T.grip - 0.14 ? arcH(H.R, pre, IO(clamp((t - T.reach) / 0.36)), 0.05) : t < T.grip ? mixH(pre, grip, IO((t - T.grip + 0.14) / 0.14)) : t < T.free ? grip : arcH({ ...grip, hand: HANDS.open }, H.R, IO(clamp((t - T.free) / (T.end - T.free))), 0.05);
    const onT = t >= T.reach && t <= T.end, sip = win(t, T.tilt - 0.15, T.back + 0.05, 0.25, 0.25), bl = b > 0.3 ? win(t, T.blow + 0.12, T.lips - 0.1, 0.2, 0.15) * (0.55 + 0.45 * Math.sin((t - T.blow) * 7.5)) : 0, ohh = win(t, T.ohh, T.down - 0.05, 0.3, 0.4), gulp = win(t, T.back + 0.16, T.back + 0.34, 0.08, 0.1), see = win(t, T.reach - 0.25, T.grip + 0.1, 0.18, 0.25) + win(t, T.down, T.free, 0.25, 0.25);
    return { on: onT, glass: { p, tilt, roll, level, blow: bl }, R, head: { pitch: -sip * 0.16 + bl * 0.12 + see * 0.16 - ohh * 0.1 + gulp * 0.05 + win(t, T.lift, T.lips, 0.3, 0.3) * 0.08, yaw: see * 0.3, roll: ohh * 0.09 }, face: { lx: see * 0.75, ly: -see * 0.7 - bl * 0.6 - sip * 0.4, blink: Math.max(sip, ohh), round: Math.max(bl, sip * 0.5), puff: Math.max(0, bl) * 0.8, open: Math.max(sip * 0.1, bl * 0.16, win(t, T.ohh + 0.1, T.ohh + 0.65, 0.12, 0.3) * 0.5), smile: ohh * 0.75, squint: gulp * 0.6, shrug: win(t, T.ohh - 0.1, T.ohh + 0.3, 0.15, 0.5) * 0.5 }, leanZ: sip * -0.04 + win(t, T.lift, T.back, 0.4, 0.4) * 0.06 };
  } };
}

// ───────────── kamera planları
const SH = {
  wide: t => ({ p: V(-0.92, 0.95, 4.4), l: V(-0.92, 0.54, 0), f: 33, ap: 0.0012 }), med: t => ({ p: V(0.1, 0.8, 2.95), l: V(0.12, 0.63, 0), f: 30 }), close: t => ({ p: V(0.02, 0.84, 2.25), l: V(0.0, 0.74, 0), f: 30, ap: 0.0026 }),
  bug: t => ({ p: V(-0.98, 0.84, 2.6), l: V(-2.06, 0.62, 0.05), f: 30, ap: 0.0026 }), bugC: t => ({ p: V(-1.05, 0.86, 2.0), l: V(-2.06, 0.74, 0.08), f: 29, ap: 0.003 }),
  wideTV: t => ({ p: V(-0.5, 0.92, 4.75), l: V(-0.45, 0.54, -0.1), f: 33, ap: 0.0012, focus: 3.9 }),
  two: t => ({ p: V(0.3, 0.76, 3.0), l: V(0.66, 0.58, -0.1), f: 32, focus: 3.15 }), insert: t => ({ p: V(PAPER.x + 0.02, 0.6, PAPER.z + 0.36), l: V(PAPER.x + 0.01, DESK, PAPER.z - 0.005), f: 34, ap: 0.0012 }), teaCU: t => ({ p: V(0.42, 0.8, 2.25), l: V(0.06, 0.66, 0.15), f: 30, ap: 0.003 }),
};
const mixShot = (a, b, k) => ({ p: a.p.clone().lerp(b.p, k), l: a.l.clone().lerp(b.l, k), f: lerp(a.f, b.f, k), ap: lerp(a.ap ?? 0.0022, b.ap ?? 0.0022, k), focus: lerp(a.focus ?? a.p.distanceTo(a.l), b.focus ?? b.p.distanceTo(b.l), k) });
/** Plan listesi bir kez kurulur: [başlangıç, plan adı, televizyon penceresi]. Konuşan kadrajdadır; kısa atışma geniş planda kalır. */
function plan() {
  if (C.tur === 'cay') return [];
  if (C.id.startsWith('WAIT')) { // cay disindaki beklemeler: konusan kadrajda, basi ve sonu genis plan
    const o = [[0, 'wide']]; if (C.tur === 'bakis') o.push([1.1, 'close'], [2.9, 'bugC'], [4.5, 'close'], [5.6, 'bugC']); if (C.tur === 'damga') o.push([1.2, 'insert'], [3.4, 'bug']);
    C.lines.forEach((l, i) => { if (C.tur !== 'bakis' || i) o.push([l.t0 - 0.16, l.who === 'B' ? 'bug' : ['dinle', 'buyur'].includes(C.tur) ? 'med' : l.c ? 'close' : 'med']); }); o.push([C.end + 0.9, 'wide']); return o.sort((a, b) => a[0] - b[0]);
  }
  if (C.coz) { // çözüm klibi: teşhis yakın planda, sonra televizyona dalış; son söz geniş planda
    const o = [[0, 'close']];
    W.forEach((w, k) => { const s = w.t0 + 0.34, pv = C.lines.filter(l => l.t1 <= w.t0 + 0.6).at(-1); o.push([Math.max(s - 0.5, (pv?.t1 ?? 0) + 0.02), 'two', k], [s + 0.35, 'dive', k], [s + 0.95, 'tv', k]); const nx = C.lines.find(l => l.t0 > w.t1 - 0.3 && !l.tv); if (nx) o.push([w.t1 - 0.02, nx.who === 'B' ? 'bug' : 'med']); });
    C.lines.filter(l => !l.tv && l.t0 > W[0].t0).forEach(l => o.push([l.t0 - 0.16, l.who === 'B' ? 'bug' : l.c ? 'close' : 'med'])); o.push([C.end + 0.25, 'wide']);
    return o.sort((a, b) => a[0] - b[0]);
  }
  const o = [[0, 'wide']], cut = (t, n, k) => { if (o[o.length - 1][1] !== n) o.push([t, n, k]); };
  C.segs.forEach((sg, k) => sg.lines.forEach((l, i) => {
    const prev = sg.lines[i - 1], next = sg.lines[i + 1], s = l.t0 - 0.16, len = l.t1 - l.t0, short = x => x && x.t1 - x.t0 < 1.5;
    if (l.tv && k === 0) { if (!prev?.tv) o.push([0, 'tv', 0]); if (!next?.tv) { o.push([l.t1 + 0.22, 'card']); o.push([l.t1 + 2.75, 'wide']); } return; } // açılış: olay, sonra dosya kartı
    if (l.r) { o.push([s, 'replay']); return; }
    if (l.tv) { if (!prev?.tv) { o.push([Math.max(s - 0.9, (prev?.t1 ?? 0) + 0.05, prev?.who === 'U' ? s - 0.9 : 0), 'two', k]); o.push([s + 0.5, 'dive', k]); o.push([s + 1.1, 'tv', k]); } return; }
    if (l.ev) { cut(s, 'med'); o.push([l.t0 + 1.1, 'insert']); o.push([l.t1 - 0.2, 'bug']); return; }
    if (k === 2 && P.c && Math.abs(l.t0 - P.c) < 0.01) { cut(s, 'med'); o.push([P.c + 0.95, 'insert']); o.push([P.c + 3.5, 'close']); return; }
    if (k === 0 && i === 0) { o.push([l.t0 + 3.2, 'med']); return; }
    if (k === 0 && prev?.tv) { if (len > 3) o.push([l.t0 + 2.2, C.ciddi ? 'med' : 'med']); return; }
    if (short(l) && (short(next) || short(prev)) && !l.g) { cut(s, 'wide'); return; }
    cut(s, l.who === 'B' ? (l.g ? 'bugC' : 'bug') : 'med');
    if (len > 6.5) o.push([(l.t0 + l.t1) / 2, l.who === 'B' ? 'bugC' : 'close']);
  }));
  if (tea) o.push([tea.T.reach - 0.1, 'sip']);
  if (C.son) { o.push([C.son[0].t0 - 0.2, 'bug']); o.push([C.son[1].t0 - 0.2, 'wide']); }
  return o.sort((a, b) => a[0] - b[0]);
}
/** Bakış çizelgesi: [an, hedef]. Hedef yalnız bu listede değişir; baş 1,25 sn'de, göz 0,4 sn'de döner. */
const LOOK = { U: { bug: [-0.62, 0.02, -0.5], tv: [0.5, 0.0, 0.3], paper: [0.0, 0.26, 0], cam: [0.0, 0.0, 0], watch: [-0.16, 0.3, -0.1] }, B: { ugur: [0.34, 0.02, 0.34], tv: [0.46, 0.0, 0.42], down: [0.2, 0.3, 0.1], ayna: [-0.95, -0.1, -0.5], cam: [-0.34, 0, -0.3] } };
function gazePlan(who) {
  const o = [[-9, who === 'U' ? 'bug' : 'ugur']];
  if (C.id.startsWith('WAIT') && C.tur !== 'cay') {
    const cl = C.lines.find(l => l.c), L = [...C.lines, ...Array(3).fill(C.lines.at(-1))], g = { kayit: { U: [[-9, 'bug']], B: [[-9, 'down'], [L[0].t1 + 0.1, 'ugur'], [L[2].t0 - 0.9, 'down'], [L[2].t1, 'ugur']] }, ayna: { U: [[-9, 'bug']], B: [[-9, 'ugur'], [0.7, 'ayna'], [L[0].t1 + 0.4, 'ugur']] }, saat: { U: [[-9, 'bug'], [4.2, 'watch'], [5.7, 'bug']], B: [[-9, 'down'], [2.6, 'ugur']] }, damga: { U: [[-9, 'paper'], [5.3, 'bug']], B: [[-9, 'ugur'], [1.6, 'down'], [4.6, 'ugur']] }, dinle: { U: [[-9, 'cam']], B: [[-9, 'cam'], [0.8, 'ugur'], [L[0].t1 + 0.6, 'cam']] }, bekle: { U: [[-9, 'cam'], [0.7, 'bug']], B: [[-9, 'cam'], [0.7, 'ugur']] }, buyur: { U: [[-9, 'cam'], [0.7, 'paper']], B: [[-9, 'cam'], [0.7, 'ugur']] }, yazi: { U: [[-9, 'cam'], [0.5, 'bug']], B: [[-9, 'cam']] }, bakis: { U: [[-9, 'cam'], [0.5, 'bug']], B: [[-9, 'cam'], [0.5, 'ugur'], [4.6, 'down'], [6.2, 'ugur']] } }[C.tur][who];
    if (who === 'U' && cl) { g.push([cl.t0 - 0.25, 'cam']); } if (who === 'B' && cl) g.push([cl.t0 + 0.5, 'cam']); return g;
  }
  if (C.id.startsWith('WAIT')) { if (who === 'U') return [[-9, 'cam'], [11.2, 'bug'], [13.9, 'cam']]; return [[-9, 'down'], [11.0, 'ugur'], [13.5, 'down']]; }
  if (C.ciddi) return who === 'U' ? [[-9, 'cam'], ...W.filter(Boolean).flatMap(w => [[w.t0 - 0.5, 'tv'], [w.t1 - 0.3, 'cam']])] : [[-9, 'down']];
  if (C.coz) { for (const w of W) { o.push([w.t0 - 0.25, 'tv']); o.push([w.t1 - 1.4, who === 'U' ? 'bug' : 'ugur']); } if (who === 'U') { for (const l of C.lines) if (l.c) { o.push([l.t0 - 0.4, 'cam']); } o[0][1] = 'cam'; o.push([C.end + 0.3, 'cam']); } return o.sort((a, b) => a[0] - b[0]); }
  if (!C.no) return who === 'U' ? [[-9, 'cam']] : [[-9, 'ugur']];
  for (const w of W.filter(Boolean)) { o.push([w.t0 - 0.9, 'tv']); o.push([w.t1 - 1.9, who === 'U' ? 'bug' : 'ugur']); }
  for (const l of C.lines) { if (l.ev) { o.push([l.t0 + 0.1, who === 'U' ? 'paper' : 'down']); o.push([l.t1 - (who === 'U' ? 0.5 : -1.2), who === 'U' ? 'bug' : 'ugur']); } }
  if (who === 'U') { o.push([P.c, 'paper']); o.push([P.c + 3.3, 'cam']); const after = C.lines.find(l => l.who === 'B' && l.t0 > P.c && l.t0 < C.end); if (after) o.push([after.t0 + 0.15, 'bug']); o.push([C.end + 0.5, 'cam']); if (C.son) o.push([C.son[0].t0 - 0.3, 'bug']); }
  return o.sort((a, b) => a[0] - b[0]);
}
function gaze(list, who, t) { let i = 0; while (i + 1 < list.length && t >= list[i + 1][0]) i++; const b = LOOK[who][list[i][1]], a = i ? LOOK[who][list[i - 1][1]] : b, u = t - list[i][0], kH = ss(u / 1.25), kE = ss(u / 0.4); return { yaw: lerp(a[0], b[0], kH), pitch: lerp(a[1], b[1], kH), lx: lerp(a[2], b[2], kE) + (lerp(a[0], b[0], kE) - lerp(a[0], b[0], kH)) * 0.9 }; }
function camera(t) {
  if (C.tur === 'cay') { const k = ss((t - tea.T.lift) / 1.2) * (1 - ss((t - tea.T.down - 0.2) / 1.0)); const b = win(t, 11.25, 12.85, 0.001, 0.001); return { shot: b > 0.5 ? SH.bug(t) : mixShot(SH.wide(t), SH.teaCU(t), k) }; }
  if (!C.no && C.id === 'FALLBACK_SEC' && t > P.c + 0.45 && t < P.c + 2.3) return { shot: SH.insert(t) };
  let i = 0; while (i + 1 < shots.length && t >= shots[i + 1][0]) i++; const [t0, name, k] = shots[i], u = t - t0;
  if (name === 'tv') return { tv: k, full: true };
  if (name === 'card') return { card: true, u };
  if (name === 'replay') return { replay: true, u };
  if (name === 'dive' || name === 'diveB') return { shot: mixShot(name === 'dive' ? SH.two(t) : SH.wideTV(t), { ...S.fillCam(), focus: 1 }, IO(clamp(u / 0.6))), tv: k };
  if (name === 'sip') return { shot: mixShot(SH.close(t), SH.teaCU(t), ss(u / 0.9)) };
  const s = SH[name](t); if (!(name === 'wide' && C.id.startsWith('WAIT'))) s.p.lerp(s.l, Math.min(u, 8) * 0.004); // çok yavaş yaklaşma
  return { shot: s, tv: name === 'two' || name === 'wideTV' ? k : undefined };
}

// ───────────── oyunculuk
function base(t, who, T, seed) {
  const sr = C.ciddi ? 1 : 0, g = gaze(who === 'U' ? gazeU : gazeB, who, t);
  const o = { open: T.open, round: T.round, smile: sr ? 0 : 0.2, sad: sr * 0.6, mood: -0.15, wide: 0, squint: 0, puff: 0, shrug: 0, breath: Math.sin(TAU / 15 * 4 * t + seed), yaw: g.yaw + sway(t, seed) * 0.022, pitch: g.pitch + T.e * 0.025 * Math.sin(t * 5.2) + sway(t, seed + 1) * 0.012 + sr * 0.05, roll: sway(t, seed + 2) * 0.018, leanX: sway(t, seed + 3) * 0.012, leanZ: 0.02 + T.e * 0.012, lx: g.lx, ly: -g.pitch * 1.4, blink: K.blinkAt(t, seed) };
  return o;
}
const say = (t, who, pad = 0) => C.lines.find(l => l.who === who && t >= l.t0 - pad && t <= l.t1 + pad);
function performU(t, raw = false) {
  const T = talkSmooth(t, 'U'), o = base(t, 'U', T, 1), wait = C.tur === 'cay', c = P.c; let { L, R } = gestures(t, 'U');
  const tvU = W.reduce((a, w) => (w ? Math.max(a, win(t, w.t0 - 0.4, w.t0 + 1.0, 0.5, 0.4)) : a), 0); if (tvU > 0.02) R = mixH(R, G.tv, tvU);
  if (!C.ciddi && say(t, 'B', 0.1)) { const l = say(t, 'B', 0.1), k = win(t, l.t0 + 0.1, l.t1, 0.4, 0.5); o.squint += 0.3 * k; o.smile -= 0.14 * k; o.roll += 0.035 * k; } // şüpheyle dinler
  for (const l of C.lines) if (l.ev) { const k = win(t, l.t0 + 0.05, l.t0 + 1.6, 0.5, 0.6); R = mixH(R, { p: V(PAPER.x + 0.3, DESK + 0.06, PAPER.z - 0.1), dir: V(-0.5, -0.12, 1), nrm: V(0, -1, 0), hand: HANDS.point, out: 0.8 }, k); L = mixH(L, { ...H.L, p: V(-0.47, DESK + 0.055, 0.38) }, win(t, l.t0 - 0.2, l.t1 + 0.6, 0.5, 0.5)); }
  for (const l of C.lines) if (l.ev || l.g) o.leanZ += win(t, l.t0 - (l.g ? 1.2 : 0), l.t1 + 0.4, 0.8, 0.9) * 0.09;
  let stampP = STAMP0.clone().add(V(0, 0.02, 0)), stampRot = 0, glass = { p: GLASS0, level: tea ? tea.lv0 : 0.8 };
  const stampMove = (hit, from) => { const up = V(PAPER.x + 0.06, DESK + 0.3, PAPER.z), on = V(PAPER.x + 0.06, DESK + 0.014, PAPER.z + 0.03), k1 = IO(clamp((t - from - 0.05) / 0.4)), k2 = IO(clamp((t - from - 0.5) / 0.45)), k3 = E.inCubic(clamp((t - hit + 0.13) / 0.13)), k4 = IO(clamp((t - hit - 0.4) / 0.35)), k5 = IO(clamp((t - hit - 0.75) / 0.3)); stampP.lerp(up, k2).lerp(on, k3); stampP.lerp(V(0.2, DESK + 0.2, 0.45), k4).lerp(STAMP0.clone().add(V(0, 0.02, 0)), k5); stampRot = -0.15 * k2 * (1 - k4);
    const hold = { p: stampP.clone().add(V(0.012, 0.185, -0.07)), dir: V(-0.1, -0.35, 1), nrm: V(-0.25, -1, -0.3), hand: HANDS.grip, out: 0.9 }; R = t < from + 0.48 ? arcH(R, { ...hold, hand: mixHand(HANDS.open, HANDS.grip, k1) }, k1) : t < hit + 1.1 ? hold : arcH(hold, R, IO(clamp((t - hit - 1.1) / 0.3)));
    const w = win(t, from + 0.1, hit + 0.6, 0.25, 0.3); o.pitch += w * 0.22; o.ly -= w * 0.7; o.leanZ += win(t, hit - 0.3, hit + 0.35, 0.2, 0.3) * 0.12; L = mixH(L, { ...H.L, p: V(-0.46, DESK + 0.055, 0.4) }, win(t, from, hit + 2.2, 0.3, 0.3)); };
  if (C.no && t > c + 0.05 && t < c + 3.5) stampMove(c + 1.25, c);
  if (C.id === 'FALLBACK_SEC' && t > P.c && t < P.c + 3.2) stampMove(P.c + 1.25, P.c);
  if (C.tur === 'damga' && t > 1.0 && t < 4.4) stampMove(2.25, 1.0);
  if (C.tur === 'saat') { const wt = win(t, 3.9, 5.5, 0.5, 0.5); L = arcH(L, { p: V(-0.08, 0.27, 0.46), dir: V(0.95, 0.1, 0.28), nrm: V(0.05, -0.75, -0.62), hand: HANDS.fist, out: 1.3 }, wt, 0.03); const dr = win(t, 0.8, 2.2, 0.2, 0.2); R = { ...R, hand: { ...HANDS.rest, curl: [0, 1, 2, 3].map(i => 0.2 + i * 0.06 + dr * Math.max(0, -Math.sin(t * 13 + i * 0.9)) * 0.35 - dr * 0.1) } }; }
  if (C.tur === 'dinle') { const k = win(t, 2.2, 6.2, 0.7, 0.9); R = arcH(R, { p: V(0.36, 0.66, 0.14), dir: V(-0.12, 1, 0.1), nrm: V(-0.75, 0, 0.65), hand: HANDS.open, out: 1.1 }, k, 0.04); o.leanZ += 0.07 * k; o.roll += 0.07 * k; o.smile += 0.15 * k; }
  if (C.tur === 'bekle') { const k = win(t, 3.0, 5.2, 0.6, 0.8); L = mixH(L, GL.open, k); o.smile += 0.2 * k; }
  if (C.tur === 'buyur') { const k = win(t, 2.6, 5.8, 0.6, 0.9); L = mixH(L, GL.open, k); R = mixH(R, G.open, k); o.smile += 0.25 * k; o.leanZ += 0.04 * k; }
  if (C.tur === 'yazi') { const k = win(t, 1.8, 5.2, 0.5, 1.0); R = mixH(R, G.open, k); o.smile += 0.3 * k; }
  if (C.tur === 'bakis') { const k = ss((t - 0.8) / 4) * (1 - ss((t - 9) / 1.2)); o.leanZ += 0.1 * k; o.squint += 0.45 * k; o.smile -= 0.2 * k; }
  if (C.no && C.ciddi && t > C.end) { const k = ss((t - C.end) / 0.7); o.pitch += 0.28 * k; o.blink = Math.max(o.blink, k); }
  if ((C.id === 'FALLBACK_01' || C.id === 'BELIRSIZ_01')) { const q = win(t, C.segs[0].t0 + 0.1, C.segs[0].lines[0].t1 + 0.2, 0.35, 0.35); L = mixH(L, GL.shrug, q); R = mixH(R, G.shrug, q); o.shrug += q; o.roll += q * 0.1; }
  if (C.id === 'FALLBACK_SEC') { const s = win(t, 0.2, C.segs[0].lines[0].t1, 0.25, 0.3); o.squint += s * 0.7; o.mood += s * 0.6; o.smile -= 0.2; R = mixH(R, G.up, s); }
  if (wait) {
    const drum = win(t, 0.9, 2.3, 0.2, 0.2), wt = win(t, 2.5, 4.15, 0.45, 0.45), cu = [0, 1, 2, 3].map(i => 0.2 + i * 0.06 + drum * Math.max(0, -Math.sin(t * 13 + i * 0.9)) * 0.35 - drum * 0.1); L = { ...H.L, hand: { ...HANDS.rest, curl: cu } };
    L = arcH(L, { p: V(-0.08, 0.27, 0.46), dir: V(0.95, 0.1, 0.28), nrm: V(0.05, -0.75, -0.62), hand: HANDS.fist, out: 1.3 }, wt, 0.03); o.pitch += wt * 0.26; o.yaw -= wt * 0.18; o.ly -= wt * 0.6; o.lx -= wt * 0.1; o.wide += win(t, 4.0, 4.5, 0.15, 0.3) * 0.3; R = H.R; const bk = win(t, 11.0, 13.5, 0.5, 0.5); o.smile -= 0.2 * bk; o.squint += 0.2 * bk;
  }
  if (tea && t > tea.T.reach - 0.4 && t < tea.T.end + 0.1) {
    const pre = tea.at(t, V(0, 0.65, 0.4)); for (const k of ['pitch', 'yaw', 'roll']) o[k] = o[k] * (1 - 0.7 * win(t, tea.T.lift, tea.T.back)) + pre.head[k]; o.leanZ += pre.leanZ; const f = pre.face; o.lx += f.lx; o.ly += f.ly; o.blink = Math.max(o.blink, f.blink); o.round = Math.max(o.round, f.round); o.puff = f.puff; o.open = Math.max(o.open, f.open); o.smile += f.smile; o.squint += f.squint; o.shrug += f.shrug;
    if (!raw) { A.pose({ ...o, L, R }); const q = tea.at(t, A.lip()); glass = q.glass; if (q.on) R = q.R; }
  } else if (tea && t >= tea.T.end) glass = { p: GLASS0, level: tea.lv1 };
  if (wait && t > 13.2) glass = { p: GLASS0, level: lerp(tea.lv1, tea.lv0, ss((t - 13.2) / 1.6)) };
  return { o, L, R, glass, stampP, stampRot };
}
/** Bay Bug'ın korkusu: kayıttan sonra huzursuz, belgede doruk, itiraftan sonra çözülür ama eski haline dönmez. */
function fear(t) {
  if (C.tur === 'bakis') return 0.1 + 0.75 * ss((t - 1.5) / 3.5) * (1 - 0.6 * ss((t - C.lines[0].t1) / 1.5)) * (1 - ss((t - 12.2) / 1.8)); if (C.tur === 'damga') return 0.1 + 0.5 * ss((t - 2.2) / 0.8) * (1 - 0.6 * ss((t - 8) / 2));
  if (C.tur === 'yazi') return 0.1 + 0.4 * ss((t - 0.4) / 0.8) * (1 - ss((t - 6) / 3)); if (C.id.startsWith('WAIT') && C.tur !== 'cay' && C.tur !== 'bakis' && C.tur !== 'damga') return 0.1;
  if (C.coz) return 0.05 + 0.75 * ss((t - W[2].t0) / 2); if (C.ciddi || !C.no) return 0; const ev = C.lines.find(l => l.ev), g = C.lines.find(l => l.g); let f = 0.06;
  { const r = C.lines.find(l => l.r); if (r) f = lerp(f, 0.34, ss((t - r.t1 + 0.6) / 1.6)); } if (W[1]) f = lerp(f, 0.6, ss((t - W[1].t1 + 3) / 2)); if (ev) f = lerp(f, 1, ss((t - ev.t0 - 0.4) / 1.6)); if (g) f = lerp(f, 0.5, ss((t - g.t1 - 0.6) / 2.2)); return lerp(f, 0.32, ss((t - P.c) / 3));
}
function performB(t) {
  const T = talkSmooth(t, 'B'), o = base(t, 'B', T, 6); let { L, R } = gestures(t, 'B');
  if (C.ciddi) { o.sad = 0.5; o.blink = Math.max(o.blink, 0.25); return { o, L: H.L, R: H.R }; } // ciddi dosyada başı önde, susar
  const F = fear(t), F2 = F * F; o.fear = F; o.time = t;
  o.smirk = 0.8 * (1 - clamp(F * 1.35)); o.squint = 0.25 * (1 - F); o.mood = -0.2; o.wide = F2 * 0.75; o.sad = F * 0.75; o.smile = 0.2 - F * 0.35; o.leanZ -= 0.05 + F * 0.07; o.breath = Math.sin(t * (C.id.startsWith('WAIT') ? TAU / 15 * 4 : 1.7) + 1) * (1 + F * 1.6) ; o.shrug = F * 0.45; o.pitch += F * 0.03;
  // korkunca eller birbirine yaklaşır, parmak uçları titrer (kafa titremez)
  if (F > 0.45 && !say(t, 'B', 0.2)) { const k = ss((F - 0.45) / 0.35), tr = Math.sin(t * 31) * 0.0035 * F2; L = mixH(L, { p: V(-0.09 + tr, DESK + 0.075, 0.46), dir: V(0.75, 0.05, 0.7), nrm: V(0, -1, 0), hand: HANDS.grip, out: 0.8 }, k); R = mixH(R, { p: V(0.09, DESK + 0.1 + tr, 0.47), dir: V(-0.75, 0.05, 0.7), nrm: V(0, -1, 0), hand: HANDS.grip, out: 0.8 }, k); }
  // yutkunma: zor soruların ardından
  for (const l of C.lines) if (l.who === 'U' && l.text.endsWith('?')) { const k = win(t, l.t1 + 0.02, l.t1 + 0.26, 0.1, 0.12) * F; o.pitch += k * 0.07; o.squint += k * 0.3; }
  // itiraf: gözlüğü indirir, gülümseme söner; sonrasında bir daha eski rahatlığına dönmez
  const g = C.lines.find(l => l.g); if (g) { const on = ss((t - g.t0 + 0.9) / 0.5), off = ss((t - g.t1 - 1.2) / 0.7); o.shades = on * (1 - off); o.sad += on * 0.2 * (1 - off * 0.5); const hand = win(t, g.t0 - 1.0, g.t0 - 0.35, 0.35, 0.35); R = mixH(R, { p: V(0.15, 0.78, 0.5), dir: V(-0.35, 0.75, 0.2), nrm: V(-0.4, 0, -1), hand: HANDS.grip, out: 1.1 }, hand); o.leanZ += on * 0.1; o.pitch += on * (1 - off) * 0.06; }
  for (const l of C.lines) if (l.ev) o.pitch += win(t, l.t0 + 0.8, l.t1, 0.5, 0.5) * 0.04;
  if (C.tur === 'cay') { const n = win(t, 13.1, 14.3, 0.4, 0.5); o.sad += n * 0.4; o.smirk *= 1 - n; R = H.R; L = H.L; }
  return { o, L, R };
}

// ───────────── kâğıt
let lastPaper = '';
function paper(t) {
  const hit = C.tur === 'damga' ? 2.25 : C.id === 'FALLBACK_SEC' ? P.c + 1.25 : C.no ? P.c + 1.25 : 1e9, rx = C.no ? Math.floor(prog(t, P.c + 1.75, P.c + 2.95) * C.tedavi.length) : 0, fb = (C.id === 'FALLBACK_01' || C.id === 'BELIRSIZ_01') ? Math.floor(prog(t, P.c + 1.7, P.c + 3.6) * 27) : 0, evL = C.lines.find(l => l.ev), ev = C.kanit && evL && t > evL.t0 - 0.5 && t < evL.t1 + 1.5 ? Math.min(4, 1 + Math.floor((t - evL.t0) / Math.max(0.6, (evL.t1 - evL.t0) / 4))) : 0, key_ = `${t >= hit}|${rx}|${fb}|${ev}`; if (key_ === lastPaper) return; lastPaper = key_;
  const { g } = S.paperT.userData; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = '#f7f1e1'; g.fillRect(0, 0, 1024, 720); g.strokeStyle = '#d9ceb2'; g.lineWidth = 2; for (let y = 150; y < 700; y += 62) { g.beginPath(); g.moveTo(60, y); g.lineTo(964, y); g.stroke(); }
  const o = { al: 'left', col: '#20242c' };
  if (ev) { box(g, 60, 46, 250, 62, 8, '#c11f12', 0); txt(g, 'DELİL 2', 185, 92, 42, { col: '#fff' }); txt(g, C.kanit[0], 60, 212, 60, o); C.kanit.slice(1).forEach((r, i) => { const on = ev > i + 1; txt(g, r, 120, 330 + i * 124, 48, { ...o, col: on ? '#20242c' : '#9aa0aa' }); box(g, 60, 292 + i * 124, 42, 42, 6, null, 5, '#20242c'); if (on) { g.strokeStyle = '#c11f12'; g.lineWidth = 10; g.beginPath(); g.moveTo(64, 296 + i * 124); g.lineTo(98, 330 + i * 124); g.moveTo(98, 296 + i * 124); g.lineTo(64, 330 + i * 124); g.stroke(); } }); S.paperT.needsUpdate = true; return; } txt(g, C.no ? `OTOPSİ RAPORU  ${String(C.no).padStart(2, '0')}` : 'OTOPSİ RAPORU', 60, 92, 46, { ...o, tr: 2 }); txt(g, C.year || '', 964, 92, 40, { ...o, al: 'right', col: '#8a2a1c' });
  if (C.no) { let px = 50; K.setFont(g, 800, px, 'InterTR', 0); px *= Math.min(1, 890 / g.measureText(C.title).width); txt(g, C.title, 60, 198, px, o); txt(g, 'Ölüm sebebi:', 60, 322, 40, { ...o, col: '#6b7280' }); txt(g, 'Reçete:', 60, 508, 40, { ...o, col: '#6b7280' }); let q = 60; K.setFont(g, 800, q, 'InterTR', 0); q *= Math.min(1, 860 / g.measureText(C.tedavi).width); txt(g, C.tedavi.slice(0, rx), 78, 586, q, { ...o, col: '#12449a' }); }
  if ((C.id === 'FALLBACK_01' || C.id === 'BELIRSIZ_01')) { txt(g, C.id === 'BELIRSIZ_01' ? 'Şöyle yaz:' : 'Bana şunu sor:', 60, 260, 46, { ...o, col: '#6b7280' }); txt(g, (C.id === 'BELIRSIZ_01' ? '“Testi değiştirmiş.”' : '“Olmayan fonksiyon yazdı.”').slice(0, fb), 60, 390, 68, { ...o, col: '#12449a' }); }
  if (t >= hit) at(g, 560, C.no ? 330 : 400, -0.09, 1, 1, () => { const s = C.no ? C.sebep : C.tur === 'damga' ? 'DENEME' : 'MÜHÜRLÜ'; let px = C.no ? 74 : 120; K.setFont(g, 800, px, 'InterTR', 3); px *= Math.min(1, 720 / g.measureText(s).width); K.setFont(g, 800, px, 'InterTR', 3); const w = g.measureText(s).width; g.globalAlpha = 0.86; box(g, -w / 2 - 28, -px * 0.9, w + 56, px * 1.4, 12, null, 9, '#c11f12'); txt(g, s, 0, px * 0.16, px, { col: '#c11f12', tr: 3 }); g.globalCompositeOperation = 'destination-over'; g.globalCompositeOperation = 'source-over'; g.globalAlpha = 0.5; for (let i = 0; i < 90; i++) { g.fillStyle = '#f7f1e1'; g.fillRect((hash(i) - 0.5) * (w + 70), (hash(i + 99) - 0.6) * px * 1.5, 2 + hash(i + 7) * 9, 2); } g.globalAlpha = 1; });
  S.paperT.needsUpdate = true;
}

/** Dosya kartı: açılıştan sonra masaya vurulan klasör. */
function card(c, u) {
  K.bg(c, '#141f2f', '#0a1018'); K.rays(c, 640, 360, 16, u * 0.14, C.ciddi ? 'rgba(255,255,255,.018)' : 'rgba(255,192,0,.05)'); const s = E.outCubic(clamp(u / 0.26)), k = 1 + (1 - s) * 1.5 - wobble(u - 0.26, 30, 11) * 0.025 * (u > 0.26 ? 1 : 0), [a, b] = C.title.split(': ');
  at(c, 640, 356, -0.025 + (1 - s) * 0.12, k, k, () => {
    c.globalAlpha = clamp(u * 8); c.fillStyle = 'rgba(0,0,0,.4)'; c.fillRect(-452, -232, 920, 486); box(c, -460, -190, 920, 430, 12, '#d2a65c', 7); box(c, -460, -244, 330, 80, 12, '#d2a65c', 7); c.fillStyle = '#d2a65c'; c.fillRect(-456, -184, 322, 24); box(c, -412, -142, 824, 336, 4, '#f6efdd', 4); txt(c, `DOSYA ${String(C.no).padStart(2, '0')}`, -424, -192, 38, { al: 'left', col: '#3a2208' });
    txt(c, C.year, 380, -84, 36, { al: 'right', col: '#8a1a10' }); let px = 92; K.setFont(c, 800, px, K.F, -2); px *= Math.min(1, 760 / c.measureText(a).width); txt(c, a, -376, -6, px, { al: 'left', col: '#151a22', tr: -2 }); let q = 46; K.setFont(c, 800, q, K.F, 0); q *= Math.min(1, 760 / c.measureText(b ?? '').width); txt(c, b ?? '', -376, 62, q, { al: 'left', col: '#4a5568' }); c.globalAlpha = 1;
  });
  if (C.bedel) K.stampMark(c, C.bedel.toLocaleUpperCase('tr'), 690, 488, u, 0.75, -0.05, '#c11f12', C.bedel.length > 24 ? 40 : 54);
}
let lastBoard = null;
function board(t) {
  const g0 = C.lines.find(l => l.g), found = !!g0 && t > g0.t0; if (lastBoard === found) return; lastBoard = found;
  S.setBoard(C, (g, i) => {
    if (i === 1) { txt(g, 'DOSYA ' + (C.no || '?'), 0, -50, 46, { col: '#8a1a10' }); const p = C.title.split(': '); let px = 44; K.setFont(g, 800, px, K.F, 0); px *= Math.min(1, 270 / g.measureText(p[0]).width); txt(g, p[0], 0, 20, px, { col: '#1b1f27' }); txt(g, C.year || '', 0, 84, 40, { col: '#4a5568' }); return; }
    if (i === 3) { txt(g, 'Kim', 0, -30, 58, { col: '#3a2a08' }); txt(g, 'denedi?', 0, 50, 58, { col: '#3a2a08' }); return; }
    if (i === 4 && C.ciddi) { txt(g, C.sebep.split(' ')[0], 0, 0, 44, { col: '#1b1f27' }); txt(g, C.sebep.split(' ').slice(1).join(' '), 0, 56, 44, { col: '#1b1f27' }); return; }
    if (i === 4) { g.fillStyle = '#26333d'; g.fillRect(-132, -104, 264, 176); g.save(); g.beginPath(); g.rect(-132, -104, 264, 176); g.clip(); K.bug2d(g, 0, 110, 0.82, {}); g.restore(); txt(g, found ? 'BAY BUG' : '?', 0, 114, 34, { col: '#8a1a10' }); return; }
    g.fillStyle = ['#203a55', '', '#4a2a2a', '', '', '#2a4a38'][i]; g.fillRect(-132, -104, 264, 176); g.save(); g.beginPath(); g.rect(-132, -104, 264, 176); g.clip(); if (W[i === 5 ? 1 : 0]) { g.translate(-132, -104); g.scale(264 / 1280, 176 / 720); const w = W[i === 5 ? 1 : 0]; drawAct(g, C.id, i === 5 ? 1 : 0, w.t0 + 0.45 + (w.t1 - w.t0) * (i === 2 ? 0.8 : 0.35), W, {}); } g.restore(); txt(g, ['olay', '', 'sonrası', '', '', 'kusur'][i], 0, 114, 32, { col: '#1b1f27' });
  }, found);
}

export default {
  async setup(api) {
    const dir = new URLSearchParams(location.search).get('project'); C = await (await fetch(`/${dir}/clip.json`)).json();
    C.lines = C.segs.flatMap(s => s.lines); C.end = C.lines[C.lines.length - 1].t1; C.son = C.son?.lines ?? null; if (C.son) C.lines = [...C.lines, ...C.son]; W = C.coz ? cozWindows(C) : C.no ? windows(C) : [null, null];
    P = { c: C.no ? C.stampAt : C.segs[2]?.t0 ?? 99, b: C.segs[1]?.t0 ?? 99 }; groups = captionGroups();
    S = makeStage(api); A = makeActor(); B = makeActor('bug'); B.root.position.set(-2.12, 0, 0.06); B.root.rotation.y = 0.8; S.scene.add(A.root, B.root); S.stamp.position.copy(STAMP0);
    tea = C.tur === 'cay' ? teaBeat(4.75, { blow: 1.1, lv0: 0.85, lv1: 0.5, sip: 0.6 }) : C.no && !C.ciddi ? teaBeat(C.end + 0.2, { blow: 0, lv0: 0.8, lv1: 0.6 }) : null; globalThis.__aktor = [A, B]; gazeU = gazePlan('U'); gazeB = gazePlan('B'); shots = plan();
  },
  draw(c, t, api) {
    const k = camera(api.frameT ?? t);
    if (k.card) { card(c, k.u); return; }
    if (k.replay) { replay(c, C.id, k.u, W, api); return; }
    if (k.full) { const [sx, sy] = shake(t, actHits(C.id, k.tv, W)); c.save(); c.translate(sx, sy); drawAct(c, C.id, k.tv, t, W, api); c.restore(); const gr = c.createRadialGradient(640, 360, 380, 640, 360, 780); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,.42)'); c.fillStyle = gr; c.fillRect(0, 0, 1280, 720); if (!C.ciddi && !(C.coz && k.tv)) { disc(c, 56, 52, 10, Math.floor(t * 1.6) % 2 ? '#e5412f' : '#5a1a16', 0); txt(c, 'Canlandırma', 80, 62, 28, { al: 'left', col: WHITE, st: 'rgba(6,9,14,.85)', lw: 8 }); } return; }
    const lag = (f, h) => { const b = f(t - 0.1, true).o; h.o.antLag = [(b.yaw - h.o.yaw) * 3.2 + (b.roll - h.o.roll) * -2.5 + sway(t, 5) * 0.05, (b.pitch - h.o.pitch) * 3 + sway(t, 6) * 0.04]; };
    const h = performU(t); lag(performU, h); A.pose({ ...h.o, L: h.L, R: h.R }); const q = performB(t); lag(performB, q); B.pose({ ...q.o, L: q.L, R: q.R });
    S.setTea({ ...h.glass, t }); board(t); S.stamp.position.copy(h.stampP); S.stamp.rotation.x = h.stampRot; paper(t);
    const past = W[2] && t >= W[2].t0 ? 2 : W[1] && t >= W[1].t0 ? 1 : W[0] && t >= W[0].t0 ? 0 : -1;
    S.paintTV(g => { if (past >= 0) drawAct(g, C.id, past, Math.min(t, W[past].t1), W, api); else { g.fillStyle = '#101820'; g.fillRect(0, 0, 1280, 720); disc(g, 640, 360, 190, null, 26, '#ffc000'); txt(g, C.no ? C.year : C.coz ? '?' : 'BUG', 640, C.year.length > 5 ? 380 : 396, C.year.length > 5 ? 58 : 104, { col: YEL }); } });
    S.render(c, t, k.shot);
  },
  post(c, t) { vignette(c, 1280, 720, 0.28); if (C.coz) { const l = C.lines[0], s = win(t, l.t0 + 0.75, l.t1 + 0.25, 0.12, 0.2); if (s > 0) { c.save(); c.globalAlpha = s; txt(c, 'TEŞHİS', 230, 92, 30, { col: WHITE, st: 'rgba(6,9,14,.9)', lw: 9, tr: 4 }); K.stampMark(c, C.coz.teshis, 230, 150, t, l.t0 + 0.75, -0.04, '#c11f12', 46); c.restore(); } } captions(c, t); },
};
