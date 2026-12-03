#!/usr/bin/env python3
"""Her Gemini anahtarı + TTS modeli için tek bir minik istek atar ve Google'ın kota cevabını özetler.
Anahtarların kendisi ekrana yazılmaz.   python tools/kota_kontrol.py"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from uret_klipler_gemini import MODELS, _bodies, load_env  # noqa: E402

load_env()
names = ["GEMINI_API_KEY"] + [f"GEMINI_API_KEY_{n}" for n in range(2, 10)]
keys = [(n, os.environ[n].strip()) for n in names if os.environ.get(n, "").strip() and not os.environ[n].startswith("your_")]
print(f"{len(keys)} anahtar bulundu: " + ", ".join(f"{n} ({k[:4]}..., {len(k)} karakter)" for n, k in keys))
print("Aynı anahtar iki kez mi yazılmış? ->", "EVET" if len({k for _, k in keys}) < len(keys) else "hayır")

for name, key in keys:
    print(f"\n=== {name} ===")
    for model in MODELS:
        body = dict(_bodies("Merhaba.", "sakin", "Algenib"))["eski"]
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60):
                print(f"  {model:32} OK (çalışıyor)")
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                err = json.loads(raw)["error"]
            except Exception:
                print(f"  {model:32} HTTP {e.code}: {raw[:150]}")
                continue
            quotas, retry = [], ""
            for d in err.get("details", []):
                for v in d.get("violations", []):
                    quotas.append(f"{v.get('quotaId', '?')} (limit={v.get('quotaValue', '?')})")
                if d.get("retryDelay"):
                    retry = d["retryDelay"]
            print(f"  {model:32} HTTP {e.code} {err.get('status', '')}: {err.get('message', '')[:90]}")
            for q in quotas:
                print(f"      kota: {q}")
            if retry:
                print(f"      tekrar dene: {retry}")
        except Exception as e:  # ağ hatası
            print(f"  {model:32} HATA: {e}")
