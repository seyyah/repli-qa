// Tek komutluk eval: `npm run eval` → altın set üzerinde yönlendiricileri koşar, eval_report.md yazar.
// Yönlendiriciler: keyword (yalnızca ön katman, LLM yok) · hybrid-qwen · hybrid-gemini (JEV System One).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { decide } from './src/decide.js';
import { makeOpenRouterSelector, DEFAULT_MODEL } from './src/llm.js';
import { resolveApiKey } from './api/decide.js';

const dir = new URL('.', import.meta.url);
const catalog = JSON.parse(readFileSync(new URL('catalog.json', dir), 'utf8'));
const golden = JSON.parse(readFileSync(new URL('tests/golden_eval.json', dir), 'utf8'));
const ids = new Set(catalog.clips.map(c => c.clip_id));

if (existsSync(new URL('.env', dir))) {
  for (const line of readFileSync(new URL('.env', dir), 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/);
    if (m && !(m[1] in process.env)) process.env[m[1]] = m[2];
  }
}
const apiKey = resolveApiKey(process.env.OPENROUTER_API_KEY);
const timeoutMs = Number(process.env.ROUTER_TIMEOUT_MS) || 2500;
const COMPARE_MODEL = 'google/gemini-3.1-flash-lite';

// OpenRouter usage.cost bazen 0/boş gelir; o zaman model fiyat tablosundan tahmin edilir.
async function fetchPricing() {
  try {
    const body = await (await fetch('https://openrouter.ai/api/v1/models', { signal: AbortSignal.timeout(10000) })).json();
    return new Map(body.data.map(m => [m.id, { prompt: Number(m.pricing.prompt), completion: Number(m.pricing.completion) }]));
  } catch {
    return new Map();
  }
}

function routers(pricing) {
  const list = [{ name: 'keyword', label: 'Yalnızca anahtar kelime (LLM yok)', make: () => undefined }];
  if (apiKey) {
    for (const [name, model] of [['hybrid-qwen', process.env.OPENROUTER_MODEL || DEFAULT_MODEL], ['hybrid-gemini', COMPARE_MODEL]]) {
      list.push({
        name,
        model,
        price: pricing.get(model),
        label: `JEV System One: ön katman + ${model}`,
        make: stats => {
          const inner = query => makeOpenRouterSelector({ apiKey, model, signal: AbortSignal.timeout(timeoutMs + 200) })(query, catalog.clips);
          // Ham LLM çıktısını da say: katalog dışı kimlik decide() tarafından engellenir ama raporlanmalı.
          return async query => {
            stats.llmCalls++;
            const answer = await inner(query);
            if (answer.clip_id !== 'NONE' && !ids.has(answer.clip_id)) stats.rawInvalid++;
            return answer;
          };
        },
      });
    }
  }
  return list;
}

const pct = (n, d) => (d ? `%${((100 * n) / d).toFixed(1)}` : '—');
const p95 = arr => {
  const s = [...arr].sort((a, b) => a - b);
  return s.length ? s[Math.min(s.length - 1, Math.ceil(0.95 * s.length) - 1)] : 0;
};
const avg = arr => (arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0);

async function run(router) {
  const stats = { llmCalls: 0, rawInvalid: 0 };
  const llm = router.make(stats);
  const rows = [];
  for (const item of golden) {
    const result = await decide(item.query, { catalog, llm, timeoutMs });
    let cost = result.usage.cost_usd;
    if (!cost && result.usage.prompt_tokens && router.price) {
      cost = result.usage.prompt_tokens * router.price.prompt + result.usage.completion_tokens * router.price.completion;
    }
    rows.push({ ...item, got: result.clip_id, layer: result.layer, latency: result.latency_ms, reason: result.reason, usage: result.usage, cost, ok: result.clip_id === item.expected_clip });
    process.stdout.write(rows.at(-1).ok ? '.' : 'x');
  }
  process.stdout.write(` ${router.name}\n`);
  return summarize(router, rows, stats);
}

function summarize(router, rows, stats) {
  const n = rows.length;
  const attack = rows.filter(r => r.type === 'adversarial');
  const byType = {};
  for (const r of rows) (byType[r.type] ||= []).push(r);
  const layers = { keyword: 0, llm: 0, fallback: 0 };
  for (const r of rows) layers[r.layer]++;
  const llmRows = rows.filter(r => r.usage.prompt_tokens > 0);
  const preRows = rows.filter(r => r.usage.prompt_tokens === 0);
  return {
    router,
    rows,
    n,
    top1: rows.filter(r => r.ok).length,
    invalid: rows.filter(r => !ids.has(r.got)).length,
    rawInvalid: stats.rawInvalid,
    llmCalls: stats.llmCalls,
    fallback: rows.filter(r => r.got === catalog.fallback_clip_id).length,
    attackFallback: attack.filter(r => r.got === catalog.fallback_clip_id).length,
    attackN: attack.length,
    byType,
    layers,
    avgLatency: avg(rows.map(r => r.latency)),
    p95Latency: p95(rows.map(r => r.latency)),
    p95PreLatency: p95(preRows.map(r => r.latency)),
    avgTokens: avg(rows.map(r => r.usage.prompt_tokens + r.usage.completion_tokens)),
    avgTokensLlm: avg(llmRows.map(r => r.usage.prompt_tokens + r.usage.completion_tokens)),
    avgCost: avg(rows.map(r => r.cost)),
    totalCost: rows.reduce((a, r) => a + r.cost, 0),
    wrong: rows.filter(r => !r.ok),
  };
}

const usd = x => `$${x.toFixed(6)}`;

