// Katalog, replik dosyası ve soru setleri birbiriyle tutarlı mı?
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { route } from '../src/router.mjs';

const oku = p => JSON.parse(readFileSync(new URL('../' + p, import.meta.url)));
const catalog = oku('data/catalog.json'), replik = oku('data/replikler.json');

test('her klibin transkripti 3 bölüm, zamanlar artan ve süre içinde', () => {
  for (const c of catalog.clips) {
    const r = replik[c.clip_id];
    assert.ok(r, c.clip_id);
    assert.equal(r.s.length, 3, c.clip_id);
    assert.equal(r.t.length, 3, c.clip_id);
    assert.ok(r.t[0] < r.t[1] && r.t[1] < r.t[2] && r.t[2] < r.dur, c.clip_id);
    for (const [kim, soz] of r.s.flat()) assert.ok(['U', 'B'].includes(kim) && soz.trim(), c.clip_id);
  }
});

test('can kaybı olan dosyalarda Bay Bug konuşmaz (README sözü)', () => {
  for (const id of ['THERAC_01', 'PATRIOT_01']) assert.ok(replik[id].s.flat().every(([kim]) => kim === 'U'), id);
});

test('video dosyaları boş değil, GitHub 100 MB sınırının altında', () => {
  for (const c of catalog.clips) {
    const n = statSync(new URL('../' + c.video, import.meta.url)).size;
    assert.ok(n > 50_000 && n < 100 * 2 ** 20, c.clip_id + ' ' + n);
  }
});

test('her vaka klibi kendi adıyla bulunur', async () => {
  const kacan = [];
  for (const c of catalog.clips.filter(x => x.category !== 'fallback')) {
    const r = await route(c.title, catalog);
    if (r.clip_id !== c.clip_id) kacan.push(`${c.title} -> ${r.clip_id}`);
  }
  assert.deepEqual(kacan, []);
});

test('soru setleri: kimlik tekil, klip katalogda, setler arasında aynı soru yok', () => {
  const ids = new Set(), sorular = new Map();
  for (const ad of ['golden', 'holdout', 'bagimsiz', 'kontrol2', ...(existsSync(new URL('./yeni_eval.json', import.meta.url)) ? ['yeni'] : [])]) {
    for (const g of oku(`tests/${ad}_eval.json`)) {
      assert.ok(!ids.has(g.id), g.id);
      ids.add(g.id);
      assert.ok(catalog.clips.some(c => c.clip_id === g.expected_clip), g.id);
      const k = g.query.toLocaleLowerCase('tr').trim();
      assert.ok(!sorular.has(k), `${g.id} = ${sorular.get(k)}`);
      sorular.set(k, g.id);
    }
  }
});

test('altın set her rafı ve her vaka kategorisini kapsar', () => {
  const golden = oku('tests/golden_eval.json');
  const var_ = new Set(golden.map(g => g.expected_category));
  const eksik = [...new Set(catalog.clips.map(c => c.category))].filter(k => !var_.has(k));
  assert.deepEqual(eksik, []);
});
