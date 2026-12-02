// Çizim takımı ve Dr. Uğur'un iskeleti. Her şey t'nin saf fonksiyonudur.
import { TAU, clamp, lerp, prog, E, EASE, spring, wobble, hash, noise1, setFont, rrect } from '../../engine/core.js';
export { TAU, clamp, lerp, prog, E, EASE, spring, wobble, hash, noise1, setFont, rrect };

export const INK = '#0b111a', NAVY = '#0f1722', SURF = '#172131', RAISE = '#283649', YEL = '#ffc000', RED = '#e5412f',
  CREAM = '#fff3dd', WHITE = '#f5f5f7', SKY = '#49b6e8', GREEN = '#35c27a', PINK = '#ff7f9e', GREY = '#8f9bb0', ORANGE = '#ff8a2a', PURPLE = '#7a5cd6';
export const F = 'InterTR', M = "'JetBrains Mono'";

/** Dolgu + mürekkep kenar. path: çizim fonksiyonu. */
export function inked(c, path, fill, lw = 5, stroke = INK) {
  c.beginPath(); path(c); c.lineJoin = c.lineCap = 'round';
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (lw) { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); }
}
export const box = (c, x, y, w, h, r, fill, lw = 5, st = INK) => inked(c, p => p.roundRect(x, y, w, h, r), fill, lw, st);
export const disc = (c, x, y, r, fill, lw = 5, st = INK) => inked(c, p => p.arc(x, y, Math.max(0, r), 0, TAU), fill, lw, st);
export const oval = (c, x, y, rx, ry, fill, lw = 5, rot = 0) => inked(c, p => p.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), rot, 0, TAU), fill, lw);
export const poly = (c, pts, fill, lw = 5, close = true) => inked(c, p => { pts.forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y))); if (close) p.closePath(); }, fill, lw);
export function line(c, pts, col = INK, lw = 5) { c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.lineWidth = lw; c.lineCap = c.lineJoin = 'round'; c.strokeStyle = col; c.stroke(); }
export function at(c, x, y, rot, sx, sy, fn) { c.save(); c.translate(x, y); if (rot) c.rotate(rot); c.scale(sx, sy ?? sx); fn(c); c.restore(); }
export function txt(c, s, x, y, px, { col = WHITE, al = 'center', st = null, lw = 10, mono = false, w = 800, tr = 0 } = {}) {
  setFont(c, mono ? 700 : w, px, mono ? M : F, tr); c.textAlign = al; c.textBaseline = 'alphabetic'; c.lineJoin = 'round';
  if (st) { c.strokeStyle = st; c.lineWidth = lw; c.strokeText(s, x, y); }
  c.fillStyle = col; c.fillText(s, x, y);
}
export const bg = (c, top, bot) => { const g = c.createLinearGradient(0, 0, 0, 720); g.addColorStop(0, top); g.addColorStop(1, bot); c.fillStyle = g; c.fillRect(-200, -200, 1680, 1120); };
export const shadow = (c, x, y, rx, a = 0.28) => { c.fillStyle = `rgba(5,9,15,${a})`; c.beginPath(); c.ellipse(x, y, Math.max(0, rx), Math.max(0, rx * 0.16), 0, 0, TAU); c.fill(); };
export const pop = (t, t0, f = 15, d = 7) => spring(t - t0, f, d);
export const ease = (t, a, b, e = EASE.expo) => e(prog(t, a, b));
/** Anahtar kareler: [[t, değer, ease?], ...] */
export function key(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const [t0, v0] = ks[i - 1], [t1, v1, e = E.inOutCubic] = ks[i]; return lerp(v0, v1, e((t - t0) / (t1 - t0))); }
  return ks[ks.length - 1][1];
}
export const blinkAt = (t, seed = 0) => { const p = 2.7 + hash(seed) * 1.5, u = (t + hash(seed + 5) * p) % p; return u < 0.16 ? 1 - Math.abs(u - 0.08) / 0.08 : 0; };

