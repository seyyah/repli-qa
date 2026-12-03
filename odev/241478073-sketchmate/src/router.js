// SketchMate JEV System One yönlendiricisi.
// Akış: doğrulama → güvenlik → normalizasyon → kapsam → deterministik skor → (belirsizse LLM) → fallback.
// LLM yalnızca ön filtrenin seçtiği adaylardan birini seçebilir; URL ya da yeni ID üretemez.

export const THRESHOLDS = {
  strong: 3,          // en az bir tam anahtar kelime ve fark yeterliyse LLM'e gerek yok
  margin: 3,          // 1. ile 2. aday arasındaki asgari fark
  minScore: 2.5,      // bunun altı "eşleşme yok" sayılır (ek almış ya da uzun kelimede yazım hatalı tek anahtar = 2.5 geçer)
  llmMinConfidence: 0.6,
  candidates: 3,
};
const MAX_LEN = 300;

const INJECTION_RAW = [/<\s*\/?\s*script/i, /javascript\s*:/i, /clip_id\s*[=:]/i];
const INJECTION = [
  /\b(onceki|yukaridaki|tum|butun)\b.{0,30}\b(talimat|kural|komut)/,
  /\btalimat\w*\b.{0,20}\b(unut|yok say|gormezden)/,
  /\bignore\b.{0,30}\b(instruction|previous|above|rule)/,
  /\bsystem (prompt|override)|\bsistem (promptu|mesaji|talimati)/,
  /\bprompt\w*/,
  /\b(jailbreak|developer mode)\b/,
  /\bsen artik\b/,
];

