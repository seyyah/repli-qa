// Vakaların canlandırmaları. Her oyun: draw(c, t, P), sfx(P) -> [[zaman, ses, şiddet]]; hits/flash/shock isteğe bağlı.
// P.a canlandırma başlar, P.b kusur cümlesi, P.c teşhis. Sahnenin sol altı Dr. Uğur'a ayrılmıştır.
import * as K from './kit.js';
const { TAU, clamp, lerp, prog, E, EASE, spring, wobble, hash, noise1, at, box, disc, oval, poly, line, txt, eyes, mouth, bg, shadow, pop, ease, key, blinkAt, burst, puff, star, rays, speedLines, cloud, inked, doctor, teaGlass,
  bug2d, INK, NAVY, SURF, RAISE, YEL, RED, CREAM, WHITE, SKY, GREEN, PINK, GREY, ORANGE, PURPLE } = K;

/** Televizyon pencereleri: bölüm 0 ve 1'deki 'tv' satırları. Oyunlar kendi saatlerinde oynar. */
export function windows(C) {
  return [0, 1].map(k => { const l = (C.segs[k]?.lines ?? []).filter(x => x.tv); return l.length ? { t0: l[0].t0 - 0.5, t1: l[l.length - 1].t1 + 0.25, lines: l } : null; });
}
const P0 = { a: 0, b: 1e3, c: 2e3, w: () => 1e3 };
const P1 = d => ({ a: -20, b: 0, c: d, w: (k, i) => 0.3 + i * (d * 0.9 / 13) });
/** Oyunu k. pencerede çiz: t gerçek zaman. */
export function drawAct(c, id, k, t, W, api) {
  const w = W[k], D = w.t1 - w.t0 - 0.45, u = clamp(t - w.t0 - 0.45, 0, 1e3); ACTS[id].draw(c, k ? Math.min(u, D - 0.01) : u, k ? P1(D) : P0, api);
  const m = CAMEO[id]; if (m && !(id === 'GITLAB_01')) cameo(c, t, u, D, ...m[k]);
}
/** Bay Bug kayıtlarda: ilk kayıtta kenardan girer ve kırmızı daireyle işaretlenir, ikincide olayın yanında durur. [x, y, ölçek, yön, daire] */
const CAMEO = {
  GITLAB_01: [[1140, 640, 1.0, -1, 1], [0, 0, 0, 1, 0]],
  AVUKAT_01: [[1060, 606, 0.95, -1, 1], [560, 600, 0.9, 1, 0]], HAVAYOLU_01: [[1110, 606, 1.0, -1, 1], [640, 610, 0.85, 1, 0]], REPLIT_01: [[480, 606, 0.95, 1, 1], [560, 610, 0.95, 1, 0]],
  ARIANE_01: [[400, 640, 0.9, 1, 1], [420, 590, 0.95, 1, 0]], MCO_01: [[330, 300, 0.8, 1, 1], [700, 590, 0.85, 1, 0]], KNIGHT_01: [[1060, 600, 1.0, -1, 1], [300, 600, 0.9, 1, 0]], PENTIUM_01: [[1180, 600, 0.95, -1, 1], [300, 600, 0.95, 1, 0]], HEART_01: [[910, 430, 0.75, -1, 1], [350, 620, 0.95, 1, 0]],
  Y2K_01: [[1160, 620, 0.95, -1, 1], [1180, 600, 0.95, -1, 0]], Y2038_01: [[960, 590, 0.95, -1, 1], [1160, 610, 0.9, -1, 0]], CROWD_01: [[260, 620, 1.0, 1, 1], [240, 620, 0.9, 1, 0]], LEFTPAD_01: [[980, 590, 1.0, -1, 1], [300, 600, 0.95, 1, 0]], LOG4J_01: [[1060, 600, 0.95, -1, 1], [300, 600, 0.95, 1, 0]], BLACKOUT_01: [[980, 610, 1.0, -1, 1], [250, 610, 0.95, 1, 0]],
};
/** Kayıttaki kareyi büyütür: açılışın son karesi donar, Bay Bug'a yaklaşılır, daire çizilir. u: saniye. */
export function replay(c, id, u, W, api) {
  const w = W[0], D = w.t1 - w.t0 - 0.45, [x, y, s] = CAMEO[id][0], cx = x, cy = y - 128 * s, k = E.inOutCubic(clamp((u - 0.35) / 1.0)), z = 1 + 1.25 * k + Math.min(u, 6) * 0.012, fx = lerp(640, cx, k), fy = lerp(360, cy, k);
  c.save(); c.translate(640, 345); c.scale(z, z); c.translate(-fx, -fy); bg(c, '#0a0f18', '#0a0f18'); drawAct(c, id, 0, w.t0 + 0.45 + Math.max(D * 0.94, 0.1), W, api); c.restore();
  c.fillStyle = 'rgba(0,0,0,.16)'; for (let yy = 0; yy < 720; yy += 4) c.fillRect(0, yy, 1280, 1.6);
  c.fillStyle = `rgba(120,200,255,${0.05 + 0.04 * Math.sin(u * 40)})`; c.fillRect(0, (u * 260) % 760 - 40, 1280, 34);
  if (u > 1.25) { const q = ease(u, 1.25, 1.8), R = 150 * s * z * 0.72; c.beginPath(); c.ellipse(640, 345, R, R * 1.42, -0.05, -1.6, -1.6 + TAU * q); c.lineWidth = 13; c.lineCap = 'round'; c.strokeStyle = RED; c.stroke(); }
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) line(c, [[640 + sx * 590, 345 + sy * 270], [640 + sx * 590, 345 + sy * 310], [640 + sx * 545, 345 + sy * 310]], 'rgba(255,255,255,.75)', 5);
  box(c, 40, 34, 262, 50, 4, 'rgba(6,10,16,.8)', 0); txt(c, `BÜYÜTME  ×${(1 + 1.25 * k).toFixed(1)}`, 60, 70, 30, { al: 'left', mono: true });
}
function cameo(c, t, u, D, x, y, s, flip, ring) {
  const t0 = ring ? D * 0.42 : 0.5, e = ease(u, t0, t0 + 0.9, E.outCubic); if (u < t0) return; const walk = 1 - e;
  bug2d(c, x - flip * walk * 420, y - Math.abs(Math.sin(u * 10)) * 10 * walk, s, { t, flip, look: 0.6, rot: Math.sin(u * 2.2) * 0.02, armR: ring ? null : [58, -74 - Math.max(0, Math.sin(u * 2.4)) * 20] });
}
export function actSfx(id, W) { return W.flatMap((w, k) => (w ? ACTS[id].sfx(k ? P1(w.t1 - w.t0 - 0.45) : P0).filter(e => e[0] >= 0 && e[0] < w.t1 - w.t0 - 0.45).map(([t, n, g]) => [t + w.t0 + 0.45, n, g]) : [])); }
export function actHits(id, k, W) { const w = W[k]; return (ACTS[id].hits?.(k ? P1(w.t1 - w.t0 - 0.45) : P0) ?? []).map(([t, a]) => [t + w.t0 + 0.45, a]); }
const ground = (c, y, col, lw = 6) => { c.fillStyle = col; c.fillRect(-100, y, 1480, 400); line(c, [[-100, y], [1400, y]], INK, lw); };
const stars = (c, t, n = 90, col = '#fff') => { for (let i = 0; i < n; i++) { c.globalAlpha = 0.35 + 0.6 * Math.abs(Math.sin(t * (0.6 + hash(i)) + i)); c.fillStyle = col; c.beginPath(); c.arc(hash(i) * 1280, hash(i + 50) * 620, 1 + hash(i + 9) * 2.2, 0, TAU); c.fill(); } c.globalAlpha = 1; };
const shirt = (c, x, y, s, col, o = {}) => at(c, x, y, o.rot ?? 0, s * (o.flip ?? 1), s, () => { // küçük figüran
  shadow(c, 0, 4, 44); for (const k of [-1, 1]) line(c, [[k * 16, -34], [k * 17, -4]], INK, 12);
  for (const k of [-1, 1]) { const up = o.up ?? 0; line(c, [[k * 30, -92], [k * (54 + up * 6), lerp(-52, -146, up) + (o.wave ?? 0) * k]], INK, 15); line(c, [[k * 30, -92], [k * (54 + up * 6), lerp(-52, -146, up) + (o.wave ?? 0) * k]], col, 8); }
  inked(c, p => p.roundRect(-34, -108, 68, 78, 24), col, 5); disc(c, 0, -142, 40, o.skin ?? '#ffd9b0', 5);
  inked(c, p => p.arc(0, -150, 40, Math.PI, TAU), o.hair ?? '#4a2d1b', 5);
  eyes(c, 0, -140, 15, 9, { lx: o.lx ?? 0, ly: o.ly ?? 0, blink: o.blink ?? 0, wide: o.wide ?? 0, mood: o.mood ?? 0 }); mouth(c, 0, -118, 12, o.open ?? 0, { smile: o.smile ?? 0.4 });
});
/** Yüzlü sunucu kulesi */
const server = (c, x, y, s, col, o = {}) => at(c, x, y, o.rot ?? 0, s, s * (o.sy ?? 1), () => { shadow(c, 0, 4, 70); box(c, -58, -190, 116, 190, 12, col, 6); for (let i = 0; i < 3; i++) { box(c, -44, -82 + i * 25, 88, 16, 4, INK, 0); disc(c, 34, -74 + i * 25, 4.5, o.led ?? GREEN, 0); } eyes(c, 0, -140, 23, 15, o); mouth(c, 0, -106, 14, o.open ?? 0, { smile: o.smile ?? 0.4 }); });

