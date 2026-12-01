import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";

import { getClipById } from "../clips/index.js";
import { createFallbackDecision } from "../fallback/index.js";
import { routeWithLlm } from "../llm/index.js";
import { preprocessQuery } from "../preprocessing/index.js";
import { validateRouterOutput } from "../validator/index.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PROJECT_ROOT = path.resolve(__dirname, "..", "..");

let envLoaded = false;

/**
 * Proje kökündeki .env dosyasını (varsa) ortam değişkenlerine yükler.
 * Mevcut process.env değerlerinin üzerine yazmaz.
 */
export function loadEnvFile(envPath = path.join(PROJECT_ROOT, ".env")) {
  if (envLoaded) return;
  envLoaded = true;
  if (!fs.existsSync(envPath)) return;

  const content = fs.readFileSync(envPath, "utf-8");
  for (const rawLine of content.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eqIdx = line.indexOf("=");
    if (eqIdx <= 0) continue;
    const key = line.slice(0, eqIdx).trim();
    let val = line.slice(eqIdx + 1).trim();
    if (
      (val.startsWith('"') && val.endsWith('"')) ||
      (val.startsWith("'") && val.endsWith("'"))
    ) {
      val = val.slice(1, -1);
    }
    if (!(key in process.env)) {
      process.env[key] = val;
    }
  }
}

function finalizeDecision(candidateDecision, stage, t0, model = null) {
  const validation = validateRouterOutput(candidateDecision);
  const decision = validation.valid
    ? candidateDecision
    : createFallbackDecision("invalid_clip_id", validation.errors.join(" "));

  const latency_ms = Number((performance.now() - t0).toFixed(2));
  const clip = getClipById(decision.clip_id);

  return {
    decision,
    meta: {
      latency_ms,
      stage: validation.valid ? stage : "safe-fallback-validator",
      model,
      clip,
    },
  };
}

/**
 * JEV System One 3 aşamalı hibrit klip yönlendiricisi.
 *
 * @param {string} query
 * @param {object} [options]
 * @param {boolean} [options.deterministicOnly]
 * @param {boolean} [options.forceLlm]
 * @param {string} [options.apiKey]
 * @param {string} [options.model]
 * @param {number} [options.timeoutMs]
 * @param {number} [options.confidenceThreshold]
 * @param {Function} [options.fetchImpl]
 * @returns {Promise<{ decision: object, meta: object }>}
 */
export async function routeQuery(query, options = {}) {
  loadEnvFile();
  const t0 = performance.now();

  const confidenceThreshold = Number(
    options.confidenceThreshold ?? process.env.ROUTER_CONFIDENCE_THRESHOLD ?? 0.6
  );

  // AŞAMA 1: Deterministik Ön-Katman
  const pre = preprocessQuery(query);

  if (!options.forceLlm) {
    if (pre.status === "blocked") {
      return finalizeDecision(
        createFallbackDecision(pre.fallbackCode),
        "deterministic-guard",
        t0
      );
    }

    if (pre.status === "matched" && pre.bestMatch) {
      const clip = getClipById(pre.bestMatch.clip_id);
      const terms = pre.bestMatch.matchedTerms.slice(0, 4).join(", ");
      return finalizeDecision(
        {
          clip_id: clip.clip_id,
          category: clip.category,
          confidence: pre.bestMatch.confidence,
          reason: `Deterministik ön-katman eşleşmesi (${clip.category_label}): ${terms}.`,
          fallback: false,
        },
        "deterministic",
        t0
      );
    }
  }

  // AŞAMA 2: Hafif LLM Katmanı (OpenRouter)
  const apiKey = options.apiKey ?? process.env.OPENROUTER_API_KEY ?? "";
  const hasUsableKey = Boolean(apiKey && apiKey !== "your_openrouter_api_key_here");
  const shouldCallLlm = !options.deterministicOnly && (options.forceLlm || hasUsableKey);

  if (shouldCallLlm) {
    const llmResult = await routeWithLlm(query, {
      ...options,
      confidenceThreshold,
    });
    if (llmResult.ok) {
      return finalizeDecision(llmResult.decision, "llm", t0, llmResult.model);
    }
    if (llmResult.errorCode !== "no_api_key") {
      // API hatası, timeout, geçersiz JSON, geçersiz clip_id veya düşük confidence -> Aşama 3 Güvenli Fallback
      return finalizeDecision(
        createFallbackDecision(llmResult.errorCode, llmResult.detail),
        "safe-fallback-llm",
        t0,
        llmResult.model
      );
    }
  }

  // OpenRouter yoksa deterministik belirsiz aday eşiğini kontrol et
  if (pre.status === "ambiguous" && pre.bestMatch && pre.bestMatch.confidence >= confidenceThreshold) {
    const clip = getClipById(pre.bestMatch.clip_id);
    const terms = pre.bestMatch.matchedTerms.slice(0, 4).join(", ");
    return finalizeDecision(
      {
        clip_id: clip.clip_id,
        category: clip.category,
        confidence: pre.bestMatch.confidence,
        reason: `Deterministik kısmi eşleşme (${clip.category_label}): ${terms}.`,
        fallback: false,
      },
      "deterministic-offline",
      t0
    );
  }

  // AŞAMA 3: Güvenli Fallback
  const fallbackCode = pre.status === "ambiguous" ? "low_confidence" : pre.fallbackCode || "no_match";
  return finalizeDecision(createFallbackDecision(fallbackCode), "safe-fallback", t0);
}

