"""Settings from .env (minimal parser, no dependency) overridden by real environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from src.catalog import ROOT

ENV_PATH = ROOT / ".env"


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    model: str
    model_b: str | None
    timeout_ms: int
    port: int
    host: str = "127.0.0.1"
    rate_limit_per_min: int = 30
    llm_daily_budget: int = 0  # 0 = unlimited


def load_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not Path(path).exists():
        return values
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def get_settings(env_path: Path = ENV_PATH) -> Settings:
    file_values = load_env(env_path)

    def get(name: str, default: str = "") -> str:
        return os.environ.get(name, file_values.get(name, default)).strip()

    return Settings(
        api_key=get("OPENROUTER_API_KEY") or None,
        model=get("OPENROUTER_MODEL", "qwen/qwen3.7-flash"),
        model_b=get("OPENROUTER_MODEL_B") or None,
        timeout_ms=int(get("ROUTER_TIMEOUT_MS", "2500") or 2500),
        port=int(get("PORT", "8000") or 8000),
        host=get("HOST", "127.0.0.1") or "127.0.0.1",
        rate_limit_per_min=int(get("RATE_LIMIT_PER_MIN", "30") or 30),
        llm_daily_budget=int(get("LLM_DAILY_BUDGET", "0") or 0),
    )
