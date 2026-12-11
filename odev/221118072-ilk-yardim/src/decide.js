// JEV System One karar motoru: soru → katalogdaki bir clip_id. Hiçbir içerik üretmez, yalnızca seçer.
// Tarayıcıda ve Node'da (Vercel fonksiyonu, testler, eval) aynı kod çalışır.
import { prefilter, keywordScores, clearKeywordWinner } from './prefilter.js';

export const MIN_LLM_CONFIDENCE = 0.5;
export const DEFAULT_TIMEOUT_MS = 2500;

const round = n => Math.round(n * 10) / 10;
const clampReason = s => String(s ?? '').replace(/\s+/g, ' ').trim().slice(0, 160);
const ZERO_USAGE = Object.freeze({ prompt_tokens: 0, completion_tokens: 0, cost_usd: 0 });

// Sözleşme dışı hiçbir alan cevaba taşınmaz; usage'tan bile yalnızca sayılar alınır.
function cleanUsage(usage) {
  const out = { ...ZERO_USAGE };
  for (const key of Object.keys(ZERO_USAGE)) {
    const value = Number(usage?.[key]);
    if (Number.isFinite(value) && value >= 0) out[key] = value;
  }
  return out;
}

function withTimeout(promise, ms) {
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(`zaman aşımı (${ms} ms)`)), ms);
  });
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

/**
 * options: {
 *   catalog,                       // catalog.json içeriği
 *   llm?: async (query, clips) => {clip_id, confidence, reason, usage}   // yoksa çevrimdışı mod
 *   timeoutMs?, now?
 * }
 */
export async function decide(query, options) {
  const { catalog, llm } = options;
  const now = options.now || (() => performance.now());
  const t0 = now();
  const ids = new Set(catalog.clips.map(c => c.clip_id));

  const contract = (clipId, { confidence, reason, layer, usage }) => ({
    clip_id: clipId,
    confidence: Math.min(1, Math.max(0, Number(confidence) || 0)),
    reason: clampReason(reason),
    fallback: clipId === catalog.fallback_clip_id,
    layer,
    latency_ms: round(now() - t0),
    usage: cleanUsage(usage),
  });
  const fallback = (reason, usage) =>
    contract(catalog.fallback_clip_id, { confidence: 1, reason, layer: 'fallback', usage });
  const keyword = (hit, note = '') =>
    contract(hit.clip_id, {
      confidence: Math.min(0.95, 0.5 + hit.score / 20),
      reason: `${note}anahtar kelime: ${hit.hits.slice(0, 4).join(' + ')}`,
      layer: 'keyword',
    });

  // Aşama 1 · deterministik ön katman
  const pre = prefilter(query);
  if (pre.verdict === 'fallback') return fallback(pre.reason);
  const scores = keywordScores(query, catalog.clips);
  const winner = clearKeywordWinner(scores);
  if (winner) return keyword(winner);

  // Anahtar yok / sunucu yok: en iyi anahtar kelime tahmini, o da yoksa fallback.
  if (!llm) {
    return scores[0]?.score > 0 ? keyword(scores[0], 'çevrimdışı tahmin, ') : fallback('Eşleşen anahtar kelime yok (çevrimdışı mod).');
  }

  // Aşama 2 · hafif LLM seçici (yalnızca katalogdan seçer)
  let answer;
  try {
    answer = await withTimeout(Promise.resolve(llm(String(query), catalog.clips)), options.timeoutMs || DEFAULT_TIMEOUT_MS);
  } catch (error) {
    return fallback(`LLM kullanılamadı: ${String(error?.message ?? error).slice(0, 60)}`, error?.usage);
  }
  const clipId = String(answer?.clip_id ?? '');
  const usage = answer?.usage;
  if (clipId === 'NONE') return fallback(`LLM: alan dışı (${clampReason(answer.reason).slice(0, 80)})`, usage);
  if (!ids.has(clipId)) return fallback(`LLM katalog dışı kimlik döndürdü (${clipId.slice(0, 30)}).`, usage);
  const confidence = Number(answer.confidence);
  if (!(confidence >= MIN_LLM_CONFIDENCE)) return fallback(`LLM ${clipId} için düşük güven (${confidence}).`, usage);
  return contract(clipId, { confidence, reason: answer.reason, layer: 'llm', usage });
}
