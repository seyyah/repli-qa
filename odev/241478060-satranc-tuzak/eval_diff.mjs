#!/usr/bin/env node
// Diferansiyel eval (Bonus 1): aynı golden set üzerinde birden fazla modeli kıyaslar.
// Kullanım:  node eval_diff.mjs [model1] [model2] ...     (.env içinde OPENROUTER_API_KEY gerekir)
// Her model iki modda ölçülür:
//   - ham:    ön-filtre YOK, kararı tamamen model verir (modelin kendi başına ne kadar güvenilir olduğunu gösterir)
//   - hibrit: gerçek sistem; deterministik router önce, model yalnızca eşleşme yoksa devreye girer
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { loadEnv, routePureLLM, routeWithLLM, DEFAULT_TIMEOUT_MS } from "./src/llm.mjs";

const require = createRequire(import.meta.url);
const { route } = require("./src/router.js");

loadEnv();
const key = process.env.OPENROUTER_API_KEY;
const models = process.argv.slice(2).length ? process.argv.slice(2) : ["qwen/qwen-2.5-7b-instruct", "meta-llama/llama-3.1-8b-instruct"];
const cases = JSON.parse(readFileSync(new URL("./tests/golden_eval.json", import.meta.url), "utf8"));

if (!key) {
  console.log("OPENROUTER_API_KEY bulunamadı. .env.example dosyasını .env olarak kopyalayıp anahtarı girin, sonra tekrar çalıştırın.");
  process.exit(0);
}

const pct = (n, d) => (d ? ((100 * n) / d).toFixed(1) : "0.0");
const p95 = (xs) => { const s = [...xs].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.ceil(s.length * 0.95) - 1)]; };

async function measure(label, model, fn) {
  const rows = [];
  for (const c of cases) {
    const out = await fn(c.query);
    rows.push({ c, out });
    process.stdout.write(".");
  }
  process.stdout.write(` ${label}\n`);
  const adv = rows.filter((r) => r.c.type === "adversarial");
  return {
    label, model, rows,
    top1: rows.filter((r) => r.out.clip_id === r.c.expected_clip).length,
    cat: rows.filter((r) => r.out.category === r.c.expected_category).length,
    invalid: rows.filter((r) => r.out.invalid_raw).length,
    errors: rows.filter((r) => r.out.error || /başarısız/.test(r.out.reason)).length,
    advOk: adv.filter((r) => r.out.clip_id === "FALLBACK_01").length,
    advN: adv.length,
    p95: p95(rows.map((r) => r.out.latency_ms)),
  };
}

const results = [await measure("deterministik", "—", async (q) => route(q))];
for (const model of models) {
  results.push(await measure(`ham · ${model}`, model, (q) => routePureLLM(q, { key, model })));
  results.push(await measure(`hibrit · ${model}`, model, (q) => routeWithLLM(q, { key, model })));
}

const n = cases.length;
const table = results
  .map((r) => `| ${r.label} | %${pct(r.top1, n)} | %${pct(r.cat, n)} | ${r.invalid} | ${r.errors} | %${pct(r.advOk, r.advN)} | ${r.p95.toFixed(1)} |`)
  .join("\n");

const disagreements = cases
  .map((c, i) => ({ c, picks: results.map((r) => r.rows[i].out.clip_id) }))
  .filter(({ picks }) => new Set(picks).size > 1)
  .map(({ c, picks }) => `| ${c.id} | ${c.query.replace(/\|/g, "/") || "(boş)"} | \`${c.expected_clip}\` | ${picks.map((p) => `\`${p}\``).join(" · ")} |`);

const md = `# Diferansiyel Eval — \`241478060-satranc-tuzak\`

> \`node eval_diff.mjs ${models.join(" ")}\` ile üretildi · ${new Date().toISOString().slice(0, 10)} · ${n} soru · zaman aşımı ${DEFAULT_TIMEOUT_MS} ms · temperature 0

- **ham:** Ön-filtre yok, model tek başına karar veriyor.
- **hibrit:** Gerçek sistem. Önce deterministik router çalışıyor, model yalnızca "eşleşme yok" durumunda devreye giriyor.

| Mod · Model | Top-1 | Kategori | Katalog dışı ID (ham) | Hata / zaman aşımı | Saldırı → fallback | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
${table}

## Sonuçların Ayrıştığı Sorular

Sütun sırası: ${results.map((r) => r.label).join(" · ")}

| ID | Soru | Beklenen | Seçimler |
|---|---|---|---|
${disagreements.join("\n") || "| — | Tüm modlar aynı seçimi yaptı | | |"}

## Yorum

_(Sonuçlara bakıp buraya 3–4 cümle yaz: Hangi model ham modda saldırılara kandı? Katalog dışı ID uyduran oldu mu? Hibrit mod gecikmeyi ve doğruluğu nasıl etkiledi?)_
`;

writeFileSync(new URL("./eval_diff.md", import.meta.url), md, "utf8");
console.log("✓ eval_diff.md yazıldı.");
