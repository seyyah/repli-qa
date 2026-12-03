// Tarayıcı tarafı LLM istemcisi: API anahtarı görmez, yalnızca kendi sitesindeki /api/select uç noktasını çağırır.
// Uç nokta yoksa, kapalıysa, kotası dolmuşsa ya da hata verirse null döner; router deterministik karar verir.
// Kota/hata sonrasında bir süre hiç istek atmaz; kullanıcı her soruda zaman aşımını beklemez.

const COOLDOWN_S = {quota: 60, error: 30};

/**
 * @param {{endpoint?: string, timeoutMs?: number, fetchImpl?: Function, now?: Function, onStatus?: Function}} opts
 * onStatus({state, until}) — state: enabled | disabled | missing | cooldown | error
 */
export function createRemoteSelector({endpoint = '/api/select', timeoutMs = 6000, fetchImpl = (...a) => fetch(...a), now = Date.now, onStatus = () => {}} = {}) {
  let state = 'enabled';
  let until = 0;

  const set = (next, seconds = 0) => {
    state = next;
    until = seconds ? now() + seconds * 1000 : 0;
    onStatus({state, until});
  };
  const usable = () => state === 'enabled' || ((state === 'cooldown' || state === 'error') && now() >= until);
  const retryAfter = (res, fallback) => {
    const s = Number(res.headers?.get?.('retry-after'));
    return Number.isFinite(s) && s > 0 ? s : fallback;
  };

  function applyStatus(res) {
    if (res.status === 404 || res.status === 405) set('missing');            // API yok (ör. yalnızca statik sunucu)
    else if (res.status === 503) set('disabled');                             // sunucuda anahtar tanımlı değil
    else if (res.status === 429) set('cooldown', retryAfter(res, COOLDOWN_S.quota));
    else if (res.status >= 500) set('error', COOLDOWN_S.error);
  }

  async function select(query, candidates) {
    if (!usable()) return null;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetchImpl(endpoint, {
        method: 'POST',
        signal: controller.signal,
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({query, candidates: candidates.map(c => c.clip_id)}),
      });
      if (!res.ok) { applyStatus(res); return null; }
      const data = await res.json();
      if (typeof data.clip_id !== 'string' || !Number.isFinite(data.confidence)) return null;
      if (state !== 'enabled') set('enabled');
      return {clip_id: data.clip_id, confidence: data.confidence};
    } catch {
      set('error', COOLDOWN_S.error);   // ağ hatası ya da zaman aşımı
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  // Sayfa açılışında durumu öğrenir; model çağrılmaz, kota harcanmaz.
  async function probe() {
    try {
      const res = await fetchImpl(endpoint, {method: 'GET'});
      if (!res.ok) { applyStatus(res); return state; }
      const data = await res.json();
      if (data.llm === 'disabled') set('disabled');
      else if (data.llm === 'cooldown') set('cooldown', COOLDOWN_S.quota);
      else set('enabled');
    } catch {
      set('missing');
    }
    return state;
  }

  return {select, probe, status: () => ({state, until})};
}
