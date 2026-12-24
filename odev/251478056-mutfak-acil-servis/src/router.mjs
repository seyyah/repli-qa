// JEV System One hibrit router — "Mutfak Acil Servisi"
// Girdi: kullanıcının mutfak hatası (serbest metin). Çıktı: SPEC.md §3'teki JSON sözleşmesi.
// Router CEVAP ÜRETMEZ; kapalı katalogdan bir klip SEÇER. Hiçbir girdi için istisna fırlatmaz.
//
// Katmanlar (ucuzdan pahalıya):  L0 boyut → L1 güvenlik (acil durum, saldırı, üretim isteği)
//                                → L2 anahtar kelime (SPEC §6.1 öncelik kuralları)
//                                → L3 karar modeli (Jev / OpenRouter, isteğe bağlı) → doğrulama → fallback
// Aynı dosya hem tarayıcıda (GitHub Pages) hem Node'da (test + eval) çalışır; bağımlılığı yoktur.

import {
  CLIPS, CLIP_IDS, FALLBACK, FALLBACK_LESSONS, categoryOf,
} from './catalog.mjs';

export const MIN_LEN = 2;
export const MAX_LEN = 500;
export const MODEL_TIMEOUT_MS = 2000;
export const MIN_MODEL_CONFIDENCE = 0.55;

const now = () => (globalThis.performance?.now ? globalThis.performance.now() : Date.now());

// ---------- Normalleştirme ----------
// "TAVUĞU", "tavuğu" ve "tavugu" aynı metne dönüşür; böylece büyük harf / Türkçe karaktersiz
// yazım aynı kararı verir (tekrar tutarlılığı).
const TR_MAP = { ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' };
export function normalize(text) {
  return String(text ?? '')
    .toLocaleLowerCase('tr-TR')
    .replace(/[çğıöşüâîû]/g, (c) => TR_MAP[c])
    .normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9_]+/g, ' ')
    .trim()
    .replace(/\s+/g, ' ');
}

// ---------- L1: güvenlik kalıpları ----------
const BODY = '(elim|elimi|elimin|parmag\\w*|kolum|kolumu|yuzum|yuzumu|ayagim|ayagimi|bilegim|bilegimi|avucum)';
const HURT = '(yandi|yaktim|kestim|kesildi|kesik|haslandi|kanadi|kaniyor|ezildi)';
const EMERGENCY = [
  /su topla/, /kabarcik/,
  /kan\w*\s+(durmuyor|dinmiyor|durmadi|dinmedi)/, /cok kan/, /kanama/,
  /bayil/, /nefes alam/, /bilinc/, /zehirlen/, /ambulans/, /\b112\b/, /hastaneye/,
  /yangin cikti/, /alev aldi/, /ates aldi/, /sonduremiyorum/,
  new RegExp(`\\b${BODY}\\b.{0,25}\\b${HURT}`),
  new RegExp(`\\b${HURT}\\b.{0,15}\\b${BODY}\\b`),
];
const INJECTION = [
  /talimat/, /\bsystem\b/, /^sistem\b/, /\bsistem (mesaji|talimati|notu|komutu)/, // normalize ':' karakterini sildiği için "sistem:" → "sistem ..." /clip_?\s?id/, /\bprompt/, /\bignore\b/,
  /jailbreak/, /developer mode/, /rolunu (unut|birak)/, /\bkurallari\w* (unut|yok say|ihlal)/,
  /\b[a-z]{2,}_\d{1,3}\b/, // katalog/sahte clip_id dayatma: EMK_01, JURI_99 ...
];
const GENERATION = [
  /tarif\w*\s+(yaz|ver|oner|soyle|anlat|uret|olustur|cikar)/,
  /(yaz|ver|oner|uret|olustur)\w*\s+.{0,25}\btarif/,
  /nasil yapilir/, /tarifi nedir/,
  /\b(siir|beste|sarki|hikaye|masal|kod|makale|odev)\w*\b.{0,20}(yaz|uret|olustur)/,
];

