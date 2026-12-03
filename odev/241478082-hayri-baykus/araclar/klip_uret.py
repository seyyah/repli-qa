#!/usr/bin/env python3
"""Baykuş Hayri kliplerini üretir: klipler/<ID>.mp4 (720x1280, 25 fps, H.264 + AAC).

Kaynak: catalog.json içindeki transkriptler (tek doğruluk kaynağı) + klipler/hayri.jpg.
Ses: Windows'un yerel Türkçe sesi (araclar/tts_tr.ps1, ağ gerekmez).
Animasyon: sesin şiddetine göre açılıp kapanan gaga, göz kırpma, nefes alma,
'!' ile biten cümlelerde çatılan kaşlar, videoya gömülü cümle altyazısı.

  pip install imageio-ffmpeg opencv-python pillow numpy
  python araclar/klip_uret.py              # hepsi
  python araclar/klip_uret.py ERT01 DES01  # seçilenler
  python araclar/klip_uret.py --kare ERT01 # yalnızca örnek kareler (önizleme)
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from efektler import Timeline

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CATALOG = ROOT / "catalog.json"
OUT = ROOT / "klipler"
W, H, FPS = 720, 1280, 25

# Yüz geometrisi (hayri.jpg piksel koordinatları, 720x1279 görselde ölçüldü)
EYES = [((264, 560), (74, 60)), ((479, 525), (71, 50))]      # (merkez, yarı eksenler)
BEAK_BOX = (322, 556, 446, 684)                               # x0, y0, x1, y1
BEAK_SPLIT = 618                                              # üst/alt gaga ayrımı (kenarlarda)
BROWS = [(170, 372, 350, 452), (380, 352, 570, 432)]          # x0, y0, x1, y1
MOUTH_MAX_PX = 10
BROW_PX = 7

# Seslendirme: TTS'in yanlış okuduğu kelimeler (altyazı değişmez, yalnızca söyleniş)
SAY = [(r"112'yi", "bir bir ikiyi"), (r"\bReels\b", "Rils"), (r"\bHıh\b", "Hıhh"), (r"['‘’]", "")]
VOICE = {"default": ("+12%", "1.06"), "DES01": ("+4%", "0.92"), "LOOP01": ("+12%", "0.95")}
GAP_S, LEAD_S, TAIL_S = 0.30, 0.45, 0.90
LOOP_MIN_S = 10.0   # bekleme döngüsü: en az bu kadar, konuşmadan sonra 1,5 sn sessiz bekleme

FONT_PATHS = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def sentences(text: str) -> list[str]:
    """index.html'deki runCaptions ile aynı bölme kuralı."""
    text = re.sub(r"\s+", " ", text).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+(?=\S)", text) if s.strip()]


def spoken(s: str) -> str:
    for pat, rep in SAY:
        s = re.sub(pat, rep, s)
    return s.replace("&", "ve").replace("<", "").replace(">", "")


def ssml(text: str, clip_id: str) -> str:
    pitch, rate = VOICE.get(clip_id, VOICE["default"])
    return ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='tr-TR'>"
            f"<prosody pitch='{pitch}' rate='{rate}'>{spoken(text)}</prosody></speak>")


def synthesize(jobs: list[dict], out_dir: Path) -> None:
    jf = out_dir / "isler.json"
    jf.write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(HERE / "tts_tr.ps1"), "-JsonPath", str(jf), "-OutDir", str(out_dir)], check=True)


def read_wav(p: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(p)) as w:
        assert w.getsampwidth() == 2, p
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        if w.getnchannels() > 1:
            a = a.reshape(-1, w.getnchannels()).mean(axis=1)
        return a, w.getframerate()


def trim(a: np.ndarray, sr: int) -> np.ndarray:
    """TTS'in baştaki/sondaki sessizliğini kırp (kendi boşluklarımızı ekliyoruz)."""
    loud = np.flatnonzero(np.abs(a) > 300)
    if not len(loud):
        return a
    pad = int(0.04 * sr)
    return a[max(0, loud[0] - pad): loud[-1] + pad]


def build_track(parts: list[np.ndarray], sr: int, total_s: float | None = None):
    """Cümleleri boşluklarla birleştirir; (ses, [(başla_s, bitir_s), ...]) döndürür."""
    chunks, spans, t = [np.zeros(int(LEAD_S * sr), np.float32)], [], LEAD_S
    for i, p in enumerate(parts):
        spans.append((t, t + len(p) / sr))
        chunks.append(p)
        t += len(p) / sr
        if i < len(parts) - 1:
            chunks.append(np.zeros(int(GAP_S * sr), np.float32))
            t += GAP_S
    end = total_s if total_s else t + TAIL_S
    chunks.append(np.zeros(max(0, int(end * sr) - sum(map(len, chunks))), np.float32))
    return np.concatenate(chunks), spans


