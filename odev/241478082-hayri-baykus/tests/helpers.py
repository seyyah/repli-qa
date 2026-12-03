"""Test yardımcıları: yol ayarı, veri yükleme, sahte LLM istemcisi."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import llm  # noqa: E402,F401
from router import Router  # noqa: E402,F401


def load(name: str) -> list[dict]:
    return json.loads((ROOT / "tests" / name).read_text(encoding="utf-8"))


def canonical_sha256(data) -> str:
    """Satır sonundan (CRLF/LF) ve girintiden bağımsız özet: Windows ve CI aynı sonucu üretir."""
    blob = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


class FakeLLM:
    """OpenRouter yerine geçen sahte istemci: sabit yanıt döndürür ya da istisna fırlatır."""
    model = "fake/test-model"

    def __init__(self, reply=None, exc=None):
        self.reply, self.exc, self.calls = reply, exc, 0

    def choose(self, query, menu, candidates):
        self.calls += 1
        if self.exc:
            raise self.exc
        return llm.parse_strict(json.dumps(self.reply), {m["clip_id"] for m in menu})


AMBIGUOUS = "odaklanamıyorum"   # tek zayıf sinyal (puan < MIN_RULE_SCORE) → LLM katmanına gider
