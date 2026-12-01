#!/usr/bin/env node
import readline from "node:readline";
import { routeQuery } from "./router/index.js";

async function runSingle(query, includeMeta) {
  const result = await routeQuery(query);
  const output = includeMeta ? result : result.decision;
  process.stdout.write(JSON.stringify(output, null, 2) + "\n");
}

async function runBatch() {
  const rl = readline.createInterface({
    input: process.stdin,
    crlfDelay: Infinity,
  });

  for await (const line of rl) {
    if (!line.trim()) continue;
    let payload;
    try {
      payload = JSON.parse(line);
    } catch {
      process.stdout.write(JSON.stringify({ error: "invalid_input_json" }) + "\n");
      continue;
    }

    const query = payload.query ?? "";
    const options = payload.options ?? {};
    const result = await routeQuery(query, options);
    process.stdout.write(
      JSON.stringify({
        id: payload.id ?? null,
        decision: result.decision,
        meta: {
          latency_ms: result.meta.latency_ms,
          stage: result.meta.stage,
          model: result.meta.model,
        },
      }) + "\n"
    );
  }
}

const args = process.argv.slice(2);
if (args.includes("--batch")) {
  await runBatch();
} else {
  const includeMeta = args.includes("--with-meta");
  const textArgs = args.filter((a) => a !== "--with-meta");
  const query = textArgs.join(" ");
  await runSingle(query, includeMeta);
}

