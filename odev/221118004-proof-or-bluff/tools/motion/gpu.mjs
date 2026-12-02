// ft-motion sahnesini ekran kartıyla işler (ft.mjs yazılımsal WebGL kullanır, 3B için çok yavaş).
//   node gpu.mjs <proje> sheet|stills|render <çıktı> [sn,sn,...] [--sub N]   (ft-motion/examples/bug-otopsisi içinden)
import puppeteer from 'puppeteer-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const FT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const [proj, cmd, out, list] = process.argv.slice(2);
const cfg = JSON.parse(fs.readFileSync(path.join(FT, proj, 'project.json'))), FR = Math.round(cfg.duration * cfg.fps);
const sub = process.argv.includes('--sub') ? Number(process.argv[process.argv.indexOf('--sub') + 1]) : cfg.subframes;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.woff': 'font/woff' };
const srv = http.createServer((q, r) => { const p = path.resolve(FT, '.' + decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(FT + path.sep) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPES[path.extname(p)] ?? 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(p).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const exe = [process.env.CHROME_PATH, process.env.PROGRAMFILES + '/Google/Chrome/Application/chrome.exe', process.env['PROGRAMFILES(X86)'] + '/Microsoft/Edge/Application/msedge.exe'].find(p => p && fs.existsSync(p));
const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--force_high_performance_gpu', '--force-device-scale-factor=1'], protocolTimeout: 600000 });
const pg = await b.newPage();
pg.on('pageerror', e => console.error('[sahne]', e.stack ?? e.message));
pg.on('console', m => { if (m.type() === 'error' && !m.text().includes('404')) console.error('[sahne]', m.text().slice(0, 600)); });
await pg.setViewport({ width: cfg.width, height: cfg.height });
await pg.goto(`http://127.0.0.1:${srv.address().port}/engine/player.html?project=${encodeURIComponent(proj)}&render=1`);
await pg.waitForFunction('window.__ready || window.__error', { timeout: 120000 });
const err = await pg.evaluate(() => window.__error);
if (err) { console.error(err); await b.close(); process.exit(1); }
const grab = async f => Buffer.from(await pg.evaluate((f, S) => { renderFrame(f, S); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }, f, sub), 'base64');
await grab(0); await grab(0); // gölgelendiriciler ve dokular ısınsın
const t0 = Date.now();
if (cmd === 'render') {
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(cfg.fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const from = process.argv.includes('--from') ? Number(process.argv[process.argv.indexOf('--from') + 1]) : 0;
  for (let f = from; f < FR; f++) if (!ff.stdin.write(await grab(f))) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
} else {
  const ts = list && !list.startsWith('--') ? list.split(',').map(Number) : Array.from({ length: 16 }, (_, i) => (i + 0.5) / 16 * cfg.duration), dir = out + '.d';
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  for (const [i, t] of ts.entries()) fs.writeFileSync(path.join(dir, String(i).padStart(3, '0') + '.jpg'), await grab(Math.min(FR - 1, Math.round(t * cfg.fps))));
  if (cmd === 'sheet') { const cols = Math.min(4, ts.length); spawnSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(dir, '%03d.jpg'), '-vf', `scale=${Math.round(1920 / cols)}:-1,tile=${cols}x${Math.ceil(ts.length / cols)}`, '-frames:v', '1', '-q:v', '3', out], { stdio: 'inherit' }); }
}
console.log(`${proj} ${cmd} ${((Date.now() - t0) / 1000).toFixed(0)} sn`);
await b.close(); srv.close();
