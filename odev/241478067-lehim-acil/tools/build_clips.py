"""Özgün klipleri üretir: catalog.json metni -> cümle cümle TTS + Pillow kare -> ffmpeg mp4.

Her cümle bir "adım"dır; seslendirilen adım ekranda vurgulanır.
Gerekenler (yalnızca klipleri yeniden üretmek için): pip install edge-tts pillow, PATH'te ffmpeg.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WEB = Path(__file__).resolve().parent.parent / "web"
W, H, S = 1280, 720, 2  # S: kenar yumuşatma için çizim ölçeği
INK, MUTED, DIM = (244, 241, 232), (166, 178, 180), (104, 116, 120)
COLORS = {"joint": (255, 184, 76), "tool": (94, 196, 255), "rework": (190, 150, 255),
          "safety": (255, 112, 98), "component": (104, 222, 156), "fallback": (186, 192, 200), "loop": (255, 184, 76)}
LABELS = {"joint": "LEHİM EKLEMİ", "tool": "HAVYA VE SARF", "rework": "SÖKME VE ONARIM",
          "safety": "GÜVENLİK", "component": "KOMPONENT", "fallback": "NETLEŞTİRME", "loop": "BEKLEMEDE"}
SILVER, COPPER, BOARD = (206, 214, 220), (214, 138, 76), (20, 78, 58)
GAP = 0.3  # cümle arası sessizlik (sn)


def font(size: int, bold: bool = False):
    names = ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise SystemExit("Uygun TrueType yazı tipi bulunamadı.")


class Scaled:
    """320x230'luk çizim koordinatlarını (sol üst 600,140) büyük tuvale taşır."""

    def __init__(self, draw, x, y, k):
        self.d, self.x, self.y, self.k = draw, x, y, k

    def _pts(self, xy):
        if isinstance(xy[0], (tuple, list)):
            return [(self.x + (a - 600) * self.k, self.y + (b - 140) * self.k) for a, b in xy]
        return [self.x + (v - 600) * self.k if i % 2 == 0 else self.y + (v - 140) * self.k for i, v in enumerate(xy)]

    def _kw(self, kw):
        if "width" in kw:
            kw["width"] = int(kw["width"] * self.k)
        if "font" in kw:
            kw["font"] = kw["font"].font_variant(size=int(kw["font"].size * self.k))
        return kw

    def line(self, xy, **kw):
        self.d.line(self._pts(xy), **self._kw(kw))

    def polygon(self, xy, **kw):
        self.d.polygon(self._pts(xy), **self._kw(kw))

    def ellipse(self, xy, **kw):
        self.d.ellipse(self._pts(xy), **self._kw(kw))

    def rectangle(self, xy, **kw):
        self.d.rectangle(self._pts(xy), **self._kw(kw))

    def rounded_rectangle(self, xy, radius, **kw):
        self.d.rounded_rectangle(self._pts(xy), int(radius * self.k), **self._kw(kw))

    def pieslice(self, xy, start, end, **kw):
        self.d.pieslice(self._pts(xy), start, end, **self._kw(kw))

    def text(self, xy, text, **kw):
        self.d.text(tuple(self._pts(xy)), text, **self._kw(kw))


def iron(d, x, y, accent):
    d.line([(x + 150, y - 150), (x + 62, y - 62)], fill=accent, width=34)
    d.line([(x + 62, y - 62), (x + 22, y - 22)], fill=SILVER, width=16)
    d.polygon([(x + 28, y - 34), (x, y), (x + 34, y - 28)], fill=SILVER)


def pad(d, x, y, solder=True):
    d.ellipse([x - 52, y - 14, x + 52, y + 18], fill=COPPER)
    d.line([(x, y - 110), (x, y + 6)], fill=SILVER, width=9)
    if solder:
        d.polygon([(x - 42, y), (x - 8, y - 54), (x + 8, y - 54), (x + 42, y)], fill=SILVER)


