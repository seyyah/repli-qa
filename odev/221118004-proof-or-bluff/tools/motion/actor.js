// Dr. Uğur, 3B: gerçek göz kapağı, dudak, parmak ve ters kinematik kollar. pose(o) her şeyi parametrelerden kurar, durum tutmaz.
import { THREE, Sweep } from '../../engine/three.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { clamp, lerp, hash } from '../../engine/core.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const PM = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.6, ...o });
const SPH = new THREE.SphereGeometry(1, 48, 32);
export const cast = m => { m.castShadow = true; m.receiveShadow = true; return m; };
const ell = (mat, s, p) => { const m = cast(new THREE.Mesh(SPH, mat)); m.scale.set(...s); m.position.set(...p); return m; };
const smooth = (pts, n) => new THREE.CatmullRomCurve3(pts, false, 'centripetal').getPoints(n - 1);

/** Dokuma kumaş kabartması: önlük plastik gibi durmasın. */
function clothBump() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  for (let y = 0; y < 256; y += 2) for (let x = 0; x < 256; x += 2) { const v = 110 + 60 * (((x + y) >> 1) % 2) + hash(x * 7 + y * 13) * 50; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, y, 2, 2); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(7, 7); return t;
}

function makeHand(mat, side) {
  const g = new THREE.Group(); // yerel: +z parmak yönü, -y avuç içi, +x el sırtından bakınca sağ
  const palm = cast(new THREE.Mesh(new RoundedBoxGeometry(0.115, 0.046, 0.12, 4, 0.022), mat)); palm.position.z = 0.055; g.add(palm);
  const seg = (r, l) => { const m = cast(new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 14), mat)); m.rotation.x = Math.PI / 2; m.position.z = l / 2; return m; };
  const fingers = [];
  for (let i = 0; i < 4; i++) {
    const L = [0.044, 0.05, 0.047, 0.036][i], r = 0.0165 - (i === 3 ? 0.002 : 0);
    const a = new THREE.Group(), b = new THREE.Group(), c = new THREE.Group();
    a.position.set(side * (0.042 - i * 0.028), 0.002, 0.11); a.add(seg(r, L), b); b.position.z = L; b.add(seg(r * 0.95, L * 0.75), c); c.position.z = L * 0.75; c.add(seg(r * 0.9, L * 0.55));
    g.add(a); fingers.push([a, b, c, i]);
  }
  const ta = new THREE.Group(), tb = new THREE.Group(); ta.position.set(side * 0.058, -0.004, 0.035); ta.add(seg(0.019, 0.045), tb); tb.position.z = 0.045; tb.add(seg(0.017, 0.034)); g.add(ta);
  return { g, pose(k) { // k: {curl:[4], spread, thumb, opp}
    for (const [a, b, c, i] of fingers) { const u = k.curl[i]; a.rotation.set(u * 1.25, -side * (k.spread ?? 0) * (1.5 - i) * -0.16, 0); b.rotation.x = u * 1.5; c.rotation.x = u * 1.0; }
    ta.rotation.set(0.25 + (k.opp ?? 0.3) * 0.8, side * (0.95 - (k.thumb ?? 0.3) * 0.9), 0); tb.rotation.y = -side * (k.thumb ?? 0.3) * 0.8;
  } };
}
export const HANDS = {
  rest: { curl: [0.18, 0.24, 0.3, 0.36], spread: 0.1, thumb: 0.35 }, open: { curl: [0.02, 0.02, 0.04, 0.08], spread: 1, thumb: 0 },
  point: { curl: [0.02, 0.95, 1, 1], spread: 0, thumb: 0.9, opp: 0.9 }, grip: { curl: [0.6, 0.64, 0.68, 0.5], spread: 0.15, thumb: 0.75, opp: 0.7 },
  fist: { curl: [1, 1, 1, 1], spread: 0, thumb: 1, opp: 0.9 }, flat: { curl: [0.06, 0.05, 0.06, 0.1], spread: 0.35, thumb: 0.25 },
};
export function mixHand(a, b, k) { return { curl: a.curl.map((v, i) => lerp(v, b.curl[i], k)), spread: lerp(a.spread ?? 0, b.spread ?? 0, k), thumb: lerp(a.thumb ?? 0.3, b.thumb ?? 0.3, k), opp: lerp(a.opp ?? 0.3, b.opp ?? 0.3, k) }; }

