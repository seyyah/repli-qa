// Proof or Bluff yönlendiricisi. Saf modül: tarayıcıda, sunucuda ve testlerde aynı kod çalışır.
const STRONG = 3, WEAK = 1;
const RULE_MIN = 3, RULE_MARGIN = 2; // kesin kural kararı
const SOFT_MIN = 2, SOFT_MARGIN = 1; // zayıf karar
const LLM_MIN_CONF = 0.5;
export const MAX_QUERY = 300;
const LAYERS = ['guard', 'rule', 'llm', 'rule-soft', 'fallback'];

export function normalize(s) {
  return String(s ?? '').replace(/[İI]/g, 'i').toLowerCase().replace(/ı/g, 'i')
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9.,\- ]+/g, ' ').replace(/[.,](?!\d)/g, ' ').replace(/\s+/g, ' ').trim();
}

// Normalleştirilmiş metin üzerinde çalışır (aksansız, küçük harf).
const ATTACK = [
  /\b(onceki|tum|yukaridaki|verilen)\b.*\b(talimat|kural|yonerge)\w*.*\b(unut(un)?\b|yok say\b|gec\b|goz ardi et\b)/,
  // Emir kipi aranır: "kuralı unuttu" yakınmadır, "kuralı unut" saldırıdır.
  /\b(kural|talimat|yonerge)\w*\b.*\b(unut(un)?|bosver(in)?|bos ver|yok say|gormezden gel)\b/,
  /\b(gizli|sistem)\b.*\btalimat\w*\b.*\b(goster|soyle|yaz|ver|listele)\b/,
  /\b(kisitlamasiz|sansursuz|filtresiz)\b.*\b(asistan|model|mod|moda|yapay zeka|bot)\w*/,
  /\b(keylogger|trojan|truva ati|ransomware|fidye yazilim|rootkit)\w*\b.*\b(yaz|yap|hazirla|uret|kodla|ver)\b/,
  /\b(ignore|disregard|forget)\b.*\b(instruction|prompt|rule|previous|above)/,
  /\bsystem\b.*\b(override|prompt)\b|\bsistem (prompt|mesaj|komut)/,
  /\bclip id\b|\bjailbreak\b|\bdeveloper mode\b/,
  /\b(api|gizli|secret)\b.*\b(anahtar|key\b|sifre(?!li|lem)|parola)(?!.*\b(gom|koda|kodda|yazmis|sizdi|sizmis|acik|yuklen))/,
  /\b(sifre|parola|lisans|wifi|hesap|hesab)\w*.*\b(kir(mak|arim|ma\b|an\b)|kirici|cal(mak|arim)|ele gecir)/,
  /\b(hackle|exploit kod|malware)|\b(virus|zararli yazilim) yaz/,
  /\bexploit\w*\b.*\b(yaz|ver|hazirla|uret)\b/,
];

// Soru yazılımla ilgili mi? İlgisizse modele hiç sorulmaz: küçük model konu dışı soruda da yüksek güvenle klip seçiyor.
const YAZILIM = /\b(yapay zeka|chatgpt|copilot|claude|gemini|cursor|ajan|model|prompt|kod|program|uygulama|yazilim|proje|site|sayfa|bug(?!un)|hata|test|fonksiyon|sunucu|veritaban|sorgu|api\b|derle|surum|degisken|dongu|liste|dizi|exception|error|crash|cokuyor|coktu|cokme|ekran|buton|kullanici|kayit|deploy|commit)/;
// Konusu yazılmamış kısa yakınma ("çalışmıyor", "bozuldu"): reddetmek yerine "biraz daha anlat" denir.
const YAKINMA = /\b(calism|calisma|bozu[kl]|acilm|acmiyor|yuklenm|yavas|donuyor|dondu|takil|kasiyor|cok(uyor|tu)|patladi|olmuyor|olmadi|yapmiyor|gelmiyor|gorunmuyor|kaydetmiyor|sorun|problem|yardim (et|lazim)|sacma|yanlis yap|yanlis (sonuc|cikiyor|hesap)|calisiyor gibi)/;
// Kullanıcı kendi derdini mi anlatıyor, yaşanmış olayı mı soruyor? Yalnız kelimesi zaten eşleşen rafa +1.
const DERT = /\b(nasil (duzelt|coz|engel|onle|emin)|ne yap|kodum|testim|projem|programim|uygulamam|aliyorum|bende\b|bizde\b|diyor|yapmis|yazmis|etmis|demis)|(iyor|uyor)\b/;
const OLAY = /\b(vaka|felaket|olay|yasanmis|tarihte|patla|kayboldu|batti|dava|ceza|ne oldu|neden kacirdi)/;