def art(d, clip_id, accent):
    """Her klibe ait basit teknik çizim (x: 600-920, y: 140-370)."""
    cx, cy = 760, 310
    if clip_id == "JOINT_01":
        pad(d, cx, cy, False)
        for dx, dy, r in ((-22, -10, 20), (6, -22, 24), (24, -6, 17), (-4, -44, 15)):
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(140, 146, 150), outline=(80, 82, 84), width=2)
    elif clip_id == "JOINT_02":
        pad(d, cx - 65, cy); pad(d, cx + 65, cy)
        d.line([(cx - 52, cy - 24), (cx + 52, cy - 24)], fill=accent, width=20)
    elif clip_id == "TOOL_01":
        iron(d, 680, 330, accent); d.polygon([(708, 296), (680, 330), (714, 302), (742, 268), (726, 258)], fill=(44, 36, 30))
    elif clip_id == "TOOL_02":
        d.text((642, 160), "320 / 350 °C", font=font(40, True), fill=INK); iron(d, 690, 350, accent)
    elif clip_id == "TOOL_03":
        pad(d, cx - 30, cy, False); d.rounded_rectangle([800, 180, 860, 300], 10, fill=accent)
        d.polygon([(815, 300), (845, 300), (832, 335)], fill=INK)
        for x, y in ((740, 285), (770, 300), (722, 302)):
            d.ellipse([x, y, x + 12, y + 12], fill=(240, 200, 90))
    elif clip_id == "REWORK_01":
        pad(d, cx, cy)
        for i in range(8):
            d.line([(620 + i * 16, 238), (640 + i * 16, 262)], fill=COPPER, width=7)
        iron(d, 765, 245, accent)
    elif clip_id == "REWORK_02":
        d.ellipse([cx - 60, cy - 10, cx + 60, cy + 30], outline=(130, 88, 56), width=6)
        d.polygon([(cx - 50, cy - 70), (cx + 62, cy - 120), (cx + 70, cy - 98), (cx - 40, cy - 48)], fill=COPPER)
    elif clip_id == "REWORK_03":
        for x in (690, 830):
            d.rectangle([x - 34, 305, x + 34, 330], fill=COPPER)
        d.polygon([(668, 305), (705, 305), (790, 190), (755, 175)], fill=(40, 40, 44), outline=SILVER, width=3)
    elif clip_id == "SAFE_01":
        d.line([(760, 170), (862, 338), (658, 338), (760, 170), (794, 226)], fill=accent, width=12, joint="curve")
        d.text((747, 215), "!", font=font(86, True), fill=accent)
    elif clip_id == "SAFE_02":
        iron(d, 640, 355, accent)
        for off in (0, 55, 110):
            d.line([(660 + off, 300), (690 + off, 265), (660 + off, 225), (690 + off, 185)], fill=MUTED, width=8, joint="curve")
    elif clip_id == "SAFE_03":
        d.ellipse([680, 175, 840, 335], outline=SILVER, width=22); d.text((729, 220), "Pb", font=font(50, True), fill=accent)
    elif clip_id == "CARE_01":
        d.polygon([(780, 160), (700, 270), (755, 270), (720, 355), (830, 230), (770, 230), (815, 160)], fill=accent)
    elif clip_id == "CARE_02":
        d.rounded_rectangle([690, 165, 830, 345], 14, fill=(236, 188, 48))
        d.rectangle([708, 185, 812, 235], fill=(18, 24, 28)); d.text((724, 186), "0.00", font=font(34, True), fill=accent)
        d.ellipse([735, 255, 785, 305], fill=(18, 24, 28))
    elif clip_id == "CARE_03":
        d.pieslice([710, 175, 810, 275], 180, 360, fill=accent); d.rectangle([710, 225, 810, 280], fill=accent)
        d.line([(735, 280), (735, 345)], fill=SILVER, width=8); d.line([(785, 280), (785, 320)], fill=SILVER, width=8)
        d.text((645, 180), "+", font=font(54, True), fill=INK); d.text((850, 180), "−", font=font(54, True), fill=INK)
    elif clip_id == "LOOP":
        iron(d, 665, 345, accent); d.text((800, 215), "?", font=font(96, True), fill=INK)
    else:
        d.text((728, 170), "?", font=font(130, True), fill=INK)


def background(accent):
    """Koyu zemin + sağ üstte kategori renginde yumuşak ışık."""
    base = Image.new("RGB", (W, H), (13, 18, 21))
    glow = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(glow).ellipse([95, -25, 185, 65], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(18)).resize((W, H))
    base.paste(Image.new("RGB", (W, H), accent), (0, 0), glow)
    return base