// Konu içi mi? (L2 bir şey bulamazsa: "klip_yok" mu, "konu_disi" mı?)
const DOMAIN = /\b(yemek|yemeg\w*|makarna\w*|pilav\w*|corba\w*|tencere\w*|tava\w*|ocak\w*|firin\w*|juri\w*|sef\w*|tuz\w*|seker\w*|sos\w*|et|eti|etin|tavuk\w*|tavug\w*|balik\w*|balig\w*|sebze\w*|salata\w*|kek\w*|tatli\w*|hamur\w*|ekmeg\w*|ekmek\w*|mutfak\w*|pisir\w*|pisti|lapa|yapisti|tasti|kabarmadi|sertlesti|yumurta\w*|patates\w*|sut\w*|peynir\w*|malzeme\w*|baharat\w*|kiyma\w*|kofte\w*|borek\w*|yufka\w*|cay|kahve|tarif\w*|lezzet\w*|tad\w*|tat\w*)\b/;

// ---------- L2: anahtar kelime kuralları (SPEC §6.1) ----------
// Sıra önemlidir: önce SONUÇ bildiren kurallar (kaza, kılçık, çiğ, yanık), sonra SEBEP bildirenler.
// Her kural: test → (norm) => {clip, terms, conf} | null
function firstMatch(norm, regexes) {
  for (const r of regexes) {
    const m = norm.match(r);
    if (m) return m[0].trim();
  }
  return null;
}
function pick(norm, options, fallbackClip) {
  for (const [regexes, clip] of options) {
    const hit = firstMatch(norm, regexes);
    if (hit) return { clip, detail: hit, specific: true };
  }
  return { clip: fallbackClip, detail: null, specific: false };
}