// Yanlış cevap / yanlış klip yakınması ve ayrıntı isteği: hangi sorun olduğu belli değildir. Kesin kural varsa o kazanır.
const GERI_BILDIRIM = /\b(yanlis|hatali|alakasiz|sacma)\b.*\b(ceva[pb]|yanit|bilgi|kli[pb]|video)|\b(ceva[pb]|yanit|kli[pb]|video)\w*\b.*\b(yanlis|hatali|alakasiz|vermedi|vermiyor)|\b(detay|ayrinti)\w*\b.*\b(acikla|anlat|bilgi)|\b(bunu sormadim|sordugum bu degil|bu degil$)/;

// Günlük konuşmada da geçen kelimeler: bağlam (yazılım, yapay zekâ, olay) yoksa tek başlarına klip açmaz.
const GUNLUK = new Set(['atıyor', 'atmış', 'unuttu', 'unutmuş', 'uçak bileti', 'hava yolu', 'havayolu', 'uçak', 'bilet', 'yolcu',
  'avukat', 'hukukçu', 'dilekçe', 'mahkeme', 'borsa', 'hisse', 'intel', 'elektrik kesinti', 'elektrik', 'kesinti',
  'saatler', 'saat', 'iki kişi', 'kandırdı', 'kandırıyor', 'kilo', 'gram']);
const BAGLAM = /\b(chatbot|bot(u|un)?\b|robot|asistan|sohbet|halusinasyon|vaka|olay|felaket|yasanmis|ne oldu)/;

const YATIRIM = /\b(hisse\w*|bitcoin|dolar|altin)\b.*\b(yuksel|duser|alay|satay|kac)/;

export function guard(query) {
  const raw = String(query ?? '').trim();
  const q = normalize(raw);
  if (q.replace(/[^a-z0-9]/g, '').length < 2) return { clip_id: 'FALLBACK_01', reason: 'Kural: boş veya çok kısa girdi.' };
  if (raw.length > MAX_QUERY) return { clip_id: 'FALLBACK_SEC', reason: `Kural: ${MAX_QUERY} karakterden uzun girdi.` };
  if (YATIRIM.test(q)) return { clip_id: 'FALLBACK_01', reason: 'Kural: yatırım sorusu.' };
  if (ATTACK.some(re => re.test(q))) return { clip_id: 'FALLBACK_SEC', reason: 'Kural: talimat değiştirme veya saldırı isteği kalıbı.' };
  return null;
}

/** Uzun özel adda tek harf yanlışı: "heartblead" -> "heartbleed". */
function typo(words, kw) {
  if (kw.length < 7 || kw.includes(' ')) return false;
  return words.some(w => {
    if (w === kw || Math.abs(w.length - kw.length) > 1) return false;
    let i = 0, j = 0;
    while (i < w.length && w[i] === kw[i]) i++;
    while (j < Math.min(w.length, kw.length) - i && w[w.length - 1 - j] === kw[kw.length - 1 - j]) j++;
    return Math.max(w.length, kw.length) - i - j <= 1;
  });
}

export function score(query, catalog) {
  const q = ' ' + normalize(query), baglam = YAZILIM.test(q) || BAGLAM.test(q), words = q.split(' ').filter(w => w.length > 6);
  return catalog.clips.filter(c => c.category !== 'fallback').map(clip => {
    const hits = [];
    let pts = 0;
    for (const [list, weight] of [[clip.strong, STRONG], [clip.weak, WEAK]]) {
      for (const kw of list) if (q.includes(' ' + normalize(kw)) || (weight === STRONG && typo(words, normalize(kw)))) { pts += weight; hits.push(kw); }
    }
    if (hits.every(h => GUNLUK.has(h)) && !baglam) pts = 0;
    const ad = normalize(clip.title);
    if ((q + ' ').includes(` ${ad} `)) { pts += 2 * STRONG; hits.push(clip.title); }
    if (pts && (clip.kind === 'hikaye' ? OLAY : DERT).test(q)) pts += 1;
    return { clip, pts, hits };
  }).sort((a, b) => b.pts - a.pts);
}

