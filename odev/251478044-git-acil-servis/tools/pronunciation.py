"""TTS okunuş sözlüğü (tools/pronunciation.json). Yalnızca standart kütüphane: testler de kullanır.

Kurallar: en uzun anahtar önce, TEK geçişte eşleşir (bir kaydın çıktısı tekrar çevrilmez);
harfle başlayan/biten anahtarlar kelime sınırında eşleşir; büyük/küçük harf duyarsız;
'_' ile başlayan anahtarlar açıklamadır, yok sayılır.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

PRONUNCIATION = Path(__file__).resolve().parent / "pronunciation.json"
WORD_CHARS = "0-9A-Za-zÇĞİÖŞÜçğıöşü"


def load_pronunciation(path: Path = PRONUNCIATION) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def compile_pronunciation(table: dict):
    keys = sorted(table, key=len, reverse=True)  # aynı konumda en uzun anahtar kazanır
    parts = []
    for k in keys:
        pre = f"(?<![{WORD_CHARS}])" if k[0].isalnum() else ""
        post = f"(?![{WORD_CHARS}])" if k[-1].isalnum() else ""
        parts.append(pre + re.escape(k) + post)
    lookup = {k.lower(): v for k, v in table.items()}
    return re.compile("|".join(parts), re.IGNORECASE), lookup


def apply_pronunciation(text: str, compiled) -> str:
    rx, lookup = compiled
    return rx.sub(lambda m: lookup.get(m.group(0).lower(), m.group(0)), text)
