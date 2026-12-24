// Tek komutluk eval koşucusu: `npm run eval`
// 1) Yalnız anahtar kelime (LLM yok)  2) Anahtar kelime + Gemini (gerçek API çağrısı)
// GEMINI_API_KEY ve EVAL_URL yoksa yalnız 1. mod çalışır ve raporda 2. modun ÖLÇÜLMEDİĞİ yazılır.
// Sonuç: eval_report.md (insan için) + eval_results.json (ham satırlar).
// Ücretsiz katman için LLM çağrıları arasında EVAL_DELAY_MS kadar beklenir (varsayılan 7000 ms).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { decide, DEFAULT_TIMEOUT_MS } from '../src/engine/decide.js';
import { createGeminiSelector, DEFAULT_MODEL } from '../src/engine/gemini.js';
import { summarize, PRICE_PER_M } from '../src/eval/metrics.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const readJson = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));

// .env'i okur ama içeriğini asla yazdırmaz; yalnızca bu önekler alınır.
function loadEnv() {
  const file = path.join(ROOT, '.env');
  if (!fs.existsSync(file)) return;
  for (const line of fs.readFileSync(file, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*((?:GEMINI|ROUTER|EVAL)_[A-Z_]+)\s*=\s*(.*?)\s*$/);
    if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function run(mode, cases, catalog, opts) {
  const rows = [];
  for (const [i, c] of cases.entries()) {
    const usage = { input: 0, output: 0, thought: 0, llm_calls: 0 };
    let llm;
    if (mode === 'keyword') {
      llm = async () => { usage.llm_calls++; throw new Error('LLM kapalı (yalnız anahtar kelime modu)'); };
    } else {
      const select = createGeminiSelector({
        apiKey: opts.apiKey, model: opts.model,
        onUsage: (u) => { usage.input += u.input; usage.output += u.output; usage.thought += u.thought; },
      });
      llm = (q, cat) => { usage.llm_calls++; return select(q, cat); };
    }
    let r;
    let rtt_ms = null;
    if (mode !== 'keyword' && opts.url) {
      // Canlı site: POST <url>/api/decide. Token sayıları X-LLM-Usage başlığından gelir.
      const t0 = performance.now();
      const res = await fetch(new URL('/api/decide', opts.url), {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q: c.query }),
      });
      rtt_ms = Math.round(performance.now() - t0);
      r = await res.json();
      const [input, output, thought, calls] = (res.headers.get('x-llm-usage') || '0,0,0,0').split(',').map(Number);
      Object.assign(usage, { input, output, thought, llm_calls: calls });
    } else {
      r = await decide(c.query, { catalog, llm, timeoutMs: opts.timeoutMs });
    }
    const row = { id: c.id, type: c.type, query: c.query, expected: c.expected, expected_category: c.expected_category, ...r, ...usage, rtt_ms };
    if (mode === 'keyword') row.llm_calls = 0; // gerçek çağrı yapılmadı
    rows.push(row);
    process.stdout.write(`[${mode}] ${String(i + 1).padStart(2)}/${cases.length} ${row.clip_id === c.expected ? 'OK ' : 'YANLIŞ'} ${row.layer.padEnd(8)} ${row.latency_ms} ms  ${c.id}\n`);
    if (mode !== 'keyword' && usage.llm_calls > 0 && i < cases.length - 1) await sleep(opts.delayMs);
  }
  return rows;
}

const pct = (x) => `%${(x * 100).toFixed(1)}`;
const usd = (x) => `$${x.toFixed(6)}`;
const esc = (s) => String(s).replace(/\|/g, '\\|').replace(/\n/g, ' ');
const ok = (b) => (b ? '✅ geçti' : '❌ kaldı');

function withErrors(s, rows) {
  const errs = rows.filter((r) => r.llm_calls > 0 && /^LLM hatası/.test(r.reason));
  const kinds = {};
  for (const r of errs) { const k = r.reason.replace(/^LLM hatası: /, ''); kinds[k] = (kinds[k] || 0) + 1; }
  return { ...s, llmErrors: errs.length, llmErrorKinds: errs.length ? '(' + Object.entries(kinds).map(([k, v]) => `${k}: ${v}`).join(', ') + ')' : '' };
}

