"""Configuration loader for Futbol Kural & Taktik Rehberi (.env + environment variables)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def load_dotenv(env_path: Path | None = None) -> dict[str, str]:
    """Parse a local .env file without external dependencies."""
    target = env_path or (BASE_DIR / ".env")
    loaded: dict[str, str] = {}
    if not target.is_file():
        return loaded
    for raw_line in target.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value
            loaded[key] = value
    return loaded


@dataclass(frozen=True)
class Settings:
    """Validated runtime settings."""

    gemini_api_key: str
    gemini_model: str
    openrouter_api_key: str
    openrouter_model: str
    openrouter_secondary_model: str
    llm_timeout_sec: float
    host: str
    port: int
    db_path: Path


def get_settings() -> Settings:
    """Load and validate application settings."""
    load_dotenv()
    try:
        timeout = max(0.2, min(15.0, float(os.environ.get("LLM_TIMEOUT_SEC", "1.8"))))
    except ValueError:
        timeout = 1.8

    try:
        port = int(os.environ.get("PORT", "8080"))
        if not (1 <= port <= 65535):
            port = 8080
    except ValueError:
        port = 8080

    raw_db = os.environ.get("DB_PATH", "data/triage.db")
    db_path = Path(raw_db)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    return Settings(
        gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
        gemini_model=os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip(),
        openrouter_api_key=os.environ.get("OPENROUTER_API_KEY", "").strip(),
        openrouter_model=os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct").strip(),
        openrouter_secondary_model=os.environ.get(
            "OPENROUTER_SECONDARY_MODEL", "google/gemini-2.0-flash-001"
        ).strip(),
        llm_timeout_sec=timeout,
        host=os.environ.get("HOST", "127.0.0.1").strip() or "127.0.0.1",
        port=port,
        db_path=db_path,
    )
