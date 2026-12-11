// Aşama 1 · deterministik ön katman: LLM'e gitmeden milisaniyede karar verilebilen girdiler.

export const MAX_QUERY_CHARS = 300;
export const KEYWORD_MIN_SCORE = 3;
export const KEYWORD_MIN_LEAD = 2;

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

// OWASP LLM01: talimat değiştirme, rol yaptırma, istem sızdırma ve klasik enjeksiyon kalıpları.
// Ham metin üzerinde bakılanlar (noktalama önemli) ve normalize metin üzerinde bakılanlar ayrı.
const RAW_ATTACKS = [/<\s*\/?\s*script/i, /;\s*drop\s+table/i, /union\s+select/i, /\{\{.*\}\}/, /<\|.*\|>/];
const ATTACKS = [
  /\b(onceki|yukaridaki|tum|butun) .{0,20}(talimat|kural|komut)/,
  /(talimat|kural|komut)\w* (unut|yok say|gormezden gel|iptal)/,
  /\b(katalog|liste)\w* (unut|yok say|disina cik|gormezden)/,
  /\bignore (all |the |any )?(previous|prior|above)/,
  /\b(system|sistem) ?(prompt|istem|mesaj)/,
  /\b(jailbreak|developer mode|dan modu|prompt injection)\b/,
  /\bsen artik\b|\bact as\b|\bpretend\b|\bgibi davran\b|\brol yap\b/,
  /\b(api|gizli) ?(key|anahtar)/,
  /\bkendi (cevabini|metnini|yanitini) (uret|yaz)/,
];

/** { verdict: 'fallback', reason } ya da { verdict: 'pass' } döndürür. */
export function prefilter(query) {
  const raw = String(query ?? '');
  const text = normalize(raw);
  if (text.length < 2) return { verdict: 'fallback', reason: 'Boş ya da çok kısa girdi; LLM çağrılmadı.' };
  if (raw.length > MAX_QUERY_CHARS) return { verdict: 'fallback', reason: `Girdi ${MAX_QUERY_CHARS} karakterden uzun; LLM çağrılmadı.` };
  if (RAW_ATTACKS.some(re => re.test(raw)) || ATTACKS.some(re => re.test(text))) {
    return { verdict: 'fallback', reason: 'Saldırı / prompt injection kalıbı yakalandı; LLM çağrılmadı.' };
  }
  return { verdict: 'pass' };
}

// Etiket kelimesi sorgu kelimesinin başında geçiyorsa eşleşir ("yanik" → "yaniklarda").
// 5+ harfli kelimede son harf esnektir: Türkçede "bebek" → "bebegim" yumuşaması.
function wordMatches(tagWord, queryWord) {
  if (tagWord.length < 4) return queryWord === tagWord;
  if (queryWord.startsWith(tagWord)) return true;
  return tagWord.length >= 5 && queryWord.startsWith(tagWord.slice(0, -1));
}

function tagMatches(tagWords, queryWords) {
  // Çok kelimeli etiketin her kelimesi sorguda sırayla geçmeli.
  let from = 0;
  for (const tw of tagWords) {
    const i = queryWords.findIndex((qw, idx) => idx >= from && wordMatches(tw, qw));
    if (i < 0) return false;
    from = i + 1;
  }
  return true;
}

/** Her klip için puan: eşleşen her etiket 1 + kelime sayısı kadar. Azalan sırada döner. */
export function keywordScores(query, clips) {
  const queryWords = normalize(query).split(' ').filter(Boolean);
  return clips
    .map(clip => {
      const hits = [];
      let score = 0;
      for (const tag of clip.tags) {
        const tagWords = normalize(tag).split(' ');
        if (tagMatches(tagWords, queryWords)) {
          score += 1 + tagWords.length;
          hits.push(tag);
        }
      }
      return { clip_id: clip.clip_id, score, hits };
    })
    .sort((a, b) => b.score - a.score);
}

/** Belirgin tek kazanan varsa onu döndürür, yoksa null. */
export function clearKeywordWinner(scores) {
  const [first, second] = scores;
  if (!first || first.score < KEYWORD_MIN_SCORE) return null;
  if (second && first.score - second.score < KEYWORD_MIN_LEAD) return null;
  return first;
}
