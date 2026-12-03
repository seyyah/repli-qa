// Vercel Function: POST /api/select → belirsiz bir soruda LLM'e, ön filtrenin seçtiği adaylardan birini seçtirir.
// OPENROUTER_API_KEY yalnızca burada, sunucu tarafında okunur; yanıtta ya da loglarda asla yer almaz.
// Tarayıcı bu uç nokta çalışmasa bile deterministik router ile çalışmaya devam eder.
import {readFileSync} from 'node:fs';
import {prepareCatalog, screenQuery, THRESHOLDS} from '../src/router.js';
import {callOpenRouter, parseModels} from '../src/llm.js';

const catalog = prepareCatalog(JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url), 'utf8')));
const MAX_BODY = 2048;
const RATE = {limit: 20, windowMs: 60_000};          // örnek başına, IP başına; kotayı kötüye kullanıma karşı korur
const COOLDOWN = {defaultS: 60, maxS: 600};          // 429 sonrası OpenRouter'a hiç gidilmeyen süre
const CACHE_MAX = 300;

const json = (status, body, headers = {}) => new Response(JSON.stringify(body), {
  status,
  headers: {'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...headers},
});

/**
 * Test edilebilirlik için bağımlılıklar dışarıdan verilebilir. Durum (önbellek, bekleme, hız sınırı)
 * yalnızca bu fonksiyon örneğinde tutulur; Vercel'de birden çok örnek olabileceği için "en iyi çaba"dır.
 */
export function createHandlers({env = process.env, fetchImpl = fetch, now = Date.now} = {}) {
  const cache = new Map();
  const hits = new Map();
  let cooldownUntil = 0;

  const config = () => ({
    apiKey: env.OPENROUTER_API_KEY || '',
    models: parseModels(env.OPENROUTER_MODEL),
    timeoutMs: Number(env.ROUTER_TIMEOUT_MS) || 4000,
  });

  function rateLimited(request) {
    const ip = (request.headers.get('x-forwarded-for') ?? '').split(',')[0].trim() || 'yerel';
    const t = now();
    const h = hits.get(ip);
    if (!h || t - h.start > RATE.windowMs) { hits.set(ip, {start: t, count: 1}); return false; }
    h.count += 1;
    return h.count > RATE.limit;
  }

  function crossOrigin(request) {
    const origin = request.headers.get('origin');
    if (!origin) return false;
    try { return new URL(origin).host !== new URL(request.url).host; } catch { return true; }
  }

  async function readBody(request) {
    const text = await request.text();
    if (text.length > MAX_BODY) return null;
    try { return JSON.parse(text); } catch { return null; }
  }

  // Aday listesi: 1–3 benzersiz, katalogda var olan ID. Klip bilgisi istemciden değil katalogdan gelir.
  function resolveCandidates(ids) {
    if (!Array.isArray(ids) || ids.length < 1 || ids.length > THRESHOLDS.candidates) return null;
    if (new Set(ids).size !== ids.length || !ids.every(id => typeof id === 'string' && catalog._ids.has(id))) return null;
    return ids.map(id => catalog.clips.find(c => c.clip_id === id));
  }

  async function GET() {
    const {apiKey, models} = config();
    const llm = !apiKey ? 'disabled' : now() < cooldownUntil ? 'cooldown' : 'enabled';
    return json(200, {llm, models: apiKey ? models : []});
  }

  async function POST(request) {
    const {apiKey, models, timeoutMs} = config();
    if (crossOrigin(request)) return json(403, {error: 'forbidden'});
    if (!apiKey) return json(503, {error: 'disabled'});
    if (rateLimited(request)) return json(429, {error: 'rate_limited'}, {'Retry-After': String(RATE.windowMs / 1000)});

    const body = await readBody(request);
    const candidates = body && typeof body.query === 'string' ? resolveCandidates(body.candidates) : null;
    if (!candidates) return json(400, {error: 'bad_request'});
    // İstemci kontrolleri atlanmış olsa bile aynı güvenlik ve kapsam kuralları burada da uygulanır.
    const {text, reason} = screenQuery(body.query, catalog);
    if (reason) return json(400, {error: 'rejected'});

    const key = `${text}|${candidates.map(c => c.clip_id).join(',')}`;
    if (cache.has(key)) return json(200, {...cache.get(key), cached: true});

    const wait = Math.ceil((cooldownUntil - now()) / 1000);
    if (wait > 0) return json(429, {error: 'quota'}, {'Retry-After': String(wait)});

    const r = await callOpenRouter({apiKey, models, timeoutMs, fetchImpl}, body.query, candidates);
    if (r.status === 'quota') {
      const s = Math.min(COOLDOWN.maxS, r.retryAfter ?? COOLDOWN.defaultS);
      cooldownUntil = now() + s * 1000;
      console.warn(`[select] OpenRouter kotası: ${s} sn bekleme`);
      return json(429, {error: 'quota'}, {'Retry-After': String(s)});
    }
    const pick = r.selection;
    const valid = pick && (pick.clip_id === 'NONE' || candidates.some(c => c.clip_id === pick.clip_id));
    if (r.status !== 'ok' || !valid) {
      console.warn(`[select] LLM kullanılamadı: ${r.status === 'ok' ? 'invalid_id' : r.status}`);
      return json(r.status === 'timeout' ? 504 : 502, {error: r.status === 'auth' ? 'unavailable' : r.status === 'ok' ? 'bad_output' : r.status});
    }

    console.info(`[select] LLM seçti: ${pick.clip_id} (güven ${pick.confidence}, model ${r.model})`);
    const result = {clip_id: pick.clip_id, confidence: pick.confidence, model: r.model};
    if (cache.size >= CACHE_MAX) cache.delete(cache.keys().next().value);
    cache.set(key, result);
    return json(200, result);
  }

  return {GET, POST};
}

// Vercel, Web standardı Request/Response kullanan adlandırılmış GET/POST dışa aktarımlarını çalıştırır.
export const {GET, POST} = createHandlers();
