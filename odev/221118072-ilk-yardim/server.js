// Yerel geliştirme sunucusu: statik dosyalar + /api/decide (Vercel fonksiyonunun aynısı). Bağımlılık yok.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { existsSync, readFileSync } from 'node:fs';
import { extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { handleDecide } from './api/decide.js';

const ROOT = fileURLToPath(new URL('.', import.meta.url));
const PORT = Number(process.env.PORT) || 8000;
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8' };

// .env'i elle oku (dotenv bağımlılığı olmasın).
if (existsSync(join(ROOT, '.env'))) {
  for (const line of readFileSync(join(ROOT, '.env'), 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/);
    if (m && !(m[1] in process.env)) process.env[m[1]] = m[2];
  }
}

createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/api/decide' && req.method === 'POST') {
    let raw = '';
    for await (const chunk of req) raw += chunk;
    let query;
    try { query = JSON.parse(raw).query; } catch { query = ''; }
    const result = await handleDecide(query);
    res.writeHead(200, { 'Content-Type': TYPES['.json'], 'Cache-Control': 'no-store' });
    return res.end(JSON.stringify(result));
  }
  const path = normalize(join(ROOT, url.pathname === '/' ? 'index.html' : url.pathname));
  if (!path.startsWith(ROOT) || /[\/]\.env/.test(path) || /[\/](api|tools|tests)[\/]/.test(path.slice(ROOT.length - 1))) {
    res.writeHead(404); return res.end();
  }
  try {
    const data = await readFile(path);
    res.writeHead(200, { 'Content-Type': TYPES[extname(path)] || 'application/octet-stream' });
    res.end(data);
  } catch {
    res.writeHead(404); res.end('bulunamadı');
  }
}).listen(PORT, () => console.log(`İlk Yardım Radarı: http://localhost:${PORT}`));
