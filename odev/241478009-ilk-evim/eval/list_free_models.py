#!/usr/bin/env python3
"""OpenRouter'da ŞU AN ücretsiz olan modelleri listeler (anahtar gerekmez).

Ücretsiz model listesi sık değişiyor; .env'deki OPENROUTER_MODELS'i buradan seçin.
  python3 eval/list_free_models.py
"""

import json
import urllib.request

with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=20) as resp:
    models = json.loads(resp.read().decode("utf-8"))["data"]

free = []
for m in models:
    if not m["id"].endswith(":free"):
        continue
    if "text" not in m.get("architecture", {}).get("output_modalities", ["text"]):
        continue
    params = m.get("supported_parameters") or []
    schema = "evet" if ("structured_outputs" in params or "response_format" in params) else "hayır"
    free.append((schema != "evet", m["id"], schema))

print(f"{'JSON şeması':<12} model ID")
for _, mid, schema in sorted(free):
    print(f"{schema:<12} {mid}")
print(f"\nToplam {len(free)} ücretsiz model. 'evet' olanlar tercih edilir; iki FARKLI firmadan seçin.")
