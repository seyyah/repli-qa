// Vercel fonksiyonu; yerel server.mjs de aynı işleyiciyi kullanır.
import { readFileSync } from 'node:fs';
import { route, MAX_QUERY } from '../src/router.mjs';
import { makeLlm } from '../src/llm.mjs';

// JSON içe aktarma yerine dosya okuma: Vercel'in fonksiyon paketleyicisi bu yolu izler (vercel.json includeFiles).
const catalog = JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url), 'utf8'));

const llm = makeLlm(catalog);
export const warm = () => llm?.('ısınma', AbortSignal.timeout(120000)).catch(e => console.warn('model ısınamadı:', e.message));
const timeoutMs = Number(process.env.ROUTER_TIMEOUT_MS) || 2200;

export default async function handler(req, res) {
  res.setHeader('content-type', 'application/json; charset=utf-8');
  if (req.method !== 'GET') {
    res.statusCode = 405;
    return res.end('{"error":"GET kullanın"}');
  }
  const q = (new URL(req.url, 'http://x').searchParams.get('q') || '').slice(0, MAX_QUERY + 1);
  res.end(JSON.stringify(await route(q, catalog, { llm, timeoutMs })));
}
