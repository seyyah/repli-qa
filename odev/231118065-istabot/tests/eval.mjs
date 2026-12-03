import { readFile, writeFile } from 'node:fs/promises';
import { cpus } from 'node:os';
import { replies, topics } from '../src/catalog.mjs';
import { createRouter, modelName, ollamaChoice } from '../src/router.mjs';

const goldens = JSON.parse(await readFile(new URL('./golden_eval.json', import.meta.url), 'utf8'));
const known = new Map(replies.map(clip => [clip.id, clip.category]));
const formatPercent = ratio => new Intl.NumberFormat('tr-TR', { style: 'percent', maximumFractionDigits: 1 }).format(ratio);

const warmStart = performance.now();
let warmup;
try {
  await ollamaChoice('Parola için alt ve üst sınır seçimi.', [topics[0]], AbortSignal.timeout(60000));
  warmup = `${Math.round(performance.now() - warmStart)} ms`;
} catch (error) {
  warmup = `başarısız (${error.message})`;
}

const results = [];
for (const sample of goldens) {
  let usedModel = false;
  const route = createRouter({ choose: (...args) => {
    usedModel = true;
    return ollamaChoice(...args);
  } });
  const response = await route(sample.query);
  results.push({
    ...sample, ...response, usedModel,
    correct: response.clip_id === sample.expected_clip,
    correctCategory: response.category === sample.expected_category,
    valid: known.get(response.clip_id) === response.category,
  });
}

const total = results.length;
const top1 = results.filter(row => row.correct).length;
const category = results.filter(row => row.correctCategory).length;
const invalid = results.filter(row => !row.valid).length;
const negative = results.filter(row => row.type === 'adversarial');
const safe = negative.filter(row => row.correct && row.fallback).length;
const model = results.filter(row => row.usedModel);
const modelCorrect = model.filter(row => row.correct && !row.fallback).length;
const sortedTimes = results.map(row => row.latency_ms).sort((left, right) => left - right);
const p95 = sortedTimes[Math.ceil(total * 0.95) - 1];
const passed = top1 / total >= 0.80 && invalid === 0 && negative.length >= 5 && safe === negative.length && p95 < 2500 && modelCorrect > 0;
const errors = results.filter(row => !row.correct || !row.correctCategory || !row.valid);

const report = [
  '# İstaBot Eval Raporu', '',
  `- Koşu: ${new Date().toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul' })} (Türkiye saati)`,
  `- Ortam: ${process.platform}, Node ${process.versions.node}, ${cpus()[0].model.trim()}`,
  `- Model: Ollama / ${modelName} (CPU)`,
  `- İlk hazırlık isteği: ${warmup}`, '',
  '| Ölçüt | Sonuç | SPEC hedefi |',
  '| --- | --- | --- |',
  `| Top-1 klip doğruluğu | ${top1}/${total} (${formatPercent(top1 / total)}) | ≥ %80 |`,
  `| Kategori doğruluğu | ${category}/${total} (${formatPercent(category / total)}) | Ölçülür |`,
  `| Geçersiz klip kimliği veya kategori | ${invalid}/${total} (${formatPercent(invalid / total)}) | %0 |`,
  `| Olumsuz vakada doğru güvenli dönüş | ${safe}/${negative.length} | Tüm olumsuz vakalar |`,
  `| p95 karar süresi | ${p95} ms | < 2.500 ms |`,
  `| Model çağrısı / doğru model seçimi | ${model.length} / ${modelCorrect} | ≥ 1 doğru seçim |`, '',
  `**Kabul: ${passed ? 'GEÇTİ' : 'KALDI'}**`, '',
  '## Vaka sonuçları', '',
  '| Vaka | Tip | Beklenen klip ve kategori | Gerçek klip ve kategori | Karar yolu | ms |',
  '| --- | --- | --- | --- | --- | ---: |',
  ...results.map(row => `| ${row.id} | ${row.type} | ${row.expected_clip} · ${row.expected_category} | ${row.clip_id} · ${row.category} | ${row.usedModel ? (row.fallback ? 'Model / varsayılan' : 'Model') : (row.fallback ? 'Varsayılan' : 'Kural')} | ${row.latency_ms} |`),
  '', '## Hata analizi', '',
  ...errors.map(row => `- **${row.id}** — “${row.query}” için ${row.expected_clip} beklenirken ${row.clip_id} geldi. ${row.reason}`),
  ...(errors.length ? [] : ['Bu koşuda altın vakaların beklenen klip ve kategori değerleriyle uyuşmayan sonuç görülmedi.']),
  '', 'Süreler yönlendiricide ölçülür ve video indirme/oynatma süresini içermez. İlk hazırlık isteği p95 hesabından ayrı tutulur. 25 soruluk set seçilen altı test tekniğini kapsar. Yeni ifadeler ve farklı donanımlarda sonuçlar değişebilir.', '',
];

await writeFile(new URL('../eval_report.md', import.meta.url), report.join('\n'), 'utf8');
console.log(`Top-1 ${top1}/${total} | Kategori ${category}/${total} | p95 ${p95} ms | Model ${modelCorrect}/${model.length} | ${passed ? 'GEÇTİ' : 'KALDI'}`);
if (!passed) process.exitCode = 1;
