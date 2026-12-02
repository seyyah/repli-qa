#!/usr/bin/env python3
"""Kod Morgu klip üreticisi — konuşan Dr. Otopsi.

clips.json'daki her klip için:
  1) Ses: Microsoft Edge doğal Türkçe sesi (edge-tts, internet gerekir) ya da
     çevrimdışı espeak-ng yedeği,
  2) Görüntü: solda rapor paneli, sağda sese göre ağzı oynayan ve göz kırpan
     Dr. Otopsi (öğrencinin Gemini ile ürettiği 4 görsel: assets/character/*.jpg),
  3) Yanına aynı adla .txt transkript.

Kurulum (bir kez):   pip install edge-tts pillow imageio-ffmpeg
Kullanım:            python tools/gen_clips.py                      (eksik / doğal sesli olmayan klipleri üretir)
                     python tools/gen_clips.py --force              (hepsini baştan üretir)
                     python tools/gen_clips.py --force --tts espeak (çevrimdışı robotik ses)
                     python tools/gen_clips.py --only NULL_01       (tek klip)

Sistemde ffmpeg yoksa imageio-ffmpeg içindeki hazır ffmpeg kullanılır.
"""

import argparse
import array
import asyncio
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
CHAR_DIR = ROOT / "assets" / "character"

W, H, FPS, SR = 854, 480, 20, 24000
EDGE_VOICE = "tr-TR-EmelNeural"

ACCENT = {
    "bellek-referans": (224, 108, 117), "kontrol-akisi": (229, 192, 123), "eszamanlilik": (198, 120, 221),
    "veri-tip": (97, 175, 239), "genel-otopsi": (152, 195, 121), "fallback": (171, 178, 191),
    "guvenlik": (255, 85, 85), "konu-disi": (86, 182, 194), "loop": (152, 195, 121), "intro": (152, 195, 121),
}

# espeak yalnızca: İngilizce terimlerin Türkçe okunuşu (Edge sesi bunlara gerek duymaz)
PRONOUNCE = {
    "NullPointerException": "nal poynter eksepşın", "Stack Overflow": "stek overflov",
    "stack trace'in": "stek treysin", "stack trace'i": "stek treysi", "Stack trace'in": "stek treysin",
    "Optional": "opşınıl", "with bloğu": "vid bloğu", "profiler": "profaylır",
    "UTF-8": "yu ti ef sekiz", "decimal": "desimıl", "null": "nal",
}


# --------------------------------------------------------------------------- #
# Araçlar
# --------------------------------------------------------------------------- #
def ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg bulunamadı. Çözüm:  pip install imageio-ffmpeg")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr.decode("utf-8", "ignore")[-1500:])
        sys.exit("Komut başarısız: " + " ".join(map(str, cmd[:4])) + " ...")
    return r


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


# --------------------------------------------------------------------------- #
# Ses
# --------------------------------------------------------------------------- #
def tts_edge(text: str, out: Path, slow: bool, attempts: int = 4) -> None:
    """Edge sesi; servis geçici olarak bağlantıyı keserse artan bekleme ile tekrar dener."""
    import edge_tts
    rate = "-15%" if slow else "-4%"
    for i in range(attempts):
        try:
            asyncio.run(edge_tts.Communicate(text, EDGE_VOICE, rate=rate).save(str(out)))
            if out.exists() and out.stat().st_size > 1000:
                return
            raise RuntimeError("boş ses dosyası")
        except Exception as e:  # noqa: BLE001
            if i == attempts - 1:
                raise
            wait = 3 * (i + 1) ** 2   # 3, 12, 27 sn
            print(f"    … ses servisi yanıt vermedi ({type(e).__name__}), {wait} sn sonra tekrar deneniyor")
            time.sleep(wait)


def tts_espeak(text: str, out: Path, slow: bool) -> None:
    if not shutil.which("espeak-ng"):
        sys.exit("espeak-ng yok. Doğal ses için:  pip install edge-tts   (ve --tts edge)")
    for src, dst in PRONOUNCE.items():
        text = text.replace(src, dst)
    voices = subprocess.run(["espeak-ng", "--voices=tr"], capture_output=True, text=True).stdout
    v = "mb-tr1" if "mb-tr1" in voices and shutil.which("mbrola") else "tr"
    run(["espeak-ng", "-v", v, "-s", "125" if slow else "140", "-p", "60", "-w", str(out), text])