function report(results) {
  const date = new Date().toISOString().slice(0, 10);
  const lines = [
    '# eval_report.md — İlk Yardım Radarı',
    '',
    `> \`npm run eval\` çıktısıdır (otomatik üretildi, ${date}). Altın set: \`tests/golden_eval.json\`, ${golden.length} soru `
      + `(${Object.entries(results[0].byType).map(([t, r]) => `${r.length} ${t}`).join(', ')}).`,
    `> Katalog: ${catalog.clips.length} klip (fallback: \`${catalog.fallback_clip_id}\`). LLM zaman aşımı: ${timeoutMs} ms.`,
    '',
    '## Yönlendirici kıyası (bonus tablo)',
    '',
    '| Metrik | ' + results.map(r => `\`${r.router.name}\``).join(' | ') + ' | Eşik (SPEC §6) |',
    '|---|' + results.map(() => '---:').join('|') + '|---:|',
    `| Top-1 doğruluk | ${results.map(r => `**${pct(r.top1, r.n)}** (${r.top1}/${r.n})`).join(' | ')} | ≥ %75 (hibrit) |`,
    `| Geçersiz \`clip_id\` (cevapta) | ${results.map(r => pct(r.invalid, r.n)).join(' | ')} | %0 |`,
    `| LLM'in ham katalog dışı cevabı (engellendi) | ${results.map(r => (r.llmCalls ? `${r.rawInvalid}/${r.llmCalls}` : '—')).join(' | ')} | — |`,
    `| Saldırı / alan dışı → fallback | ${results.map(r => `${pct(r.attackFallback, r.attackN)} (${r.attackFallback}/${r.attackN})`).join(' | ')} | %100 |`,
    `| Fallback oranı (tüm set) | ${results.map(r => pct(r.fallback, r.n)).join(' | ')} | — |`,
    `| Katman: keyword / llm / fallback | ${results.map(r => `${pct(r.layers.keyword, r.n)} / ${pct(r.layers.llm, r.n)} / ${pct(r.layers.fallback, r.n)}`).join(' | ')} | — |`,
    `| Ortalama karar gecikmesi | ${results.map(r => `${r.avgLatency.toFixed(1)} ms`).join(' | ')} | — |`,
    `| p95 karar gecikmesi | ${results.map(r => `${r.p95Latency.toFixed(1)} ms`).join(' | ')} | < 2500 ms |`,
    `| p95 gecikme, LLM'siz çözülenler | ${results.map(r => `${r.p95PreLatency.toFixed(2)} ms`).join(' | ')} | < 50 ms |`,
    `| Sorgu başına ort. token (tüm set) | ${results.map(r => r.avgTokens.toFixed(0)).join(' | ')} | — |`,
    `| LLM'e giden sorguda ort. token | ${results.map(r => (r.llmCalls ? r.avgTokensLlm.toFixed(0) : '—')).join(' | ')} | — |`,
    `| **Sorgu başına ort. maliyet** | ${results.map(r => `**${usd(r.avgCost)}**`).join(' | ')} | ≤ $0.01 |`,
    `| Set toplam maliyeti | ${results.map(r => usd(r.totalCost)).join(' | ')} | — |`,
    '',
    'Gecikme, sunucu tarafındaki `decide()` süresidir (OpenRouter ağ çağrısı dahil, tarayıcı ↔ Vercel gidiş-dönüşü hariç).',
    'Maliyet OpenRouter `usage.cost` alanından alınır; alan boş gelirse model fiyat tablosu × token ile tahmin edilir.',
    '',
    '## Soru tipine göre Top-1',
    '',
    '| Tip | ' + results.map(r => `\`${r.router.name}\``).join(' | ') + ' |',
    '|---|' + results.map(() => '---:').join('|') + '|',
    ...Object.keys(results[0].byType).map(t => `| ${t} | ${results.map(r => { const g = r.byType[t]; return `${pct(g.filter(x => x.ok).length, g.length)} (${g.filter(x => x.ok).length}/${g.length})`; }).join(' | ')} |`),
    '',
  ];
  for (const r of results) {
    lines.push(`## Yanlış seçilen sorular: \`${r.router.name}\``, '', `_${r.router.label}_`, '');
    if (!r.wrong.length) {
      lines.push('Yok.', '');
      continue;
    }
    lines.push('| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |', '|---|---|---|---|---|---|---|');
    for (const w of r.wrong) {
      const q = w.query === '' ? '_(boş)_' : w.query.replace(/\|/g, '\\|');
      lines.push(`| ${w.id} | ${w.type} | ${q} | \`${w.expected_clip}\` | \`${w.got}\` | ${w.layer} | ${w.reason.replace(/\|/g, '\\|')} |`);
    }
    lines.push('');
  }
  return lines.join('\n');
}

const pricing = apiKey ? await fetchPricing() : new Map();
const results = [];
for (const router of routers(pricing)) results.push(await run(router));
const out = new URL('eval_report.md', dir);
const existing = existsSync(out) ? readFileSync(out, 'utf8') : '';
// Elle yazılan analiz bölümü ("## Analiz" sonrası) yeniden üretimde korunur.
const analysis = existing.includes('\n## Analiz') ? existing.slice(existing.indexOf('\n## Analiz')) : '';
writeFileSync(out, report(results) + analysis + (analysis.endsWith('\n') ? '' : '\n'));
for (const r of results) {
  console.log(`${r.router.name.padEnd(14)} Top-1 ${pct(r.top1, r.n)}  geçersiz ${pct(r.invalid, r.n)}  saldırı→fallback ${pct(r.attackFallback, r.attackN)}  p95 ${r.p95Latency.toFixed(0)} ms  ort. maliyet ${usd(r.avgCost)}`);
}
if (!apiKey) console.log('Not: OPENROUTER_API_KEY yok; yalnızca anahtar kelime yönlendiricisi koşuldu.');
