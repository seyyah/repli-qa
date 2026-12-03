import assert from 'node:assert/strict';
import { readFile, access } from 'node:fs/promises';
import { setTimeout as delay } from 'node:timers/promises';
import test from 'node:test';
import { archiveFiles, replies } from '../src/catalog.mjs';
import { createRouter } from '../src/router.mjs';

const cases = JSON.parse(await readFile(new URL('./golden_eval.json', import.meta.url), 'utf8'));
const ruleOnly = createRouter({ choose: () => assert.fail('Bu girdi model çağırmamalı') });
const weakCue = cases.find(item => item.id === 'B01').query;

test('normal, tekrarlı ve olumsuz altın vakalar kural katmanından geçer', async () => {
  for (const item of cases.filter(({ type }) => type !== 'boundary')) {
    const decision = await ruleOnly(item.query);
    assert.equal(decision.clip_id, item.expected_clip, item.id);
    assert.equal(decision.category, item.expected_category, item.id);
  }
});

test('kısa ve genel test sorularında modeli çağırmadan açıklama ister', async () => {
  assert.equal((await ruleOnly('   ')).clip_id, 'BB02');
  assert.equal((await ruleOnly('Test etmem lazım')).clip_id, 'BB02');
});

test('teknik terim kullanılmadan tarif edilen regresyon sorusunda doğru klibi seçer', async () => {
  const question = 'Bir düzeltmeden sonra eskiden çalışan özellikleri tekrar doğrulamak istiyorum. Hangi yöntemi kullanayım?';
  const decision = await ruleOnly(question);
  assert.equal(decision.clip_id, 'HG02');
  assert.equal(decision.category, 'regresyon');
});

test('ortak sözcükler hava ve kargo takibi sorularını test konusu yapmaz', async () => {
  let modelCalls = 0;
  const route = createRouter({ choose: async () => {
    modelCalls++;
    return { category: 'sinir-deger' };
  } });
  for (const question of ['Bugün hava en az kaç derece olur?', 'Kargo siparişim nerede?']) {
    const result = await route(question);
    assert.equal(result.clip_id, 'BB09');
    assert.equal(result.fallback, true);
  }
  assert.equal(modelCalls, 0);
});

test('modelin aday kümesindeki cevabını doğrular ve sözleşmeye göre döndürür', async () => {
  const route = createRouter({ choose: async (_query, candidates) => {
    assert.ok(candidates.some(item => item.category === 'sinir-deger'));
    return { category: 'sinir-deger' };
  } });
  const result = await route(weakCue);
  assert.deepEqual(Object.keys(result).sort(), ['category', 'clip_id', 'confidence', 'fallback', 'latency_ms', 'reason']);
  assert.equal(result.clip_id, 'EG04');
  assert.equal(result.category, 'sinir-deger');
  assert.equal(result.confidence, 0.70);
  assert.equal(result.fallback, false);
  assert.equal(typeof result.reason, 'string');
  assert.ok(Number.isInteger(result.latency_ms) && result.latency_ms >= 0);
});

test('aday dışı, olmayan klip ve bozuk model yanıtlarını düşürür', async () => {
  for (const invalid of [{ category: 'regresyon' }, { clip_id: 'NO_SUCH_CLIP' }, { category: 'sinir-deger', clip_id: 'NO_SUCH_CLIP' }, null, 'sinir-deger']) {
    const route = createRouter({ choose: async () => invalid });
    const result = await route(weakCue);
    assert.equal(result.clip_id, 'BB02');
    assert.equal(result.category, 'fallback');
    assert.equal(result.fallback, true);
    assert.ok(replies.some(item => item.id === result.clip_id));
  }
});

test('model zaman aşımında isteği iptal eder ve güvenli klip döndürür', async () => {
  const route = createRouter({ timeoutMs: 20, choose: async (_query, _candidates, signal) => {
    await delay(1000, undefined, { signal });
    return { category: 'sinir-deger' };
  } });
  const result = await route(weakCue);
  assert.equal(result.clip_id, 'BB02');
  assert.match(result.reason, /zamanında/);
  assert.ok(result.latency_ms < 500);
});

test('model kapalıyken açık kurallar çalışır ve kararsız vaka güvenli döner', async () => {
  const route = createRouter({ choose: async () => { throw new Error('Model kapalı'); } });
  assert.equal((await route('Sınır değer analizi nasıl yapılır?')).clip_id, 'EG04');
  assert.equal((await route(weakCue)).clip_id, 'BB02');
});

test('uygulamanın sunduğu her arşiv varlığı mevcut', async () => {
  await Promise.all([...archiveFiles.values()].map(path => access(path)));
  assert.equal(new Set(replies.map(clip => clip.id)).size, replies.length);
});
