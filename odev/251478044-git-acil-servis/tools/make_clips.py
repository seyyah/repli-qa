"""Katalogdaki tüm klipleri tekrar üretilebilir şekilde mp4'e çevirir.

Kullanım:
  python tools/make_clips.py [--only GA01,SYS-LOOP] [--voice tr-TR-AhmetNeural] [--rate +10%] [--crf 28] [--width 1280]

Ses:     clips/voice_src/<clip_id>.(wav|mp3|m4a) varsa o kullanılır (öğrencinin kendi kaydı);
         yoksa transkript tools/pronunciation.json ile okunuşa çevrilip edge-tts ile seslendirilir.
Görüntü: Pillow ile kareler (üst bant, terminal kutusu = screen_commands, altyazı) + ffmpeg concat.
SYS-LOOP: 6-10 sn, ses ve video aynı uzunlukta, ilk ve son kare aynı fazda (kesintisiz döngü).
Gereken:  ffmpeg/ffprobe PATH'te, pip install -r tools/requirements-media.txt
"""
from __future__ import annotations

import argparse
import array
import asyncio
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from collections import OrderedDict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "clips" / "catalog.json"
MEDIA_DIR = ROOT / "clips" / "media"
VOICE_DIR = ROOT / "clips" / "voice_src"
PRONUNCIATION = ROOT / "tools" / "pronunciation.json"

FPS = 10
SAMPLE_RATE = 24000
LEAD_S = 0.25            # içerik kliplerinde konuşmadan önceki sessizlik
TAIL_S = 0.6             # konuşmadan sonraki sessizlik
LOOP_MIN_S, LOOP_MAX_S, LOOP_TARGET_S = 6.0, 10.0, 8.0
BREATH_PERIOD_S = 4.0
SIZE_BUDGET_MB = 25.0
VOICE_EXTS = (".wav", ".mp3", ".m4a")

CATEGORY_COLORS = {
    "kurtarma": (31, 122, 77), "geri-alma": (176, 106, 0), "birlestirme": (46, 103, 170),
    "dal-yonetimi": (120, 72, 160), "uzak-repo": (190, 54, 54), "guvenlik": (200, 16, 46),
    "dosya-takibi": (70, 110, 120), "sistem": (60, 70, 82),
}
BG = (15, 35, 41)
INK = (238, 246, 244)
MUTED = (169, 196, 191)
TERM_BG = (10, 14, 18)
TERM_INK = (126, 231, 135)
FLAG_INK = (255, 209, 102)   # tek başına bayraklar (ör. --soft) için

FONT_CANDIDATES = {
    "sans": ["C:/Windows/Fonts/segoeui.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "bold": ["C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "mono": ["C:/Windows/Fonts/consola.ttf", "/System/Library/Fonts/Menlo.ttc",
             "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"],
}


def safe(text: str) -> str:
    """Konsol (cp1254) için güvenli çıktı."""
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def font(kind: str, size: int):
    for path in FONT_CANDIDATES[kind]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


# ----------------------------------------------------------------------------- okunuş sözlüğü
_WORD = "0-9A-Za-zÇĞİÖŞÜçğıöşü"


def load_pronunciation(path: Path = PRONUNCIATION) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def compile_pronunciation(table: dict):
    keys = sorted(table, key=len, reverse=True)  # aynı konumda en uzun anahtar kazanır
    parts = []
    for k in keys:
        pre = f"(?<![{_WORD}])" if k[0].isalnum() else ""
        post = f"(?![{_WORD}])" if k[-1].isalnum() else ""
        parts.append(pre + re.escape(k) + post)
    lookup = {k.lower(): v for k, v in table.items()}
    return re.compile("|".join(parts), re.IGNORECASE), lookup


def apply_pronunciation(text: str, compiled) -> str:
    rx, lookup = compiled
    return rx.sub(lambda m: lookup.get(m.group(0).lower(), m.group(0)), text)


# ----------------------------------------------------------------------------- ses
def run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"{Path(cmd[0]).name} hata verdi: {res.stderr.strip()[-400:]}")


async def _tts(text: str, voice: str, rate: str, out: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def synthesize(text: str, voice: str, rate: str, out: Path, retries: int = 3) -> None:
    last = None
    for attempt in range(retries):
        try:
            asyncio.run(_tts(text, voice, rate, out))
            if out.exists() and out.stat().st_size > 0:
                return
        except Exception as exc:  # ağ hatası vb.
            last = exc
    raise RuntimeError(f"edge-tts başarısız: {type(last).__name__ if last else 'boş çıktı'}")


def to_wav(src: Path, dst: Path) -> None:
    """Mono, 24 kHz, 16 bit PCM; ses seviyesi normalize."""
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(dst)])


