// Aşama 2: Gemini Flash seçici (yalnızca sunucuda çalışır; anahtar istemciye gitmez).
// İstek/cevap biçimi: Gemini Interactions API (Api-Revision 2026-05-20), 2026-12-10'da
// gerçek bir gemini-3.6-flash çağrısıyla doğrulandı. Çıktı enum şemasıyla sınırlıdır.
import { buildPrompt, buildSchema } from './llm-prompt.js';

export const GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/interactions';
export const DEFAULT_MODEL = 'gemini-3.6-flash';

/**
 * @returns {(query: string, catalog: object) => Promise<{clip_id, confidence, reason}>}
 * onUsage({input, output, thought, model}) token kullanımını maliyet ölçümü için bildirir.
 */
export function createGeminiSelector({ apiKey, model = DEFAULT_MODEL, fetchImpl = fetch, onUsage } = {}) {
  return async (query, catalog) => {
    if (!apiKey) throw new Error('GEMINI_API_KEY tanımlı değil');

    const res = await fetchImpl(GEMINI_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-goog-api-key': apiKey, 'Api-Revision': '2026-05-20' },
      body: JSON.stringify({
        model,
        input: buildPrompt(query, catalog),
        generation_config: { thinking_level: 'minimal' },
        response_format: { type: 'text', mime_type: 'application/json', schema: buildSchema(catalog) },
      }),
    });
    if (!res.ok) throw new Error(`Gemini HTTP ${res.status}`);

    const data = await res.json();
    const u = data.usage ?? {};
    onUsage?.({
      input: u.total_input_tokens ?? 0,
      output: u.total_output_tokens ?? 0,
      thought: u.total_thought_tokens ?? 0,
      model: data.model ?? model,
    });

    const text = data.steps?.find((s) => s.type === 'model_output')?.content?.find((c) => c.type === 'text')?.text;
    if (!text) throw new Error('Gemini cevabında model_output yok');
    const parsed = JSON.parse(text); // JSON değilse fırlatır -> decide() fallback'e çevirir
    return { clip_id: parsed.clip_id, confidence: parsed.confidence, reason: parsed.reason };
  };
}
