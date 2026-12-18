"""Tek soru dene: python src/cli.py "yanlışlıkla reset --hard attım" [--rules]"""

import json
import sys

from llm import build_router

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu (cp1254) Türkçe JSON'u yazamıyor
    args = [a for a in sys.argv[1:] if a != "--rules"]
    router = build_router("rules" if "--rules" in sys.argv else "hybrid")
    print(json.dumps(router.route(" ".join(args)), ensure_ascii=False, indent=2))
