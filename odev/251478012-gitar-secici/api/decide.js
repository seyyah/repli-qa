// Vercel serverless fonksiyonu: POST /api/decide  {"q": "..."}  ->  SPEC.md §4'teki 6 alanlı JSON.
// Gemini anahtarı yalnızca burada (sunucu ortam değişkeni) kullanılır; istemciye gitmez.
import catalog from '../catalog.json' with { type: 'json' };
import { decide } from '../src/engine/decide.js';
import { createGeminiSelector } from '../src/engine/gemini.js';

const MAX_BODY_BYTES = 4096;

async function readQuery(req) {
  if (req.body !== undefined) {
    const b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body;
    return b?.q;
  }
  let raw = '';
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > MAX_BODY_BYTES) break;
  }
  return JSON.parse(raw || '{}').q;
}

function send(res, status, obj, usage) {
  res.statusCode = status;
  // Token kullanımı gövdeye değil başlığa yazılır (gövde SPEC §4'teki 6 alan olarak kalır); eval maliyet ölçer.
  if (usage) res.setHeader('X-LLM-Usage', `${usage.input},${usage.output},${usage.thought},${usage.calls}`);
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(obj));
}

export default async function handler(req, res) {
  if (req.method !== 'POST') return send(res, 405, { error: 'Yalnızca POST' });
  let q;
  try {
    q = await readQuery(req);
  } catch {
    q = '';
  }
  const usage = { input: 0, output: 0, thought: 0, calls: 0 };
  const select = createGeminiSelector({
    apiKey: process.env.GEMINI_API_KEY,
    model: process.env.GEMINI_MODEL || undefined,
    onUsage: (u) => { usage.input += u.input; usage.output += u.output; usage.thought += u.thought; },
  });
  const llm = (q, cat) => { usage.calls++; return select(q, cat); };
  const timeoutMs = Number(process.env.ROUTER_TIMEOUT_MS) || undefined;
  const result = await decide(typeof q === 'string' ? q : '', { catalog, llm, timeoutMs });
  return send(res, 200, result, usage);
}
