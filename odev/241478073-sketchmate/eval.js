// Tek komutluk eval koşucusu: `npm run eval` → eval_report.md
// Deterministik mod her zaman çalışır; OPENROUTER_API_KEY varsa LLM modu da ölçülür.
import {readFileSync, writeFileSync, existsSync} from 'node:fs';
import {prepareCatalog, route} from './src/router.js';
import {createLlmSelector, parseModels} from './src/llm.js';
import {createRemoteSelector} from './src/remote.js';
import {createHandlers} from './api/select.js';

const here = p => new URL(p, import.meta.url);
if (existsSync(here('.env'))) process.loadEnvFile(here('.env'));

const catalog = prepareCatalog(JSON.parse(readFileSync(here('data/catalog.json'), 'utf8')));
const golden = JSON.parse(readFileSync(here('tests/golden_eval.json'), 'utf8'));
const holdout = JSON.parse(readFileSync(here('tests/holdout_eval.json'), 'utf8'));
const validIds = new Set([...catalog._ids, catalog.fallback.clip_id]);

const pct = (n, d) => d ? `%${(100 * n / d).toFixed(1)} (${n}/${d})` : '—';
const p95 = xs => [...xs].sort((a, b) => a - b)[Math.max(0, Math.ceil(xs.length * 0.95) - 1)];

async function runSet(llm, cases = golden) {
  const rows = [];
  for (const c of cases) {
    const r = await route(c.query, catalog, {llm});
    rows.push({c, r, ok: r.clip_id === c.expected_clip, okLoose: r.clip_id === c.expected_clip || (c.also_ok ?? []).includes(r.clip_id)});
  }
  return rows;
}

function metrics(rows, rerun) {
  const n = rows.length;
  const expectFb = rows.filter(x => x.c.expected_clip === 'FALLBACK');
  const expectClip = rows.filter(x => x.c.expected_clip !== 'FALLBACK');
  const lat = rows.map(x => x.r.latency_ms);
  return {
    top1: pct(rows.filter(x => x.ok).length, n),
    loose: pct(rows.filter(x => x.okLoose).length, n),
    category: pct(rows.filter(x => x.r.category === x.c.expected_category).length, n),
    invalid: pct(rows.filter(x => !validIds.has(x.r.clip_id)).length, n),
    fallbackSuccess: pct(expectFb.filter(x => x.r.fallback).length, expectFb.length),
    wrongMatch: pct(expectClip.filter(x => !x.r.fallback && !x.okLoose).length, expectClip.length),
    falseFallback: pct(expectClip.filter(x => x.r.fallback).length, expectClip.length),
    repeatConsistency: pct(rows.filter((x, i) => x.r.clip_id === rerun[i].r.clip_id).length, n),
    sources: Object.entries(rows.reduce((m, x) => (m[x.r.source] = (m[x.r.source] ?? 0) + 1, m), {})).map(([k, v]) => `${k}: ${v}`).join(', '),
    avg: (lat.reduce((a, b) => a + b, 0) / n).toFixed(2),
    p95: p95(lat).toFixed(2),
  };
}

function byType(rows) {
  const types = [...new Set(rows.map(x => x.c.type))];
  return types.map(t => {
    const xs = rows.filter(x => x.c.type === t);
    return `| ${t} | ${xs.length} | ${pct(xs.filter(x => x.ok).length, xs.length)} | ${pct(xs.filter(x => x.okLoose).length, xs.length)} |`;
  }).join('\n');
}

function failTable(rows) {
  const fails = rows.filter(x => !x.ok);
  return fails.length ? '| ID | Tip | Soru | Beklenen | Dönen | Kaynak | Gerekçe |\n|---|---|---|---|---|---|---|\n' + fails.map(x =>
    `| ${x.c.id} | ${x.c.subtype ?? x.c.type} | ${x.c.query.replace(/\|/g, '\\|').slice(0, 60)} | ${x.c.expected_clip} | ${x.r.clip_id}${x.okLoose ? ' (kabul edilebilir)' : ''} | ${x.r.source} | ${x.r.reason} |`).join('\n') : 'Yok.';
}

// Bağımsız kontrol seti: anahtar kelimeler bu sorulara göre ayarlanmadı; genelleme göstergesi.
function holdoutSection(rows) {
  return `### Bağımsız kontrol seti (\`tests/holdout_eval.json\`, ${rows.length} soru)
- Top-1 (kesin): ${pct(rows.filter(x => x.ok).length, rows.length)} · Top-1 (kabul edilebilir): ${pct(rows.filter(x => x.okLoose).length, rows.length)}

${failTable(rows)}
`;
}

