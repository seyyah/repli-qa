// Yerel geliştirme sunucusu: `npm run dev` → http://localhost:8000
// Statik dosyaları ve /api/select uç noktasını Vercel'dekiyle aynı kodla sunar; Vercel hesabı gerekmez.
// .env varsa okunur; anahtar yalnızca bu Node sürecinde kalır.
import {createServer} from 'node:http';
import {readFile, existsSync, readFileSync} from 'node:fs';
import {extname, join, normalize, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
if (existsSync(join(root, '.env'))) process.loadEnvFile(join(root, '.env'));
const {GET, POST} = await import('./api/select.js');

const PORT = Number(process.env.PORT) || 8000;
const TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml'};
// vercel.json'daki güvenlik başlıkları yerelde de uygulanır; CSP sorunları yayından önce görülür.
const HEADERS = Object.fromEntries(JSON.parse(readFileSync(join(root, 'vercel.json'), 'utf8')).headers[0].headers.map(h => [h.key, h.value]));

async function api(req, res) {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const request = new Request(`http://${req.headers.host}${req.url}`, {
    method: req.method,
    headers: Object.entries(req.headers).filter(([, v]) => typeof v === 'string'),
    body: req.method === 'POST' ? Buffer.concat(chunks) : undefined,
  });
  const handler = {GET, POST}[req.method];
  const response = handler ? await handler(request) : new Response(null, {status: 405});
  res.writeHead(response.status, {...HEADERS, ...Object.fromEntries(response.headers)});
  res.end(Buffer.from(await response.arrayBuffer()));
}

function file(req, res) {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const rel = normalize(path === '/' ? 'index.html' : path.slice(1));
  // Nokta ile başlayan (.env, .git) ve kök dışına çıkan yollar sunulmaz.
  if (rel.startsWith('..') || rel.split(sep).some(p => p.startsWith('.')) || rel.startsWith('api' + sep)) {
    res.writeHead(404, HEADERS).end('Bulunamadı');
    return;
  }
  readFile(join(root, rel), (err, data) => {
    if (err) { res.writeHead(404, HEADERS).end('Bulunamadı'); return; }
    // no-cache: tarayıcı her açılışta dosyanın değişip değişmediğini sorar; geliştirirken eski CSS/JS görünmez.
    res.writeHead(200, {...HEADERS, 'Content-Type': TYPES[extname(rel)] ?? 'application/octet-stream', 'Cache-Control': 'no-cache'}).end(data);
  });
}

createServer((req, res) => {
  const handle = req.url.split('?')[0] === '/api/select' ? api : file;
  Promise.resolve(handle(req, res)).catch(() => { if (!res.headersSent) res.writeHead(500).end(); });
}).listen(PORT, () => {
  console.log(`SketchMate: http://localhost:${PORT}  ·  LLM: ${process.env.OPENROUTER_API_KEY ? 'açık (sunucu tarafı)' : 'kapalı (deterministik)'}`);
});
