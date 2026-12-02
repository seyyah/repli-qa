// Çözüm klipleri: kullanıcının anlattığı belirtiye doğrudan yanıt. Üç canlandırma penceresi vardır:
// 0: hatanın nasıl oluştuğu (klibe özel oyun), 1: hatalı kod -> düzeltilmiş kod, 2: önce kalan, sonra geçen test.
// Kod ve test metinleri replik.mjs'teki `coz` alanından gelir.
import * as K from './kit.js';
const { TAU, clamp, lerp, prog, E, at, box, disc, oval, line, txt, eyes, mouth, bg, shadow, pop, ease, key, star, puff, burst, rays, teaGlass, bug2d, INK, YEL, RED, CREAM, WHITE, SKY, GREEN, GREY, ORANGE, PURPLE, inked, wobble, hash } = K;
const BAD = '#ff6b5c', OK = '#4ade80', DIM = '#8fa1ba';

/** 0. ve 2. bölüm dahil bütün 'tv' pencereleri. */
export function cozWindows(C) {
  return [0, 1, 2].map(k => { const l = C.segs[k].lines.filter(x => x.tv); return { t0: l[0].t0 - 0.5, t1: l[l.length - 1].t1 + 0.25, lines: l }; });
}
const span = w => w.t1 - w.t0 - 0.45;
const split = w => (w.lines[1] ? w.lines[1].t0 - w.t0 - 0.45 : span(w) * 0.5);
export function drawCoz(c, C, k, t, W) {
  const w = W[k], u = clamp(t - w.t0 - 0.45, 0, span(w));
  if (k === 0) OYUN[C.id].draw(c, u, span(w), t); else if (k === 1) kod(c, u, span(w), split(w), C.coz, t); else test(c, u, span(w), C.coz, t);
}
export function cozSfx(C, W) {
  const o = [], add = (k, list) => list.forEach(([t, n, g]) => o.push([t + W[k].t0 + 0.45, n, g]));
  add(0, OYUN[C.id].sfx(span(W[0])));
  const s = split(W[1]), D = span(W[2]);
  add(1, [[0.1, 'whoosh', 0.6], [0.5, 'type', 0.6], [1.5, 'stamp', 0.5], [s + 0.2, 'whoosh', 0.7], [s + 0.7, 'type', 0.8], [s + 2.2, 'ping', 0.6]]);
  add(2, [[0.1, 'whoosh', 0.6], [0.4, 'type', 0.7], [D * 0.3, 'clunk', 0.8], [D * 0.3 + 0.05, 'low', 0.4], [D * 0.6, 'ping', 1], [D * 0.6 + 0.5, 'crash', 0.45]]);
  return o;
}

// ───────────── ortak: düzenleyici penceresi
function pencere(c, u, baslik, col) {
  bg(c, '#142033', '#0b1320'); K.rays(c, 640, 330, 14, u * 0.05, 'rgba(255,255,255,.016)');
  const s = E.outCubic(clamp(u / 0.35));
  c.globalAlpha = s; at(c, 0, (1 - s) * 40, 0, 1, 1, () => {
    c.fillStyle = 'rgba(0,0,0,.35)'; c.fillRect(96, 66, 1100, 530); box(c, 84, 52, 1112, 530, 10, '#0c1522', 5, '#31425c'); c.fillStyle = '#1a2739'; c.fillRect(88, 56, 1104, 62);
    for (let i = 0; i < 3; i++) disc(c, 124 + i * 34, 87, 9, ['#ff6b5c', '#ffc000', '#4ade80'][i], 0);
    txt(c, baslik, 246, 99, 34, { al: 'left', col });
  }); c.globalAlpha = 1;
}
/** Satırı harf harf yazar; px satır sayısına ve uzunluğa göre küçülür. */
function satirlar(c, list, y0, n, o = {}) {
  let px = 40; const big = Math.max(...list.map(x => x.length)); px = Math.min(px, (o.max ?? 980) / (big * 0.6), 420 / (list.length * 1.5)); const h = px * 1.55;
  list.forEach((s, i) => { if (o.num !== false) txt(c, String(i + 1), 150, y0 + i * h, px * 0.8, { al: 'right', col: '#4b5f7c', mono: true }); const shownN = Math.max(0, n - list.slice(0, i).reduce((a, x) => a + x.length, 0)); [...s.slice(0, Math.max(0, shownN))].forEach((ch, j) => ch !== ' ' && txt(c, ch, 182 + j * px * 0.6, y0 + i * h, px, { al: 'left', col: o.col?.(i) ?? '#dbe6f5', mono: true })); }); // harf harf: == işareti tek çizgiye birleşmesin
  return { px, h };
}
const rozet = (c, s, x, y, col, k) => k > 0 && at(c, x, y, 0, k, k, () => { c.font = `800 34px ${K.F}`; const w = c.measureText(s).width + 48; box(c, -w, -40, w, 58, 29, col, 5); txt(c, s, -w / 2, 2, 34, { col: INK }); });

// ───────────── 1: hatalı kod -> düzeltilmiş kod
function kod(c, u, D, s, Z, t) {
  const good = u > s + 0.35, v = u - s - 0.35;
  pencere(c, u, Z.ai ? (good ? 'Doğrusu' : 'Yapay zekânın yaptığı') : good ? 'Düzeltilmiş kod' : 'Hatalı kod', good ? OK : BAD);
  const out = E.inCubic(clamp((u - s) / 0.35)), y0 = 196;
  if (!good) {
    c.save(); c.beginPath(); c.rect(90, 120, 1100, 458); c.clip(); c.translate(-out * 1200, 0);
    const list = Z.kotu, { px, h } = satirlar(c, list, y0, u * 60, { col: i => (Z.suc.includes(i) && u > 1.5 ? '#ffb3aa' : '#dbe6f5') });
    if (u > 1.4) for (const i of Z.suc) { const q = ease(u, 1.4, 1.8); c.fillStyle = `rgba(229,65,47,${0.2 * q})`; c.fillRect(92, y0 + i * h - px * 1.1, 1096 * q, h); c.fillStyle = BAD; c.fillRect(92, y0 + i * h - px * 1.1, 8, h); }
    c.restore();
    if (out < 1) { // Bay Bug suçlu satırın üstünde oturur
      const yb = y0 + Z.suc[0] * h - px * 1.05, q = ease(u, 1.9, 2.5, E.outBack);
      c.save(); c.beginPath(); c.rect(0, 0, 1280, yb + 8); c.clip(); c.translate(-out * 1200, 0); bug2d(c, 1060, yb + 40 + (1 - q) * 150, 0.62, { t, flip: -1, look: -0.8, smirk: 1, rot: Math.sin(u * 2) * 0.03 }); c.restore();
      rozet(c, Z.not, 1176, 560, '#ff8a7d', out > 0 ? 0 : pop(u, 2.6, 15, 8));
    }
  } else {
    const { px, h } = satirlar(c, Z.iyi, y0, v * 70, { col: i => (Z.can.includes(i) ? '#c9f7d8' : '#dbe6f5') });
    for (const i of Z.can) { const q = ease(v, 0.9, 1.4); c.fillStyle = `rgba(74,222,128,${0.15 * q})`; c.fillRect(92, y0 + i * h - px * 1.1, 1096 * q, h); c.fillStyle = OK; c.fillRect(92, y0 + i * h - px * 1.1, 8, h * q); }
    if (v < 1.1) { const f = v / 1.1; bug2d(c, 1060 + f * 120, 250 - Math.sin(f * 2.2) * 120 + f * f * 620, 0.62, { t, flip: -1, rot: f * 5, shades: 1 }); }
    rozet(c, Z.deva, 1176, 560, '#7ee2a0', pop(v, 1.9, 15, 8));
  }
}

// ───────────── 2: test önce kalır, sonra geçer; Bay Bug kafese düşer
function test(c, u, D, Z, t) {
  const a = D * 0.3, b = D * 0.6; pencere(c, u, Z.ai ? 'Yakalayan test' : 'Yazılacak test', SKY);
  satirlar(c, Z.test, 186, u * 62, { max: 720 });
  const y = 440; box(c, 112, y - 44, 720, 166, 8, '#070d16', 4, '#31425c'); txt(c, '$ test', 140, y, 30, { al: 'left', col: DIM, mono: true });
  if (u > a && u < b) { const q = pop(u, a, 18, 9); at(c, 140, y + 52, 0, q, q, () => txt(c, '✗ KALDI', 0, 0, 38, { al: 'left', col: BAD, mono: true })); txt(c, (Z.ai ? 'onunki: ' : 'eski kod: ') + Z.kaldi, 140, y + 98, 28, { al: 'left', col: '#ffb3aa', mono: true }); }
  if (u > b) { const q = pop(u, b, 18, 9); at(c, 140, y + 52, 0, q, q, () => txt(c, '✓ GEÇTİ', 0, 0, 38, { al: 'left', col: OK, mono: true })); txt(c, (Z.ai ? 'doğrusu: ' : 'yeni kod: ') + Z.gecti, 140, y + 98, 28, { al: 'left', col: '#c9f7d8', mono: true }); }
  // sağda Bay Bug: rahat -> yakalanır -> kafes
  const x = 1060, g = 560, caught = u > b, panic = u > a ? 1 : 0;
  bug2d(c, x + (panic && !caught ? Math.sin(u * 22) * 3 : 0), g, 0.95, { t, look: panic ? -0.9 : 0.2, smirk: panic ? 0 : 1, shades: caught ? 1 : 0, armL: caught ? [-64, -150] : null, armR: caught ? [64, -150] : null });
  if (caught) { const q = E.outBounce ? E.outBounce(clamp((u - b - 0.15) / 0.6)) : ease(u, b + 0.15, b + 0.6), yy = lerp(-420, 0, q); at(c, x, g + yy, 0, 1, 1, () => { box(c, -120, -286, 240, 24, 8, '#8fa1ba', 5); for (let i = 0; i < 6; i++) box(c, -112 + i * 43, -264, 12, 264, 4, '#aebdd2', 4); box(c, -124, -8, 248, 22, 6, '#8fa1ba', 5); }); if (u > b + 0.45) puff(c, x, g, u, b + 0.45, 120, '#31425c', 0.7); }
}

// ───────────── klibe özel oyunlar
const kisi = (c, x, y, s, col, o = {}) => at(c, x, y, o.rot ?? 0, s * (o.flip ?? 1), s, () => {
  shadow(c, 0, 4, 46); for (const k of [-1, 1]) line(c, [[k * 16, -34], [k * 17, -4]], INK, 12);
  const R = o.hand ?? [54, -56], L = o.handL ?? [-54, -56]; for (const [k, h] of [[-1, L], [1, R]]) { line(c, [[k * 30, -92], h], INK, 15); line(c, [[k * 30, -92], h], col, 8); disc(c, h[0], h[1], 9, '#ffd9b0', 4); }
  inked(c, p => p.roundRect(-34, -108, 68, 78, 24), col, 5); if (o.apron) box(c, -22, -84, 44, 54, 6, WHITE, 4); disc(c, 0, -142, 40, o.skin ?? '#ffd9b0', 5);
  inked(c, p => p.arc(0, -150, 40, Math.PI, TAU), o.hair ?? '#4a2d1b', 5); eyes(c, 0, -140, 15, 9, { lx: o.lx ?? 0, ly: o.ly ?? 0, wide: o.wide ?? 0, mood: o.mood ?? 0 }); mouth(c, 0, -118, 12, o.open ?? 0, { smile: o.smile ?? 0.4 });
});
const balon = (c, x, y, s, k, w = 220) => k > 0 && at(c, x, y, 0, k, k, () => { inked(c, p => p.roundRect(-w / 2, -44, w, 76, 34), WHITE, 5); disc(c, 0, 48, 11, WHITE, 4); disc(c, 0, 72, 7, WHITE, 4); txt(c, s, 0, 8, 34, { col: INK }); });

/** Yapay zekâ yardımcısı: ekran yüzlü robot; göğüs penceresinden Bay Bug bakar. Ayak noktası (x, y). */
const robot = (c, x, y, s, o = {}) => at(c, x, y, o.rot ?? 0, s * (o.flip ?? 1), s, () => {
  const t = o.t ?? 0, bob = Math.sin(t * 2.2) * 3; shadow(c, 0, 4, 70); for (const k of [-1, 1]) { line(c, [[k * 26, -40], [k * 28, -8]], INK, 22); line(c, [[k * 26, -40], [k * 28, -10]], '#5d7290', 12); box(c, k * 28 - 22, -14, 44, 18, 8, '#31425c', 5); }
  for (const [k, h] of [[-1, o.armL], [1, o.armR]]) { const p = h ?? [k * 76, -58]; line(c, [[k * 56, -108], p], INK, 22); line(c, [[k * 56, -108], p], '#8fb3d9', 12); disc(c, p[0], p[1], o.glove ? 24 : 15, o.glove ? RED : '#cfe0f2', 5); }
  box(c, -64, -138 + bob, 128, 104, 26, '#8fb3d9', 6); if (o.apron) box(c, -40, -112 + bob, 80, 74, 10, WHITE, 4); disc(c, 0, -84 + bob, 33, '#10263a', 6); c.save(); c.beginPath(); c.arc(0, -84 + bob, 30, 0, TAU); c.clip(); bug2d(c, 0, 12 + bob, 0.56, { t, look: Math.sin(t * 1.3), smirk: 1 }); c.restore();
  box(c, -14, -154 + bob, 28, 22, 4, '#5d7290', 5); box(c, -78, -246 + bob, 156, 96, 30, '#8fb3d9', 6); box(c, -62, -232 + bob, 124, 68, 20, '#10263a', 4); eyes(c, 0, -206 + bob, 27, 15, { lx: o.look ?? 0, ly: o.ly ?? 0, wide: o.wide ?? 0, blink: K.blinkAt(t, 3) }); mouth(c, 0, -180 + bob, 15, 0, { smile: o.smile ?? 0.5 }); c.beginPath(); c.moveTo(-16, -181 + bob); c.quadraticCurveTo(0, -181 + bob + (o.smile ?? 0.5) * 15, 16, -181 + bob); c.lineWidth = 5; c.lineCap = 'round'; c.strokeStyle = '#7fe3ff'; c.stroke();
  line(c, [[0, -246 + bob], [0, -274 + bob]], INK, 7); disc(c, 0, -282 + bob, 11, Math.floor(t * 2) % 2 ? '#7fe3ff' : '#3fa9d6', 4); if (o.hat) { box(c, -44, -262 + bob, 88, 16, 3, INK, 3); box(c, -70, -276 + bob, 140, 14, 3, INK, 3); }
});

