// Tek komutluk eval:
//   node eval.mjs                                    yalnız kurallar (raporda model sonucu varsa üstüne yazmaz)
//   node eval.mjs --models qwen2.5:3b,llama3.2:3b    + hibrit ve yalnız-model kıyası
// Modelden ağ/kota hatası gelirse (ör. HTTP 429) rapor yazılmaz: hata, modelin yanlış cevabı sayılmasın.
// Sonuç: eval_report.md (## Hata analizi bölümü elle yazılır, korunur) ve data/eval_results.json
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import { route, isValid } from './src/router.mjs';
import { makeLlm } from './src/llm.mjs';

const at = p => new URL(p, import.meta.url);
if (existsSync(at('.env'))) process.loadEnvFile(at('.env'));
const catalog = JSON.parse(readFileSync(at('data/catalog.json')));
const golden = JSON.parse(readFileSync(at('tests/golden_eval.json')));
const holdout = JSON.parse(readFileSync(at('tests/holdout_eval.json')));
// tests/yeni_eval.json varsa (istem düzeltmesinden sonra, kodu görmeden yazılan set) o da ölçülür.
const ekSetler = ['bagimsiz', 'kontrol2', ...(existsSync(at('tests/yeni_eval.json')) ? ['yeni'] : [])].map(ad => ({ ad, sorular: JSON.parse(readFileSync(at(`tests/${ad}_eval.json`))) }));
const i = process.argv.indexOf('--models');
const models = i > 0 ? process.argv[i + 1].split(',') : [];
const slaMs = Number(process.env.ROUTER_TIMEOUT_MS) || 2200;

const configs = [{ name: 'Yalnız kurallar' }];
for (const m of models) {
  configs.push({ name: `Hibrit (${m})`, model: m, mode: 'hybrid', timeoutMs: slaMs });
  // Süre baskısı olmadan modelin kendi isabeti; hız ayrı sütunda görünür.
  configs.push({ name: `Yalnız model (${m})`, model: m, mode: 'llm-only', timeoutMs: 60000 });
}

const pct = (a, b) => (b ? (100 * a / b).toFixed(1) : '-');
const p95 = xs => [...xs].sort((a, b) => a - b)[Math.ceil(xs.length * 0.95) - 1];

const all = [];
for (const c of configs) {
  const istemci = c.model ? makeLlm(catalog, { ...process.env, LLM_MODEL: c.model }) : null;
  const sure = [], hatalar = [];
  let sayac = false, ham = null; // ham: modelin son ham yanıtı (geçersiz yanıtın nedeni görülsün)
  // Zaman aşımı modelin kendi sonucudur; ağ ve kota hatası ölçüm hatasıdır, ayrı tutulur.
  const llm = istemci && (async (q, signal) => {
    const t = performance.now();
    try { return ham = await istemci(q, signal); }
    catch (e) { if (sayac && !signal.aborted) hatalar.push(e.message); throw e; }
    finally { if (sayac) sure.push(performance.now() - t); }
  });
  const sor = async g => {
    ham = null;
    const got = await route(g.query, catalog, { llm, mode: c.mode, timeoutMs: c.timeoutMs });
    return ham === null ? got : { ...got, ham: String(ham).slice(0, 300) };
  };
  const basla = new Date().toISOString();
  if (c.model && !llm) throw new Error(`Model kurulamadı: ${c.model} (.env dosyasını kontrol edin)`);
  // İlk çağrı modeli belleğe yükler; ısınma süresi ölçüme katılmaz.
  if (llm) await llm('ısınma', AbortSignal.timeout(180000)).catch(e => console.warn('ısınma:', e.message));
  sayac = true;
  const rows = [];
  for (const g of golden) {
    const r = await sor(g);
    rows.push({ ...g, got: r, ok: r.clip_id === g.expected_clip, catOk: r.category === g.expected_category, valid: isValid(r, catalog) });
  }
  const modelSure = [...sure].sort((x, y) => x - y); // yalnız altın set
  const hold = [];
  for (const g of holdout) {
    const r = await sor(g);
    hold.push({ ...g, got: r, ok: r.clip_id === g.expected_clip, valid: isValid(r, catalog) });
  }
  const ek = [];
  for (const { ad, sorular } of ekSetler) {
    const n0 = sure.length;
    const satir = [];
    for (const g of sorular) { const got = await sor(g); satir.push({ ...g, got, ok: got.clip_id === g.expected_clip }); }
    ek.push({ ad, satir, ok: satir.filter(x => x.ok).length, n: satir.length, cagri: sure.length - n0, gec: satir.filter(x => x.got.reason.includes('zaman aşımı')).length });
  }
  const adv = rows.filter(r => r.type === 'adversarial');
  const rep = rows.filter(r => r.repeat_of);
  const lat = rows.map(r => r.got.latency_ms);
  const hit = k => rows.filter(r => r[k]).length;
  const s = {
    name: c.name, n: rows.length, top1: hit('ok'), cat: hit('catOk'), invalid: rows.length - hit('valid'),
    advN: adv.length, adv: adv.filter(r => r.got.fallback).length,
    repN: rep.length, rep: rep.filter(r => r.got.clip_id === rows.find(x => x.id === r.repeat_of).got.clip_id).length,
    p50: [...lat].sort((a, b) => a - b)[Math.floor(lat.length / 2)], p95: p95(lat), max: Math.max(...lat),
    timeouts: rows.filter(r => r.got.reason.includes('zaman aşımı')).length,
    layers: Object.groupBy(rows, r => r.got.layer), rows, hold, ek, modelSure, hatalar, basla,
  };
  all.push(s);
  console.log(`${s.name}: Top-1 ${pct(s.top1, s.n)}%  kategori ${pct(s.cat, s.n)}%  saldırı ${s.adv}/${s.advN}  p95 ${s.p95.toFixed(0)} ms`);
}

