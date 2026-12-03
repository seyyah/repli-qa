// Keşfet: kullanıcının şu an çizdiği konuya (alan) göre Yakın / Orta / Uzak bir klip önerir.
// Soru almaz, router'ı ve LLM'i kullanmaz; Öğren akışından tamamen ayrıdır.
// Mesafe, katalogdaki kadranda (8 alanlık çember) iki alan arasındaki adım sayısıdır: 0–4.
// Önce seviyeye uyan alanlar filtrelenir, sonra kalan havuzdan rastgele seçilir.

export const LEVELS = {
  yakin: {ad: 'Yakın', ozet: 'Aynı konuda başka bir ders', match: d => d === 0},
  orta: {ad: 'Orta', ozet: 'Komşu konular, biraz farklı bir tarz', match: d => d === 1 || d === 2},
  uzak: {ad: 'Uzak', ozet: 'Hiç alışık olmadığın bir alan', match: d => d >= 3},
};
export const HISTORY_SIZE = 6;

// Kadran çemberdir: son alan ile ilk alan komşudur.
export function dialDistance(kadran, a, b) {
  const i = kadran.findIndex(k => k.id === a);
  const j = kadran.findIndex(k => k.id === b);
  const d = Math.abs(i - j);
  return Math.min(d, kadran.length - d);
}

// Seçilen konu ve seviye için hedef alanlar (arayüz bunları "nereye gideceksin" diye gösterir).
export function targetAreas(kadran, alan, level) {
  return kadran.filter(k => LEVELS[level].match(dialDistance(kadran, alan, k.id)));
}

const pickOne = (list, random) => list[Math.floor(random() * list.length)];

/**
 * @param {object} catalog
 * @param {string} alan kullanıcının şu an çizdiği konu (kadran id'si)
 * @param {'yakin'|'orta'|'uzak'} level
 * @param {{exclude?: string|null, history?: string[], random?: () => number}} opts
 *   exclude: ekranda zaten olan klip (tekrar önerilmez), history: son önerilenler
 * @returns {{clip: object, distance: number, task: object|null, relaxed: boolean}}
 */
export function explore(catalog, alan, level, {exclude = null, history = [], random = Math.random} = {}) {
  const recent = new Set(history.slice(-HISTORY_SIZE));
  const others = catalog.clips.filter(c => c.clip_id !== exclude);
  const inLevel = others.filter(c => LEVELS[level].match(dialDistance(catalog.kadran, alan, c.alan)));

  // Havuz boşsa önce "yakında önerilmedi" kuralı, sonra seviye kuralı gevşetilir; hiçbir zaman boş dönmez.
  let pool = inLevel.filter(c => !recent.has(c.clip_id));
  let relaxed = false;
  if (!pool.length) { pool = inLevel; relaxed = true; }
  if (!pool.length) { pool = others; relaxed = true; }

  const clip = pickOne(pool, random);
  const tasks = catalog.gorevler.filter(g => g.alan === clip.alan);
  return {
    clip,
    distance: dialDistance(catalog.kadran, alan, clip.alan),
    task: tasks.length ? pickOne(tasks, random) : null,
    relaxed,
  };
}