def to_samples(ff: str, src: Path, dst: Path) -> array.array:
    run([ff, "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(dst)])
    with wave.open(str(dst), "rb") as w:
        data = array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        data.byteswap()
    return data


def finish_audio(voice: array.array, is_loop: bool) -> array.array:
    lead, tail = int((0.15 if is_loop else 0.25) * SR), int((0.5 if is_loop else 0.7) * SR)
    out = array.array("h", [0] * lead) + voice + array.array("h", [0] * tail)
    if is_loop:  # 1 Hz kalp monitörü bip'i
        for i in range(len(out)):
            t = i / SR
            if (t % 1.0) < 0.08:
                v = out[i] + int(5500 * math.sin(2 * math.pi * 1000 * t))
                out[i] = max(-32768, min(32767, v))
    return out


def write_wav(samples: array.array, path: Path) -> None:
    s = array.array("h", samples)
    if sys.byteorder == "big":
        s.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(s.tobytes())


def mouth_track(samples: array.array, n_frames: int) -> list[str]:
    win = SR // FPS
    rms = []
    for f in range(n_frames):
        chunk = samples[f * win:(f + 1) * win]
        rms.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)) if chunk else 0.0)
    ref = sorted(rms)[int(0.92 * (len(rms) - 1))] or 1.0
    states = []
    for r in rms:
        x = r / ref
        states.append("closed" if x < 0.12 else "half" if x < 0.55 else "open")
    # tek karelik titremeleri yumuşat
    for i in range(1, len(states) - 1):
        if states[i - 1] == states[i + 1] != states[i]:
            states[i] = states[i - 1]
    return states


def blink_track(n_frames: int, seed: str) -> list[str]:
    rnd = random.Random(seed)
    eyes = ["open"] * n_frames
    f = int(FPS * rnd.uniform(1.0, 2.5))
    while f < n_frames:
        for k in range(f, min(f + 3, n_frames)):
            eyes[k] = "shut"
        f += int(FPS * rnd.uniform(2.6, 4.2))
    return eyes


# --------------------------------------------------------------------------- #
# Görüntü
# --------------------------------------------------------------------------- #
def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# Karakter görselinden alınan bölge ve ekrandaki yeri
SRC_CROP = (430, 0, 1130, 768)                 # kaynak görselde karakter + dolaplar
CHAR_W = round((SRC_CROP[2] - SRC_CROP[0]) * H / (SRC_CROP[3] - SRC_CROP[1]))   # 437 px
PANEL_W = W - CHAR_W
MOUTH_BOX = (612, 332, 764, 428)               # kaynak koordinatları (1376x768)
EYES_BOX = (560, 212, 800, 312)


def base_frame(clip: dict) -> Image.Image:
    """Sol rapor paneli; sağ taraf karakter için boş bırakılır."""
    acc = ACCENT.get(clip["category"], (152, 195, 121))
    img = Image.new("RGB", (W, H), (13, 18, 22))
    d = ImageDraw.Draw(img)

    # başlık şeridi
    d.rectangle([0, 0, PANEL_W, 50], fill=tuple(int(c * 0.22 + 13 * 0.78) for c in acc))
    d.rectangle([0, 50, PANEL_W, 53], fill=acc)
    header = ("KOD MORGU · BEKLEME" if clip["role"] == "loop" else
              "KOD MORGU · DR. OTOPSİ" if clip["role"] == "intro" else
              f"OTOPSİ RAPORU #{clip['id']}")
    d.text((22, 15), header, font=font("DejaVuSansMono.ttf", 17), fill=acc)

    max_w = PANEL_W - 44
    title_f = font("DejaVuSans-Bold.ttf", 22)
    y = 68
    for line in wrap(d, clip["title"], title_f, max_w):
        d.text((22, y), line, font=title_f, fill=(255, 255, 255))
        y += 29
    y += 8
    for size in (17, 16, 15, 14):
        body_f = font("DejaVuSans.ttf", size)
        bl = wrap(d, clip["transcript"], body_f, max_w)
        if y + len(bl) * (size + 8) < H - 46:
            break
    for line in bl:
        d.text((22, y), line, font=body_f, fill=(200, 204, 212))
        y += size + 8
    d.text((22, H - 32), f"kategori: {clip['category']}", font=font("DejaVuSansMono.ttf", 13), fill=(107, 114, 128))
    return img


def _soft_mask(size, box, feather=10) -> Image.Image:
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))


def load_character():
    """6 hal: (ağız, göz). Gemini görselleri her yerde küçük farklar içerdiği için
    tüm görsel değil, yalnızca ağız ve göz bölgesi yumuşak maskeyle taban görsele yapıştırılır
    (aksi hâlde saç ve arka plan her karede titrerdi)."""
    src = {k: Image.open(CHAR_DIR / f"{k}.jpg").convert("RGB")
           for k in ("base", "mouth_half", "mouth_open", "eyes_shut")}
    size = src["base"].size
    mouth_mask = _soft_mask(size, MOUTH_BOX, 9)
    eyes_mask = _soft_mask(size, EYES_BOX, 10)
    states = {}
    for m in ("closed", "half", "open"):
        for e in ("open", "shut"):
            im = src["base"].copy()
            if e == "shut":
                im.paste(src["eyes_shut"], (0, 0), eyes_mask)
            if m != "closed":
                im.paste(src["mouth_" + m], (0, 0), mouth_mask)
            states[(m, e)] = im.crop(SRC_CROP).resize((CHAR_W, H), Image.LANCZOS)
    return states


