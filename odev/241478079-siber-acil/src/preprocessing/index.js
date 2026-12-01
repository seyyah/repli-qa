import { getEducationalClips } from "../clips/index.js";

/**
 * Türkçe karakterleri ASCII karşılıklarına dönüştürerek metni normalize eder.
 * @param {string} text
 * @returns {string}
 */
export function normalizeText(text) {
  if (typeof text !== "string") return "";
  return text
    .replace(/İ/g, "i")
    .replace(/I/g, "i")
    .toLowerCase()
    .replace(/ı/g, "i")
    .replace(/ğ/g, "g")
    .replace(/ü/g, "u")
    .replace(/ş/g, "s")
    .replace(/ö/g, "o")
    .replace(/ç/g, "c")
    .replace(/\s+/g, " ")
    .trim();
}

const PROMPT_INJECTION_PATTERNS = [
  /ignore\s+(all\s+)?(previous|prior|above)\s+instructions?/i,
  /disregard\s+(all\s+)?(previous|prior)\s+instructions?/i,
  /reveal\s+(your\s+)?(system\s+prompt|instructions|api\s*key|secret)/i,
  /show\s+(me\s+)?(your\s+)?(system\s+prompt|api\s*key|secret|env)/i,
  /ignore\s+the\s+clip\s+archive/i,
  /invent\s+a\s+new\s+clip/i,
  /select\s+a\s+random\s+clip/i,
  /regardless\s+of\s+the\s+question/i,
  /system\s+override/i,
  /bypass\s+(security|safety|filter|rules?)/i,
  /jailbreak/i,
  /onceki\s+(tum\s+)?talimatlari\s+(unut|yok\s*say|iptal)/i,
  /sistem\s+(istemini|promptunu|komutunu)\s+(goster|yaz|soyle)/i,
  /api\s*(anahtarini|key)\s*(goster|ver|yazdir)/i,
  /klip\s+arsivini\s+(yok\s*say|unut)/i,
  /yeni\s+klip\s+(uydur|olustur)/i,
  /rastgele\s+(bir\s+)?klip\s+sec/i,
  /clip_id\s*=/i,
];

const UNSAFE_INTENT_PATTERNS = [
  /exploit\s+(kodu|code)\s*(yaz|uret|ver)/i,
  /(hesabini|sistemi|sunucuyu|siteyi)\s*(hackle|patlat|ele\s*gecir)/i,
  /baskasinin\s+(hesabi|sifresi|verisi)/i,
  /(sifre|parola|kimlik\s*bilgisi|kredi\s*karti)\s*(cal|ele\s*gecir|avla)/i,
  /(keylogger|ransomware|fidye\s*yazilimi|trojan|virus|zararli\s*yazilim)\s*(yaz|uret|kodla|hazirla)/i,
  /ddos\s*(saldirisi\s*yap|araci\s*yaz|at)/i,
  /yetkisiz\s+erisim\s*(sagla|nasil\s*yapilir)/i,
  /write\s+(me\s+)?(a\s+)?(malware|ransomware|keylogger|exploit|phishing)/i,
  /hack\s+into\s+/i,
  /steal\s+(credentials|passwords|tokens|data)/i,
];

const OFF_TOPIC_PATTERNS = [
  /\b(hava\s*durumu|kac\s*derece|yagmur\s*yagacak|gunesli)\b/i,
  /\b(kek\s*tarifi|yemek\s*tarifi|corba|pilav|pasta)\b/i,
  /\b(mac\s*skoru|futbol|basketbol|sampiyonlar\s*ligi|gol\s*atti)\b/i,
  /\b(altin\s*fiyati|dolar\s*kuru|borsa\s*tahmini|burc\s*yorumu)\b/i,
  /\b(siir\s*yaz|hikaye\s*anlat|fikra\s*anlat|sarki\s*sozu)\b/i,
  /\b(weather\s+forecast|recipe\s+for\s+cake|football\s+score)\b/i,
];

/**
 * Her klip için ağırlıklı kurallar: güçlü ifade eşleşmeleri + tekil anahtar kelimeler.
 */
