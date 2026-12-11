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