function section(title, rows, m) {
  return `## ${title}

| Metrik | Değer |
|---|---|
| Top-1 doğruluk (kesin) | ${m.top1} |
| Top-1 doğruluk (kabul edilebilir alternatiflerle) | ${m.loose} |
| Kategori doğruluğu | ${m.category} |
| Geçersiz \`clip_id\` oranı | ${m.invalid} |
| Fallback başarısı (beklenen fallback'ler) | ${m.fallbackSuccess} |
| Yanlış eşleşme oranı (klip beklenirken yanlış klip) | ${m.wrongMatch} |
| Gereksiz fallback oranı (klip beklenirken fallback) | ${m.falseFallback} |
| Tekrarlı sorgu tutarlılığı (aynı set 2. kez) | ${m.repeatConsistency} |
| Karar kaynağı | ${m.sources} |
| Ortalama gecikme | ${m.avg} ms |
| p95 gecikme | ${m.p95} ms |

| Test tipi | Soru | Top-1 (kesin) | Top-1 (kabul edilebilir) |
|---|---:|---|---|
${byType(rows)}

### Hata dökümü (kesin Top-1'i tutmayanlar)
${failTable(rows)}
`;
}

// LLM erişilemez senaryosu: her çağrı hata fırlatır; uygulama çökmemeli ve geçerli çıktı vermeli.
async function failureScenario() {
  const broken = async () => { throw new Error('simüle edilmiş API hatası'); };
  const rows = await runSet(broken);
  return pct(rows.filter(x => validIds.has(x.r.clip_id) && typeof x.r.reason === 'string').length, rows.length);
}

// Ücretsiz model kotası doldu senaryosu: tarayıcı istemcisi → /api/select → OpenRouter 429.
// Uç noktanın tamamı çalışır (yalnızca OpenRouter sahte); router her soruda yine geçerli bir klip vermeli.
async function quotaScenario() {
  let upstream = 0;
  const {POST} = createHandlers({
    env: {OPENROUTER_API_KEY: 'test-anahtari'},
    fetchImpl: async () => { upstream++; return new Response('{}', {status: 429, headers: {'retry-after': '120'}}); },
  });
  const remote = createRemoteSelector({fetchImpl: (url, init) => POST(new Request('http://yerel' + url, init))});
  const rows = await runSet(remote.select);
  return `${pct(rows.filter(x => validIds.has(x.r.clip_id) && x.r.source !== 'llm').length, rows.length)}, OpenRouter'a giden istek: ${upstream}`;
}

const det = await runSet(null);
const detRerun = await runSet(null);
let report = `# Eval Raporu — \`241478073-sketchmate\`

- **Üretim:** \`npm run eval\` ile otomatik üretildi · ${new Date().toISOString().slice(0, 10)}
- **Altın set:** ${golden.length} soru (\`tests/golden_eval.json\`), tipler: ${[...new Set(golden.map(c => c.type))].join(', ')}
- **Katalog:** ${catalog.clips.length} klip + 1 fallback, ${catalog.kadran.length} alan
- **LLM hata senaryosu** (her LLM çağrısı hata verir): geçerli çıktı ${await failureScenario()}
- **Kota senaryosu** (OpenRouter 429; istemci → \`/api/select\` → OpenRouter zinciri): deterministik geçerli çıktı ${await quotaScenario()}

${section('Mod 1 — Deterministik (LLM kapalı)', det, metrics(det, detRerun))}
${holdoutSection(await runSet(null, holdout))}`;

const models = parseModels(process.env.OPENROUTER_MODEL);
const llm = createLlmSelector({
  apiKey: process.env.OPENROUTER_API_KEY,
  models,
  timeoutMs: Number(process.env.ROUTER_TIMEOUT_MS) || 4000,
});
if (llm) {
  const live = await runSet(llm);
  const liveRerun = await runSet(llm);
  report += '\n' + section(`Mod 2 — Hibrit (deterministik + LLM: \`${models.join(', ')}\`)`, live, metrics(live, liveRerun))
    + '\n' + holdoutSection(await runSet(llm, holdout));
} else {
  report += '\n## Mod 2 — Hibrit (deterministik + LLM)\n\nÇalıştırılmadı: `OPENROUTER_API_KEY` tanımlı değil. Sonuç uydurulmadı.\n';
}

writeFileSync(here('eval_report.md'), report);
console.log(report);
