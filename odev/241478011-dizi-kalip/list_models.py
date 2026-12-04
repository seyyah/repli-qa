#!/usr/bin/env python3
"""Kullanılabilir ücretsiz modelleri listeler ve API anahtarlarının çalıştığını kontrol eder.

  python list_models.py

Anahtarları ekrana YAZMAZ. Çıkan adları .env içindeki LLM_MODEL satırına yazarsın.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from eval import load_env  # noqa: E402

load_env(ROOT / ".env")

PREFERRED = ("qwen", "llama", "mistral", "gemma", "deepseek")


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "dizi-kalip/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def openrouter():
    print("== OpenRouter: ücretsiz (:free) modeller ==")
    try:
        data = get("https://openrouter.ai/api/v1/models")["data"]
    except Exception as e:  # noqa: BLE001
        print("  Liste alınamadı:", e)
        return
    free = sorted(m["id"] for m in data if m["id"].endswith(":free"))
    good = [m for m in free if any(p in m for p in PREFERRED)]
    for m in (good or free)[:15]:
        print("  openrouter:" + m)
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key or key.startswith("buraya"):
        print("  ! OPENROUTER_API_KEY .env içinde yok")
        return
    try:
        info = get("https://openrouter.ai/api/v1/key", {"Authorization": f"Bearer {key}"})["data"]
        print(f"  Anahtar çalışıyor ✓ (ücretsiz hesap: {info.get('is_free_tier')}, limit: {info.get('limit')})")
    except urllib.error.HTTPError as e:
        print(f"  ! Anahtar reddedildi (HTTP {e.code}). .env'deki anahtarı kontrol et.")


def gemini():
    print("\n== Gemini (Google AI Studio) ==")
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key or key.startswith("buraya"):
        print("  ! GEMINI_API_KEY .env içinde yok")
        return
    try:
        data = get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                   {"x-goog-api-key": key})["models"]
    except urllib.error.HTTPError as e:
        print(f"  ! Anahtar reddedildi (HTTP {e.code}). .env'deki anahtarı kontrol et.")
        return
    names = [m["name"].removeprefix("models/") for m in data
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    flash = [n for n in names if "flash" in n and "image" not in n and "tts" not in n and "live" not in n]
    print("  Anahtar çalışıyor ✓")
    for n in (flash or names)[:12]:
        print("  gemini:" + n)


def groq():
    print("\n== Groq ==")
    key = os.environ.get("GROQ_API_KEY", "")
    if not key or key.startswith("buraya"):
        print("  ! GROQ_API_KEY .env içinde yok")
        return
    try:
        data = get("https://api.groq.com/openai/v1/models", {"Authorization": f"Bearer {key}"})["data"]
    except urllib.error.HTTPError as e:
        print(f"  ! Anahtar reddedildi (HTTP {e.code}). .env'deki anahtarı kontrol et.")
        return
    print("  Anahtar çalışıyor ✓")
    skip = ("whisper", "tts", "guard", "embed", "vision")
    for m in sorted(x["id"] for x in data if not any(k in x["id"] for k in skip))[:15]:
        print("  groq:" + m)


if __name__ == "__main__":
    openrouter()
    gemini()
    groq()
    print("\nBu listeden birer tane seçip bana yaz (anahtarları değil, sadece model adlarını).")
