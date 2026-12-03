// Vercel serverless fonksiyonu: POST /api/route  {"query": "..."}  →  SPEC.md §3 JSON'u.
// server.js yerelde aynı fonksiyonu çağırır.
import { route, resolveApiKey } from '../src/hybrid.js';
import { MAX_QUERY_CHARS } from '../src/router.js';

export default async function handler(req, res) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') {
    res.statusCode = 405;
    res.end(JSON.stringify({ error: 'Yalnızca POST' }));
    return;
  }
  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  const query = String(body?.query ?? '').slice(0, MAX_QUERY_CHARS);
  const result = await route(query, {
    apiKey: resolveApiKey(process.env.OPENROUTER_API_KEY),
    model: process.env.OPENROUTER_MODEL,
    timeoutMs: Number(process.env.ROUTER_TIMEOUT_MS) || undefined,
  });
  res.statusCode = 200;
  res.end(JSON.stringify(result));
}