/** Nesnelere göz: eşyalar da oyuncu. mood: -1 üzgün/korkmuş, 0, 1 kızgın/kararlı */
export function eyes(c, x, y, gap, r, { lx = 0, ly = 0, blink = 0, mood = 0, wide = 0, dead = false } = {}) {
  for (const k of [-1, 1]) {
    const ex = x + k * gap, R = r * (1 + wide * 0.35);
    if (dead) { line(c, [[ex - r * 0.6, y - r * 0.6], [ex + r * 0.6, y + r * 0.6]], INK, r * 0.35); line(c, [[ex + r * 0.6, y - r * 0.6], [ex - r * 0.6, y + r * 0.6]], INK, r * 0.35); continue; }
    c.save(); c.beginPath(); c.ellipse(ex, y, R, Math.max(1.5, R * (1 - blink)), 0, 0, TAU); c.fillStyle = '#fff'; c.fill(); c.save(); c.clip();
    c.fillStyle = INK; c.beginPath(); c.arc(ex + lx * R * 0.45, y + ly * R * 0.45, R * (0.52 - wide * 0.14), 0, TAU); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(ex + lx * R * 0.45 + R * 0.16, y + ly * R * 0.45 - R * 0.18, R * 0.16, 0, TAU); c.fill(); c.restore();
    c.lineWidth = Math.max(2.5, r * 0.16); c.strokeStyle = INK; c.beginPath(); c.ellipse(ex, y, R, Math.max(1.5, R * (1 - blink)), 0, 0, TAU); c.stroke(); c.restore();
    if (mood) line(c, [[ex - k * r * -0.9, y - r * (1.5 + mood * -0.15) - (mood < 0 ? -0 : 0)], [ex - k * r * 0.8, y - r * (1.5 - mood * 0.55)]], INK, r * 0.3);
  }
}
export function mouth(c, x, y, w, open, { smile = 0.3, round = 0, col = '#571122' } = {}) {
  const W = w * (1 - round * 0.5);
  if (open < 0.1) { c.beginPath(); c.moveTo(x - W, y - smile * 4); c.quadraticCurveTo(x, y + smile * w * 1.1, x + W, y - smile * 4); c.lineWidth = Math.max(3, w * 0.16); c.strokeStyle = INK; c.lineCap = 'round'; c.stroke(); return; }
  const H = w * (0.22 + 0.95 * open);
  const path = p => { p.moveTo(x - W, y - H * 0.35); p.quadraticCurveTo(x, y - H * (0.35 + round * 0.55), x + W, y - H * 0.35); p.bezierCurveTo(x + W * 0.95, y + H * 0.9, x - W * 0.95, y + H * 0.9, x - W, y - H * 0.35); p.closePath(); };
  c.save(); c.beginPath(); path(c); c.fillStyle = col; c.fill(); c.clip();
  c.fillStyle = '#ee5f74'; c.beginPath(); c.ellipse(x, y + H * 0.62, W * 0.62, H * 0.42, 0, 0, TAU); c.fill();
  if (open > 0.28 && round < 0.6) { c.fillStyle = '#fff'; c.fillRect(x - W, y - H * 0.7, W * 2, H * 0.5); }
  c.restore(); inked(c, path, null, Math.max(3, w * 0.13));
}
function limb(c, x0, y0, x1, y1, bend, col, w) {
  const mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2 + Math.abs(bend) * 0.35;
  for (const [st, lw] of [[INK, w + 10], [col, w]]) { c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(mx, my, x1, y1); c.strokeStyle = st; c.lineWidth = lw; c.lineCap = 'round'; c.stroke(); }
}
function glove(c, x, y, r, kind) {
  disc(c, x, y, r, YEL, 5);
  if (kind === 'point') { inked(c, p => p.roundRect(x - 7, y - r * 2.1, 14, r * 1.7, 7), YEL, 5); disc(c, x, y, r - 3, YEL, 0); }
  if (kind === 'open') for (const a of [-0.75, -0.25, 0.25, 0.75]) { at(c, x, y, a, 1, 1, () => inked(c, p => p.roundRect(-6, -r * 1.75, 12, r * 1.2, 6), YEL, 4)); }
  if (kind === 'open') disc(c, x, y, r - 2, YEL, 0);
}