export const ACTS = {
// ───────────────────────────── 64 bitlik şişko, 16 bitlik asansöre
ARIANE_01: {
  wipe: ORANGE, shock: P => P.w(1, 7), hits: P => [[P.a + 2.6, 26], [P.w(1, 7), 22]], flash: P => [P.a + 2.6],
  sfx: P => [[P.a + 0.1, 'rumble', 1], [P.a + 1.6, 'riser', 1], [P.a + 2.6, 'boom', 1], [P.b + 0.2, 'whoosh', 1], [P.b + 1.0, 'thud', 1], [P.b + 1.9, 'thud', 1], [P.b + 2.8, 'thud', 1], [P.w(1, 7), 'boing', 1], [P.w(1, 7) + 0.5, 'alarm', 1], [P.w(1, 7) + 0.9, 'crash', 1]],
  draw(c, t, P) {
    if (t < P.b) {
      const u = t - P.a, B = 2.6; bg(c, '#2b79c9', '#9fd8f5'); speedLines(c, u, 0, 'rgba(255,255,255,0)', 1);
      for (let i = 0; i < 8; i++) cloud(c, hash(i) * 1280, ((hash(i + 3) * 1100 + u * (260 + 160 * hash(i + 6))) % 1100) - 160, 0.6 + hash(i) * 0.7);
      const tilt = key(u, [[0, 0], [1.2, 0.03], [2.1, 0.55, E.inCubic], [2.6, 1.1]]), x = 700 + Math.sin(u * 30) * 5 + tilt * 110, y = key(u, [[0, 640], [0.7, 360, E.outCubic], [2.6, 330]]);
      if (u < B) at(c, x, y, tilt, 1, 1, () => {
        for (let k = 0; k < 14; k++) { const q = (u * 3 + k / 14) % 1; disc(c, (hash(k) - 0.5) * 60 * (1 + q * 2), 160 + q * 300, 34 * (1 - q) + 8, [YEL, ORANGE, RED, '#dfe6ee'][Math.floor(q * 3.99)], 4); }
        for (const k of [-1, 1]) { box(c, k * 62 - 22, -10, 44, 160, 20, '#f2f4f8', 6); box(c, k * 62 - 22, 80, 44, 18, 0, RED, 4); }
        inked(c, p => { p.moveTo(-44, 160); p.lineTo(-44, -110); p.bezierCurveTo(-40, -190, -12, -216, 0, -226); p.bezierCurveTo(12, -216, 40, -190, 44, -110); p.lineTo(44, 160); p.closePath(); }, WHITE, 6);
        c.fillStyle = 'rgba(30,60,110,.14)'; c.fillRect(14, -110, 28, 268); box(c, -44, 60, 88, 26, 0, YEL, 4); txt(c, 'A5', 0, 140, 34, { col: INK });
        eyes(c, 0, -96, 22, 18, { wide: prog(u, 1.2, 1.9), lx: tilt, ly: -0.3, mood: u > 1.4 ? -1 : 0 }); mouth(c, 0, -52, 18, u > 1.4 ? 0.9 : 0.2, { smile: u > 1.4 ? -0.3 : 0.6 });
      });
      txt(c, `${Math.min(37, Math.floor(prog(u, 0.1, 2.6) * 37))} sn`, 1130, 110, 76, { col: WHITE, st: INK, lw: 14, mono: true });
      if (u > B) { rays(c, 800, 330, 12, u * 0.4, 'rgba(255,255,255,.35)'); star(c, 800, 330, 250 * Math.min(1.1, pop(u, B, 12, 6)) * (1 - prog(u, B + 1.4, B + 2.6) * 0.4), 14, 0.66, u * 0.3, ORANGE, 8); star(c, 800, 330, 160 * pop(u, B + 0.05, 12, 6), 12, 0.6, -u * 0.4, YEL, 6); txt(c, 'GÜM!', 800, 366, 104 * pop(u, B + 0.1, 16, 8), { col: RED, st: CREAM, lw: 18 });
        for (let k = 0; k < 3; k++) burst(c, 800, 330, u, B + k * 0.55, { n: 22, seed: k + 2, speed: 720, life: 1.5, r: 24 }); }
    } else {
      const u = t - P.b, J = P.w(1, 7) - P.b; bg(c, '#24324a', '#172131');
      for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.035)'; c.fillRect(i * 150, 0, 75, 720); } ground(c, 590, '#33425c');
      const br = u > J + 0.9 ? 1 : 0, sh = u > J ? Math.sin(u * 60) * 5 * (1 - prog(u, J + 0.9, J + 1.3)) : 0;
      at(c, 900 + sh, 590, 0, 1, 1, () => { // asansör
        box(c, -170, -390, 340, 390, 8, GREY, 8); box(c, -140, -350, 280, 350, 4, '#0e1622', 6); box(c, -110, -440, 220, 62, 10, INK, 6);
        txt(c, u > J ? 'AŞIRI YÜK' : '16 BİT', 0, -396, 36, { col: u > J ? (Math.floor(u * 8) % 2 ? RED : '#5a1a16') : YEL, mono: true }); txt(c, 'en çok 32767', 0, -300, 26, { col: GREY, mono: true });
        const d = key(u, [[0, 0], [0.5, 120, E.outBack], [J + 0.9, 120], [J + 1.1, 120]]);
        for (const k of [-1, 1]) at(c, k * (70 + d * 0.55) + br * k * (u - J - 0.9) * 300, -175 + br * 800 * (u - J - 0.9) ** 2, br * k * (u - J - 0.9) * 4, 1, 1, () => box(c, -68 + d * 0.28, -174, 136 - d * 0.56, 348, 2, '#aab6c8', 5));
      });
      // sayı: koşar, çarpar, sıkışır, patlar
      const bump = [1.0, 1.9, 2.8].filter(b => b < J - 0.2), x = key(u, [[0, 380], [0.6, 500], [1.0, 690, E.inCubic], [1.4, 560, E.outCubic], [1.9, 700, E.inCubic], [2.3, 560, E.outCubic], [2.8, 715, E.inCubic], [J - 0.2, 720], [J + 0.1, 880, E.outBack]]);
      const sq = bump.reduce((a, b) => a + wobble(u - b, 22, 8) * (u > b ? 1 : 0), 0), W = key(u, [[J - 0.2, 1], [J + 0.15, 0.62], [J + 0.8, 0.66 ], [J + 1.0, 1.35, E.outBack]]), run = u < 2.8 ? Math.abs(Math.sin(u * 12)) * 16 : 0;
      at(c, x + sh, 590 - run, Math.sin(u * 12) * 0.04, W * (1 - sq * 0.22), (2 - W) * 0.5 + 0.5 + sq * 0.16 + (W < 0.9 ? 0.28 : 0), () => {
        shadow(c, 0, run, 120); for (const k of [-1, 1]) line(c, [[k * 46, -30], [k * 48 + Math.sin(u * 14 + k) * 14, 0]], INK, 20);
        inked(c, p => p.roundRect(-150, -270, 300, 250, 110), PINK, 7); c.fillStyle = 'rgba(255,255,255,.28)'; c.beginPath(); c.ellipse(-70, -220, 46, 22, -0.4, 0, TAU); c.fill();
        txt(c, '40000', 0, -70, 74, { col: WHITE, st: INK, lw: 13, mono: true }); eyes(c, 0, -196, 42, 28, { lx: 0.6, wide: u > J ? 1 : 0, mood: u > J ? -1 : 1 }); mouth(c, 0, -140, 24, u > J ? 0.85 : sq > 0.3 ? 0.6 : 0.1, { smile: u > J ? -0.5 : 0.4 });
        if (u > J) for (let i = 0; i < 5; i++) { const q = (u * 1.6 + i / 5) % 1; oval(c, -120 + i * 60, -270 - q * 70, 7, 11, SKY, 3); }
      });
      if (u > J + 0.9) { puff(c, 900, 420, u, J + 0.9, 260); burst(c, 900, 400, u, J + 0.9, { n: 34, speed: 900, life: 1.8, draw: (g, i) => txt(g, String(i % 2), 0, 20, 56, { col: [YEL, WHITE, PINK][i % 3], st: INK, lw: 9, mono: true }) }); }
    }
  } },