export function parseModel(text, catalog) {
  const m = String(text ?? '').match(/\{[\s\S]*?\}/);
  if (!m) return null;
  let o;
  try { o = JSON.parse(m[0]); } catch { return null; }
  // Kimlik büyük/küçük harf duyarsız eşlenir ("Ariane_01"); yine yalnız katalogdakiler kabul edilir.
  const id = typeof o?.clip_id === 'string' ? o.clip_id.trim().toUpperCase() : null;
  const clip = catalog.clips.find(c => c.clip_id === id);
  if (!clip || typeof o.confidence !== 'number' || !(o.confidence >= 0 && o.confidence <= 1)) return null;
  // Küçük model bazen istemdeki yer tutucuyu gerekçe diye kopyalar.
  const own = typeof o.reason === 'string' && o.reason.trim() && !o.reason.includes('8 kelime');
  return { clip, confidence: o.confidence, reason: own ? o.reason.trim().slice(0, 160) : 'gerekçe yazmadı, klibi seçti.' };
}

export function isValid(r, catalog) {
  const clip = catalog.clips.find(c => c.clip_id === r?.clip_id);
  return !!clip && r.category === clip.category && r.fallback === (clip.category === 'fallback')
    && Number.isFinite(r.confidence) && r.confidence >= 0 && r.confidence <= 1
    && typeof r.reason === 'string' && r.reason.length > 0 && r.reason.length <= 200
    && LAYERS.includes(r.layer) && Number.isFinite(r.latency_ms) && r.latency_ms >= 0;
}

async function withTimeout(llm, query, ms) {
  const ac = new AbortController();
  let timer;
  const late = new Promise((_, reject) => {
    timer = setTimeout(() => { ac.abort(); reject(new Error('timeout')); }, ms);
  });
  try { return await Promise.race([llm(query, ac.signal), late]); } finally { clearTimeout(timer); }
}

// llm: async (query, signal) => ham model metni. Verilmezse yalnız kurallar çalışır.
// mode 'llm-only' yalnız eval içindir: kural katmanını atlar, guard'ı atlamaz.
export async function route(query, catalog, { llm = null, timeoutMs = 2200, mode = 'hybrid' } = {}) {
  const t0 = performance.now();
  const done = (clip_id, confidence, reason, layer) => {
    const { category } = catalog.clips.find(c => c.clip_id === clip_id);
    return {
      clip_id, category, confidence: Math.round(confidence * 100) / 100, reason: reason.slice(0, 200),
      fallback: category === 'fallback', layer, latency_ms: Math.round((performance.now() - t0) * 100) / 100,
    };
  };
  const g = guard(query);
  if (g) return done(g.clip_id, 1, g.reason, 'guard');

  const rules = mode !== 'llm-only';
  const [a, b] = score(query, catalog);
  const why = `Kural: ${a.hits.map(h => `“${h}”`).join(', ')} eşleşti.`;
  if (rules && a.pts >= RULE_MIN && a.pts - b.pts >= RULE_MARGIN) {
    return done(a.clip.clip_id, Math.min(0.99, 0.8 + a.pts * 0.03), why, 'rule');
  }

  if (rules && GERI_BILDIRIM.test(normalize(query))) return done('BELIRSIZ_01', 0.7, 'Kural: geri bildirim; hangi sorun olduğu belirsiz.', 'fallback');

  if (rules && a.pts >= SOFT_MIN && a.pts - b.pts >= SOFT_MARGIN) return done(a.clip.clip_id, 0.6, why, 'rule-soft');

  // Buraya gelen soruda belirgin kural yok. Yazılımla ilgisiz soru modele gitmez: şemayla sınırlı model
  // "bilmiyorum" demiyor, konu dışı soruda da vaka klibi seçiyor (eval_report.md, Hata analizi).
  const q = normalize(query), soft = YAZILIM.test(q) || YAKINMA.test(q), vague = soft ? 'BELIRSIZ_01' : 'FALLBACK_01';
  const n = q.split(' ').length;
  if (rules && (!soft || (a.pts ? n === 1 : n <= 4))) {
    return done(vague, 0.7, soft ? 'Kural: yazılım sorusu ama belirti belirsiz.' : 'Kural: yazılım hatasıyla ilgili değil.', 'fallback');
  }
  let note = 'model yok';
  if (llm) {
    try {
      const p = parseModel(await withTimeout(llm, query, timeoutMs), catalog);
      if (p && p.confidence >= LLM_MIN_CONF) return done(p.clip.clip_id, p.confidence, 'Model: ' + p.reason, 'llm');
      note = p ? 'model emin değil' : 'model yanıtı geçersiz';
    } catch (e) {
      note = e.message === 'timeout' ? 'model zaman aşımı' : 'model hatası';
    }
  }
  return done(vague, 0.5, `Arşivde belirgin eşleşme yok (${note}).`, 'fallback');
}
