#!/usr/bin/env node
/*
 * Tarayıcıda oynatma denetimi (isteğe bağlı geliştirici aracı). Sunucu çalışıyor olmalı.
 *
 *   node tools/check_playback.js http://127.0.0.1:8000/ docs/playback_check.json
 *
 * 1) Katalogdaki her MP4'ü <video> ile yükler, 1.5 sn oynatır, currentTime ilerledi mi bakar.
 * 2) Arayüz akışı: soru gönderir; bekleme videosunun SESSİZ oynadığını ve
 *    ardından cevap klibine geçildiğini doğrular.
 */
'use strict';
const { chromium } = require('playwright');
const fs = require('fs');

const BASE = process.argv[2] || 'http://127.0.0.1:8000/';
const OUT = process.argv[3];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const catalog = await (await page.request.get(BASE + 'api/catalog')).json();
  const items = [...catalog.clips.map((c) => ({ id: c.id, video: c.video })), { id: 'wait-loop', video: catalog.wait_loop.video }];
  await page.goto(BASE);
  const results = {};
  for (const item of items) {
    results[item.id] = await page.evaluate(async ({ src }) => {
      const v = document.createElement('video');
      v.muted = true;
      v.src = src;
      try {
        await new Promise((resolve, reject) => {
          v.addEventListener('canplay', resolve, { once: true });
          v.addEventListener('error', () => reject(new Error('error ' + (v.error && v.error.code))), { once: true });
          setTimeout(() => reject(new Error('canplay zaman aşımı')), 8000);
        });
        await v.play();
        await new Promise((r) => setTimeout(r, 1500));
        const t = v.currentTime;
        const out = { ok: t > 0.8 && !v.error, currentTime: +t.toFixed(2), duration: +v.duration.toFixed(2), width: v.videoWidth };
        v.pause();
        return out;
      } catch (err) {
        return { ok: false, error: String(err) };
      }
    }, { src: item.video });
    console.log(`${results[item.id].ok ? '✅' : '❌'} ${item.id}`, JSON.stringify(results[item.id]));
  }

  // Arayüz: sessiz bekleme döngüsü + geçiş
  const ui = await browser.newPage();
  await ui.goto(BASE);
  await ui.waitForFunction(() => document.getElementById('catalog-count').textContent !== '0');
  await ui.fill('#query', 'Merge conflict nasıl çözülür?');
  await ui.click('#ask-button');
  await ui.waitForTimeout(300);
  const waiting = await ui.evaluate(() => {
    const w = document.getElementById('wait-video');
    return { stage: document.getElementById('stage').className, muted: w.muted, paused: w.paused,
             soundButton: Boolean(document.getElementById('sound-button')) };
  });
  await ui.waitForFunction(() => document.getElementById('stage').classList.contains('answering'), null, { timeout: 15000 });
  await ui.waitForTimeout(800);
  const answering = await ui.evaluate(() => ({
    waitPaused: document.getElementById('wait-video').paused,
    answerTime: document.getElementById('answer-video').currentTime,
  }));
  results.ui_wait_flow = {
    ok: waiting.stage.includes('waiting') && waiting.muted && !waiting.paused && !waiting.soundButton
        && answering.waitPaused && answering.answerTime > 0,
    waiting, answering,
  };
  console.log(`${results.ui_wait_flow.ok ? '✅' : '❌'} ui_wait_flow`, JSON.stringify(results.ui_wait_flow));
  await browser.close();
  if (OUT) fs.writeFileSync(OUT, JSON.stringify(results, null, 2));
  process.exit(Object.values(results).every((r) => r.ok) ? 0 : 1);
})().catch((err) => { console.error(err); process.exit(1); });