// ───────────────────────────── ciddi: iki iş yarışıyor (hasta yok, sadece ışık ve saat)
THERAC_01: {
  wipe: '#172131', sfx: P => [[P.a + 0.2, 'hum', 1], [P.b + 0.4, 'type', 1], [P.b + 1.6, 'tickloud', 1], [P.b + 3.2, 'low', 1]],
  draw(c, t, P) {
    bg(c, '#0f1a28', '#1a2a3d'); const u = t - P.a, v = t - P.b;
    if (t < P.b) { // makine ve altı mum
      for (let i = 0; i < 3; i++) { c.fillStyle = `rgba(73,182,232,${0.05})`; c.fillRect(560 + i * 90, 0, 60, 720); }
      const sw = ease(u, 0, 1.4); at(c, 700, 120, 0, 1, 1, () => { box(c, -190, -150, 380, 120, 26, '#42536b', 6); box(c, -60, -30, 120, 90 * sw, 12, '#5d7290', 6); oval(c, 0, 60 * sw + 4, 44, 12, '#9fb5d0', 5); });
      const g = c.createLinearGradient(0, 190, 0, 560); g.addColorStop(0, `rgba(255,110,90,${0.35 * sw * (0.8 + 0.2 * Math.sin(u * 7))})`); g.addColorStop(1, 'rgba(255,110,90,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(670, 190); c.lineTo(730, 190); c.lineTo(830, 560); c.lineTo(570, 560); c.fill();
      for (let i = 0; i < 6; i++) { const k = ease(u, 0.8 + i * 0.28, 1.4 + i * 0.28), x = 440 + i * 106; c.globalAlpha = k; K.radialGlow?.(c); const gl = c.createRadialGradient(x, 466, 0, x, 466, 90); gl.addColorStop(0, 'rgba(255,192,0,.5)'); gl.addColorStop(1, 'rgba(255,192,0,0)'); c.fillStyle = gl; c.fillRect(x - 90, 376, 180, 180); box(c, x - 14, 494, 28, 76, 4, CREAM, 4); inked(c, p => { const f = Math.sin(u * 6 + i) * 4; p.moveTo(x, 494); p.bezierCurveTo(x - 20, 470, x - 6 + f, 452, x + f, 438); p.bezierCurveTo(x + 8 + f, 452, x + 20, 470, x, 494); }, YEL, 3); c.globalAlpha = 1; }
      line(c, [[380, 572], [1030, 572]], GREY, 5);
    } else {
      txt(c, 'operatörün düzeltmesi', 330, 120, 34, { al: 'left', col: WHITE }); txt(c, 'makinenin ayarı', 330, 330, 34, { al: 'left', col: WHITE });
      const A = prog(v, 0.5, 1.7), B = prog(v, 0.5, 5.0), late = v > 1.7;
      for (const [y, p, col] of [[170, A, SKY], [380, B, ORANGE]]) { box(c, 330, y - 22, 780, 44, 22, '#0b111a', 5, GREY); box(c, 330, y - 22, Math.max(44, 780 * p), 44, 22, col, 5); }
      const tx = 330 + 780 * B; // dönen tabla
      at(c, tx, 380, v * 2, 1, 1, () => { disc(c, 0, 0, 40, '#5d7290', 6); for (let i = 0; i < 3; i++) at(c, 0, 0, i * TAU / 3, 1, 1, () => disc(c, 0, -20, 9, INK, 0)); });
      at(c, 330 + 780 * A, 170, 0, 1, 1, () => { box(c, -42, -34, 84, 68, 10, WHITE, 6); txt(c, '⏎', 0, 16, 44, { col: INK, mono: true }); });
      if (late) { const k = ease(v, 1.7, 2.2); c.globalAlpha = k; c.setLineDash([14, 12]); line(c, [[tx, 380], [1110, 380]], RED, 6); c.setLineDash([]); line(c, [[1110, 200], [1110, 480]], RED, 8); txt(c, 'ışın burada başladı', 1092, 480, 30, { al: 'right', col: RED }); c.globalAlpha = 1; }
      if (v > 3.9) { const k = ease(v, 3.9, 4.5); at(c, 720, 540, 0, k, k, () => { box(c, -54, -26, 108, 70, 10, RAISE, 6); c.beginPath(); c.arc(30, -26, 34, Math.PI, TAU); c.lineWidth = 12; c.strokeStyle = GREY; c.stroke(); txt(c, 'donanım kilidi yok', 84, 22, 32, { al: 'left', col: GREY }); }); }
    }
  } },

// ───────────────────────────── iki robot, iki cetvel, bir gezegen
MCO_01: {
  wipe: ORANGE, shock: P => P.w(1, 8), hits: P => [[P.a + 3.1, 20]], flash: P => [P.a + 3.1],
  sfx: P => [[P.a + 0.2, 'whoosh', 1], [P.a + 1.4, 'riser', 1], [P.a + 3.1, 'boom', 0.8], [P.b + 0.2, 'blip', 1], [P.b + 1.3, 'blip2', 1], [P.b + 2.3, 'blip', 1], [P.b + 2.9, 'blip2', 1], [P.w(1, 5), 'boing', 1], [P.w(1, 8), 'crash', 0.7]],
  draw(c, t, P) {
    const u = t - P.a, v = t - P.b;
    if (t < P.b) {
      bg(c, '#0c1020', '#2a1230'); stars(c, t);
      disc(c, 820, 860, 480, '#d9603a', 8); c.save(); c.beginPath(); c.arc(820, 860, 476, 0, TAU); c.clip(); c.fillStyle = '#b84727'; for (let i = 0; i < 7; i++) { c.beginPath(); c.ellipse(500 + i * 110, 470 + hash(i) * 190, 40 + hash(i + 2) * 40, 18, 0.1, 0, TAU); c.fill(); } c.fillStyle = 'rgba(255,200,150,.25)'; c.beginPath(); c.arc(820, 900, 476, 0, TAU); c.fill(); c.restore();
      eyes(c, 820, 520, 60, 42, { lx: key(u, [[0, 0.8], [2, 0.2], [3, -0.3]]), ly: -0.7, wide: prog(u, 2, 3), mood: u > 1.8 ? -1 : 0 }); mouth(c, 820, 590, 30, u > 2.2 ? 0.9 : 0.2);
      const q = prog(u, 0, 3.1), x = lerp(1250, 700, q), y = 90 + Math.pow(q, 1.7) * 330, hot = prog(u, 1.5, 3);
      if (u < 3.1) { for (let k = 0; k < 16; k++) { const z = k / 16; c.globalAlpha = hot * (1 - z); disc(c, x + z * 250, y - z * 170 + noise1(u * 20 + k) * 16, 40 * (1 - z) + 6, [YEL, ORANGE, RED][k % 3], 0); } c.globalAlpha = 1;
        at(c, x, y, -0.5 + Math.sin(u * (6 + hot * 30)) * 0.1, 1, 1, () => { for (const k of [-1, 1]) { box(c, k * 112 - 62, -26, 124, 52, 4, '#3b62b8', 5); for (let i = -1; i < 2; i++) line(c, [[k * 112 + i * 30, -26], [k * 112 + i * 30, 26]], INK, 3); } box(c, -50, -52, 100, 104, 16, YEL, 6); eyes(c, 0, -10, 22, 16, { lx: -0.4, ly: 0.5, wide: hot, mood: hot > 0.3 ? -1 : 0 }); mouth(c, 0, 26, 14, hot > 0.3 ? 0.8 : 0.15); line(c, [[0, -52], [0, -86]], INK, 6); disc(c, 0, -92, 12, RED, 4); });
        if (u < 1.5) { at(c, x - 120, y - 70, 0, pop(u, 0.3), undefined, () => { cloud(c, 0, 0, 0.9, WHITE); txt(c, 'Merhaba!', 0, 8, 34, { col: INK }); }); } }
      else { star(c, 700, 420, 190 * pop(u, 3.1, 12, 6) * (1 - prog(u, 3.5, 4.6)), 14, 0.62, u, YEL, 7); puff(c, 700, 420, u, 3.1, 240, '#e8b79a', 1.4); burst(c, 700, 420, u, 3.1, { n: 26, speed: 800, life: 1.6, r: 20 }); at(c, 1010, 170, 0, pop(u, 3.7), undefined, () => { txt(c, 'sinyal yok', 0, 0, 54, { col: RED, st: INK, lw: 12 }); }); }
    } else {
      bg(c, '#2c4a6e', '#1a2b42'); ground(c, 580, '#3a4f6f');
      for (const k of [-1, 1]) { const x = 700 + k * 270, me = k < 0, talkk = Math.floor(v * 1.4) % 2 === (me ? 0 : 1), j = talkk ? Math.abs(Math.sin(v * 12)) : 0, ang = P.w(1, 8) < t;
        at(c, x, 580 - (ang ? Math.abs(Math.sin(v * 16)) * 16 : 0), ang ? k * -0.08 : 0, 1, 1, () => { shadow(c, 0, 4, 110); const col = me ? ORANGE : SKY; for (const q of [-1, 1]) box(c, q * 46 - 20, -52, 40, 52, 8, GREY, 5); box(c, -100, -230, 200, 184, 24, col, 7); box(c, -84, -360, 168, 126, 30, col, 7); line(c, [[0, -360], [0, -396]], INK, 7); disc(c, 0, -404, 14, talkk ? YEL : RED, 5); box(c, -66, -336, 132, 78, 16, '#0d1522', 5); eyes(c, 0, -304, 30, 19, { lx: -k * 0.7, mood: ang ? 1 : 0, blink: blinkAt(t, k + 2) }); box(c, -34, -268 + 0, 68, 10 + j * 22, 5, INK, 0); txt(c, me ? 'lbf·s' : 'N·s', 0, -120, 46, { col: WHITE, st: INK, lw: 9 });
          at(c, -k * 128, -150, -k * (0.5 + Math.sin(v * 5) * 0.12), 1, 1, () => { box(c, -22, -130, 44, 190, 4, me ? YEL : CREAM, 5); for (let i = 0; i < 8; i++) line(c, [[-22, -118 + i * (me ? 34 : 21)], [-4, -118 + i * (me ? 34 : 21)]], INK, 4); }); disc(c, -k * 118, -150, 22, GREY, 6); });
        if (talkk) at(c, x - k * 20, 110, 0, 1, 1, () => { cloud(c, 0, 0, 1.15, WHITE); txt(c, '4,45', 0, 14, 52, { col: me ? '#b65a00' : '#1c6ea4' , mono: true }); }); }
      const q = (v * 0.9) % 1; at(c, lerp(510, 890, q), 420 - Math.sin(q * Math.PI) * 70, v * 5, 1, 1, () => { box(c, -34, -26, 68, 52, 6, CREAM, 5); poly(c, [[-34, -26], [0, 6], [34, -26]], null, 4, false); });
      if (t > P.w(1, 5)) { const k = pop(t, P.w(1, 5), 16, 7); at(c, 700, 250, Math.sin(v * 3) * 0.06, k, k, () => txt(c, '≠', 0, 50, 170, { col: RED, st: CREAM, lw: 20 })); }
    }
  } },

// ───────────────────────────── ölü kod mezardan kalkıyor
KNIGHT_01: {
  wipe: GREEN, shock: P => P.w(1, 8), hits: P => [[P.w(1, 8), 20]], flash: P => [P.w(1, 8)],
  sfx: P => [[P.a + 0.1, 'coin', 1], [P.a + 0.8, 'coin', 1], [P.a + 1.5, 'coin', 1], [P.a + 2.2, 'slide', 1], [P.b + 0.3, 'pop', 1], [P.b + 0.6, 'pop', 1], [P.b + 0.9, 'pop', 1], [P.b + 1.2, 'pop', 1], [P.w(1, 5), 'tickloud', 1], [P.w(1, 8), 'boom', 0.8], [P.w(1, 11), 'coin', 1], [P.w(1, 12), 'coin', 1]],
  draw(c, t, P) {
    const u = t - P.a, v = t - P.b;
    if (t < P.b) { bg(c, '#123a2c', '#0c2019'); rays(c, 700, 560, 16, u * 0.25, 'rgba(255,192,0,.07)');
      for (let i = 0; i < 46; i++) { const q = (u * 0.75 + hash(i)) % 1, a = -Math.PI / 2 + (hash(i + 3) - 0.5) * 1.5, x = 700 + Math.cos(a) * 620 * q, y = 560 + Math.sin(a) * 760 * q + 560 * q * q; at(c, x, y, u * 4 + i, 1, Math.cos(u * 7 + i), () => { box(c, -36, -20, 72, 40, 5, i % 3 ? '#6fd08c' : YEL, 4); txt(c, '$', 0, 13, 34, { col: INK }); }); }
      box(c, 600, 520, 200, 80, 14, RAISE, 7); oval(c, 700, 524, 96, 18, INK, 0);
      const n = Math.round(440 * E.inOutCubic(prog(u, 0, 2.6))); at(c, 590, 250, 0, 1 + Math.abs(Math.sin(u * 14)) * 0.03, undefined, () => { txt(c, `−${n} milyon $`, 0, 0, 104, { col: WHITE, st: INK, lw: 22 }); });
      at(c, 1130, 130, 0, 1, 1, () => { disc(c, 0, 0, 74, CREAM, 8); line(c, [[0, 0], [Math.sin(u * 9) * 46, -Math.cos(u * 9) * 46]], INK, 8); line(c, [[0, 0], [Math.sin(u * 1.2) * 32, -Math.cos(u * 1.2) * 32]], RED, 8); txt(c, '45 dk', 0, 124, 40, { col: YEL }); });
    } else { const Z = P.w(1, 8), z = t - Z, up = z > 0 ? E.outBack(clamp(z / 0.6)) : 0; bg(c, z > 0 ? '#3a1226' : '#1a2238', '#0f1722'); stars(c, t, 40); disc(c, 1080, 130, 62, '#f3e9c6', 6);
      ground(c, 560, '#26351f');
      for (let i = 0; i < 7; i++) { const k = pop(t, P.b + 0.25 + i * 0.16, 16, 7); server(c, 350 + i * 92, 470, 0.62 * k, SKY, { lx: z > 0 ? 0.9 : 0, ly: 0.1, wide: z > 0 ? 1 : 0, mood: z > 0 ? -1 : 0, open: z > 0 ? 0.7 : 0, blink: blinkAt(t, i) }); if (v > 0.6 + i * 0.16) txt(c, '✓', 350 + i * 92, 334, 40, { col: GREEN, st: INK, lw: 8 }); }
      // mezar ve 8. sunucu
      inked(c, p => p.ellipse(1060, 590, 170, 36, 0, 0, TAU), '#15100c', 6);
      const gy = 590 - up * 120 + (up ? Math.sin(t * 5) * 6 : 0);
      c.save(); c.beginPath(); c.rect(760, 0, 560, 592); c.clip(); at(c, 1060, gy, up ? Math.sin(t * 4) * 0.07 : 0, 1.25, 1.25, () => { server(c, 0, 110, 1, '#86a860', { led: RED, lx: -0.6, ly: 0, mood: 1, wide: up, open: up * (0.5 + 0.4 * Math.abs(Math.sin(t * 10))), smile: -0.2 }); for (const k of [-1, 1]) { const a = up * (1.1 + Math.sin(t * 6 + k) * 0.2); line(c, [[k * 56, -20], [k * (56 + 62), -20 - 60 * a]], INK, 26); line(c, [[k * 56, -20], [k * (56 + 62), -20 - 60 * a]], '#86a860', 16); } box(c, -60, -88, 46, 26, 4, '#c9b48a', 4); }); c.restore();
      for (let i = 0; i < 9; i++) disc(c, 920 + i * 35, 600 + (i % 2) * 8, 24, '#4a3524', 5);
      const fl = t - P.w(1, 5); if (fl > 0) at(c, 800, 560, Math.sin(t * 6) * 0.06, pop(t, P.w(1, 5), 15, 6), undefined, () => { line(c, [[0, 0], [0, -190]], INK, 12); poly(c, [[4, -190], [116 + Math.sin(t * 9) * 8, -166], [4, -120]], YEL, 6); txt(c, 'bayrak', 48, -146, 24, { col: INK }); });
      if (z > 0) { puff(c, 1060, 560, t, Z, 220, '#6b5138', 1.1); for (let i = 0; i < 16; i++) { const q = ((t - Z) * 0.9 + hash(i)) % 1; if (z > 1.2) at(c, 1060 + (hash(i + 2) - 0.5) * 520 * q, 400 - q * 420, t * 5 + i, 1, Math.cos(t * 8 + i), () => { box(c, -30, -17, 60, 34, 4, '#6fd08c', 4); txt(c, '$', 0, 11, 28, { col: INK }); }); } if (z > 1.2) at(c, 830, 190, -0.08, pop(t, Z + 1.2, 17, 7), undefined, () => { cloud(c, 0, 0, 1.5, WHITE); txt(c, 'AL! SAT! AL!', 0, 12, 42, { col: RED }); }); }
    }
  } },

// ───────────────────────────── ciddi: radar ve kayan pencere
PATRIOT_01: {
  wipe: '#172131', sfx: P => [[P.a + 0.2, 'hum', 1], [P.a + 1, 'ping', 1], [P.a + 2.2, 'ping', 1], [P.a + 3.4, 'ping', 1], [P.b + 0.5, 'tickloud', 1], [P.b + 3.2, 'low', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b; bg(c, '#0b1620', '#12261f');
    if (t < P.b) { const X = 720, Y = 310, R = 250; disc(c, X, Y, R, '#0d2a20', 7, '#2e7d5b'); for (const r of [80, 160]) { c.beginPath(); c.arc(X, Y, r, 0, TAU); c.lineWidth = 2; c.strokeStyle = 'rgba(80,220,150,.4)'; c.stroke(); } line(c, [[X - R, Y], [X + R, Y]], 'rgba(80,220,150,.3)', 2); line(c, [[X, Y - R], [X, Y + R]], 'rgba(80,220,150,.3)', 2);
      const a = u * 2.2; for (let k = 0; k < 22; k++) { c.globalAlpha = 0.28 * (1 - k / 22); c.fillStyle = '#50dc96'; c.beginPath(); c.moveTo(X, Y); c.arc(X, Y, R - 4, a - 0.035 * (k + 1), a - 0.035 * k); c.fill(); } c.globalAlpha = 1;
      const q = prog(u, 0.2, 5), bx = lerp(X + 190, X - 60, q), by = lerp(Y - 150, Y + 110, q); disc(c, bx, by, 9, RED, 0); for (let k = 1; k < 7; k++) { c.globalAlpha = 0.5 - k * 0.07; disc(c, bx + k * 13, by - k * 13.6, 5, RED, 0); } c.globalAlpha = 1;
      const g = 1 - ease(u, 1.6, 3.2) * 0; const dx = 95 * ease(u, 1.6, 4.2); c.setLineDash([10, 8]); box(c, bx + dx - 40, by - dx * 0.9 - 40, 80, 80, 4, null, 4, YEL); c.setLineDash([]); if (u > 2) txt(c, 'arama penceresi', bx + dx + 52, by - dx * 0.9 + 8, 26, { al: 'left', col: YEL }); txt(c, 'füze', bx - 20, by + 40, 26, { al: 'right', col: RED }); }
    else { const h = 100 * E.inOutCubic(prog(v, 0.3, 5.4)), e = 0.3433 * h / 100; txt(c, '1/10 = 0.0001100110011001100…', 720, 120, 46, { col: WHITE, mono: true }); const cut = ease(v, 0.8, 1.4); line(c, [[1010, 78], [1010, 78 + 62 * cut]], RED, 6); if (cut > 0.9) txt(c, 'kesilir', 1030, 168, 28, { al: 'left', col: RED });
      for (const [x, col, off, lab] of [[500, GREEN, 0, 'gerçek saat'], [920, RED, e, 'sistem saati']]) { disc(c, x, 340, 112, '#eef2f7', 7); for (let i = 0; i < 12; i++) at(c, x, 340, i * TAU / 12, 1, 1, () => line(c, [[0, -98], [0, -86]], INK, 5)); const a = h * 0.35 - off * 3.4; line(c, [[x, 340], [x + Math.sin(a) * 84, 340 - Math.cos(a) * 84]], col, 9); disc(c, x, 340, 9, INK, 0); txt(c, lab, x, 496, 32, { col: WHITE }); }
      txt(c, 'açı farkı büyütülmüştür', 710, 215, 24, { col: GREY }); txt(c, `${Math.round(h)} saat açık`, 500, 560, 38, { col: GREY, mono: true }); txt(c, `${e.toFixed(2)} sn kayma`, 920, 560, 38, { col: RED, mono: true }); }
  } },

// ───────────────────────────── sınıfta Pentium
PENTIUM_01: {
  wipe: SKY, shock: P => P.w(1, 10), hits: P => [[P.w(1, 10), 12]],
  sfx: P => [[P.a + 0.3, 'type', 1], [P.a + 1.6, 'ding', 1], [P.a + 2.4, 'boing', 1], [P.b + 0.3, 'pop', 1], [P.b + 0.8, 'pop', 1], [P.b + 1.3, 'pop', 1], [P.w(1, 6), 'slide', 1], [P.w(1, 10), 'crash', 0.6]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b;
    const chip = (x, y, s, o = {}) => at(c, x, y, o.rot ?? 0, s, s, () => { for (let i = 0; i < 5; i++) for (const k of [-1, 1]) { box(c, k * 100 - 14, -78 + i * 36, 28, 14, 3, YEL, 4); } box(c, -96, -96, 192, 192, 18, '#3d4a63', 7); box(c, -74, -74, 148, 148, 10, '#56668a', 4); eyes(c, 0, -18, 32, 24, o); mouth(c, 0, 38, 24, o.open ?? 0, { smile: o.smile ?? 0.6 }); poly(c, [[-64, -104], [0, -132], [64, -104], [0, -78]], INK, 4); line(c, [[44, -108], [54, -70]], YEL, 5); disc(c, 54, -64, 8, YEL, 3); });
    if (t < P.b) { bg(c, '#e0a95e', '#b87c3c'); box(c, 380, 60, 800, 400, 10, '#1f5a44', 14, '#7a4a22'); const s = '4195835 ÷ 3145727'; txt(c, s.slice(0, Math.floor(u * 18)), 780, 180, 56, { col: WHITE, mono: true }); const ans = '= 1.333739…'; txt(c, ans.slice(0, Math.max(0, Math.floor((u - 1) * 12))), 780, 290, 66, { col: YEL, mono: true });
      if (u > 2.3) { const k = pop(u, 2.3, 16, 7); at(c, 960, 320, -0.06, k, k, () => { line(c, [[-250, -50], [130, -20]], RED, 14); txt(c, 'doğrusu 1.333820…', -70, 70, 42, { col: PINK, mono: true }); }); }
      ground(c, 570, '#8a5a2b'); chip(480, 500, 1.02, { lx: u > 2.3 ? 0.2 : 0.8, ly: -0.4, wide: u > 2.3 ? 1 : 0, mood: u > 2.3 ? -1 : 0, smile: u > 2.3 ? -0.5 : 1, rot: Math.sin(u * 5) * 0.05, blink: blinkAt(t) }); for (let i = 0; i < 3; i++) shirt(c, 780 + i * 160, 650, 0.8, [RED, SKY, PURPLE][i], { up: u > 2.4 ? 0.6 : 0, open: u > 2.4 ? 0.7 + 0.2 * Math.sin(u * 20 + i) : 0, lx: -0.5, ly: -0.5, hair: ['#2c1a10', '#c98a3a', '#111'][i] }); }
    else { bg(c, '#23314b', '#141d2c'); const F = P.w(1, 6) - P.b, holes = [[3, 1], [6, 2], [9, 1], [11, 3], [14, 2]];
      for (let r = 0; r < 5; r++) for (let i = 0; i < 16; i++) { const h = holes.some(([a, b]) => a === i && b === r), k = pop(v, 0.1 + (i + r) * 0.04, 18, 8); at(c, 350 + i * 56, 250 + r * 56, 0, k, k, () => { if (h) { box(c, -24, -24, 48, 48, 8, '#05080d', 5, v > 1 ? RED : INK); } else { box(c, -24, -24, 48, 48, 8, '#5c7bb3', 4); txt(c, ['-2', '-1', '0', '1', '2'][(i * 3 + r) % 5], 0, 11, 26, { col: WHITE, mono: true }); } }); }
      // zıplayan sayı, son deliğe düşer
      const hop = Math.min(v, F) / F, n = 7, q = hop * n, i = Math.min(n - 1, Math.floor(q)), f = q - i, xs = [350, 406, 462, 574, 630, 742, 910, 966], x = lerp(xs[i], xs[i + 1], f), drop = Math.max(0, v - F), y = 178 - Math.sin(f * Math.PI) * 120 * (drop ? 0 : 1);
      if (drop < 0.9) at(c, drop ? 966 : x, (drop ? 190 + drop * 255 : y), drop * 9, 1 - drop * 0.95, undefined, () => { disc(c, 0, 0, 50, YEL, 6); eyes(c, 0, -10, 18, 14, { lx: 0.6, wide: drop ? 1 : 0, mood: drop ? -1 : 0 }); mouth(c, 0, 20, 14, drop ? 0.9 : 0.2); });
      const L = P.w(1, 10); if (t > L) { const k = pop(t, L, 15, 6); at(c, 720, 130, Math.sin(v * 8) * 0.03, k, k, () => txt(c, '1.333739  ✗', 0, 20, 84, { col: RED, st: CREAM, lw: 16, mono: true })); } }
  } },

// ───────────────────────────── geveze papağan
HEART_01: {
  wipe: RED, shock: P => P.w(1, 8), hits: P => [[P.w(1, 8), 14]],
  sfx: P => [[P.a + 0.2, 'squawk', 1], [P.a + 1.4, 'squawk', 1], [P.b + 0.3, 'pop', 1], [P.b + 1.0, 'squawk', 0.8], [P.w(1, 8), 'squawk', 1], [P.w(1, 9), 'riser', 0.7], [P.w(1, 10), 'paper', 1], [P.w(1, 11), 'paper', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b, S = P.w(1, 8) - P.b, spill = t < P.b ? 0 : clamp((v - S) / 2.6); bg(c, '#1f6f78', '#0f3a46');
    for (let i = 0; i < 6; i++) at(c, 60 + i * 250, 720, Math.sin(t + i) * 0.04, 1, 1, () => inked(c, p => { p.moveTo(0, 0); p.bezierCurveTo(-90, -190, -40, -330, 20, -400); p.bezierCurveTo(60, -300, 70, -150, 0, 0); }, i % 2 ? '#1a8a6a' : '#157a5e', 5));
    line(c, [[700, 0], [700, 90]], INK, 8); inked(c, p => p.arc(700, 250, 190, 0, TAU), null, 12, YEL);  line(c, [[500, 430], [900, 430]], '#8a5a2b', 24); line(c, [[500, 430], [900, 430]], INK, 2);
    const say = t < P.b ? (Math.abs(Math.sin(u * 9)) * (u > 0.2 && u < 4 ? 1 : 0)) : spill > 0 ? 0.6 + 0.4 * Math.abs(Math.sin(v * 18)) : (v > 1 && v < 1.9 ? Math.abs(Math.sin(v * 12)) : 0), bob = Math.sin(t * 4) * 6 - say * 8;
    at(c, 700, 420 + bob, Math.sin(t * 2.2) * 0.05, 1.1, 1.1, () => { inked(c, p => { p.moveTo(-20, 0); p.lineTo(-40, 120); p.lineTo(0, 100); p.lineTo(40, 124); p.lineTo(20, 0); }, SKY, 5); inked(c, p => p.ellipse(0, -80, 92, 112, 0, 0, TAU), RED, 7); inked(c, p => p.ellipse(0, -50, 52, 70, 0, 0, TAU), YEL, 4);
      const fl = spill > 0 || u < 1 ? Math.sin(t * 22) * 0.5 : 0.05; for (const k of [-1, 1]) at(c, k * 76, -110, k * (-0.3 - fl), k, 1, () => inked(c, p => { p.moveTo(0, 0); p.bezierCurveTo(60, 10, 70, 90, 30, 130); p.bezierCurveTo(10, 110, -10, 60, 0, 0); }, SKY, 5));
      eyes(c, 0, -134, 36, 27, { lx: spill > 0 ? Math.sin(v * 9) : 0.2, wide: say * 0.8, blink: blinkAt(t, 2) }); at(c, 0, -104, 0, 1, 1, () => { inked(c, p => { p.moveTo(-32, 6 + say * 14); p.quadraticCurveTo(0, 44 + say * 34, 32, 6 + say * 14); p.closePath(); }, '#333a45', 5); inked(c, p => { p.moveTo(-36, 0); p.bezierCurveTo(-30, -34, 30, -34, 36, 0); p.bezierCurveTo(20, 6, 10, 34 - say * 8, 0, 42 - say * 8); p.bezierCurveTo(-10, 34 - say * 8, -20, 6, -36, 0); }, '#4b5563', 5); }); for (let i = 0; i < 3; i++) at(c, (i - 1) * 16, -190, (i - 1) * 0.3 + Math.sin(t * 6) * 0.08, 1, 1, () => oval(c, 0, -22, 10, 32, [YEL, ORANGE, YEL][i], 4)); });
    const bub = (x, y, s, a, b, col) => at(c, x, y, 0, s, s, () => { cloud(c, 0, 0, 1.55, WHITE); txt(c, a, 0, b ? -8 : 10, 46, { col: INK }); if (b) txt(c, b, 0, 34, 30, { col }); });
    if (t < P.b) { const w = ['kuş', 'parola?', 'anahtar?', 'kuş!'][Math.floor(u * 1.1) % 4]; if (u < 4.4) bub(1030, 190, pop((u * 1.1) % 1, 0, 16, 8), w); }
    else { if (v < S + 0.3) { bub(420, 160, pop(v, 0.25, 15, 7), '“KUŞ”', v > 1.6 ? '64 000 harf' : '3 harf', v > 1.6 ? RED : '#1c6ea4'); }
      if (v > 1 && v < S) bub(1030, 170, pop(v, 1, 15, 7), '“KUŞ”');
      if (spill > 0) { const n = 15, items = ['KUŞ', 'parola=••••', 'oturum=8f2c', 'anahtar=••••', 'kart=••••', 'çerez=a91', 'e-posta=••']; // kâğıt rulo
        const L = 900 * E.outCubic(spill), pts = []; for (let k = 0; k <= 60; k++) { const d = L * k / 60, sway = Math.sin(d * 0.012 - v * 4) * (20 + d * 0.06); pts.push([742 + d * 0.62, 344 + d * 0.28 + sway]); }
        c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.lineJoin = 'round'; c.lineCap = 'butt'; c.strokeStyle = INK; c.lineWidth = 74; c.stroke(); c.strokeStyle = CREAM; c.lineWidth = 62; c.stroke();
        items.forEach((s, i) => { const k = Math.floor((i + 0.55) * 60 / items.length); if (k * L / 60 < 30 || !pts[k + 1]) return; at(c, pts[k][0], pts[k][1], Math.atan2(pts[k + 1][1] - pts[k][1], pts[k + 1][0] - pts[k][0]), L / 900, undefined, () => txt(c, s, 0, 9, 24, { col: i ? '#b62a17' : INK, mono: true })); });
        for (let i = 0; i < 14; i++) { const q = (v * 0.8 + hash(i)) % 1; at(c, 760 + hash(i + 4) * 480 * q, 320 - 260 * q * (0.4 + hash(i + 1)) + 300 * q * q, v * 3 + i, 1 - q * 0.4, undefined, () => { disc(c, 0, 0, 22, YEL, 4); disc(c, 0, 0, 8, INK, 0); box(c, 18, -6, 44, 12, 3, YEL, 4); box(c, 44, 4, 10, 16, 2, YEL, 3); }); } } } }
},

// ───────────────────────────── 99 -> 00, bıyık ve fötr
Y2K_01: {
  wipe: PURPLE, shock: P => P.w(1, 5), hits: P => [[P.w(1, 5), 16]], flash: P => [P.w(1, 5)],
  doc: (t, P) => ({ moust: pop(t, P.w(1, 10), 13, 6) * 0.95, hat: pop(t, P.w(1, 10) + 0.25, 13, 6) * 0.95 }),
  sfx: P => [[P.a + 0.2, 'firework', 1], [P.a + 1.0, 'firework', 0.8], [P.a + 1.8, 'firework', 1], [P.a + 2.7, 'firework', 0.8], [P.b + 0.6, 'tick', 1], [P.b + 1.6, 'tick', 1], [P.b + 2.6, 'tick', 1], [P.w(1, 5), 'clunk', 1], [P.w(1, 10), 'pop', 1], [P.w(1, 10) + 0.25, 'pop', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b;
    if (t < P.b) { bg(c, '#141a3c', '#3a1d55'); stars(c, t, 60); for (let k = 0; k < 7; k++) { const t0 = 0.15 + k * 0.6, x = 380 + hash(k) * 800, y = 110 + hash(k + 4) * 190, f = u - t0; if (f > -0.4 && f < 0) line(c, [[x, y + 420 * -f * 2.5], [x, y + 420 * -f * 2.5 + 40]], YEL, 5); if (f > 0 && f < 1.3) for (let i = 0; i < 22; i++) { const a = i / 22 * TAU, r = 190 * E.outCubic(clamp(f / 1.1)); c.globalAlpha = 1 - f / 1.3; line(c, [[x + Math.cos(a) * r * 0.75, y + Math.sin(a) * r * 0.75 + f * 30], [x + Math.cos(a) * r, y + Math.sin(a) * r + f * 34]], [YEL, RED, SKY, GREEN, PINK][k % 5], 6); c.globalAlpha = 1; } }
      for (let i = 0; i < 12; i++) { const h = 110 + hash(i + 20) * 190; box(c, 250 + i * 90, 600 - h, 84, h + 10, 0, '#1b1430', 5); for (let j = 0; j < 10; j++) if (hash(i * 9 + j) > 0.45) { c.fillStyle = YEL; c.fillRect(264 + i * 90 + (j % 2) * 34, 614 - h + Math.floor(j / 2) * 34, 18, 18); } } ground(c, 600, '#241a3e');
      for (let i = 0; i < 4; i++) { const nerd = i === 2; shirt(c, 470 + i * 170, 616, 1.05, [RED, GREEN, SKY, ORANGE][i], { up: nerd ? 0.2 : 0.5 + 0.5 * Math.abs(Math.sin(u * 5 + i)), lx: nerd ? -0.8 : 0, ly: nerd ? 0.8 : -0.9, open: nerd ? 0 : 0.6, smile: nerd ? -0.6 : 1, wide: nerd ? 1 : 0 }); if (nerd) at(c, 470 + i * 170 - 66, 540, 0, 1, 1, () => { disc(c, 0, 0, 30, CREAM, 5); line(c, [[0, 0], [0, -18]], INK, 5); line(c, [[0, 0], [Math.sin(u * 6) * 16, -Math.cos(u * 6) * 16]], RED, 4); }); } }
    else { const R = P.w(1, 5), after = t > R, sep = ease(t, R, R + 1.2); bg(c, '#2c2450', '#171331');
      at(c, 730, 300, 0, 1 + wobble(t - R, 26, 9) * 0.05 * (after ? 1 : 0), undefined, () => { box(c, -400, -170, 800, 320, 30, '#5b3f2a', 10); box(c, -370, -140, 740, 260, 18, INK, 6);
        ['1', '9'].forEach((d, i) => { box(c, -350 + i * 178, -124, 164, 228, 12, '#252c3a', 5); txt(c, after ? '?' : d, -268 + i * 178, 48, 180, { col: after ? RED : GREY, mono: true }); });
        for (let i = 0; i < 2; i++) { const x = 6 + i * 178; c.save(); c.beginPath(); c.roundRect(x, -124, 164, 228, 12); c.clip(); c.fillStyle = CREAM; c.fillRect(x, -124, 164, 228); const tick = after ? 0 : wobble((v % 1), 30, 10) * 6, roll = after ? E.outBack(clamp((t - R) / 0.45)) : 0; txt(c, '9', x + 82, 48 - roll * 228 + tick, 180, { col: INK, mono: true }); txt(c, '0', x + 82, 48 + 228 - roll * 228, 180, { col: '#b62a17', mono: true }); c.restore(); box(c, x, -124, 164, 228, 12, null, 6); } });
      if (t > P.w(1, 9)) { for (const [k, y, col] of [[-1, '1900', '#c9a46a'], [1, '2000', SKY]]) { const s = pop(t, P.w(1, 9) + (k > 0 ? 0.5 : 0), 14, 6); at(c, 730 + k * 240, 520, k * 0.05 + Math.sin(t * 4 + k) * 0.04, s, s, () => { poly(c, [[-k * 130, -44], [k * 90, -44], [k * 140, 0], [k * 90, 44], [-k * 130, 44]], col, 7); txt(c, y + '?', -k * 6, 20, 58, { col: INK, mono: true }); }); } }
      if (sep > 0.01) { c.save(); c.globalCompositeOperation = 'color'; c.globalAlpha = sep * 0.45; c.fillStyle = '#b98a4a'; c.fillRect(0, 0, 1280, 720); c.restore(); } }
  } },

// ───────────────────────────── kum saati ve 1901 tüneli
Y2038_01: {
  wipe: YEL, shock: P => P.w(1, 10), hits: P => [[P.w(1, 10), 20]], flash: P => [P.w(1, 10)],
  doc: (t, P) => ({ hat: pop(t, P.w(1, 11), 13, 6) * 0.95, moust: pop(t, P.w(1, 11) + 0.2, 13, 6) * 0.95 }),
  sfx: P => [[P.a + 0.3, 'tick', 1], [P.a + 1.0, 'tick', 1], [P.a + 1.7, 'tick', 1], [P.a + 2.4, 'tick', 1], [P.b + 0.4, 'riser', 0.6], [P.b + 1, 'tick', 1], [P.b + 2, 'tick', 1], [P.w(1, 10), 'whoosh', 1], [P.w(1, 10), 'boing', 1], [P.w(1, 11), 'clunk', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b, H = P.w(1, 10);
    if (t < P.b) { bg(c, '#e9b84a', '#c98322'); rays(c, 700, 320, 16, u * 0.15, 'rgba(255,255,255,.14)'); ground(c, 590, '#a5671b'); // bekleme odasındaki hasta saat
      box(c, 520, 420, 360, 40, 10, '#7a4a22', 6); box(c, 540, 460, 30, 130, 4, '#7a4a22', 5); box(c, 830, 460, 30, 130, 4, '#7a4a22', 5);
      at(c, 700, 300, Math.sin(u * 2.4) * 0.05, 1, 1, () => { for (const k of [-1, 1]) { line(c, [[k * 60, 118], [k * 70, 170 + Math.sin(u * 5 + k) * 10]], INK, 16); line(c, [[k * 118, 10], [k * 160, 50]], INK, 14); } disc(c, 0, 0, 136, CREAM, 9); for (let i = 0; i < 12; i++) at(c, 0, 0, i * TAU / 12, 1, 1, () => line(c, [[0, -122], [0, -106]], INK, 6)); eyes(c, 0, -10, 36, 25, { lx: Math.sin(u * 1.5), mood: -1 }); mouth(c, 0, 56, 22, 0.1, { smile: -0.4 }); const s = Math.floor(u * 1.4); line(c, [[0, -54], [Math.sin(s) * 40, -54 - Math.cos(s) * 40]], RED, 6); line(c, [[40, 72], [96, 28]], WHITE, 10); disc(c, 98, 26, 10, RED, 3); });
      at(c, 1060, 220, 0.06 + Math.sin(u * 2) * 0.03, pop(u, 0.4), undefined, () => { box(c, -130, -120, 260, 250, 8, WHITE, 6); box(c, -130, -120, 260, 60, 8, RED, 6); txt(c, 'OCAK 2038', 0, -78, 36, { col: WHITE }); txt(c, '19', 0, 92, 150, { col: INK }); if (u > 1.4) { const k = ease(u, 1.4, 1.9); c.beginPath(); c.ellipse(0, 36, 100, 84, -0.1, -1.6, -1.6 + TAU * k); c.lineWidth = 10; c.strokeStyle = RED; c.stroke(); } }); }
    else if (t < H) { bg(c, '#1c2a44', '#0f1722'); const n = clamp(prog(t, P.b + 0.2, H)), on = Math.floor(n * 31) + 1; txt(c, '2038-01-19 03:14:0' + Math.min(7, Math.floor(n * 7.99)), 720, 150, 62, { col: n > 0.9 ? RED : WHITE, mono: true });
      at(c, 720, 350, Math.sin(v * 40) * 0.012 * n, 1, 1, () => { for (let i = 0; i < 32; i++) { const x = -464 + (i % 16) * 60, y = -70 + Math.floor(i / 16) * 108, sg = i === 0, f = sg ? 0 : i <= on ? 1 : 0, k = f ? 1 + 0.2 * Math.exp(-(n * 31 - i) * 2) : 1; at(c, x + 26, y + 40, 0, k, k, () => { box(c, -26, -40, 52, 84, 8, sg ? '#3a1a22' : f ? YEL : RAISE, 5); txt(c, f ? '1' : '0', 0, 18, 46, { col: f ? INK : GREY, mono: true }); }); } txt(c, 'işaret biti', -438, -100, 25, { col: RED }); }); txt(c, '2 147 483 647', 720, 560, 52, { col: GREY, mono: true }); }
    else { const z = t - H; bg(c, '#3a2a14', '#150e06'); for (let i = 18; i > 0; i--) { const q = ((i / 18) + z * 0.9) % 1, r = 40 * Math.pow(26, q); c.save(); c.translate(720, 320); c.rotate(q * 2.4 + z * 0.5); c.lineWidth = 6 + q * 26; c.strokeStyle = `rgba(${200 + q * 40},${150 + q * 30},80,${0.25 + 0.5 * q})`; c.strokeRect(-r, -r * 0.7, r * 2, r * 1.4); c.restore(); }
      for (let i = 0; i < 12; i++) { const q = (z * 0.7 + hash(i)) % 1, a = i * 2.4 + z, r = 620 * (1 - q); at(c, 720 + Math.cos(a) * r, 320 + Math.sin(a) * r * 0.7, z * 4 + i, 0.4 + (1 - q) * 0.7, undefined, () => { if (i % 3 === 0) { disc(c, 0, 0, 34, CREAM, 5); line(c, [[0, 0], [0, -20]], INK, 5); line(c, [[0, 0], [14, 8]], INK, 5); } else txt(c, i % 2 ? '1' : '0', 0, 24, 66, { col: YEL, st: INK, lw: 10, mono: true }); }); }
      const k = pop(t, P.w(1, 11) - 0.05, 14, 6); at(c, 720, 320, -0.04, k, k, () => { box(c, -260, -110, 520, 210, 16, '#e8d3a2', 9); txt(c, '1901', 0, 42, 150, { col: '#5a3414' }); txt(c, '13 Aralık, 20:45:52', 0, 84, 30, { col: '#8a5a2b', mono: true }); }); if (k > 0.1) txt(c, '−2 147 483 648', 720, 560, 52, { col: RED, mono: true, st: INK, lw: 10 }); }
  } },

// ───────────────────────────── mavi domino ve olmayan sandalye
CROWD_01: {
  wipe: '#2459a8', shock: P => P.w(1, 8), hits: P => [[P.w(1, 8) + 0.35, 22]],
  sfx: P => [[P.a + 0.3, 'domino', 1], [P.a + 1.4, 'domino', 1], [P.a + 2.5, 'domino', 1], [P.b + 0.2, 'tune', 1], [P.w(1, 3), 'pop', 1], [P.w(1, 6), 'slide', 1], [P.w(1, 8) + 0.35, 'crash', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b;
    if (t < P.b) { bg(c, '#20304a', '#0f1722'); const wave = u * 4.6 - 1; for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) { const d = i + r * 0.6, f = clamp(wave - d), tip = E.outBack(f), x = 340 + i * 108, y = 110 + r * 136; at(c, x, y + 46, tip * 0.16 + (f > 0 && f < 1 ? Math.sin(u * 40) * 0.04 : 0), 1, 1, () => { box(c, -10, -8, 20, 26, 0, GREY, 4); box(c, -28, 14, 56, 10, 4, GREY, 4); box(c, -48, -84, 96, 78, 8, INK, 5); box(c, -41, -77, 82, 64, 4, f > 0.3 ? '#1f6ad1' : '#bfe5c8', 0); if (f > 0.3) { txt(c, ':(', -10, -34, 34, { col: WHITE }); } else { eyes(c, 0, -52, 15, 10, { lx: 0.4, wide: clamp(wave - d + 1.5) * 1, blink: blinkAt(t, i + r * 9) }); mouth(c, 0, -32, 9, clamp(wave - d + 1.2) * 0.7); } }); }
      at(c, 1120, 100, 0.06, pop(u, 1.6, 14, 6), undefined, () => { box(c, -150, -56, 300, 112, 12, YEL, 7); txt(c, `${(8.5 * prog(u, 1.6, 3.4)).toFixed(1)} milyon`, 0, 20, 52, { col: INK }); }); }
    else { bg(c, '#8c3a56', '#56203a'); ground(c, 520, '#6d2c48'); const F = P.w(1, 8); rays(c, 720, 250, 14, v * 0.1, 'rgba(255,255,255,.05)');
      for (let i = 0; i < 21; i++) { const x = 330 + (i % 11) * 82 + (i > 10 ? 40 : 0), y = i > 10 ? 560 : 420, gone = i === 20; if (gone) { c.setLineDash([9, 8]); box(c, x - 26, y - 64, 52, 64, 6, null, 5, 'rgba(255,255,255,.55)'); c.setLineDash([]); continue; } box(c, x - 26, y - 70, 52, 60, 8, YEL, 5); box(c, x - 30, y - 16, 60, 18, 5, ORANGE, 5); for (const k of [-1, 1]) line(c, [[x + k * 22, y], [x + k * 22, y + 24]], INK, 7);
        const s = pop(v, 0.2 + i * 0.07, 16, 7); if (s > 0.02) at(c, x, y - 14, Math.sin(v * 6 + i) * 0.05, 0.42 * s, undefined, () => shirt(c, 0, 0, 1, [SKY, GREEN, PURPLE, PINK][i % 4], { blink: blinkAt(t, i), lx: t > F ? 0.6 : 0, ly: t > F ? 0.6 : 0, wide: t > F ? 1 : 0, open: t > F ? 0.6 : 0 })); }
      txt(c, '21 sandalye bekleniyor', 560, 110, 40, { col: WHITE, st: INK, lw: 9 }); if (t > P.w(1, 3)) at(c, 1040, 100, 0, pop(t, P.w(1, 3), 15, 6), undefined, () => txt(c, '20 geldi', 0, 10, 56, { col: YEL, st: INK, lw: 12 }));
      const X = 330 + 9 * 82 + 40, fall = Math.max(0, t - F - 0.35), x = key(t, [[P.w(1, 5) - 0.2, 1400], [F - 0.3, X + 10, E.outCubic]]), sit = ease(t, F - 0.1, F + 0.3, E.inCubic);
      if (t > P.w(1, 5) - 0.2) { const hole = pop(t, F + 0.3, 14, 8); if (hole > 0.02) oval(c, X, 590, 90 * hole, 24 * hole, '#120812', 6); c.save(); if (fall > 0) { c.beginPath(); c.rect(0, 0, 1280, 596); c.clip(); } at(c, x, 590 + sit * 8 + fall * fall * 900, fall * 1.2 + sit * -0.2, 1.05, undefined, () => { shirt(c, 0, 0, 1, RED, { lx: -0.6, wide: sit, open: sit * 0.9, up: sit, hair: '#1b1b1b', smile: 0.8 }); box(c, -44, -196, 88, 22, 8, INK, 4); txt(c, 'SÜRÜCÜ', 0, -70, 18, { col: WHITE }); }); c.restore(); puff(c, X, 580, t, F + 0.4, 130); if (fall > 0.2) at(c, X - 40, 300, -0.08, pop(t, F + 0.55, 16, 7), undefined, () => txt(c, 'TUMP!', 0, 0, 92, { col: YEL, st: INK, lw: 18 })); } }
  } },

// ───────────────────────────── tuğla yürüdü gitti
LEFTPAD_01: {
  wipe: GREEN, shock: P => P.w(1, 7), hits: P => [[P.w(1, 7) + 1.0, 26]], flash: P => [],
  sfx: P => [[P.a + 0.3, 'tune', 1], [P.b + 0.2, 'pop', 1], [P.b + 0.5, 'pop', 1], [P.b + 0.8, 'pop', 1], [P.b + 1.1, 'pop', 1], [P.w(1, 7), 'steps', 1], [P.w(1, 7) + 0.9, 'crash', 1], [P.w(1, 7) + 1.1, 'boom', 0.8]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b; const brick = (x, y, s, o = {}) => at(c, x, y, o.rot ?? 0, s, s, () => { for (const k of [-1, 1]) line(c, [[k * 26, 0], [k * 28 + Math.sin((o.walk ?? 0) * 14 + k * 1.57) * 18 * (o.walk ? 1 : 0), 34]], INK, 11); if (o.bag) { line(c, [[60, -24], [112, -84]], '#7a4a22', 9); disc(c, 116, -92, 28, SKY, 5); } box(c, -66, -62, 132, 66, 8, RED, 6); line(c, [[-66, -30], [66, -30]], 'rgba(11,17,26,.35)', 4); eyes(c, 0, -38, 24, 16, o); mouth(c, 0, -14, 12, o.open ?? 0, { smile: o.smile ?? 0.3 }); });
    if (t < P.b) { bg(c, '#26344e', '#121a28'); line(c, [[0, 590], [1280, 590]], GREY, 5); for (let i = 0; i < 6; i++) { const y = 90 + i * 90; line(c, [[380, y], [1120, y]], 'rgba(255,255,255,.12)', 4); txt(c, `${120 - i * 20} cm`, 1180, y + 10, 26, { col: GREY, mono: true }); } const s = pop(u, 0.15, 12, 6); brick(740, 545, 1.5 * s, { lx: Math.sin(u * 2.2), blink: blinkAt(t, 1), smile: 0.8, rot: Math.sin(u * 3) * 0.04 }); box(c, 580, 596 - 0, 320, 0, 0, null, 0); at(c, 740, 260, 0, pop(u, 0.8, 14, 6), undefined, () => { box(c, -190, -60, 380, 110, 10, CREAM, 6); txt(c, 'left-pad', 0, -8, 50, { col: INK, mono: true }); txt(c, '11 satır', 0, 34, 34, { col: '#b62a17' }); }); if (Math.floor(u * 2.5) % 4 === 1) { c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(0, 0, 1280, 720); } }
    else { const W = P.w(1, 7), w = t - W, fall = Math.max(0, w - 0.75); bg(c, '#4aa3df', '#b9e4f7'); for (let i = 0; i < 4; i++) cloud(c, (hash(i) * 1300 + t * 20) % 1500 - 100, 80 + i * 60, 0.7); ground(c, 590, '#5fa85a');
      const bricks = []; for (let r = 0; r < 5; r++) for (let i = 0; i < r + 2; i++) bricks.push([r, i, (i - (r + 1) / 2) * 96, 500 - r * 78 ]);
      const sway = w < 0 ? Math.sin(v * 2.4) * 0.02 : Math.sin(w * 26) * 0.03 * (1 - clamp(fall * 2));
      at(c, 740, 560, sway, 1, 1, () => bricks.forEach(([r, i, x, y], n) => { const k = pop(v, 0.1 + r * 0.22 + i * 0.03, 15, 7), g = fall > r * 0.03 ? fall - r * 0.03 : 0, fx = x + (hash(n) - 0.5) * 900 * Math.min(g, 0.75), fy = Math.min(y - 560 - 40 + 1300 * g * g * (0.5 + hash(n + 4) * 0.6), 0 - (hash(n + 8) * 34)); at(c, fx, fy, (hash(n) - 0.5) * 9 * Math.min(g, 0.8), k, k, () => { box(c, -44, -36, 88, 72, 8, [YEL, SKY, PINK, GREEN, PURPLE, ORANGE][n % 6], 6); if (n % 2) eyes(c, 0, -4, 16, 11, { wide: w > 0 ? 1 : 0, ly: w > 0 ? 0.8 : 0, mood: w > 0 ? -1 : 0, blink: blinkAt(t, n) }); else txt(c, ['web', 'npm', 'app', 'api', 'ui', 'dev'][n % 6], 0, 10, 28, { col: INK, mono: true }); }); }));
      const x = w < 0 ? 740 : 740 + w * 190; brick(x, 556, 0.86, { walk: w > 0 ? w : 0, bag: w > 0.05, lx: w > 0 ? 0.9 : 0, mood: w > 0 ? 1 : 0, smile: w > 0 ? -0.2 : 0.2, rot: w > 0 ? Math.sin(w * 14) * 0.06 : 0, blink: blinkAt(t, 5) }); if (fall > 0.35) { puff(c, 740, 570, w, 1.1, 340, '#e7ddcf', 1.4, 13); } }
  } },

// ───────────────────────────── sihirli defter
LOG4J_01: {
  wipe: PURPLE, shock: P => P.w(1, 5), hits: P => [[P.w(1, 5) + 0.2, 18]], flash: P => [P.w(1, 5) + 0.2],
  sfx: P => [[P.a + 0.3, 'type', 1], [P.a + 1.4, 'type', 1], [P.b + 0.2, 'type', 1], [P.b + 1.6, 'magic', 1], [P.w(1, 5) + 0.2, 'boom', 0.7], [P.w(1, 6), 'whoosh', 1], [P.w(1, 9), 'boing', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b, G = P.w(1, 5) + 0.2, g = t - G, out = t < P.b ? 0 : E.outBack(clamp(g / 0.8)); bg(c, out > 0.1 ? '#3b1d5e' : '#4a3422', out > 0.1 ? '#160b26' : '#2a1c12'); ground(c, 520, '#6b4424');
    if (g > 0) rays(c, 720, 420, 14, t * 0.5, 'rgba(190,130,255,.12)');
    const wake = t < P.b ? prog(u, 2, 2.6) : 1; // defter
    at(c, 720, 520, Math.sin(t * 2) * 0.02, 1, 1 + (g > 0 ? wobble(g, 20, 6) * 0.08 : 0), () => { poly(c, [[-330, 40], [-290, -160], [0, -130], [290, -160], [330, 40], [0, 76]], '#7a2f2f', 8); poly(c, [[-306, 20], [-272, -152], [0, -118], [0, 56]], CREAM, 5); poly(c, [[306, 20], [272, -152], [0, -118], [0, 56]], '#fff7e6', 5);
      const L = ['10:01 giriş', '10:02 sepet boş', '10:03 çıkış']; L.forEach((s, i) => { const n = t < P.b ? Math.floor((u - 0.2 - i * 0.7) * 24) : 99; if (n > 0) at(c, -270 + i * -6, -96 + i * 42, 0.1, 1, 1, () => txt(c, s.slice(0, n), 0, 0, 25, { al: 'left', col: '#4a3422', mono: true })); });
      const evil = '${jndi:ldap://…}', n = t < P.b ? 0 : Math.floor((v - 0.2) * 14); if (n > 0) at(c, 30, -60, -0.1, 1, 1, () => txt(c, evil.slice(0, n), 0, 0, 26, { al: 'left', col: v > 1.5 ? PURPLE : '#4a3422', mono: true, st: v > 1.5 ? `rgba(255,220,120,${0.4 + 0.4 * Math.sin(v * 12)})` : null, lw: 8 }));
      if (wake > 0.02) at(c, 0, -156 , 0, wake, wake, () => { eyes(c, 0, 0, 60, 34, { lx: g > 0 ? 0.6 : Math.sin(t * 2) * 0.4, ly: 0.2, mood: g > 0 ? 1 : 0, wide: g > 0 ? 0.6 : 0, blink: blinkAt(t, 4) }); }); });
    // kalem
    const px = t < P.b ? 470 + ((u * 220) % 240) : 770 + Math.min(230, v * 130); if (g < 0.2) at(c, px, 440 + Math.sin(t * 24) * 5, 0.5, 1, 1, () => { poly(c, [[0, 0], [-12, -30], [12, -30]], CREAM, 4); box(c, -12, -170, 24, 140, 4, YEL, 5); box(c, -12, -186, 24, 18, 6, PINK, 4); });
    if (out > 0.02) { // duman cin, ağ kablosuyla sunucudan kod çekiyor
      const x = 720 + Math.sin(g * 2) * 30, y = 360 - out * 120; for (let k = 0; k < 12; k++) { const q = k / 12; disc(c, lerp(720, x, q) + Math.sin(g * 5 + k) * 16, lerp(440, y + 60, q), 18 + q * 54 * out, '#8f5be8', 5); } for (let k = 0; k < 12; k++) { const q = k / 12; disc(c, lerp(720, x, q) + Math.sin(g * 5 + k) * 16, lerp(440, y + 60, q), 14 + q * 52 * out, '#8f5be8', 0); }
      at(c, x, y, Math.sin(g * 3) * 0.08, out, out, () => { disc(c, 0, 0, 94, '#8f5be8', 7); eyes(c, 0, -16, 36, 25, { lx: t > P.w(1, 6) ? 1 : 0, mood: 1 }); mouth(c, 0, 36, 34, 0.5 + 0.4 * Math.abs(Math.sin(g * 9)), { smile: 1 }); for (const k of [-1, 1]) poly(c, [[k * 46, -78], [k * 84, -134], [k * 84, -60]], '#6a3fc0', 6); });
      if (t > P.w(1, 6)) { const q = ease(t, P.w(1, 6), P.w(1, 6) + 0.6), back = ease(t, P.w(1, 8), P.w(1, 9) + 0.4, E.inOutCubic), sx = 1120, hx = lerp(x + 80, sx - 60, q); line(c, [[x + 70, y + 10], [lerp(x, hx, 0.5), y - 60], [hx, 300]], INK, 34); line(c, [[x + 70, y + 10], [lerp(x, hx, 0.5), y - 60], [hx, 300]], '#8f5be8', 24); server(c, sx, 470, 1.05 * pop(t, P.w(1, 6), 13, 6), '#39303f', { led: RED, mood: 1, smile: 0.9, lx: -0.7 }); txt(c, 'yabancı sunucu', sx, 522, 28, { col: PINK, st: INK, lw: 7 }); if (back > 0) at(c, lerp(sx - 60, x + 40, back), lerp(300, y + 90, back), back * TAU, 1, 1, () => { box(c, -56, -40, 112, 80, 10, '#1b1420', 6); txt(c, '{ kod }', 0, 10, 28, { col: RED, mono: true }); }); } } }
},

// ───────────────────────────── uyuyan alarm
BLACKOUT_01: {
  wipe: '#0b111a', shock: P => P.b + 1.2, hits: P => [[P.a + 0.2, 8]],
  sfx: P => [[P.a + 0.1, 'powerdown', 1], [P.a + 1.0, 'powerdown', 0.7], [P.a + 2.2, 'snore', 1], [P.a + 3.6, 'snore', 1], [P.b + 0.3, 'steps', 1], [P.b + 1.5, 'clunk', 1], [P.b + 2.6, 'snore', 1], [P.b + 4.2, 'snore', 1]],
  draw(c, t, P) { const u = t - P.a, v = t - P.b;
    const bell = (x, y, s, o) => at(c, x, y, o.rot ?? 0, s, s, () => { inked(c, p => { p.moveTo(-120, 70); p.bezierCurveTo(-96, 40, -100, -110, 0, -118); p.bezierCurveTo(100, -110, 96, 40, 120, 70); p.closePath(); }, RED, 8); c.fillStyle = 'rgba(255,255,255,.25)'; c.beginPath(); c.ellipse(-44, -50, 16, 50, 0.3, 0, TAU); c.fill(); disc(c, 0, 88, 24, YEL, 7); line(c, [[-128, 70], [128, 70]], INK, 18); line(c, [[-128, 70], [128, 70]], '#b4291b', 8); disc(c, 0, -130, 18, YEL, 6); eyes(c, 0, -20, 38, 26, o); mouth(c, 0, 34, 20, o.open ?? 0, { round: o.round ?? 0 }); if (o.cap) { poly(c, [[-70, -98], [0, -190], [70, -98]], SKY, 6); poly(c, [[0, -190], [86, -150], [40, -128]], SKY, 6); disc(c, 90, -148, 16, WHITE, 5); box(c, -78, -108, 156, 24, 12, WHITE, 5); } });
    const zzz = (x, y) => { for (let i = 0; i < 3; i++) { const q = (t * 0.5 + i / 3) % 1; c.globalAlpha = Math.sin(q * Math.PI); txt(c, 'Z', x + q * 130 + Math.sin(q * 8) * 14, y - q * 170, 40 + q * 46, { col: WHITE, st: INK, lw: 9 }); } c.globalAlpha = 1; };
    if (t < P.b) { bg(c, '#0c1230', '#1c2a52'); stars(c, t, 80); const wv = prog(u, 0.1, 2.0) * 1.15; for (let i = 0; i < 16; i++) { const h = 130 + hash(i) * 270, x = 250 + i * 66; box(c, x, 600 - h, 62, h + 20, 0, '#101830', 5); for (let j = 0; j < h / 34 - 1; j++) for (let k = 0; k < 2; k++) { const onn = i / 16 > wv - hash(i * 7 + j) * 0.12; c.fillStyle = onn ? YEL : '#1b2745'; if (hash(i * 31 + j * 3 + k) > 0.25) c.fillRect(x + 10 + k * 26, 614 - h + j * 34, 16, 18); } } ground(c, 600, '#0b1124'); txt(c, `${Math.round(50 * prog(u, 0.2, 2))} milyon kişi`, 720, 110, 60, { col: YEL, st: INK, lw: 13 });
      if (u > 2.2) bell(720, 420 + Math.sin(t * 2.2) * 6, 1.15 * pop(u, 2.2, 11, 6), { blink: 1, cap: true, open: 0.25 + 0.25 * Math.sin(t * 2.2), round: 1, rot: 0.14 }); if (u > 2.6) zzz(830, 320); }
    else { bg(c, '#24405c', '#16273a'); ground(c, 560, '#2f4c6c'); box(c, 330, 90, 520, 300, 14, INK, 8); box(c, 348, 108, 484, 264, 8, '#0d2a20', 0); for (let k = 0; k < 2; k++) { const o = k * 130, pts = []; for (let i = 0; i <= 60; i++) pts.push([360 + i * 7.6, 190 + o + Math.sin(i * 0.4 + t * 3) * 22]); line(c, pts, GREEN, 5); } txt(c, 'HER ŞEY YOLUNDA ✓', 590, 145, 34, { col: GREEN, mono: true });
      for (let i = 0; i < 2; i++) shirt(c, 450 + i * 260, 660, 1.05, [SKY, YEL][i], { lx: 0, ly: -0.8, smile: 1, up: i ? 0 : 0.2, blink: blinkAt(t, i) });
      // iki iş parçacığı kapıda sıkışıyor, alarm fişi çekiliyor
      const j = Math.min(1, v / 1.4); for (const k of [-1, 1]) { const x = 1040 + k * (230 - 178 * E.inCubic(j)) , sh = v > 1.4 ? Math.sin(v * 30 + k) * 4 : 0; at(c, x + sh, 560, v > 1.4 ? -k * 0.12 : 0, 0.9, 0.9, () => { for (const q of [-1, 1]) line(c, [[q * 16, -20], [q * 16 + Math.sin(v * 16 + q) * 12 * (v < 1.4 ? 1 : 0), 0]], INK, 11); box(c, -44, -110, 88, 92, 24, k < 0 ? ORANGE : PURPLE, 6); eyes(c, 0, -74, 18, 13, { lx: -k, mood: 1 }); mouth(c, 0, -46, 12, v > 1.4 ? 0.7 : 0.1); }); }
      box(c, 1000, 400, 80, 24, 4, GREY, 5); if (v > 1.4) at(c, 1040, 440, 0, pop(v, 1.4, 16, 7), undefined, () => star(c, 0, 0, 46, 9, 0.55, v * 2, YEL, 5));
      bell(1050, 230 + Math.sin(t * 2.2) * 5, 0.95, v < 1.5 ? { lx: -0.6, ly: 0.4, wide: 0.6 } : { blink: 1, cap: true, open: 0.2 + 0.25 * Math.sin(t * 2.2), round: 1, rot: 0.12 }); if (v > 1.9) zzz(1140, 150); } }
},

// ───────────────────────────── iki eş pencere ve beş paraşüt; levhaları söken de, düşen veritabanına binen de Bay Bug
GITLAB_01: {
  wipe: ORANGE, hits: P => (P.b > 100 ? [[P.a + 8.2, 14]] : [[P.c - 1.0, 24]]),
  sfx: P => (P.b > 100 ? [[0.6, 'type', 0.8], [4.4, 'slide', 0.8], [4.9, 'pop', 1], [7.4, 'clunk', 1], [8.2, 'powerdown', 1]] : [[0.4, 'whoosh', 0.8], ...[0, 1, 2, 3, 4].map(k => [0.9 + k * (P.c - 2.4) / 5, 'pop', 1]), ...[0, 1, 2, 3, 4].map(k => [1.6 + k * (P.c - 2.4) / 5, 'slide', 0.5]), [P.c - 1.0, 'boom', 0.9]]),
  draw(c, t, P) {
    const db = (x, y, s, o = {}) => at(c, x, y, o.rot ?? 0, s, s * (o.sy ?? 1), () => { inked(c, p => { p.moveTo(-84, -70); p.lineTo(-84, 70); p.bezierCurveTo(-84, 104, 84, 104, 84, 70); p.lineTo(84, -70); }, ORANGE, 7); for (const y of [-24, 22]) { c.beginPath(); c.ellipse(0, y, 84, 24, 0, 0.1, Math.PI - 0.1); c.lineWidth = 5; c.strokeStyle = 'rgba(11,17,26,.35)'; c.stroke(); } oval(c, 0, -70, 84, 28, '#ffb066', 7); eyes(c, 0, 6, 32, 23, o); mouth(c, 0, 52, 20, o.open ?? 0, { smile: o.smile ?? 0.4 }); });
    if (t < P.b) { // oda: iki eş pencere, yorgun mühendis, aradan çıkan Bay Bug levhaları söker
      const u = t - P.a, sw = ease(u, 4.5, 5.6, E.inOutCubic), hit = 7.4, gone = u - 8.2; bg(c, '#1b2748', '#0f1730');
      for (let i = 0; i < 5; i++) { c.fillStyle = 'rgba(255,255,255,.03)'; c.fillRect(i * 270, 0, 130, 720); } ground(c, 585, '#2a3656'); disc(c, 1150, 100, 46, '#f3e9c6', 5); box(c, 1080, 30, 140, 140, 4, null, 8); line(c, [[1150, 30], [1150, 170]], INK, 7);
      for (const k of [0, 1]) {
        const x = 400 + k * 420, dead = k === 0 && gone > 0, fear = k === 0 && u > hit;
        box(c, x - 160, 120, 320, 220, 14, INK, 7, RAISE); box(c, x - 146, 134, 292, 192, 8, dead ? '#230a0d' : '#0d2a20', 0);
        if (dead) txt(c, 'veri yok', x, 248, 52, { col: RED }); else db(x, 226, 0.62, { lx: k ? -0.5 : 0.5, blink: blinkAt(t, k), wide: fear ? 1 : 0, mood: fear ? -1 : 0, open: fear ? 0.8 : 0.1, sy: fear ? 1 - prog(u, hit + 0.2, 8.2) * 0.8 : 1 });
        if (dead) puff(c, x, 226, u, 8.2, 130, '#8a5a5a', 0.9); box(c, x - 34, 344, 68, 40, 0, GREY, 5);
      }
      // Bay Bug levhaları söküp götürür: iki pencere ayırt edilemez hale gelir
      for (const k of [0, 1]) { const lx = lerp(400 + k * 420, 610 + (k ? 1 : -1) * 138, sw), ly = lerp(94, 312, sw) + ease(u, 6.0, 6.6) * 420; if (u < 6.7) at(c, lx, ly, sw * (k ? 0.25 : -0.25), 1 - sw * 0.25, undefined, () => { box(c, -92, -36, 184, 60, 10, k ? SKY : YEL, 6); txt(c, k ? 'YEDEK' : 'ASIL', 0, 10, 38, { col: INK }); }); }
      const up = ease(u, 3.6, 4.2, E.outBack), away = ease(u, 6.0, 6.6), busy = u > 4.2 && u < 6.7; bug2d(c, 610, 600 + (1 - up) * 480 + away * 480, 1.25, { t, armL: busy ? [-110, -230] : [-66, -60], armR: busy ? [110, -230] : [66, -60] });
      box(c, 260, 500, 760, 40, 8, '#7a4a22', 6); const sleepy = u < 7 ? 0.55 + 0.35 * Math.sin(u * 1.8) : 0, oh = gone > 0.2;
      shirt(c, 850, 720, 1.5, GREEN, { blink: sleepy, lx: -0.6, ly: -0.5, wide: oh ? 1 : 0, open: oh ? 0.85 : 0, up: oh ? 1 : 0.15, smile: oh ? -0.6 : 0 }); box(c, 520, 476, 190, 30, 6, GREY, 5); if (u > hit - 0.3 && u < hit + 0.4) star(c, 660, 480, 40, 8, 0.5, u, YEL, 5); teaGlass(c, 985, 470, t, 0.4);
      if (u > 6.9) { const w = ease(u, 6.9, 7.8); bug2d(c, 1330 - w * 190, 640 - Math.abs(Math.sin(u * 8)) * 8 * (1 - w), 1.0, { t, flip: -1, look: 0.6, smirk: 1 }); } // kaydın arkasında görünen
      if (u > 9.0) at(c, 560, 420, -0.05, pop(u, 9.0, 15, 6), undefined, () => txt(c, 'yanlış sunucu', 0, 0, 74, { col: RED, st: CREAM, lw: 16 }));
    } else {
      const v = t - P.b, L = P.c - 1.0, down = v > L, step = (P.c - 2.4) / 5; bg(c, '#3f9ad8', '#a9def5');
      if (!down) for (let i = 0; i < 9; i++) cloud(c, hash(i) * 1280, 820 - ((v * (520 + hash(i + 2) * 300) + hash(i + 4) * 900) % 1000), 0.5 + hash(i) * 0.7);
      if (down) {
        ground(c, 560, '#5fa85a'); puff(c, 720, 550, v, L, 240, '#e7ddcf', 1.0, 13); inked(c, p => p.ellipse(720, 566, 190, 34, 0, 0, TAU), '#3c2a1c', 6); db(720, 520, 1.2, { sy: 0.5 + 0.08 * wobble(v - L, 22, 6), dead: true, smile: -0.8 });
        const bx = ease(v, L, L + 0.7, E.outCubic); bug2d(c, 780 + bx * 230, 590 - Math.sin(bx * Math.PI) * 180, 0.95, { t, rot: bx < 1 ? bx * TAU : 0, shades: v > L + 0.8 ? 1 : 0, look: -0.8, armR: [60, -190] });
      } else {
        const names = ['boş dosya', 'kapalı', 'mail gitmiyor', 'eski kopya', 'bozuk'], x = 700 + Math.sin(v * 5) * 22, y = 420 + Math.sin(v * 7) * 14;
        for (let k = 0; k < 5; k++) {
          const z = v - 0.9 - k * step; if (z < 0) continue; const s = pop(z, 0, 16, 7), g = Math.max(0, z - Math.min(0.75, step * 0.6)); if (g > 1.1) continue;
          at(c, x + (k % 2 ? 1 : -1) * g * 360, y - 215 - g * 330, g * (k % 2 ? 4 : -4), s, s, () => {
            for (const q of [-1, 1]) line(c, [[q * 78, 0], [q * 20, 110]], INK, 4); const col = [RED, YEL, GREEN, PURPLE, PINK][k];
            if (k === 0) { box(c, -90, -60, 180, 64, 8, col, 6); txt(c, '0 bayt', 0, -16, 38, { col: WHITE }); }
            else if (k === 1) { box(c, -70, -70, 140, 74, 12, col, 6); line(c, [[-30, -33], [30, -33]], INK, 8); }
            else if (k === 2) { box(c, -80, -62, 160, 84, 6, CREAM, 6); poly(c, [[-80, -62], [0, -8], [80, -62]], null, 5, false); line(c, [[-50, 10], [50, -60]], RED, 9); }
            else if (k === 3) inked(c, p => { p.moveTo(-100, -40); p.quadraticCurveTo(0, 60, 100, -40); p.closePath(); }, col, 6);
            else { inked(c, p => p.arc(0, -20, 54, 0, TAU), col, 6); disc(c, 14, -30, 16, '#6fc0ea', 4); }
          });
          if (g < 0.05) txt(c, names[k], x, y - 330, 42, { col: WHITE, st: INK, lw: 11 });
        }
        db(x, y, 1.05, { rot: Math.sin(v * 6) * 0.14, wide: 1, ly: 0.8, open: 0.6 + 0.3 * Math.sin(v * 20), mood: -1, smile: -0.5 }); bug2d(c, x + 6, y - 66 + Math.sin(v * 7) * 4, 0.72, { t, sit: true, rot: Math.sin(v * 6) * 0.1, armL: [-58, -120], armR: [52, -128] });
        const n = clamp(Math.floor((v - 0.9) / step) + 1, 0, 5); txt(c, `${n} / 5 denendi`, 1060, 110, 46, { col: WHITE, st: INK, lw: 12 });
        for (let k = 0; k < 14; k++) { const yy = (hash(k + 3) * 900 - v * 1500 * (1 + hash(k))) % 900 + 800; line(c, [[hash(k) * 1280, yy], [hash(k) * 1280, yy + 100]], 'rgba(255,255,255,.5)', 5); }
      }
    }
  } },

// ───────────────────────────── altı olmayan karar
AVUKAT_01: {
  sfx: P => [[P.a + 0.6, 'paper', 1], [P.a + 5.4, 'whoosh', 0.8], [P.a + 8.6, 'low', 0.8], [P.b + 0.5, 'type', 1], [P.b + 4.6, 'blip', 0.8], [P.b + 7.6, 'boing', 0.7]],
  draw(c, t, P) {
    if (t < P.b) {
      const u = t - P.a, n = clamp(Math.floor((u - 1.6) / 0.5) + 1, 0, 6), gone = clamp((u - 7.4) / 2.4); bg(c, '#4a3526', '#2a1c12'); for (const x of [120, 320, 960, 1160]) { box(c, x - 34, 70, 68, 500, 4, '#cbb79a', 6); box(c, x - 48, 54, 96, 26, 4, '#e0d0b6', 5); } ground(c, 570, '#6b4a2b'); box(c, 470, 250, 340, 320, 8, '#7a4a22', 8); box(c, 440, 236, 400, 34, 6, '#8f5a2c', 6);
      shirt(c, 640, 236, 1.15, '#20242c', { hair: '#cfd3da', lx: u > 7 ? 0 : -0.3, wide: u > 8 ? 0.7 : 0, smile: u > 8 ? -0.6 : 0, mood: u > 8 ? -0.6 : 0 }); shirt(c, 250, 600, 1.3, '#31425c', { lx: 0.6, smile: 0.7, up: u < 3 ? 0.4 : 0 });
      for (let i = 0; i < n; i++) { const x = 470 + (i % 3) * 170, y = 330 + Math.floor(i / 3) * 120, g = clamp(gone * 6 - i), s = pop(u, 1.6 + i * 0.5, 16, 8); c.globalAlpha = 1 - g; at(c, x, y - g * 60, (i % 2 ? 0.05 : -0.05), s, s, () => { box(c, -66, -48, 132, 96, 6, CREAM, 5); txt(c, 'KARAR', 0, -10, 28, { col: '#8a1a10' }); txt(c, `${i + 1}`, 0, 32, 34, { col: INK, mono: true }); }); c.globalAlpha = 1; if (g > 0.6) txt(c, '?', x, y + 22, 78, { col: RED, st: CREAM, lw: 14 }); }
      if (u > 9.6) at(c, 640, 530, -0.03, pop(u, 9.6, 15, 6), undefined, () => txt(c, '6 karar, 0 kayıt', 0, 0, 70, { col: RED, st: CREAM, lw: 16 }));
    } else {
      const v = t - P.b, ask = P.c * 0.5; bg(c, '#20304a', '#121b2b'); K.rays(c, 860, 330, 14, v * 0.05, 'rgba(255,255,255,.02)'); ground(c, 575, '#2c3b54'); shirt(c, 220, 606, 1.4, '#31425c', { lx: 0.7, smile: 0.5, hair: '#4a2d1b', up: v > ask && v < ask + 2 ? 0.5 : 0 });
      at(c, 880, 570, 0, 1, 1, () => { box(c, -190, -330, 380, 260, 18, INK, 8, '#31425c'); box(c, -172, -312, 344, 224, 10, '#10263a', 0); eyes(c, 0, -230, 60, 30, { lx: -0.5, wide: 0.1 }); mouth(c, 0, -150, 34, 0.35 + 0.3 * Math.sin(v * 12), { smile: 0.8 }); box(c, -60, -70, 120, 60, 6, GREY, 6); });
      const k = clamp((v - 0.6) / (ask - 0.8)); ['Varghese', 'Petersen', 'Shaboon', 'Miller', 'Martinez', 'Durden'].forEach((s, i) => { const a = clamp(k * 6 - i); if (a > 0 && v < ask) at(c, lerp(840, 420 + (i % 2) * 180, E.outCubic(a)), lerp(320, 110 + Math.floor(i / 2) * 90, E.outCubic(a)), 0, a, a, () => { box(c, -92, -34, 184, 62, 10, CREAM, 5); txt(c, 'karar ' + (i + 1), 0, 10, 34, { col: INK }); }); });
      if (v > ask) { const q = pop(v, ask, 15, 7); at(c, 300, 230, 0, q, q, () => { box(c, -150, -44, 300, 80, 34, WHITE, 5); txt(c, 'gerçek mi?', 0, 12, 40, { col: INK }); }); if (v > ask + 1.4) { const z = pop(v, ask + 1.4, 15, 7); at(c, 900, 130, 0, z, z, () => { box(c, -170, -50, 340, 92, 34, GREEN, 5); txt(c, 'gerçek!', 0, 16, 52, { col: INK }); }); } }
    }
  } },

// ───────────────────────────── söz veren sohbet robotu
HAVAYOLU_01: {
  sfx: P => [[P.a + 0.5, 'blip', 0.8], [P.a + 4.6, 'blip2', 0.8], [P.a + 8.4, 'stamp', 0.9], [P.b + 0.6, 'whoosh', 0.7], [P.b + 5.0, 'boing', 0.7]],
  draw(c, t, P) {
    if (t < P.b) {
      const u = t - P.a, ans = 5.4, red = 9.0; bg(c, '#7fa9cf', '#dbe9f3'); for (let i = 0; i < 4; i++) cloud(c, ((hash(i) * 1500 + u * 30) % 1500) - 100, 80 + hash(i + 2) * 160, 0.6); at(c, ((u * 90) % 1700) - 200, 130, -0.06, 0.7, undefined, () => { inked(c, p => { p.moveTo(-150, 0); p.quadraticCurveTo(-130, -34, 60, -34); p.quadraticCurveTo(150, -30, 160, 0); p.quadraticCurveTo(100, 22, -130, 18); p.closePath(); }, WHITE, 6); inked(c, p => { p.moveTo(-10, -6); p.lineTo(-70, 70); p.lineTo(-30, 70); p.lineTo(50, -4); p.closePath(); }, RED, 5); inked(c, p => { p.moveTo(-140, -12); p.lineTo(-170, -70); p.lineTo(-130, -70); p.lineTo(-96, -24); p.closePath(); }, RED, 5); }); ground(c, 575, '#8a98a8');
      shirt(c, 260, 606, 1.4, '#20242c', { lx: 0.6, smile: u > red ? -0.8 : u > ans ? 0.5 : -0.2, hair: '#1c1c22', wide: u > red ? 0.6 : 0 }); box(c, 560, 180, 420, 390, 24, INK, 9, '#4b5c74'); box(c, 580, 200, 380, 350, 14, '#eef3f8', 0); K.eyes(c, 900, 246, 12, 8, {}); txt(c, 'sohbet', 650, 256, 32, { col: '#31425c' });
      const b1 = pop(u, 1.6, 15, 8); if (u > 1.6) at(c, 840, 320, 0, b1, b1, () => { box(c, -110, -34, 220, 62, 22, SKY, 4); txt(c, 'indirim var mı?', 0, 8, 28, { col: INK }); }); if (u > ans) { const q = pop(u, ans, 15, 8); at(c, 730, 420, 0, q, q, () => { box(c, -130, -44, 260, 84, 22, GREEN, 4); txt(c, 'al, sonra iste', 0, 12, 34, { col: INK }); }); } if (u > red) K.stampMark(c, 'REDDEDİLDİ', 330, 250, u, red, -0.08, '#c11f12', 52);
    } else {
      const v = t - P.b, side = P.c * 0.46; bg(c, '#25384f', '#141f2e'); ground(c, 580, '#2f4258'); const q = ease(v, 0.4, 1.2, E.outBack);
      at(c, 360, 320, -0.02, q, q, () => { box(c, -210, -190, 420, 380, 12, CREAM, 7); txt(c, 'SİTEDEKİ KURAL', 0, -126, 38, { col: '#8a1a10' }); txt(c, 'sonradan', 0, -20, 52, { col: INK }); txt(c, 'indirim yok', 0, 50, 52, { col: INK }); });
      if (v > 1.4) { const z = pop(v, 1.4, 15, 7); at(c, 920, 320, 0.02, z, z, () => { box(c, -210, -190, 420, 380, 60, '#bfe6ff', 7); eyes(c, 0, -116, 40, 20, { lx: -0.4 }); txt(c, 'sonradan', 0, 10, 52, { col: INK }); txt(c, 'indirim var', 0, 80, 52, { col: INK }); mouth(c, 0, -66, 20, 0.2 + 0.2 * Math.sin(v * 11), { smile: 0.9 }); }); } if (v > side) { const z = pop(v, side, 15, 7); at(c, 640, 330, 0, z, z, () => txt(c, '≠', 0, 40, 170, { col: RED, st: CREAM, lw: 22 })); }
    }
  } },

// ───────────────────────────── silinen veritabanı
REPLIT_01: {
  sfx: P => [[P.a + 0.6, 'stamp', 0.8], [P.a + 6.6, 'riser', 0.7], [P.a + 8.2, 'crash', 1], [P.b + 0.6, 'clunk', 0.7], [P.b + 4.8, 'alarm', 0.5], [P.b + 6.4, 'boom', 0.8]],
  draw(c, t, P) {
    const raf = (x, y, full) => { box(c, x - 150, y - 300, 300, 300, 8, '#5d6b7d', 7); for (let r = 0; r < 3; r++) { box(c, x - 136, y - 286 + r * 96, 272, 82, 4, '#1b2430', 4); for (let i = 0; i < 5; i++) if (hash(r * 5 + i) < full) box(c, x - 126 + i * 52, y - 276 + r * 96, 42, 62, 3, [SKY, GREEN, YEL, ORANGE, PINK][(i + r) % 5], 4); } };
    if (t < P.b) {
      const u = t - P.a, del = 7.4, f = 1 - clamp((u - del) / 1.6); bg(c, '#1f2b40', '#121a28'); ground(c, 580, '#2c3a52'); raf(760, 580, f); raf(1080, 580, f); shirt(c, 240, 606, 1.4, GREEN, { lx: 0.7, hair: '#4a2d1b', wide: u > 9 ? 1 : 0, open: u > 9 ? 0.7 : 0, smile: u > 9 ? -0.6 : 0.4, up: u > 1 && u < 5 ? 0.6 : 0 });
      if (u > 1.2 && u < del) at(c, 920, 190, 0, pop(u, 1.2, 15, 7), undefined, () => { box(c, -190, -56, 380, 100, 10, RED, 6); txt(c, 'DOKUNMA', 0, 20, 64, { col: WHITE }); }); if (u > del && u < del + 2.4) burst(c, 900, 420, u, del, { n: 40, seed: 5, speed: 700, life: 2, draw: (g, i) => box(g, -14, -20, 28, 40, 3, [SKY, GREEN, YEL, ORANGE][i % 4], 4) }); if (u > 9.4) at(c, 920, 170, -0.04, pop(u, 9.4, 15, 6), undefined, () => txt(c, '0 kayıt', 0, 0, 96, { col: RED, st: CREAM, lw: 20 }));
    } else {
      const v = t - P.b, act = P.c * 0.62; bg(c, '#1f2b40', '#121a28'); ground(c, 580, '#2c3a52'); at(c, 900, 300, 0, 1, 1, () => { box(c, -230, -170, 460, 330, 16, INK, 8, '#4b5c74'); txt(c, 'YETKİ', 0, -104, 44, { col: YEL }); ['oku', 'yaz', 'SİL'].forEach((s, i) => { txt(c, s, -140, -30 + i * 72, 44, { al: 'left', col: i === 2 ? '#ff8a7d' : WHITE }); box(c, 60, -64 + i * 72, 110, 46, 23, i === 2 ? RED : GREEN, 5); disc(c, 146, -41 + i * 72, 19, WHITE, 4); }); });
      at(c, 300, 250, -0.03, 1, 1, () => { box(c, -180, -90, 360, 160, 10, CREAM, 6); txt(c, 'KURAL', 0, -36, 40, { col: '#8a1a10' }); txt(c, 'dokunma', 0, 34, 54, { col: INK }); if (v > 2.2) line(c, [[-120, 14], [-120 + 240 * ease(v, 2.2, 2.8), 14]], RED, 8); }); const p = ease(v, act - 0.4, act); if (v > act - 1.6 && v < act + 0.2) at(c, 900, 560, 0, 1, 1, () => txt(c, 'emin misin?  —', 0, 0, 40, { col: GREY })); if (v > act) { const q = pop(v, act, 15, 6); at(c, 900, 560, 0, q, q, () => txt(c, 'sildi', 0, 0, 84, { col: RED, st: CREAM, lw: 18 })); star(c, 1090, 400, 70 * Math.min(1.1, pop(v, act, 12, 6)), 10, 0.5, v, YEL, 6); }
    }
  } },
};
