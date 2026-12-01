"""Node.js yonlendiricisini alt surec olarak toplu calistiran kopru modul."""

import json
import os
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLI_PATH = PROJECT_ROOT / "src" / "cli.js"
CATALOG_PATH = PROJECT_ROOT / "src" / "clips" / "catalog.json"


def run_router_batch(items: list[dict], env_overrides: dict | None = None) -> list[dict]:
    env = os.environ.copy()
    env.pop("OPENROUTER_API_KEY", None)
    if env_overrides:
        env.update(env_overrides)

    stdin_data = "\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n"
    proc = subprocess.run(
        ["node", str(CLI_PATH), "--batch"],
        input=stdin_data,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
        timeout=20,
    )
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

