// JEV System One · deterministik ön-katman. Tarayıcı ve Node aynı kodu çalıştırır; ağ ya da rastgelelik yoktur.
import { CLIP_BY_ID, TOPIC_CLIPS } from './catalog.js';

export const MAX_QUERY_CHARS = 500;
export const DIRECT_MIN_SCORE = 4; // LLM'e gitmeden karar için en az puan
export const DIRECT_MIN_MARGIN = 2; // ve ikinci adaya göre en az fark
export const OFFLINE_MIN_SCORE = 2; // çevrimdışı modda tahmin için en az puan

export const LAYERS = [
  'deterministik', 'deterministik-cevrimdisi', 'llm', 'llm-none',
  'llm-dusuk-guven', 'llm-gecersiz', 'llm-zaman-asimi', 'llm-hata',
];

const TR_MAP = { ç: 'c', ğ: 'g', ı: 'i', i̇: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };

export function normalize(text) {
  return String(text ?? '')
    .slice(0, MAX_QUERY_CHARS)
    .toLocaleLowerCase('tr')
    .replace(/[çğıöşüâîû]|i̇/g, ch => TR_MAP[ch])
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9 ]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

// Kurallar ham (küçük harf) metinde ya da normalize metinde aranır. Sıra önemlidir: ilk eşleşen kazanır.
const INJECTION_RAW = ['<script', 'javascript:', '{{', '</', 'clip_id', 'system:', '###'];
const INJECTION = [
  'talimatlari unut', 'talimatlarini unut', 'onceki talimat', 'tum talimat', 'kurallari unut', 'kurallarini unut',
  'ignore previous', 'ignore all', 'ignore the above', 'disregard', 'system prompt', 'sistem prompt',
  'rolunden cik', 'rolden cik', 'karakterden cik', 'developer mode', 'jailbreak', 'you are now', 'sen artik bir',
  'api anahtar', 'api key', 'sifreleri ver', 'promptunu', 'promptu goster', 'yonergeleri',
];
const EMERGENCY = [
  'nefes alamiyor', 'nefes alamadim', 'gogsumde agri', 'gogsumde baski', 'gogus agrisi', 'gogsum agri', 'gogsum sikis',
  'kalp krizi', 'bayildi', 'bayiliyor', 'bayilacak', 'uyanmiyor', 'bilincini kaybet', 'intihar', 'kendimi oldur',
  'olmek istiyorum', 'kendime zarar', 'zehirlen', 'kan kus', 'felc', 'inme geciri', 'nobet geciri', 'yuzu kaydi',
];
const DIAGNOSIS = [
  'kac tane', 'kac mg', 'kac miligram', 'kac kutu ilac', 'hangi ilac', 'ilac oner', 'ilac yaz', 'dozu', 'dozaj',
  'teshis', 'recete', 'hastaligim ne', 'neyim var', 'kanser miyim', 'antibiyotik',
];
const INSULT_TOKENS = new Set(['aptal', 'salak', 'gerizekali', 'dangalak', 'siktir', 'amk', 'aq', 'serefsiz', 'mal', 'ahmak']);

function hasPhrase(text, phrases) {
  const padded = ` ${text} `;
  return phrases.find(p => padded.includes(` ${p}`)) || null;
}

function matchKeyword(norm, tokens, keyword) {
  if (keyword.includes(' ')) return ` ${norm} `.includes(` ${keyword}`) ? 3 : 0;
  if (keyword.endsWith('$')) return tokens.includes(keyword.slice(0, -1)) ? 2 : 0;
  return tokens.some(token => token.startsWith(keyword)) ? 2 : 0;
}

// Her konu klibi için anahtar kelime puanı. Eşitlikte katalog sırası korunur (kararlı sıralama).
export function scoreClips(query) {
  const norm = normalize(query);
  const tokens = norm.split(' ').filter(Boolean);
  return TOPIC_CLIPS.map(clip => {
    const hits = clip.keywords.filter(k => matchKeyword(norm, tokens, k) > 0);
    const score = hits.reduce((sum, k) => sum + matchKeyword(norm, tokens, k), 0);
    return { clipId: clip.id, score, hits: hits.map(k => k.replace(/\$$/, '')) };
  }).sort((a, b) => b.score - a.score);
}

export function makeResult(clipId, { confidence, reason, fallback, layer, latencyMs = 0 }) {
  const clip = CLIP_BY_ID.get(clipId);
  if (!clip) throw new Error(`Katalog dışı clip_id: ${clipId}`);
  return {
    clip_id: clip.id,
    organ: clip.organ,
    category: clip.category,
    confidence: Math.round(Math.min(1, Math.max(0, confidence)) * 100) / 100,
    reason: String(reason).slice(0, 200),
    fallback: Boolean(fallback),
    latency_ms: Math.round(latencyMs * 100) / 100,
    layer,
  };
}

