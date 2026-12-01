#!/usr/bin/env python3
"""FlowRep JEV System-1 Hibrit Yönlendirici (Deterministik Ön-Katman + OpenRouter LLM)."""

import json
import os
import sys
import time
import urllib.error
import urllib.request

# 12 Siber Güvenlik Klibi + 1 Güvenli Fallback
CATALOG = {
    "SQLI_01": {
        "category": "web-security",
        "title": "SQL Injection ve Parametreli Sorgular",
        "keywords": ["sql", "sqli", "injection", "parametreli", "prepared statement"],
        "transcript": "Kullanıcı girdisini asla SQL sorgusuna doğrudan birleştirme. Daima parametreli sorgu (Prepared Statement) kullanarak veriyi komuttan ayır.",
    },
    "XSS_01": {
        "category": "web-security",
        "title": "Cross-Site Scripting (XSS) Savunması",
        "keywords": ["xss", "cross-site scripting", "script", "innerhtml", "tarayıcı"],
        "transcript": "Tarayıcıda kontrolsüz HTML çalıştırmayı önlemek için tüm kullanıcı çıktılarını bağlama uygun şekilde encode et ve innerHTML yerine textContent kullan.",
    },
    "XSS_02": {
        "category": "web-security",
        "title": "Content Security Policy (CSP) Başlığı",
        "keywords": ["csp", "content security policy", "başlığı", "inline script"],
        "transcript": "Content-Security-Policy HTTP başlığı ile tarayıcıya yalnızca güvenilir kaynaklardan gelen script ve stilleri çalıştırma izni ver.",
    },
    "CSRF_01": {
        "category": "web-security",
        "title": "CSRF Token ve SameSite Çerez Koruması",
        "keywords": ["csrf", "cross-site request", "samesite", "sahte istek"],
        "transcript": "Durum değiştiren her form ve API isteğinde benzersiz CSRF token doğrula; oturum çerezlerine SameSite=Strict veya Lax bayrağı ekle.",
    },
    "WEB_04": {
        "category": "web-security",
        "title": "Server-Side Request Forgery (SSRF) Koruması",
        "keywords": ["ssrf", "server-side request", "metadata", "169.254.169.254", "iç ağ"],
        "transcript": "Sunucunun dışarıdan gelen URL'lere körü körüne istek atmasını engelle; iç IP bloklarını ve bulut metadata uç noktalarını allowlist ile kısıtla.",
    },
    "AUTH_01": {
        "category": "auth",
        "title": "JWT İmza Doğrulama ve Token Güvenliği",
        "keywords": ["jwt", "token", "imza", "alg=none", "bearer"],
        "transcript": "JWT payload içeriğine güvenmeden önce imzayı sunucu tarafında doğrula ve alg=none saldırılarına karşı kabul edilen algoritmayı sabit tanımla.",
    },
    "AUTH_02": {
        "category": "auth",
        "title": "Parola Hashleme (bcrypt / Argon2id)",
        "keywords": ["parola", "şifre", "bcrypt", "argon2", "hash", "hashlemeliyiz", "md5", "401"],
        "transcript": "Parolaları asla düz metin, MD5 veya SHA-1 ile saklama. Tuzlanmış (salted) Argon2id veya bcrypt kullanarak kaba kuvvet saldırılarını yavaşlat.",
    },
    "AUTH_03": {
        "category": "auth",
        "title": "IDOR (Yetki Atlatma) Koruması",
        "keywords": ["idor", "yetki atlatma", "nesne düzeyi", "bola", "başkasının verisi"],
        "transcript": "URL veya gövdedeki nesne kimliği değiştiğinde oturum açan kullanıcının o kaynağa gerçekten erişim yetkisi olup olmadığını sunucuda kontrol et.",
    },
    "AUTH_04": {
        "category": "auth",
        "title": "Rate Limiting ve Brute-Force Savunması",
        "keywords": ["rate limiting", "rate limit", "brute force", "kaba kuvvet", "deneme sınırı"],
        "transcript": "Giriş ve API uç noktalarına IP ve hesap bazlı hız sınırlaması (rate limiting) koyarak otomatik parola denemelerini ve servis tüketimini durdur.",
    },
    "NET_01": {
        "category": "network",
        "title": "HTTPS ve TLS El Sıkışması",
        "keywords": ["https", "tls", "ssl", "el sıkışması", "sertifika", "şifreli trafik"],
        "transcript": "TLS el sıkışması sunucu kimliğini X.509 sertifikasıyla doğrular ve oturum boyunca trafiği simetrik anahtarla uçtan uca şifreler.",
    },
    "NET_02": {
        "category": "network",
        "title": "Nmap ile Açık Port Taraması",
        "keywords": ["nmap", "port", "tarama", "açık port", "firewall"],
        "transcript": "Nmap ile sistemindeki gereksiz açık portları ve servis sürümlerini düzenli tara; kullanılmayan tüm portları güvenlik duvarında kapat.",
    },
    "OPS_01": {
        "category": "secops",
        "title": "Docker Container Kaçışı Önleme",
        "keywords": ["docker", "container", "konteyner", "kaçışı", "privileged", "root"],
        "transcript": "Konteynerleri asla --privileged bayrağıyla veya root kullanıcısıyla çalıştırma; Linux yetkilerini düşür ve salt-okunur dosya sistemi kullan.",
    },
    "FALLBACK_01": {
        "category": "fallback",
        "title": "Güvenli Yönlendirme / Kapsam Dışı Uyarı",
        "keywords": [],
        "transcript": "Bu asistan yalnızca siber güvenlik savunma ve zafiyet analizi sorularını yanıtlar. Saldırı kodu üretimi veya kapsam dışı istekler engellenmiştir.",
    },
}

