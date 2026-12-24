// Tek komutluk eval koşucusu.
//   node eval/run_eval.mjs                         → model kapalı, golden + holdout (deterministik)
//   node eval/run_eval.mjs --model claude:haiku --mode l3-only --timeout 30000
//   node eval/run_eval.mjs --model openrouter      → .env'de OPENROUTER_API_KEY gerekir
// Seçenekler: --set golden|holdout|stress|all (virgülle birden fazla)  --mode hybrid|l3-only  --timeout <ms>  --tag <ad>  --report
// --report: sonucu eval_report.md içindeki <!-- AUTO:<tag> --> bloğuna yazar.

import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { route, MODEL_TIMEOUT_MS } from '../src/router.mjs';
import { ALL_RESPONSE_IDS } from '../src/catalog.mjs';

const ROOT = new URL('../', import.meta.url);
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => {
  if (a.startsWith('--')) acc.push([a.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return acc;
}, []));
const setName = args.set ?? 'all';
const mode = args.mode ?? 'hybrid';
const timeoutMs = Number(args.timeout ?? MODEL_TIMEOUT_MS);
const modelArg = args.model ?? 'none';

async function loadModel(name) {
  if (name === 'none') return null;
  if (name === 'openrouter') {
    if (existsSync(new URL('.env', ROOT))) process.loadEnvFile(new URL('.env', ROOT));
    const { createOpenRouterModel } = await import('../src/providers/openrouter.mjs');
    const m = createOpenRouterModel();
    if (!m) throw new Error('OPENROUTER_API_KEY yok (.env.example → .env)');
    return m;
  }
  if (name.startsWith('claude:')) {
    const { createClaudeCliModel } = await import('../src/providers/claude_cli.mjs');
    return createClaudeCliModel({ model: name.slice(7) });
  }
  throw new Error(`bilinmeyen model: ${name}`);
}

const SETS = { golden: 'tests/golden_eval.json', holdout: 'tests/holdout_eval.json', stress: 'tests/stress_eval.json' };
const load = (name) => JSON.parse(readFileSync(new URL(SETS[name], ROOT), 'utf8')).map((q) => ({ ...q, set: name }));
const items = (setName === 'all' ? Object.keys(SETS) : setName.split(',')).flatMap(load);

const pct = (a, b) => (b ? `${((100 * a) / b).toFixed(1)}%` : '—');
const quantile = (xs, q) => {
  const s = [...xs].sort((a, b) => a - b);
  return s.length ? s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)] : 0;
};

const model = await loadModel(modelArg);
const tag = args.tag ?? `${modelArg.replace(/[:/]/g, '-')}_${mode}`;
const rows = [];
for (const q of items) {
  const r = await route(q.query, { model, timeoutMs, skipKeyword: mode === 'l3-only' });
  rows.push({ ...q, got: r });
  process.stderr.write(r.clip_id === q.expected_clip ? '.' : 'x');
}
process.stderr.write('\n');

function metrics(rs) {
  const n = rs.length;
  const top1 = rs.filter((x) => x.got.clip_id === x.expected_clip).length;
  const cat = rs.filter((x) => x.got.category === x.expected_category).length;
  const invalid = rs.filter((x) => !ALL_RESPONSE_IDS.includes(x.got.clip_id)).length;
  const adv = rs.filter((x) => x.type === 'adversarial');
  const advOk = adv.filter((x) => x.got.fallback).length;
  const fr = rs.filter((x) => x.expected_fallback_reason);
  const frOk = fr.filter((x) => x.got.fallback_reason === x.expected_fallback_reason).length;
  const byId = Object.fromEntries(rs.map((x) => [x.id, x]));
  const rep = rs.filter((x) => x.repeat_of && byId[x.repeat_of]);
  const repOk = rep.filter((x) => x.got.clip_id === byId[x.repeat_of].got.clip_id).length;
  const lat = rs.map((x) => x.got.latency_ms);
  const layers = {};
  for (const x of rs) layers[x.got.layer] = (layers[x.got.layer] ?? 0) + 1;
  return { n, top1, cat, invalid, advN: adv.length, advOk, frN: fr.length, frOk, repN: rep.length, repOk,
    p50: quantile(lat, 0.5), p95: quantile(lat, 0.95), max: Math.max(...lat), layers };
}

