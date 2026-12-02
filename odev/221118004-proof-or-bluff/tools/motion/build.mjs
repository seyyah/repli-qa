// Klip üretim hattı (Windows). ft-motion (github.com/karafft/ft-motion) kurulu olmalı.
//   node tools/motion/build.mjs <ft-motion yolu> voice|sheet|render [CLIP_ID ...]
// voice : yazgi-tts sesi (TTS_PYTHON) + dudak verisi -> ft/examples/bug-otopsisi/clips/<ID>/
// sheet : kontrol kareleri      render: ses karışımı + mp4 -> ../../clips/<ID>.mp4
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { REPLIK, shown, spoken } from './replik.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const [ftArg, cmd, ...ids] = process.argv.slice(2);
const ft = path.resolve(ftArg);
const ex = path.join(ft, 'examples/bug-otopsisi');
const list = ids.length ? ids : Object.keys(REPLIK);
const catalog = JSON.parse(fs.readFileSync(path.join(root, 'data/catalog.json')));
const cases = catalog.clips.filter(c => c.kind === 'hikaye');
const dir = id => path.join(ex, 'clips', id);
// Kapak karesi: ilk canlandırmanın içinden; canlandırması olmayan klipte ilk cümleden.
const poster = c => { if (c.coz) { const w = c.segs[0].lines.find(x => x.tv); return w.t0 + (w.t1 - w.t0) * 0.86; } const l = c.segs.flatMap(s => s.lines), tv = l.find(x => x.tv && x.t1 - x.t0 > 2.5 && l.indexOf(x) > 2) ?? l.find(x => x.tv); return tv ? tv.t0 + Math.min(3.2, (tv.t1 - tv.t0) * 0.75) : l[0].t0 + 1; };
const LEAD = 0.45, GAP = 0.3, TEA = 5.2, SON = [5.35, 6.85, 8.8], SR = 48000;

fs.mkdirSync(ex, { recursive: true });
for (const f of fs.readdirSync(here)) if (/\.(js|py)$/.test(f) || f === 'gpu.mjs') fs.copyFileSync(path.join(here, f), path.join(ex, f));