def read_samples(path: Path) -> array.array:
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == SAMPLE_RATE
        data = array.array("h")
        data.frombytes(w.readframes(w.getnframes()))
    return data


def trim_silence(samples: array.array, threshold: int = 300) -> array.array:
    """TTS/kayıt başındaki ve sonundaki sessizliği kırp (kendi süremizi biz ekleriz)."""
    start = next((i for i, s in enumerate(samples) if abs(s) > threshold), 0)
    end = next((i for i in range(len(samples) - 1, -1, -1) if abs(samples[i]) > threshold), len(samples) - 1)
    return samples[max(0, start - 240): min(len(samples), end + 480)]


def fade(samples: array.array, ms: int = 15) -> array.array:
    n = min(len(samples) // 2, SAMPLE_RATE * ms // 1000)
    out = array.array("h", samples)
    for i in range(n):
        g = i / n
        out[i] = int(out[i] * g)
        out[-1 - i] = int(out[-1 - i] * g)
    return out


def write_exact(path: Path, speech: array.array, lead_s: float, total_s: float) -> None:
    """Sesi tam total_s uzunluğunda (örnek düzeyinde) yazar: lead sessizlik + konuşma + sessizlik."""
    total = round(total_s * SAMPLE_RATE)
    lead = round(lead_s * SAMPLE_RATE)
    buf = array.array("h", bytes(2 * total))
    seg = speech[: max(0, total - lead)]
    buf[lead: lead + len(seg)] = seg
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(buf.tobytes())


def voice_source(clip_id: str) -> Path | None:
    for ext in VOICE_EXTS:
        p = VOICE_DIR / f"{clip_id}{ext}"
        if p.is_file():
            return p
    return None


def build_speech(clip: dict, voice: str, rate: str, compiled, tmp: Path) -> tuple[array.array, str]:
    own = voice_source(clip["clip_id"])
    raw_wav = tmp / "speech.wav"
    if own is not None:
        to_wav(own, raw_wav)
        source = f"kayit: clips/voice_src/{own.name}"
    else:
        mp3 = tmp / "tts.mp3"
        synthesize(apply_pronunciation(clip["transcript"], compiled), voice, rate, mp3)
        to_wav(mp3, raw_wav)
        source = f"edge-tts ({voice}, {rate})"
    return fade(trim_silence(read_samples(raw_wav))), source


# ----------------------------------------------------------------------------- görüntü
def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, width: int):
        self.w = width
        self.h = width * 9 // 16
        self.s = width / 1280  # ölçek

    def px(self, v: float) -> int:
        return int(round(v * self.s))

    def base(self, clip: dict) -> Image.Image:
        img = Image.new("RGB", (self.w, self.h), BG)
        d = ImageDraw.Draw(img)
        color = CATEGORY_COLORS.get(clip["category"], CATEGORY_COLORS["sistem"])
        band = self.px(88)
        d.rectangle([0, 0, self.w, band], fill=color)
        x = self.px(32)
        f_id, f_title, f_cat = font("bold", self.px(34)), font("sans", self.px(28)), font("bold", self.px(22))
        d.text((x, band // 2), clip["clip_id"], font=f_id, fill=INK, anchor="lm")
        x2 = x + d.textlength(clip["clip_id"], font=f_id) + self.px(20)
        cat = clip["category"].upper()
        cat_w = d.textlength(cat, font=f_cat)
        title = clip["title"]
        max_title = self.w - x2 - cat_w - self.px(80)
        while d.textlength(title, font=f_title) > max_title and len(title) > 4:
            title = title[:-2].rstrip() + "…" if not title.endswith("…") else title[:-2] + "…"
        d.text((x2, band // 2), title, font=f_title, fill=INK, anchor="lm")
        d.text((self.w - self.px(32), band // 2), cat, font=f_cat, fill=INK, anchor="rm")
        return img

    def terminal(self, img: Image.Image, lines: list[str], comment: bool) -> None:
        d = ImageDraw.Draw(img)
        x0, y0, x1, y1 = self.px(80), self.px(124), self.w - self.px(80), self.px(470)
        d.rounded_rectangle([x0, y0, x1, y1], radius=self.px(14), fill=TERM_BG)
        bar = self.px(36)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            cx = x0 + self.px(24) + i * self.px(22)
            r = self.px(7)
            d.ellipse([cx - r, y0 + bar // 2 - r, cx + r, y0 + bar // 2 + r], fill=c)
        f = font("mono", self.px(30))
        line_h = self.px(44)
        y = y0 + bar + self.px(22)
        max_w = x1 - x0 - self.px(64)
        for raw in lines:
            # "$ " yalnızca çalıştırılabilir git komutlarında; tek başına bayrak (--soft) komut gibi görünmesin.
            is_cmd = not comment and raw.startswith("git ")
            prefix = "$ " if is_cmd else "  "
            color = TERM_INK if is_cmd else (MUTED if comment else FLAG_INK)
            for i, part in enumerate(wrap(d, raw, f, max_w - d.textlength(prefix, font=f)) or [""]):
                if y + line_h > y1 - self.px(10):
                    return
                if i == 0 and is_cmd:
                    d.text((x0 + self.px(32), y), prefix, font=f, fill=MUTED)
                xi = x0 + self.px(32) + d.textlength(prefix, font=f)
                d.text((xi, y), part, font=f, fill=color)
                y += line_h

    def subtitle(self, img: Image.Image, text: str) -> None:
        d = ImageDraw.Draw(img)
        top, bottom = self.px(500), self.h - self.px(24)
        max_w = self.w - self.px(160)
        for size in (32, 28, 24, 21):
            f = font("sans", self.px(size))
            lines = wrap(d, text, f, max_w)
            line_h = self.px(size * 1.35)
            if len(lines) * line_h <= bottom - top - self.px(20):
                break
        block_h = len(lines) * line_h
        y = top + (bottom - top - block_h) // 2
        d.rounded_rectangle([self.px(56), top, self.w - self.px(56), bottom], radius=self.px(12), fill=(8, 20, 24))
        for ln in lines:
            d.text((self.w // 2, y + line_h // 2), ln, font=f, fill=INK, anchor="mm")
            y += line_h

    def breathing(self, clip: dict, i: int, n: int, cycles: int, caption: str) -> Image.Image:
        img = self.base(clip)
        d = ImageDraw.Draw(img, "RGBA")
        phase = (1 - math.cos(2 * math.pi * cycles * i / n)) / 2  # 0..1..0, kare n == kare 0
        cx, cy = self.w // 2, self.px(300)
        r_min, r_max = self.px(62), self.px(125)  # en dış halka (1.65 x) üst banda değmez
        r = r_min + (r_max - r_min) * phase
        for k, alpha in ((1.65, 22), (1.4, 40), (1.18, 70)):
            rr = r * k
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(169, 196, 191, alpha))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 246, 244, 235))
        inhale = math.sin(2 * math.pi * cycles * i / n) >= 0
        f = font("bold", self.px(30))
        d.text((cx, cy), "nefes al" if inhale else "nefes ver", font=f, fill=BG, anchor="mm")
        self.subtitle(img, caption)
        return img


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    return parts or [text.strip() or " "]


def allot_frames(weights: list[int], total: int) -> list[int]:
    """Ağırlıklarla orantılı, toplamı tam `total` olan tamsayı kare sayıları."""
    s = sum(weights) or 1
    out, acc, prev = [], 0.0, 0
    for w in weights:
        acc += w / s * total
        cur = round(acc)
        out.append(max(0, cur - prev))
        prev = cur
    out[-1] += total - sum(out)
    return out


# ----------------------------------------------------------------------------- kodlama
def encode(video_args: list[str], wav: Path, out: Path, total_s: float, crf: int) -> None:
    run(["ffmpeg", "-y", "-v", "error", *video_args, "-i", str(wav),
         "-map", "0:v:0", "-map", "1:a:0",
         "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
         "-tune", "stillimage", "-c:a", "aac", "-b:a", "64k",
         "-movflags", "+faststart", "-t", f"{total_s:.3f}", str(out)])


def make_content(clip: dict, canvas: Canvas, speech: array.array, tmp: Path, out: Path, crf: int) -> float:
    speech_s = len(speech) / SAMPLE_RATE
    total_s = math.ceil((LEAD_S + speech_s + TAIL_S) * FPS) / FPS
    n_frames = round(total_s * FPS)
    wav = tmp / "audio.wav"
    write_exact(wav, speech, LEAD_S, total_s)

    sentences = split_sentences(clip["transcript"])
    frames = allot_frames([len(s) for s in sentences], n_frames)
    base = canvas.base(clip)
    cmds = clip.get("screen_commands") or []
    canvas.terminal(base, cmds if cmds else ["# " + clip["title"]], comment=not cmds)

    lines = []
    last = None
    for idx, (sentence, count) in enumerate(zip(sentences, frames)):
        if count <= 0:
            continue
        img = base.copy()
        canvas.subtitle(img, sentence)
        p = tmp / f"s{idx:02d}.png"
        img.save(p)
        lines.append(f"file '{p.as_posix()}'\nduration {count / FPS:.3f}")
        last = p
    lines.append(f"file '{last.as_posix()}'")  # concat demuxer: son kare tekrar edilmeli
    lst = tmp / "list.txt"
    lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    encode(["-f", "concat", "-safe", "0", "-i", str(lst)], wav, out, total_s, crf)
    return total_s


def make_loop(clip: dict, canvas: Canvas, speech: array.array, tmp: Path, out: Path, crf: int) -> float:
    lead = 0.3
    speech_s = len(speech) / SAMPLE_RATE
    need = lead + speech_s + 1.0  # konuşmadan sonra en az 1 sn sessizlik: döngü dikişi sessizlikte
    total_s = LOOP_TARGET_S if need <= LOOP_TARGET_S else math.ceil(need * FPS) / FPS
    total_s = max(LOOP_MIN_S, total_s)
    if total_s > LOOP_MAX_S:
        raise RuntimeError(f"SYS-LOOP konuşması çok uzun ({speech_s:.1f} sn); transkripti kısaltın.")
    n = round(total_s * FPS)
    cycles = max(1, round(total_s / BREATH_PERIOD_S))
    wav = tmp / "audio.wav"
    write_exact(wav, speech, lead, total_s)
    caption = clip["transcript"]
    for i in range(n):
        canvas.breathing(clip, i, n, cycles, caption).save(tmp / f"f{i:04d}.png")
    encode(["-framerate", str(FPS), "-i", str(tmp / "f%04d.png")], wav, out, total_s, crf)
    return total_s


def probe_duration(path: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    res = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(res.stdout.strip())
    except ValueError:
        return None


def save_catalog(cat: dict, durations: dict) -> None:
    clips = []
    for clip in cat["clips"]:
        out = OrderedDict()
        for k, v in clip.items():
            if k == "duration_s":
                continue
            out[k] = v
            if k == "media":
                d = durations.get(clip["clip_id"], clip.get("duration_s"))
                if d is not None:
                    out["duration_s"] = d
        clips.append(out)
    cat["clips"] = clips
    with open(CATALOG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cat, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Git Acil Servis klip üretici")
    ap.add_argument("--only", help="virgülle ayrılmış clip_id listesi (ör. GA01,SYS-LOOP)")
    ap.add_argument("--voice", default="tr-TR-AhmetNeural")
    ap.add_argument("--rate", default="+10%", help="edge-tts konuşma hızı (ör. +0%%, +10%%)")
    ap.add_argument("--crf", type=int, default=28)
    ap.add_argument("--width", type=int, default=1280, help="16:9 genişlik (720p için 1280)")
    args = ap.parse_args(argv)

    if not shutil.which("ffmpeg"):
        print("ffmpeg bulunamadi. Kurulum: winget install Gyan.FFmpeg")
        return 2

    with open(CATALOG, encoding="utf-8") as f:
        cat = json.load(f, object_pairs_hook=OrderedDict)
    wanted = {s.strip() for s in args.only.split(",")} if args.only else None
    clips = [c for c in cat["clips"] if wanted is None or c["clip_id"] in wanted]
    if wanted and len(clips) != len(wanted):
        unknown = wanted - {c["clip_id"] for c in clips}
        print("Katalogda olmayan clip_id:", safe(", ".join(sorted(unknown))))
        return 2

    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    compiled = compile_pronunciation(load_pronunciation())
    canvas = Canvas(args.width)
    durations, failures = {}, []
    print(f"{'clip_id':<13}{'sure_s':>8}{'boyut_KB':>10}  ses")
    for clip in clips:
        cid = clip["clip_id"]
        out = ROOT / clip["media"]
        try:
            with tempfile.TemporaryDirectory(prefix=f"gas-{cid}-") as td:
                tmp = Path(td)
                speech, source = build_speech(clip, args.voice, args.rate, compiled, tmp)
                maker = make_loop if cid == "SYS-LOOP" else make_content
                planned = maker(clip, canvas, speech, tmp, out, args.crf)
            measured = probe_duration(out)
            durations[cid] = round(measured if measured is not None else planned, 2)
            print(f"{cid:<13}{durations[cid]:>8.2f}{out.stat().st_size / 1024:>10.0f}  {safe(source)}")
        except Exception as exc:
            failures.append(cid)
            print(f"{cid:<13}  HATA: {safe(exc)}")

    save_catalog(cat, durations)
    all_media = [ROOT / c["media"] for c in cat["clips"] if (ROOT / c["media"]).is_file()]
    total_mb = sum(p.stat().st_size for p in all_media) / (1024 * 1024)
    print(f"Toplam: {len(all_media)} dosya, {total_mb:.2f} MB (hedef < {SIZE_BUDGET_MB:.0f} MB)")
    if total_mb >= SIZE_BUDGET_MB:
        print("UYARI: boyut hedefi asildi. Once --crf 32, gerekirse --width 960 deneyin.")
    if failures:
        print("Basarisiz klipler:", ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
