#!/usr/bin/env python3
"""clips.json'daki her klip için özgün, telifsiz bir .mp4 üretir.

  ses     : her cümle edge-tts ile ayrı seslendirilir (altyazı senkronu kesin olsun diye)
  görüntü : Pillow ile cümle başına bir kare — altyazı, Teşhis/Tedavi/Uyarı aşaması,
            anlatıldığı anda terminale düşen komutlar
  hareket : ffmpeg ile alttan kayan EKG çizgisi + ilerleme çubuğu
  maskot  : nöbet masasında konuşan Dr. Reflog (tools/mascot.py); bekleme döngüsünde
            sessiz kısımda stetoskop / laptop / sıradaki hastalar animasyonları
  çıktı   : media/<ID>.mp4 + media/<ID>.jpg (poster)

Kullanım:  py tools/make_clips.py [--only GIT_RESET_01 ...] [--force] [--voice tr-TR-EmelNeural]
Gereksinim: pip install edge-tts pillow imageio-ffmpeg   (internet gerekli: TTS)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import re
import subprocess
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

import mascot

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "media"
BUILD = ROOT / "build" / "clips"
W, H = 1280, 720
FPS = 24
ECG_Y = 600
ECG_SPEED = 160  # px/sn; desen periyodu 320 px => 2 sn'de bir tekrar
ECG_PERIOD_S = 320 / ECG_SPEED
SAMPLE_RATE = 24000
GAP_S = 0.28       # cümleler arası nefes
TAIL_S = 0.7       # son cümleden sonra
TERM_R = 1000      # terminalin sağ kenarı; sağında maskotun nöbet masası
DESK_X, DESK_Y = TERM_R + 10, 196
# bekleme döngüsünün sessiz "iş yapıyor" kısmı: (poz, süre)
IDLE_ACTS = [("stetho", 3.6), ("laptop", 4.4), ("patients", 2.6), ("watch", 2.2), ("talk", 1.2)]

BG = (11, 16, 19)
PANEL = (17, 25, 30)
LINE = (33, 48, 57)
TEXT = (228, 236, 239)
MUTED = (138, 160, 171)
DIM = (70, 86, 95)
GREEN = (61, 220, 132)
RED = (255, 77, 94)
AMBER = (255, 181, 71)
BLUE = (95, 180, 255)

FONT_DIRS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")]
FONTS = {
    "bold": ["segoeuib.ttf", "DejaVuSans-Bold.ttf"],
    "semi": ["seguisb.ttf", "DejaVuSans-Bold.ttf"],
    "regular": ["segoeui.ttf", "DejaVuSans.ttf"],
    "mono": ["consola.ttf", "DejaVuSansMono.ttf"],
}
_font_cache: dict = {}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    key = (kind, size)
    if key not in _font_cache:
        for d in FONT_DIRS:
            for name in FONTS[kind]:
                if (d / name).exists():
                    _font_cache[key] = ImageFont.truetype(str(d / name), size)
                    return _font_cache[key]
        _font_cache[key] = ImageFont.load_default(size)
    return _font_cache[key]


# ------------------------------------------------------------- telaffuz

# Türkçe nöral ses İngilizce Git terimlerini harf harf okuyor; okunuşları yazıyoruz.
# Yalnızca SESE uygulanır, ekrandaki altyazı/komut orijinal kalır.
PRONOUNCE = [
    ("HEAD@{1}", "hed süslü parantez bir"), ("HEAD~1", "hed tilda bir"),
    ("--force-with-lease", "fors vit liys"), ("force-with-lease", "fors vit liys"),
    ("non-fast-forward", "non fast forvırd"), ("Personal Access Token", "pörsınıl ekses tokın"),
    ("Developer settings", "developır setings"), ("Permission denied publickey", "pörmişın dinayd pablik ki"),
    ("ssh-keygen", "es es eyç kiycen"), ("filter-repo", "filtır ripo"), ("cherry-pick", "çeri pik"),
    ("origin/main", "orijin meyn"), ("WIP on", "vip on"), ("git@github.com", "git et githab nokta kom"),
    (".gitignore", "git ignor"), (".env", "nokta env"),
    (" -u ", " tire u "), ("Your branch is ahead", "yor brenç iz ehed"), ("README", "ridmi"),
    (" -m 1 ", " tire m bir "), (" -m ", " tire m "), (" -T", " tire T"), (" -c ", " tire c "), (" -r ", " tire r "),
    ("--", " "),
    ("rejected", "ricektıd"), ("reflog", "ref log"), ("rebase", "ribeyz"), ("stash", "steş"), ("push", "puş"),
    ("pull", "pul"), ("merge", "mörç"), ("branch", "brenç"), ("switch", "sviç"), ("commit", "komit"),
    ("revert", "rivört"), ("amend", "emend"), ("reset", "riset"), ("force", "fors"), ("HEAD", "hed"),
    ("detached", "ditaçt"), ("conflict", "konflikt"), ("unreachable", "anriçıbıl"), ("fsck", "ef es si key"),
    ("cached", "keşt"), ("abort", "ebort"), ("continue", "kontinyu"), ("staging", "steycing"),
    ("GitHub", "githab"), ("Settings", "setings"), ("HTTPS", "hatetepees"), ("SSH", "es es eyç"),
    ("ssh", "es es eyç"), ("SHA", "şa"), ("LFS", "el ef es"), ("origin", "orijin"),
    ("main", "meyn"), ("status", "steytus"), ("fetch", "feç"), ("token", "tokın"), ("soft", "soft"),
    ("mixed", "mikst"), ("restore", "ristor"), ("staged", "steyct"), ("untracked", "antrekt"),
    ("upstream", "apstrim"), ("remote", "rimot"), ("init", "init"), ("add", "ed"), ("rm", "ar em"),
]
_PRON = sorted(PRONOUNCE, key=lambda p: -len(p[0]))


def to_speech(text: str) -> str:
    out = text
    # 1) sembollü ifadeler (HEAD@{1}, --, .env ...) önce; böylece --rebase -> " rebase" olur
    for src, dst in _PRON:
        if not src.isalpha():
            out = out.replace(src, dst)
    # 2) kelimeler: yalnızca kelime başında, büyük/küçük harf duyarsız, ekler korunur (Commit'ler -> komit'ler)
    for src, dst in _PRON:
        if src.isalpha():
            out = re.sub(rf"(?<![\w-]){re.escape(src)}", dst, out, flags=re.I)
    return re.sub(r"\s+", " ", out).strip()


# ------------------------------------------------------------ ses + zaman

def split_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


async def _tts(text: str, voice: str, rate: str, pitch: str, out: Path) -> None:
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(out))


def synth(clip_id: str, sentences: list[str], args, ffmpeg: str) -> tuple[Path, list[float]]:
    """Cümleleri ayrı ayrı seslendirir, aralarına nefes koyup tek WAV'a birleştirir.
    Döner: (wav yolu, her cümlenin ekranda kalma süresi)."""
    pcm, durations = bytearray(), []
    for i, sent in enumerate(sentences):
        mp3 = BUILD / f"{clip_id}_{i}.mp3"
        wav = BUILD / f"{clip_id}_{i}.wav"
        asyncio.run(_tts(to_speech(sent), args.voice, args.rate, args.pitch, mp3))
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SAMPLE_RATE),
                        "-sample_fmt", "s16", str(wav)], check=True)
        with wave.open(str(wav)) as w:
            frames = w.readframes(w.getnframes())
        gap = TAIL_S if i == len(sentences) - 1 else GAP_S
        pcm += frames + b"\x00\x00" * int(gap * SAMPLE_RATE)
        durations.append(len(frames) / 2 / SAMPLE_RATE + gap)
    out = BUILD / f"{clip_id}.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(pcm))
    return out, durations


# ----------------------------------------------------------- sahne mantığı

PHASES = [("TEŞHİS", BLUE), ("TEDAVİ", GREEN), ("UYARI", AMBER)]
_WARN = re.compile(r"^(uyarı|dikkat|not|sakın|hayati|ama unutma|bu olaydan)", re.I)


def phases_for(sentences: list[str]) -> list[int]:
    """Her cümlenin aşaması: 0 teşhis, 1 tedavi, 2 uyarı (-1: aşamasız)."""
    out, cur = [], -1
    for s in sentences:
        low = s.lower()
        if low.startswith("teşhis"):
            cur = 0
        elif low.startswith("tedavi") or (cur == 0 and "git " in low):
            cur = 1
        elif _WARN.match(low) or (cur >= 1 and any(w in low for w in ("uyarı", "dikkat", "sakın", "unutma"))):
            cur = 2
        out.append(cur)
    return out


def command_key(cmd: str) -> list[str]:
    """Bir komutun anlatıldığı cümleyi bulmak için aranacak ifadeler (en özelden genele)."""
    parts = cmd.split()
    if parts[0] == "git" and len(parts) > 1:
        keys = [f"git {parts[1]}"]
        if len(parts) > 2 and parts[2].startswith("-"):
            keys.insert(0, f"git {parts[1]} {parts[2]}")
        return keys
    if parts[0] == "echo":
        return [".gitignore"]
    if parts[0] == "ssh":
        return ["ssh -T", "ssh"]
    return [parts[0]]


def reveal_schedule(commands: list[str], sentences: list[str]) -> list[int]:
    """Her komutun ekrana düşeceği cümle indeksi (monoton artan)."""
    low = [s.lower() for s in sentences]
    sched, prev = [], 0
    for cmd in commands:
        if cmd.startswith("#"):
            sched.append(None)  # sonraki komutla birlikte
            continue
        idx = None
        for key in command_key(cmd):
            idx = next((i for i in range(prev, len(low)) if key.lower() in low[i]), None)
            if idx is not None:
                break
        idx = prev if idx is None else idx
        sched.append(idx)
        prev = idx
    # yorum satırları: bir sonraki gerçek komutla, yoksa öncekiyle
    for i in range(len(sched)):
        if sched[i] is None:
            nxt = next((s for s in sched[i + 1:] if s is not None), None)
            sched[i] = nxt if nxt is not None else (sched[i - 1] if i else 0)
    return sched


# ------------------------------------------------------------------ çizim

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


def draw_frame(clip: dict, sentence: str, phase: int, shown: int, newest: int, has_phases: bool) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    is_fb = clip.get("fallback", False)
    accent = AMBER if is_fb else GREEN

    # üst bant
    d.rounded_rectangle((40, 22, 74, 56), 6, fill=RED)
    d.text((57, 38), "+", font=font("bold", 30), fill="white", anchor="mm")
    d.text((88, 22), "GİT ACİL SERVİS", font=font("bold", 26), fill=TEXT)
    d.text((W - 40, 26), "Nöbetçi Dr. Reflog", font=font("regular", 20), fill=MUTED, anchor="ra")
    d.line((40, 76, W - 40, 76), fill=LINE, width=1)

    # kategori + aşama çipleri
    cat = clip["category"].upper() + ("  ·  FALLBACK" if is_fb else "")
    d.text((40, 92), cat, font=font("mono", 18), fill=accent)
    if has_phases:
        x = W - 40
        for i in range(len(PHASES) - 1, -1, -1):
            label, col = PHASES[i]
            f = font("semi", 15)
            tw = d.textlength(label, font=f) + 24
            active = i == phase
            d.rounded_rectangle((x - tw, 88, x, 114), 13, fill=col if active else None, outline=col if active else DIM)
            d.text((x - tw / 2, 101), label, font=f, fill=BG if active else DIM, anchor="mm")
            x -= tw + 8

    y = 122
    tf = font("bold", 38)
    for line in wrap(d, clip["title"], tf, W - 80)[:2]:
        d.text((40, y), line, font=tf, fill=TEXT)
        y += 48

    # terminal kutusu
    top, bottom = max(y + 14, 196), 452
    d.rounded_rectangle((40, top, TERM_R, bottom), 10, fill=(7, 11, 13), outline=LINE)
    d.rounded_rectangle((DESK_X, DESK_Y, W - 40, bottom), 10, fill=(14, 21, 25), outline=LINE)
    for i, c in enumerate((RED, AMBER, GREEN)):
        d.ellipse((60 + i * 22, top + 14, 72 + i * 22, top + 26), fill=c)
    cmds = clip.get("commands") or []
    cy = top + 44
    if cmds:
        size = 25  # en uzun komut terminale sığana kadar küçült
        while size > 16 and max(d.textlength(c, font=font("mono", size)) for c in cmds) > TERM_R - 92 - 30:
            size -= 1
        mono = font("mono", size)
        for i, cmd in enumerate(cmds[:shown]):
            if cy > bottom - 34:
                break
            if cmd.startswith("#"):
                d.text((64, cy), cmd, font=mono, fill=MUTED)
            else:
                d.text((64, cy), "$", font=mono, fill=MUTED)
                d.text((92, cy), cmd, font=mono, fill=GREEN if i == newest else (150, 200, 170))
                if i == newest:  # imleç
                    end = 92 + d.textlength(cmd, font=mono) + 6
                    d.rectangle((end, cy + 3, end + 12, cy + 3 + size - 1), fill=GREEN)
            cy += 36
        if shown == 0:
            d.text((64, cy), "$", font=mono, fill=MUTED)
            d.rectangle((92, cy + 3, 104, cy + 27), fill=GREEN)
    else:
        size = 44
        while size > 24 and d.textlength(clip["title"], font=font("bold", size)) > TERM_R - 40 - 60:
            size -= 2
        d.text(((40 + TERM_R) / 2, (top + bottom) / 2 + 8), clip["title"], font=font("bold", size), fill=accent, anchor="mm")

    # altyazı bandı
    d.rounded_rectangle((40, 466, W - 40, 588), 10, fill=PANEL)
    sf = font("semi", 27)
    lines = wrap(d, sentence, sf, W - 140)[:3]
    sy = 527 - len(lines) * 18
    for line in lines:
        d.text((W / 2, sy), line, font=sf, fill=TEXT, anchor="ma")
        sy += 36
    return img


def draw_ecg() -> Image.Image:
    """Yatayda periyodik (320 px) EKG şeridi; 2 ekran genişliğinde, şeffaf zemin."""
    strip = Image.new("RGBA", (W * 2, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    base = 62
    beat = [(0, 0), (70, 0), (85, -8), (100, 0), (120, 0), (128, 10), (140, -52), (152, 30),
            (162, 0), (195, 0), (215, -14), (240, 0), (320, 0)]
    pts = [(p * 320 + x, base + y) for p in range(W * 2 // 320) for x, y in beat]
    d.line((0, base, W * 2, base), fill=(*LINE, 255), width=1)
    d.line(pts, fill=(*GREEN, 255), width=3, joint="curve")
    return strip


# ----------------------------------------------------------------- video

def render_clip(clip: dict, args, ffmpeg: str, ecg_path: Path, bar_path: Path, ecg_img: Image.Image) -> float:
    cid = clip["id"]
    sentences = split_sentences(clip["transcript"])
    wav, durs = synth(cid, sentences, args, ffmpeg)
    speech = sum(durs)
    total = speech + (sum(s for _, s in IDLE_ACTS) if clip.get("loop") else 0)
    if clip.get("loop"):  # kesintisiz döngü: süre EKG periyodunun katı olsun
        target = math.ceil(total / ECG_PERIOD_S) * ECG_PERIOD_S
        durs[-1] += target - total
        total = target

    phases = phases_for(sentences)
    has_phases = any(p >= 0 for p in phases)
    cmds = clip.get("commands") or []
    sched = reveal_schedule(cmds, sentences)

    lines = []
    for i, (sent, dur) in enumerate(zip(sentences, durs)):
        shown = sum(1 for s in sched if s <= i)
        newest = max((k for k in range(len(cmds)) if sched[k] <= i and not cmds[k].startswith("#")), default=-1)
        frame = draw_frame(clip, sent, phases[i], shown, newest, has_phases)
        name = f"{cid}_f{i}.png"
        frame.save(BUILD / name)
        lines += [f"file '{name}'", f"duration {dur:.3f}"]
        if i == 0:
            poster = frame.convert("RGBA")
            poster.alpha_composite(ecg_img.crop((0, 0, W, 110)), (0, ECG_Y))
            poster.convert("RGB").save(MEDIA / f"{cid}.jpg", quality=84)
    lines.append(f"file '{cid}_f{len(sentences) - 1}.png'")
    concat = BUILD / f"{cid}_concat.txt"
    concat.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # maskot: ses şiddeti -> ağız; poz zaman çizelgesi klibin türüne göre
    n = math.ceil(total * FPS)
    with wave.open(str(wav)) as w:
        levels = mascot.speech_levels(w.readframes(w.getnframes()), SAMPLE_RATE, n, FPS)
    timeline = mascot_timeline(clip, durs, speech)

    fc = (f"[0:v]fps={FPS},format=rgba[base];"
          f"[base][1:v]overlay=x='-mod(t*{ECG_SPEED},{W})':y={ECG_Y}[e];"
          f"[e][2:v]overlay=x='-w+w*t/{total:.3f}':y={H - 6}[eb];"
          f"[eb][4:v]overlay=x={DESK_X}:y={DESK_Y},format=yuv420p[v]")
    out = ROOT / clip["video"]
    proc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error",
                             "-f", "concat", "-safe", "0", "-i", concat.name,
                             "-loop", "1", "-framerate", str(FPS), "-i", ecg_path.name,
                             "-loop", "1", "-framerate", str(FPS), "-i", bar_path.name,
                             "-i", wav.name,
                             "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{mascot.CW}x{mascot.CH}",
                             "-framerate", str(FPS), "-i", "-",
                             "-filter_complex", fc, "-map", "[v]", "-map", "3:a", "-af", "apad", "-t", f"{total:.3f}",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-r", str(FPS),
                             "-c:a", "aac", "-b:a", "96k", "-ar", "44100", "-movflags", "+faststart", str(out)],
                            stdin=subprocess.PIPE, cwd=BUILD)
    for i, img in enumerate(mascot.frames(timeline, levels, FPS, loop=bool(clip.get("loop")))):
        proc.stdin.write(img.tobytes())
        if i == 0:  # posterde de maskot olsun
            poster = Image.open(MEDIA / f"{cid}.jpg").convert("RGBA")
            poster.alpha_composite(img, (DESK_X, DESK_Y))
            poster.convert("RGB").save(MEDIA / f"{cid}.jpg", quality=84)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg hatası: {cid}")
    return total


def mascot_timeline(clip: dict, durs: list[float], speech: float) -> list[tuple[float, str]]:
    """Klibin türüne göre maskot pozları: [(başlangıç_sn, poz), ...]."""
    first = durs[0] if durs else 0
    cid = clip["id"]
    if clip.get("loop"):  # karşılama + konuşma, ardından sessizce iş yapar
        tl, t = [(0.0, "wave"), (min(2.2, first), "talk")], speech
        for pose, sec in IDLE_ACTS:
            tl.append((t, pose))
            t += sec
        return tl
    if cid == "FALLBACK_UNSURE":   # belirti bekler: not panosu elinde
        return [(0.0, "clipboard")]
    if cid == "FALLBACK_GUARD":    # "dur" eli, sonra sakin anlatım
        return [(0.0, "stop"), (first, "talk")]
    if cid == "FALLBACK_OFFTOPIC":  # omuz silker
        return [(0.0, "shrug"), (first, "talk")]
    # yanıt klipleri: anlatırken konuşur, sondaki sessizlikte laptopa not düşer
    return [(0.0, "talk"), (max(first, speech - 1.1), "laptop")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="Yalnızca bu clip_id'leri üret")
    ap.add_argument("--force", action="store_true", help="Var olan mp4'leri de yeniden üret")
    ap.add_argument("--voice", default="tr-TR-AhmetNeural", help="tr-TR-AhmetNeural | tr-TR-EmelNeural")
    ap.add_argument("--rate", default="+12%")
    ap.add_argument("--pitch", default="-2Hz")
    ap.add_argument("--say", help="Sadece bu metnin okunuş çevirisini yazdır ve çık")
    args = ap.parse_args()

    if args.say:
        print(to_speech(args.say))
        return

    data = json.loads((ROOT / "clips.json").read_text(encoding="utf-8"))
    MEDIA.mkdir(exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    ecg_img = draw_ecg()
    ecg_path = BUILD / "ecg.png"
    ecg_img.save(ecg_path)
    bar_path = BUILD / "bar.png"
    Image.new("RGBA", (W, 6), (*GREEN, 255)).save(bar_path)

    for clip in data["clips"]:
        cid = clip["id"]
        if args.only and cid not in args.only:
            continue
        out = ROOT / clip["video"]
        if out.exists() and not args.force:
            print(f"= {cid} (var, atlandı)")
            continue
        dur = render_clip(clip, args, ffmpeg, ecg_path, bar_path, ecg_img)
        print(f"+ {cid}: {dur:.1f} sn, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
