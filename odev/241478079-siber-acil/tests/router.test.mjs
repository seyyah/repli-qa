import assert from "node:assert/strict";
import test from "node:test";

import { routeQuery } from "../src/router/index.js";
import { validateRouterOutput } from "../src/validator/index.js";

const DETERMINISTIC_CASES = [
  ["Linux sunucuda chmod ve systemctl servis hatası nasıl çözülür?", "linux-001", "linux"],
  ["Linux sunucumda SSH bağlantısı başarısız oluyor.", "ssh-001", "ssh"],
  ["Yanlışlıkla git reset --hard attım reflog ile kurtarabilir miyim?", "git-001", "git"],
  ["PostgreSQL veritabanı güvenliğinde en az ayrıcalık ve GRANT/REVOKE", "sql-001", "sql-security"],
  ["CSRF token ve HttpOnly cookie ayarları nasıl yapılır?", "web-001", "web-security"],
  ["XSS saldırısından innerHTML kullanmadan nasıl korunurum?", "xss-001", "xss"],
  ["SQL Injection savunmasında prepared statement kullanımı", "sqli-001", "sqli-defense"],
  ["Ağ sorun giderme için traceroute ve tcpdump nasıl kullanılır?", "net-001", "network"],
  ["DNSSEC ve dig komutuyla alan adı çözümleme kontrolü", "dns-001", "dns"],
  ["UFW firewall ile port engelleme ve brute force koruması", "fw-001", "firewall"],
  ["OWASP Top 10 IDOR yetki atlatma ve SSRF koruması", "owasp-001", "owasp"],
  ["Güvenli kodlamada Argon2 parola hash ve girdi doğrulama", "sec-001", "secure-coding"],
];

test("Deterministik yönlendirme 12 kategorinin tamamını doğru eşler", async () => {
  for (const [query, expectedClip, expectedCat] of DETERMINISTIC_CASES) {
    const { decision, meta } = await routeQuery(query, { deterministicOnly: true });
    assert.equal(decision.clip_id, expectedClip, `Sorgu: ${query}`);
    assert.equal(decision.category, expectedCat);
    assert.equal(decision.fallback, false);
    assert.ok(meta.latency_ms >= 0);
    assert.equal(validateRouterOutput(decision).valid, true);
  }
});

test("Geçerli mock LLM yanıtı sözleşmeye uygun biçimde kabul edilir", async () => {
  const mockFetch = async () => ({
    ok: true,
    status: 200,
    json: async () => ({
      choices: [
        {
          message: {
            content: JSON.stringify({
              clip_id: "dns-001",
              category: "dns",
              confidence: 0.89,
              reason: "Alan adı çözümleme ve DNS kaydı sorgusu eşleşti.",
              fallback: false,
            }),
          },
        },
      ],
    }),
  });

  const { decision, meta } = await routeQuery("Alan adı çözümlenmiyor", {
    forceLlm: true,
    apiKey: "test-mock-key",
    fetchImpl: mockFetch,
  });

  assert.equal(decision.clip_id, "dns-001");
  assert.equal(decision.fallback, false);
  assert.equal(meta.stage, "llm");
  assert.equal(validateRouterOutput(decision).valid, true);
});

