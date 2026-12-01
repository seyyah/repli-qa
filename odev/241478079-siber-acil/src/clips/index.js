import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CATALOG_PATH = path.join(__dirname, "catalog.json");

let cachedCatalog = null;

/**
 * Katalog JSON verisini bellekten veya diskten yükler.
 * @returns {object}
 */
export function loadCatalog() {
  if (!cachedCatalog) {
    const raw = fs.readFileSync(CATALOG_PATH, "utf-8");
    cachedCatalog = JSON.parse(raw);
  }
  return cachedCatalog;
}

/**
 * Tanımlı tüm clip_id değerlerinin kümesini döndürür.
 * @returns {Set<string>}
 */
export function getValidClipIds() {
  const catalog = loadCatalog();
  return new Set(catalog.clips.map((c) => c.clip_id));
}

/**
 * Tanımlı tüm kategori kimliklerinin kümesini döndürür.
 * @returns {Set<string>}
 */
export function getValidCategories() {
  const catalog = loadCatalog();
  return new Set(catalog.categories.map((c) => c.id));
}

/**
 * clip_id değerine göre klip nesnesini döndürür.
 * @param {string} clipId
 * @returns {object|null}
 */
export function getClipById(clipId) {
  const catalog = loadCatalog();
  return catalog.clips.find((c) => c.clip_id === clipId) || null;
}

/**
 * Yalnızca eğitim kategorisindeki (fallback hariç) klipleri döndürür.
 * @returns {object[]}
 */
export function getEducationalClips() {
  const catalog = loadCatalog();
  return catalog.clips.filter((c) => c.clip_id !== "fallback-001");
}

