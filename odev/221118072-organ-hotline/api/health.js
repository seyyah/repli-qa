// GET /api/health → LLM katmanının açık olup olmadığını söyler (anahtarı asla döndürmez).
import { DEFAULT_MODEL, resolveApiKey } from '../src/hybrid.js';

export default function handler(req, res) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.statusCode = 200;
  res.end(JSON.stringify({
    ok: true,
    llm: Boolean(resolveApiKey(process.env.OPENROUTER_API_KEY)),
    model: process.env.OPENROUTER_MODEL || DEFAULT_MODEL,
  }));
}