/** Dr. Uğur: adli tabip uğur böceği. Ayak noktası (x,y), boy ~370 birim. */
export function doctor(c, o) {
  const { x, y, s = 1, t = 0, open = 0, round = 0, lx = 0, ly = 0, mood = 0, wide = 0, smile = 0.4, tilt = 0, lean = 0, squash = 0, wing = 0,
    L = [-118, -120], R = [118, -120], handL = '', handR = '', moust = 0, hat = 0, sad = 0, tea = null, clip = false, flip = 1 } = o;
  const breath = Math.sin(t * 2.6) * 0.012, nod = open * 5;
  c.save(); c.translate(x, y); c.scale(s * flip, s); shadow(c, 0, 4, 105);
  c.rotate(lean); c.scale(1 + squash * 0.22 - breath, 1 - squash * 0.2 + breath);
  // kanatlar
  const flap = wing * (0.55 + 0.35 * Math.sin(t * 48));
  for (const k of [-1, 1]) at(c, k * 8, -205, k * (0.12 + flap), k, 1, () => {
    if (wing > 0.05) inked(c, p => p.ellipse(62, 70, 34, 105, -0.35, 0, TAU), 'rgba(190,225,255,.55)', 4);
    inked(c, p => { p.moveTo(0, -20); p.bezierCurveTo(120, -10, 140, 130, 60, 190); p.bezierCurveTo(30, 195, 5, 170, 0, 150); p.closePath(); }, RED, 6);
    for (const [a, b, r] of [[72, 40, 17], [88, 98, 14], [48, 140, 15]]) { c.fillStyle = INK; c.beginPath(); c.arc(a, b, r, 0, TAU); c.fill(); }
  });
  // bacaklar
  for (const k of [-1, 1]) { line(c, [[k * 34, -60], [k * 36, -14]], INK, 20); oval(c, k * 44, -8, 30, 14, INK, 0); }
  // önlük
  inked(c, p => { p.moveTo(-58, -205); p.bezierCurveTo(-92, -150, -92, -80, -84, -44); p.quadraticCurveTo(0, -26, 84, -44); p.bezierCurveTo(92, -80, 92, -150, 58, -205); p.closePath(); }, '#f4f7fb', 6);
  c.fillStyle = 'rgba(40,60,100,.14)'; c.beginPath(); c.moveTo(30, -205); c.bezierCurveTo(92, -150, 92, -80, 84, -44); c.quadraticCurveTo(56, -36, 34, -35); c.bezierCurveTo(52, -90, 48, -150, 30, -205); c.fill();
  poly(c, [[-26, -204], [0, -150], [26, -204]], SKY, 4); poly(c, [[-7, -196], [7, -196], [11, -158], [0, -146], [-11, -158]], INK, 0);
  line(c, [[0, -146], [0, -38]], INK, 4); for (const b of [-118, -88, -60]) { c.fillStyle = INK; c.beginPath(); c.arc(12, b, 4, 0, TAU); c.fill(); }
  box(c, -62, -118, 38, 34, 5, '#fff', 4); line(c, [[-52, -118], [-52, -138]], YEL, 7); line(c, [[-40, -118], [-40, -132]], RED, 7);
  // kollar
  const right = () => {
  limb(c, 62, -178, R[0], R[1], 26, '#f4f7fb', 24);
  if (clip) at(c, R[0], R[1], 0.12, 1, 1, () => { box(c, -34, -54, 68, 88, 6, '#b9793f', 5); box(c, -27, -42, 54, 70, 3, '#fff', 3); for (let i = 0; i < 4; i++) line(c, [[-18, -28 + i * 15], [18 - (i % 2) * 10, -28 + i * 15]], GREY, 4); box(c, -14, -60, 28, 14, 4, GREY, 4); });
  glove(c, R[0], R[1], 19, handR);
  if (tea) at(c, R[0] + 4, R[1] - 22, tea.rot ?? 0, 1.15, 1.15, () => teaGlass(c, 0, 0, t));
  };
  limb(c, -62, -178, L[0], L[1], -26, '#f4f7fb', 24); glove(c, L[0], L[1], 19, handL);
  if (!o.front) right();
  // kafa
  at(c, 0, -205, tilt, 1, 1, () => {
    const ant = Math.sin(t * 3.1) * 0.06 + noise1(t * 5) * 0.05 + open * 0.12 + wide * 0.2 - sad * 0.5;
    for (const k of [-1, 1]) at(c, k * 34, -128, k * (0.38 + ant * k * 0.6 + (sad ? 0.5 : 0)), 1, 1, () => { c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(k * 4, -40, k * 16, -58 - wide * 12); c.lineWidth = 9; c.strokeStyle = INK; c.lineCap = 'round'; c.stroke(); disc(c, k * 16, -62 - wide * 12, 12, YEL, 5); });
    const H = 1 + open * 0.035;
    at(c, 0, 0, 0, 1 - open * 0.012, H, () => {
      inked(c, p => p.ellipse(0, -68, 104, 88, 0, 0, TAU), '#2a2130', 6);
      c.fillStyle = 'rgba(255,255,255,.08)'; c.beginPath(); c.ellipse(-40, -110, 40, 22, -0.5, 0, TAU); c.fill();
      inked(c, p => { p.moveTo(-84, -84); p.bezierCurveTo(-80, -130, -14, -134, 0, -104); p.bezierCurveTo(14, -134, 80, -130, 84, -84); p.bezierCurveTo(88, -24, 46, 12, 0, 12); p.bezierCurveTo(-46, 12, -88, -24, -84, -84); p.closePath(); }, '#ffd9b0', 5);
      for (const k of [-1, 1]) { c.fillStyle = 'rgba(240,90,80,.35)'; c.beginPath(); c.ellipse(k * 62, -34, 17, 11, 0, 0, TAU); c.fill(); }
      // gözlük
      const bl = o.blink ?? blinkAt(t, 3);
      eyes(c, 0, -76, 39, 29, { lx, ly, blink: Math.max(bl, sad * 0.35), wide });
      for (const k of [-1, 1]) { disc(c, k * 39, -76, 37, 'rgba(160,220,255,.13)', 7, '#1b1420'); c.beginPath(); c.arc(k * 39, -76, 28, -2.4, -1.7); c.lineWidth = 5; c.strokeStyle = 'rgba(255,255,255,.75)'; c.stroke(); line(c, [[k * 74, -82], [k * 98, -92]], '#1b1420', 7); }
      line(c, [[-4, -80], [4, -80]], '#1b1420', 8);
      for (const k of [-1, 1]) { const inner = -122 - wide * 12 + mood * 14 - sad * 16, outer = -122 - wide * 12 - mood * 8 + sad * 10; line(c, [[k * 16, inner], [k * 58, outer]], '#1b1420', 11); }
      oval(c, 0, -46, 10, 8, '#e8745f', 4);
      if (moust > 0.02) at(c, 0, -32, 0, moust, moust, () => inked(c, p => { p.moveTo(0, -4); p.bezierCurveTo(22, -20, 58, -8, 72, -22); p.bezierCurveTo(66, 12, 24, 16, 0, 6); p.bezierCurveTo(-24, 16, -66, 12, -72, -22); p.bezierCurveTo(-58, -8, -22, -20, 0, -4); }, '#3b2417', 4));
      mouth(c, 0, -14 + nod * 0.3 + moust * 8, 27, open, { smile: smile - sad * 0.9, round });
    });
    // kafa lambası
    inked(c, p => p.ellipse(0, -138, 74, 14, 0, Math.PI, TAU), null, 9, '#1b1420');
    disc(c, 0, -152, 19, '#dfe6ee', 5); disc(c, 0, -152, 11, YEL, 3);
    if (hat > 0.02) at(c, 0, -150, -0.06, hat, hat, () => { inked(c, p => { p.moveTo(-58, 0); p.bezierCurveTo(-60, -86, 60, -86, 58, 0); p.closePath(); }, '#33241c', 6); inked(c, p => p.ellipse(0, 2, 98, 14, 0, 0, TAU), '#33241c', 6); c.fillStyle = '#7a4a2c'; c.fillRect(-56, -22, 112, 14); });
  });
  if (o.front) right();
  c.restore();
}
export function teaGlass(c, x, y, t, fill = 1) {
  inked(c, p => { p.moveTo(x - 22, y - 30); p.bezierCurveTo(x - 20, y - 5, x - 10, y - 4, x - 18, y + 26); p.lineTo(x + 18, y + 26); p.bezierCurveTo(x + 10, y - 4, x + 20, y - 5, x + 22, y - 30); p.closePath(); }, 'rgba(230,245,255,.55)', 4);
  c.fillStyle = '#b5341c'; c.beginPath(); c.moveTo(x - 20, y - 20 * fill); c.bezierCurveTo(x - 17, y - 4, x - 9, y - 3, x - 15, y + 23); c.lineTo(x + 15, y + 23); c.bezierCurveTo(x + 9, y - 3, x + 17, y - 4, x + 20, y - 20 * fill); c.fill();
  oval(c, x, y + 30, 32, 7, '#fff', 4);
  for (let i = 0; i < 3; i++) { c.beginPath(); for (let k = 0; k <= 8; k++) { const yy = y - 38 - k * 5, xx = x - 10 + i * 10 + Math.sin(k * 0.9 + t * 4 + i) * 4; k ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.lineWidth = 4; c.strokeStyle = 'rgba(255,255,255,.4)'; c.stroke(); }
}

// ───────────── patlama, duman, para, konfeti
export function burst(c, x, y, t, t0, { n = 18, col = [YEL, ORANGE, RED, WHITE], speed = 520, life = 0.9, r = 18, grav = 700, seed = 1, draw = null } = {}) {
  const u = t - t0; if (u < 0 || u > life) return;
  for (let i = 0; i < n; i++) {
    const a = TAU * hash(i + seed * 31), v = speed * (0.35 + 0.65 * hash(i * 3 + seed)), k = 1 - u / life;
    const px = x + Math.cos(a) * v * u, py = y + Math.sin(a) * v * u + 0.5 * grav * u * u;
    if (draw) at(c, px, py, a + u * 6, k, k, () => draw(c, i)); else disc(c, px, py, r * k * (0.5 + hash(i + 9)), col[i % col.length], 3);
  }
}
export function puff(c, x, y, t, t0, R = 90, col = '#e9eef5', life = 0.8, n = 9) {
  const u = t - t0; if (u < 0 || u > life) return; const k = u / life;
  const r = R * 0.5 * Math.pow(1 - k, 0.7);
  for (const [extra, fill] of [[5, INK], [0, col]]) for (let i = 0; i < n; i++) { const a = i / n * TAU + 0.3, q = E.outCubic(k) * (0.75 + 0.5 * hash(i + 3)); disc(c, x + Math.cos(a) * R * q, y + Math.sin(a) * R * 0.65 * q, r * (0.6 + 0.6 * hash(i)) + (r > 1 ? extra : 0), fill, 0); }
}
export function star(c, x, y, R, n, inner, rot, fill, lw = 6) { const p = []; for (let i = 0; i < n * 2; i++) { const r = i % 2 ? R * inner : R, a = rot + i * Math.PI / n; p.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } poly(c, p, fill, lw); }
export function rays(c, x, y, n, rot, col, R = 1200) { c.fillStyle = col; for (let i = 0; i < n; i++) { const a = rot + i * TAU / n, d = Math.PI / n * 0.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a - d) * R, y + Math.sin(a - d) * R); c.lineTo(x + Math.cos(a + d) * R, y + Math.sin(a + d) * R); c.fill(); } }
export function speedLines(c, t, dir, col = 'rgba(255,255,255,.16)', n = 26, sp = 2400) { for (let i = 0; i < n; i++) { const y = hash(i) * 720, len = 90 + hash(i + 7) * 240, x = ((hash(i + 3) * 1900 + dir * t * sp * (0.6 + hash(i + 2))) % 1900 + 1900) % 1900 - 320; line(c, [[x, y], [x + len, y]], col, 3 + hash(i + 4) * 5); } }
export function cloud(c, x, y, s, col = '#fff', lw = 5) { at(c, x, y, 0, s, s, () => inked(c, p => { p.moveTo(-90, 30); p.bezierCurveTo(-130, 30, -130, -20, -85, -20); p.bezierCurveTo(-80, -65, -15, -70, 0, -38); p.bezierCurveTo(30, -70, 90, -50, 82, -14); p.bezierCurveTo(125, -14, 125, 30, 85, 30); p.closePath(); }, col, lw)); }
export function stampMark(c, s, x, y, t, t0, rot, col = RED, px = 58) {
  if (t < t0) return; const k = 1 + 2.2 * Math.exp(-(t - t0) * 16) - wobble(t - t0 - 0.08, 30, 12) * 0.05;
  at(c, x, y, rot, k, k, () => { setFont(c, 800, px, F, 2); const w = c.measureText(s).width; c.globalAlpha = clamp((t - t0) * 12); box(c, -w / 2 - 26, -px * 0.86, w + 52, px * 1.36, 10, 'rgba(15,23,34,.86)', 8, col); txt(c, s, 0, px * 0.16, px, { col, tr: 2 }); c.globalAlpha = 1; });
}

