// Yerel sunucu: statik dosyalar + /api/route
import http from 'node:http';
import { createReadStream, existsSync, statSync } from 'node:fs';
import { dirname, extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = dirname(fileURLToPath(import.meta.url));
if (existsSync(join(root, '.env'))) process.loadEnvFile(join(root, '.env'));
const { default: api, warm } = await import('./api/route.mjs');
// Zaman aşımı iptali Ollama'nın model yüklemesini de keser; soğuk model hiç ısınamaz.
// Yerel model açılışta yüklenir, Ollama 5 dakikada boşaltmasın diye 4 dakikada bir dürtülür.
if (process.env.LLM_BASE_URL?.includes('localhost')) {
  warm();
  setInterval(warm, 240000).unref();
}
const MIME = {
  '.html': 'text/html; charset=utf-8', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.woff2': 'font/woff2',
};
const port = Number(process.env.PORT) || 4173;

http.createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://x');
  if (pathname === '/api/route') return api(req, res);
  const file = normalize(join(root, pathname === '/' ? '/index.html' : pathname));
  // Yalnız bilinen uzantılar ve kök altı: .env asla sunulmaz.
  if (!file.startsWith(root + sep) || !MIME[extname(file)] || !existsSync(file)) {
    res.statusCode = 404;
    return res.end('yok');
  }
  const size = statSync(file).size;
  const headers = { 'content-type': MIME[extname(file)], 'accept-ranges': 'bytes' };
  const m = /bytes=(\d+)-(\d*)/.exec(req.headers.range || '');
  if (!m) {
    res.writeHead(200, { ...headers, 'content-length': size });
    return createReadStream(file).pipe(res);
  }
  const start = Number(m[1]), end = Math.min(m[2] ? Number(m[2]) : size - 1, size - 1);
  if (start > end) { res.writeHead(416); return res.end(); }
  res.writeHead(206, { ...headers, 'content-range': `bytes ${start}-${end}/${size}`, 'content-length': end - start + 1 });
  createReadStream(file, { start, end }).pipe(res);
}).listen(port, '127.0.0.1', () => console.log(`http://localhost:${port}`));