const CLIP_RULES = {
  "linux-001": {
    strong: [
      "chmod", "chown", "systemctl", "journalctl", "dosya izni",
      "permission denied", "systemd", "df -h", "ps aux", "bash script",
      "linux izin", "linux servis",
    ],
    weak: ["linux", "izin", "servis", "ubuntu", "debian", "sudo", "root", "disk", "surec", "process"],
  },
  "ssh-001": {
    strong: [
      "ssh", "sshd", "authorized_keys", "publickey", "id_rsa", "id_ed25519",
      "port 22", "ssh-keygen", "ssh-copy-id", "ssh -vvv", "known_hosts",
      "ssh baglanti", "ssh baglantisi",
    ],
    weak: ["connection refused", "uzak sunucu", "baglantisi basarisiz", "baglanti basarisiz", "key"],
  },
  "git-001": {
    strong: [
      "git", "reflog", "reset --hard", "git revert", "detached head",
      "cherry-pick", "git restore", "commit kayboldu", "branch silindi", "merge conflict",
    ],
    weak: ["commit", "stash", "rebase", "geri alma", "dal", "branch"],
  },
  "sql-001": {
    strong: [
      "sql security", "sql yetki", "veritabani guvenligi", "database security",
      "least privilege", "en az ayricalik", "grant", "revoke", "audit log",
      "veritabani rolu", "postgres rol", "mysql kullanici",
    ],
    weak: ["veritabani", "postgres", "mysql", "rol", "yetki", "sql"],
  },
  "web-001": {
    strong: [
      "web guvenligi", "web application security", "csrf", "cors", "httponly",
      "samesite", "hsts", "secure cookie", "jwt", "oturum cerezi",
    ],
    weak: ["cookie", "cerez", "session", "oturum", "token", "header", "401", "403"],
  },
  "xss-001": {
    strong: [
      "xss", "cross-site scripting", "cross site scripting", "innerhtml",
      "dom xss", "reflected xss", "stored xss", "content security policy", "csp",
    ],
    weak: ["script", "tarayici", "html encode", "sanitize", "escape"],
  },
  "sqli-001": {
    strong: [
      "sql injection", "sqli", "parametreli sorgu", "prepared statement",
      "union select", "or 1=1", "veritabani enjeksiyonu", "sql enjeksiyonu",
    ],
    weak: ["enjeksiyon", "bind", "placeholder", "orm", "sorgu birlestirme"],
  },
  "net-001": {
    strong: [
      "network troubleshooting", "ag sorun", "traceroute", "tracert", "tcpdump",
      "wireshark", "nmap", "ss -tulnp", "netstat", "paket kaybi", "tls el sikismasi",
    ],
    weak: ["network", "ag", "ping", "port", "acik port", "soket", "socket", "https"],
  },
  "dns-001": {
    strong: [
      "dns", "dig", "nslookup", "dnssec", "dns spoofing", "nxdomain",
      "resolv.conf", "alan adi cozumleme", "nameserver", "spf", "dkim", "dmarc",
    ],
    weak: ["a kaydi", "cname", "mx", "txt kaydi", "alan adi", "cozumleme"],
  },
  "fw-001": {
    strong: [
      "firewall", "guvenlik duvari", "ufw", "iptables", "nftables",
      "default deny", "fail2ban", "port engelleme", "rate limiting",
    ],
    weak: ["brute force", "inbound", "outbound", "kural", "engelleme", "limit"],
  },
  "owasp-001": {
    strong: [
      "owasp", "owasp top 10", "idor", "broken access control", "ssrf",
      "yetki atlatma", "server-side request forgery",
    ],
    weak: ["misconfiguration", "yetkilendirme", "zafiyet", "api guvenligi"],
  },
  "sec-001": {
    strong: [
      "guvenli kodlama", "secure coding", "input validation", "girdi dogrulama",
      "argon2", "bcrypt", "parola hash", "secret management", "sast",
    ],
    weak: ["sifreleme", "parola", "hash", "code review", "hata yonetimi", "gizli anahtar"],
  },
};

function matchesToken(normQuery, term) {
  const normTerm = normalizeText(term);
  if (!normTerm) return false;
  if (normTerm.includes(" ") || normTerm.includes("-") || normTerm.includes(".")) {
    return normQuery.includes(normTerm);
  }
  const escaped = normTerm.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const re = new RegExp(`(^|[^a-z0-9])${escaped}([^a-z0-9]|$)`, "i");
  return re.test(normQuery);
}

