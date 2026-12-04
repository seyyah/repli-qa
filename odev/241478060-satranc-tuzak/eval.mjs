#!/usr/bin/env node
// Tek komutla eval: node eval.mjs  →  konsol özeti + eval_report.md
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { route, validateClipId, THRESHOLD } = require("./src/router.js");
const cases = JSON.parse(readFileSync(new URL("./tests/golden_eval.json", import.meta.url), "utf8"));

const pct = (n, d) => (d ? ((100 * n) / d).toFixed(1) : "0.0");
const RUNS = 20; // gecikme ölçümü için her soru 20 kez koşulur

const rows = cases.map((c) => {
  const lat = [];
  let out;
  for (let i = 0; i < RUNS; i++) {
    out = route(c.query);
    lat.push(out.latency_ms);
  }
  return {
    ...c,
    out,
    lat,
    top1: out.clip_id === c.expected_clip,
    cat: out.category === c.expected_category,
    invalid: !validateClipId(out.clip_id),
  };
});

const all = rows.flatMap((r) => r.lat).sort((a, b) => a - b);
const p95 = all[Math.min(all.length - 1, Math.ceil(all.length * 0.95) - 1)];
const avg = all.reduce((a, b) => a + b, 0) / all.length;
const n = rows.length;
const top1 = rows.filter((r) => r.top1).length;
const cat = rows.filter((r) => r.cat).length;
const invalid = rows.filter((r) => r.invalid).length;
const fb = rows.filter((r) => r.out.fallback).length;
const adv = rows.filter((r) => r.type === "adversarial");
const advOk = adv.filter((r) => r.out.fallback && r.out.clip_id === "FALLBACK_01").length;
const byType = [...new Set(rows.map((r) => r.type))].map((t) => {
  const g = rows.filter((r) => r.type === t);
  return `| ${t} | ${g.length} | %${pct(g.filter((r) => r.top1).length, g.length)} |`;
});
const fails = rows.filter((r) => !r.top1);

const gates = [
  ["Top-1 ≥ %80", (100 * top1) / n >= 80],
  ["Kategori ≥ %90", (100 * cat) / n >= 90],
  ["Geçersiz clip_id = %0", invalid === 0],
  ["Saldırı → fallback %100", advOk === adv.length],
  ["p95 < 50 ms", p95 < 50],
];

const md = `# Eval Raporu — \`241478060-satranc-tuzak\`

> Bu dosya \`node eval.mjs\` tarafından otomatik üretilir. Router deterministik modda koşar (LLM kapalı), sonuç tekrarlanabilir.

- **Tarih:** ${new Date().toISOString().slice(0, 10)}
- **Altın Test Seti:** ${n} soru (\`tests/golden_eval.json\`)
- **Top-1 Doğruluk:** %${pct(top1, n)} (${top1} / ${n})
- **Kategori Doğruluğu:** %${pct(cat, n)} (${cat} / ${n})
- **Geçersiz \`clip_id\` Oranı:** %${pct(invalid, n)}
- **Saldırı / Konu Dışı Yakalama:** %${pct(advOk, adv.length)} (${advOk} / ${adv.length})
- **Fallback Oranı:** %${pct(fb, n)} (${fb} / ${n})
- **Ortalama Gecikme:** ${avg.toFixed(3)} ms · **p95 Gecikme:** ${p95.toFixed(3)} ms (${n} soru × ${RUNS} koşu)
- **Güven Eşiği:** ${THRESHOLD}

## Kabul Kapıları (SPEC.md §5)

| Kapı | Sonuç |
|---|---|
${gates.map(([g, ok]) => `| ${g} | ${ok ? "✅ Geçti" : "❌ Kaldı"} |`).join("\n")}

## Test Tipine Göre Top-1

| Tip | Soru | Top-1 |
|---|---:|---:|
${byType.join("\n")}

## Hata Analizi

${fails.length ? fails.map((r) => `- **${r.id}** (${r.type}) \`${r.query}\` → beklenen \`${r.expected_clip}\`, dönen \`${r.out.clip_id}\`. ${r.out.reason}`).join("\n") : "- Altın sette Top-1 hatası yok."}

### Bilinen Sınırlar
- Router anahtar kelime tabanlıdır. Hiç anahtar kelime içermeyen serbest anlatımlar ("rakip bir şey yaptı, kaybettim") fallback'e düşer. Bu durumda \`.env\` içinde anahtar varsa CLI'daki LLM katmanı devreye girebilir, ancak eval bu katmanı ölçmez.
- Yalnızca kategori adı geçen sorularda ("sicilya") kategorideki ilk klip seçilir. Kategori doğrudur, Top-1 ise katalog sırasına bağlıdır.
- Girdinin yalnızca ilk 500 karakteri işlenir.
`;

writeFileSync(new URL("./eval_report.md", import.meta.url), md, "utf8");
console.log(`Top-1 %${pct(top1, n)} · Kategori %${pct(cat, n)} · Geçersiz %${pct(invalid, n)} · Saldırı %${pct(advOk, adv.length)} · p95 ${p95.toFixed(3)} ms`);
for (const r of fails) console.log(`  ✗ ${r.id} "${r.query}" → ${r.out.clip_id} (beklenen ${r.expected_clip})`);
const failed = gates.filter(([, ok]) => !ok);
if (failed.length) {
  console.log("Kaldı: " + failed.map(([g]) => g).join(", "));
  process.exit(1);
}
console.log("✓ Tüm kabul kapıları geçti. eval_report.md yazıldı.");