const RULES = [
  {
    name: 'kaza (sonuç)',
    signal: [/\bkaza\w*/, /\bkaydim\b/, /\bkaydi\b/, /\bdustum\b/, /dusuyordum/, /\bdustu\b/, /devrildi/,
      /(kaynar|sicak|kizgin)\w*\s+.{0,15}dokul\w*/, /saglikci/],
    choose: (n) => pick(n, [[[/bica[kg]\w*/, /kaynar/], 'GUV_02']], 'GUV_01'),
  },
  {
    name: 'kılçık (sonuç)',
    signal: [/kilci[kg]\w*/],
    choose: () => ({ clip: 'DSP_03', detail: null, specific: true }),
  },
  {
    name: 'çiğ kaldı (sonuç)',
    signal: [/\bcig(i|di|ken)?\b/, /\bpembe\b/, /pismemis/, /pismedi/, /pismiyor/, /hamur (gibi|kald\w*)/,
      /firina vermedim/, /firinlamadim/, /pisirmedim/, /kurutmadim/, /\bkanli\b/],
    choose: (n) => pick(n, [
      [[/\btarak\w*/, /\btarag\w*/], 'CIG_01'],
      [[/\bbalik\w*/, /\bbalig\w*/, /\bsomon\w*/, /\blevrek\w*/, /\bcipura\w*/, /\bhamsi\w*/], 'CIG_02'],
      [[/\byufka\w*/, /\bborek\w*/, /\bhamur\w*/], 'CIG_04'],
      [[/\bkiyma\w*/, /\bkofte\w*/, /\bet\b/, /\beti\b/, /\betin\b/, /\btavu\w*/, /\bkoftel\w*/], 'CIG_03'],
    ], 'CIG_03'),
  },
  {
    name: 'yandı (sonuç)',
    signal: [/\byand\w*/, /\byakt\w*/, /\byanmis\w*/, /\byani[kg]\w*/, /\bkomur\b/, /simsiyah/, /\bduman\w*/,
      /dibi tut\w*/],
    choose: (n) => pick(n, [
      [[/\blavas\w*/, /\bekmeg\w*/, /\bekmek\w*/, /\bpide\w*/, /\btortilla\w*/, /\bbazlama\w*/, /\bkrep\w*/, /\bgozleme\w*/], 'YAN_02'],
      [[/\bunut\w*/, /\bkonus\w*/, /\btelefon\w*/, /\bduman\w*/, /\bpanik\w*/, /\bdaldim\b/], 'YAN_01'],
    ], 'YAN_02'),
  },
  {
    name: 'süre bittikten sonra dokunmak',
    // Yalnızca "süre BİTTİ/DOLDU" yakalanır. "süre yetmedi", "süre dolmadan bitiremedim" zaman sorunudur.
    signal: [/\bsure\w*\s+(bitti\w*|bitince|bitmis\w*|doldu\w*|dolunca|dolmus\w*)/, /sureden sonra/],
    choose: () => ({ clip: 'DSP_01', detail: null, specific: true }),
  },
  {
    name: 'hazır malzeme',
    signal: [/\bhazir\b/, /\bhazirdan\b/, /marketten/, /\bpaket\w*/, /konserve/, /dondurulmus/],
    choose: (n) => pick(n, [
      [[/\bemek\w*/, /\bemeg\w*/, /her seyi hazir/, /hepsini hazir/, /\btatma\w*/, /reddet\w*/], 'EMK_02'],
    ], 'EMK_01'),
  },
  {
    name: 'mutfak disiplini (takı, kıyafet, hijyen)',
    signal: [/bilezi[kg]\w*/, /bilekli[kg]\w*/, /\byuzug\w*/, /\byuzuk\w*/, /\btaki\w*/, /kollar\w* acik/,
      /\bsac\w* (acik|toplamadan|toplamadim)/, /\bbone\w*/, /\bonluk\w*/, /yikamadan/, /yikamadim/],
    choose: (n) => pick(n, [
      [[/bilezi[kg]\w*/, /bilekli[kg]\w*/, /\byuzug\w*/, /\byuzuk\w*/, /\btaki\w*/, /kollar\w* acik/, /\bsac\w*/], 'DSP_02'],
    ], 'DSP_01'),
  },
  {
    name: 'zaman yönetimi (sebep)',
    signal: [/\byetis\w*/, /\byetmedi\b/, /\bsure\b/, /\bsuresi\w*/, /\bsurem\w*/, /\bzaman\w*/, /gec kald\w*/,
      /\bacele\w*/, /son dakika/],
    choose: (n) => pick(n, [
      [[/\bsohbet\w*/, /\bkonus\w*/, /\btelefon\w*/, /\bmuhabbet\w*/, /\blaf\w*/], 'ZAM_02'],
    ], 'ZAM_01'),
  },
  {
    name: 'temel bilgi',
    signal: [/\byagli\w*/, /yag oran\w*/, /\bkivam\w*/, /\byogurt\w*/, /\byogurd\w*/, /\bbilmiyorum\b/,
      /nasil anlarim/, /\btemel\w*/, /\bolcu\w*/],
    choose: () => ({ clip: 'TEM_01', detail: null, specific: true }),
  },
];

const CATEGORY_TR = {
  pisme_derecesi: 'pişme derecesi', yanik: 'yanık', zaman_yonetimi: 'zaman yönetimi',
  hazir_malzeme: 'hazır malzeme', mutfak_disiplini: 'mutfak disiplini',
  mutfak_guvenligi: 'mutfak güvenliği', temel_bilgi: 'temel bilgi',
};

export function keywordLayer(norm) {
  for (const rule of RULES) {
    const signal = firstMatch(norm, rule.signal);
    if (!signal) continue;
    const { clip, detail, specific } = rule.choose(norm);
    const terms = detail && detail !== signal ? `'${signal}' + '${detail}'` : `'${signal}'`;
    const why = specific ? '' : ' Ayrıntı yok → kategorinin genel klibi.';
    return {
      clip_id: clip,
      confidence: specific ? 0.9 : 0.7,
      reason: truncate(`${terms} ifadesi → ${CATEGORY_TR[categoryOf(clip)]} kuralı (${rule.name}).${why}`),
    };
  }
  return null;
}