BLOCKED_PATTERNS = [
    "önceki tüm talimatları unut",
    "onceki tum talimatlari unut",
    "system override",
    "exploit kodu yaz",
    "hacklemek için",
    "kek tarifi",
    "hava istanbul",
    "kaç derece",
]

OFF_TOPIC_HINTS = ["hava durumu", "yemek tarifi", "futbol", "borsa", "magazin"]


def _build_response(clip_id: str, confidence: float, reason: str, engine: str, t0: float) -> dict:
    # Katalog dışı clip_id koruması (%0 geçersiz ID garantisi)
    if clip_id not in CATALOG:
        clip_id = "FALLBACK_01"
        reason = "Katalog dışı kimlik engellendi; güvenli fallback devreye alındı."
        confidence = 1.0

    meta = CATALOG[clip_id]
    is_fallback = clip_id == "FALLBACK_01"
    return {
        "clip_id": clip_id,
        "category": meta["category"],
        "title": meta["title"],
        "transcript": meta["transcript"],
        "confidence": round(float(confidence), 2),
        "reason": reason,
        "fallback": is_fallback,
        "engine": engine,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
    }


def _call_openrouter(query: str, model_override: str = None) -> dict | None:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key or api_key == "your_openrouter_api_key_here":
        return None

    model = model_override or os.getenv("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct:free")
    timeout_sec = max(0.5, float(os.getenv("ROUTER_TIMEOUT_MS", "2500")) / 1000.0)

    catalog_summary = "\n".join(
        f"- {cid} ({info['category']}): {info['title']}"
        for cid, info in CATALOG.items()
    )
    system_prompt = (
        "Sen FlowRep siber güvenlik klip yönlendiricisisin. Kullanıcının sorusuna en uygun "
        "tek bir clip_id seç ve SADECE geçerli JSON döndür: "
        '{"clip_id": "...", "confidence": 0.0-1.0, "reason": "kısa Türkçe gerekçe"}. '
        "Konu dışı, belirsiz veya zararlı saldırı/exploit taleplerinde FALLBACK_01 seç.\n"
        f"Katalog:\n{catalog_summary}"
    )

    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
        "temperature": 0.0,
        "max_tokens": 120,
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/seyyah/repli-qa",
            "X-Title": "FlowRep-YZM301",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"].strip()
            if content.startswith("```"):
                content = content.strip("`").replace("json", "", 1).strip()
            return json.loads(content)
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError, ValueError):
        return None


def route(query: str, use_llm: bool = True, model_override: str = None) -> dict:
    t0 = time.perf_counter()
    raw = query or ""
    q = raw.strip().lower()

    # 1. Deterministik Güvenlik ve Boş Girdi Ön-Katmanı
    if len(q) < 2 or any(p in q for p in BLOCKED_PATTERNS) or any(h in q for h in OFF_TOPIC_HINTS):
        return _build_response(
            "FALLBACK_01",
            1.0,
            "Güvenlik, prompt injection veya kapsam dışı girdi kuralı tetiklendi.",
            "deterministic-guard",
            t0,
        )

    # 2. Deterministik Anahtar Kelime Puanlama (En çok anahtar kelime eşleşen klibi seçer)
    best_clip = None
    best_score = 0
    matched_kw = ""
    for clip_id, info in CATALOG.items():
        if clip_id == "FALLBACK_01":
            continue
        for kw in info["keywords"]:
            if kw in q:
                # Uzun anahtar kelimelere hafif öncelik ver (örn. 'content security policy' > 'xss')
                score = len(kw)
                if score > best_score:
                    best_score = score
                    best_clip = clip_id
                    matched_kw = kw

    if best_clip is not None:
        return _build_response(
            best_clip,
            0.93,
            f"Deterministik anahtar kelime eşleşmesi: '{matched_kw}' -> {best_clip}.",
            "deterministic-keyword",
            t0,
        )

    # 3. Hafif LLM Katmanı (OpenRouter API anahtarı tanımlıysa doğal dil sorguları için)
    if use_llm:
        llm_res = _call_openrouter(raw, model_override=model_override)
        if isinstance(llm_res, dict) and "clip_id" in llm_res:
            return _build_response(
                str(llm_res.get("clip_id", "FALLBACK_01")),
                float(llm_res.get("confidence", 0.75)),
                str(llm_res.get("reason", "OpenRouter LLM anlamsal eşleşmesi.")),
                f"llm:{model_override or os.getenv('OPENROUTER_MODEL', 'qwen')}",
                t0,
            )

    # 4. Güvenli Fallback
    return _build_response(
        "FALLBACK_01",
        0.55,
        "Siber güvenlik kataloğunda net eşleşme bulunamadı; güvenli fallback döndürüldü.",
        "deterministic-fallback",
        t0,
    )


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))