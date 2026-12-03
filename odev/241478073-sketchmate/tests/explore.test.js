import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {dialDistance, explore, HISTORY_SIZE, LEVELS, targetAreas} from '../src/explore.js';

const catalog = JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url), 'utf8'));
const byId = id => catalog.clips.find(c => c.clip_id === id);
const ALANLAR = catalog.kadran.map(k => k.id);

// Tekrarlanabilir testler için tohumlu rastgele sayı üreteci (mulberry32).
function seeded(seed) {
  return () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

test('kadran çemberdir: portre ile temel komşu', () => {
  assert.equal(dialDistance(catalog.kadran, 'portre', 'temel'), 1);
  assert.equal(dialDistance(catalog.kadran, 'portre', 'mimari'), 4);
  assert.equal(dialDistance(catalog.kadran, 'isik', 'isik'), 0);
});

test('her konu için üç seviye boş değildir, birbirinden ayrıdır ve tüm kadranı kapsar', () => {
  for (const alan of ALANLAR) {
    const sets = Object.keys(LEVELS).map(l => targetAreas(catalog.kadran, alan, l).map(k => k.id));
    for (const s of sets) {
      assert.ok(s.length > 0, alan);
      assert.ok(s.every(id => catalog.clips.some(c => c.alan === id)), `${alan}: hedef alanda klip yok`);
    }
    const all = sets.flat();
    assert.equal(new Set(all).size, all.length, `${alan}: seviyeler çakışıyor`);
    assert.equal(all.length, ALANLAR.length);
  }
});

test('her konu ve seviye için önerilen klip seviyenin alanından gelir', () => {
  const random = seeded(1);
  for (const alan of ALANLAR) {
    for (const [level, {match}] of Object.entries(LEVELS)) {
      for (let i = 0; i < 20; i++) {
        const r = explore(catalog, alan, level, {random});
        assert.equal(r.relaxed, false);
        assert.equal(r.distance, dialDistance(catalog.kadran, alan, r.clip.alan));
        assert.ok(match(r.distance), `${alan}/${level} → ${r.clip.clip_id} (mesafe ${r.distance})`);
      }
    }
  }
});

test('portre örneği: Yakın portre, Orta figür/temel/hayvan/ışık, Uzak perspektif/mimari/desen', () => {
  const random = seeded(2);
  const seen = level => new Set(Array.from({length: 60}, () => explore(catalog, 'portre', level, {random}).clip.alan));
  assert.deepEqual([...seen('yakin')], ['portre']);
  assert.deepEqual([...seen('orta')].sort(), ['figur', 'hayvan', 'isik', 'temel']);
  assert.deepEqual([...seen('uzak')].sort(), ['desen', 'mimari', 'perspektif']);
});

test('Yakın, ekrandaki klibi tekrar önermez', () => {
  const random = seeded(3);
  for (let i = 0; i < 30; i++) assert.notEqual(explore(catalog, 'portre', 'yakin', {exclude: 'PORTRE_02', random}).clip.clip_id, 'PORTRE_02');
});

test('son önerilenler tekrar edilmez', () => {
  const random = seeded(4);
  const history = [];
  for (let i = 0; i < 40; i++) {
    const {clip, relaxed} = explore(catalog, 'isik', 'uzak', {history, random});
    if (!relaxed) assert.ok(!history.slice(-HISTORY_SIZE).includes(clip.clip_id));
    history.push(clip.clip_id);
  }
});

test('havuz boşalırsa kural gevşetilir ama boş dönülmez', () => {
  const tiny = {kadran: catalog.kadran, gorevler: [], clips: [byId('PORTRE_01'), byId('PORTRE_02')]};
  const r = explore(tiny, 'portre', 'uzak', {random: seeded(5)});
  assert.equal(r.clip.alan, 'portre');
  assert.equal(r.relaxed, true);
  assert.equal(r.task, null);
});

test('önerilen çizim görevi klibin alanından gelir', () => {
  const random = seeded(6);
  for (let i = 0; i < 30; i++) {
    const {clip, task} = explore(catalog, 'temel', 'orta', {random});
    assert.equal(task.alan, clip.alan);
  }
});

test('aynı tohum aynı sırayı üretir (test edilebilir rastgelelik)', () => {
  const run = () => {
    const random = seeded(9);
    return Array.from({length: 5}, () => explore(catalog, 'figur', 'orta', {random}).clip.clip_id);
  };
  assert.deepEqual(run(), run());
});