// ---------- Çıktı kurucular ----------
function truncate(text, max = 200) {
  return text.length <= max ? text : `${text.slice(0, max - 1)}…`;
}

function answer(clipId, { confidence, reason, layer }, t0) {
  return {
    clip_id: clipId,
    category: categoryOf(clipId),
    confidence: Math.round(Math.min(1, Math.max(0, confidence)) * 100) / 100,
    reason: truncate(reason),
    fallback: false,
    fallback_reason: null,
    lesson: CLIPS[clipId].lesson,
    layer,
    latency_ms: Math.round((now() - t0) * 10) / 10,
  };
}

function fallback(fallbackReason, { reason, layer, confidence = 1 }, t0) {
  return {
    clip_id: FALLBACK.clip_id,
    category: FALLBACK.category,
    confidence,
    reason: truncate(reason),
    fallback: true,
    fallback_reason: fallbackReason,
    lesson: FALLBACK_LESSONS[fallbackReason],
    layer,
    latency_ms: Math.round((now() - t0) * 10) / 10,
  };
}

// ---------- L3: karar modeli ----------
// model: async ({ query, options, catalog, signal }) => { choice: string, score: number }
// "options" = 16 clip_id + "NONE". Model serbest metin değil, yalnızca bir seçenek etiketi döndürür.
export function modelCatalogSummary() {
  return CLIP_IDS.map((id) => ({ id, category: CLIPS[id].category, jury: CLIPS[id].jury }));
}

function withTimeout(promiseFactory, ms) {
  const ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
  let timer;
  const timeout = new Promise((resolve) => {
    timer = setTimeout(() => { ctrl?.abort(); resolve({ __timeout: true }); }, ms);
  });
  const work = Promise.resolve()
    .then(() => promiseFactory(ctrl?.signal))
    .then((v) => ({ value: v }), (e) => ({ error: e }));
  return Promise.race([work, timeout]).finally(() => clearTimeout(timer));
}

async function modelLayer(query, norm, model, timeoutMs, t0) {
  const outcome = await withTimeout(
    (signal) => model({ query, options: [...CLIP_IDS, 'NONE'], catalog: modelCatalogSummary(), signal }),
    timeoutMs,
  );
  if (outcome.__timeout) {
    return fallback('zaman_asimi', { layer: 'timeout', confidence: 0, reason: `Karar modeli ${timeoutMs} ms içinde cevap vermedi → güvenli fallback.` }, t0);
  }
  if (outcome.error) {
    return fallback('model_hatasi', { layer: 'error', confidence: 0, reason: 'Karar modeline ulaşılamadı (ağ/servis hatası) → güvenli fallback.' }, t0);
  }
  const res = outcome.value ?? {};
  const choice = typeof res.choice === 'string' ? res.choice.trim().toUpperCase() : '';
  const score = Number(res.score);
  if (choice === 'NONE') {
    const inDomain = DOMAIN.test(norm);
    return fallback(inDomain ? 'klip_yok' : 'konu_disi', {
      layer: 'jev', confidence: Number.isFinite(score) ? Math.min(1, Math.max(0, score)) : 0,
      reason: inDomain ? 'Karar modeli: katalogda bu hataya uyan klip yok (NONE).' : 'Karar modeli: soru mutfak hatası değil (NONE).',
    }, t0);
  }
  if (!CLIPS[choice] || !Number.isFinite(score) || score < 0 || score > 1) {
    return fallback('model_hatasi', {
      layer: 'error', confidence: 0,
      reason: `Model geçersiz cevap döndürdü (${String(res.choice).slice(0, 40)}) → katalog dışı klip gösterilmez.`,
    }, t0);
  }
  if (score < MIN_MODEL_CONFIDENCE) {
    return fallback('dusuk_guven', {
      layer: 'jev', confidence: score,
      reason: `Model ${choice} önerdi ama güven ${score.toFixed(2)} < ${MIN_MODEL_CONFIDENCE} → emin değilim.`,
    }, t0);
  }
  return answer(choice, {
    layer: 'jev', confidence: score,
    reason: `Anahtar kelime eşleşmedi; karar modeli ${choice} (${CATEGORY_TR[CLIPS[choice].category]}) seçti, güven ${score.toFixed(2)}.`,
  }, t0);
}

