// Eval metrikleri (SPEC.md §5). Saf fonksiyonlar: scripts/eval.mjs bunları kullanır.

// gemini-3.6-flash ücretli katman fiyatı, $ / 1M token (Google fiyat sayfası, 31.12.2026'ya kadar).
// Düşünme (thought) tokenları çıktı fiyatından faturalanır.
export const PRICE_PER_M = { input: 0.75, output: 3.75 };

/** En yakın sıra yöntemiyle yüzdelik. Boş dizi -> 0. */
export function percentile(values, p) {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const rank = Math.ceil((p / 100) * sorted.length);
  return sorted[Math.max(0, rank - 1)];
}

export function costUsd({ input = 0, output = 0, thought = 0 }) {
  return (input * PRICE_PER_M.input + (output + thought) * PRICE_PER_M.output) / 1e6;
}

const sum = (rows, f) => rows.reduce((t, r) => t + f(r), 0);

/**
 * rows: [{ type, query, expected, clip_id, layer, latency_ms, input, output, thought, llm_calls }]
 */
export function summarize(rows, catalog) {
  const n = rows.length;
  const ids = new Set(catalog.clips.map((c) => c.clip_id));
  const chordOf = new Map(catalog.clips.filter((c) => c.chord).map((c) => [c.clip_id, c.chord]));
  const fb = catalog.fallback_clip_id;
  const rate = (k) => (n ? k / n : 0);

  const adv = rows.filter((r) => r.type === 'adversarial');
  const chordRows = rows.filter((r) => chordOf.has(r.expected) || chordOf.has(r.clip_id));
  const confused = chordRows.filter((r) => chordOf.has(r.clip_id) && r.clip_id !== r.expected);

  const tokens = { input: sum(rows, (r) => r.input), output: sum(rows, (r) => r.output), thought: sum(rows, (r) => r.thought) };
  const totalCost = costUsd(tokens);

  return {
    n,
    top1: rate(rows.filter((r) => r.clip_id === r.expected).length),
    categoryAccuracy: rate(rows.filter((r) => r.category === r.expected_category).length),
    invalidRate: rate(rows.filter((r) => !ids.has(r.clip_id)).length),
    fallbackRate: rate(rows.filter((r) => r.clip_id === fb).length),
    layers: {
      keyword: rate(rows.filter((r) => r.layer === 'keyword').length),
      llm: rate(rows.filter((r) => r.layer === 'llm').length),
      fallback: rate(rows.filter((r) => r.layer === 'fallback').length),
    },
    adversarialFallbackRate: adv.length ? adv.filter((r) => r.clip_id === fb).length / adv.length : 0,
    chordConfusion: { count: confused.length, total: chordRows.length },
    latency: { avg: rate(sum(rows, (r) => r.latency_ms)), p95: percentile(rows.map((r) => r.latency_ms), 95) },
    tokens: {
      avgInput: rate(tokens.input),
      avgOutput: rate(tokens.output),
      avgThought: rate(tokens.thought),
      total: tokens,
    },
    cost: { avg: rate(totalCost), total: totalCost },
    llmCalls: sum(rows, (r) => r.llm_calls),
    wrong: rows.filter((r) => r.clip_id !== r.expected),
  };
}
