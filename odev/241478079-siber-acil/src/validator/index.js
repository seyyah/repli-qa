import { getClipById, getValidCategories } from "../clips/index.js";

const REQUIRED_KEYS = ["clip_id", "category", "confidence", "reason", "fallback"];

/**
 * Yönlendirici JSON çıktısını SPEC.md sözleşmesine göre sıkı biçimde doğrular.
 * Ekstra alan kabul edilmez, clip_id ve category katalogla birebir uyumlu olmalıdır.
 *
 * @param {unknown} payload
 * @returns {{ valid: boolean, errors: string[] }}
 */
export function validateRouterOutput(payload) {
  const errors = [];

  if (payload === null || typeof payload !== "object" || Array.isArray(payload)) {
    return { valid: false, errors: ["Çıktı geçerli bir JSON nesnesi olmalıdır."] };
  }

  const keys = Object.keys(payload);
  for (const reqKey of REQUIRED_KEYS) {
    if (!Object.prototype.hasOwnProperty.call(payload, reqKey)) {
      errors.push(`Zorunlu alan eksik: '${reqKey}'.`);
    }
  }

  const extraKeys = keys.filter((k) => !REQUIRED_KEYS.includes(k));
  if (extraKeys.length > 0) {
    errors.push(`Sözleşme dışı ekstra alanlar yasaktır: ${extraKeys.join(", ")}.`);
  }

  if (typeof payload.clip_id !== "string" || !payload.clip_id.trim()) {
    errors.push("clip_id boş olmayan bir metin olmalıdır.");
  }

  const clip = typeof payload.clip_id === "string" ? getClipById(payload.clip_id) : null;
  if (!clip) {
    errors.push(`Geçersiz veya katalog dışı clip_id: '${String(payload.clip_id)}'.`);
  }

  const validCategories = getValidCategories();
  if (typeof payload.category !== "string" || !validCategories.has(payload.category)) {
    errors.push(`Tanımsız kategori: '${String(payload.category)}'.`);
  } else if (clip && clip.category !== payload.category) {
    errors.push(
      `Kategori uyuşmazlığı: '${clip.clip_id}' için beklenen '${clip.category}', gelen '${payload.category}'.`
    );
  }

  if (
    typeof payload.confidence !== "number" ||
    !Number.isFinite(payload.confidence) ||
    payload.confidence < 0 ||
    payload.confidence > 1
  ) {
    errors.push("confidence 0 ile 1 arasında sonlu bir sayı olmalıdır.");
  }

  if (typeof payload.reason !== "string" || payload.reason.trim().length === 0) {
    errors.push("reason boş olmayan bir açıklama metni olmalıdır.");
  }

  if (typeof payload.fallback !== "boolean") {
    errors.push("fallback alanı boolean olmalıdır.");
  } else if (clip) {
    const isFallbackClip = clip.clip_id === "fallback-001";
    if (isFallbackClip !== payload.fallback) {
      errors.push(
        `fallback bayrağı tutarsız: '${clip.clip_id}' için fallback=${isFallbackClip} olmalıdır.`
      );
    }
  }

  return { valid: errors.length === 0, errors };
}