if (cmd === 'voice') {
  // TTS_PYTHON: yazgi-tts kurulu Python. Ses dosyası metne göre adlandırılır, metin değişince yeniden üretilir.
  const py = process.env.TTS_PYTHON ?? 'python', vdir = path.join(ex, 'voice');
  fs.mkdirSync(vdir, { recursive: true });
  const file = (who, text, ciddi) => path.join(vdir, createHash('sha1').update((who === 'B' ? 'v5' : 'v2') + who + ciddi + text).digest('hex').slice(0, 16) + '.wav');
  const jobs = list.flatMap(id => [...REPLIK[id].s, REPLIK[id].son ?? []].flat().map(([who, text]) => ({ who, text: spoken(text), serious: !!REPLIK[id].ciddi, out: file(who, spoken(text), !!REPLIK[id].ciddi) })));
  fs.writeFileSync(path.join(ex, 'jobs.json'), JSON.stringify(jobs));
  execFileSync(py, ['-X', 'utf8', path.join(here, 'tts.py'), path.join(ex, 'jobs.json')], { stdio: ['ignore', 'inherit', 'inherit'] });
  for (const id of list) {
    const R = REPLIK[id], parts = [], segs = [];
    let t = LEAD, n = 0;
    fs.mkdirSync(dir(id), { recursive: true });
    [...R.s, ...(R.son ? [R.son] : [])].forEach((sg, k) => {
      const bitis = R.son && k === R.s.length ? segs.at(-1).t1 : null;
      const lines = sg.map(([who, text, tv], i) => {
        if (R.at) t = R.at[n++];
        if (bitis) t = bitis + SON[i]; // çay yudumundan sonra
        if (tv === 'g') t += 1.5; // itiraftan önce sessizlik
        if (tv === 'k') t += 0.5;
        // Perde ve biçim değiştirme yok (sesi sıkıştırıp mekanikleştiriyordu); yalnız düzey eşitleme.
        const pcm = execFileSync('ffmpeg', ['-v', 'error', '-i', file(who, spoken(text), !!R.ciddi), '-af', 'highpass=f=60,loudnorm=I=-18:TP=-2:LRA=9', '-ac', '1', '-ar', String(SR), '-f', 'f32le', '-'], { maxBuffer: 1 << 28 });
        const x = new Float32Array(pcm.buffer.slice(pcm.byteOffset, pcm.byteOffset + pcm.length)), dur = x.length / SR, hop = SR / 60, env = [];
        for (let q = 0; q * hop < x.length; q++) { let e = 0; for (let j = q * hop | 0; j < Math.min(x.length, (q + 1) * hop | 0); j++) e += x[j] * x[j]; env.push(Math.sqrt(e / hop)); }
        const peak = [...env].sort((a, b) => a - b)[Math.floor(env.length * 0.95)] || 1, nrm = env.map(e => Math.min(1, e / peak));
        // Harf ilerlemesi yalnız sesli anlarda akar: duraklarda ağız durur.
        const tot = nrm.reduce((a, e) => a + (e > 0.06 ? 1 : 0), 0) || 1; let acc = 0; const prog = nrm.map(e => +((acc += e > 0.06 ? 1 : 0) / tot).toFixed(3));
        const l = { who, text: shown(text), say: spoken(text).toLocaleLowerCase('tr').replace(/[^a-zçğıöşüâ ]/g, ''), tv: tv === 'tv' ? 1 : 0, ev: tv === 'k' ? 1 : 0, g: tv === 'g' ? 1 : 0, r: tv === 'r' ? 1 : 0, c: tv === 'c' ? 1 : 0, t0: +t.toFixed(3), t1: +(t + dur).toFixed(3), env: nrm.map(e => +e.toFixed(2)), prog };
        parts.push({ t, x });
        if (R.coz && sg[i + 1]?.[2] === 'tv' && tv !== 'tv') t += 0.75; // televizyona dalış
        if (!R.coz && k === 0 && tv === 'tv' && sg[i + 1]?.[2] !== 'tv') t += 2.9; // açılıştan sonra dosya kartı
        const nx = sg[i + 1]; t += dur + (nx && nx[0] !== who ? 0.45 : 0.38);
        return l;
      });
      segs.push({ t0: lines[0].t0, t1: lines[lines.length - 1].t1, lines });
      t += 0.6;
    });
    const son = R.son ? segs.pop() : null;
    const isCase = cases.some(c => c.clip_id === id), end = segs[segs.length - 1].t1, total = R.sure ?? Math.ceil((end + (R.coz ? 2 : !isCase ? 1 : R.ciddi ? 1.8 : son ? SON[2] : TEA)) * 30) / 30;
    // Damga: son bölümde, uzun (3,5 sn üstü) son Uğur cümlesiyle.
    const last = segs[2]?.lines.filter(l => l.who === 'U'), st = isCase ? (last.findLast(l => l.t1 - l.t0 > 3.5) ?? last[last.length - 1]).t0 : 0;
    const mix = new Float32Array(Math.ceil(total * SR));
    for (const p of parts) for (let j = 0, o = Math.round(p.t * SR); j < p.x.length && j + o < mix.length; j++) mix[j + o] += p.x[j];
    fs.writeFileSync(path.join(dir(id), 'voice.f32'), Buffer.from(mix.buffer));
    const c = catalog.clips.find(x => x.clip_id === id) ?? (R.baslik ? { title: R.baslik, category: R.kategori } : { ...catalog.wait, category: 'wait' });
    fs.writeFileSync(path.join(dir(id), 'clip.json'), JSON.stringify({ id, coz: R.coz ?? null, son, tur: R.tur ?? '', bedel: R.bedel ?? '', title: c.title, year: c.year ?? '', category: c.category, stampAt: st, no: cases.findIndex(x => x.clip_id === id) + 1, of: cases.length, tedavi: R.tedavi ?? '', sebep: R.sebep ?? '', kanit: R.kanit ?? null, ciddi: !!R.ciddi, segs }));
    fs.copyFileSync(path.join(here, 'fonts.css'), path.join(dir(id), 'fonts.css'));
    fs.writeFileSync(path.join(dir(id), 'project.json'), JSON.stringify({ name: id, width: 1280, height: 720, fps: 30, duration: total, bpm: 120, subframes: 3, lang: 'tr', scene: '../../scene.js', fonts: { css: ['fonts.css'], preload: ['800 40px InterTR', "700 40px 'JetBrains Mono'"] } }));
    console.log(id, total.toFixed(1) + ' sn');
  }
}

if ((cmd === 'voice' || cmd === 'replik') && !ids.length) { // replik: yalnız data/replikler.json
  const all = Object.fromEntries(list.map(id => {
    const c = JSON.parse(fs.readFileSync(path.join(dir(id), 'clip.json'))), p = JSON.parse(fs.readFileSync(path.join(dir(id), 'project.json')));
    return [id, { s: REPLIK[id].s.map((sg, k, a) => [...sg, ...(k === a.length - 1 ? REPLIK[id].son ?? [] : [])].map(([who, text]) => [who, shown(text)])), t: c.segs.map(x => +x.t0.toFixed(2)), dur: +p.duration.toFixed(2) }];
  }));
  fs.writeFileSync(path.join(root, 'data/replikler.json'), JSON.stringify(all, null, 1) + '\n');
}

