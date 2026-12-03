#!/usr/bin/env python3
"""Git Acil Servisi özgün klip üreticisi.

`tools/clip_content.py` içindeki senaryolardan terminal animasyonlu,
altyazılı MP4 (H.264, yuv420p, faststart) klipler ve .txt transkriptler üretir.

Gereksinimler (yalnızca klipleri YENİDEN üretmek için): Pillow + ffmpeg.
Uygulamanın kendisi bu araçlara ihtiyaç duymaz.

Kullanım:
    python3 tools/make_clips.py            # tüm klipler + bekleme döngüsü
    python3 tools/make_clips.py git-reset-modes wait-loop
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clip_content import CLIPS, WAIT_LOOP_TRANSCRIPT  # noqa: E402

OUT_DIR = ROOT / "public" / "clips"
CATALOG = json.loads((ROOT / "src" / "catalog.json").read_text(encoding="utf-8"))

W, H, FPS = 1280, 720, 20
# Linux, Windows ve macOS font dizinleri (Türkçe karakter destekli fontlar aranır).
FONT_DIRS = [Path("/usr/share/fonts"), Path("C:/Windows/Fonts"), Path("/Library/Fonts"), Path("/System/Library/Fonts")]


def _font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        for font_dir in FONT_DIRS:
            if font_dir.is_dir():
                for path in font_dir.rglob(name):
                    return ImageFont.truetype(str(path), size)
    raise SystemExit(f"Font bulunamadı: {candidates}")


SANS = ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf"]
SANS_BOLD = ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"]
# Ligatürsüz eş aralıklı fontlar: "->" gibi çıktılar terminaldeki gibi görünür.
MONO = ["DejaVuSansMono.ttf", "consola.ttf", "Menlo.ttc"]
MONO_BOLD = ["DejaVuSansMono-Bold.ttf", "consolab.ttf", "Menlo.ttc"]

F = {
    "brand": _font(SANS_BOLD, 26),
    "badge": _font(SANS_BOLD, 20),
    "title": _font(SANS_BOLD, 52),
    "h2": _font(SANS_BOLD, 40),
    "body": _font(SANS, 34),
    "caption": _font(SANS, 28),
    "mono": _font(MONO, 23),
    "mono_bold": _font(MONO_BOLD, 23),
    "mono_big": _font(MONO_BOLD, 30),
    "small": _font(SANS, 20),
}

# "Dusty Pink & Soft Lavender" kimliğinin koyu (video) yüzü: mürdüm/grafit zemin,
# toz pembe ve lila vurgular. Anahtar adları anlamı korur (ör. "yellow" = uyarı rengi).
C = {
    "bg": (43, 35, 41),          # #2B2329 grafit
    "panel": (58, 46, 56),       # #3A2E38
    "term": (33, 27, 31),        # #211B1F
    "border": (88, 72, 84),
    "text": (244, 236, 239),     # #F4ECEF
    "muted": (205, 190, 198),    # #CDBEC6
    "red": (235, 160, 182),      # vurgu / hata: koyu toz pembe #EBA0B6
    "green": (201, 167, 183),    # gül kurusu #C9A7B7 (nabız çizgisi, ilerleme)
    "yellow": (241, 201, 170),   # uyarı: yumuşak kayısı #F1C9AA (pembeden ayrışır)
    "blue": (184, 170, 226),     # lila #B8AAE2
    "prompt": (200, 186, 236),   # komut istemi "$": lila #C8BAEC
    "comment": (166, 148, 160),
}

CATEGORY_COLORS = {
    "recovery": (201, 167, 183),
    "undo": (184, 170, 226),
    "branching": (215, 183, 224),
    "conflict": (235, 207, 216),
    "remote": (227, 169, 188),
    "security": (241, 201, 170),
    "fallback": (205, 190, 198),
}


def wrap(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if font.getlength(trial) <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_cross(d: ImageDraw.ImageDraw, x: int, y: int, s: int, color=C["red"]) -> None:
    t = s // 3
    d.rectangle([x + t, y, x + 2 * t, y + s], fill=color)
    d.rectangle([x, y + t, x + s, y + 2 * t], fill=color)


def draw_header(d: ImageDraw.ImageDraw, clip_id: str, category: str) -> None:
    d.rectangle([0, 0, W, 64], fill=C["panel"])
    d.line([0, 64, W, 64], fill=C["border"], width=2)
    draw_cross(d, 28, 18, 28)
    d.text((72, 18), "GİT ACİL SERVİSİ", font=F["brand"], fill=C["text"])
    label = CATALOG["categories"].get(category, category).upper()
    color = CATEGORY_COLORS.get(category, C["muted"])
    tw = F["badge"].getlength(label)
    d.rounded_rectangle([W - 40 - tw - 28, 16, W - 40, 48], radius=14, outline=color, width=2)
    d.text((W - 40 - tw - 14, 20), label, font=F["badge"], fill=color)
    idw = F["small"].getlength(clip_id)
    d.text((W - 40 - tw - 28 - 24 - idw, 22), clip_id, font=F["small"], fill=C["muted"])


def draw_caption(d: ImageDraw.ImageDraw, text: str) -> None:
    if not text:
        return
    lines = wrap(text, F["caption"], W - 160)[:2]
    top = 612
    d.rectangle([0, top - 10, W, H - 8], fill=(26, 21, 25))  # koyu grafit altyazı bandı
    for i, line in enumerate(lines):
        lw = F["caption"].getlength(line)
        d.text(((W - lw) / 2, top + i * 38), line, font=F["caption"], fill=C["text"])


def draw_progress(d: ImageDraw.ImageDraw, frac: float, category: str) -> None:
    d.rectangle([0, H - 8, W, H], fill=C["panel"])
    d.rectangle([0, H - 8, int(W * max(0.0, min(1.0, frac))), H], fill=CATEGORY_COLORS.get(category, C["red"]))


def draw_warning_icon(d: ImageDraw.ImageDraw, x: int, y: int, s: int) -> None:
    d.polygon([(x + s / 2, y), (x + s, y + s), (x, y + s)], fill=C["yellow"])
    d.rectangle([x + s / 2 - 3, y + s * 0.32, x + s / 2 + 3, y + s * 0.7], fill=C["bg"])
    d.rectangle([x + s / 2 - 3, y + s * 0.78, x + s / 2 + 3, y + s * 0.88], fill=C["bg"])


# ---------------------------------------------------------------- sahneler

def scene_title(d, clip, meta):
    d.text((80, 150), "VAKA KAYDI", font=F["badge"], fill=C["red"])
    y = 190
    for line in wrap(meta["title"], F["title"], W - 160):
        d.text((80, y), line, font=F["title"], fill=C["text"])
        y += 66
    d.text((80, y + 30), f"clip_id: {meta['id']}", font=F["mono"], fill=C["muted"])


def scene_scenario(d, clip, meta):
    draw_cross(d, 80, 140, 34, C["red"])
    d.text((130, 138), "Vaka", font=F["h2"], fill=C["text"])
    y = 220
    for line in wrap(clip["scenario"], F["body"], W - 180):
        d.text((80, y), line, font=F["body"], fill=C["text"])
        y += 50


def scene_terminal(d, lines: list[tuple[str, str]]):
    x0, y0, x1, y1 = 50, 86, W - 50, 590
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=C["term"], outline=C["border"], width=2)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 36], fill=C["panel"])
    for i, col in enumerate((C["red"], C["yellow"], C["green"])):
        d.ellipse([x0 + 18 + i * 24, y0 + 12, x0 + 32 + i * 24, y0 + 26], fill=col)
    d.text((x0 + 110, y0 + 8), "~/proje — bash", font=F["small"], fill=C["muted"])
    max_lines = 14
    visible = lines[-max_lines:]
    y = y0 + 52
    for kind, text in visible:
        text = text.expandtabs(8)  # git çıktısındaki sekmeler fontta kutu olarak çizilmesin
        x = x0 + 24
        if kind == "cmd":
            d.text((x, y), "$", font=F["mono_bold"], fill=C["prompt"])
            d.text((x + 22, y), text, font=F["mono_bold"], fill=C["text"])
        elif kind == "comment":
            danger = any(k in text for k in ("DİKKAT", "TEHLİKELİ", "kaybolur", "veri kayb"))
            d.text((x, y), text, font=F["mono_bold"] if danger else F["mono"], fill=C["yellow"] if danger else C["comment"])
        elif kind == "cursor":
            d.text((x, y), "$", font=F["mono_bold"], fill=C["prompt"])
            d.text((x + 22, y), text, font=F["mono_bold"], fill=C["text"])
            cx = x + 22 + F["mono_bold"].getlength(text) + 2
            d.rectangle([cx, y + 3, cx + 11, y + 27], fill=C["text"])
        else:
            color = C["red"] if any(k in text for k in ("CONFLICT", "error", "rejected", "TEHLİKELİ")) else C["muted"]
            if text.startswith(("<<<<<<<", ">>>>>>>", "=======")):
                color = C["yellow"]
            d.text((x + 22, y), text, font=F["mono"], fill=color)
        y += 32


def scene_warnings(d, clip, meta):
    draw_warning_icon(d, 80, 120, 44)
    d.text((140, 122), "Dikkat", font=F["h2"], fill=C["yellow"])
    y = 210
    for warning in clip["warnings"]:
        lines = wrap(warning, F["body"], W - 220)
        d.ellipse([92, y + 16, 106, y + 30], fill=C["yellow"])
        for line in lines:
            d.text((130, y), line, font=F["body"], fill=C["text"])
            y += 48
        y += 22


def scene_summary(d, clip, meta):
    d.text((80, 122), "Özet: hatırlanacak komutlar", font=F["h2"], fill=C["text"])
    y = 220
    for cmd in clip["summary"]:
        tw = F["mono_big"].getlength(cmd)
        d.rounded_rectangle([80, y, 80 + tw + 48, y + 58], radius=10, fill=C["term"], outline=C["border"], width=2)
        d.text((104, y + 10), cmd, font=F["mono_big"], fill=C["prompt"])
        y += 84


# --------------------------------------------------------------- zaman çizelgesi

def build_timeline(clip_id: str):
    """[(süre_sn, çizim(d, t), altyazı(t), geçiş_efekti)] listesi döndürür."""
    clip = CLIPS[clip_id]
    meta = next(c for c in CATALOG["clips"] if c["id"] == clip_id)
    segs = []

    def static(fn, caption, dur):
        segs.append((dur, lambda d, t: fn(d, clip, meta), lambda t: caption, True))

    static(scene_title, "", 3.0)
    static(scene_scenario, clip["scenario"], max(5.0, len(clip["scenario"]) / 15))

    history: list[tuple[str, str]] = []
    for step in clip["steps"]:
        events = []  # (başlangıç, bitiş, komut, çıktı)
        t = 0.4
        for cmd, out in step["cmds"]:
            typing = max(0.6, len(cmd) / 26)
            events.append((t, t + typing, cmd, out))
            t += typing + 0.6
        dur = max(t + 1.4, len(step["say"]) / 14 + 0.8)
        base = list(history)

        def draw_step(d, tt, base=base, events=events):
            lines = list(base)
            for start, end, cmd, out in events:
                if tt < start:
                    lines.append(("cursor", ""))
                    break
                if tt < end:
                    n = int(len(cmd) * (tt - start) / (end - start))
                    lines.append(("comment" if cmd.startswith("#") else "cursor", cmd[:n]))
                    break
                lines.append(("comment", cmd) if cmd.startswith("#") else ("cmd", cmd))
                lines.extend(("out", o) for o in out)
            scene_terminal(d, lines)

        segs.append((dur, draw_step, lambda tt, s=step["say"]: s, False))
        for cmd, out in step["cmds"]:
            history.append(("comment", cmd) if cmd.startswith("#") else ("cmd", cmd))
            history.extend(("out", o) for o in out)

    warn_text = sum(len(w) for w in clip["warnings"])
    static(scene_warnings, "", max(6.0, warn_text / 18))
    static(scene_summary, "", 4.0)
    return clip, meta, segs


def render_clip(clip_id: str) -> Path:
    clip, meta, segs = build_timeline(clip_id)
    total = sum(s[0] for s in segs)
    out = OUT_DIR / f"{clip_id}.mp4"
    proc = ffmpeg_writer(out)
    cache: dict = {}
    frame_no = 0
    for dur, draw_fn, caption_fn, fades in segs:
        n_frames = int(round(dur * FPS))
        for i in range(n_frames):
            tt = i / FPS
            fade = min(1.0, tt / 0.3) if fades else 1.0
            img = Image.new("RGB", (W, H), C["bg"])
            d = ImageDraw.Draw(img)
            draw_header(d, clip_id, meta["category"])
            draw_fn(d, tt)
            draw_caption(d, caption_fn(tt))
            draw_progress(d, frame_no / (total * FPS), meta["category"])
            if fade < 1.0:
                img = Image.blend(Image.new("RGB", (W, H), C["bg"]), img, fade)
            raw = img.tobytes()
            proc.stdin.write(raw)
            frame_no += 1
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"ffmpeg hata verdi: {clip_id}")
    write_transcript(clip_id, clip, meta, total)
    return out


def ffmpeg_writer(out: Path) -> subprocess.Popen:
    return subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "28",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE,
    )


def write_transcript(clip_id: str, clip: dict, meta: dict, total: float) -> None:
    cat = CATALOG["categories"][meta["category"]]
    parts = [
        f"Git Acil Servisi — {meta['title']}",
        f"Klip: {clip_id} · Kategori: {cat} ({meta['category']}) · Süre: ~{round(total)} sn",
        "",
        f"[Vaka] {clip['scenario']}",
        "",
    ]
    for i, step in enumerate(clip["steps"], 1):
        parts.append(f"[{i}] {step['say']}")
        for cmd, out in step["cmds"]:
            parts.append(f"    {cmd}" if cmd.startswith("#") else f"    $ {cmd}")
            parts.extend(f"      {o}" for o in out)
        parts.append("")
    parts.append("[Dikkat]")
    parts.extend(f"- {w}" for w in clip["warnings"])
    parts.append("")
    parts.append("[Özet]")
    parts.extend(f"- {s}" for s in clip["summary"])
    (OUT_DIR / f"{clip_id}.txt").write_text("\n".join(parts) + "\n", encoding="utf-8")


# --------------------------------------------------------------- bekleme döngüsü

def render_wait_loop(seconds: float = 8.0) -> Path:
    out = OUT_DIR / "wait-loop.mp4"
    proc = ffmpeg_writer(out)
    n = int(seconds * FPS)
    tips = "İpucu: Panik yapma, önce git status ve git reflog."
    for i in range(n):
        phase = i / n  # 0..1, döngü başı ile sonu aynı kare
        img = Image.new("RGB", (W, H), C["bg"])
        d = ImageDraw.Draw(img)
        # acil ışıkları (kırmızı/mavi, 4 tam periyot)
        pulse = (math.sin(phase * 2 * math.pi * 4) + 1) / 2
        red = tuple(int(c * (0.25 + 0.75 * pulse)) for c in C["red"])
        blue = tuple(int(c * (0.25 + 0.75 * (1 - pulse))) for c in C["blue"])
        d.rounded_rectangle([40, 30, 340, 58], radius=14, fill=red)
        d.rounded_rectangle([W - 340, 30, W - 40, 58], radius=14, fill=blue)
        draw_cross(d, W // 2 - 30, 100, 60)
        title = "GİT ACİL SERVİSİ"
        d.text(((W - F["title"].getlength(title)) / 2, 180), title, font=F["title"], fill=C["text"])
        dots = "." * (1 + int(phase * 8) % 3)
        sub = "Vakanız triyaj ediliyor"
        sw = F["h2"].getlength(sub + "...")
        d.text(((W - sw) / 2, 262), sub + dots, font=F["h2"], fill=C["muted"])
        # commit nabız çizgisi: kayan EKG + commit noktaları
        base_y, x_start, x_end = 430, 80, W - 80
        pts = []
        shift = phase * 320
        for x in range(x_start, x_end, 4):
            u = ((x - x_start + shift) % 320) / 320
            if 0.40 < u < 0.46:
                y = base_y - 90 * math.sin((u - 0.40) / 0.06 * math.pi)
            elif 0.46 < u < 0.50:
                y = base_y + 40 * math.sin((u - 0.46) / 0.04 * math.pi)
            else:
                y = base_y
            pts.append((x, y))
        d.line(pts, fill=C["green"], width=4)
        first = x_start + (96 - shift) % 320  # EKG periyodunda u=0.3 noktası
        for k in range(5):
            cx = first + k * 320
            if cx <= x_end:
                d.ellipse([cx - 10, base_y - 10, cx + 10, base_y + 10], fill=C["bg"], outline=C["green"], width=4)
        # dönen göstergeler
        cx, cy, r = W // 2, 540, 22
        for k in range(12):
            a = 2 * math.pi * (k / 12 + phase * 2)
            alpha = (k + 1) / 12
            col = tuple(int(c * alpha) for c in C["text"])
            d.ellipse([cx + r * math.cos(a) - 4, cy + r * math.sin(a) - 4,
                       cx + r * math.cos(a) + 4, cy + r * math.sin(a) + 4], fill=col)
        tw = F["caption"].getlength(tips)
        d.text(((W - tw) / 2, 610), tips, font=F["caption"], fill=C["yellow"])
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg hata verdi: wait-loop")
    (OUT_DIR / "wait-loop.txt").write_text(WAIT_LOOP_TRANSCRIPT + "\n", encoding="utf-8")
    return out


def main(argv: list[str]) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = argv or [*CLIPS.keys(), "wait-loop"]
    for target in targets:
        path = render_wait_loop() if target == "wait-loop" else render_clip(target)
        print(f"✓ {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1:])