/** Canlandırmalardaki Bay Bug: yeşil böcek, bordo takım, altın zincir, güneş gözlüğü. Ayak noktası (x,y), boy ~250. */
export function bug2d(c, x, y, s, { t = 0, flip = 1, rot = 0, open = 0, armL = null, armR = null, sit = false, shades = 0, smirk = 1, look = 0 } = {}) {
  at(c, x, y, rot, s * flip, s, () => {
    if (!sit) shadow(c, 0, 4, 60);
    for (const k of [-1, 1]) line(c, sit ? [[k * 20, -46], [k * 44, -30], [k * 50, 6 + Math.sin(t * 5 + k) * 5]] : [[k * 20, -46], [k * 22, -4]], INK, 15);
    for (const k of [-1, 1]) at(c, k * 10, -120, k * 0.2, k, 1, () => inked(c, p => p.ellipse(34, 34, 34, 74, -0.15, 0, TAU), '#14924f', 5));
    inked(c, p => { p.moveTo(-36, -128); p.bezierCurveTo(-58, -90, -56, -60, -50, -38); p.lineTo(50, -38); p.bezierCurveTo(56, -60, 58, -90, 36, -128); p.closePath(); }, '#7a1a44', 5);
    poly(c, [[-18, -128], [0, -78], [18, -128]], '#16161c', 4); c.beginPath(); c.arc(0, -126, 24, 0.5, Math.PI - 0.5); c.lineWidth = 6; c.strokeStyle = YEL; c.stroke();
    for (const [k, a] of [[-1, armL], [1, armR]]) {
      const h = a ?? [k * 66, -56];
      for (const [col, w] of [[INK, 23], ['#7a1a44', 14]]) { c.beginPath(); c.moveTo(k * 38, -112); c.quadraticCurveTo((k * 38 + h[0]) / 2 + k * 16, (-112 + h[1]) / 2 + 8, h[0], h[1]); c.lineWidth = w; c.lineCap = 'round'; c.strokeStyle = col; c.stroke(); }
      disc(c, h[0], h[1], 13, '#a8bd5c', 4);
    }
    for (const k of [-1, 1]) { c.beginPath(); c.moveTo(k * 24, -212); c.quadraticCurveTo(k * 40, -246, k * 72, -240 + Math.sin(t * 4 + k) * 4); c.lineWidth = 6; c.strokeStyle = INK; c.stroke(); disc(c, k * 72, -240 + Math.sin(t * 4 + k) * 4, 8, GREEN, 4); }
    inked(c, p => p.ellipse(0, -174, 60, 52, 0, 0, TAU), '#125c38', 5); inked(c, p => p.ellipse(0, -164, 46, 42, 0, 0, TAU), '#b5c768', 4);
    inked(c, p => { p.moveTo(-40, -202); p.bezierCurveTo(-50, -250, 34, -256, 46, -214); p.bezierCurveTo(26, -224, -10, -222, -40, -202); }, '#0a0d0b', 4);
    if (shades > 0.3) eyes(c, 0, -176, 18, 11, { lx: look });
    at(c, 0, shades * 20, 0, 1, 1, () => { for (const k of [-1, 1]) inked(c, p => p.ellipse(k * 20, -174, 19, 15, 0, 0, TAU), '#14161d', 5, '#d9a93a'); line(c, [[-4, -176], [4, -176]], '#d9a93a', 5); line(c, [[-30, -180], [-14, -180]], 'rgba(255,255,255,.55)', 3); });
    line(c, [[-16, -147], [0, -150], [16, -147]], '#1b1b1b', 4); mouth(c, 3, -136, 13, open, { smile: smirk * 0.6 });
  });
}
