// ZAP: kullanıcının kendi isteğiyle arşivde keşif. Soru almaz, LLM kullanmaz.
// Önce kadran uzaklığına göre filtreler, sonra kalan havuzdan rastgele seçer.

export const MODES = {
  ayni: {ad: 'Aynı', match: d => d === 0},
  yakin: {ad: 'Yakın', match: d => d === 1},
  uzak: {ad: 'Uzak', match: d => d >= 3},
};
export const HISTORY_SIZE = 6;

// Kadran çemberdir: son alan ile ilk alan komşudur.
export function dialDistance(kadran, a, b) {
  const i = kadran.findIndex(k => k.id === a);
  const j = kadran.findIndex(k => k.id === b);
  const d = Math.abs(i - j);
  return Math.min(d, kadran.length - d);
}

const pickOne = (list, random) => list[Math.floor(random() * list.length)];

/**
 * @param {object} catalog
 * @param {string|null} currentId şu an izlenen klip (yoksa tüm arşivden seçilir)
 * @param {'ayni'|'yakin'|'uzak'} mode
 * @param {{history?: string[], random?: () => number}} opts
 * @returns {{clip: object, task: object|null, relaxed: boolean}}
 */
export function zap(catalog, currentId, mode, {history = [], random = Math.random} = {}) {
  const current = catalog.clips.find(c => c.clip_id === currentId);
  const recent = new Set(history.slice(-HISTORY_SIZE));
  const others = catalog.clips.filter(c => c.clip_id !== currentId);
  const inMode = current
    ? others.filter(c => MODES[mode].match(dialDistance(catalog.kadran, current.alan, c.alan)))
    : others;

  // Havuz boşsa önce geçmiş kuralı, sonra mod kuralı gevşetilir; ZAP hiçbir zaman boş dönmez.
  let pool = inMode.filter(c => !recent.has(c.clip_id));
  let relaxed = false;
  if (!pool.length) { pool = inMode; relaxed = true; }
  if (!pool.length) { pool = others; relaxed = true; }

  const clip = pickOne(pool, random);
  const tasks = catalog.gorevler.filter(g => g.alan === clip.alan);
  return {clip, task: tasks.length ? pickOne(tasks, random) : null, relaxed};
}
