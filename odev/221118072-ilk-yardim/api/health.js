// GET /api/health → hangi modelin kullanıldığını ve anahtarın tanımlı olup olmadığını söyler (anahtarın kendisini değil).
import { DEFAULT_MODEL } from '../src/llm.js';
import { resolveApiKey } from './decide.js';

export default function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  res.status(200).json({
    llm: Boolean(resolveApiKey(process.env.OPENROUTER_API_KEY)),
    model: process.env.OPENROUTER_MODEL || DEFAULT_MODEL,
    model_from_env: Boolean(process.env.OPENROUTER_MODEL),
  });
}