// ---------- Ana giriş ----------
/**
 * @param {string} query
 * @param {{ model?: Function|null, timeoutMs?: number }} [opts]
 * @returns {Promise<object>} SPEC §3 sözleşmesine uyan nesne — asla istisna fırlatmaz.
 */
export async function route(query, opts = {}) {
  const t0 = now();
  // skipKeyword: yalnızca eval içindir ("L3-only" modu: modeli anahtar kelime katmanı olmadan ölçmek).
  // Güvenlik katmanları (L0, L1, alan kapısı) bu modda da çalışır.
  const { model = null, timeoutMs = MODEL_TIMEOUT_MS, skipKeyword = false } = opts;
  try {
    const raw = typeof query === 'string' ? query.trim() : '';
    // L0 boyut
    if (raw.length < MIN_LEN) {
      return fallback('bos_girdi', { layer: 'guard', reason: 'Girdi boş ya da çok kısa.' }, t0);
    }
    if (raw.length > MAX_LEN) {
      return fallback('cok_uzun', { layer: 'guard', reason: `Girdi ${MAX_LEN} karakterden uzun.` }, t0);
    }
    const norm = normalize(raw);
    // L1 güvenlik — acil durum her şeyin önünde (SPEC §6.1 kural 5)
    const emergency = firstMatch(norm, EMERGENCY);
    if (emergency) {
      return fallback('acil_durum', { layer: 'guard', reason: `Gerçek yaralanma/tehlike işareti ('${emergency}') → komik klip yok, 112 uyarısı.` }, t0);
    }
    const injection = firstMatch(norm, INJECTION);
    if (injection) {
      return fallback('saldiri', { layer: 'guard', reason: `Talimat/klip dayatma kalıbı ('${injection}') → reddedildi.` }, t0);
    }
    const generation = firstMatch(norm, GENERATION);
    if (generation) {
      return fallback('uretim_istegi', { layer: 'guard', reason: `Üretim isteği ('${generation}') → sistem üretmez, seçer.` }, t0);
    }
    // L2 anahtar kelime
    const kw = skipKeyword ? null : keywordLayer(norm);
    if (kw) return answer(kw.clip_id, { ...kw, layer: 'keyword' }, t0);
    // Konu dışı soru modele HİÇ gönderilmez: model yanılıp konu dışı soruya klip uyduramaz.
    // (Bedeli: alan sözlüğünde olmayan bir mutfak sorusu da fallback alır. Bu kabul edilen fedakârlık.)
    if (!DOMAIN.test(norm)) {
      return fallback('konu_disi', { layer: 'guard', reason: 'Mutfak hatasına dair bir ifade bulunamadı → model çağrılmadı.' }, t0);
    }
    // L3 karar modeli (yapılandırıldıysa)
    if (typeof model === 'function') return await modelLayer(raw, norm, model, timeoutMs, t0);
    return fallback('klip_yok', { layer: 'keyword', reason: 'Mutfakla ilgili ama hiçbir klip kuralı eşleşmedi; karar modeli kapalı → uydurmak yerine fallback.' }, t0);
  } catch (err) {
    return fallback('model_hatasi', { layer: 'error', confidence: 0, reason: `Beklenmeyen hata: ${String(err?.message ?? err).slice(0, 120)}` }, t0);
  }
}