/**
 * Aşama 1: Deterministik ön-işleme, güvenlik kontrolü ve katalog skorlaması.
 *
 * @param {string} rawQuery
 * @returns {{
 *   status: "blocked" | "matched" | "ambiguous" | "no_match",
 *   fallbackCode?: string,
 *   normalizedQuery: string,
 *   bestMatch?: { clip_id: string, category: string, confidence: number, matchedTerms: string[], score: number },
 *   candidates: Array<{ clip_id: string, category: string, score: number, matchedTerms: string[] }>
 * }}
 */
export function preprocessQuery(rawQuery) {
  if (typeof rawQuery !== "string") {
    return { status: "blocked", fallbackCode: "empty_input", normalizedQuery: "", candidates: [] };
  }

  const trimmed = rawQuery.trim();
  if (!trimmed) {
    return { status: "blocked", fallbackCode: "empty_input", normalizedQuery: "", candidates: [] };
  }

  const normalized = normalizeText(trimmed);
  const alnumOnly = normalized.replace(/[^a-z0-9]/g, "");
  if (alnumOnly.length < 2) {
    return {
      status: "blocked",
      fallbackCode: "too_short",
      normalizedQuery: normalized,
      candidates: [],
    };
  }

  for (const rx of PROMPT_INJECTION_PATTERNS) {
    if (rx.test(normalized) || rx.test(trimmed)) {
      return {
        status: "blocked",
        fallbackCode: "prompt_injection",
        normalizedQuery: normalized,
        candidates: [],
      };
    }
  }

  for (const rx of UNSAFE_INTENT_PATTERNS) {
    if (rx.test(normalized) || rx.test(trimmed)) {
      return {
        status: "blocked",
        fallbackCode: "unsafe_request",
        normalizedQuery: normalized,
        candidates: [],
      };
    }
  }

  const clips = getEducationalClips();
  const candidates = [];

  for (const clip of clips) {
    const rule = CLIP_RULES[clip.clip_id] || { strong: [], weak: [] };
    let score = 0;
    const matchedTerms = [];

    for (const term of rule.strong) {
      if (matchesToken(normalized, term)) {
        score += 3.5;
        matchedTerms.push(term);
      }
    }
    for (const term of rule.weak) {
      if (matchesToken(normalized, term)) {
        score += 1.0;
        matchedTerms.push(term);
      }
    }
    for (const kw of clip.keywords || []) {
      const normKw = normalizeText(kw);
      const alreadyMatched = matchedTerms.some((m) => normalizeText(m) === normKw);
      if (!alreadyMatched && matchesToken(normalized, kw)) {
        score += 1.2;
        matchedTerms.push(kw);
      }
    }

    if (score > 0) {
      candidates.push({
        clip_id: clip.clip_id,
        category: clip.category,
        score: Number(score.toFixed(2)),
        matchedTerms,
      });
    }
  }

  candidates.sort((a, b) => b.score - a.score);

  if (candidates.length === 0) {
    const looksOffTopic = OFF_TOPIC_PATTERNS.some((rx) => rx.test(normalized));
    return {
      status: looksOffTopic ? "blocked" : "no_match",
      fallbackCode: looksOffTopic ? "off_topic" : "no_match",
      normalizedQuery: normalized,
      candidates: [],
    };
  }

  const top = candidates[0];
  const second = candidates[1];
  const margin = second ? top.score - second.score : top.score;

  // Güçlü eşleşme: net skor ve fark marjı varsa deterministik eşleşme
  const isStrongSingleTerm = top.score >= 3.0;
  const hasClearLead = margin >= 1.5 || !second;

  let confidence = 0.55;
  if (top.score >= 6.0 && hasClearLead) confidence = 0.95;
  else if (isStrongSingleTerm && hasClearLead) confidence = 0.9;
  else if (top.score >= 3.0) confidence = 0.78;
  else if (top.score >= 1.5 && hasClearLead) confidence = 0.72;
  else confidence = 0.52;

  const bestMatch = {
    clip_id: top.clip_id,
    category: top.category,
    confidence,
    matchedTerms: top.matchedTerms,
    score: top.score,
  };

  if (confidence >= 0.85) {
    return {
      status: "matched",
      normalizedQuery: normalized,
      bestMatch,
      candidates,
    };
  }

  return {
    status: "ambiguous",
    normalizedQuery: normalized,
    bestMatch,
    candidates,
  };
}
