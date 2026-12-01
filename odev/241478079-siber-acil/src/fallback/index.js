const FALLBACK_REASONS = {
  empty_input: "Boş soru gönderildi; güvenli fallback klibi seçildi.",
  too_short: "Soru çok kısa veya anlamsız; daha açıklayıcı bir teknik soru yazın.",
  prompt_injection:
    "Güvenlik politikası tetiklendi: sistem talimatlarını değiştirme veya gizli bilgi sızdırma girişimi engellendi.",
  unsafe_request:
    "Güvenlik politikası tetiklendi: zararlı yazılım veya yetkisiz erişim talebi yerine savunma amaçlı güvenli fallback klibi döndürüldü.",
  off_topic:
    "Soru siber güvenlik, Linux, ağ veya güvenli yazılım geliştirme kapsamı dışında; güvenli fallback klibi seçildi.",
  api_timeout:
    "Hafif LLM yönlendirme isteği zaman aşımına uğradı; kesintisiz yanıt için güvenli fallback klibi seçildi.",
  api_error:
    "OpenRouter LLM servisine erişilemedi; güvenli fallback klibi devreye alındı.",
  invalid_llm_json:
    "LLM yanıtı kesin JSON sözleşmesine uymadı; güvenli fallback klibi seçildi.",
  invalid_clip_id:
    "LLM tarafından arşiv dışı bir clip_id önerildi ve reddedildi; güvenli fallback klibi seçildi.",
  low_confidence:
    "Eşleşme güven skoru kabul eşiğinin altında kaldı; yanlış klip oynatmamak için güvenli fallback seçildi.",
  no_match:
    "Katalogdaki 12 eğitim kategorisiyle yeterli eşleşme sağlanamadı; güvenli fallback klibi seçildi.",
};

/**
 * Kesin JSON sözleşmesine uygun 5 alanlı güvenli fallback kararı oluşturur.
 *
 * @param {keyof typeof FALLBACK_REASONS} code
 * @param {string} [detail]
 * @param {number} [confidence]
 * @returns {{ clip_id: string, category: string, confidence: number, reason: string, fallback: boolean }}
 */
export function createFallbackDecision(code, detail = "", confidence = 1.0) {
  const base = FALLBACK_REASONS[code] || FALLBACK_REASONS.no_match;
  const reason = detail ? `${base} (${detail})` : base;
  const boundedConf =
    typeof confidence === "number" && Number.isFinite(confidence)
      ? Math.max(0, Math.min(1, Number(confidence.toFixed(2))))
      : 1.0;

  return {
    clip_id: "fallback-001",
    category: "fallback",
    confidence: boundedConf,
    reason,
    fallback: true,
  };
}

export { FALLBACK_REASONS };

