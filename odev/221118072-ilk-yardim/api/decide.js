// Vercel serverless fonksiyonu: POST /api/decide {query} → SPEC.md §4 sözleşmesi.
// OpenRouter anahtarı yalnızca burada (ortam değişkeni) durur; istemciye hiç gönderilmez.
import { readFileSync } from 'node:fs';
import { decide } from '../src/decide.js';
import { makeOpenRouterSelector, DEFAULT_MODEL } from '../src/llm.js';

const catalog = JSON.parse(readFileSync(new URL('../catalog.json', import.meta.url), 'utf8'));

export function resolveApiKey(value) {
  const key = String(value ?? '').trim();
  return key && !/your_.*_here/i.test(key) ? key : undefined;
}

export async function handleDecide(query, env = process.env) {
  const apiKey = resolveApiKey(env.OPENROUTER_API_KEY);
  const timeoutMs = Number(env.ROUTER_TIMEOUT_MS) || 2500;
  const llm = apiKey
    ? makeOpenRouterSelector({ apiKey, model: env.OPENROUTER_MODEL || DEFAULT_MODEL, signal: AbortSignal.timeout(timeoutMs + 200) })
    : undefined;
  return decide(query, { catalog, llm, timeoutMs });
}

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ error: 'POST {"query": "..."} bekleniyor' });
  }
  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  const result = await handleDecide(body?.query);
  res.setHeader('Cache-Control', 'no-store');
  return res.status(200).json(result);
}