/** Yüz elipsoidi üzerinde nokta: ağız ve kaşlar yüzeye oturur. */
const FACE = { c: [0, -0.035, 0.06], r: [0.335, 0.32, 0.335] };
const onFace = (x, y, off = 0) => { const dx = (x - FACE.c[0]) / FACE.r[0], dy = (y - FACE.c[1]) / FACE.r[1]; return V(x, y, FACE.c[2] + FACE.r[2] * Math.sqrt(Math.max(0.02, 1 - dx * dx - dy * dy)) + off); };

/** style 'ugur': adli tabip. 'bug': Bay Bug, parlak takımlı yeşil böcek. */
export function makeActor(style = 'ugur') {
  const BUG = style === 'bug';
  const root = new THREE.Group(), M = {
    shell: PM(0xb9200f, { roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.12 }), dark: PM(0x1d1519, { roughness: 0.32, clearcoat: 0.7, clearcoatRoughness: 0.25 }),
    skin: PM(0xd98c5c, { roughness: 0.55, sheen: 0.6, sheenColor: new THREE.Color(0xff8a66), sheenRoughness: 0.5, clearcoat: 0.12, clearcoatRoughness: 0.6 }), coat: PM(0xcfd5dc, { roughness: 0.92, sheen: 0.5, sheenColor: new THREE.Color(0xffffff), bumpMap: clothBump(), bumpScale: 1.2 }),
    glove: PM(0xe0a300, { roughness: 0.48, clearcoat: 0.3, clearcoatRoughness: 0.4 }), shirt: PM(0x2d6f9e, { roughness: 0.9 }), tie: PM(0x17202c, { roughness: 0.7 }), lip: PM(0xc47a5c, { roughness: 0.5, clearcoat: 0.15 }),
    white: PM(0xf6f3ee, { roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.03 }), brow: PM(0x1a1114, { roughness: 0.9 }), metal: PM(0xb8c0c8, { roughness: 0.25, metalness: 1 }), amber: PM(0xffb300, { roughness: 0.3, clearcoat: 0.6, emissive: 0xff9d00, emissiveIntensity: 0.25 }),
    nose: PM(0xd8754f, { roughness: 0.5, sheen: 0.6, sheenColor: new THREE.Color(0xff7755) }), inner: new THREE.MeshStandardMaterial({ color: 0x3a0a10, roughness: 0.8, side: THREE.DoubleSide }), tongue: PM(0xa83a44, { roughness: 0.35, clearcoat: 0.5 }), teeth: PM(0xf4efe4, { roughness: 0.25, clearcoat: 0.6 }),
    rim: PM(0x14100f, { roughness: 0.25, clearcoat: 1 }), hair: PM(0x2a1a12, { roughness: 0.85 }), felt: PM(0x3a2a1f, { roughness: 0.95 }),
  };
  if (BUG) Object.assign(M, { shell: PM(0x0b6b3a, { roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08, iridescence: 1, iridescenceIOR: 1.8 }), dark: PM(0x0f2a1c, { roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.1, iridescence: 0.8 }), skin: PM(0x9fae58, { roughness: 0.5, sheen: 0.5, sheenColor: new THREE.Color(0xd8ff8a), clearcoat: 0.2 }), nose: PM(0x8a9a48, { roughness: 0.45 }), lip: PM(0x7d8a45, { roughness: 0.5 }), coat: PM(0x4a0f2e, { roughness: 0.75, sheen: 1, sheenColor: new THREE.Color(0xff5c9a), sheenRoughness: 0.35, bumpMap: M.coat.bumpMap, bumpScale: 0.6 }), shirt: PM(0x0c0c10, { roughness: 0.5 }), tie: PM(0x0c0c10, { roughness: 0.5 }), glove: PM(0x7f9148, { roughness: 0.5, clearcoat: 0.2 }), rim: PM(0xd9a93a, { roughness: 0.2, metalness: 1 }), brow: PM(0x0b1a10, { roughness: 0.8 }), hair: PM(0x0a0d0b, { roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05 }), amber: PM(0x1fae5c, { roughness: 0.2, clearcoat: 1, emissive: 0x0a5a2c, emissiveIntensity: 0.4 }) });
  // gövde
  const torso = new THREE.Group(); root.add(torso);
  const prof = [[0.40, -0.6], [0.385, -0.3], [0.36, 0], [0.335, 0.2], [0.29, 0.36], [0.2, 0.47], [0.12, 0.51]].map(([r, y]) => new THREE.Vector2(r, y));
  const body = cast(new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(40), 64), M.coat)); body.scale.z = 0.78; torso.add(body);
  for (const k of [-1, 1]) { const w = ell(M.shell, [0.25, 0.5, 0.14], [k * 0.27, 0.04, -0.24]); w.rotation.z = k * 0.16; torso.add(w); for (const [x, y] of [[0.26, 0.2], [0.33, -0.05], [0.22, -0.25]]) torso.add(ell(M.dark, [0.05, 0.06, 0.03], [k * x, y, -0.335])); }
  const front = y => { const i = clamp((y + 0.6) / 1.11); const r = new THREE.SplineCurve(prof).getPoint(i); return r; };
  const onBody = (x, y, off = 0.004) => { const pts = new THREE.SplineCurve(prof).getPoints(60); let best = pts[0]; for (const p of pts) if (Math.abs(p.y - y) < Math.abs(best.y - y)) best = p; return V(x, y, 0.78 * Math.sqrt(Math.max(0, best.x ** 2 - x * x)) + off); };
  const strip = (ps, r, mat) => { const s = new Sweep(22, 10); s.update(smooth(ps, 22), () => r); const m = cast(new THREE.Mesh(s, mat)); torso.add(m); return m; };
  { // yaka V'si, kravat, düğme, cep
    const sh = new THREE.Shape(); sh.moveTo(-0.1, 0.49); sh.lineTo(0, 0.14); sh.lineTo(0.1, 0.49); sh.closePath(); const geo = new THREE.ShapeGeometry(sh, 24); const P = geo.attributes.position; for (let i = 0; i < P.count; i++) { const q = onBody(P.getX(i), P.getY(i), 0.006); P.setXYZ(i, q.x, q.y, q.z); } geo.computeVertexNormals(); const m = new THREE.Mesh(geo, M.shirt); m.receiveShadow = true; torso.add(m);
    for (const k of [-1, 1]) strip([onBody(k * 0.12, 0.485, 0.012), onBody(k * 0.085, 0.36, 0.016), onBody(k * 0.005, 0.13, 0.014)], 0.026, M.coat);
    strip([onBody(0, 0.47, 0.022), onBody(0, 0.36, 0.024), onBody(0, 0.2, 0.02)], 0.026, M.tie); const kn = ell(M.tie, [0.038, 0.032, 0.026], [0, 0.465, 0.135]); torso.add(kn);
    strip([onBody(0, 0.13, 0.006), onBody(0.004, -0.1, 0.006), onBody(0, -0.4, 0.006)], 0.006, M.coat); for (const y of [0.06, -0.08, -0.22]) torso.add(ell(M.metal, [0.013, 0.013, 0.007], onBody(0.03, y, 0.005).toArray()));
    const pk = cast(new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.1, 0.012, 3, 0.006), M.coat)); pk.position.copy(onBody(0.16, 0.2, 0.004)); pk.rotation.set(-0.12, 0.45, 0); torso.add(pk);
    for (const [dx, col] of [[-0.02, M.amber], [0.018, M.shell]]) { const pen = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.1, 12), col)); pen.position.copy(onBody(0.16 + dx, 0.26, 0.012)); pen.rotation.y = 0.4; torso.add(pen); }
  }
  if (BUG) { const gold = PM(0xe0b040, { roughness: 0.18, metalness: 1 }); for (let i = 0; i <= 22; i++) { const u = i / 22 * 2 - 1, q = onBody(u * 0.13, 0.46 - 0.2 * (1 - u * u), 0.03), l = cast(new THREE.Mesh(new THREE.TorusGeometry(0.0125, 0.0045, 8, 16), gold)); l.position.copy(q); l.rotation.set(i % 2 * 1.4, 0.4, u); torso.add(l); } const md = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.01, 28), gold)); md.position.copy(onBody(0, 0.235, 0.04)); md.rotation.x = Math.PI / 2; torso.add(md); }
  // boyun + kafa
  const neck = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.1, 0.16, 24), M.skin)); neck.position.y = 0.53; torso.add(neck);
  const head = new THREE.Group(); root.add(head);
  head.add(ell(M.dark, [0.395, 0.37, 0.36], [0, 0, -0.03]));
  const face = ell(M.skin, FACE.r, FACE.c); head.add(face);
  // yüzün üst kenarını örten kukuleta: alın V'si
  for (const k of [-1, 1]) { const s = new Sweep(30, 12); s.update(smooth([onFace(0, 0.235, 0.006), onFace(k * 0.1, 0.276, -0.02), onFace(k * 0.22, 0.218, -0.03), V(k * 0.325, 0.06, 0.12), V(k * 0.335, -0.08, 0.11), V(k * 0.26, -0.24, 0.12), V(0, -0.345, 0.12)], 30), u => 0.05 - 0.012 * Math.abs(u - 0.4)); head.add(cast(new THREE.Mesh(s, M.dark))); }
  for (const k of [-1, 1]) { const ear = ell(M.skin, [0.0, 0.0, 0.0], [k * 0.33, 0, 0.05]); head.add(ear); }
  const nose = ell(M.nose, [0.052, 0.045, 0.05], onFace(0, -0.045, 0.02).toArray()); head.add(nose);
  const cheeks = [-1, 1].map(k => { const c = ell(M.skin, [0.12, 0.1, 0.05], onFace(k * 0.175, -0.11, -0.04).toArray()); head.add(c); return c; });
  // gözler
  const irisTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#f7f4ee'; g.fillRect(0, 0, 512, 256); const X = 128, Y = 128; // u=.25 +z bakar
    g.fillStyle = 'rgba(200,120,100,.16)'; for (let i = 0; i < 26; i++) { g.fillRect(hash(i) * 512, hash(i + 40) * 256, 14, 1); }
    const gr = g.createRadialGradient(X, Y, 8, X, Y, 34); gr.addColorStop(0, '#6b3b12'); gr.addColorStop(0.6, '#a5691f'); gr.addColorStop(0.88, '#5a3110'); gr.addColorStop(1, '#2b1708'); g.fillStyle = gr; g.beginPath(); g.ellipse(X, Y, 30, 30, 0, 0, 7); g.fill();
    for (let i = 0; i < 50; i++) { const a = i / 50 * 6.283; g.strokeStyle = i % 2 ? 'rgba(255,200,110,.3)' : 'rgba(30,12,2,.3)'; g.beginPath(); g.moveTo(X + Math.cos(a) * 13, Y + Math.sin(a) * 13); g.lineTo(X + Math.cos(a) * 28, Y + Math.sin(a) * 28); g.stroke(); } g.fillStyle = '#080404'; g.beginPath(); g.arc(X, Y, 14, 0, 7); g.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
  const eyeMat = PM(0xffffff, { map: irisTex, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.02 });
  const R = 0.1, lidGeo = new THREE.SphereGeometry(R * 1.075, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2);
  const eyes = [-1, 1].map(k => { const g = new THREE.Group(); g.position.copy(onFace(k * 0.125, 0.035, -0.055)); const ball = cast(new THREE.Mesh(new THREE.SphereGeometry(R, 48, 32), eyeMat)); ball.rotation.order = 'YXZ'; const pivot = new THREE.Group(); pivot.add(ball); ball.rotation.y = -Math.PI / 2 + Math.PI / 2 - 0; const up = cast(new THREE.Mesh(lidGeo, M.skin)), lo = cast(new THREE.Mesh(lidGeo, M.skin)); g.add(pivot, up, lo); head.add(g); return { g, pivot, ball, up, lo, k }; });
  // gözlük
  const gl = new THREE.Group(); head.add(gl);
  for (const k of [-1, 1]) { const p = onFace(k * 0.13, 0.03, 0.065); const tor = cast(new THREE.Mesh(new THREE.TorusGeometry(0.116, BUG ? 0.0075 : 0.0105, 16, 56), M.rim)); tor.position.copy(p); tor.rotation.y = k * 0.2; gl.add(tor); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.114, 40), PM(0x050507, { transparent: true, opacity: BUG ? 0.86 : 0.1, roughness: 0.02, clearcoat: 1, envMapIntensity: 1.6, depthWrite: false })); lens.position.copy(p); lens.rotation.y = k * 0.2; gl.add(lens);
    const s = new Sweep(12, 8); s.update(smooth([V(p.x + k * 0.12, p.y + 0.02, p.z - 0.03), V(k * 0.33, 0.08, 0.2), V(k * 0.385, 0.06, 0.02)], 12), () => 0.011); gl.add(cast(new THREE.Mesh(s, M.rim))); }
  { const s = new Sweep(12, 8), a = onFace(-0.022, 0.045, 0.085), b = onFace(0.022, 0.045, 0.085); s.update(smooth([a, onFace(0, 0.06, 0.092), b], 12), () => 0.012); gl.add(cast(new THREE.Mesh(s, M.rim))); }
  // kaşlar, dudaklar
  const brows = [-1, 1].map(() => { const s = new Sweep(16, 10), m = cast(new THREE.Mesh(s, M.brow)); m.frustumCulled = false; head.add(m); return s; });
  const lipUp = new Sweep(28, 10), lipLo = new Sweep(28, 10); for (const s of [lipUp, lipLo]) { const m = cast(new THREE.Mesh(s, M.lip)); m.frustumCulled = false; head.add(m); }
  const cavN = 28, cav = new THREE.BufferGeometry(); cav.setAttribute('position', new THREE.BufferAttribute(new Float32Array(cavN * 2 * 3), 3)); { const ix = []; for (let i = 0; i < cavN - 1; i++) ix.push(i, i + cavN, i + 1, i + 1, i + cavN, i + cavN + 1); cav.setIndex(ix); } const cavM = new THREE.Mesh(cav, M.inner); cavM.frustumCulled = false; head.add(cavM);
  const teeth = cast(new THREE.Mesh(new RoundedBoxGeometry(0.13, 0.032, 0.03, 4, 0.012), M.teeth)), tongue = ell(M.tongue, [0.06, 0.03, 0.05], [0, 0, 0]); head.add(teeth, tongue);
  // antenler, lamba
  const ant = [-1, 1].map(k => { const s = new Sweep(22, 8), m = cast(new THREE.Mesh(s, M.dark)); m.frustumCulled = false; const tip = ell(M.amber, [0.042, 0.042, 0.042], [0, 0, 0]); head.add(m, tip); return { s, tip, k }; });
  const strap = cast(new THREE.Mesh(new THREE.TorusGeometry(0.352, 0.017, 12, 64), M.tie)); strap.rotation.x = Math.PI / 2 - 0.35; strap.position.set(0, 0.175, -0.02); strap.scale.set(0.98, 0.93, 1); head.add(strap);
  const lamp = new THREE.Group(); lamp.position.set(0, 0.315, 0.275); lamp.rotation.x = -0.35; const lb = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.05, 0.06, 32), M.metal)); lb.rotation.x = Math.PI / 2; const lf = new THREE.Mesh(new THREE.CircleGeometry(0.05, 32), new THREE.MeshStandardMaterial({ color: 0xffe9b0, emissive: 0xffd98a, emissiveIntensity: 1.2 })); lf.position.z = 0.031; lamp.add(lb, lf); head.add(lamp);
  // bıyık ve fötr (zaman yolculuğu esprisi)
  const moust = new THREE.Group(); for (const k of [-1, 1]) { const s = new Sweep(20, 10); s.update(smooth([onFace(0, -0.1, 0.02), onFace(k * 0.07, -0.118, 0.026), onFace(k * 0.15, -0.105, 0.02), onFace(k * 0.19, -0.06, 0.03)], 20), u => (BUG ? 0.0105 : 0.03) * (1 - u * 0.85)); moust.add(cast(new THREE.Mesh(s, M.hair))); } head.add(moust);
  const hat = new THREE.Group(); { const c1 = cast(new THREE.Mesh(new THREE.LatheGeometry([[0, 0.24], [0.14, 0.235], [0.215, 0.18], [0.235, 0], [0.24, 0]].map(a => new THREE.Vector2(...a)), 48), M.felt)), br = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.018, 48), M.felt)), bd = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.239, 0.241, 0.05, 48), M.tie)); bd.position.y = 0.03; hat.add(c1, br, bd); hat.position.set(0, 0.31, -0.04); hat.rotation.set(-0.12, 0, 0.06); } head.add(hat);
  if (BUG) { strap.visible = lamp.visible = false; for (const [x, y, z, a, b, d] of [[0, 0.3, 0.16, 0.2, 0.09, 0.17], [-0.06, 0.36, 0.2, 0.17, 0.085, 0.13], [0.08, 0.345, 0.17, 0.16, 0.085, 0.14], [0, 0.32, 0, 0.26, 0.1, 0.22], [-0.02, 0.405, 0.2, 0.1, 0.05, 0.09]]) { const h = ell(M.hair, [a, b, d], [x, y, z]); h.rotation.set(-0.5, 0, x * 2); head.add(h); } root.scale.set(0.95, 1.02, 0.95); }
  const sweat = BUG ? Array.from({ length: 5 }, () => { const d = new THREE.Mesh(SPH, PM(0xcfeaff, { roughness: 0.03, clearcoat: 1, transparent: true, opacity: 0.8, envMapIntensity: 3 })); head.add(d); return d; }) : [];
  // kollar
  const arms = [-1, 1].map(k => { const s = new Sweep(26, 16), m = cast(new THREE.Mesh(s, M.coat)); m.frustumCulled = false; root.add(m); const cuff = cast(new THREE.Mesh(new THREE.TorusGeometry(0.064, 0.016, 12, 32), M.coat)); root.add(cuff); const h = makeHand(M.glove, -k); root.add(h.g); return { k, s, cuff, h }; });
  const watch = new THREE.Group(); { const b = cast(new THREE.Mesh(new THREE.TorusGeometry(0.066, 0.011, 10, 32), M.tie)), f = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.016, 28), M.metal)); f.position.y = 0.072; const d = new THREE.Mesh(new THREE.CircleGeometry(0.028, 24), new THREE.MeshStandardMaterial({ color: 0xfdf6e3, roughness: 0.4 })); d.rotation.x = -Math.PI / 2; d.position.y = 0.0805; watch.add(b, f, d); } root.add(watch);

  const tmp = { m: new THREE.Matrix4() };
  function poseArm(a, target, dir, nrm, hand, elbowOut = 0.5) {
    const sh = V(a.k * 0.275, 0.36, 0.0).applyMatrix4(torso.matrix), L1 = 0.36, L2 = 0.36;
    const D = dir.clone().normalize(), wrist = target.clone().addScaledVector(D, -0.035);
    const d = wrist.clone().sub(sh), len = Math.min(d.length(), (L1 + L2) * 0.995), u = d.clone().normalize(); const w2 = sh.clone().addScaledVector(u, len);
    const x = (L1 * L1 - L2 * L2 + len * len) / (2 * len), hgt = Math.sqrt(Math.max(0, L1 * L1 - x * x));
    const pole = V(a.k * elbowOut, -1, -0.25).sub(u.clone().multiplyScalar(V(a.k * elbowOut, -1, -0.25).dot(u))).normalize(); const el = sh.clone().addScaledVector(u, x).addScaledVector(pole, hgt);
    const shIn = V(a.k * 0.17, 0.385, 0).applyMatrix4(torso.matrix);
    const pts = smooth([shIn, sh.clone().lerp(el, 0.12), el.clone().lerp(sh, 0.3), el, el.clone().lerp(w2, 0.35), w2.clone().lerp(el, 0.12), w2], 26);
    a.s.update(pts, v => lerp(0.112, 0.066, Math.min(1, v * 1.25)) + 0.006 * Math.sin(v * 34) * (v > 0.3 && v < 0.85 ? 1 : 0));
    const fd = pts[25].clone().sub(pts[22]).normalize(); a.cuff.position.copy(w2); a.cuff.quaternion.setFromUnitVectors(V(0, 0, 1), fd);
    const z = D, y = nrm.clone().multiplyScalar(-1); y.sub(z.clone().multiplyScalar(y.dot(z))).normalize(); const xx = new THREE.Vector3().crossVectors(y, z); tmp.m.makeBasis(xx, y, z); a.h.g.quaternion.setFromRotationMatrix(tmp.m); a.h.g.position.copy(w2); a.h.pose(hand);
    if (a.k === -1) { watch.position.copy(w2).addScaledVector(fd, -0.035); const ry = y.clone().sub(fd.clone().multiplyScalar(y.dot(fd))).normalize(); tmp.m.makeBasis(new THREE.Vector3().crossVectors(ry, fd), ry, fd); watch.quaternion.setFromRotationMatrix(tmp.m); }
  }

  return {
    root, head, torso, M,
    /** Dünya uzayında alt dudak noktası (bardak buraya değer). */
    lip() { head.updateMatrix(); return onFace(0, -0.178, 0.018).applyMatrix4(head.matrix); },
    pose(o) {
      const { open = 0, round = 0, smile = 0.3, lx = 0, ly = 0, blink = 0, squint = 0, wide = 0, mood = 0, sad = 0, yaw = 0, pitch = 0, roll = 0, leanX = 0, leanZ = 0, breath = 0, shrug = 0, puff = 0, antLag = [0, 0], moustK = BUG ? 1 : 0, hatK = 0, shades = 0, smirk = 0, fear = 0, time = 0 } = o;
      sweat.forEach((d, i) => { const q = (time * (0.1 + i * 0.013) + hash(i + 2)) % 1, k = clamp((fear - 0.25 - i * 0.09) * 4) * Math.sin(Math.PI * Math.min(1, q * 1.15)); d.visible = k > 0.03; if (d.visible) { d.position.copy(onFace([-0.2, 0.22, -0.1, 0.13, 0.27][i], 0.2 - q * 0.36, 0.006)); d.scale.set(0.011 * k, (0.015 + q * 0.008) * k, 0.008 * k); } });
      gl.position.set(0, -0.085 * shades, 0.02 * shades); gl.rotation.x = 0.1 * shades;
      torso.position.set(leanX * 0.5, breath * 0.006 + shrug * 0.03, leanZ * 0.35); torso.rotation.set(leanZ * 0.5, leanX * 0.25, -leanX * 0.45); body.scale.set(1 + breath * 0.008, 1, 0.78 + breath * 0.014); torso.updateMatrix();
      head.position.copy(V(0, 0.83 - shrug * 0.03, 0.04 + pitch * 0.06).applyMatrix4(torso.matrix)); head.rotation.order = 'YXZ'; head.rotation.set(pitch + leanZ * 0.2, yaw, roll - leanX * 0.15); head.updateMatrix();
      for (const e of eyes) { e.pivot.rotation.order = 'YXZ'; e.pivot.rotation.set(-ly * 0.42, lx * 0.5 - e.k * 0.03, 0); e.g.scale.setScalar(1 + wide * 0.05);
        const cl = clamp(blink + squint * 0.35), up = lerp(-0.5 - wide * 0.4 - ly * 0.3 + sad * 0.12, 0.62, cl), lo = lerp(1.02 + wide * 0.15 - smile * 0.22 - squint * 0.35, 0.62, cl);
        e.up.rotation.set(up, 0, e.k * (mood * 0.16 - sad * 0.22)); e.lo.rotation.set(Math.PI + lo, 0, 0); }
      brows.forEach((s, i) => { const k = i ? 1 : -1, y = 0.172 + wide * 0.05 - squint * 0.02, pIn = y - mood * 0.045 + sad * 0.05, pOut = y + mood * 0.022 - sad * 0.035; s.update(smooth([onFace(k * 0.045, pIn, 0.02), onFace(k * 0.13, (pIn + pOut) / 2 + 0.02, 0.024), onFace(k * 0.215, pOut, 0.014)], 16), u => 0.023 * Math.sin(Math.PI * (0.12 + u * 0.8))); });
      // ağız: köşeler gülümsemeyle kalkar, yuvarlak sesler dudağı öne toplar
      const W = lerp(0.105 + smile * 0.02, 0.048, round) * (1 - puff * 0.45), H = open * lerp(0.088, 0.066, round), cy = -0.178, corner = smile * 0.03 - sad * 0.022, fwd = round * 0.03 + puff * 0.025;
      const upP = [], loP = []; for (let i = 0; i < 28; i++) { const u = i / 27 * 2 - 1, sh = Math.sqrt(Math.max(0, 1 - u * u)), cv = corner * u * u + smirk * 0.022 * u * Math.abs(u), bow = 0.006 * (1 - Math.abs(u)) * Math.cos(u * 9); upP.push(onFace(u * W, cy + cv + H * 0.42 * sh + bow + 0.004, 0.004 + fwd * sh)); loP.push(onFace(u * W * 0.97, cy + cv - H * 0.75 * sh - 0.012 * sh, 0.004 + fwd * sh)); }
      lipUp.update(upP, u => 0.006 + 0.0045 * Math.sin(Math.PI * u)); lipLo.update(loP, u => 0.006 + 0.0075 * Math.sin(Math.PI * u));
      const P = cav.attributes.position; for (let i = 0; i < 28; i++) { const a = upP[i].clone(), b = loP[i].clone(); a.z -= 0.006; b.z -= 0.006; P.setXYZ(i, a.x, a.y, a.z); P.setXYZ(i + 28, b.x, b.y, b.z); } P.needsUpdate = true; cav.computeVertexNormals(); cavM.visible = open > 0.03;
      const mid = onFace(0, cy + H * 0.2, -0.004 + fwd * 0.5); teeth.visible = open > 0.14 && round < 0.65; teeth.position.copy(mid); teeth.position.y = cy + H * 0.3; teeth.scale.set(clamp(W / 0.105, 0.4, 1.1), clamp(open * 1.2, 0.2, 1), 1); tongue.visible = open > 0.2; tongue.position.copy(mid); tongue.position.y = cy - H * 0.4; tongue.position.z -= 0.014; tongue.scale.set(W * 0.5, 0.008 + H * 0.16, 0.016);
      cheeks.forEach((c, i) => { const k = i ? 1 : -1; c.position.copy(onFace(k * (0.185 + smile * 0.01), -0.1 + smile * 0.022, -0.067 + smile * 0.012 + puff * 0.045)); c.scale.set(0.135, 0.11 + puff * 0.01, 0.05 + puff * 0.012); });
      for (const a of ant) { const s = a.k, dx = antLag[0] * 0.5 + s * wide * 0.1, dz = antLag[1] * 0.6, droop = sad * 0.12; const tip = BUG ? V(s * 0.34 + dx, 0.5 + wide * 0.06, -0.34 + dz) : V(s * (0.25 + droop) + dx, 0.66 - droop * 1.3 + wide * 0.05, -0.02 + dz); a.s.update(smooth(BUG ? [V(s * 0.14, 0.31, 0), V(s * 0.2, 0.45, -0.06), V(s * 0.28 + dx * 0.5, 0.52, -0.2 + dz * 0.5), tip] : [V(s * 0.13, 0.32, 0.02), V(s * 0.16 + dx * 0.2, 0.46, 0 + dz * 0.2), V(s * 0.2 + dx * 0.6, 0.6 - droop * 0.4, -0.01 + dz * 0.6), tip], 22), u => 0.018 - 0.008 * u); a.tip.position.copy(tip); }
      moust.visible = moustK > 0.02; moust.scale.setScalar(Math.max(0.001, moustK)); hat.visible = hatK > 0.02; lamp.visible = !BUG && hatK < 0.6; hat.position.y = 0.31 + (1 - hatK) * 0.6; hat.scale.setScalar(Math.max(0.001, Math.min(1, hatK * 1.4)));
      for (const a of arms) { const h = a.k < 0 ? o.L : o.R; poseArm(a, h.p, h.dir, h.nrm, h.hand, h.out); }
    },
  };
}