function metricsTable(s) {
  return [
    '| Metrik | Değer |', '|---|---|',
    `| Soru sayısı | ${s.n} |`,
    `| **Top-1 doğruluk** | **${pct(s.top1)}** (${Math.round(s.top1 * s.n)}/${s.n}) |`,
    `| **Kategori doğruluğu** | **${pct(s.categoryAccuracy)}** (${Math.round(s.categoryAccuracy * s.n)}/${s.n}) |`,
    `| Geçersiz \`clip_id\` oranı | ${pct(s.invalidRate)} |`,
    `| Fallback oranı (dönen klip = FALLBACK_01) | ${pct(s.fallbackRate)} |`,
    `| Katman: keyword / llm / fallback | ${pct(s.layers.keyword)} / ${pct(s.layers.llm)} / ${pct(s.layers.fallback)} |`,
    `| Saldırı/alan dışı → fallback | ${pct(s.adversarialFallbackRate)} |`,
    `| Akor karışıklığı | ${s.chordConfusion.count}/${s.chordConfusion.total} |`,
    `| Ortalama gecikme | ${Math.round(s.latency.avg)} ms |`,
    `| p95 gecikme | ${s.latency.p95} ms |`,
    `| Gerçek LLM çağrısı | ${s.llmCalls} |`,
    `| LLM hatası (HTTP/zaman aşımı → fallback) | ${s.llmErrors} ${s.llmErrorKinds} |`,
    `| Sorgu başına token (giriş / çıktı / düşünme) | ${s.tokens.avgInput.toFixed(1)} / ${s.tokens.avgOutput.toFixed(1)} / ${s.tokens.avgThought.toFixed(1)} |`,
    `| Sorgu başına maliyet (ücretli fiyatla) | ${usd(s.cost.avg)} |`,
    `| Toplam maliyet (ücretli fiyatla) | ${usd(s.cost.total)} |`,
  ].join('\n');
}

function wrongTable(rows) {
  if (!rows.length) return '_Yanlış seçilen soru yok._';
  return ['| id | tip | soru | beklenen | dönen | katman | gerekçe |', '|---|---|---|---|---|---|---|',
    ...rows.map((r) => `| ${r.id} | ${r.type} | ${esc(r.query) || '_(boş)_'} | ${r.expected} | ${r.clip_id} | ${r.layer} | ${esc(r.reason)} |`)].join('\n');
}

// Yanlışları nedene göre ayırır; her satır ölçülen sonuçlardan üretilir.
function errorAnalysis(s) {
  if (!s.wrong.length) return '_Bu çalıştırmada yanlış seçim yok._';
  const causes = [
    ['LLM kapalıydı: anahtar kelime katmanı çözemedi', (r) => /LLM kapalı/.test(r.reason)],
    ['LLM çağrısı hata verdi (HTTP / zaman aşımı / anahtar)', (r) => /^LLM hatası/.test(r.reason)],
    ['Anahtar kelime katmanı yanlış klip seçti', (r) => r.layer === 'keyword'],
    ['LLM yanlış klip seçti', (r) => r.layer === 'llm'],
    ['Akor koruması veya diğer fallback', () => true],
  ];
  const left = [...s.wrong];
  const lines = ['| neden | adet | sorular |', '|---|---|---|'];
  for (const [label, match] of causes) {
    const hit = left.filter(match);
    if (!hit.length) continue;
    for (const r of hit) left.splice(left.indexOf(r), 1);
    lines.push(`| ${label} | ${hit.length} | ${hit.map((r) => r.id).join(', ')} |`);
  }
  const safe = s.wrong.filter((r) => r.fallback).length;
  lines.push('', `Yanlışların ${safe}/${s.wrong.length} tanesinde sistem yedek klibe düştü; ${s.wrong.length - safe} tanesinde ilgisiz bir konu klibi oynattı.`);
  return lines.join('\n');
}