const OYUN = {
  // rafta tek çay, iki garson aynı anda bakar
  YARIS_01: {
    sfx: D => [[0.5, 'glass', 0.5], [D * 0.3, 'pop', 0.8], [D * 0.36, 'pop', 0.8], [D * 0.56, 'whoosh', 1], [D * 0.62, 'glass', 0.8], [D * 0.74, 'clunk', 0.9], [D * 0.8, 'alarm', 0.6]].filter(x => x[1] !== 'pop').concat([[D * 0.3, 'blip', 0.7], [D * 0.36, 'blip', 0.7]]),
    draw(c, u, D, t) {
      const look = D * 0.3, grab = D * 0.56, oops = D * 0.74, g = E.inOutCubic(clamp((u - grab) / 0.5));
      bg(c, '#2a2118', '#17110c'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.025)'; c.fillRect(i * 150, 0, 75, 720); }
      c.fillStyle = '#4a3420'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6);
      // raf ve sayaç
      box(c, 440, 330, 400, 26, 6, '#7a4a22', 6); for (const k of [-1, 1]) line(c, [[640 + k * 150, 356], [640 + k * 150, 400]], INK, 9);
      const n = u < grab + 0.25 ? 1 : u < oops ? 0 : -1; box(c, 520, 70, 240, 110, 14, '#0b111a', 6, n < 0 ? RED : GREY); txt(c, 'STOK', 640, 108, 28, { col: DIM }); txt(c, n < 0 ? '−1' : String(n), 640, 168, 62, { col: n < 0 ? (Math.floor(u * 6) % 2 ? RED : '#ff9b8f') : n ? OK : YEL, mono: true });
      // çay
      const gx = lerp(640, 372, g), gy = lerp(330, 432, g) - Math.sin(g * Math.PI) * 60; at(c, gx, gy, Math.sin(u * 2) * 0.02, 1.15, undefined, () => teaGlass(c, 0, 0, t, 0.9));
      // garsonlar
      const rx = 960, lx = 310, seen = u > look, e1 = u > oops;
      kisi(c, lx, 600, 1.45, SKY, { apron: 1, lx: seen && !e1 ? 0.8 : e1 ? 0.2 : 0, ly: seen && u < grab ? -0.5 : 0, smile: u > grab ? 0.9 : 0.4, hand: g > 0 ? [lerp(54, 46, g), lerp(-56, -104, g)] : [54, -56] });
      kisi(c, rx, 600, 1.45, GREEN, { apron: 1, flip: -1, hair: '#1c1c22', lx: seen && u < grab ? 0.8 : 0, ly: seen && u < grab ? -0.5 : 0, wide: e1 ? 1 : 0, open: e1 ? 0.8 : 0, smile: e1 ? -0.6 : 0.4, hand: g > 0 ? [lerp(54, 88, g * (1 - clamp((u - grab - 0.9) / 0.5))), lerp(-56, -130, g * (1 - clamp((u - grab - 0.9) / 0.5)))] : [54, -56] });
      if (u < grab) { balon(c, 300, 270, '1 tane var', pop(u, look, 15, 7)); balon(c, 980, 270, '1 tane var', pop(u, look + D * 0.06, 15, 7)); }
      if (e1) { const q = pop(u, oops, 15, 6); at(c, 980, 290, 0.05, q, q, () => txt(c, 'çay yok!', 0, 0, 64, { col: RED, st: CREAM, lw: 16 })); }
      // Bay Bug rafın altında, iki garsona da "var" işareti
      const up = ease(u, look - 0.6, look, E.outBack); c.save(); c.beginPath(); c.rect(0, 0, 1280, 562); c.clip(); bug2d(c, 640, 560 + (1 - up) * 260, 0.95, { t, look: Math.sin(u * 2.4), armL: u > look ? [-84, -150] : null, armR: u > look ? [84, -150] : null, smirk: 1 }); c.restore();
    },
  },
  // terazi: 0.1 + 0.2 ile 0.3 dengede durmaz
  ONDALIK_01: {
    sfx: D => [[0.4, 'thud', 0.7], [1.2, 'thud', 0.7], [D * 0.36, 'thud', 0.9], [D * 0.5, 'boing', 0.6], [D * 0.62, 'whoosh', 0.9], [D * 0.68, 'blip2', 0.8]],
    draw(c, u, D, t) {
      const third = D * 0.36, tilt = D * 0.5, zoom = E.inOutCubic(clamp((u - D * 0.62) / 0.8)), Z = 1 + zoom * 1.3;
      const a = u > tilt ? -0.075 + wobble(u - tilt, 9, 2.6) * 0.06 : u > third + 0.4 ? wobble(u - third - 0.4, 12, 4) * 0.1 : u > 0.9 ? -0.16 + wobble(u - 0.9, 10, 4) * 0.08 : 0;
      bg(c, '#1d2c4d', '#0f1830'); K.rays(c, 640, 330, 16, u * 0.06, 'rgba(255,255,255,.02)');
      c.save(); c.translate(640, 330); c.scale(Z, Z); c.translate(-lerp(640, 400, zoom), -lerp(330, 345, zoom));
      c.fillStyle = '#26365a'; c.fillRect(-400, 575, 2100, 400); line(c, [[-400, 575], [1700, 575]], INK, 6);
      box(c, 620, 190, 40, 385, 8, '#b9862f', 6); box(c, 500, 556, 280, 36, 10, '#b9862f', 6); disc(c, 640, 190, 26, YEL, 6);
      const arm = 290, pan = k => [640 + k * arm * Math.cos(a), 190 + k * arm * Math.sin(a)]; line(c, [pan(-1), pan(1)], INK, 26); line(c, [pan(-1), pan(1)], '#e0a83f', 15);
      for (const k of [-1, 1]) {
        const [x, y] = pan(k); line(c, [[x - 100, y + 210], [x, y], [x + 100, y + 210]], INK, 5); const py = y + 214;
        const kutu = (dx, w, s, col, t0) => { const q = clamp((u - t0) / 0.35); if (q <= 0) return; const yy = py - 8 - (1 - E.inCubic(q)) * 420; box(c, x + dx - w / 2, yy - 92, w, 92, 12, col, 6); txt(c, s, x + dx, yy - 14, 40, { col: INK, mono: true }); eyes(c, x + dx, yy - 66, 14, 9, { lx: k * -0.6, wide: u > tilt ? 0.7 : 0 }); };
        if (k < 0) { kutu(-52, 96, '0.1', SKY, 0.1); kutu(52, 96, '0.2', GREEN, 0.85); } else kutu(0, 120, '0.3', ORANGE, third);
        inked(c, p => { p.moveTo(x - 124, py - 6); p.quadraticCurveTo(x, py + 64, x + 124, py - 6); p.closePath(); }, '#e0a83f', 6);
        if (k < 0 && u > tilt - 0.5) { const q = ease(u, tilt - 0.5, tilt, E.outBack); bug2d(c, x, py - 4 - (1 - q) * 190, 0.2 * q, { t, smirk: 1, armL: [-70, -190], armR: [70, -190] }); }
      }
      c.restore();
      if (zoom > 0.5) { const q = ease(u, D * 0.62 + 0.6, D * 0.62 + 1.1); c.globalAlpha = q; line(c, [[640, 330 - 8], [640, 180]], WHITE, 4); c.globalAlpha = 1; box(c, 250, 96, 780, 96, 14, '#0b111a', 5, YEL); txt(c, '0.1 + 0.2 = ', 280, 160, 46, { al: 'left', col: WHITE, mono: true }); const n = Math.floor(q * 19); txt(c, '0.30000000000000004'.slice(0, n), 600, 160, 36, { al: 'left', col: '#ff9b8f', mono: true }); }
    },
  },
  // kilometre sayacı dolar, eksiye döner
  TASMA_01: {
    sfx: D => [[0.2, 'hum', 0.5], [D * 0.3, 'tickloud', 0.8], [D * 0.5, 'tickloud', 0.9], [D * 0.56, 'riser', 0.6], [D * 0.68, 'alarm', 0.7], [D * 0.68, 'thud', 0.9]],
    draw(c, u, D, t) {
      const A = D * 0.5, N = D * 0.68, n = u < A ? 2147483640 + Math.min(7, Math.floor(u / A * 8)) : 2147483647, neg = u > N, spin = u > A + 0.4 && !neg;
      bg(c, '#f0a94a', '#f7d89a'); K.rays(c, 640, 470, 18, u * 0.1, 'rgba(255,255,255,.14)'); for (let i = 0; i < 4; i++) K.cloud(c, ((hash(i) * 1500 - u * 60 * (1 + hash(i + 4))) % 1500 + 1500) % 1500 - 110, 60 + hash(i + 2) * 70, 0.5 + hash(i) * 0.3);
      c.fillStyle = '#4b5563'; c.fillRect(-20, 500, 1320, 260); line(c, [[-20, 500], [1300, 500]], INK, 6); for (let i = 0; i < 9; i++) { const x = ((i * 180 - u * 420) % 1620 + 1620) % 1620 - 160; c.fillStyle = CREAM; c.fillRect(x, 560, 90, 12); }
      const sh = spin ? Math.sin(u * 50) * 4 : neg ? wobble(u - N, 30, 6) * 8 : 0;
      at(c, 640 + sh, 220, 0, 1, 1, () => { box(c, -420, -90, 840, 180, 26, '#20242c', 8); box(c, -392, -62, 784, 124, 14, '#0b0f16', 5);
        const s = neg ? '-2147483648' : spin ? Array.from({ length: 10 }, (_, i) => String(Math.floor(hash(Math.floor(u * 24) + i) * 10))).join('') : String(n);
        const w = 768 / s.length; [...s].forEach((ch, i) => { box(c, -384 + i * w + 2, -54, w - 4, 108, 8, neg ? '#3a0f12' : '#1c2531', 3, '#394658'); txt(c, ch, -384 + (i + 0.5) * w, 30, 74, { col: neg ? '#ff8a7d' : CREAM, mono: true }); }); });
      at(c, 420 + Math.sin(u * 2) * 10, 560 + Math.abs(Math.sin(u * 16)) * 3, 0, 1, 1, () => { shadow(c, 0, 26, 150); inked(c, p => { p.moveTo(-130, 0); p.lineTo(-130, -44); p.quadraticCurveTo(-124, -60, -84, -62); p.lineTo(-52, -112); p.lineTo(50, -112); p.lineTo(88, -60); p.quadraticCurveTo(136, -54, 136, -20); p.lineTo(136, 0); p.closePath(); }, RED, 6); box(c, -40, -98, 38, 36, 4, SKY, 4); box(c, 8, -98, 44, 36, 4, SKY, 4); for (const k of [-1, 1]) at(c, k * 78, 4, u * 9, 1, 1, () => { disc(c, 0, 0, 30, '#1b1f27', 5); disc(c, 0, 0, 12, GREY, 3); line(c, [[0, 0], [0, -24]], WHITE, 4); }); eyes(c, 96, -34, 11, 8, { lx: 0.6, wide: neg ? 1 : 0 }); });
      const pull = ease(u, A, A + 0.4); bug2d(c, 1090, 572, 0.95, { t, flip: -1, look: -0.6, smirk: 1, armR: u > A ? [70, lerp(-200, -120, pull)] : null, rot: Math.sin(u * 2) * 0.03 });
      if (neg) { const q = pop(u, N, 15, 6); at(c, 640, 380, -0.04, q, q, () => txt(c, 'eksiye döndü', 0, 0, 66, { col: RED, st: CREAM, lw: 16 })); }
    },
  },
  // beş basamak, altıncıda boşluk
  SINIR_01: {
    sfx: D => [...[0, 1, 2, 3, 4].map(i => [D * 0.06 + i * D * 0.065, 'clunk', 0.5]), [D * 0.44, 'whoosh', 1], [D * 0.5, 'boing', 0.7], [D * 0.72, 'blip', 0.7]],
    draw(c, u, D, t) {
      const st = D * 0.065, t0 = D * 0.06, fall = D * 0.44; bg(c, '#3a7fc4', '#bfe3f5'); for (let i = 0; i < 5; i++) K.cloud(c, (hash(i) * 1400 + u * 14) % 1400 - 60, 90 + hash(i + 2) * 200, 0.5 + hash(i + 1) * 0.4);
      c.fillStyle = '#4f9a55'; c.fillRect(-20, 600, 1320, 160); line(c, [[-20, 600], [1300, 600]], INK, 6);
      const X = i => 250 + i * 130, Y = i => 560 - i * 62; for (let i = 0; i < 5; i++) { box(c, X(i) - 65, Y(i), 130, 620 - Y(i), 4, '#d9b27a', 6); txt(c, String(i), X(i), Y(i) + 48, 40, { col: INK, mono: true }); }
      const gx = X(5), gy = Y(5); c.setLineDash([14, 10]); line(c, [[gx - 62, gy], [gx + 62, gy], [gx + 62, gy + 120]], 'rgba(11,17,26,.55)', 5); line(c, [[gx - 62, gy], [gx - 62, gy + 120]], 'rgba(11,17,26,.55)', 5); c.setLineDash([]); txt(c, '5 ?', gx, gy + 60, 44, { col: RED, st: CREAM, lw: 10, mono: true });
      bug2d(c, gx + 170, gy - 8 + Math.sin(u * 3) * 8, 0.72, { t, flip: -1, look: -0.7, smirk: 1, armL: u < fall ? null : [-70, -190] }); inked(c, p => p.ellipse(gx + 170, gy + 2 + Math.sin(u * 3) * 8, 78, 22, 0, 0, TAU), WHITE, 5);
      const i = clamp((u - t0) / st, 0, 4), k = Math.floor(i), f = E.inOutCubic(i - k); let x = lerp(X(k), X(Math.min(4, k + 1)), f), y = lerp(Y(k), Y(Math.min(4, k + 1)), f) - Math.sin(Math.PI * (i - k)) * 44, rot = 0;
      if (u > fall) { const v = u - fall; x = X(4) + Math.min(1, v * 2.2) * 130; y = Y(4) - Math.sin(Math.min(1, v * 2.2) * Math.PI) * 50 + Math.max(0, v - 0.4) ** 2 * 1500; rot = Math.max(0, v - 0.4) * 3; y = Math.min(y, 590); if (y >= 590) { rot = 1.5; x = X(5) + 40; } }
      kisi(c, x, y, 0.95, ORANGE, { rot: y >= 590 ? -1.4 : rot * 0.4, wide: u > fall + 0.2 ? 1 : 0, open: u > fall + 0.2 && y < 590 ? 0.9 : 0, lx: 0.6, hand: u > fall ? [60, -140] : [54, -56], handL: u > fall ? [-60, -140] : [-54, -56] });
      if (u > fall + 1.05) puff(c, X(5) + 30, 600, u, fall + 1.05, 110, '#e7ddcf', 0.8); if (u > D * 0.72) { const q = pop(u, D * 0.72, 15, 7); box(c, 300, 50, 520 * Math.min(1, q), 92, 16, '#0b111a', 5, YEL); if (q > 0.7) txt(c, '5 eleman: 0 1 2 3 4', 560, 112, 42, { col: YEL, mono: true }); }
    },
  },
  // kargocunun boş kutusu
  BOS_01: {
    sfx: D => [[0.3, 'thud', 0.6], [D * 0.3, 'whoosh', 0.7], [D * 0.5, 'clunk', 0.8], [D * 0.62, 'flutter', 0.6], [D * 0.66, 'boing', 0.6]],
    draw(c, u, D, t) {
      const give = D * 0.3, open = D * 0.52; bg(c, '#eddcb8', '#cfae7a'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(120,80,30,.06)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#a9794a'; c.fillRect(-20, 580, 1320, 180); line(c, [[-20, 580], [1300, 580]], INK, 6);
      box(c, 900, 190, 210, 390, 8, '#7a4a22', 7); disc(c, 930, 400, 11, YEL, 4); txt(c, '7', 1005, 260, 50, { col: CREAM });
      const g = E.inOutCubic(clamp((u - give) / 0.9)), bx = lerp(370, 640, g), by = 470 - Math.sin(g * Math.PI) * 60, op = ease(u, open, open + 0.4, E.outBack);
      kisi(c, 270, 600, 1.45, '#8a5a2b', { hair: '#8a5a2b', lx: 0.7, hand: g < 0.5 ? [72, -84] : [54, -56], smile: 0.9 });
      const shock = u > open + 0.5; kisi(c, 800, 600, 1.45, PURPLE, { flip: -1, hair: '#222', lx: 0.7, ly: shock ? 0.5 : 0, hand: g > 0.6 ? [76, -86] : [54, -56], wide: shock ? 1 : 0, open: shock ? 0.6 : 0, smile: shock ? -0.5 : 0.7 });
      at(c, bx, by, Math.sin(u * 3) * 0.02 * (1 - op), 1, 1, () => { box(c, -84, -62, 168, 124, 6, '#c98f4e', 6); if (op > 0.05) { inked(c, p => p.ellipse(0, -60, 78, 20, 0, 0, TAU), '#3a2410', 5); for (const k of [-1, 1]) at(c, k * 84, -62, k * (0.4 + op * 1.2), 1, 1, () => box(c, k > 0 ? 0 : -70, -10, 70, 18, 3, '#e0ab68', 5)); } else box(c, -18, -62, 36, 124, 0, '#e8d3a8', 4); txt(c, 'ADRES', 0, 24, 30, { col: INK }); });
      if (shock) { const q = pop(u, open + 0.5, 15, 7); at(c, 640, 300, 0, q, q, () => txt(c, 'None', 0, 0, 92, { col: RED, st: CREAM, lw: 18, mono: true })); }
      const run = ease(u, open + 0.2, open + 2.2, E.inOutCubic), bugx = 640 + run * 470; if (u > open + 0.1) at(c, 0, 0, 0, 1, 1, () => { const hop = Math.abs(Math.sin(u * 9)) * 18 * (run < 1 ? 1 : 0); disc(c, bugx + 52, 520 - hop, 46, '#d9c08a', 6); txt(c, 'adres', bugx + 52, 528 - hop, 22, { col: INK }); bug2d(c, bugx, 604 - hop, 0.8, { t, smirk: 1, look: 0.7, armR: [70, -120] }); });
    },
  },
  // iki şehir, iki ayrı dokuz
  SAAT_01: {
    sfx: D => [[0.4, 'tickloud', 0.6], [D * 0.32, 'bell', 0.8], [D * 0.52, 'bell', 0.8], [D * 0.74, 'low', 0.6]].map(x => [x[0], x[1] === 'bell' ? 'ping' : x[1], x[2]]),
    draw(c, u, D, t) {
      const A = D * 0.3, B = D * 0.5, C2 = D * 0.72; c.save();
      for (const k of [0, 1]) { c.save(); c.beginPath(); c.rect(k * 640, 0, 640, 720); c.clip(); c.translate(k * 640, 0); const g = c.createLinearGradient(0, 0, 0, 720); g.addColorStop(0, k ? '#5b6f86' : '#f2a65a'); g.addColorStop(1, k ? '#aebccb' : '#fbe0b0'); c.fillStyle = g; c.fillRect(0, 0, 640, 720);
        if (k) { for (let i = 0; i < 26; i++) { const y = (hash(i) * 760 + u * 520) % 760 - 20; line(c, [[hash(i + 9) * 640, y], [hash(i + 9) * 640 - 8, y + 26]], 'rgba(255,255,255,.35)', 3); } box(c, 440, 170, 84, 410, 4, '#7c6a4a', 6); inked(c, p => { p.moveTo(430, 172); p.lineTo(482, 70); p.lineTo(534, 172); p.closePath(); }, '#5c4c34', 6); } else { inked(c, p => { p.moveTo(70, 580); p.lineTo(70, 430); p.arc(190, 430, 120, Math.PI, TAU); p.lineTo(310, 580); p.closePath(); }, '#8fa1ba', 6); for (const x of [46, 334]) { box(c, x - 13, 240, 26, 340, 4, '#aebdd2', 5); inked(c, p => { p.moveTo(x - 18, 242); p.lineTo(x, 180); p.lineTo(x + 18, 242); p.closePath(); }, '#5d7290', 5); } }
        c.fillStyle = k ? '#4a5563' : '#a9794a'; c.fillRect(0, 580, 640, 140); line(c, [[0, 580], [640, 580]], INK, 6); txt(c, k ? 'Londra' : 'İstanbul', k ? 320 : 400, 72, 50, { col: WHITE, st: INK, lw: 12 });
        const wait = u > (k ? B : A), sad = u > C2; kisi(c, k ? 220 : 480, 602, 1.35, k ? SKY : ORANGE, { flip: k ? -1 : 1, lx: 0.6, ly: sad ? 0.5 : 0, smile: sad ? -0.7 : 0.6, apron: 0 });
        at(c, k ? 300 : 320, 230, 0, 1, 1, () => { const hh = 9; disc(c, 0, 0, 96, CREAM, 8); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; line(c, [[Math.sin(a) * 78, -Math.cos(a) * 78], [Math.sin(a) * 88, -Math.cos(a) * 88]], INK, 5); } const s = ease(u, k ? B - 1 : A - 1, k ? B : A), a1 = hh / 12 * TAU - (1 - s) * 0.5, a2 = -(1 - s) * TAU; line(c, [[0, 0], [Math.sin(a1) * 48, -Math.cos(a1) * 48]], INK, 10); line(c, [[0, 0], [Math.sin(a2) * 72, -Math.cos(a2) * 72]], RED, 7); if (wait) txt(c, '9:00', -190, 20, 54, { col: WHITE, st: INK, lw: 12, mono: true }); });
        c.restore(); }
      c.restore(); line(c, [[640, 0], [640, 720]], INK, 10); const up = ease(u, D * 0.08, D * 0.16, E.outBack); bug2d(c, 640, 604 + (1 - up) * 320, 0.95, { t, look: Math.sin(u * 2.2), smirk: 1, armL: [-92, -170], armR: [92, -170] }); for (const k of [-1, 1]) if (up > 0.5) box(c, 640 + k * 92 - 34, 604 - 170 - 78, 68, 56, 8, CREAM, 5), txt(c, '9', 640 + k * 92, 604 - 132 - 78 + 2, 44, { col: INK, mono: true });
    },
  },
  // 2 metre ile 2 santimetre
  BIRIM_01: {
    sfx: D => [[0.4, 'type', 0.5], [D * 0.3, 'whoosh', 0.9], [D * 0.52, 'clunk', 0.6], [D * 0.68, 'boing', 0.8]],
    draw(c, u, D, t) {
      const send = D * 0.28, got = send + 1.1, show = D * 0.66; bg(c, '#2d4a5e', '#1a2d3d'); c.fillStyle = '#6b4a2b'; c.fillRect(-20, 580, 1320, 180); line(c, [[-20, 580], [1300, 580]], INK, 6); line(c, [[640, 40], [640, 580]], 'rgba(255,255,255,.14)', 5);
      at(c, 420, 580, 0, 1, 1, () => { c.setLineDash([16, 12]); line(c, [[-80, 0], [-80, -380], [80, -380], [80, 0]], 'rgba(255,255,255,.6)', 5); c.setLineDash([]); const q = ease(u, 0.2, 1.4); line(c, [[120, 0], [120, -380 * q]], YEL, 12); for (let i = 1; i < 10; i++) if (i * 38 < 380 * q) line(c, [[110, -i * 38], [126, -i * 38]], INK, 4); if (q > 0.95) txt(c, '2 m', 178, -190, 48, { col: YEL, st: INK, lw: 10 }); });
      kisi(c, 200, 602, 1.45, ORANGE, { lx: 0.6, hair: '#9a9aa5', hand: [80, -110] });
      const f = E.inOutCubic(clamp((u - send) / 1.1)); if (u > send - 0.6 && u < show) at(c, lerp(300, 880, f), 300 - Math.sin(f * Math.PI) * 120, Math.sin(u * 5) * 0.05, 1, 1, () => { box(c, -62, -50, 124, 100, 8, CREAM, 6); txt(c, '2', 0, 28, 80, { col: INK, mono: true }); });
      const ring = u > got; kisi(c, 1100, 602, 1.45, GREEN, { flip: -1, lx: 0.6, hair: '#3a2410', smile: u > show ? -0.5 : 0.5, wide: u > show ? 1 : 0, ly: u > show ? 0.7 : 0 }); if (ring && u < show) balon(c, 1100, 170, '2 cm herhalde', pop(u, got, 15, 7), 300);
      if (u > got + 0.8) { const q = pop(u, got + 0.8, 18, 7); at(c, 900, 580, 0, q, q, () => { box(c, -24, -44, 48, 44, 3, '#b9793a', 5); line(c, [[0, -42], [0, -3]], INK, 3); disc(c, -6, -22, 2.5, YEL, 0); disc(c, 6, -22, 2.5, YEL, 0); }); if (u > show) { const z = pop(u, show, 15, 7); at(c, 900, 250, -0.04, z, z, () => txt(c, 'dolap bu mu?', 0, 0, 56, { col: RED, st: CREAM, lw: 14 })); } }
      const up = ease(u, 0.6, 1.2, E.outBack); bug2d(c, 640, 604 + (1 - up) * 320, 0.85, { t, look: u < got ? -0.5 : 0.6, smirk: 1, armR: [Math.sin(u * 9) * 10 + 80, -190], armL: u > send ? [-74, -160] : null });
    },
  },
  // kapıdaki liste: ısparta / isparta
  HARF_01: {
    sfx: D => [[0.3, 'type', 0.5], [D * 0.34, 'clunk', 0.7], [D * 0.42, 'drop', 0.7], [D * 0.66, 'alarm', 0.6]].map(x => [x[0], x[1] === 'drop' ? 'blip2' : x[1], x[2]]),
    draw(c, u, D, t) {
      const conv = D * 0.34, dot = D * 0.44, no = D * 0.66; bg(c, '#3b2a4a', '#221733'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.03)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#5a4530'; c.fillRect(-20, 580, 1320, 180); line(c, [[-20, 580], [1300, 580]], INK, 6);
      box(c, 1000, 130, 220, 450, 10, '#8a5a2b', 8); disc(c, 1036, 370, 13, YEL, 4); box(c, 90, 90, 300, 220, 10, CREAM, 6); txt(c, 'LİSTE', 240, 138, 36, { col: '#8a1a10' }); ['ankara', 'ısparta', 'samsun'].forEach((s, i) => txt(c, s, 120, 188 + i * 48, 40, { al: 'left', col: INK, mono: true }));
      const kart = u < conv ? 'ISPARTA' : 'ısparta'; at(c, 660, 210, Math.sin(u * 1.4) * 0.02, 1, 1, () => { box(c, -190, -76, 380, 140, 18, WHITE, 7); txt(c, u < conv ? 'kart' : 'küçük harf', 0, -32, 28, { col: '#6b7280' }); const px = 72; if (u < conv) txt(c, kart, 0, 44, px, { col: INK, mono: true }); else { const s = u < dot + 0.35 ? 'ısparta' : 'isparta'; txt(c, s, 0, 44, px, { col: u < dot + 0.35 ? INK : RED, mono: true }); } });
      const dy = u > dot ? E.inCubic(clamp((u - dot) / 0.35)) : 0; if (u > dot - 0.8 && dy < 1) disc(c, 660 - 129, lerp(60, 200, dy), 9, RED, 4);
      const hold = u > dot - 0.8 && u < dot; bug2d(c, 530, 120 + (u < dot - 1.4 ? -200 : 0) + Math.sin(u * 3) * 5, 0.5, { t, sit: true, smirk: 1, look: 0.2, armR: hold ? [10, 40] : null });
      const rej = u > no; kisi(c, 880, 602, 1.45, '#3c4658', { flip: -1, hair: '#111', lx: 0.8, mood: -0.5, smile: -0.2, hand: rej ? [66, -150] : [54, -56] }); kisi(c, 560, 602, 1.35, YEL, { lx: 0.8, smile: rej ? -0.7 : 0.6, wide: rej ? 0.8 : 0, open: rej ? 0.3 : 0 });
      if (rej) { const q = pop(u, no, 15, 7); at(c, 760, 360, -0.05, q, q, () => txt(c, 'listede yok!', 0, 0, 62, { col: RED, st: CREAM, lw: 15 })); }
    },
  },
  // sipariş kâğıdındaki ikinci satır
  GIRDI_01: {
    sfx: D => [[0.3, 'paper', 0.8], [D * 0.36, 'paper', 0.8], [D * 0.62, 'ping', 1], [D * 0.64, 'crash', 0.6], [D * 0.72, 'glass', 0.5]],
    draw(c, u, D, t) {
      const read = D * 0.34, open = D * 0.62, g = E.inOutCubic(clamp((u - D * 0.2) / 0.8)); bg(c, '#4a2f24', '#2b1a13'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.03)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#6b4a2b'; c.fillRect(-20, 580, 1320, 180); line(c, [[-20, 580], [1300, 580]], INK, 6);
      box(c, 830, 430, 380, 150, 8, '#7a4a22', 7); const o = ease(u, open, open + 0.3, E.outBack); at(c, 1020, 430, 0, 1, 1, () => { box(c, -100, -130, 200, 130, 12, '#9aa7b8', 7); box(c, -70, -112, 140, 46, 6, '#0d2a20', 4); txt(c, o > 0.2 ? 'AÇIK' : '0,00', 0, -78, 32, { col: o > 0.2 ? RED : OK, mono: true }); for (let i = 0; i < 6; i++) box(c, -66 + (i % 3) * 48, -54 + Math.floor(i / 3) * 24, 36, 16, 3, CREAM, 2); box(c, -90 - o * 10, 4 - o * 6, 180 + o * 20, 34 + o * 14, 5, '#5d6b7d', 6); });
      if (u > open) burst(c, 1020, 420, u, open, { n: 30, seed: 4, speed: 620, life: 1.6, draw: (q, i) => disc(q, 0, 0, 13, i % 2 ? YEL : '#ffd75e', 4) }); if (u > open + 0.8) burst(c, 1020, 420, u, open + 0.8, { n: 22, seed: 9, speed: 520, life: 1.5, draw: q => disc(q, 0, 0, 12, YEL, 4) });
      kisi(c, 190, 602, 1.35, PURPLE, { lx: 0.7, hand: g < 0.5 ? [70, -120] : [54, -56] }); kisi(c, 740, 602, 1.45, SKY, { apron: 1, lx: u < open ? -0.6 : 0.7, smile: 0.5, hand: u > open - 0.4 ? [80, -110] : [54, -56], handL: g > 0.5 && u < open - 0.4 ? [-70, -110] : [-54, -56] });
      const big = ease(u, read, read + 0.5, E.outBack); at(c, lerp(lerp(280, 640, g), 470, big), lerp(440, 270, big), -0.03, lerp(0.5, 1.25, big), undefined, () => { box(c, -120, -120, 240, 240, 6, CREAM, 6); txt(c, 'SİPARİŞ', 0, -76, 34, { col: '#8a1a10' }); txt(c, '2 çay', -92, -16, 40, { al: 'left', col: INK }); const q = u > read + 0.6; txt(c, 'kasayı aç', -92, 52, 40, { al: 'left', col: q ? RED : INK }); if (q) line(c, [[-96, 66], [-96 + 190 * ease(u, read + 0.6, read + 1), 66]], RED, 6); });
      bug2d(c, 1170, 430, 0.55, { t, flip: -1, sit: true, smirk: 1, look: -0.6, armL: u > open ? [-70, -190] : null, armR: u > open ? [70, -190] : null });
    },
  },
  // akvaryum ve deniz
  ORTAM_01: {
    sfx: D => [[0.3, 'hum', 0.4], [D * 0.42, 'whoosh', 0.9], [D * 0.5, 'splash', 0.8], [D * 0.66, 'boing', 0.6]].map(x => [x[0], x[1] === 'splash' ? 'glass' : x[1], x[2]]),
    draw(c, u, D, t) {
      const go = D * 0.4, land = go + 1.0, sad = D * 0.62, f = E.inOutCubic(clamp((u - go) / 1.0)); bg(c, '#f3d9a6', '#e6bd7c'); c.fillStyle = '#2f7fb8'; c.fillRect(640, 270, 700, 500); for (let i = 0; i < 3; i++) { c.fillStyle = `rgba(255,255,255,${0.1 - i * 0.025})`; c.beginPath(); for (let x = 640; x <= 1290; x += 20) c.lineTo(x, 270 + i * 70 + Math.sin(x / 60 + u * 2 + i) * 10); c.lineTo(1290, 320 + i * 70); c.lineTo(640, 320 + i * 70); c.fill(); } line(c, [[640, 0], [640, 720]], INK, 10);
      c.fillStyle = '#a9794a'; c.fillRect(-20, 560, 660, 200); line(c, [[-20, 560], [636, 560]], INK, 6); box(c, 120, 250, 400, 310, 18, 'rgba(120,200,235,.75)', 8); c.fillStyle = '#e9d3a0'; c.fillRect(126, 516, 388, 38); for (const x of [180, 450]) { c.beginPath(); for (let y = 516; y > 380; y -= 8) c.lineTo(x + Math.sin(y / 18 + u * 3) * 10, y); c.lineWidth = 9; c.strokeStyle = '#2f8f55'; c.stroke(); } for (let i = 0; i < 6; i++) disc(c, 400 + Math.sin(u + i) * 10, 510 - ((u * 60 + i * 44) % 240), 5 + i % 3, null, 3, '#fff');
      txt(c, 'evde', 320, 210, 46, { col: INK }); txt(c, 'canlıda', 960, 90, 46, { col: WHITE, st: INK, lw: 11 });
      const sick = u > sad, x = lerp(320 + Math.sin(u * 1.5) * 70, 960, f) + (f === 1 ? Math.sin(u * 14) * (sick ? 3 : 0) : 0), y = lerp(400 + Math.sin(u * 2.4) * 22, 440, f) - Math.sin(f * Math.PI) * 280; const col = sick ? '#a9b86a' : ORANGE;
      at(c, x, y, sick ? 0.25 : Math.sin(u * 2) * 0.06, 1.35, undefined, () => { inked(c, p => { p.moveTo(-60, 0); p.lineTo(-112, -38 + Math.sin(u * 10) * 8); p.lineTo(-112, 38 - Math.sin(u * 10) * 8); p.closePath(); }, col, 6); inked(c, p => p.ellipse(0, 0, 76, 48, 0, 0, TAU), col, 6); c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(-20, -40, 14, 80); eyes(c, 34, -10, 15, 11, { lx: 0.5, wide: sick ? 1 : 0, mood: sick ? -1 : 0 }); mouth(c, 44, 18, 13, sick ? 0.5 : 0, { smile: sick ? -0.8 : 0.9 }); });
      if (u > land - 0.1 && u < land + 0.9) burst(c, 960, 300, u, land - 0.1, { n: 18, seed: 2, speed: 420, life: 0.9, col: ['#bfe6ff', '#fff'] });
      bug2d(c, 1170, 300, 0.8, { t, flip: -1, look: -0.6, smirk: 1, armR: [86, -150 + Math.sin(u * 12) * 14] }); at(c, 1170 - 72, 300 - 128 + Math.sin(u * 12) * 11, 2.6, 1, 1, () => { box(c, -22, -34, 44, 62, 8, WHITE, 5); txt(c, 'tuz', 0, 6, 22, { col: INK }); }); for (let i = 0; i < 8; i++) { const q = (u * 1.4 + i / 8) % 1; c.fillStyle = '#fff'; c.fillRect(1080 - q * 60 + hash(i) * 20, 200 + q * 190, 5, 5); }
      if (sick) { const q = pop(u, sad, 15, 7); at(c, 900, 590, -0.03, q, q, () => txt(c, 'su tuzlu!', 0, 0, 58, { col: RED, st: CREAM, lw: 14 })); }
    },
  },
  // otobüs: bazen yetişir, bazen kaçırır
  KARARSIZ_01: {
    sfx: D => [0, 1, 2].flatMap(i => [[D * (0.16 + i * 0.28), 'whoosh', 0.7], [D * (0.24 + i * 0.28), i === 1 ? 'low' : 'ping', 0.7]]),
    draw(c, u, D, t) {
      const L = D * 0.28, t0 = D * 0.08, i = clamp(Math.floor((u - t0) / L), 0, 2), v = u - t0 - i * L, miss = i === 1; bg(c, '#7fb9e6', '#dff0f8'); K.cloud(c, 240, 110, 0.8); K.cloud(c, 940, 80, 0.6); c.fillStyle = '#b9c2cc'; c.fillRect(-20, 470, 1320, 80); c.fillStyle = '#4b5563'; c.fillRect(-20, 550, 1320, 210); line(c, [[-20, 470], [1300, 470]], INK, 5); line(c, [[-20, 550], [1300, 550]], INK, 5); for (let k = 0; k < 8; k++) { c.fillStyle = CREAM; c.fillRect(k * 180 - 30, 628, 90, 10); }
      box(c, 840, 210, 16, 260, 4, '#5d6b7d', 5); box(c, 790, 150, 116, 80, 12, SKY, 6); txt(c, 'D', 848, 212, 54, { col: WHITE }); box(c, 560, 70, 170, 80, 12, '#0b111a', 5, GREY); txt(c, `${4 + (v > L * 0.28 ? 1 : 0)}. dk`, 645, 126, 46, { col: YEL, mono: true });
      const arrive = miss ? 0.02 : 0.22, go = miss ? 0.2 : 0.62, q = v / L, bx = q < arrive ? lerp(-420, 620, E.outCubic(q / arrive)) : q < go ? 620 : 620 + E.inCubic(clamp((q - go) / 0.3)) * 1200; const inBus = !miss && q > 0.5, px = lerp(1180, 900, ease(q, 0.12, 0.34, E.inOutCubic));
      at(c, bx, 590, 0, 1, 1, () => { box(c, -230, -190, 460, 180, 26, '#e5412f', 7); for (let k = 0; k < 4; k++) box(c, -204 + k * 96, -166, 80, 66, 8, '#cfe9f7', 5); box(c, 180, -160, 38, 140, 6, '#cfe9f7', 5); for (const k of [-1, 1]) { disc(c, k * 130, -4, 38, '#1b1f27', 6); disc(c, k * 130, -4, 15, GREY, 4); } if (inBus) { disc(c, 28, -128, 26, '#ffd9b0', 4); eyes(c, 28, -130, 9, 6, {}); mouth(c, 28, -116, 8, 0, { smile: 0.9 }); } });
      if (!inBus) kisi(c, px, 520, 1.1, GREEN, { flip: -1, lx: 0.6, smile: miss && q > 0.4 ? -0.8 : 0.5, wide: miss && q > 0.35 ? 1 : 0, open: miss && q > 0.35 ? 0.7 : 0, hand: miss && q > 0.35 ? [76, -150] : [54, -56] });
      for (let k = 0; k < 3; k++) { const at0 = t0 + k * L + L * 0.56; if (u > at0) { const z = pop(u, at0, 15, 7); at(c, 120 + k * 130, 250, 0, z, z, () => { disc(c, 0, 0, 50, k === 1 ? RED : GREEN, 6); txt(c, k === 1 ? '✗' : '✓', 0, 22, 62, { col: WHITE }); }); } }
      bug2d(c, 1090, 470, 0.75, { t, flip: -1, look: -0.6, smirk: 1, armL: miss && q > 0.35 ? [-66, -190] : null }); at(c, 1035, 360, Math.sin(u * 3) * 0.2, 1, 1, () => { disc(c, 0, 0, 24, CREAM, 5); line(c, [[0, 0], [Math.sin(u * 5) * 15, -Math.cos(u * 5) * 15]], RED, 4); });
    },
  },
  // kısa battaniye
  GERILEME_01: {
    sfx: D => [[D * 0.36, 'whoosh', 0.8], [D * 0.44, 'boing', 0.5], [D * 0.68, 'whoosh', 0.8], [D * 0.76, 'boing', 0.6]],
    draw(c, u, D, t) {
      const k = key(u, [[D * 0.08, 0], [D * 0.2, 0], [D * 0.36, 1, E.inOutCubic], [D * 0.62, 1], [D * 0.74, 0, E.inOutCubic]]), cold = k > 0.6; bg(c, '#27345c', '#151d38'); disc(c, 1080, 110, 56, '#f3e9c6', 5); box(c, 960, 20, 240, 190, 6, null, 9); line(c, [[1080, 20], [1080, 210]], INK, 7); c.fillStyle = '#4a3a2c'; c.fillRect(-20, 590, 1320, 170); line(c, [[-20, 590], [1300, 590]], INK, 6);
      box(c, 190, 300, 34, 290, 8, '#7a4a22', 6); box(c, 1010, 380, 34, 210, 8, '#7a4a22', 6); box(c, 210, 470, 810, 70, 12, '#8f5a2c', 6); box(c, 222, 430, 790, 56, 18, WHITE, 6); box(c, 240, 380, 150, 66, 28, '#e9eef5', 5);
      // gövde: baş solda, ayaklar sağda
      box(c, 380, 392, 520, 60, 30, '#86b7e8', 6); for (const y of [0, 34]) at(c, 900, 402 + y, 0, 1, 1, () => { const w = cold ? Math.sin(u * 26 + y) * 5 : 0; inked(c, p => p.ellipse(34 + w, 6, 40, 17, 0, 0, TAU), '#ffd9b0', 5); for (let i = 0; i < 3; i++) disc(c, 66 + w, -4 + i * 8, 6, '#ffd9b0', 3); });
      at(c, 330, 398, -0.1, 1, 1, () => { const head = k < 0.4; disc(c, 0, 0, 56, '#ffd9b0', 6); inked(c, p => p.arc(0, -8, 56, Math.PI, TAU), '#4a2d1b', 5); eyes(c, 0, 0, 20, 12, { wide: head || cold ? 0.7 : 0, blink: !cold && !head ? 0.9 : 0, lx: cold ? 0.8 : 0 }); mouth(c, 0, 30, 15, 0.2, { smile: -0.6 }); if (head) for (let i = 0; i < 3; i++) line(c, [[-80 - i * 16, -30 + i * 20 + Math.sin(u * 18) * 4], [-64 - i * 16, -30 + i * 20 - Math.sin(u * 18) * 4]], SKY, 5); });
      const x0 = lerp(430, 300, k), w = 470; inked(c, p => { p.moveTo(x0, 366); p.quadraticCurveTo(x0 + w / 2, 340 + Math.sin(u * 3) * 4, x0 + w, 366); p.lineTo(x0 + w + 14, 520); p.lineTo(x0 - 14, 520); p.closePath(); }, '#c0392b', 7); for (let i = 1; i < 4; i++) line(c, [[x0 + i * w / 4, 358], [x0 + i * w / 4 + 4, 518]], YEL, 9);
      txt(c, k > 0.6 ? 'ayak açık' : k < 0.35 ? 'baş açık' : '', 640, 190, 60, { col: YEL, st: INK, lw: 13 });
      bug2d(c, lerp(130, 1130, k), 604, 0.9, { t, flip: k > 0.5 ? -1 : 1, look: 0.7, smirk: 1, armR: [82, -130 + Math.sin(u * 14) * 12] });
    },
  },
  // ekmek bir sabah küçülür
  PAKET_01: {
    sfx: D => [[0.4, 'thud', 0.5], [D * 0.3, 'thud', 0.5], [D * 0.5, 'whoosh', 0.8], [D * 0.58, 'boing', 0.8], [D * 0.76, 'low', 0.5]],
    draw(c, u, D, t) {
      const ch = D * 0.5, z = u > ch ? ease(u, ch, ch + 0.5, E.outBack) : 0; bg(c, '#5e3325', '#34190f'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.03)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#8a5a2b'; c.fillRect(-20, 500, 1320, 260); line(c, [[-20, 500], [1300, 500]], INK, 7);
      box(c, 60, 90, 250, 110, 12, '#0b111a', 6, YEL); txt(c, 'KÖFTECİ', 185, 162, 50, { col: YEL }); kisi(c, 250, 520, 1.5, WHITE, { hair: '#111', lx: 0.6, wide: z > 0.5 ? 1 : 0, open: z > 0.5 ? 0.5 : 0, smile: z > 0.5 ? -0.5 : 0.8 }); c.fillStyle = '#8a5a2b'; c.fillRect(60, 500, 380, 60); line(c, [[0, 500], [440, 500]], INK, 7);
      box(c, 930, 120, 300, 380, 20, '#7d4a38', 8); inked(c, p => { p.moveTo(980, 470); p.lineTo(980, 330); p.arc(1080, 330, 100, Math.PI, TAU); p.lineTo(1180, 470); p.closePath(); }, '#1c0d08', 7); for (let i = 0; i < 6; i++) { const h = 40 + Math.sin(u * 9 + i * 2) * 16; inked(c, p => { p.moveTo(1000 + i * 28, 468); p.quadraticCurveTo(1004 + i * 28, 468 - h, 1014 + i * 28, 460 - h * 1.3); p.quadraticCurveTo(1030 + i * 28, 468 - h * 0.6, 1028 + i * 28, 468); p.closePath(); }, i % 2 ? ORANGE : YEL, 3); } txt(c, 'FIRIN', 1080, 180, 46, { col: CREAM });
      const w = lerp(340, 130, z), h = lerp(74, 60, z); at(c, 640, 470, z > 0 && z < 1 ? Math.sin(u * 40) * 0.03 : 0, 1, 1, () => { shadow(c, 0, 32, 190); box(c, -w / 2, -8, w, h / 2 + 8, 22, '#d9983f', 6); box(c, -140, -44, 280, 44, 22, '#6b3a1e', 6); for (let i = 0; i < 6; i++) disc(c, -110 + i * 44, -24, 5, '#4a2410', 0); box(c, -118, -58, 236, 18, 9, GREEN, 4); const ty = z * 18; at(c, 0, -70 - ty, z * 0.15, 1, 1, () => { inked(c, p => { p.moveTo(-w / 2, 12); p.quadraticCurveTo(-w / 2, -h, 0, -h); p.quadraticCurveTo(w / 2, -h, w / 2, 12); p.closePath(); }, '#e8ad55', 6); eyes(c, 0, -h * 0.4, 18 * (w / 340 + 0.3), 10, { wide: z }); }); });
      txt(c, u < ch ? 'sürüm 4' : 'sürüm 5', 640, 250, 62, { col: u < ch ? OK : '#ff8a7d', st: INK, lw: 13, mono: true }); if (u > D * 0.76) { const q = pop(u, D * 0.76, 15, 7); at(c, 640, 590, -0.03, q, q, () => txt(c, 'sığmıyor!', 0, 0, 62, { col: RED, st: CREAM, lw: 15 })); }
      const up = ease(u, ch - 0.8, ch - 0.2, E.outBack); c.save(); c.beginPath(); c.rect(0, 0, 1280, 500); c.clip(); bug2d(c, 870, 504 + (1 - up) * 300, 0.85, { t, flip: -1, look: -0.6, smirk: 1 }); if (up > 0.1) at(c, 870, 504 + (1 - up) * 300 - 205, 0, 1, 1, () => { box(c, -40, -12, 80, 24, 6, WHITE, 5); inked(c, p => { p.arc(-24, -24, 24, 0, TAU); p.arc(24, -24, 24, 0, TAU); p.arc(0, -36, 26, 0, TAU); }, WHITE, 4); }); c.restore();
    },
  },
  // yedek lastik de inik
  YEDEK_01: {
    sfx: D => [[0.2, 'hum', 0.5], [D * 0.36, 'boom', 0.6], [D * 0.42, 'low', 0.5], [D * 0.62, 'clunk', 0.8], [D * 0.76, 'flutter', 0.6], [D * 0.78, 'boing', 0.6]],
    draw(c, u, D, t) {
      const pat = D * 0.36, trunk = D * 0.58, flat = D * 0.76, mv = u < pat ? 1 : 0, off = u < pat ? u * 420 : pat * 420; bg(c, '#e88f4f', '#f7d9a0'); disc(c, 1060, 170, 80, '#ffd75e', 6); inked(c, p => { p.moveTo(-20, 470); p.quadraticCurveTo(220, 300, 460, 450); p.quadraticCurveTo(760, 290, 1010, 440); p.quadraticCurveTo(1180, 360, 1300, 430); p.lineTo(1300, 480); p.lineTo(-20, 480); p.closePath(); }, '#b06a3a', 5); c.fillStyle = '#4b5563'; c.fillRect(-20, 470, 1320, 290); line(c, [[-20, 470], [1300, 470]], INK, 6); for (let i = 0; i < 9; i++) { const x = ((i * 180 - off) % 1620 + 1620) % 1620 - 160; c.fillStyle = CREAM; c.fillRect(x, 610, 90, 12); }
      const tilt = u > pat ? 0.05 : 0, lid = ease(u, trunk - 0.6, trunk, E.outBack); at(c, 560, 560 + (mv ? Math.abs(Math.sin(u * 18)) * 4 : 0), tilt, 1.5, undefined, () => { shadow(c, 0, 26, 180); inked(c, p => { p.moveTo(-150, 0); p.lineTo(-150, -46); p.quadraticCurveTo(-144, -62, -92, -64); p.lineTo(-56, -118); p.lineTo(54, -118); p.lineTo(96, -62); p.quadraticCurveTo(152, -56, 152, -20); p.lineTo(152, 0); p.closePath(); }, '#2f7fb8', 6); at(c, -92, -64, -lid * 1.1, 1, 1, () => box(c, -62, -8, 64, 14, 4, '#2f7fb8', 5)); box(c, -44, -104, 42, 38, 4, '#cfe9f7', 4); box(c, 8, -104, 46, 38, 4, '#cfe9f7', 4); disc(c, -90, 2, 31, '#1b1f27', 5); disc(c, -90, 2, 13, GREY, 3); if (u < pat) { disc(c, 90, 2, 31, '#1b1f27', 5); disc(c, 90, 2, 13, GREY, 3); } else { inked(c, p => p.ellipse(90, 16, 40, 16, 0, 0, TAU), '#1b1f27', 5); disc(c, 90, 10, 12, GREY, 3); } eyes(c, 112, -36, 12, 8, { lx: 0.6, wide: u > pat ? 1 : 0, ly: u > pat ? 0.7 : 0 }); });
      if (u > pat && u < pat + 1.2) { puff(c, 700, 570, u, pat, 130, '#e7ddcf', 1); if (u < pat + 0.7) star(c, 700, 560, 90 * Math.min(1.1, pop(u, pat, 12, 6)), 10, 0.5, u, YEL, 6); }
      if (u > pat + 0.5) kisi(c, lerp(760, 250, ease(u, pat + 0.5, trunk - 0.4, E.inOutCubic)), 620, 1.3, GREEN, { flip: u > trunk - 0.4 ? 1 : -1, lx: 0.6, ly: u > flat ? 0.6 : 0, smile: u > flat ? -0.8 : 0.4, wide: u > flat ? 1 : 0, open: u > flat ? 0.5 : 0, hand: u > trunk ? [74, -80] : [54, -56] });
      if (u > trunk) { const q = ease(u, trunk, trunk + 0.5, E.outBack), s = u > flat ? 1 - ease(u, flat, flat + 0.5) * 0.62 : 1; at(c, lerp(360, 370, q), lerp(480, 540, q), 0, 1, 1, () => { inked(c, p => p.ellipse(0, 24 * (1 - s), 54 * (1 + (1 - s) * 0.35), 54 * s, 0, 0, TAU), '#1b1f27', 6); disc(c, 0, 24 * (1 - s), 20 * s + 4, GREY, 4); }); if (q > 0.8 && u < flat) txt(c, 'yedek', 370, 462, 36, { col: WHITE, st: INK, lw: 10 }); if (u > flat) { const z = pop(u, flat + 0.2, 15, 7); at(c, 400, 250, -0.04, z, z, () => txt(c, 'bunun da havası yok', 0, 0, 60, { col: RED, st: CREAM, lw: 15 })); for (let i = 0; i < 5; i++) { const w = ((u - flat) * 1.6 + i / 5) % 1; c.globalAlpha = 1 - w; disc(c, 430 + w * 130, 535 - i * 8, 8 + w * 12, '#f2ead9', 3); } c.globalAlpha = 1; } }
      bug2d(c, 1090, 590, 0.95, { t, flip: -1, look: -0.6, smirk: 1, armL: u > flat ? [-70, -190] : null, armR: [84, -130 + (mv ? 0 : Math.sin(u * 6) * 6)] }); at(c, 1010, 470, -0.6, 1, 1, () => { line(c, [[0, 0], [0, -56]], '#cfd6df', 9); box(c, -18, -4, 36, 22, 6, RED, 5); });
    },
  },
  // ═════════════ Yapay zekâ sorguda
  // emin adam, olmayan sokak
  UYDURMA_01: {
    sfx: D => [[0.5, 'blip', 0.6], [D * 0.36, 'blip2', 0.7], [D * 0.5, 'whoosh', 0.7], [D * 0.74, 'boing', 0.8]],
    draw(c, u, D, t) {
      const tell = D * 0.28, go = D * 0.5, no = D * 0.74, w = E.inOutCubic(clamp((u - go) / (no - go))); bg(c, '#7fb9e6', '#dff0f8'); K.cloud(c, 300, 110, 0.8); K.cloud(c, 900, 80, 0.6);
      for (let i = 0; i < 4; i++) { const h = [230, 300, 260, 320][i]; box(c, 520 + i * 150 + (i > 1 ? 150 : 0), 560 - h, 140, h, 4, ['#d98a6a', '#c9a86a', '#8fa1ba', '#b5796a'][i], 6); for (let k = 0; k < 4; k++) box(c, 545 + i * 150 + (i > 1 ? 150 : 0) + (k % 2) * 56, 590 - h + Math.floor(k / 2) * 80, 36, 46, 3, '#fff3c9', 4); }
      box(c, 820, 300, 150, 260, 0, '#6b5a4a', 6); for (let r = 0; r < 6; r++) for (let k = 0; k < 3; k++) { c.fillStyle = 'rgba(0,0,0,.14)'; c.fillRect(824 + k * 50 + (r % 2) * 20, 304 + r * 43, 44, 3); }
      c.fillStyle = '#9aa3ad'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6);
      robot(c, 230, 602, 1.15, { t, look: 0.8, smile: 0.9, armR: u > tell && u < no ? [96, -150 + Math.sin(u * 3) * 6] : null }); kisi(c, lerp(430, 880, w), 606, 1.2, GREEN, { lx: 0.6, wide: u > no ? 1 : 0, open: u > no ? 0.6 : 0, smile: u > no ? -0.5 : 0.5 });
      if (u > tell && u < no) balon(c, 300, 210, 'sağdan ikinci!', pop(u, tell, 15, 7), 320); if (u > no) { const q = pop(u, no, 15, 7); at(c, 890, 220, -0.04, q, q, () => txt(c, 'sokak yok', 0, 0, 66, { col: RED, st: CREAM, lw: 16 })); }
    },
  },
  // olmayan dükkân, sonradan asılan tabela
  PAKETYOK_01: {
    sfx: D => [[0.4, 'paper', 0.6], [D * 0.38, 'boing', 0.6], [D * 0.62, 'whoosh', 0.7], [D * 0.7, 'thud', 0.9]],
    draw(c, u, D, t) {
      const go = D * 0.2, empty = D * 0.4, night = ease(u, D * 0.5, D * 0.58), sign = D * 0.68; bg(c, '#f3c98a', '#fbe9c9'); c.fillStyle = `rgba(16,24,52,${0.62 * night * (1 - ease(u, sign - 0.4, sign))})`; box(c, 520, 170, 480, 400, 6, '#b9a58a', 7); box(c, 570, 330, 170, 190, 4, '#8d7c66', 6); box(c, 800, 330, 130, 240, 4, '#5d4c38', 6); line(c, [[580, 345], [730, 505]], 'rgba(0,0,0,.35)', 6); line(c, [[730, 345], [580, 505]], 'rgba(0,0,0,.35)', 6);
      c.fillStyle = '#9aa3ad'; c.fillRect(-20, 570, 1320, 200); line(c, [[-20, 570], [1300, 570]], INK, 6);
      if (u < empty + 0.6 || u > 0) robot(c, 180, 612, 1.05, { t, look: 0.7, smile: 0.8, armR: u < go + 0.8 ? [92, -140] : null }); if (u > 0.3 && u < empty) balon(c, 280, 230, 'iyi usta!', pop(u, 0.3, 15, 7), 230);
      const w = E.inOutCubic(clamp((u - go) / 1.2)); kisi(c, lerp(330, 470, w), 612, 1.2, PURPLE, { lx: 0.7, wide: u > empty ? 0.8 : 0, smile: u > empty && u < sign ? -0.6 : 0.5 }); if (u > empty && u < D * 0.6) { const q = pop(u, empty, 15, 7); at(c, 760, 270, 0, q, q, () => txt(c, 'dükkân yok', 0, 0, 58, { col: RED, st: CREAM, lw: 14 })); }
      c.fillStyle = `rgba(12,18,44,${0.6 * night * (1 - ease(u, sign + 0.2, sign + 0.8))})`; c.fillRect(0, 0, 1280, 720);
      if (u > D * 0.58) { const q = ease(u, D * 0.58, sign), drop = E.outBounce ? 1 : 1; bug2d(c, lerp(1340, 1080, q), 606, 0.95, { t, flip: -1, look: -0.6, smirk: 1, armL: u > sign ? null : [-90, -220] }); if (u > sign - 0.5) { const k = ease(u, sign - 0.5, sign, E.outBack); at(c, 760, lerp(40, 225, k), Math.sin(u * 2) * 0.01, 1, 1, () => { box(c, -190, -46, 380, 92, 10, YEL, 7); txt(c, 'USTA BENİM', 0, 18, 50, { col: INK }); }); } }
    },
  },
  // on yıllık tarife
  ESKI_01: {
    sfx: D => [[0.4, 'paper', 0.7], [D * 0.5, 'tickloud', 0.7], [D * 0.66, 'low', 0.5], [D * 0.7, 'boing', 0.5]],
    draw(c, u, D, t) {
      const look = D * 0.2, end = D * 0.64; bg(c, '#c9a27a', '#f0dcc0'); disc(c, 1080, 130, 56, '#f5d27a', 5); c.fillStyle = '#b9c2cc'; c.fillRect(-20, 500, 1320, 70); c.fillStyle = '#4b5563'; c.fillRect(-20, 570, 1320, 200); line(c, [[-20, 500], [1300, 500]], INK, 5); line(c, [[-20, 570], [1300, 570]], INK, 5);
      for (let i = 0; i < 10; i++) { const x = 60 + hash(i) * 1180; c.strokeStyle = '#6f8f3f'; line(c, [[x, 570], [x - 8, 552 - hash(i + 3) * 16]], '#6f8f3f', 5); line(c, [[x + 4, 570], [x + 14, 556]], '#6f8f3f', 5); }
      box(c, 860, 190, 14, 310, 3, '#7a6a55', 5); at(c, 868, 190, 0.14, 1, 1, () => { box(c, -62, -50, 124, 84, 10, '#8fa1ba', 6); txt(c, 'D', 0, 10, 52, { col: '#d7dee8' }); }); box(c, 700, 420, 130, 22, 4, '#7a4a22', 5); for (const k of [-1, 1]) line(c, [[765 + k * 50, 442], [765 + k * 50, 500]], INK, 8);
      robot(c, 260, 560, 1.05, { t, look: 0.7, smile: 0.8, armR: [96, -130] }); kisi(c, 600, 520, 1.15, ORANGE, { lx: 0.7, smile: u > end ? -0.6 : 0.4, wide: u > end ? 0.6 : 0 });
      const z = ease(u, look, look + 0.5, E.outBack) * (1 - ease(u, D * 0.46, D * 0.52)); at(c, lerp(352, 470, z), lerp(400, 250, z), -0.05, lerp(0.35, 1.2, z), undefined, () => { box(c, -120, -90, 240, 180, 6, '#e8d9b0', 6); txt(c, 'TARİFE', 0, -46, 36, { col: '#8a1a10' }); txt(c, '2014', 0, 4, 46, { col: INK, mono: true }); txt(c, '07:00  07:30', 0, 54, 28, { col: INK, mono: true }); });
      if (u > D * 0.5) { const q = ease(u, D * 0.5, D * 0.62); for (let i = 0; i < 3; i++) K.cloud(c, ((u * 160 + i * 500) % 1700) - 200, 70 + i * 40, 0.5); txt(c, `${2014 + Math.floor(q * 10)}`, 1080, 320, 60, { col: WHITE, st: INK, lw: 13, mono: true }); } if (u > end) { const q = pop(u, end, 15, 7); at(c, 560, 140, -0.04, q, q, () => txt(c, 'hat kalkmış', 0, 0, 66, { col: RED, st: CREAM, lw: 16 })); }
      bug2d(c, 780, 424, 0.5, { t, sit: true, look: 0.5, smirk: 1 });
    },
  },
  // yağ lambası ve sökülen ampul
  SUSTUR_01: {
    sfx: D => [[0.3, 'alarm', 0.5], [D * 0.3, 'alarm', 0.4], [D * 0.6, 'clunk', 0.8], [D * 0.82, 'boom', 0.6]],
    draw(c, u, D, t) {
      const pull = D * 0.58, off = D * 0.64, boom = D * 0.84, on = u < off && Math.floor(u * 4) % 2 === 0; bg(c, '#26313f', '#151c26'); box(c, 60, 110, 760, 420, 60, '#1b232e', 8); for (const [x, s] of [[230, 'km'], [640, 'devir']]) { disc(c, x, 300, 130, '#0e141c', 7, '#4b5c74'); for (let i = 0; i < 9; i++) { const a = -2.3 + i * 0.58; line(c, [[x + Math.sin(a) * 100, 300 - Math.cos(a) * 100], [x + Math.sin(a) * 118, 300 - Math.cos(a) * 118]], WHITE, 5); } const a = -1.2 + Math.sin(u * 2 + x) * 0.2; line(c, [[x, 300], [x + Math.sin(a) * 92, 300 - Math.cos(a) * 92]], RED, 7); txt(c, s, x, 380, 28, { col: DIM }); }
      at(c, 435, 440, 0, 1, 1, () => { if (on) { const g = c.createRadialGradient(0, 0, 0, 0, 0, 110); g.addColorStop(0, 'rgba(255,80,60,.7)'); g.addColorStop(1, 'rgba(255,80,60,0)'); c.fillStyle = g; c.fillRect(-110, -110, 220, 220); } box(c, -54, -34, 108, 68, 12, on ? RED : '#3a1a18', 5); txt(c, 'YAĞ', 0, 14, 38, { col: on ? WHITE : '#7a4a46' }); });
      const q = E.inOutCubic(clamp((u - pull + 0.8) / 0.8)); robot(c, lerp(1120, 960, q), 610, 1.25, { t, flip: -1, look: -0.4, smile: 0.9, armL: u > pull - 0.8 ? [-110 - q * 20, -120] : null, armR: u > off ? [86, -190] : null });
      if (u > off) { const k = ease(u, off, off + 0.5, E.outBack); at(c, lerp(435, 900, k), lerp(440, 330, k) - Math.sin(k * Math.PI) * 120, k * 2, 1, 1, () => { disc(c, 0, -14, 24, '#ffe9a8', 5); box(c, -12, 8, 24, 22, 4, GREY, 4); }); balon(c, 1050, 190, 'lamba söndü', pop(u, off + 0.4, 15, 7), 280); }
      if (u > boom) { for (let i = 0; i < 8; i++) { const w = ((u - boom) * 0.8 + i / 8) % 1; c.globalAlpha = 1 - w; disc(c, 120 + hash(i) * 600, 560 - w * 260, 30 + w * 50, '#5a5f68', 0); } c.globalAlpha = 1; star(c, 430, 590, 90 * Math.min(1.1, pop(u, boom, 12, 6)), 11, 0.55, u, ORANGE, 6); }
    },
  },
  // güneşte denenen şemsiye
  MUTLU_01: {
    sfx: D => [[D * 0.2, 'whoosh', 0.5], [D * 0.36, 'ping', 0.6], [D * 0.62, 'rumble', 0.8], [D * 0.76, 'boing', 0.9]],
    draw(c, u, D, t) {
      const st = ease(u, D * 0.58, D * 0.66), flip = u > D * 0.76, open = ease(u, D * 0.12, D * 0.2, E.outBack) * (u > D * 0.26 && u < D * 0.32 ? 0.25 : 1); bg(c, '#6fc0ea', '#d9f0fa'); c.fillStyle = `rgba(24,32,52,${0.8 * st})`; c.fillRect(0, 0, 1280, 720); c.globalAlpha = 1 - st; disc(c, 1080, 130, 70, YEL, 6); c.globalAlpha = 1; for (let i = 0; i < 4; i++) K.cloud(c, 150 + i * 330, 90 + (i % 2) * 40, 0.9, st > 0.5 ? '#5a6472' : '#fff');
      c.fillStyle = '#5fa85a'; c.fillRect(-20, 580, 1320, 200); line(c, [[-20, 580], [1300, 580]], INK, 6); if (st > 0.5) { for (let i = 0; i < 46; i++) { const y = (hash(i) * 900 + u * 1300) % 760 - 20; line(c, [[hash(i + 9) * 1380, y], [hash(i + 9) * 1380 - 40, y + 46]], 'rgba(200,225,255,.55)', 4); } if (Math.floor(u * 3.1) % 5 === 0) { c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(0, 0, 1280, 720); } }
      const sh = st > 0.5 ? Math.sin(u * 22) * 4 : 0; robot(c, 620 + sh, 606, 1.3, { t, look: 0.2, smile: flip ? -0.8 : 0.9, wide: flip ? 1 : 0, armR: [70, -190] });
      at(c, 620 + sh + 91, 606 - 250, flip ? 0.5 : sh * 0.01, 1, 1, () => { line(c, [[0, 0], [0, -150]], '#4a3a2c', 9); const o = flip ? -1 : 1; c.save(); c.translate(0, -150); c.scale(Math.max(0.15, open), o); inked(c, p => { p.moveTo(-190, 30); p.quadraticCurveTo(-170, -110, 0, -120); p.quadraticCurveTo(170, -110, 190, 30); for (let k = 3; k > -4; k -= 2) p.quadraticCurveTo(k * 54, -14, (k - 1) * 48, 30); p.closePath(); }, RED, 6); c.restore(); });
      if (u > D * 0.36 && st < 0.3) balon(c, 330, 250, 'sağlam!', pop(u, D * 0.36, 15, 7)); const up = ease(u, D * 0.6, D * 0.7); bug2d(c, 1080 + (1 - up) * 320, 604, 0.95, { t, flip: -1, look: -0.6, smirk: 1, armL: [-80, -190], armR: [80, -190] });
    },
  },
  // aynayla maç
  TAKLIT_01: {
    sfx: D => [[0.4, 'ping', 0.7], [D * 0.2, 'thud', 0.7], [D * 0.34, 'thud', 0.7], [D * 0.48, 'thud', 0.7], [D * 0.62, 'ping', 1]],
    draw(c, u, D, t) {
      const hit = Math.max(0, Math.sin(u * 5.2)) ** 3 * (u < D * 0.6 ? 1 : 0), win_ = u > D * 0.62; bg(c, '#3a1f2b', '#1d0f16'); K.rays(c, 640, 120, 14, 0, 'rgba(255,220,160,.06)'); c.fillStyle = '#c9b48a'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); for (const y of [300, 390, 480]) line(c, [[0, y], [1280, y]], ['#c0392b', WHITE, SKY][(y - 300) / 90], 9); for (const x of [40, 1240]) box(c, x - 18, 250, 36, 320, 6, '#8a1a10', 6);
      box(c, 660, 170, 400, 410, 16, '#b9862f', 8); box(c, 686, 196, 348, 372, 8, '#a9d3e6', 5); c.save(); c.beginPath(); c.rect(690, 200, 340, 364); c.clip(); robot(c, 860, 606, 1.15, { t, flip: -1, look: 0.4, smile: win_ ? 1 : 0.4, armL: win_ ? [-70, -200] : null, armR: win_ ? [70, -200] : [70 + hit * 60, -120], glove: 1 }); c.globalAlpha = 0.25; c.fillStyle = WHITE; c.beginPath(); c.moveTo(700, 560); c.lineTo(820, 200); c.lineTo(900, 200); c.lineTo(780, 560); c.fill(); c.globalAlpha = 1; c.restore();
      robot(c, 440, 606, 1.15, { t, look: 0.5, smile: win_ ? 1 : 0.4, armL: win_ ? [-70, -200] : null, armR: win_ ? [70, -200] : [70 + hit * 60, -120], glove: 1 }); if (hit > 0.8) star(c, 655, 460, 46, 8, 0.5, u, YEL, 5);
      box(c, 400, 40, 480, 92, 12, '#0b111a', 6, YEL); txt(c, win_ ? 'KAZANDI  12 – 0' : `RAUND ${1 + Math.floor(clamp(u / (D * 0.6)) * 2.9)}`, 640, 104, 48, { col: YEL, mono: true }); bug2d(c, 1160, 590, 0.8, { t, flip: -1, look: -0.6, smirk: 1, armL: win_ ? [-70, -190] : null, armR: win_ ? [70, -190] : null });
    },
  },
  // halının altı
  YUTMA_01: {
    sfx: D => [[0.3, 'crash', 0.6], [D * 0.26, 'whoosh', 0.6], [D * 0.4, 'whoosh', 0.6], [D * 0.76, 'boing', 0.9]],
    draw(c, u, D, t) {
      const sweep = D * 0.22, clean = D * 0.48, step = D * 0.76, k = E.inOutCubic(clamp((u - sweep) / (clean - sweep))); bg(c, '#e9d4c0', '#cfae92'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(140,90,60,.07)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#a9794a'; c.fillRect(-20, 540, 1320, 220); line(c, [[-20, 540], [1300, 540]], INK, 6); box(c, 130, 360, 150, 180, 6, '#8a5a2b', 6); box(c, 980, 130, 180, 220, 6, '#8fb8d6', 7);
      const bump = k * 34; inked(c, p => { p.moveTo(430, 618); p.lineTo(500, 560); p.quadraticCurveTo(700, 560 - bump * 2.2, 900, 560); p.lineTo(990, 618); p.closePath(); }, '#b03a4a', 6); for (let i = 0; i < 4; i++) line(c, [[500 + i * 130, 604], [520 + i * 120, 572 - bump * 0.5]], YEL, 6);
      for (let i = 0; i < 9; i++) { const x = lerp(350 + hash(i) * 120, 640 + hash(i) * 120, k), y = 560 + hash(i + 4) * 30; if (k < 0.9) at(c, x, y, hash(i) * 6, 1, 1, () => inked(c, p => { p.moveTo(-14, 8); p.lineTo(0, -16); p.lineTo(16, 10); p.closePath(); }, SKY, 4)); }
      if (u < 0.5) at(c, 205, 350, 0, 1, 1, () => inked(c, p => { p.moveTo(-26, 0); p.quadraticCurveTo(-44, -50, -16, -80); p.lineTo(16, -80); p.quadraticCurveTo(44, -50, 26, 0); p.closePath(); }, SKY, 6));
      robot(c, lerp(300, 420, k), 604, 1.1, { t, look: 0.7, smile: u > clean ? 1 : 0.3, armR: u > sweep && u < clean ? [92 + Math.sin(u * 14) * 14, -70] : null }); if (u > sweep && u < clean) line(c, [[lerp(300, 420, k) + 100, 530], [lerp(360, 560, k) + 110 + Math.sin(u * 14) * 20, 606]], '#7a4a22', 10);
      if (u > clean && u < step) balon(c, 480, 230, 'tertemiz', pop(u, clean, 15, 7)); const w = E.inOutCubic(clamp((u - D * 0.6) / (step - D * 0.6))); kisi(c, lerp(1180, 760, w), 598 - (u > step ? Math.abs(Math.sin((u - step) * 9)) * 60 * Math.exp(-(u - step) * 1.4) : 0), 1.2, GREEN, { flip: -1, lx: 0.5, wide: u > step ? 1 : 0, open: u > step ? 0.9 : 0, hand: u > step ? [60, -150] : [54, -56] }); if (u > step) { const q = pop(u, step, 15, 7); at(c, 860, 250, -0.05, q, q, () => txt(c, 'ah!', 0, 0, 90, { col: RED, st: CREAM, lw: 18 })); }
      if (k > 0.8) bug2d(c, 700, 566 - bump * 0.6, 0.34, { t, smirk: 1, look: Math.sin(u * 2) });
    },
  },
  // ezberleyen öğrenci
  SABIT_01: {
    sfx: D => [[0.3, 'paper', 0.7], [D * 0.3, 'type', 0.6], [D * 0.52, 'ping', 1], [D * 0.7, 'low', 0.5], [D * 0.8, 'boing', 0.5]],
    draw(c, u, D, t) {
      const n = clamp(Math.floor((u - D * 0.26) / (D * 0.05)) + 1, 0, 5), full = u > D * 0.5, six = u > D * 0.68; bg(c, '#e8c88a', '#c9a35f'); box(c, 330, 60, 620, 300, 10, '#2b5a44', 9, '#7a4a22'); for (let i = 0; i < 6; i++) { const x = 400 + (i % 3) * 190, y = 140 + Math.floor(i / 3) * 120; if (i === 5 && !six) continue; txt(c, `${i + 1}.`, x, y, 44, { col: CREAM }); if (i < 5 && n > i) txt(c, '✓', x + 70, y, 54, { col: OK }); if (i === 5) txt(c, u > D * 0.8 ? '✗' : '?', x + 70, y, 54, { col: u > D * 0.8 ? '#ff8a7d' : YEL }); }
      c.fillStyle = '#8f6a42'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); box(c, 420, 470, 440, 30, 6, '#7a4a22', 6); for (const x of [450, 830]) line(c, [[x, 500], [x, 600]], INK, 12);
      c.save(); c.beginPath(); c.rect(0, 0, 1280, 472); c.clip(); robot(c, 640, 600, 1.2, { t, look: six ? 0 : -0.5, smile: six && u > D * 0.76 ? -0.7 : 0.9, wide: six && u > D * 0.72 ? 1 : 0, hat: full && !six }); c.restore();
      at(c, 300, 480, -0.12, 1, 1, () => { box(c, -90, -120, 180, 130, 6, CREAM, 6); txt(c, 'CEVAPLAR', 0, -84, 26, { col: RED }); for (let i = 0; i < 3; i++) line(c, [[-64, -52 + i * 24], [60, -52 + i * 24]], GREY, 5); }); bug2d(c, 250, 600, 0.75, { t, smirk: 1, look: 0.6, armR: [72, -130] });
      if (full && !six) { const q = pop(u, D * 0.5, 14, 6); at(c, 1080, 230, 0.06, q, q, () => txt(c, '100', 0, 0, 130, { col: RED, st: CREAM, lw: 20 })); } if (u > D * 0.8) { const q = pop(u, D * 0.8, 15, 7); at(c, 1080, 230, 0, q, q, () => txt(c, 'sustu', 0, 0, 90, { col: WHITE, st: INK, lw: 18 })); }
    },
  },
  // hiç gelmeyen usta
  TAMAM_01: {
    sfx: D => [[0.3, 'blip', 0.7], [D * 0.2, 'blip2', 0.6], [D * 0.5, 'whoosh', 0.6], [D * 0.6, 'low', 0.5], [D * 0.76, 'clunk', 0.6]],
    draw(c, u, D, t) {
      const home = D * 0.46, see = D * 0.72; if (u < home) { bg(c, '#3b4f73', '#22304a'); line(c, [[640, 0], [640, 720]], INK, 10); c.fillStyle = '#7fae6a'; c.fillRect(0, 560, 635, 200); line(c, [[0, 560], [635, 560]], INK, 6); line(c, [[120, 120], [120, 560]], '#7a4a22', 16); K.cloud(c, 130, 130, 1.1, '#5fa85a'); at(c, 350, 520, -0.15, 1, 1, () => { box(c, -130, -26, 260, 26, 12, RED, 5); line(c, [[-120, 0], [-120, 60]], INK, 8); line(c, [[120, 0], [120, 50]], INK, 8); }); robot(c, 340, 520, 0.95, { t, smile: 1, look: 0.4, armR: [66, -170] }); box(c, 396, 340, 34, 60, 8, INK, 5); c.fillStyle = '#e9d4c0'; c.fillRect(645, 0, 640, 560); c.fillStyle = '#a9794a'; c.fillRect(645, 560, 640, 200); line(c, [[645, 560], [1280, 560]], INK, 6); kisi(c, 960, 606, 1.35, PURPLE, { smile: 0.7, hand: [44, -130] }); box(c, 1000, 400, 28, 50, 6, INK, 4); if (u > 0.4) balon(c, 440, 190, 'musluğu yaptım', pop(u, 0.4, 15, 7), 320); bug2d(c, 560, 604, 0.6, { t, flip: -1, smirk: 1, look: -0.5 }); return; }
      const v = u - home; bg(c, '#e9d4c0', '#cfae92'); c.fillStyle = '#a9794a'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); const lvl = Math.min(90, v * 26); c.fillStyle = 'rgba(80,160,220,.75)'; c.beginPath(); c.moveTo(-20, 720); for (let x = -20; x <= 1300; x += 20) c.lineTo(x, 640 - lvl + Math.sin(x / 50 + u * 4) * 6); c.lineTo(1300, 720); c.fill(); box(c, 470, 360, 340, 60, 10, WHITE, 7); box(c, 600, 300, 60, 64, 8, GREY, 6); box(c, 600, 290, 150, 26, 12, GREY, 6); for (let i = 0; i < 16; i++) { const q = (u * 1.8 + i / 16) % 1; disc(c, 736 + Math.sin(i * 7) * 8 + q * 14, 320 + q * 280, 9, '#6fc0ea', 3); }
      kisi(c, 340, 610, 1.3, PURPLE, { lx: 0.8, wide: 1, open: 0.7, smile: -0.6, hand: [66, -140] }); box(c, 980, 180, 200, 380, 8, '#7a4a22', 7); disc(c, 1010, 380, 11, YEL, 4); if (u > see) { const q = pop(u, see, 15, 7); at(c, 1080, 130, 0, q, q, () => { box(c, -150, -44, 300, 84, 10, '#0b111a', 5, RED); txt(c, 'kapı hiç açılmadı', 0, 10, 32, { col: '#ff9b8f' }); }); }
    },
  },
  // berber
  TASKIN_01: {
    sfx: D => [[0.4, 'type', 0.5], [D * 0.34, 'type', 0.9], [D * 0.48, 'type', 0.9], [D * 0.74, 'boing', 0.9]],
    draw(c, u, D, t) {
      const cut = D * 0.28, done = D * 0.66, k = clamp((u - cut) / (done - cut)), see = u > D * 0.72; bg(c, '#8ec6d6', '#cfe9ef'); c.fillStyle = '#5c6f7a'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); box(c, 130, 90, 300, 340, 14, '#dff3f8', 9, '#b9862f'); box(c, 60, 430, 440, 30, 6, '#7a4a22', 6); at(c, 1180, 300, 0, 1, 1, () => { box(c, -26, -150, 52, 260, 24, WHITE, 6); c.save(); c.beginPath(); c.rect(-24, -140, 48, 240); c.clip(); for (let i = -4; i < 9; i++) line(c, [[-40, i * 44 + (u * 60) % 44], [40, i * 44 - 44 + (u * 60) % 44]], i % 2 ? RED : SKY, 14); c.restore(); });
      box(c, 560, 420, 170, 160, 20, '#8a1a10', 7); line(c, [[645, 580], [645, 620]], INK, 18); const hx = 645, hy = 300; box(c, hx - 74, hy + 60, 148, 150, 30, WHITE, 6); disc(c, hx, hy, 84, '#ffd9b0', 6); const hair = 1 - k; if (hair > 0.02) inked(c, p => { p.moveTo(hx - 86, hy - 6); p.bezierCurveTo(hx - 110, hy - 60 - 90 * hair, hx + 110, hy - 60 - 90 * hair, hx + 86, hy - 6); p.bezierCurveTo(hx + 40, hy - 50 - 18 * hair, hx - 40, hy - 50 - 18 * hair, hx - 86, hy - 6); }, '#4a2d1b', 5);
      if (k < 0.82) for (const s of [-1, 1]) line(c, [[hx + s * 18, hy - 34], [hx + s * 52, hy - 38]], '#4a2d1b', 11); eyes(c, hx, hy - 4, 33, 18, { blink: see ? 0 : 1, wide: see ? 1 : 0, lx: see ? -0.6 : 0 }); mouth(c, hx, hy + 42, 22, see ? 0.8 : 0, { smile: see ? -0.5 : 0.5 });
      robot(c, 900, 606, 1.3, { t, flip: -1, look: -0.4, smile: 0.9, armL: u > cut && u < done ? [-112 + Math.sin(u * 18) * 10, -190 + Math.sin(u * 13) * 12] : null }); for (let i = 0; i < 24; i++) { const q = (u * 0.9 + i / 24) % 1; if (u > cut && u < done) at(c, hx - 110 + hash(i) * 220, hy - 60 + q * 330, i + u * 3, 1, 1, () => line(c, [[-8, 0], [8, 4]], '#4a2d1b', 6)); }
      if (u > 0.3 && u < cut) balon(c, 640, 120, 'ucundan al', pop(u, 0.3, 15, 7), 250); if (see) { const q = pop(u, D * 0.74, 15, 7); at(c, 350, 520, -0.04, q, q, () => txt(c, 'kaşım!', 0, 0, 76, { col: RED, st: CREAM, lw: 16 })); }
    },
  },
  // boşaltılan ev
  SILME_01: {
    sfx: D => [[0.4, 'clunk', 0.6], [D * 0.3, 'whoosh', 0.8], [D * 0.42, 'whoosh', 0.8], [D * 0.7, 'boing', 0.7]],
    draw(c, u, D, t) {
      const give = D * 0.16, start = D * 0.28, back = D * 0.62; bg(c, '#f0dcc0', '#d9b88f'); c.fillStyle = '#a9794a'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); const esya = [[300, (x, y) => { box(c, x - 110, y - 90, 220, 90, 20, '#4a78b5', 6); box(c, x - 120, y - 150, 240, 80, 20, '#5d8ccb', 6); }], [560, (x, y) => { box(c, x - 60, y - 190, 120, 190, 6, '#7a4a22', 6); for (let i = 0; i < 3; i++) box(c, x - 50, y - 180 + i * 60, 100, 44, 3, '#d9b27a', 4); }], [760, (x, y) => { line(c, [[x, y], [x, y - 190]], INK, 9); inked(c, p => { p.moveTo(x - 60, y - 180); p.lineTo(x - 36, y - 250); p.lineTo(x + 36, y - 250); p.lineTo(x + 60, y - 180); p.closePath(); }, YEL, 6); }], [960, (x, y) => { box(c, x - 90, y - 130, 180, 110, 8, INK, 6, GREY); box(c, x - 110, y - 20, 220, 20, 4, '#7a4a22', 5); }]];
      esya.forEach(([x, f], i) => { const s = start + i * D * 0.07, k = E.inCubic(clamp((u - s) / 0.6)); if (k < 1) { c.save(); c.globalAlpha = 1 - k * 0.6; f(x + k * 900, 566 - Math.sin(k * Math.PI) * 80); c.restore(); } });
      box(c, 560, 110, 160, 110, 4, '#8fb8d6', 6); const busy = u > start && u < start + D * 0.34; robot(c, busy ? 180 + ((u - start) * 420) % 900 : u < start ? 220 : 520, 606, 1.15, { t, look: 0.5, smile: 1, armR: u < give + 1 ? [90, -120] : busy ? [96, -110] : [80, -190] });
      if (u < start) { const g = ease(u, give, give + 0.6); kisi(c, lerp(380, 1380, ease(u, give + 0.7, start + 0.4)), 606, 1.25, GREEN, { flip: g < 1 ? -1 : 1, hand: [66, -100] }); at(c, lerp(330, 310, g), 470, 0, 1, 1, () => { disc(c, 0, 0, 18, null, 7, YEL); line(c, [[16, 0], [56, 0], [56, 14]], YEL, 8); }); } if (u > back) { kisi(c, lerp(1380, 1000, ease(u, back, back + 0.7)), 606, 1.25, GREEN, { flip: -1, wide: 1, open: 0.8, smile: -0.6, hand: [60, -150] }); const q = pop(u, back + 0.5, 15, 7); balon(c, 520, 180, 'dağınıktı', q); }
      bug2d(c, 1180, 600, 0.6, { t, flip: -1, smirk: 1, look: -0.6 });
    },
  },
  // kapıya bantlanan anahtar
  ANAHTAR_01: {
    sfx: D => [[0.4, 'clunk', 0.5], [D * 0.36, 'paper', 0.8], [D * 0.5, 'ping', 0.6], [D * 0.74, 'clunk', 0.9]],
    draw(c, u, D, t) {
      const tape = D * 0.36, sneak = D * 0.58, open = D * 0.76; bg(c, '#26345c', '#141d38'); disc(c, 160, 120, 46, '#f3e9c6', 5); box(c, 380, 60, 620, 520, 6, '#8a6a55', 7); for (let r = 0; r < 8; r++) for (let k = 0; k < 6; k++) { c.fillStyle = 'rgba(0,0,0,.1)'; c.fillRect(386 + k * 104 + (r % 2) * 40, 66 + r * 64, 90, 4); } c.fillStyle = '#3c4658'; c.fillRect(-20, 580, 1320, 200); line(c, [[-20, 580], [1300, 580]], INK, 6);
      const o = ease(u, open, open + 0.6); box(c, 570, 170, 240, 410, 6, '#f5d27a', 7); at(c, 570, 170, 0, 1 - o * 0.75, 1, () => { box(c, 0, 0, 240, 410, 6, '#7a4a22', 7); box(c, 40, 40, 160, 120, 4, '#8f5a2c', 5); disc(c, 206, 220, 12, YEL, 4); if (u > tape) { at(c, 120, 120, -0.1, 1, 1, () => { disc(c, -34, 0, 22, null, 8, YEL); line(c, [[-12, 0], [52, 0], [52, 18]], YEL, 9); c.globalAlpha = 0.75; box(c, -70, -14, 34, 40, 2, '#dfe6ee', 2); box(c, 26, -18, 34, 40, 2, '#dfe6ee', 2); c.globalAlpha = 1; }); } }); box(c, 590, 590, 200, 26, 6, '#9c5a3a', 5);
      const away = ease(u, D * 0.5, D * 0.6); robot(c, lerp(480, 1420, away), 612, 1.2, { t, flip: away > 0.05 ? 1 : 1, look: 0.4, smile: 1, armR: u < tape + 0.5 ? [96, -180] : null }); if (u > D * 0.42 && u < D * 0.56) balon(c, 340, 210, 'kaybolmaz', pop(u, D * 0.42, 15, 7));
      if (u > sneak) { const w = ease(u, sneak, open - 0.2); bug2d(c, lerp(-100, 520, w), 606 - Math.abs(Math.sin(u * 8)) * 6, 0.95, { t, smirk: 1, look: 0.7, armR: u > open - 0.4 ? [80, -170] : null }); } if (u > open + 0.4) { const q = pop(u, open + 0.4, 15, 7); at(c, 1120, 300, -0.04, q, q, () => txt(c, 'açık!', 0, 0, 84, { col: RED, st: CREAM, lw: 17 })); }
    },
  },
  // labirent ve ayak izleri
  DONGU_01: {
    sfx: D => [0.14, 0.32, 0.5, 0.68].map(k => [D * k, 'thud', 0.8]).concat([[D * 0.82, 'boing', 0.5]]),
    draw(c, u, D, t) {
      bg(c, '#26402f', '#15261b'); const W_ = '#4f8a55'; for (const [x, y, w, h] of [[120, 120, 1040, 40], [120, 520, 1040, 40], [120, 120, 40, 440], [1120, 120, 40, 440], [420, 120, 40, 260], [820, 120, 40, 260], [420, 340, 180, 40], [680, 340, 180, 40], [280, 420, 40, 130], [960, 420, 40, 130]]) box(c, x, y, w, h, 6, W_, 5); box(c, 600, 118, 80, 44, 0, '#15261b', 0); txt(c, 'çıkış', 640, 100, 36, { col: YEL });
      const L = D * 0.18, n = Math.floor(u / L), v = (u % L) / L, dir = n % 2 ? -1 : 1, x0 = 640, tx = dir > 0 ? 915 : 365, go = v < 0.55 ? E.inOutCubic(v / 0.55) : 1 - E.inOutCubic((v - 0.55) / 0.45), x = lerp(x0, tx, go), bump = Math.abs(v - 0.55) < 0.06; for (let i = 0; i <= Math.min(n, 5); i++) { const d2 = i % 2 ? -1 : 1, to = d2 > 0 ? 915 : 365, lim = i < n ? 1 : Math.min(1, v / 0.55); for (let s = 0; s < 9; s++) if (s / 9 < lim) { const px = lerp(x0, to, s / 9); oval(c, px, 484 + (s % 2) * 18 + i * 2, 9, 5, 'rgba(255,220,150,.55)', 0); } }
      robot(c, x, 470 + Math.abs(Math.sin(u * 12)) * -6, 0.8, { t, flip: dir, look: 0.6, smile: n > 2 ? -0.4 : 0.5, wide: bump ? 1 : 0 }); if (bump) star(c, tx + dir * 46, 400, 46, 9, 0.5, u, YEL, 5); box(c, 1010, 600, 240, 84, 12, '#0b111a', 5, YEL); txt(c, `${Math.min(n + 1, 6)}. deneme`, 1130, 656, 38, { col: YEL }); if (u > D * 0.8) { const q = pop(u, D * 0.8, 15, 7); at(c, 640, 260, -0.03, q, q, () => txt(c, 'burası tanıdık', 0, 0, 60, { col: RED, st: CREAM, lw: 15 })); }
      bug2d(c, 220, 510, 0.55, { t, smirk: 1, look: 0.6, armR: [70, -150 + Math.sin(u * 5) * 10] });
    },
  },
  // fıstıklı tabak
  UNUTMA_01: {
    sfx: D => [[0.4, 'blip', 0.6], [D * 0.3, 'tickloud', 0.6], [D * 0.44, 'tickloud', 0.6], [D * 0.66, 'glass', 0.7], [D * 0.78, 'boing', 0.8]],
    draw(c, u, D, t) {
      const talk = D * 0.26, come = D * 0.6, see = D * 0.76; bg(c, '#5a2f3a', '#331a22'); for (let i = 0; i < 9; i++) { c.fillStyle = 'rgba(255,255,255,.03)'; c.fillRect(i * 150, 0, 75, 720); } c.fillStyle = '#7a4a32'; c.fillRect(-20, 560, 1320, 200); line(c, [[-20, 560], [1300, 560]], INK, 6); kisi(c, 320, 566, 1.35, ORANGE, { lx: 0.7, wide: u > see ? 1 : 0, open: u > see ? 0.8 : 0, smile: u > see ? -0.6 : 0.5 }); box(c, 180, 490, 480, 34, 8, WHITE, 6); line(c, [[420, 524], [420, 620]], INK, 16);
      const away = ease(u, D * 0.48, D * 0.54) * (1 - ease(u, come - 0.4, come + 0.5)); robot(c, lerp(860, 1440, away), 606, 1.3, { t, flip: -1, look: -0.5, smile: 0.9, apron: 1, armL: u > come - 0.2 ? [-120, -120] : null });
      if (u < talk) balon(c, 380, 210, 'fıstık yok!', pop(u, 0.3, 15, 7), 270); if (u > talk && u < D * 0.48) { const n = Math.floor((u - talk) / (D * 0.03)); for (let i = 0; i < Math.min(n, 7); i++) { const q = pop(u, talk + i * D * 0.03, 18, 8); box(c, 380 + (i % 4) * 130, 120 + Math.floor(i / 4) * 90, 110 * q, 60 * q, 24, i % 2 ? '#dfe6ee' : YEL, 4); } const f = ease(u, talk + 0.3, D * 0.46); c.globalAlpha = 1 - f; txt(c, 'fıstık yok', 1060, 180, 42, { col: WHITE, st: INK, lw: 10 }); c.globalAlpha = 1; }
      if (u > come) { const k = ease(u, come, come + 0.6); at(c, lerp(740, 430, k), lerp(440, 484, k), 0, 1, 1, () => { oval(c, 0, 0, 110, 24, WHITE, 6); inked(c, p => { p.moveTo(-80, -6); p.quadraticCurveTo(0, -90, 80, -6); p.closePath(); }, '#d98a4a', 5); for (let i = 0; i < 14; i++) oval(c, -62 + hash(i) * 124, -14 - hash(i + 5) * 40, 10, 7, '#c9954a', 3); }); } if (u > see) { const q = pop(u, see, 15, 7); at(c, 460, 250, -0.04, q, q, () => txt(c, 'bunlar ne?', 0, 0, 70, { col: RED, st: CREAM, lw: 16 })); }
      bug2d(c, 1180, 600, 0.65, { t, flip: -1, smirk: 1, look: -0.6, armL: u > come ? [-66, -180] : null });
    },
  },
};