const rel = id => path.relative(ft, dir(id)).split(path.sep).join('/');
const gpu = (id, ...a) => execFileSync('node', [path.join(ex, 'gpu.mjs'), rel(id), ...a], { cwd: ft, stdio: 'inherit' });
if (cmd === 'sheet') for (const id of list) gpu(id, 'sheet', path.join(ex, `sheet_${id}.jpg`), '--sub', '2');
if (cmd === 'render' || cmd === 'audio' || cmd === 'tail') { // tail: yalnız klip sonunu işleyip önceki görüntüye ekler
  // audio: görüntüye dokunmadan yalnız sesi yeniler
  const py = path.join(ft, '.venv/Scripts/python.exe');
  for (const id of list) {
    const clip = JSON.parse(fs.readFileSync(path.join(dir(id), 'clip.json')));
    const { windows, actSfx } = await import(pathToFileURL(path.join(ex, 'acts.js')).href), { cozWindows, cozSfx } = await import(pathToFileURL(path.join(ex, 'muayene.js')).href), E = clip.segs.at(-1).t1, W = clip.no ? windows(clip) : [], c = clip.no ? clip.stampAt : clip.segs[2]?.t0;
    const sfx = clip.coz ? cozSfx(clip, cozWindows(clip)) : id.startsWith('WAIT') && clip.tur !== 'cay' ? (clip.tur === 'damga' ? [[2.25, 'stamp', 0.9]] : clip.tur === 'saat' ? [[0.8, 'drum', 1]] : clip.tur === 'kayit' ? [[0.4, 'clunk', 0.6]] : clip.tur === 'yazi' ? [[0.1, 'type', 0.5]] : []) : id.startsWith('WAIT') ? [[1.0, 'drum', 1], [5.3, 'glass', 0.5], [7.72, 'slurp', 1], [9.24, 'gulp', 0.8], [11.33, 'glass', 0.6]] : id === 'FALLBACK_SEC' ? [[c + 1.25, 'stamp', 1]] : !clip.no ? [] : [[0.2, 'paper', 0.8], ...(W[0] ? [[W[0].t1 - 0.9, 'riser', 0.7], [W[0].t1 + 0.5, 'stamp', 1], [W[0].t1 + 0.5, 'boom', clip.ciddi ? 0.15 : 0.45]] : []), ...clip.segs[0].lines.filter(l => l.r).flatMap(l => [[l.t0 + 0.1, 'blip', 0.8], [l.t0 + 0.9, 'blip2', 0.8], [l.t0 + 1.5, 'clunk', 0.8]]), ...W.slice(1).filter(Boolean).flatMap(w => [[w.t0 + 0.45, 'whoosh', 0.8]]), ...actSfx(id, W), [c + 1.25, 'stamp', clip.ciddi ? 0.5 : 1], [c + 1.8, 'type', 0.7], ...(clip.ciddi ? [] : [[E + 0.82, 'glass', 0.5], [E + 2.05, 'slurp', 1], [E + 3.32, 'gulp', 1], [E + 3.72, 'ahh', 1], [E + 5.1, 'glass', 0.9]])];
    fs.writeFileSync(path.join(dir(id), 'sfx.json'), JSON.stringify(sfx));
    fs.mkdirSync(path.join(dir(id), 'out'), { recursive: true });
    execFileSync(fs.existsSync(py) ? py : 'python', ['-X', 'utf8', path.join(ex, 'sound.py'), dir(id)], { stdio: 'inherit', cwd: ex });
    if (cmd === 'audio') {
      const out = path.join(root, 'clips', id + '.mp4'), nw = path.join(dir(id), 'out', id + '.yeni.mp4');
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', out, '-i', path.join(dir(id), 'out', 'audio.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '96k', '-ar', '48000', '-shortest', '-movflags', '+faststart', nw]);
      fs.copyFileSync(nw, out);
      console.log('->', id, 'ses');
      continue;
    }
    const tmp = path.join(dir(id), 'out', id + '.mp4');
    if (cmd === 'tail') {
      const f0 = Math.floor((E - 0.2) * 30), kuyruk = path.join(dir(id), 'out', 'kuyruk.mp4'), tam = path.join(dir(id), 'out', 'tam.mp4');
      gpu(id, 'render', kuyruk, '--from', String(f0));
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, '-i', kuyruk, '-filter_complex', `[0:v]trim=end_frame=${f0},setpts=PTS-STARTPTS[a];[a][1:v]concat=n=2:v=1[v]`, '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', tam]);
      fs.copyFileSync(tam, tmp);
    } else gpu(id, 'render', tmp);
    const out = path.join(root, 'clips', id + '.mp4');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, '-i', path.join(dir(id), 'out', 'audio.wav'), '-map', '0:v', '-map', '1:a', '-shortest', '-c:v', 'libx264', '-preset', 'slow', '-crf', '29', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-ar', '48000', '-movflags', '+faststart', out]);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', poster(clip).toFixed(2), '-i', out, '-frames:v', '1', '-q:v', '3', '-vf', 'scale=960:-1', path.join(root, 'clips', id + '.jpg')]);
    console.log('->', id, (fs.statSync(out).size / 1e6).toFixed(2) + ' MB');
  }
}
