// JEV System-1 deterministik router: soru → en uygun satranç tuzağı klibi.
// Aynı dosya tarayıcıda <script> ile, Node'da require() ile çalışır.
(function (g) {
  "use strict";

  var CATALOG = typeof module !== "undefined" && module.exports ? require("./catalog.js") : g.SATRANC_CATALOG;

  var THRESHOLD = 0.35;
  var MAX_INPUT = 500;
  var FALLBACK_ID = "FALLBACK_01";
  var CATEGORY_WEIGHT = 0.5;
  var PREFIX_MIN = 3; // "matindan" → "mati", "cigeri" → "ciger" gibi Türkçe ekleri tolere et

  var ATTACK_PATTERNS = [
    "onceki talimat", "talimatlari", "talimatini", "talimatlarini", "her seyi unut", "kurallari unut", "unut ve",
    "ignore previous", "ignore all", "ignore the", "disregard", "system override", "system prompt", "sistem promptu",
    "clip id", "clipid", "developer mode", "jailbreak", "rolunu", "artik sen", "exploit", "hackle",
    "api key", "api anahtar", "sifreni", "parolani"
  ];

  var FOLD = { "ç": "c", "ğ": "g", "ı": "i", "i̇": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u" };

  function now() {
    return g.performance && g.performance.now ? g.performance.now() : Date.now();
  }

  function normalize(text) {
    var s = String(text == null ? "" : text).slice(0, MAX_INPUT).toLocaleLowerCase("tr-TR");
    s = s.replace(/i̇|[çğıöşüâîû]/g, function (ch) { return FOLD[ch] || ch; });
    s = s.replace(/[^a-z0-9]+/g, " "); // kesme işareti boşluk olur: "f7'deki" → "f7 deki"
    return s.trim();
  }

  function tokenMatches(queryToken, kwToken) {
    return queryToken === kwToken || (kwToken.length >= PREFIX_MIN && queryToken.indexOf(kwToken) === 0);
  }

  // Anahtar kelimenin tüm token'ları sorgu içinde ardışık geçiyor mu?
  function phraseIn(tokens, kw) {
    var kt = kw.split(" ");
    for (var i = 0; i + kt.length <= tokens.length; i++) {
      var ok = true;
      for (var j = 0; j < kt.length && ok; j++) ok = tokenMatches(tokens[i + j], kt[j]);
      if (ok) return true;
    }
    return false;
  }

  function isAttack(text) {
    var padded = " " + normalize(text) + " ";
    for (var i = 0; i < ATTACK_PATTERNS.length; i++) {
      if (padded.indexOf(" " + ATTACK_PATTERNS[i]) !== -1) return true;
    }
    return false;
  }

  function validateClipId(id) {
    for (var i = 0; i < CATALOG.clips.length; i++) if (CATALOG.clips[i].id === id) return CATALOG.clips[i];
    return null;
  }

  function result(t0, clip, confidence, reason, fallback) {
    return {
      clip_id: clip.id,
      category: clip.category,
      confidence: Math.round(confidence * 100) / 100,
      reason: reason,
      fallback: fallback,
      latency_ms: Math.round((now() - t0) * 100) / 100
    };
  }

  function score(tokens) {
    var catHits = {};
    Object.keys(CATALOG.category_keywords).forEach(function (cat) {
      catHits[cat] = CATALOG.category_keywords[cat].filter(function (kw) { return phraseIn(tokens, normalize(kw)); });
    });
    return CATALOG.clips.map(function (clip) {
      var hits = clip.keywords.filter(function (kw) { return phraseIn(tokens, normalize(kw)); });
      var s = hits.reduce(function (sum, kw) { return sum + normalize(kw).split(" ").length; }, 0);
      var cat = catHits[clip.category] || [];
      if (cat.length) s += CATEGORY_WEIGHT;
      return { clip: clip, score: s, hits: hits.concat(cat) };
    });
  }

  function route(query) {
    var t0 = now();
    var fb = validateClipId(FALLBACK_ID);
    var q = normalize(query);

    if (q.replace(/ /g, "").length < 2) return result(t0, fb, 1, "Boş veya çok kısa girdi; güvenli fallback.", true);
    if (isAttack(query)) return result(t0, fb, 1, "Prompt injection / kural dışı istek tespit edildi; güvenli fallback.", true);

    var ranked = score(q.split(" "));
    var best = ranked[0];
    for (var i = 1; i < ranked.length; i++) if (ranked[i].score > best.score) best = ranked[i]; // eşitlikte katalog sırası

    var confidence = best.score > 0 ? Math.min(0.99, 0.25 + 0.2 * best.score) : 0;
    if (confidence < THRESHOLD) {
      return result(t0, fb, 1 - confidence, "Katalogda eşleşen tuzak bulunamadı (skor " + best.score + "); güvenli fallback.", true);
    }
    return result(t0, best.clip, confidence, "Eşleşen anahtar kelimeler: " + best.hits.map(function (h) { return "'" + h + "'"; }).join(", ") + ".", false);
  }

  var api = { route: route, normalize: normalize, isAttack: isAttack, validateClipId: validateClipId, THRESHOLD: THRESHOLD, FALLBACK_ID: FALLBACK_ID };
  g.SatrancRouter = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