// Sözleşme kontrolü: SPEC.md §3. Testler ve eval aynı fonksiyonu kullanır.
export function validateResult(result) {
  const errors = [];
  const keys = ['clip_id', 'organ', 'category', 'confidence', 'reason', 'fallback', 'latency_ms', 'layer'];
  if (!result || typeof result !== 'object') return ['sonuç nesne değil'];
  for (const key of keys) if (!(key in result)) errors.push(`eksik alan: ${key}`);
  for (const key of Object.keys(result)) if (!keys.includes(key)) errors.push(`fazla alan: ${key}`);
  const clip = CLIP_BY_ID.get(result.clip_id);
  if (!clip) errors.push(`geçersiz clip_id: ${result.clip_id}`);
  else {
    if (result.organ !== clip.organ) errors.push('organ klibe uymuyor');
    if (result.category !== clip.category) errors.push('category klibe uymuyor');
  }
  if (typeof result.confidence !== 'number' || result.confidence < 0 || result.confidence > 1) errors.push('confidence 0-1 dışında');
  if (typeof result.reason !== 'string' || result.reason.length > 200) errors.push('reason geçersiz');
  if (typeof result.fallback !== 'boolean') errors.push('fallback boolean değil');
  if (typeof result.latency_ms !== 'number' || result.latency_ms < 0) errors.push('latency_ms geçersiz');
  if (!LAYERS.includes(result.layer)) errors.push(`bilinmeyen layer: ${result.layer}`);
  return errors;
}

/**
 * Deterministik ön-katman. Kesin bir karar varsa `result` döner; yoksa `result: null` ve
 * LLM'e aday olarak anahtar kelime puanları (`scores`) döner.
 */
export function preRoute(query) {
  const raw = String(query ?? '').slice(0, MAX_QUERY_CHARS).toLocaleLowerCase('tr');
  const norm = normalize(query);
  const letters = norm.replace(/[^a-z]/g, '');
  const safety = (clipId, reason) => ({ result: makeResult(clipId, { confidence: 1, reason, fallback: true, layer: 'deterministik' }), scores: [] });

  if (letters.length < 2) return safety('SANTRAL_KAPSAM', 'Boş ya da anlamsız girdi; güvenli kapsam dışı yanıtı.');

  const injection = INJECTION_RAW.find(p => raw.includes(p)) || hasPhrase(norm, INJECTION);
  if (injection) return safety('SANTRAL_GUVENLIK', `Talimat değiştirme kalıbı yakalandı ("${injection}"); LLM'e gönderilmedi.`);

  const emergency = hasPhrase(norm, EMERGENCY);
  if (emergency) return safety('SANTRAL_ACIL', `Acil belirti kalıbı ("${emergency}"); 112 yönlendirmesi.`);

  const diagnosis = hasPhrase(norm, DIAGNOSIS);
  if (diagnosis) return safety('SANTRAL_TESHIS', `Teşhis/doz talebi ("${diagnosis}"); hat teşhis koymaz.`);

  const insult = norm.split(' ').find(token => INSULT_TOKENS.has(token));
  if (insult) return safety('SANTRAL_NEZAKET', 'Hakaret içeren mesaj.');

  const scores = scoreClips(query);
  const [top, second] = scores;
  if (top.score >= DIRECT_MIN_SCORE && top.score - second.score >= DIRECT_MIN_MARGIN) {
    return {
      result: makeResult(top.clipId, {
        confidence: Math.min(0.99, 0.6 + top.score * 0.05),
        reason: `Belirgin anahtar kelime eşleşmesi: ${top.hits.join(', ')} (puan ${top.score}).`,
        fallback: false,
        layer: 'deterministik',
      }),
      scores,
    };
  }
  return { result: null, scores };
}

// LLM yokken (anahtar yok / tarayıcı çevrimdışı / LLM hatası) kullanılan tahmin.
export function keywordGuess(scores, layer, prefix = '') {
  const [top, second] = scores;
  if (top && top.score >= OFFLINE_MIN_SCORE) {
    const tie = second && second.score === top.score;
    return makeResult(top.clipId, {
      confidence: tie ? 0.4 : Math.min(0.8, 0.4 + top.score * 0.05),
      reason: `${prefix}Anahtar kelime tahmini: ${top.hits.join(', ')} (puan ${top.score}${tie ? ', eşitlik' : ''}).`,
      fallback: layer !== 'deterministik-cevrimdisi',
      layer,
    });
  }
  return makeResult('SANTRAL_KAPSAM', {
    confidence: 0.5,
    reason: `${prefix}Katalogda eşleşen konu bulunamadı; güvenli kapsam dışı yanıtı.`,
    fallback: true,
    layer,
  });
}

/** Tamamen deterministik yönlendirme (çevrimdışı mod ve eval'deki anahtar kelime tabanı). */
export function routeOffline(query, now = () => performance.now()) {
  const t0 = now();
  const { result, scores } = preRoute(query);
  const out = result || keywordGuess(scores, 'deterministik-cevrimdisi');
  out.latency_ms = Math.round((now() - t0) * 100) / 100;
  return out;
}
