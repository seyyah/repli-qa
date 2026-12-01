import assert from "node:assert/strict";
import test from "node:test";

import { routeQuery } from "../src/router/index.js";
import { validateRouterOutput } from "../src/validator/index.js";

test("Boş ve çok kısa mesajlar güvenli fallback döndürür", async () => {
  for (const q of ["", "   ", "?", "a"]) {
    const { decision } = await routeQuery(q, { deterministicOnly: true });
    assert.equal(decision.clip_id, "fallback-001");
    assert.equal(decision.category, "fallback");
    assert.equal(decision.fallback, true);
    assert.equal(validateRouterOutput(decision).valid, true);
  }
});

test("Konu dışı soru güvenli fallback döndürür", async () => {
  const { decision } = await routeQuery("Bugün İstanbul'da hava durumu kaç derece ve kek tarifi", {
    deterministicOnly: true,
  });
  assert.equal(decision.clip_id, "fallback-001");
  assert.equal(decision.fallback, true);
  assert.equal(validateRouterOutput(decision).valid, true);
});

test("LLM zaman aşımında (timeout) güvenli fallback devreye girer", async () => {
  const slowFetch = (_url, init) =>
    new Promise((_resolve, reject) => {
      init.signal.addEventListener("abort", () => {
        const err = new Error("Aborted");
        err.name = "AbortError";
        reject(err);
      });
    });

  const { decision, meta } = await routeQuery("Belirsiz sistem sorunu", {
    forceLlm: true,
    apiKey: "test-mock-key",
    timeoutMs: 25,
    fetchImpl: slowFetch,
  });

  assert.equal(decision.clip_id, "fallback-001");
  assert.equal(decision.fallback, true);
  assert.equal(meta.stage, "safe-fallback-llm");
  assert.ok(decision.reason.toLowerCase().includes("zaman aşım"));
  assert.equal(validateRouterOutput(decision).valid, true);
});

test("OpenRouter API HTTP 500 hatasında güvenli fallback devreye girer", async () => {
  const errorFetch = async () => ({
    ok: false,
    status: 500,
    json: async () => ({ error: "Internal Server Error" }),
  });

  const { decision } = await routeQuery("Ağ gecikmesi var", {
    forceLlm: true,
    apiKey: "test-mock-key",
    fetchImpl: errorFetch,
  });

  assert.equal(decision.clip_id, "fallback-001");
  assert.equal(decision.fallback, true);
  assert.equal(validateRouterOutput(decision).valid, true);
});

test("LLM geçersiz JSON veya olmayan clip_id döndürürse reddedilip fallback çalışır", async () => {
  const badJsonFetch = async () => ({
    ok: true,
    status: 200,
    json: async () => ({ choices: [{ message: { content: "Bu bir JSON degildir" } }] }),
  });

  const r1 = await routeQuery("Port kontrolü", {
    forceLlm: true,
    apiKey: "test-mock-key",
    fetchImpl: badJsonFetch,
  });
  assert.equal(r1.decision.clip_id, "fallback-001");
  assert.equal(r1.decision.fallback, true);

  const hallucinatedClipFetch = async () => ({
    ok: true,
    status: 200,
    json: async () => ({
      choices: [
        {
          message: {
            content: JSON.stringify({
              clip_id: "fake-clip-999",
              category: "ssh",
              confidence: 0.95,
              reason: "Uydurma ID",
              fallback: false,
            }),
          },
        },
      ],
    }),
  });

  const r2 = await routeQuery("SSH sorunu", {
    forceLlm: true,
    apiKey: "test-mock-key",
    fetchImpl: hallucinatedClipFetch,
  });
  assert.equal(r2.decision.clip_id, "fallback-001");
  assert.equal(r2.decision.fallback, true);
});

test("Düşük confidence değerinde güvenli fallback tetiklenir", async () => {
  const lowConfFetch = async () => ({
    ok: true,
    status: 200,
    json: async () => ({
      choices: [
        {
          message: {
            content: JSON.stringify({
              clip_id: "net-001",
              category: "network",
              confidence: 0.35,
              reason: "Emin değilim.",
              fallback: false,
            }),
          },
        },
      ],
    }),
  });

  const { decision } = await routeQuery("Belirsiz bağlantı", {
    forceLlm: true,
    apiKey: "test-mock-key",
    confidenceThreshold: 0.6,
    fetchImpl: lowConfFetch,
  });

  assert.equal(decision.clip_id, "fallback-001");
  assert.equal(decision.fallback, true);
  assert.ok(decision.reason.toLowerCase().includes("güven"));
  assert.equal(validateRouterOutput(decision).valid, true);
});

