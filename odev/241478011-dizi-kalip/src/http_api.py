"""HTTP katmanı: hem Vercel fonksiyonu (api/route.py) hem yerel sunucu (dev_server.py) bunu kullanır.

Router'a sadece metni verir; sözleşmeyi bozmadan JSON döndürür.
API anahtarı yalnızca sunucuda okunur, tarayıcıya hiç gitmez.
"""

import json
import time
from collections import deque

import router

MAX_BODY = 2_000
RATE_LIMIT = 20          # IP başına ...
RATE_WINDOW_S = 60       # ... bu kadar saniyede
_hits: dict[str, deque] = {}


def _rate_limited(ip: str) -> bool:
    now = time.time()
    q = _hits.setdefault(ip, deque())
    while q and now - q[0] > RATE_WINDOW_S:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


def handle(body: bytes, ip: str = "local") -> tuple[int, dict]:
    if len(body) > MAX_BODY:
        return 413, {"error": "İstek çok büyük"}
    if _rate_limited(ip):
        return 429, {"error": "Çok fazla istek, biraz bekle"}
    try:
        data = json.loads(body.decode("utf-8") or "{}")
        query = data.get("query", "")
        if not isinstance(query, str):
            raise ValueError
    except (ValueError, UnicodeDecodeError, AttributeError):
        return 400, {"error": "Beklenen gövde: {\"query\": \"...\"}"}
    return 200, router.route(query)