def wrap(d, text, face, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and d.textlength(trial, font=face) > width:
            lines.append(line); line = word
        else:
            line = trial
    return lines + [line]


def frame(path, clip_id, category, title, steps, active):
    accent = COLORS[category]
    img = background(accent).resize((W * S, H * S))
    d = ImageDraw.Draw(img)

    def s(*v):
        return [x * S for x in v]

    d.text(s(64, 40), "LEHİM ACİL SERVİSİ", font=font(20 * S, True), fill=INK)
    chip = font(16 * S, True)
    right = 64 * S + d.textlength(LABELS[category], font=chip) + 28 * S
    d.rounded_rectangle([64 * S, 86 * S, right, 118 * S], 16 * S, fill=accent)
    d.text(s(78, 90), LABELS[category], font=chip, fill=(18, 20, 22))

    size = 50
    while d.textlength(title, font=font(size * S, True)) > 700 * S:
        size -= 2
    d.text(s(64, 132), title, font=font(size * S, True), fill=INK)

    # Adım listesi: sığana kadar punto küçültülür.
    for body in (26, 24, 22, 20):
        face = font(body * S)
        blocks = [wrap(d, step, face, 640 * S) for step in steps]
        height = sum(len(b) * (body + 9) + 26 for b in blocks)
        if height <= 390:
            break
    y = 222
    for i, lines in enumerate(blocks):
        box = len(lines) * (body + 9) + 16
        on = i == active
        if on:
            d.rounded_rectangle(s(52, y, 776, y + box), 12 * S, fill=(34, 43, 48))
            d.rounded_rectangle(s(52, y, 58, y + box), 3 * S, fill=accent)
        d.ellipse(s(72, y + 12, 100, y + 40), fill=accent if on else (44, 54, 59))
        num = font(15 * S, True)
        d.text(s(86, y + 26), str(i + 1), font=num, anchor="mm", fill=(18, 20, 22) if on else MUTED)
        for j, line in enumerate(lines):
            d.text(s(114, y + 8 + j * (body + 9)), line, font=face, fill=INK if on else (MUTED if i < active else DIM))
        y += box + 10

    d.rounded_rectangle(s(808, 132, 1216, 560), 28 * S, fill=BOARD)
    for gx in range(838, 1200, 34):  # kart üzerindeki delikler
        for gy in range(162, 540, 34):
            d.ellipse(s(gx - 3, gy - 3, gx + 3, gy + 3), fill=(38, 104, 80))
    art(Scaled(d, 826 * S, 206 * S, 1.16 * S), clip_id, accent)

    d.text(s(1216, 44), clip_id.replace("LOOP", "TRİYAJ"), font=font(16 * S), anchor="ra", fill=DIM)
    img.resize((W, H), Image.LANCZOS).save(path)


def run(*cmd):
    subprocess.run(cmd, check=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True)
    return float(out.stdout)


def render(tmp, clip_id, category, title, text, voice, rate, out):
    steps = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p]
    inputs, parts, total = [], [], 0.0
    for i, step in enumerate(steps):
        png, mp3 = tmp / f"{clip_id}_{i}.png", tmp / f"{clip_id}_{i}.mp3"
        frame(png, clip_id, category, title, steps, i)
        run(sys.executable, "-m", "edge_tts", "--voice", voice, f"--rate={rate}", "--text", step, "--write-media", str(mp3))
        length = round((duration(mp3) + GAP) * 15) / 15
        total += length
        inputs += ["-loop", "1", "-framerate", "15", "-t", f"{length:.3f}", "-i", str(png), "-i", str(mp3)]
        parts.append(f"[{2 * i + 1}:a]aresample=48000,apad,atrim=0:{length:.3f}[a{i}]")
    wave = "0x%02x%02x%02x" % COLORS[category]
    n = len(steps)
    graph = ";".join(parts) + ";" + "".join(f"[{2 * i}:v][a{i}]" for i in range(n)) + (
        f"concat=n={n}:v=1:a=1[base][voice];[voice]asplit[a][w];"
        f"[w]showwaves=s=1152x68:mode=cline:rate=15:scale=sqrt:draw=full:colors=white,format=gray[mask];"
        f"color=c={wave}:s=1152x68:r=15,format=rgba[ink];[ink][mask]alphamerge[sw];"
        f"color=c={wave}:s={W}x8:r=15[bar];"
        "[base]format=rgb24[rgb];[rgb][sw]overlay=64:620:format=rgb:shortest=1[x];"
        f"[x][bar]overlay=x='-W+W*t/{total:.3f}':y={H - 8}:shortest=1,format=yuv420p[v]")
    run("ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "31", "-c:a", "aac", "-b:a", "64k", "-t", f"{total:.3f}",
        "-movflags", "+faststart", str(out))
    print(out.name, out.stat().st_size // 1024, "KB", f"{total:.1f} sn")


def main():
    data = json.loads((WEB / "catalog.json").read_text(encoding="utf-8"))
    only = set(sys.argv[1:])
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for c in data["clips"]:
            if not only or c["clip_id"] in only:
                render(tmp, c["clip_id"], c["category"], c["title"], c["transcript"], "tr-TR-AhmetNeural", "+4%",
                       WEB / c["video"])
        if not only or "LOOP" in only:
            render(tmp, "LOOP", "loop", "Sorununu yaz", data["loop"]["transcript"], "tr-TR-EmelNeural", "-3%",
                   WEB / data["loop"]["video"])


if __name__ == "__main__":
    main()
