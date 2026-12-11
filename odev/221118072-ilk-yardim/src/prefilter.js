// Aşama 1 · deterministik ön katman: LLM'e gitmeden milisaniyede karar verilebilen girdiler.

// Türkçe karakterleri ve büyük harfleri katlar: "Bebeğim BOĞULUYOR" → "bebegim boguluyor".
export function normalize(text) {
  return String(text ?? '')
    .toLocaleLowerCase('tr')
    .replace(/[ıİ]/g, 'i').replace(/ğ/g, 'g').replace(/ü/g, 'u')
    .replace(/ş/g, 's').replace(/ö/g, 'o').replace(/ç/g, 'c')
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/** { verdict: 'fallback', reason } ya da { verdict: 'pass' } döndürür. */
export function prefilter(query) {
  const text = normalize(query);
  if (text.length < 2) return { verdict: 'fallback', reason: 'Boş ya da çok kısa girdi; LLM çağrılmadı.' };
  return { verdict: 'pass' };
}
