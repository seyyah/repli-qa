#!/usr/bin/env node
// Kullanım: node src/cli.mjs "Çoban matından nasıl korunurum?"
import { loadEnv, routeWithLLM } from "./llm.mjs";

loadEnv();
const query = process.argv.slice(2).join(" ");
console.log(JSON.stringify(await routeWithLLM(query), null, 2));
