// Yerel geliştirme sunucusu (bağımlılıksız). Vercel'de bu dosya kullanılmaz; api/ fonksiyonları doğrudan çalışır.
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import routeHandler from './api/route.js';
import healthHandler from './api/health.js';
import { resolveApiKey } from './src/hybrid.js';

try { process.loadEnvFile(); } catch { /* .env yoksa deterministik modda çalışır */ }

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 8000;
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4','.svg': 'image/svg+xml', '.png': 'image/png',
};
const PUBLIC = ['index.html', 'assets/', 'src/catalog.js', 'src/router.js', 'src/app.js', 'src/organs.js', 'klipler/', 'demo/'];

function readBody(req, limit = 10_000) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', chunk => {
      data += chunk;
      if (data.length > limit) reject(new Error('gövde çok büyük'));
    });
    req.on('end', () => resolve(data));
    req.on('error', reject);
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  try {
    if (url.pathname === '/api/route') {
      req.body = req.method === 'POST' ? await readBody(req) : '';
      return await routeHandler(req, res);
    }
    if (url.pathname === '/api/health') return healthHandler(req, res);

    const rel = url.pathname === '/' ? 'index.html' : decodeURIComponent(url.pathname).replace(/^\/+/, '');
    const file = path.resolve(ROOT, rel);
    // Yalnızca tarayıcıya açık dosyalar; .env, api/ ve testler sunulmaz.
    if (!file.startsWith(ROOT + path.sep) || !PUBLIC.some(p => rel === p || (p.endsWith('/') && rel.startsWith(p)))) {
      res.statusCode = 404;
      return res.end('Bulunamadı');
    }
    const content = await readFile(file);
    res.setHeader('Content-Type', TYPES[path.extname(file)] || 'application/octet-stream');
    res.end(content);
  } catch (error) {
    res.statusCode = error.code === 'ENOENT' ? 404 : 500;
    res.end(error.code === 'ENOENT' ? 'Bulunamadı' : 'Sunucu hatası');
  }
});

server.listen(PORT, () => {
  const llm = resolveApiKey(process.env.OPENROUTER_API_KEY) ?`LLM açık (${process.env.OPENROUTER_MODEL || 'varsayılan model'})` : 'LLM kapalı, deterministik mod';
  console.log(`Organ Şikâyet Hattı → http://localhost:${PORT}  ·  ${llm}`);
});
