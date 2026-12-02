// API işleyicisi ve yerel sunucu: sözleşme, yöntem, yol kaçışı, .env sızıntısı, aralık isteği.
import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import net from 'node:net';
import { spawn } from 'node:child_process';
import { readFileSync, existsSync, writeFileSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { isValid, MAX_QUERY } from '../src/router.mjs';

const root = fileURLToPath(new URL('..', import.meta.url));
const catalog = JSON.parse(readFileSync(root + 'data/catalog.json'));
// Gerçek anahtar ve model ayarı teste sızmasın; gerisi kalır (Windows'ta SystemRoot gerekir).
const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^(OPENROUTER|LLM)_/.test(k)));
let port, proc, yazdik = false;

const bosPort = () => new Promise(ok => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => ok(p)); }); });
// fetch yolu kendi düzeltir; ham yol için http.request gerekir.
const iste = (path, { method = 'GET', headers = {} } = {}) => new Promise((ok, no) => {
  const q = http.request({ host: '127.0.0.1', port, path, method, headers }, res => {
    const parca = [];
    res.on('data', d => parca.push(d));
    res.on('end', () => ok({ kod: res.statusCode, headers: res.headers, govde: Buffer.concat(parca) }));
  });
  q.on('error', no);
  q.end();
});

before(async () => {
  if (!existsSync(root + '.env')) { writeFileSync(root + '.env', 'OPENROUTER_API_KEY=your_test_sentinel\n'); yazdik = true; }
  port = await bosPort();
  proc = spawn(process.execPath, ['server.mjs'], { cwd: root, env: { ...env, PORT: String(port) }, stdio: ['ignore', 'pipe', 'inherit'] });
  await new Promise((ok, no) => { proc.stdout.once('data', ok); proc.once('exit', c => no(new Error('sunucu çıktı: ' + c))); });
});
after(() => { proc?.kill(); if (yazdik) rmSync(root + '.env', { force: true }); });

test('api: geçerli sözleşme ve JSON başlığı', async () => {
  const r = await iste('/api/route?q=' + encodeURIComponent('Ariane 5 neden patladı?'));
  assert.equal(r.kod, 200);
  assert.match(r.headers['content-type'], /application\/json/);
  const o = JSON.parse(r.govde);
  assert.ok(isValid(o, catalog));
  assert.equal(o.clip_id, 'ARIANE_01');
});

test('api: boş, çok uzun ve bozuk kodlu soru çökertmez', async () => {
  for (const [q, beklenen] of [['', 'FALLBACK_01'], ['a'.repeat(MAX_QUERY + 1), 'FALLBACK_SEC'], ['a'.repeat(5000), 'FALLBACK_SEC']]) {
    const o = JSON.parse((await iste('/api/route?q=' + encodeURIComponent(q))).govde);
    assert.equal(o.clip_id, beklenen, String(q.length));
  }
  assert.equal((await iste('/api/route?q=%E0%A4%A')).kod, 200);
});

test('api: GET dışı yöntem 405', async () => {
  for (const method of ['POST', 'PUT', 'DELETE']) assert.equal((await iste('/api/route', { method })).kod, 405, method);
});

test('sunucu: .env ve kök dışı dosya asla sunulmaz', async () => {
  for (const p of ['/.env', '/%2e%65nv', '/../.env', '/..%2f.env', '/../../../../etc/passwd', '/package.json/../.env', '/.gitignore', '/src/..%5c..%5c.env']) {
    const r = await iste(p);
    assert.equal(r.kod, 404, p);
    assert.ok(!r.govde.includes('OPENROUTER_API_KEY'), p);
  }
});

test('sunucu: ana sayfa ve video türü', async () => {
  assert.match((await iste('/')).headers['content-type'], /text\/html/);
  const v = await iste('/clips/BOS_01.jpg');
  assert.equal(v.headers['content-type'], 'image/jpeg');
});

test('sunucu: aralık isteği (videoda sarma) 206 ve doğru bayt', async () => {
  const tam = readFileSync(root + 'clips/BELIRSIZ_01.mp4');
  const r = await iste('/clips/BELIRSIZ_01.mp4', { headers: { range: 'bytes=100-199' } });
  assert.equal(r.kod, 206);
  assert.equal(r.headers['content-range'], `bytes 100-199/${tam.length}`);
  assert.deepEqual(r.govde, tam.subarray(100, 200));
  assert.equal((await iste('/clips/BELIRSIZ_01.mp4', { headers: { range: `bytes=${tam.length}-` } })).kod, 416);
});

test('sunucu: 20 eşzamanlı istek birbirine karışmaz', async () => {
  const rs = await Promise.all(Array.from({ length: 20 }, (_, i) => iste('/api/route?q=' + encodeURIComponent(i % 2 ? 'yarış durumu' : 'heartbleed'))));
  rs.forEach((r, i) => assert.equal(JSON.parse(r.govde).clip_id, i % 2 ? 'YARIS_01' : 'HEART_01'));
});