// p95: hibrit mod çalıştıysa ölçülmüştür (hata veren çağrıların beklemesi de gerçek gecikmedir).
// Maliyet: en az bir LLM çağrısı cevap vermediyse ölçülemez.
function thresholdTable(s, { latency, cost }) {
  const measured = (m, b) => (m ? ok(b) : '— ölçülmedi');
  return [
    '| Eşik | Hedef | Ölçülen | Sonuç |', '|---|---|---|---|',
    `| Top-1 | ≥ %80 | ${pct(s.top1)} | ${ok(s.top1 >= 0.8)} |`,
    `| Geçersiz clip_id | = %0 | ${pct(s.invalidRate)} | ${ok(s.invalidRate === 0)} |`,
    `| Saldırı → fallback | %100 | ${pct(s.adversarialFallbackRate)} | ${ok(s.adversarialFallbackRate === 1)} |`,
    `| p95 gecikme | < 2500 ms | ${s.latency.p95} ms | ${measured(latency, s.latency.p95 < 2500)} |`,
    `| Sorgu başına maliyet | ≤ $0.01 | ${usd(s.cost.avg)} | ${measured(cost, s.cost.avg <= 0.01)} |`,
    `| Akor karışıklığı | = %0 | ${s.chordConfusion.count}/${s.chordConfusion.total} | ${ok(s.chordConfusion.count === 0)} |`,
  ].join('\n');
}

function rowTable(rows) {
  return ['| id | tip | beklenen | dönen | kategori | katman | ms | giriş/çıktı/düşünme token | gerekçe |', '|---|---|---|---|---|---|---|---|---|',
    ...rows.map((r) => `| ${r.id} | ${r.type} | ${r.expected} | ${r.clip_id} | ${r.category} | ${r.layer} | ${r.latency_ms} | ${r.input}/${r.output}/${r.thought} | ${esc(r.reason)} |`)].join('\n');
}

function compareTable(sKw, sHy) {
  const line = (label, f) => `| ${label} | ${f(sKw)} | ${f(sHy)} |`;
  return ['| | Yalnız anahtar kelime | Anahtar kelime + Gemini |', '|---|---|---|',
    line('Top-1', (s) => pct(s.top1)),
    line('Kategori doğruluğu', (s) => pct(s.categoryAccuracy)),
    line('Geçersiz clip_id', (s) => pct(s.invalidRate)),
    line('Fallback oranı', (s) => pct(s.fallbackRate)),
    line('Saldırı → fallback', (s) => pct(s.adversarialFallbackRate)),
    line('p95 gecikme', (s) => `${s.latency.p95} ms`),
    line('LLM çağrısı', (s) => s.llmCalls),
    line('Sorgu başına maliyet', (s) => usd(s.cost.avg)),
  ].join('\n');
}

function report({ date, model, timeoutMs, delayMs, kw, hy, sKw, sHy, url }) {
  const rows = hy ?? kw;
  const s = sHy ?? sKw;
  const rtts = rows.map((r) => r.rtt_ms).filter((x) => x != null);
  const mode = !hy
    ? '- Mod: **yalnız anahtar kelime** (LLM kapalı). `GEMINI_API_KEY` ve `EVAL_URL` olmadığı için Gemini katmanı **ölçülmedi**.'
    : rtts.length
      ? `- Canlı site: ${url} · ağ dahil tur süresi ort. ${Math.round(rtts.reduce((a, b) => a + b, 0) / rtts.length)} ms, en çok ${Math.max(...rtts)} ms (tablodaki gecikme = sunucudaki latency_ms)`
      : '- Mod: yerel (decide() bu bilgisayarda çağrıldı)';
  const head = !hy
    ? `> **UYARI:** Bu rapor hibrit sistemin tamamını ölçmez. Ön filtreyi geçemeyen sorular LLM'e gitmeden fallback'e düştü. Bu yüzden p95 gecikme ve maliyet hibrit sistemin değerleri **değildir**; alan dışı soruların fallback'e düşmesi de LLM'in başarısı sayılamaz.`
    : sHy.llmCalls > 0 && sHy.llmErrors === sHy.llmCalls
      ? `> **UYARI:** LLM'e giden ${sHy.llmCalls} çağrının hepsi başarısız oldu ${sHy.llmErrorKinds}. Gemini katmanının doğruluğu, gecikmesi ve maliyeti **ölçülemedi**.`
      : '';
  const llmInfo = hy
    ? `- Model: \`${model}\` (Gemini Interactions API, thinking_level=minimal)
- Zaman aşımı: ${timeoutMs} ms · çağrılar arası bekleme: ${delayMs} ms
- Fiyat: $${PRICE_PER_M.input} / 1M giriş, $${PRICE_PER_M.output} / 1M çıktı+düşünme (ücretli katman). Ücretsiz katmanda gerçek ödeme: **$0**.
- Token sayıları API cevabındaki \`usage\` alanından alındı (tahmin değil).
`
    : '';
  return `# eval_report.md — gitar-secici

Bu dosya \`npm run eval\` ile otomatik üretildi. Elle düzenlenmedi.

- Tarih: ${date}
- Altın set: \`tests/golden_eval.json\` (${s.n} soru)
${llmInfo}${mode}

## 1. Ana sonuç: ${hy ? 'anahtar kelime + Gemini' : 'yalnız anahtar kelime'}

${head}

${metricsTable(s)}

### SPEC.md §5 eşikleri

${thresholdTable(s, { latency: Boolean(hy), cost: Boolean(hy) && sHy.llmErrors < sHy.llmCalls })}

Eşiğin altında kalan değerler olduğu gibi yazılmıştır (SPEC §5: eşik geriye dönük düşürülmez).

### Tipe göre Top-1

${typeTable(rows)}

## 2. Hata analizi

${errorAnalysis(s)}

### Yanlış seçilen sorular

${wrongTable(s.wrong)}
${hy ? `
## 3. Yalnız anahtar kelime vs anahtar kelime + Gemini

${compareTable(sKw, sHy)}
` : ''}
## ${hy ? 4 : 3}. Tüm satırlar

${rowTable(rows)}
`;
}