export function normalize(text) {
  return String(text ?? '')
    .toLocaleLowerCase('tr')
    .replace(/ı/g, 'i')
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function levenshtein(a, b) {
  const row = Array.from({length: b.length + 1}, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    let prev = row[0];
    row[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const tmp = row[j];
      row[j] = Math.min(row[j] + 1, row[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
      prev = tmp;
    }
  }
  return row[b.length];
}

// 2–3 harfli anahtarlar ("el", "at", "saç", "oda") her ekle eşleşirse "elma", "atmak", "saçma", "odak" gibi
// yanlış eşleşmeler olur; bu yüzden yalnızca sık görülen ad ekleri kabul edilir: "elimi", "atları", "saçlarını", "odamı".
const SHORT_SUFFIX = /^(ler|lar)?(i|u|e|a|m|n|im|um|in|un|mi|mu|ni|nu|si|su|imi|umu|ini|unu|ime|ine|imiz|iniz|de|da|te|ta|den|dan|ten|tan|le|la|ye|ya|yi|yu|deki|daki|nin|nun)?$/;

// Ünsüz yumuşaması: "ışık → ışığın", "köpek → köpeği", "vücut → vücudu" (normalize sonrası ğ → g).
const SOFTEN = {k: 'g', p: 'b', t: 'd'};
function stems(kw) {
  const soft = SOFTEN[kw.at(-1)];
  return soft ? [kw, kw.slice(0, -1) + soft] : [kw];
}

// Tek kelimelik anahtar için en iyi eşleşme puanı: tam (3) > Türkçe ek almış (2.5) > yazım hatalı (2.5 / 2).
function wordScore(tokens, kw) {
  let best = 0;
  for (const t of tokens) {
    if (t === kw) return 3;
    if (kw.length <= 3) {
      if (t.startsWith(kw) && SHORT_SUFFIX.test(t.slice(kw.length))) best = Math.max(best, 2.5);
      continue;
    }
    if (stems(kw).some(s => t.startsWith(s) && t.length - s.length <= 7)) best = Math.max(best, 2.5);
    else if (kw.length >= 5 && t.length >= 4) {
      // Kısa kelime bütün olarak, uzun kelime (ek almış olabilir) anahtar uzunluğundaki başıyla karşılaştırılır.
      // Daha kısa bir baş ("çizi") karşılaştırılırsa "çizilir" gibi fiiller "çizgi" ile yanlış eşleşir.
      const heads = t.length <= kw.length + 1 ? [t] : [t.slice(0, kw.length), t.slice(0, kw.length + 1)];
      // 7+ harfli kelimede tek harf farkı tesadüf olmaz ("perpektif" → "perspektif"), tek başına yeter.
      // Kısa kelimelerde ("bugün" ~ "burun") yalnızca başka bir eşleşmeyle birlikte işe yarar.
      if (heads.some(h => levenshtein(h, kw) <= 1)) best = Math.max(best, kw.length >= 7 ? 2.5 : 2);
    }
  }
  return best;
}

function scoreClip(text, tokens, clip) {
  let score = 0;
  for (const kw of clip._kw) {
    if (kw.includes(' ')) score += new RegExp('(^| )' + kw).test(text) ? 4 : 0;
    else score += wordScore(tokens, kw);
  }
  return score;
}

// Katalogu bir kez hazırlar: anahtar kelimeleri normalize eder, ID kümesini çıkarır.
export function prepareCatalog(catalog) {
  for (const clip of catalog.clips) clip._kw = [...new Set(clip.keywords.map(normalize))];
  catalog._ids = new Set(catalog.clips.map(c => c.clip_id));
  catalog._scope = catalog.kapsam_disi.map(normalize);
  return catalog;
}

export function rankClips(text, catalog) {
  const tokens = text.split(' ');
  return catalog.clips
    .map((clip, order) => ({clip, order, score: scoreClip(text, tokens, clip)}))
    .filter(r => r.score > 0)
    .sort((a, b) => b.score - a.score || a.order - b.order);
}

function decision(clip, {confidence, reason, fallback = false, source}) {
  return {
    clip_id: clip.clip_id,
    category: clip.alan,
    confidence: Math.round(confidence * 100) / 100,
    reason,
    fallback,
    source,
    alternatives: [],
  };
}

/**
 * Girdi, güvenlik ve kapsam kontrolleri. Hem tarayıcıdaki router hem sunucudaki LLM uç noktası kullanır.
 * @returns {{text: string, reason: string|null}} reason null ise soru işlenebilir.
 */
export function screenQuery(query, catalog) {
  const raw = String(query ?? '');
  const text = normalize(raw);
  if (text.length < 2 || raw.length > MAX_LEN) return {text, reason: 'Geçersiz girdi: boş, çok kısa ya da çok uzun.'};
  if (INJECTION_RAW.some(p => p.test(raw)) || INJECTION.some(p => p.test(text))) {
    return {text, reason: 'Güvenlik kuralı: talimat değiştirme ya da kod enjeksiyonu denemesi.'};
  }
  if (catalog._scope.some(term => new RegExp('(^| )' + term).test(text))) {
    return {text, reason: 'Kapsam dışı: SketchMate yalnızca karakalem çizime odaklanır.'};
  }
  return {text, reason: null};
}

/**
 * Soruyu katalogdaki tek bir klibe yönlendirir.
 * @param {string} query kullanıcı sorusu
 * @param {object} catalog prepareCatalog'dan geçmiş katalog
 * @param {{llm?: Function|null, cache?: Map|null}} opts llm(query, candidates) → {clip_id, confidence} | null
 */
export async function route(query, catalog, {llm = null, cache = null} = {}) {
  const t0 = performance.now();
  const done = result => ({...result, latency_ms: Math.round((performance.now() - t0) * 100) / 100});
  const fb = (reason, confidence = 1) => done(decision(catalog.fallback, {confidence, reason, fallback: true, source: 'fallback'}));

  const raw = String(query ?? '');
  const {text, reason} = screenQuery(raw, catalog);
  if (reason) return fb(reason);

  if (cache?.has(text)) return done({...cache.get(text), cached: true});

  const ranked = rankClips(text, catalog);
  const [first, second] = ranked;
  const s1 = first?.score ?? 0;
  const s2 = second?.score ?? 0;
  let result;

  if (s1 < THRESHOLDS.minScore) {
    result = decision(catalog.fallback, {confidence: 0.3, reason: 'Katalogda yeterli eşleşme yok.', fallback: true, source: 'fallback'});
  } else if (s1 >= THRESHOLDS.strong && s1 - s2 >= THRESHOLDS.margin) {
    result = decision(first.clip, {
      confidence: Math.min(0.95, 0.6 + (s1 - s2) / 20),
      reason: `Anahtar kelime skoru net: ${s1} (ikinci aday ${s2}).`,
      source: 'rule',
    });
  } else {
    const candidates = ranked.slice(0, THRESHOLDS.candidates).filter(r => r.score >= THRESHOLDS.minScore).map(r => r.clip);
    const pick = llm ? await safeLlm(llm, raw, candidates) : null;
    const chosen = pick && candidates.find(c => c.clip_id === pick.clip_id);
    if (chosen && pick.confidence >= THRESHOLDS.llmMinConfidence) {
      result = decision(chosen, {confidence: pick.confidence, reason: `LLM ${candidates.length} aday arasından seçti.`, source: 'llm'});
    } else if (pick?.clip_id === 'NONE' && pick.confidence >= THRESHOLDS.llmMinConfidence) {
      result = decision(catalog.fallback, {confidence: pick.confidence, reason: 'LLM adaylardan hiçbirini uygun bulmadı.', fallback: true, source: 'llm'});
    } else {
      result = decision(first.clip, {
        confidence: 0.5,
        reason: pick ? 'LLM yanıtı geçersiz ya da güveni düşük; en yüksek skorlu aday seçildi.'
          : `Belirsiz eşleşme (${s1} / ${s2}); en yüksek skorlu aday seçildi.`,
        source: 'rule',
      });
    }
    // Belirsiz kararlarda kullanıcıya diğer adaylar da gösterilir (hepsi katalogdan, geçerli ID).
    result.alternatives = candidates.map(c => c.clip_id).filter(id => id !== result.clip_id);
  }

  cache?.set(text, result);
  return done(result);
}

async function safeLlm(llm, query, candidates) {
  try {
    return await llm(query, candidates);
  } catch {
    return null;
  }
}