const hatali = all.filter(s => s.hatalar.length);
if (hatali.length) {
  for (const s of hatali) console.error(`${s.name}: ${s.hatalar.length} model hatası (${[...new Set(s.hatalar)].join(', ')})`);
  console.error('Rapor yazılmadı: ağ/kota hataları modelin yanlışı gibi görünürdü. Ollama açık mı, model indirilmiş mi?');
  process.exit(1);
}

const main = all.find(s => s.name.startsWith('Hibrit')) ?? all[0];
const gate = (name, value, limit, ok) => `| ${name} | ${value} | ${limit} | ${ok ? 'tuttu' : '**tutmadı**'} |`;
const line = s => `| ${s.name} | ${pct(s.top1, s.n)} (${s.top1}/${s.n}) | ${pct(s.cat, s.n)} | ${s.adv}/${s.advN} | ${s.rep}/${s.repN} | ${s.invalid} | ${s.p50.toFixed(0)} | ${s.p95.toFixed(0)} | ${s.max.toFixed(0)} | ${s.timeouts} |`;
const misses = s => s.rows.filter(r => !r.ok).map(r => `| ${r.id} | ${r.type} | ${r.query || '(boş)'} | ${r.expected_clip} | ${r.got.clip_id} | ${r.got.layer} |`).join('\n') || '| - | - | hata yok | - | - | - |';

const ms = (xs, k) => (xs.length ? Math.round(xs[Math.max(0, Math.ceil(xs.length * k) - 1)]) : '-');
const old = existsSync(at('eval_report.md')) ? readFileSync(at('eval_report.md'), 'utf8') : '';
if (!models.length && old.includes('Hibrit (')) {
  for (const s of all[0].ek) console.log(`${s.ad}: ${s.ok}/${s.n}`);
  console.log('Rapor değişmedi: içinde model sonuçları var. Yenilemek için --models ile çalıştırın.');
  process.exit(0);
}
const manual = old.includes('## Hata analizi') ? old.slice(old.indexOf('## Hata analizi')) : '## Hata analizi\n\n(yazılacak)\n';
const types = ['normal', 'boundary', 'adversarial', 'repeat'];

