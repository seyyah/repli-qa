import assert from "node:assert/strict";
import test from "node:test";

import { loadCatalog } from "../src/clips/index.js";
import { validateRouterOutput } from "../src/validator/index.js";

test("JSON şeması geçerli 5 alanlı sözleşmeyi kabul eder", () => {
  const valid = {
    clip_id: "ssh-001",
    category: "ssh",
    confidence: 0.92,
    reason: "Soru SSH bağlantı problemleriyle ilgili.",
    fallback: false,
  };
  const res = validateRouterOutput(valid);
  assert.equal(res.valid, true, res.errors.join("; "));
});

test("Ekstra alan içeren çıktıyı reddeder", () => {
  const extra = {
    clip_id: "ssh-001",
    category: "ssh",
    confidence: 0.92,
    reason: "SSH eşleşmesi",
    fallback: false,
    latency_ms: 12,
  };
  const res = validateRouterOutput(extra);
  assert.equal(res.valid, false);
  assert.ok(res.errors.some((e) => e.includes("ekstra alan")));
});

test("Katalogda olmayan clip_id değerini reddeder", () => {
  const invalidClip = {
    clip_id: "non-existent-999",
    category: "ssh",
    confidence: 0.9,
    reason: "Uydurma klip",
    fallback: false,
  };
  const res = validateRouterOutput(invalidClip);
  assert.equal(res.valid, false);
  assert.ok(res.errors.some((e) => e.includes("clip_id")));
});

test("clip_id ile category uyuşmazlığını ve aralık dışı confidence değerini reddeder", () => {
  const mismatch = {
    clip_id: "ssh-001",
    category: "dns",
    confidence: 1.5,
    reason: "",
    fallback: false,
  };
  const res = validateRouterOutput(mismatch);
  assert.equal(res.valid, false);
  assert.ok(res.errors.length >= 3);
});

test("Katalogdaki 12 eğitim kategorisi + 1 fallback tüm medya yollarını tanımlar", () => {
  const catalog = loadCatalog();
  assert.ok(catalog.clips.length >= 13);
  const categories = new Set(catalog.clips.map((c) => c.category));
  for (const reqCat of [
    "linux",
    "ssh",
    "git",
    "sql-security",
    "web-security",
    "xss",
    "sqli-defense",
    "network",
    "dns",
    "firewall",
    "owasp",
    "secure-coding",
    "fallback",
  ]) {
    assert.ok(categories.has(reqCat), `Eksik kategori: ${reqCat}`);
  }
});

