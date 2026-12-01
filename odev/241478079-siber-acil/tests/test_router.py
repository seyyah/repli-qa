"""Deterministik ve hibrit LLM yonlendirme testleri."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import run_router_batch


def test_deterministic_routing_across_all_12_categories():
    cases = [
        ("Linux dosya izinleri chmod ve systemctl kontrolu", "linux-001", "linux"),
        ("Linux sunucumda SSH baglantisi basarisiz oluyor.", "ssh-001", "ssh"),
        ("Git reset --hard sonrasi reflog ile kurtarma", "git-001", "git"),
        ("SQL veritabaninda least privilege ve GRANT/REVOKE", "sql-001", "sql-security"),
        ("CSRF token ve HttpOnly cookie guvenligi", "web-001", "web-security"),
        ("XSS saldirisi innerHTML yerine nasil onlenir?", "xss-001", "xss"),
        ("SQL Injection savunmasinda prepared statement", "sqli-001", "sqli-defense"),
        ("Network troubleshooting icin traceroute ve tcpdump", "net-001", "network"),
        ("DNS kayitlari dig ve DNSSEC dogrulamasi", "dns-001", "dns"),
        ("UFW firewall kurallari ve rate limiting", "fw-001", "firewall"),
        ("OWASP Top 10 IDOR ve SSRF savunmasi", "owasp-001", "owasp"),
        ("Guvenli kodlama Argon2 parola hash ve girdi dogrulama", "sec-001", "secure-coding"),
    ]
    results = run_router_batch(
        [{"id": str(i), "query": q, "options": {"deterministicOnly": True}} for i, (q, _, _) in enumerate(cases)]
    )
    for res, (_, exp_clip, exp_cat) in zip(results, cases):
        d = res["decision"]
        assert d["clip_id"] == exp_clip
        assert d["category"] == exp_cat
        assert d["fallback"] is False
        assert 0.0 <= d["confidence"] <= 1.0


def test_mock_llm_valid_selection(mock_openrouter_server):
    url, state = mock_openrouter_server
    state["status"] = 200
    state["body"] = {
        "choices": [
            {
                "message": {
                    "content": '{"clip_id":"fw-001","category":"firewall","confidence":0.88,"reason":"Firewall kurali sorusu.","fallback":false}'
                }
            }
        ]
    }
    res = run_router_batch(
        [
            {
                "id": "llm-1",
                "query": "Sunucu disariya istenmeyen trafik aciyor",
                "options": {"forceLlm": True, "apiKey": "mock-key", "baseUrl": url},
            }
        ]
    )[0]
    assert res["decision"]["clip_id"] == "fw-001", f"Beklenmeyen karar: {res}"
    assert res["decision"]["fallback"] is False
    assert res["meta"]["stage"] == "llm"