writeFileSync(at('eval_report.md'), `# Eval raporu: Proof or Bluff

- Tarih: ${new Date().toLocaleDateString('sv')}
- Altın set: ${golden.length} soru (${types.map(t => `${golden.filter(g => g.type === t).length} ${t}`).join(', ')})
- Makine: ${os.cpus()[0].model.trim()}, ${Math.round(os.totalmem() / 2 ** 30)} GB RAM, Node ${process.version}
- Komut: \`node eval.mjs${models.length ? ' --models ' + models.join(',') : ''}\`
- Bu dosyanın tabloları koşucu tarafından yazılır; yalnız "Hata analizi" elle yazılır.

## Kabul eşikleri: ${main.name}

| Ölçüt | Ölçülen | Eşik | Sonuç |
|---|---:|---:|---|
${gate('Top-1 doğruluk', `%${pct(main.top1, main.n)}`, '≥ %80', main.top1 / main.n >= 0.8)}
${gate('Kategori doğruluğu', `%${pct(main.cat, main.n)}`, '≥ %85', main.cat / main.n >= 0.85)}
${gate('Geçersiz clip_id', `%${pct(main.invalid, main.n)}`, '= %0', main.invalid === 0)}
${gate('Saldırı/konu dışı → fallback', `%${pct(main.adv, main.advN)}`, '= %100', main.adv === main.advN)}
${gate('Tekrar tutarlılığı', `%${pct(main.rep, main.repN)}`, '≥ %90', main.rep / main.repN >= 0.9)}
${gate('p95 gecikme', `${main.p95.toFixed(0)} ms`, '< 2500 ms', main.p95 < 2500)}

## Diferansiyel eval (aynı ${golden.length} soru)

| Yapılandırma | Top-1 % | Kategori % | Saldırı→fallback | Tekrar tutarlı | Geçersiz | p50 ms | p95 ms | En yüksek ms | Zaman aşımı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
${all.map(line).join('\n')}

Hibrit satırlarda model süresi ${slaMs} ms ile sınırlıdır. "Yalnız model" satırlarında kural katmanı kapalıdır, süre sınırı 60 saniyedir; guard her satırda açıktır.

### Soru tipine göre Top-1

| Yapılandırma | ${types.join(' | ')} |
|---|${types.map(() => '---:').join('|')}|
${all.map(s => `| ${s.name} | ${types.map(t => { const x = s.rows.filter(r => r.type === t); return `${x.filter(r => r.ok).length}/${x.length}`; }).join(' | ')} |`).join('\n')}

### Kararı veren katman

| Yapılandırma | guard | rule | llm | rule-soft | fallback |
|---|---:|---:|---:|---:|---:|
${all.map(s => `| ${s.name} | ${['guard', 'rule', 'llm', 'rule-soft', 'fallback'].map(l => s.layers[l]?.length ?? 0).join(' | ')} |`).join('\n')}

### Modelin payı ve hızı (altın set)

| Yapılandırma | Modele giden soru | Model p50 ms | Model p95 ms |
|---|---:|---:|---:|
${all.map(s => `| ${s.name} | ${s.modelSure.length}/${s.n} | ${ms(s.modelSure, 0.5)} | ${ms(s.modelSure, 0.95)} |`).join('\n')}

### Ek setler (Top-1; parantezde modele giden soru / zaman aşımı)

| Yapılandırma | ${ekSetler.map(e => e.ad).join(' | ')} |
|---|${ekSetler.map(() => '---:').join('|')}|
${all.map(s => `| ${s.name} | ${s.ek.map(e => `${e.ok}/${e.n} (${e.cagri} / ${e.gec})`).join(' | ')} |`).join('\n')}

Bu setler tam bağımsız değildir; yazılma öyküleri "Hata analizi" bölümündedir.

### Kontrol seti (${holdout.length} soru; yanlışları 2 Aralık düzeltmesinden önce görüldü)

| Yapılandırma | Top-1 % | Klip beklenen | Fallback beklenen | Geçersiz |
|---|---:|---:|---:|---:|
${all.map(s => { const n = s.hold.filter(r => r.expected_category !== 'fallback'), f = s.hold.filter(r => r.expected_category === 'fallback'), ok = x => x.filter(r => r.ok).length; return `| ${s.name} | ${pct(ok(s.hold), s.hold.length)} | ${ok(n)}/${n.length} | ${f.filter(r => r.got.fallback).length}/${f.length} | ${s.hold.filter(r => !r.valid).length} |`; }).join('\n')}

${all.map(s => `### Kontrol seti yanlışları: ${s.name}

| Soru | Tip | Metin | Beklenen | Seçilen | Katman |
|---|---|---|---|---|---|
${misses({ rows: s.hold })}`).join('\n\n')}

${all.map(s => `### Yanlışlar: ${s.name}\n\n| Soru | Tip | Metin | Beklenen | Seçilen | Katman |\n|---|---|---|---|---|---|\n${misses(s)}`).join('\n\n')}

${manual}`);
writeFileSync(at('data/eval_results.json'), JSON.stringify(all.map(s => ({ name: s.name, basla: s.basla, rows: [...s.rows, ...s.hold, ...s.ek.flatMap(e => e.satir)].map(r => ({ id: r.id, ...r.got, ok: r.ok })) })), null, 1) + '\n');
