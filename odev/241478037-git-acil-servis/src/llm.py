"""OpenRouter istemcisi ve .env okuyucu (yalnız standart kütüphane)."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_URL = "https://openrouter.ai/api/v1/chat/completions"


def load_env(path: Path = ROOT / ".env") -> dict:
    """Basit KEY=VALUE okuyucu. Ortamda zaten tanımlı değişkenler önceliklidir."""
    env = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith(("OPENROUTER_", "ROUTER_", "PORT"))})
    return env


def openrouter_llm(api_key: str, model: str, timeout_s: float):
    """Router'ın beklediği (system, user) -> metin fonksiyonunu döndürür."""

    def call(system: str, user: str) -> str:
        body = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "max_tokens": 150,
            "reasoning": {"effort": "none", "exclude": True},
        }
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-Title": "git-acil-servis (YZM301 repli-qa)",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"].get("content") or ""

    return call


def build_router(mode: str = "hybrid", model: str | None = None):
    """mode='rules' → LLM'siz; 'hybrid' → anahtar varsa LLM katmanı açık."""
    from router import Router

    env = load_env()
    timeout_s = int(env.get("ROUTER_TIMEOUT_MS", "2500")) / 1000
    key = env.get("OPENROUTER_API_KEY", "")
    model = model or env.get("OPENROUTER_MODEL", "qwen/qwen3.7-flash")
    if mode == "rules" or not key:
        return Router(timeout_s=timeout_s)
    return Router(llm=openrouter_llm(key, model, timeout_s), timeout_s=timeout_s, model_name=model)