def compose_frames(base: Image.Image, char: dict) -> dict:
    """(ağız, göz) → ham RGB kare baytları (önceden hesaplanır)."""
    frames = {}
    for key, im in char.items():
        f = base.copy()
        f.paste(im, (PANEL_W, 0))
        # panel ile görsel arasında yumuşak geçiş
        grad = Image.linear_gradient("L").rotate(90).resize((28, H))
        f.paste(Image.new("RGB", (28, H), (13, 18, 22)), (PANEL_W, 0), grad)
        frames[key] = f.tobytes()
    return frames


# --------------------------------------------------------------------------- #
# Klip
# --------------------------------------------------------------------------- #
def make_clip(clip: dict, engine: str, char: dict, ff: str):
    """Klibi üretir; kullanılan ses motorunu, atlandıysa None döner."""
    out = ROOT / clip["video"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".txt").write_text(clip["transcript"] + "\n", encoding="utf-8")
    is_loop = clip["role"] == "loop"

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        raw = td / ("voice.mp3" if engine == "edge" else "voice.wav")
        if engine == "edge":
            try:
                tts_edge(clip["transcript"], raw, is_loop)
            except Exception as e:  # noqa: BLE001
                print(f"  ! {clip['id']}: doğal ses alınamadı ({type(e).__name__}). Klip ATLANDI, eski video duruyor.")
                return None
        if engine == "espeak":
            tts_espeak(clip["transcript"], raw, is_loop)

        samples = finish_audio(to_samples(ff, raw, td / "mono.wav"), is_loop)
        audio = td / "final.wav"
        write_wav(samples, audio)
        n = math.ceil(len(samples) / SR * FPS)

        mouths = mouth_track(samples, n)
        eyes = blink_track(n, clip["id"])
        frames = compose_frames(base_frame(clip), char)

        proc = subprocess.Popen(
            [ff, "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", str(audio),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for i in range(n):
            proc.stdin.write(frames[(mouths[i], eyes[i])])
        proc.stdin.close()
        if proc.wait() != 0:
            sys.stderr.write(proc.stderr.read().decode("utf-8", "ignore")[-1500:])
            sys.exit(f"Video kodlanamadı: {clip['id']}")
    print(f"  + {clip['id']:<12} {n / FPS:5.1f} sn  ({engine})")
    return engine


def main() -> None:
    ap = argparse.ArgumentParser(description="Kod Morgu klip üreticisi")
    ap.add_argument("--force", action="store_true", help="var olan klipleri de yeniden üret")
    ap.add_argument("--tts", choices=["edge", "espeak"], default="edge", help="ses motoru (varsayılan: edge)")
    ap.add_argument("--only", nargs="*", help="yalnızca bu clip_id'ler")
    args = ap.parse_args()

    engine = args.tts
    if engine == "edge":
        try:
            import edge_tts  # noqa: F401
        except ImportError:
            print("edge-tts kurulu değil (pip install edge-tts); espeak kullanılacak.")
            engine = "espeak"

    ff = ffmpeg_exe()
    char = load_character()
    catalog = json.loads((ROOT / "clips.json").read_text(encoding="utf-8"))
    voices_path = ROOT / "klipler" / "voices.json"   # hangi klip hangi sesle üretildi
    voices = json.loads(voices_path.read_text(encoding="utf-8")) if voices_path.exists() else {}
    print(f"Ses motoru: {engine} · ffmpeg: {ff}")

    skipped = []
    for clip in catalog["clips"]:
        cid = clip["id"]
        if args.only and cid not in args.only:
            continue
        done = (ROOT / clip["video"]).exists() and voices.get(cid) == engine
        if done and not args.force and not args.only:
            print(f"  = {cid:<12} zaten {engine} sesiyle hazır")
            continue
        used = make_clip(clip, engine, char, ff)
        if used is None:
            skipped.append(cid)
            continue
        voices[cid] = used
        voices_path.write_text(json.dumps(voices, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if engine == "edge":
            time.sleep(1.0)   # servisi art arda isteklerle yormamak için

    if skipped:
        print(f"\n{len(skipped)} klip atlandı: {', '.join(skipped)}")
        print("Birkaç dakika bekleyip --force OLMADAN tekrar çalıştır; yalnızca eksikler üretilir:")
        print("    python tools/gen_clips.py")
    else:
        print("\nTüm klipler hazır.")


if __name__ == "__main__":
    main()
