import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildRequest, makeOpenRouterSelector } from '../src/llm.js';
import { catalog } from './helpers.js';

test('LLM istemi yalnızca soruyu ve clip_id + title + tags listesini içerir (transkript yok)', () => {
  const body = buildRequest('elim yandı', catalog.clips, 'qwen/test');
  const text = JSON.stringify(body.messages);
  assert.ok(text.includes('elim yandı'));
  for (const clip of catalog.clips) {
    assert.ok(text.includes(clip.clip_id));
    assert.ok(text.includes(clip.title));
    assert.ok(!text.includes(clip.transcript.slice(0, 40)), 'transkript gönderilmemeli');
    assert.ok(!text.includes(clip.source_url), 'kaynak linki gönderilmemeli');
  }
});

test('çıktı JSON şemasıyla kısıtlı: clip_id enum = katalog kimlikleri + NONE', () => {
  const body = buildRequest('x', catalog.clips, 'qwen/test');
  assert.equal(body.temperature, 0);
  assert.equal(body.response_format.type, 'json_schema');
  const schema = body.response_format.json_schema.schema;
  assert.deepEqual(schema.properties.clip_id.enum, [...catalog.clips.map(c => c.clip_id), 'NONE']);
  assert.deepEqual(schema.required.sort(), ['clip_id', 'confidence', 'reason']);
  assert.equal(schema.additionalProperties, false);
});

test('OpenRouter cevabı ayrıştırılır, token ve maliyet usage olarak döner', async () => {
  const fetchImpl = async () => ({
    ok: true,
    json: async () => ({
      choices: [{ message: { content: '{"clip_id":"YANIK","confidence":0.9,"reason":"yanık"}' } }],
      usage: { prompt_tokens: 800, completion_tokens: 25, cost: 0.000061 },
    }),
  });
  const select = makeOpenRouterSelector({ apiKey: 'k', model: 'qwen/test', fetchImpl });
  const answer = await select('elim yandı', catalog.clips);
  assert.equal(answer.clip_id, 'YANIK');
  assert.deepEqual(answer.usage, { prompt_tokens: 800, completion_tokens: 25, cost_usd: 0.000061 });
});

test('HTTP hatası ya da bozuk JSON hata fırlatır (decide bunu fallback yapar)', async () => {
  const bad = makeOpenRouterSelector({ apiKey: 'k', model: 'm', fetchImpl: async () => ({ ok: false, status: 429, json: async () => ({}) }) });
  await assert.rejects(bad('x', catalog.clips), /HTTP 429/);
  const broken = makeOpenRouterSelector({
    apiKey: 'k', model: 'm',
    fetchImpl: async () => ({ ok: true, json: async () => ({ choices: [{ message: { content: 'Tabii! İşte cevabınız...' } }] }) }),
  });
  await assert.rejects(broken('x', catalog.clips), /JSON/);
});
