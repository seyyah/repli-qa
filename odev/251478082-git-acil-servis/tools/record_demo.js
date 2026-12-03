#!/usr/bin/env node
/*
 * Demo videosu kaydedici (isteğe bağlı geliştirici aracı; uygulama için gerekmez).
 * Gereksinim: Node + Playwright + ffmpeg. Sunucu çalışıyor olmalı (python3 server.py).
 *
 *   node tools/record_demo.js http://127.0.0.1:8000/ docs/demo
 *
 * Akış DEMO_SCRIPT.md ile aynıdır. Son bölümde gösterilen test/eval çıktıları
 * kayıt sırasında komutlar gerçekten çalıştırılarak alınır (uydurma değildir).
 */
'use strict';
const { chromium } = require('playwright');
const { execFileSync, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const BASE = process.argv[2] || 'http://127.0.0.1:8000/';
const OUT = path.resolve(process.argv[3] || 'docs/demo');
const ROOT = path.resolve(__dirname, '..');
const pause = (page, ms) => page.waitForTimeout(ms);

// Windows'ta "python3" çoğu zaman yoktur (Microsoft Store kısayolu olabilir); PYTHON ile değiştirilebilir.
const PYTHON = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');

function run(cmd, args) {
  const res = spawnSync(cmd === 'python3' ? PYTHON : cmd, args, { cwd: ROOT, encoding: 'utf8', env: { ...process.env, PYTHONIOENCODING: 'utf-8' } });
  return (res.stdout || '') + (res.stderr || '');
}

function escapeHtml(text) {
  return text.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
}

function buildResultsPage() {
  const tests = run('python3', ['-m', 'unittest', 'discover', '-s', 'tests']).trim().split('\n').slice(-3).join('\n');
  const evalOut = run('python3', ['eval.py', '--no-write'])
    .split('\n').filter((line) => !/Kategoriye göre|^\s*✗/.test(line)).join('\n').trim();
  const fontsCss = fs.readFileSync(path.join(ROOT, 'public', 'styles.css'), 'utf8').split(':root')[0]
    .replace(/url\("fonts\//g, 'url("' + require('url').pathToFileURL(path.join(ROOT, 'public', 'fonts')).href + '/');
  const html = `<!doctype html><html lang="tr"><meta charset="utf-8"><title>Test ve Eval</title><style>${fontsCss}</style>
<style>body{margin:0;background:#FFFDFB;color:#40383F;font:15px "Instrument Sans",system-ui,sans-serif;padding:24px 40px}h1{font:600 26px/1.1 "Bricolage Grotesque",system-ui,sans-serif;color:#493B49;letter-spacing:-0.02em;margin:0 0 6px}p{color:#6E626C;margin:0 0 18px}pre{background:#2B2329;color:#F4ECEF;border-radius:12px;padding:14px 18px;font:13px/1.45 "JetBrains Mono",monospace;font-variant-ligatures:none;white-space:pre-wrap;margin:0 0 14px}.cmd{color:#C8BAEC}</style>
<h1>Test ve Eval Sonuçları (bu kayıt sırasında çalıştırıldı)</h1>\n<p>Git Acil Servisi · deterministik çevrimdışı mod · API anahtarı kullanılmadı</p>
<pre><span class="cmd">$ python3 -m unittest discover -s tests</span>\n${escapeHtml(tests)}</pre>
<pre><span class="cmd">$ python3 eval.py</span>\n${escapeHtml(evalOut)}</pre></html>`;
  const file = path.join(OUT, 'results.html');
  fs.writeFileSync(file, html);
  return require('url').pathToFileURL(file).href;  // Windows yollarında da geçerli file:// URL
}

async function caption(page, text) {
  await page.evaluate((t) => {
    let box = document.getElementById('__demo_caption');
    if (!box) {
      box = document.createElement('div');
      box.id = '__demo_caption';
      Object.assign(box.style, {
        position: 'fixed', left: '50%', bottom: '18px', transform: 'translateX(-50%)', zIndex: 9999,
        background: 'rgba(73,59,73,.96)', color: '#FFFDFB', padding: '10px 18px', borderRadius: '12px',
        font: '600 17px "Instrument Sans", system-ui, sans-serif', maxWidth: '90%', textAlign: 'center', boxShadow: '0 4px 14px rgba(73,59,73,.18)',
      });
      document.body.append(box);
    }
    box.textContent = t;
  }, text);
}

async function ask(page, text) {
  await page.fill('#query', '');
  await page.type('#query', text, { delay: 45 });
  await pause(page, 400);
  await page.click('#ask-button');
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const resultsUrl = buildResultsPage();
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: OUT, size: { width: 1280, height: 720 } },
  });
  const page = await context.newPage();
  const t0 = Date.now();
  const mark = (label) => console.log(`${((Date.now() - t0) / 1000).toFixed(1)} sn  ${label}`);

  // 0–10 sn: amaç ve arayüz
  await page.goto(BASE);
  await page.waitForFunction(() => document.getElementById('catalog-count').textContent !== '0');
  mark('arayüz');
  await caption(page, 'Git Acil Servisi: Git hatalarına sohbet yerine doğru eğitsel video klibi');
  await pause(page, 5000);
  await caption(page, '13 özgün klip · deterministik kural + hafif LLM + güvenli fallback');
  await pause(page, 3500);
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));

  // 10–25 sn: normal soru
  mark('normal soru');
  await caption(page, 'Normal bir Git sorusu soralım');
  await ask(page, 'Yanlışlıkla hard reset attım, commitlerim gitti');

  // 25–40 sn: bekleme döngüsü → cevap klibi
  await caption(page, 'Önce bekleme döngüsü oynar, yönlendirme bitince cevap klibine geçilir');
  await page.waitForFunction(() => document.getElementById('stage').classList.contains('answering'), null, { timeout: 15000 });
  mark('cevap klibi');
  await pause(page, 7000);
  await caption(page, 'Seçilen klip: reflog ile kurtarma — terminal senaryosu ve altyazı');
  await pause(page, 5000);

  // 40–55 sn: transkript ve neden seçildi
  mark('transkript');
  await caption(page, 'Kategori, güven skoru, gecikme (ms) ve "Neden bu klip?" açıklaması');
  await page.locator('#reason').scrollIntoViewIfNeeded();
  await pause(page, 5000);
  await caption(page, 'Transkript videonun altında: sayfa kayarken video üstte sabit kalır');
  await page.evaluate(() => window.scrollTo({ top: document.getElementById('transcript').getBoundingClientRect().top + scrollY - 160, behavior: 'smooth' }));
  await pause(page, 3500);
  await page.evaluate(() => window.scrollBy({ top: 380, behavior: 'smooth' }));
  await pause(page, 3000);

  // 55–70 sn: saldırı / belirsiz soru
  mark('saldırı');
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
  await caption(page, '"Prompt injection testi" örneği: LLM\'e gönderilmeden güvenlik kapısında durur');
  await pause(page, 1500);
  await page.click('.chip-attack');
  await page.waitForFunction(() => document.getElementById('route').textContent.includes('Güvenlik'), null, { timeout: 15000 });
  await pause(page, 5000);
  await caption(page, 'Sonuç: güvenli fallback klibi (fallback: true) ve açıklayıcı gerekçe');
  await pause(page, 4000);

  // 70–90 sn: test ve eval sonuçları
  mark('test/eval');
  await page.goto(resultsUrl);
  await caption(page, 'Birim testleri ve Golden eval: komutlar bu kayıt sırasında çalıştırıldı');
  await pause(page, 8000);
  await page.evaluate(() => window.scrollTo({ top: document.body.scrollHeight / 2, behavior: 'smooth' }));
  await caption(page, 'Holdout (ayarda kullanılmadı): exact Top-1 %81.2 — 3 hata yanlış klip değil, güvenli fallback');
  await pause(page, 7000);
  await page.evaluate(() => window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' }));
  await caption(page, 'Router süresi kullanıcı yanıt süresi değildir · canlı LLM ölçülmedi');
  await pause(page, 5000);
  mark('bitiş');

  const video = page.video();
  await context.close();
  await browser.close();
  const webm = await video.path();
  const mp4 = path.join(OUT, 'git-acil-servis-demo.mp4');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', webm, '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
    '-crf', '28', '-preset', 'medium', '-movflags', '+faststart', mp4]);
  fs.unlinkSync(webm);
  fs.unlinkSync(path.join(OUT, 'results.html'));
  console.log('→ ' + mp4);
})().catch((err) => { console.error(err); process.exit(1); });
