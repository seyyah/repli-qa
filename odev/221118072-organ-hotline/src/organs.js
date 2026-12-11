// Organ karakterleri: saf SVG (dış görsel yok). Ağız `.mouth`, gözler `.eye` sınıfıyla CSS'te canlanır.
import { ORGANS } from './catalog.js';

function face(cx, cy, s = 1) {
  const eye = dx => `
    <g class="eye" style="transform-origin:${cx + dx * s}px ${cy}px">
      <circle cx="${cx + dx * s}" cy="${cy}" r="${9 * s}" fill="#fff"/>
      <circle cx="${cx + dx * s + 1.5 * s}" cy="${cy + 1.5 * s}" r="${4.5 * s}" fill="#231a18"/>
    </g>`;
  return `
    ${eye(-17)}${eye(17)}
    <circle cx="${cx - 30 * s}" cy="${cy + 16 * s}" r="${6 * s}" fill="#ff8a8a" opacity=".55"/>
    <circle cx="${cx + 30 * s}" cy="${cy + 16 * s}" r="${6 * s}" fill="#ff8a8a" opacity=".55"/>
    <ellipse class="mouth" cx="${cx}" cy="${cy + 24 * s}" rx="${10 * s}" ry="${7 * s}" fill="#5a1d22"/>`;
}

const mirror = d => d.replace(/(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/g, (_, x, y) => `${200 - Number(x)} ${y}`);

const LUNG = 'M94 58 C 60 50, 30 92, 32 150 C 33 172, 62 174, 82 160 C 96 150, 97 120, 94 58 Z';
const KIDNEY = 'M62 52 C 22 52, 18 158, 62 158 C 88 158, 92 132, 80 120 C 71 111, 71 100, 80 91 C 92 78, 88 52, 62 52 Z';

const BODIES = {
  BEYIN: color => `
    <g fill="${color}" stroke="#c77b8e" stroke-width="3">
      <circle cx="62" cy="92" r="40"/><circle cx="100" cy="70" r="46"/><circle cx="140" cy="92" r="40"/>
      <circle cx="80" cy="124" r="38"/><circle cx="124" cy="124" r="38"/>
    </g>
    <g fill="none" stroke="#c77b8e" stroke-width="3" stroke-linecap="round">
      <path d="M100 34 C 92 50, 108 60, 100 76"/><path d="M48 80 C 60 74, 64 86, 76 80"/><path d="M128 66 C 138 58, 150 70, 158 62"/>
    </g>
    <g fill="${color}"><ellipse cx="100" cy="100" rx="58" ry="40"/></g>
    ${face(100, 92)}`,
  KALP: color => `
    <rect x="80" y="22" width="16" height="32" rx="8" fill="#b6363b"/><rect x="104" y="16" width="16" height="36" rx="8" fill="#4d7fc4"/>
    <path d="M100 172 C 18 116, 18 44, 64 44 C 84 44, 96 56, 100 68 C 104 56, 116 44, 136 44 C 182 44, 182 116, 100 172 Z" fill="${color}" stroke="#a52f34" stroke-width="3"/>
    ${face(100, 92)}`,
  MIDE: color => `
    <path d="M78 22 C 80 50, 84 72, 74 98 C 60 140, 92 178, 136 168 C 180 158, 184 106, 160 82 C 140 62, 112 76, 102 60 C 94 46, 98 30, 98 22 Z" fill="${color}" stroke="#cf8a52" stroke-width="3"/>
    ${face(128, 112, 0.9)}`,
  KARACIGER: color => `
    <path d="M18 92 C 26 48, 112 38, 182 58 C 194 64, 188 86, 172 100 C 140 136, 90 162, 58 152 C 32 144, 12 122, 18 92 Z" fill="${color}" stroke="#7c2f29" stroke-width="3"/>
    <path d="M118 52 C 112 80, 116 110, 128 128" fill="none" stroke="#7c2f29" stroke-width="3" stroke-linecap="round"/>
    ${face(82, 92)}`,
  AKCIGER: color => `
    <rect x="94" y="12" width="12" height="44" rx="6" fill="#d9d2cc"/>
    <path d="M100 52 L 80 74 M100 52 L 120 74" stroke="#d9d2cc" stroke-width="8" stroke-linecap="round"/>
    <path d="${LUNG}" fill="${color}" stroke="#c96976" stroke-width="3"/>
    <path d="${mirror(LUNG)}" fill="${color}" stroke="#c96976" stroke-width="3"/>
    ${face(64, 110, 0.62)}${face(136, 110, 0.62)}`,
  BOBREK: color => `
    <path d="${KIDNEY}" fill="${color}" stroke="#6f2638" stroke-width="3"/>
    <path d="${mirror(KIDNEY)}" fill="${color}" stroke="#6f2638" stroke-width="3"/>
    ${face(52, 100, 0.6)}${face(148, 100, 0.6)}`,
  SANTRAL: color => `
    <circle cx="100" cy="100" r="62" fill="#f3d6b8" stroke="#c9a27f" stroke-width="3"/>
    <path d="M40 100 C 40 40, 160 40, 160 100" fill="none" stroke="${color}" stroke-width="10" stroke-linecap="round"/>
    <rect x="28" y="88" width="22" height="34" rx="9" fill="${color}"/><rect x="150" y="88" width="22" height="34" rx="9" fill="${color}"/>
    <path d="M160 118 C 160 146, 136 156, 116 152" fill="none" stroke="${color}" stroke-width="5" stroke-linecap="round"/>
    <circle cx="114" cy="152" r="7" fill="#263238"/>
    ${face(100, 96)}`,
};

export function organSvg(organId, { title = true } = {}) {
  const organ = ORGANS[organId] || ORGANS.SANTRAL;
  const body = (BODIES[organId] || BODIES.SANTRAL)(organ.color);
  return `<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${organ.name}">${title ? `<title>${organ.name}</title>` : ''}${body}</svg>`;
}