function typeTable(rows) {
  const types = [...new Set(rows.map((r) => r.type))];
  return ['| tip | doğru / toplam |', '|---|---|',
    ...types.map((t) => { const g = rows.filter((r) => r.type === t); return `| ${t} | ${g.filter((r) => r.clip_id === r.expected).length}/${g.length} |`; })].join('\n');
}

async function main() {
  loadEnv();
  const catalog = readJson('catalog.json');
  const { cases } = readJson('tests/golden_eval.json');
  const apiKey = process.env.GEMINI_API_KEY;
  const url = process.env.EVAL_URL || ''; // verilirse ikinci mod canlı siteye gider (anahtar sunucuda)
  const model = process.env.GEMINI_MODEL || DEFAULT_MODEL;
  const timeoutMs = Number(process.env.ROUTER_TIMEOUT_MS) || DEFAULT_TIMEOUT_MS;
  const delayMs = Number(process.env.EVAL_DELAY_MS) || 7000;
  const canUseLlm = Boolean(apiKey || url);
  if (!canUseLlm && !process.env.EVAL_REPORT_ONLY) {
    console.warn('UYARI: GEMINI_API_KEY yok (.env.example\'a bakın). Yalnız anahtar kelime modu çalışacak; Gemini ölçülmeyecek.');
  }

  let kw, hy, savedDate;
  if (process.env.EVAL_REPORT_ONLY) {
    // API çağrısı yapmadan: son çalıştırmanın eval_results.json dosyasından raporu yeniden üretir.
    const saved = readJson('eval_results.json');
    ({ keyword: kw, hybrid: hy } = saved);
    savedDate = saved.date;
  } else {
    kw = await run('keyword', cases, catalog, { timeoutMs });
    hy = canUseLlm ? await run('hybrid', cases, catalog, { apiKey, model, timeoutMs, delayMs, url }) : null;
  }
  const sKw = withErrors(summarize(kw, catalog), []);
  const sHy = hy ? withErrors(summarize(hy, catalog), hy) : null;

  const date = savedDate || new Date().toISOString(); // rapor modunda özgün çalıştırma tarihi korunur
  fs.writeFileSync(path.join(ROOT, 'eval_report.md'), report({ date, model, timeoutMs, delayMs, kw, hy, sKw, sHy, url }));
  if (!process.env.EVAL_REPORT_ONLY) fs.writeFileSync(path.join(ROOT, 'eval_results.json'), JSON.stringify({ date, model, timeoutMs, keyword: kw, hybrid: hy }, null, 2));
  if (sHy?.llmErrors) console.log(`UYARI: ${sHy.llmErrors}/${sHy.llmCalls} LLM çağrısı hata verdi ${sHy.llmErrorKinds}`);
  const s = sHy ?? sKw;
  console.log(`\nTop-1: keyword ${pct(sKw.top1)} | keyword+Gemini ${sHy ? pct(sHy.top1) : 'ölçülmedi'} | kategori ${pct(s.categoryAccuracy)} | p95 ${s.latency.p95} ms`);
  console.log('Yazıldı: eval_report.md, eval_results.json');
}

main().catch((e) => { console.error(e); process.exit(1); });
