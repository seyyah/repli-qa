// Gemini adaptörü (ağsız, sahte fetch). Cevap biçimi 2026-12-10'da gerçek bir
// gemini-3.6-flash çağrısıyla doğrulanan Interactions API cevabından alınmıştır.
// TDD: önce it.fails ile commit'lendi, kod commit'inde it yapıldı.
import { describe, it, expect, vi } from 'vitest';
import { createGeminiSelector } from '../src/engine/gemini.js';
import catalog from '../catalog.json' with { type: 'json' };

const okResponse = {
  status: 'completed',
  usage: { total_input_tokens: 503, total_output_tokens: 66, total_thought_tokens: 0, total_tokens: 569 },
  steps: [
    { type: 'thought', signature: 'x' },
    { type: 'model_output', content: [{ type: 'text', text: '{"clip_id":"AKOR_AM_01","confidence":0.98,"reason":"la minör"}' }] },
  ],
  model: 'gemini-3.6-flash',
};
const fakeFetch = (status, json) => vi.fn(async () => ({ ok: status === 200, status, json: async () => json, text: async () => JSON.stringify(json) }));

describe('Gemini seçici adaptörü', () => {
  it('isteği enum şeması ve minimal düşünme ile gönderir, seçimi ve kullanımı ayrıştırır', async () => {
    const fetchImpl = fakeFetch(200, okResponse);
    const onUsage = vi.fn();
    const llm = createGeminiSelector({ apiKey: 'TEST', model: 'gemini-3.6-flash', fetchImpl, onUsage });
    const out = await llm('la minör nasıl basılır', catalog);

    expect(out).toEqual({ clip_id: 'AKOR_AM_01', confidence: 0.98, reason: 'la minör' });
    expect(onUsage).toHaveBeenCalledWith({ input: 503, output: 66, thought: 0, model: 'gemini-3.6-flash' });

    const [url, init] = fetchImpl.mock.calls[0];
    expect(url).toBe('https://generativelanguage.googleapis.com/v1beta/interactions');
    expect(init.headers['x-goog-api-key']).toBe('TEST');
    const body = JSON.parse(init.body);
    expect(body.model).toBe('gemini-3.6-flash');
    expect(body.generation_config.thinking_level).toBe('minimal');
    expect(body.response_format.schema.properties.clip_id.enum).toContain('FALLBACK_01');
  });

  it.each([[503], [429], [400]])('HTTP %i -> hata fırlatır (decide bunu fallback\'e çevirir)', async (status) => {
    const llm = createGeminiSelector({ apiKey: 'TEST', model: 'm', fetchImpl: fakeFetch(status, { error: { message: 'x' } }) });
    await expect(llm('soru', catalog)).rejects.toThrow(String(status));
  });

  // Regresyon koruması (taslak her şeye hata fırlattığı için bugün de geçer):
  it('anahtar yoksa ağa çıkmadan hata fırlatır', async () => {
    const fetchImpl = fakeFetch(200, okResponse);
    const llm = createGeminiSelector({ apiKey: '', model: 'm', fetchImpl });
    await expect(llm('soru', catalog)).rejects.toThrow();
    expect(fetchImpl).not.toHaveBeenCalled();
  });

  // Regresyon koruması (bugün de geçer): model içerik üretirse seçim sayılmaz.
  it('model_output JSON değilse hata fırlatır', async () => {
    const bad = { ...okResponse, steps: [{ type: 'model_output', content: [{ type: 'text', text: 'İşte akor tablosu: ...' }] }] };
    const llm = createGeminiSelector({ apiKey: 'TEST', model: 'm', fetchImpl: fakeFetch(200, bad) });
    await expect(llm('soru', catalog)).rejects.toThrow();
  });
});
