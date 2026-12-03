#!/usr/bin/env python3
"""
Gemini TTS ile klip üretici: karakterlere "nasıl konuşacaklarını" tarif ederek daha insansı ses üretir.

  1) aistudio.google.com -> "Get API key" -> anahtarı .env içine GEMINI_API_KEY=... olarak yaz
  2) pip install imageio-ffmpeg        (isteğe bağlı: WAV'ı küçük mp3'e çevirir)
  3) python tools/uret_klipler_gemini.py --deneme      # sesleri dene, klipler/_deneme/ içine
     python tools/uret_klipler_gemini.py --hayriye-ses Achernar   # hepsini üret
     python tools/uret_klipler_gemini.py --only CAMASIR --force                           # tek klibi yenile

Zaten var olan klipler atlanır; kota dolarsa script durur, sonra aynı komutla kaldığı yerden devam eder.
Yalnızca Python standart kütüphanesi (+ isteğe bağlı imageio-ffmpeg) kullanır.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview",
          "gemini-2.5-flash-preview-tts"]

STYLE = {
    "hayriye": ("Elli yaşlarında, yıllardır öğrenci yurdunda çalışan sıcak kalpli bir kantinci teyze gibi konuş. "
                "Samimi, şefkatli, hafif gülümseyerek ve biraz da takılarak; doğal Türkçe konuşma temposuyla, "
                "cümle aralarında küçük doğal duraklamalarla. Spiker gibi değil, mahalleden bir teyze gibi."),
    "nizamettin": ("Elli beş yaşlarında, tok ve kalın sesli, ağırbaşlı ama babacan bir yurt kapı görevlisi amca gibi konuş. "
                   "Sakin, biraz yavaş, hafif sert ama içten ve sevecen; doğal Türkçe konuşma temposuyla. "
                   "Spiker gibi değil, kapıda çay içen bir amca gibi."),
}
SAFETY_STYLE = ("Şimdi ciddi bir durum var: sakin, yumuşak, yavaş ve güven veren bir sesle konuş. "
                "Espri yok, telaş yok; karşındakini sakinleştir.")
LOOP_STYLE = "Kendi kendine mırıldanarak, düşünceli ve rahat bir şekilde, sanki bir iş yaparken konuşuyormuş gibi."

DENEME = {"hayriye": ["Gacrux", "Sulafat", "Vindemiatrix", "Achernar"],
          "nizamettin": ["Algenib", "Charon", "Orus", "Alnilam"]}


def load_env():
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class QuotaError(Exception):
    pass


def _post(model: str, body: dict, key: str) -> dict:
    req = urllib.request.Request(API.format(model=model), data=json.dumps(body).encode("utf-8"),
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        if e.code == 429:
            raise QuotaError(msg) from e
        raise RuntimeError(f"HTTP {e.code}: {msg[:400]}") from e


def _bodies(text: str, style: str, voice: str):
    """Yeni (3.8: speech_metadata + voice) ve eski (prebuiltVoiceConfig + metin içi tarif) istek biçimleri."""
    yield "yeni", {
        "contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": style}}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voice}}},
    }
    yield "eski", {
        "contents": [{"parts": [{"text": f"{style}\nŞu metni aynen oku:\n{text}"}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
    }


def _audio_from(resp: dict) -> bytes:
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                raw = base64.b64decode(inline["data"])
                if raw[:4] == b"RIFF":
                    return raw
                rate = int(re.search(r"rate=(\d+)", inline.get("mimeType", "") or "rate=24000").group(1))
                buf = io.BytesIO()
                with wave.open(buf, "wb") as w:  # başlıksız 16-bit PCM -> WAV
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
                return buf.getvalue()
    raise RuntimeError(f"yanıtta ses yok: {json.dumps(resp)[:300]}")


class TTS:
    """(anahtar, model) yuvalarını sırayla kullanır. Dakikalık kota -> bekle; günlük kota -> sonraki yuvaya geç.
    Önce aynı modeli tüm anahtarlarda dener (ses tutarlılığı), sonra bir sonraki modele geçer."""

    def __init__(self, keys: list[str], model: str | None):
        models = [model] if model else MODELS
        self.keys = keys
        self.slots = [(k, m) for m in models for k in keys]
        self.dead: set[int] = set()
        self.fmt: dict[str, str] = {}  # model -> çalışan istek biçimi
        self.last = None

    def synth(self, text: str, style: str, voice: str) -> bytes:
        errors = []
        for i, (key, model) in enumerate(self.slots):
            if i in self.dead:
                continue
            fmts = [self.fmt[model]] if model in self.fmt else ["yeni", "eski"]
            for fmt in fmts:
                body = dict(_bodies(text, style, voice))[fmt]
                for attempt in range(4):
                    try:
                        audio = _audio_from(_post(model, body, key))
                        self.fmt[model] = fmt
                        if self.last != i:
                            print(f"  (anahtar #{self.keys.index(key) + 1}, "
                                  f"model: {model}, biçim: {fmt})")
                            self.last = i
                        return audio
                    except QuotaError as e:
                        msg = e.args[0]
                        per_minute = "PerMinute" in msg and "PerDay" not in msg
                        if per_minute and attempt < 3:
                            wait = 20 * (attempt + 1)
                            print(f"  dakikalık kota doldu, {wait} sn bekleniyor...")
                            time.sleep(wait)
                            continue
                        print(f"  bu anahtar/model için kota bitti ({model}) -> sıradakine geçiliyor")
                        self.dead.add(i)
                        break
                    except RuntimeError as e:
                        errors.append(f"{model}/{fmt}: {str(e)[:160]}")
                        break
                if i in self.dead:
                    break
            else:
                self.dead.add(i)  # bu model hiçbir biçimde çalışmadı
        if len(self.dead) == len(self.slots):
            raise QuotaError("Tüm anahtar/model yuvalarının kotası bitti.\n  " + "\n  ".join(errors[-4:]))
        raise RuntimeError("Hiçbir model/biçim çalışmadı:\n  " + "\n  ".join(errors[-6:]))


def to_mp3(wav: bytes, out: Path) -> Path:
    """imageio-ffmpeg kuruluysa 64 kbps mp3'e çevirir (dosya ~10 kat küçülür), değilse WAV bırakır."""
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        mp3 = out.with_suffix(".mp3")
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "wav", "-i", "pipe:0", "-ac", "1",
                        "-b:a", "64k", str(mp3)], input=wav, check=True)
        out.with_suffix(".wav").unlink(missing_ok=True)
        return mp3
    except ImportError:
        wav_path = out.with_suffix(".wav")
        wav_path.write_bytes(wav)
        return wav_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deneme", action="store_true", help="her karakter için 4 sesi KARSILAMA metniyle dene")
    ap.add_argument("--hayriye-ses", default=os.environ.get("HAYRIYE_VOICE", "Achernar"))
    ap.add_argument("--nizamettin-ses", default=os.environ.get("NIZAMETTIN_VOICE", "Algenib"))
    ap.add_argument("--model", default=None, help="belirli bir model zorla (varsayılan: sırayla dene)")
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--bekle", type=float, default=4.0, help="istekler arası bekleme (sn), kota için")
    args = ap.parse_args()
    load_env()
    # GEMINI_API_KEY, GEMINI_API_KEY_2 ... GEMINI_API_KEY_9 (her biri ayrı Google Cloud projesinden = ayrı kota)
    names = ["GEMINI_API_KEY"] + [f"GEMINI_API_KEY_{n}" for n in range(2, 10)]
    keys = [os.environ[n].strip() for n in names if os.environ.get(n, "").strip() and not os.environ[n].startswith("your_")]
    keys = list(dict.fromkeys(keys))
    if not keys:
        sys.exit("GEMINI_API_KEY bulunamadı. .env dosyasına GEMINI_API_KEY=... satırını ekle.")
    print(f"{len(keys)} anahtar bulundu.")

    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    tts = TTS(keys, args.model or os.environ.get("GEMINI_TTS_MODEL") or None)

    if args.deneme:
        d = ROOT / "klipler" / "_deneme"
        d.mkdir(parents=True, exist_ok=True)
        welcome = {c["clip_id"]: c for c in cat["clips"]}["KARSILAMA"]["text"]
        for ch, voices in DENEME.items():
            if ch not in welcome:
                continue
            for v in voices:
                print(f"  {ch} / {v} ...")
                path = to_mp3(tts.synth(welcome[ch], STYLE[ch], v), d / f"{ch}_{v}")
                print(f"    -> {path.relative_to(ROOT)}")
                time.sleep(args.bekle)
        print(f"\nBitti. Dinlemek için:  explorer klipler\\_deneme")
        return

    voices = {"hayriye": args.hayriye_ses, "nizamettin": args.nizamettin_ses}
    only = {x.strip().upper() for x in args.only.split(",") if x.strip()}
    jobs = []
    for ch in cat["characters"]:
        d = ROOT / "klipler" / ch
        d.mkdir(parents=True, exist_ok=True)
        items = [(c["clip_id"], c["text"][ch], SAFETY_STYLE if c.get("safety") else STYLE[ch]) for c in cat["clips"]]
        items.append(("BEKLEME", cat["characters"][ch]["loop_text"], STYLE[ch] + " " + LOOP_STYLE))
        for cid, text, style in items:
            if only and cid not in only:
                continue
            (d / f"{cid}.txt").write_text(text + "\n", encoding="utf-8")
            done = (d / f"{cid}.gemini").exists()  # Gemini ile üretildiğini işaretler (eski edge-tts klipleri yenilenir)
            if done and not args.force:
                continue
            jobs.append((ch, cid, text, style))

    print(f"{len(jobs)} klip üretilecek (" + ", ".join(f"{ch}: {voices[ch]}" for ch in cat["characters"]) + ")")
    for i, (ch, cid, text, style) in enumerate(jobs, 1):
        d = ROOT / "klipler" / ch
        try:
            audio = tts.synth(text, style, voices[ch])
        except QuotaError as e:
            sys.exit(f"\nKota doldu ({i - 1}/{len(jobs)} üretildi). .env'e yeni bir projeden GEMINI_API_KEY_2 gibi "
                     f"anahtar ekleyip aynı komutu çalıştır, kaldığı yerden devam eder.\n{e.args[0][:300]}")
        for old in (d / f"{cid}.mp3", d / f"{cid}.wav"):
            old.unlink(missing_ok=True)
        path = to_mp3(audio, d / cid)
        (d / f"{cid}.gemini").write_text(voices[ch] + "\n", encoding="utf-8")
        print(f"  [{i}/{len(jobs)}] {path.relative_to(ROOT)}")
        time.sleep(args.bekle)
    print("Bitti.")


if __name__ == "__main__":
    main()
