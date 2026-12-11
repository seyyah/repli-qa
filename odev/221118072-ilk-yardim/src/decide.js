// JEV System One karar motoru: soru → katalogdaki bir clip_id. Hiçbir içerik üretmez, yalnızca seçer.
// Tarayıcıda ve Node'da (Vercel fonksiyonu, testler, eval) aynı kod çalışır.
import { prefilter } from './prefilter.js';

export const MIN_LLM_CONFIDENCE = 0.5;

const round = n => Math.round(n * 10) / 10;
const clampReason = s => String(s ?? '').replace(/\s+/g, ' ').trim().slice(0, 160);
const ZERO_USAGE = Object.freeze({ prompt_tokens: 0, completion_tokens: 0, cost_usd: 0 });

function contract(clipId, { confidence, reason, layer, catalog, usage, t0, now }) {
  return {
    clip_id: clipId,
    confidence: Math.min(1, Math.max(0, Number(confidence) || 0)),
    reason: clampReason(reason),
    fallback: clipId === catalog.fallback_clip_id,
    layer,
    latency_ms: round(now() - t0),
    usage: cleanUsage(usage),
  };
}

// Sözleşme dışı hiçbir alan cevaba taşınmaz; usage'tan bile yalnızca sayılar alınır.
function cleanUsage(usage) {
  const out = { ...ZERO_USAGE };
  for (const key of Object.keys(ZERO_USAGE)) {
    const value = Number(usage?.[key]);
    if (Number.isFinite(value) && value >= 0) out[key] = value;
  }
  return out;
}

/**
 * options: { catalog, llm?: async (query, clips) => {clip_id, confidence, reason, usage}, now? }
 */
export async function decide(query, options) {
  const { catalog, llm } = options;
  const now = options.now || (() => performance.now());
  const t0 = now();
  const ids = new Set(catalog.clips.map(c => c.clip_id));
  const fallback = (reason, usage) =>
    contract(catalog.fallback_clip_id, { confidence: 1, reason, layer: 'fallback', catalog, usage, t0, now });

  const pre = prefilter(query);
  if (pre.verdict === 'fallback') return fallback(pre.reason);

  let answer;
  try {
    answer = await llm(String(query), catalog.clips);
  } catch (error) {
    return fallback(`LLM kullanılamadı (${String(error?.message ?? error).slice(0, 60)}).`, error?.usage);
  }
  const clipId = String(answer?.clip_id ?? '');
  if (!ids.has(clipId)) return fallback(`LLM katalog dışı kimlik döndürdü (${clipId.slice(0, 30)}).`, answer?.usage);
  return contract(clipId, { confidence: answer.confidence, reason: answer.reason, layer: 'llm', catalog, usage: answer.usage, t0, now });
}