def mouth_curve(audio: np.ndarray, sr: int, n_frames: int) -> np.ndarray:
    hop = sr / FPS
    rms = np.array([np.sqrt(np.mean(audio[int(i * hop): int((i + 1) * hop)] ** 2) + 1e-9)
                    for i in range(n_frames)])
    ref = np.percentile(rms[rms > 200], 90) if np.any(rms > 200) else 1.0
    m = np.clip((rms - 150) / (ref - 150 + 1e-9), 0, 1) ** 0.7
    out = np.zeros_like(m)                      # hızlı aç, yumuşak kapa
    for i, v in enumerate(m):
        prev = out[i - 1] if i else 0
        out[i] = v if v > prev else prev * 0.55 + v * 0.45
    return out


# ---------------------------------------------------------------- yüz düzenleri
class Face:
    def __init__(self, img: np.ndarray):
        self.base = img
        x0, y0, x1, y1 = BEAK_BOX
        hsv = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (5, 200, 150), (30, 255, 255))   # gaga: tüyden daha doygun ve parlak
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
        if n > 1:                                   # en büyük parça = gaga
            mask = np.where(lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
        self.beak = mask.astype(np.float32) / 255
        ys, xs = np.nonzero(mask)
        self.beak_cx, self.beak_hw = xs.mean(), (xs.max() - xs.min()) / 2

    def mouth(self, img: np.ndarray, amt: float) -> None:
        """Alt gaga ortadan daha çok olmak üzere aşağı iner; açılan yer koyu ağız içi olur."""
        if amt * MOUTH_MAX_PX < 0.6:
            return
        x0, y0, x1, y1 = BEAK_BOX
        h, w = y1 - y0 + MOUTH_MAX_PX, x1 - x0
        src = self.base[y0:y0 + h, x0:x1].astype(np.float32)
        beak = np.zeros((h, w), np.float32)
        beak[: y1 - y0] = self.beak
        gx = np.arange(w, dtype=np.float32)
        nx = np.clip((gx - self.beak_cx) / self.beak_hw, -1, 1)    # kutuya göre
        split = (BEAK_SPLIT - y0 - 6) + 8 * (1 - nx ** 2)          # üst gaganın kavisli alt kenarı
        dd = amt * MOUTH_MAX_PX * (0.3 + 0.7 * (1 - nx ** 2))     # ortada daha çok açılır
        gy = np.arange(h, dtype=np.float32)[:, None]
        lower = cv2.GaussianBlur(beak * (gy >= split[None, :]), (3, 3), 0)
        map_x = np.repeat(gx[None, :], h, axis=0)
        map_y = (gy - dd[None, :]).astype(np.float32)
        moved_px = cv2.remap(src, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        moved_m = cv2.remap(lower, map_x, map_y, cv2.INTER_LINEAR, borderValue=0)[..., None]
        depth = np.clip((gy - split[None, :]) / np.maximum(dd[None, :], 1), 0, 1)[..., None]
        inside = np.array([38, 28, 92], np.float32) * (1 - 0.45 * depth)          # koyu kırmızı ağız içi
        gap = np.clip(lower - moved_m[..., 0], 0, 1)[..., None]
        gap = cv2.GaussianBlur(gap, (3, 3), 0)[..., None] if gap.ndim == 3 else gap
        roi = img[y0:y0 + h, x0:x1].astype(np.float32)
        roi = inside * gap + roi * (1 - gap)
        roi = moved_px * moved_m + roi * (1 - moved_m)
        img[y0:y0 + h, x0:x1] = roi.clip(0, 255).astype(np.uint8)

    def blink(self, img: np.ndarray, amt: float) -> None:
        """Üst kapak iner (gözün üstündeki tonlardan pürüzsüz renk), göz kalan alana sıkışır."""
        if amt <= 0.02:
            return
        for (cx, cy), (ax, ay) in EYES:
            pad = 6
            x0, y0, w, h = cx - ax - pad, cy - ay - pad, 2 * (ax + pad), 2 * (ay + pad)
            src = self.base[y0:y0 + h, x0:x0 + w].astype(np.float32)
            top, bot = pad, pad + 2 * ay
            band = self.base[y0 - 16:y0 + 2, x0:x0 + w].astype(np.float32)        # gözün üstündeki şerit
            v = band.max(axis=2)
            ok = ((v > 60) & (v < 230))[..., None]
            col = (band * ok).sum(0) / np.maximum(ok.sum(0), 1)                   # sütun ortalaması
            col = cv2.GaussianBlur(col[None], (61, 1), 0)[0]                      # yatay yumuşatma
            gx = np.arange(w, dtype=np.float32)
            nx = np.clip((gx - (ax + pad)) / ax, -1, 1)
            edge = top + amt * (bot - top) + amt * (1 - amt) * ay * 0.5 * (1 - nx ** 2)   # ortada sarkan kapak
            gy = np.arange(h, dtype=np.float32)[:, None]
            e = edge[None, :]
            eye_y = top + (gy - e) * (bot - top) / np.maximum(bot - e, 1e-3)      # göz: aşağı sıkış
            map_x = np.repeat(gx[None, :], h, axis=0)
            eye = cv2.remap(src, map_x, np.maximum(eye_y, 0).astype(np.float32), cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_REPLICATE)
            t = np.clip((gy - top) / np.maximum(e - top, 1), 0, 1)                # kapak üstten alta koyulaşır
            lid = col[None, :, :] * (1.02 - 0.16 * t[..., None] ** 2)
            out = np.where((gy < e)[..., None], lid, eye)
            lash = np.exp(-((gy - e) / 1.8) ** 2) * min(1, amt * 4)              # kirpik çizgisi
            out = out * (1 - 0.7 * lash[..., None]) + np.array([28, 34, 55]) * 0.7 * lash[..., None]
            m = np.zeros((h, w), np.float32)
            cv2.ellipse(m, (ax + pad, ay + pad), (ax + 2, ay + 2), 0, 0, 360, 1.0, -1)
            m = cv2.GaussianBlur(m, (7, 7), 0)[..., None]
            roi = img[y0:y0 + h, x0:x0 + w]
            roi[:] = (out * m + roi * (1 - m)).clip(0, 255).astype(np.uint8)

    def frown(self, img: np.ndarray, amt: float) -> None:
        d = amt * BROW_PX
        if d < 0.5:
            return
        for i, (x0, y0, x1, y1) in enumerate(BROWS):
            roi = self.base[y0:y1, x0:x1]
            h, w = roi.shape[:2]
            inner = (w, 0) if i == 0 else (0, 0)   # iç uçlar daha çok iner: çatık kaş
            gx, _ = np.meshgrid(np.arange(w), np.arange(h))
            lean = 1 - np.abs(gx - inner[0]) / w
            shift = (d * (0.4 + 0.6 * lean)).astype(np.float32)
            map_x = gx.astype(np.float32)
            map_y = (np.arange(h)[:, None] - shift).astype(np.float32)
            warped = cv2.remap(roi, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            fy = np.minimum(np.arange(h), h - 1 - np.arange(h))[:, None] / (h * 0.3)
            fx = np.minimum(np.arange(w), w - 1 - np.arange(w))[None, :] / (w * 0.2)
            a = np.clip(np.minimum(fx, fy), 0, 1)[..., None]
            img[y0:y1, x0:x1] = (warped * a + img[y0:y1, x0:x1] * (1 - a)).astype(np.uint8)


# ---------------------------------------------------------------- altyazı
def font(size: int):
    for p in FONT_PATHS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def caption_layer(text: str):
    f = font(38)
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if f.getlength(t) > W - 150 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    lines.append(cur)
    lh, pad = 50, 22
    bw = int(max(f.getlength(l) for l in lines)) + 2 * pad
    bh = lh * len(lines) + 2 * pad - 6
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    bx, by = (W - bw) // 2, H - 150 - bh
    dr.rounded_rectangle((bx, by, bx + bw, by + bh), 22, fill=(38, 22, 15, 215))
    for i, l in enumerate(lines):
        dr.text((W // 2, by + pad + i * lh), l, font=f, fill=(244, 236, 220, 255), anchor="mt")
    a = np.asarray(im).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:4] / 255


# ---------------------------------------------------------------- kare ve klip
def breathe(img: np.ndarray, t: float, period: float) -> np.ndarray:
    s = 1 + 0.009 * (0.5 - 0.5 * math.cos(2 * math.pi * t / period))
    M = cv2.getRotationMatrix2D((W / 2, H), 0, s)
    M[1, 2] -= 2 * (s - 1) * 60
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def blink_times(total: float, loop: bool, rng: random.Random) -> list[float]:
    ts, t = [], rng.uniform(0.8, 1.6)
    while t < total - (0.5 if loop else 0.3):
        ts.append(t)
        t += rng.uniform(2.4, 4.2)
    return ts


def blink_amt(t: float, times: list[float]) -> float:
    for b in times:
        x = (t - b) / 0.20                          # 200 ms kırpma
        if 0 <= x <= 1:
            return math.sin(math.pi * x)
    return 0.0


def render(clip_id: str, text: str, wav_dir: Path, face: Face, ffmpeg: str, preview: bool = False) -> Path:
    sents = sentences(text)
    loop = clip_id == "LOOP01"
    parts, sr = [], None
    for i in range(len(sents)):
        a, sr = read_wav(wav_dir / f"{clip_id}_{i:02d}.wav")
        parts.append(trim(a, sr))
    loop_len = None
    if loop:
        speech = LEAD_S + sum(len(p) for p in parts) / sr + GAP_S * (len(parts) - 1)
        loop_len = max(LOOP_MIN_S, math.ceil(speech + 1.5))
    audio, spans = build_track(parts, sr, loop_len)
    total = len(audio) / sr
    n = int(round(total * FPS))
    mouth = mouth_curve(audio, sr, n)
    rng = random.Random(clip_id)
    blinks = blink_times(total, loop, rng)
    period = total / max(1, round(total / 3.4)) if loop else 3.4
    caps = [] if loop else [caption_layer(s) for s in sents]
    angry = [s.endswith("!") and clip_id != "DES01" for s in sents]
    tl = Timeline(clip_id, spans, total)

    def frame(k: int) -> np.ndarray:
        t = k / FPS
        img = face.base.copy()
        fr = 0.0
        for (s0, s1), ang in zip(spans, angry):
            if ang:
                fr = max(fr, min(1, (t - s0 + 0.15) / 0.2, (s1 + 0.35 - t) / 0.25))
        ctl = tl.face(t)
        face.frown(img, max(0.0, fr, ctl["frown"]))
        face.blink(img, max(0.0 if ctl["noblink"] else blink_amt(t, blinks), ctl["droop"]))
        face.mouth(img, float(mouth[min(k, n - 1)]))
        img = tl.draw(img.astype(np.float32), t, "pre")
        img = breathe(img, t, period)
        img = tl.draw(img, t, "post")
        for (s0, s1), (rgb, al) in zip(spans, caps):
            v = min(1, (t - s0 + 0.12) / 0.15, (s1 + 0.25 - t) / 0.15)
            if v > 0:
                img = rgb * (al * v) + img * (1 - al * v)
        return img.clip(0, 255).astype(np.uint8)

    if preview:
        ks = [int((s0 + 0.75 * (s1 - s0)) * FPS) for s0, s1 in spans]   # her cümlenin sonlarına doğru
        sheet = np.hstack([cv2.resize(frame(min(k, n - 1)), (W // 3, H // 3)) for k in ks])
        out = wav_dir / f"{clip_id}_onizleme.png"
        cv2.imwrite(str(out), sheet)
        return out

    wav_out = wav_dir / f"{clip_id}_tam.wav"
    with wave.open(str(wav_out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(audio, -32768, 32767).astype(np.int16).tobytes())
    out = OUT / f"{clip_id}.mp4"
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav_out), "-c:v", "libx264", "-preset", "medium", "-crf", "24",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-ar", "44100", "-movflags", "+faststart",
           "-shortest", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg hata verdi: {clip_id}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="Üretilecek clip_id'ler (boş: hepsi)")
    ap.add_argument("--kare", action="store_true", help="Video yerine önizleme karesi üret")
    args = ap.parse_args()

    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    texts = {c["clip_id"]: c["transcript"] for c in cat["clips"]}
    texts[cat["wait_loop"]["clip_id"]] = cat["wait_loop"]["transcript"]
    ids = args.ids or list(texts)
    unknown = [i for i in ids if i not in texts]
    if unknown:
        sys.exit(f"Katalogda yok: {unknown}")

    img = cv2.imread(str(OUT / "hayri.jpg"))
    face = Face(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA) if img.shape[:2] != (H, W) else img)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jobs = [{"id": f"{cid}_{i:02d}", "ssml": ssml(s, cid)}
                for cid in ids for i, s in enumerate(sentences(texts[cid]))]
        synthesize(jobs, tmp)
        for cid in ids:
            out = render(cid, texts[cid], tmp, face, ffmpeg, preview=args.kare)
            if args.kare:
                dst = Path(tempfile.gettempdir()) / out.name
                dst.write_bytes(out.read_bytes())
                out = dst
            print(f"{cid}: {out}")


if __name__ == "__main__":
    main()
