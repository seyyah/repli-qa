// Model istemi ve isteğin biçimi. Gerçek model çağrılmaz; fetch yerine istek yakalanır.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { systemPrompt, schema, choices, makeLlm } from '../src/llm.mjs';
import { parseModel } from '../src/router.mjs';

const catalog = JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url)));

async function yakala(env) {
  const asil = globalThis.fetch;
  let istek;
  globalThis.fetch = async (url, init) => { istek = { url, body: JSON.parse(init.body) }; return new Response(JSON.stringify({ choices: [{ message: { content: '{"clip_id":"Y2K_01","confidence":0.8,"reason":"iki haneli yıl"}' } }] })); };
  try { return { yanit: await makeLlm(catalog, env)('2000 yılı hatası', AbortSignal.timeout(1000)), istek }; } finally { globalThis.fetch = asil; }
}

test('istem: kopyalanacak örnek değer yok', () => {
  const s = systemPrompt(catalog);
  for (const kotu of ['"..."', '0.0-1.0', 'en çok 8 kelime', '{"clip_id"']) assert.ok(!s.includes(kotu), kotu);
});

test('istem: şemadaki her kimlik istemde anlatılıyor, bekleme klibi yok', () => {
  const s = systemPrompt(catalog), ids = choices(catalog);
  assert.deepEqual(schema(catalog).properties.clip_id.enum, ids);
  assert.equal(new Set(ids).size, ids.length);
  for (const id of ids) assert.ok(s.includes(id + ':'), id);
  assert.ok(!ids.some(id => id.startsWith('WAIT')));
  for (const id of ids) assert.ok(catalog.clips.some(c => c.clip_id === id), id);
});

test('istek: Ollama ve OpenRouter şemayla, katalog kimlikleriyle sınırlı', async () => {
  for (const env of [{ LLM_BASE_URL: 'http://localhost:11434/v1', LLM_MODEL: 'qwen2.5:3b' }, { OPENROUTER_API_KEY: 'sk-test', LLM_MODEL: 'qwen/qwen3.7-flash' }]) {
    const { yanit, istek } = await yakala(env);
    const f = istek.body.response_format;
    assert.equal(f.type, 'json_schema');
    assert.deepEqual(f.json_schema.schema.properties.clip_id.enum, choices(catalog));
    assert.equal(parseModel(yanit, catalog).clip.clip_id, 'Y2K_01');
    assert.equal('reasoning' in istek.body, env.LLM_BASE_URL === undefined, istek.url);
  }
});