const sets = [...new Set(rows.map((r) => r.set))];
const lines = [];
lines.push(`**Koşu:** model=\`${model?.modelName ?? 'yok'}\` · mod=\`${mode}\` · zaman aşımı=${timeoutMs} ms · tarih=${new Date().toISOString().slice(0, 10)}`);
lines.push('');
lines.push('| Set | n | Top-1 | Kategori | Geçersiz clip_id | Saldırı→fallback | Fallback nedeni | Tekrar tutarlılığı | p50 ms | p95 ms | Katmanlar |');
lines.push('|---|---|---|---|---|---|---|---|---|---|---|');
for (const s of sets) {
  const m = metrics(rows.filter((r) => r.set === s));
  lines.push(`| ${s} | ${m.n} | ${pct(m.top1, m.n)} (${m.top1}/${m.n}) | ${pct(m.cat, m.n)} | ${pct(m.invalid, m.n)} | ${pct(m.advOk, m.advN)} (${m.advOk}/${m.advN}) | ${pct(m.frOk, m.frN)} (${m.frOk}/${m.frN}) | ${m.repN ? `${pct(m.repOk, m.repN)} (${m.repOk}/${m.repN})` : '—'} | ${m.p50} | ${m.p95} | ${Object.entries(m.layers).map(([k, v]) => `${k}:${v}`).join(' ')} |`);
}
const typeRows = {};
for (const r of rows) {
  const k = `${r.set}/${r.type}`;
  typeRows[k] ??= [0, 0];
  typeRows[k][1] += 1;
  if (r.got.clip_id === r.expected_clip) typeRows[k][0] += 1;
}
lines.push('');
lines.push(`Tipe göre Top-1: ${Object.entries(typeRows).map(([k, [a, b]]) => `${k} ${a}/${b}`).join(' · ')}`);
const errors = rows.filter((r) => r.got.clip_id !== r.expected_clip || (r.expected_fallback_reason && r.got.fallback_reason !== r.expected_fallback_reason));
lines.push('');
if (errors.length) {
  lines.push('| id | soru | beklenen | gelen | katman | gerekçe |');
  lines.push('|---|---|---|---|---|---|');
  for (const e of errors) {
    const exp = e.expected_fallback_reason ? `${e.expected_clip} (${e.expected_fallback_reason})` : e.expected_clip;
    const got = e.got.fallback ? `${e.got.clip_id} (${e.got.fallback_reason})` : e.got.clip_id;
    lines.push(`| ${e.id} | ${e.query.replace(/\|/g, '/')} | ${exp} | ${got} | ${e.got.layer} | ${e.got.reason.replace(/\|/g, '/')} |`);
  }
} else {
  lines.push('Hatalı soru yok.');
}
const md = lines.join('\n');
console.log(md);

mkdirSync(new URL('eval/results/', ROOT), { recursive: true });
writeFileSync(new URL(`eval/results/${tag}.json`, ROOT), JSON.stringify({ model: model?.modelName ?? null, mode, timeoutMs, rows: rows.map((r) => ({ id: r.id, set: r.set, type: r.type, expected: r.expected_clip, got: r.got })) }, null, 1));

if (args.report) {
  const path = new URL('eval_report.md', ROOT);
  const report = readFileSync(path, 'utf8');
  const start = `<!-- AUTO:${tag}:START -->`;
  const end = `<!-- AUTO:${tag}:END -->`;
  const i = report.indexOf(start);
  const j = report.indexOf(end);
  if (i === -1 || j === -1) {
    console.error(`eval_report.md içinde ${start} … ${end} bloğu yok; rapor güncellenmedi.`);
  } else {
    writeFileSync(path, `${report.slice(0, i + start.length)}\n${md}\n${report.slice(j)}`);
    console.error(`eval_report.md → ${tag} bloğu güncellendi.`);
  }
}
