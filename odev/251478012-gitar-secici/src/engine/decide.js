// Karar motoru: soru -> katalogdaki tek bir clip_id. İçerik ÜRETMEZ.
// Aşama 1 (prefilter.js) -> Aşama 2 (enjekte edilen llm fonksiyonu) -> güvenli fallback.
import { MAX_QUERY_CHARS, isInjection, keywordMatch } from './prefilter.js';
import { parseChords } from './chords.js';

export const DEFAULT_TIMEOUT_MS = 6000; // SPEC.md §7: ölçülen gemini-3.6-flash gecikmesi 3,0–3,5 sn

const clamp01 = (x) => (Number.isFinite(x) ? Math.min(1, Math.max(0, x)) : 0);

// Sözleşme (SPEC.md §4): cevap TAM OLARAK bu 7 alandır; başka alan kopyalanmaz.
// category her zaman katalogdan okunur; LLM'in yazdığı bir kategori kullanılmaz.
function respond(catalog, { clip_id, confidence, reason, layer }, t0) {
  return {
    clip_id,
    category: catalog.clips.find((c) => c.clip_id === clip_id)?.category ?? 'fallback',
    confidence: clamp01(confidence),
    reason: String(reason ?? '').slice(0, 200),
    fallback: clip_id === catalog.fallback_clip_id,
    layer,
    latency_ms: Math.max(0, Math.round(performance.now() - t0)),
  };
}

function withTimeout(promise, ms) {
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(`zaman aşımı (${ms} ms)`)), ms);
  });
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer));
}

/**
 * @param {string} query
 * @param {{catalog: object, llm: (q: string, catalog: object) => Promise<{clip_id, confidence, reason}>, timeoutMs?: number}} opts
 */
export async function decide(query, { catalog, llm, timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  const t0 = performance.now();
  const ids = new Set(catalog.clips.map((c) => c.clip_id));
  const fallback = (reason) =>
    respond(catalog, { clip_id: catalog.fallback_clip_id, confidence: 0, reason, layer: 'fallback' }, t0);

  // Aşama 1: deterministik
  if (typeof query !== 'string' || query.trim() === '') return fallback('Boş soru');
  const q = query.trim();
  if (q.length > MAX_QUERY_CHARS) return fallback(`Soru ${MAX_QUERY_CHARS} karakterden uzun`);
  if (isInjection(q)) return fallback('Saldırı / prompt injection kalıbı yakalandı');

  // Akor koruması (SPEC §3): soruda akor varsa yalnızca o akorun klibi (veya akorsuz bir klip) seçilebilir.
  const chords = parseChords(q);
  const chordOf = new Map(catalog.clips.map((c) => [c.clip_id, c.chord]));
  const chordOk = (id) => !chordOf.get(id) || chords.length === 0 || chords.includes(chordOf.get(id));
  const mismatch = (id) => fallback(`Akor uyuşmazlığı: soru ${chords.join('/')}, klip ${chordOf.get(id)}`);

  if (chords.length === 1) {
    const hit = catalog.clips.find((c) => c.chord === chords[0]);
    if (hit) return respond(catalog, { clip_id: hit.clip_id, confidence: 0.95, reason: `Akor: ${chords[0]}`, layer: 'keyword' }, t0);
  }
  const kw = keywordMatch(q, catalog);
  if (kw) return chordOk(kw.clip_id) ? respond(catalog, { ...kw, layer: 'keyword' }, t0) : mismatch(kw.clip_id);

  // Aşama 2: LLM seçici (yalnızca katalogdan seçer)
  let out;
  try {
    out = await withTimeout(Promise.resolve().then(() => llm(q, catalog)), timeoutMs);
  } catch (e) {
    return fallback(`LLM hatası: ${e?.message ?? 'bilinmiyor'}`);
  }
  if (!out || !ids.has(out.clip_id)) return fallback('LLM katalog dışı ID döndürdü');
  if (out.clip_id === catalog.fallback_clip_id) return fallback(out.reason || 'LLM uygun klip bulamadı');
  if (!chordOk(out.clip_id)) return mismatch(out.clip_id);
  return respond(catalog, { clip_id: out.clip_id, confidence: out.confidence, reason: out.reason, layer: 'llm' }, t0);
}
