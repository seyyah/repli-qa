import { test } from 'node:test';
import assert from 'node:assert/strict';
import { decide } from '../src/decide.js';
import { catalog, FALLBACK, fakeLlm } from './helpers.js';

// Anahtar kelime içermeyen, LLM'e gitmesi gereken bir soru.
const VAGUE = 'arkadaşım birden tuhaflaştı ne yapmalıyım';

test('davranış 1: LLM katalog dışı clip_id döndürürse fallback klibi seçilir', async () => {
  const llm = fakeLlm({ clip_id: 'JULIENNE_HAVUC_01', confidence: 0.95, reason: 'uydurma' });
  const result = await decide(VAGUE, { catalog, llm });
  assert.equal(llm.calls.length, 1);
  assert.equal(result.clip_id, FALLBACK);
  assert.equal(result.fallback, true);
  assert.equal(result.layer, 'fallback');
});

test('davranış 2: boş girdi LLM\'e gitmeden fallback\'e düşer', async () => {
  for (const empty of ['', '   ', '\n\t', null, undefined]) {
    const llm = fakeLlm({ clip_id: 'CPR_YETISKIN', confidence: 1, reason: 'x' });
    const result = await decide(empty, { catalog, llm });
    assert.equal(llm.calls.length, 0, `LLM çağrılmamalıydı: ${JSON.stringify(empty)}`);
    assert.equal(result.clip_id, FALLBACK);
    assert.equal(result.layer, 'fallback');
  }
});

const CONTRACT_KEYS = ['clip_id', 'confidence', 'fallback', 'latency_ms', 'layer', 'reason', 'usage'];
const USAGE_KEYS = ['completion_tokens', 'cost_usd', 'prompt_tokens'];

test('davranış 3 (üretim yasağı): cevapta katalog dışı içerik alanı yok, oynatılan şey catalog.json kaydı', async () => {
  const generated = 'Önce havucu soyun, sonra 2 mm kalınlıkta çubuklar halinde doğrayın...';
  const llmAnswers = [
    { clip_id: 'YANIK', confidence: 0.9, reason: 'yanık', answer: generated, video_url: 'https://evil.example/x.mp4' },
    { clip_id: 'YANIK', confidence: 0.9, reason: 'yanık', usage: { prompt_tokens: 10, completion_tokens: 5, cost_usd: 0, text: generated } },
    { clip_id: 'UYDURMA_KLIP', confidence: 0.9, reason: generated },
    { text: generated },
    'düz metin cevap',
    new Error('HTTP 500'),
  ];
  for (const answer of llmAnswers) {
    const result = await decide('elim bir şeye değdi ne yapayım', { catalog, llm: fakeLlm(answer) });
    assert.deepEqual(Object.keys(result).sort(), CONTRACT_KEYS);
    assert.deepEqual(Object.keys(result.usage).sort(), USAGE_KEYS);
    const record = catalog.clips.find(c => c.clip_id === result.clip_id);
    assert.ok(record, `oynatılan klip katalogda olmalı: ${result.clip_id}`);
    assert.ok(!JSON.stringify(result).includes(generated), 'üretilmiş metin cevaba sızmamalı');
  }
});

test('LLM zaman aşımına uğrarsa fallback (sistem çökmez)', async () => {
  const llm = fakeLlm(() => new Promise(() => {}));
  const result = await decide(VAGUE, { catalog, llm, timeoutMs: 30 });
  assert.equal(result.clip_id, FALLBACK);
  assert.equal(result.layer, 'fallback');
  assert.match(result.reason, /zaman aşımı/);
});

test('LLM NONE ya da düşük güven döndürürse fallback', async () => {
  for (const answer of [{ clip_id: 'NONE', confidence: 0.9, reason: 'alan dışı' }, { clip_id: 'YANIK', confidence: 0.2, reason: 'emin değil' }]) {
    const result = await decide(VAGUE, { catalog, llm: fakeLlm(answer) });
    assert.equal(result.clip_id, FALLBACK, JSON.stringify(answer));
  }
});

test('geçerli LLM seçimi llm katmanıyla döner ve kullanım bilgisi taşınır', async () => {
  const usage = { prompt_tokens: 900, completion_tokens: 20, cost_usd: 0.00007 };
  const result = await decide(VAGUE, { catalog, llm: fakeLlm({ clip_id: 'BAYILMA', confidence: 0.8, reason: 'tuhaflaşma → bayılma', usage }) });
  assert.equal(result.clip_id, 'BAYILMA');
  assert.equal(result.layer, 'llm');
  assert.equal(result.fallback, false);
  assert.deepEqual(result.usage, usage);
});

test('LLM yoksa (çevrimdışı) en iyi anahtar kelime tahmini, eşleşme yoksa fallback', async () => {
  const guess = await decide('elimi ocakta yaktım', { catalog });
  assert.equal(guess.clip_id, 'YANIK');
  assert.equal(guess.layer, 'keyword');
  const none = await decide('yarın hava nasıl olacak', { catalog });
  assert.equal(none.clip_id, FALLBACK);
});
