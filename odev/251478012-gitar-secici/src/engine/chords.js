// Akor yazımı normalleştirme (SPEC.md §3): "la minör", "Am", "AM", "A minor", "A-minör" -> "Am";
// "do majör", "C major", "C akoru" -> "C". Majör ve minör asla karışmaz: "A" ile "Am" farklı akorlardır.
import { fold } from './prefilter.js';

const SOLFEJ = { do: 'C', re: 'D', mi: 'E', fa: 'F', sol: 'G', la: 'A', si: 'B' };
// Niteleyici olmadan da akor sayılan solfej adları (SPEC: "do", "sol"); yalnızca ardından
// akor/nasıl/bas-/çal- geliyorsa ya da cümle bitiyorsa. Böylece "sol elim", "doğru mu mi" akor sayılmaz.
const BARE_OK = new Set(['do', 'sol']);
const BARE_NEXT = /^(?:\s+(?:akor|nasil|bas|cal)|\s*[?.!,]*\s*$)/;

// Katlanmış (küçük harf, Türkçe karaktersiz) metinde solfej adları.
const SOLFEJ_RE = /(?<![a-z0-9])(do|re|mi|fa|sol|la|si)(?:[\s-]+(diyez|bemol))?(?:[\s-]+(major|minor))?(?![a-z0-9])/g;

// Özgün metinde harf adları: kök + (#|b)? + (m | " minör/majör")?
const LETTER_RE =
  /(?<![\p{L}\p{N}])([A-Ga-g])(#|♯|b|♭)?(?:([mM])(?![\p{L}\p{N}])|[\s-]+(min[öo]r|maj[öo]r)(?![\p{L}\p{N}]))?(?![\p{L}\p{N}#♯])/gu;

const chordName = (root, acc, minor) => root.toUpperCase() + (acc || '') + (minor ? 'm' : '');

/** Sorudaki akorları sırasıyla ve tekrarsız döndürür, ör. "Am ile C" -> ["Am", "C"]. */
export function parseChords(query) {
  const found = []; // [konum, akor]
  const f = fold(query);

  for (const m of f.matchAll(SOLFEJ_RE)) {
    const [, name, accWord, quality] = m;
    const rest = f.slice(m.index + m[0].length);
    if (!accWord && !quality && !(BARE_OK.has(name) && BARE_NEXT.test(rest))) continue;
    const acc = accWord === 'diyez' ? '#' : accWord === 'bemol' ? 'b' : '';
    found.push([m.index, chordName(SOLFEJ[name], acc, quality === 'minor')]);
  }

  for (const m of query.matchAll(LETTER_RE)) {
    const [, root, accRaw, mSuffix, qualityWord] = m;
    const minor = Boolean(mSuffix) || /^min/i.test(qualityWord ?? '');
    const qualified = Boolean(mSuffix || qualityWord);
    const nextIsAkor = /^\s+akor/.test(fold(query.slice(m.index + m[0].length)));
    // Niteleyicisiz tek harf yalnızca büyük harfse ya da ardından "akor" geliyorsa akor sayılır ("e peki" değil).
    if (!qualified && !(root === root.toUpperCase() || nextIsAkor)) continue;
    const acc = accRaw === '♯' ? '#' : accRaw === '♭' ? 'b' : accRaw || '';
    found.push([m.index, chordName(root, acc, minor)]);
  }

  return [...new Set(found.sort((a, b) => a[0] - b[0]).map(([, c]) => c))];
}
