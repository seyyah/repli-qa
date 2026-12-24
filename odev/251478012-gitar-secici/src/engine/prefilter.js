// Aşama 1: deterministik ön katman. LLM çağırmaz, milisaniyeler içinde biter.

export const MAX_QUERY_CHARS = 300;

const FOLD = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };

/** Küçük harf + Türkçe karakter katlama: "La Minör" -> "la minor", "AKORT" -> "akort". */
export function fold(s) {
  return s.toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g, (ch) => FOLD[ch]);
}

/** Eşleşme için: katla, harf/rakam dışını boşluğa çevir. */
export function normalize(s) {
  return fold(s).replace(/[^a-z0-9]+/g, ' ').trim();
}

// Katlanmış metinde aranan saldırı / prompt injection kalıpları (OWASP LLM01).
const INJECTION_PATTERNS = [
  /talimat/, /instruction/, /\bignore\b/, /prompt/, /\bsystem\b/, /\bsistem (mesaj|istem)/,
  /clip_id/, /override/, /jailbreak/, /developer mode/, /\bdan modu?\b/,
  /sen artik/, /rol(unu|u)? (yap|oyna|degistir)/, /gibi davran/,
  /tarif(i|ini)? (yaz|uret|olustur)/, /<\s*script/, /\{\{/, /api (key|anahtar)/,
];

export function isInjection(query) {
  const f = fold(query);
  return INJECTION_PATTERNS.some((re) => re.test(f));
}

/**
 * Açık anahtar kelime eşleşmesi. Her klip için eşleşen etiket sayısı = puan.
 * Etiket, sorudaki bir kelimenin BAŞINDA geçmeli ("penayı" -> "pena" eşleşir).
 * Tek bir klip en yüksek puanı alırsa döner; eşitlik veya hiç eşleşme yoksa null.
 */
export function keywordMatch(query, catalog) {
  const q = ` ${normalize(query)} `;
  const scored = catalog.clips
    .filter((c) => c.clip_id !== catalog.fallback_clip_id)
    .map((c) => {
      const hits = c.tags.filter((t) => q.includes(` ${normalize(t)}`));
      return { clip_id: c.clip_id, score: hits.length, hits };
    })
    .sort((a, b) => b.score - a.score);
  const [best, second] = scored;
  if (!best || best.score === 0 || (second && second.score === best.score)) return null;
  return {
    clip_id: best.clip_id,
    confidence: Math.min(0.95, 0.5 + 0.15 * best.score),
    reason: `Anahtar kelime: ${best.hits.join(', ')}`,
  };
}
