import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {dialDistance, HISTORY_SIZE, zap} from '../src/zap.js';

const catalog = JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url), 'utf8'));
const byId = id => catalog.clips.find(c => c.clip_id === id);
const ids = new Set(catalog.clips.map(c => c.clip_id));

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

test('Aynı / Yakın / Uzak kuralları her klip için korunur', () => {
  const random = seeded(1);
  const rules = {ayni: d => d === 0, yakin: d => d === 1, uzak: d => d >= 3};
  for (const current of catalog.clips) {
    for (const [mode, rule] of Object.entries(rules)) {
      for (let i = 0; i < 20; i++) {
        const {clip, relaxed} = zap(catalog, current.clip_id, mode, {random});
        assert.notEqual(clip.clip_id, current.clip_id);
        if (!relaxed) assert.ok(rule(dialDistance(catalog.kadran, current.alan, clip.alan)), `${mode}: ${current.clip_id} → ${clip.clip_id}`);
      }
    }
  }
});

test('portre örneği: Uzak modu perspektif, mimari ya da desen önerir', () => {
  const random = seeded(2);
  for (let i = 0; i < 50; i++) {
    const {clip} = zap(catalog, 'PORTRE_02', 'uzak', {random});
    assert.ok(['perspektif', 'mimari', 'desen'].includes(clip.alan), clip.alan);
  }
});

test('son izlenenler tekrar edilmez', () => {
  const random = seeded(3);
  const history = [];
  let current = 'ISIK_01';
  for (let i = 0; i < 40; i++) {
    const {clip, relaxed} = zap(catalog, current, 'uzak', {history, random});
    if (!relaxed) assert.ok(!history.slice(-HISTORY_SIZE).includes(clip.clip_id));
    history.push(current);
    current = clip.clip_id;
  }
});

test('başlangıçta (izlenen klip yokken) tüm arşivden geçerli klip seçilir', () => {
  const {clip} = zap(catalog, null, 'ayni', {random: seeded(4)});
  assert.ok(ids.has(clip.clip_id));
});

test('havuz boşalırsa kural gevşetilir ama boş dönülmez', () => {
  const tiny = {kadran: catalog.kadran, gorevler: [], clips: [byId('PORTRE_01'), byId('PORTRE_02')]};
  const r = zap(tiny, 'PORTRE_01', 'uzak', {random: seeded(5)});
  assert.equal(r.clip.clip_id, 'PORTRE_02');
  assert.equal(r.relaxed, true);
  assert.equal(r.task, null);
});

test('önerilen çizim görevi klibin alanından gelir', () => {
  const random = seeded(6);
  for (let i = 0; i < 30; i++) {
    const {clip, task} = zap(catalog, 'TEMEL_01', 'yakin', {random});
    assert.equal(task.alan, clip.alan);
  }
});

test('aynı tohum aynı sırayı üretir (test edilebilir rastgelelik)', () => {
  const run = () => {
    const random = seeded(9);
    return Array.from({length: 5}, () => zap(catalog, 'FIGUR_01', 'yakin', {random}).clip.clip_id);
  };
  assert.deepEqual(run(), run());
});
