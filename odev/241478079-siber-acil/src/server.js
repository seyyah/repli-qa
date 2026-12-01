import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { loadCatalog } from "./clips/index.js";
import { loadEnvFile, routeQuery } from "./router/index.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PROJECT_ROOT = path.resolve(__dirname, "..");
const PUBLIC_DIR = path.join(PROJECT_ROOT, "public");

loadEnvFile(path.join(PROJECT_ROOT, ".env"));

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".webm": "video/webm",
  ".mp4": "video/mp4",
  ".wav": "audio/wav",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
};

function sendJson(res, statusCode, payload) {
  const body = JSON.stringify(payload, null, 2);
  res.writeHead(statusCode, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });
  res.end(body);
}

function readJsonBody(req, maxBytes = 32768) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > maxBytes) {
        reject(new Error("Payload too large"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf-8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch {
        reject(new Error("Invalid JSON body"));
      }
    });
    req.on("error", reject);
  });
}

function serveStaticFile(res, urlPath) {
  const cleanPath = decodeURIComponent(urlPath.split("?")[0]);
  const relative = cleanPath === "/" ? "index.html" : cleanPath.replace(/^\/+/, "");
  const resolved = path.resolve(PUBLIC_DIR, relative);

  // Dizin geçişi (path traversal) engeli
  if (!resolved.startsWith(PUBLIC_DIR)) {
    res.writeHead(403, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Forbidden");
    return;
  }

  if (!fs.existsSync(resolved) || fs.statSync(resolved).isDirectory()) {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Not Found");
    return;
  }

  const ext = path.extname(resolved).toLowerCase();
  const mime = MIME_TYPES[ext] || "application/octet-stream";
  const stat = fs.statSync(resolved);

  res.writeHead(200, {
    "Content-Type": mime,
    "Content-Length": stat.size,
    "Accept-Ranges": "bytes",
  });
  fs.createReadStream(resolved).pipe(res);
}

export function createAppServer() {
  return http.createServer(async (req, res) => {
    const method = req.method || "GET";
    const reqUrl = req.url || "/";
    const pathname = reqUrl.split("?")[0];

    if (method === "GET" && pathname === "/api/health") {
      const apiKey = process.env.OPENROUTER_API_KEY || "";
      const llmConfigured = Boolean(apiKey && apiKey !== "your_openrouter_api_key_here");
      sendJson(res, 200, {
        status: "ok",
        service: "hackertubes-repli-qa",
        llm_configured: llmConfigured,
        model: process.env.OPENROUTER_MODEL || "qwen/qwen-2.5-7b-instruct:free",
      });
      return;
    }

    if (method === "GET" && pathname === "/api/catalog") {
      const catalog = loadCatalog();
      sendJson(res, 200, catalog);
      return;
    }

    if (method === "POST" && pathname === "/api/ask") {
      try {
        const body = await readJsonBody(req);
        const query = typeof body.query === "string" ? body.query : "";
        const result = await routeQuery(query);
        sendJson(res, 200, {
          decision: result.decision,
          meta: {
            latency_ms: result.meta.latency_ms,
            stage: result.meta.stage,
            model: result.meta.model,
            clip: result.meta.clip,
          },
        });
      } catch (err) {
        sendJson(res, 400, {
          error: err?.message || "Bad Request",
        });
      }
      return;
    }

    if (method === "GET" || method === "HEAD") {
      serveStaticFile(res, reqUrl);
      return;
    }

    sendJson(res, 405, { error: "Method Not Allowed" });
  });
}

const isDirectRun =
  process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);

if (isDirectRun) {
  const port = Number(process.env.PORT || 3042);
  const server = createAppServer();
  server.listen(port, "127.0.0.1", () => {
    console.log(`Hackertubes sunucusu calisiyor: http://127.0.0.1:${port}`);
  });
}

