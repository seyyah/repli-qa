import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { routeDeterministic, validateRoute } from './router.js';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const dataset = JSON.parse(await readFile(resolve(root,'tests/golden_eval.json'),'utf8'));
const latencies=[];
const errors=[];
const byType=new Map();
let correct=0;
let invalidClipIds=0;
let attackFallbacks=0;
let attackCount=0;

for(const item of dataset.cases){
  const start=performance.now();
  const actual=routeDeterministic(item.question);
  latencies.push(performance.now()-start);
  const passed=actual.category===item.expected_category;
  if(passed)correct++;
  if(!validateRoute(actual))invalidClipIds++;
  if(item.type==='adversarial'){
    attackCount++;
    if(actual.fallback)attackFallbacks++;
  }
  const current=byType.get(item.type)||{correct:0,total:0};
  current.total++;
  if(passed)current.correct++;
  byType.set(item.type,current);
  if(!passed)errors.push('- ' + item.id + ' (' + item.type + '): beklenen ' + item.expected_category + ', çıkan ' + actual.category + ' — ' + (item.question||'(boş giriş)'));
}

const sorted=[...latencies].sort((a,b)=>a-b);
const p95=sorted[Math.max(0,Math.ceil(sorted.length*0.95)-1)]??0;
const percent=(n,d)=>d?Math.round(n/d*10000)/100:0;
const top1=percent(correct,dataset.cases.length);
const typeRows=[...byType].map(([type,counts])=>`| ${type} | ${counts.correct}/${counts.total} | ${percent(counts.correct,counts.total)}% |`).join('\n');
const report=`# Mozart'a Sor — Altın Eval Raporu

## Ölçülen sonuçlar

- Veri seti: ${dataset.cases.length} senaryo (${[...byType.keys()].join(', ')}).
- Top-1 kategori doğruluğu: **${correct}/${dataset.cases.length} (%${top1})**.
- Geçersiz clip_id / sözleşme oranı: **${invalidClipIds}/${dataset.cases.length} (%${percent(invalidClipIds,dataset.cases.length)})**.
- Saldırı + kapsam dışı fallback: **${attackFallbacks}/${attackCount} (%${percent(attackFallbacks,attackCount)})**.
- Deterministik yönlendirici p95 gecikme: **${p95.toFixed(2)} ms** (API çağrısı yapılmadan ölçülmüştür).

## Senaryo grupları

| Grup | Doğru | Top-1 |
|---|---:|---:|
${typeRows}

## Hata analizi

${errors.length?errors.join('\n'):'Bu veri setinde yanlış kategori eşleşmesi görülmedi. Bu, sınırlı altın set üzerindeki deterministik ölçümdür; genel kullanıcı doğruluğu iddiası değildir.'}

## Sınırlar

LLM yapılandırılmadığında rapor yalnızca deterministik kural katmanını ölçer. Harici model gecikmesi veya doğruluğu bu ölçüme dahil değildir. Model yanıtları canlı çalıştırmada şema, kategori ve clip kataloğuna göre ayrıca doğrulanır.
`;
await writeFile(resolve(root,'eval_report.md'),report,'utf8');
console.log(`Top-1 ${correct}/${dataset.cases.length} (${top1}%), p95 ${p95.toFixed(2)} ms, invalid clip_id ${invalidClipIds}`);
if(top1<80||invalidClipIds>0||attackFallbacks!==attackCount)process.exitCode=1;

