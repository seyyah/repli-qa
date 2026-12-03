"""Replik ↔ görsel efekt eşlemesi (klip_uret.py kullanır).

Her efekt bir cümleye (veya cümle aralığına) bağlıdır; zamanlama, o cümlenin seste
gerçekten söylendiği aralıktan gelir. Böylece "Kulaklarından duman tütüyor" denirken
duman çıkar, "ışığı ben kapatırım" denirken oda kararır.

Aşamalar:
  face  – yüz kontrolü (uykulu göz, kırpmama, çatık kaş); yüz düzenlemelerinden önce
  pre   – Hayri'ye yapışık katman (emoji, duman, çatlak); nefes hareketiyle birlikte kıpırdar
  post  – ekran katmanı (karartma, spot ışığı, sarsıntı, sayaç, menü kartı, nefes halkası)
"""

from __future__ import annotations

import math
import random
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EMOJI_FONT = "C:/Windows/Fonts/seguiemj.ttf"
TEXT_FONT = "C:/Windows/Fonts/segoeuib.ttf"
W, H = 720, 1280

# Yer imleri (hayri.jpg koordinatları). Altyazı kutusu ~y 940'tan aşağıda; efektler onun üstünde kalır.
HEAD_TOP = (360, 190)
BESIDE = (612, 730)            # sağda, çay bardağının üstü
LEFT = (118, 700)              # solda, kitap yığınının üstü
EARS = [(175, 360, -28), (560, 345, 28)]          # x, y, yatay sürüklenme (px/sn)
HEAD = [(300, 305, -12), (420, 298, 12)]
LENSES = [((255, 558), 98), ((482, 522), 92)]

# clip_id -> efekt listesi. s: cümle indeksi ya da (ilk, son); at: cümle içinde başlangıç oranı;
# hold: son cümleden sonra ek süre (sn); dur: sabit süre (sn, hold yerine).
EFFECTS: dict[str, list[dict]] = {
    "LOOP01": [
        {"s": (0, 1), "fx": "droop", "amt": 0.62},
        {"s": 2, "fx": "pop", "ch": "❗", "pos": (528, 330), "size": 90, "shake": 10},
        {"s": 3, "fx": "droop", "amt": 0.5, "at": 0.3},
        {"s": 4, "fx": "pop", "ch": "👂", "pos": (612, 430), "size": 90, "at": 0.4},
    ],
    "ERT01": [
        {"s": 0, "fx": "noblink"},
        {"s": 0, "fx": "pop", "ch": "📖", "pos": LEFT, "size": 120, "bob": 2},
        {"s": 2, "fx": "pop", "ch": "✨", "pos": (190, 300), "size": 70, "at": 0.3},
        {"s": 2, "fx": "pop", "ch": "✨", "pos": (548, 280), "size": 60, "at": 0.45},
        {"s": 3, "fx": "pop", "ch": "🧦", "pos": BESIDE, "size": 110, "shake": 8, "at": 0.4},
    ],
    "TEL01": [
        {"s": (1, 2), "fx": "pop", "ch": "📱", "pos": BESIDE, "size": 120, "shake": 10, "hold": 0.3},
        {"s": 3, "fx": "fly", "ch": "📱", "from": BESIDE, "to": (900, 60), "size": 120, "hold": 0.6,
         "start": 0.5, "spin": 540},
        {"s": 4, "fx": "timer", "at": 0.05, "hold": 1.0},
    ],
    "REL01": [
        {"s": 0, "fx": "pop", "ch": "🐱", "pos": LEFT, "size": 120, "at": 0.25},
        {"s": 0, "fx": "pop", "ch": "⏰", "pos": BESIDE, "size": 115, "shake": 14, "at": 0.6},
        {"s": 3, "fx": "pop", "ch": "🔒", "pos": BESIDE, "size": 110},
        {"s": 3, "fx": "timer", "at": 0.5, "hold": 0.6},
        {"s": 4, "fx": "spotlight", "hold": 2.0},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (180, 330), "size": 70},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (560, 300), "size": 80, "at": 0.3},
    ],
    "TRI01": [
        {"s": (0, 1), "fx": "crack", "at": 0.62},
        {"s": 0, "fx": "shake", "at": 0.62, "dur": 0.45, "amp": 9},
        {"s": 2, "fx": "pop", "ch": "👉", "pos": BESIDE, "size": 110},
        {"s": 4, "fx": "pop", "ch": "👏", "pos": BESIDE, "size": 110, "shake": 12, "hold": 0.8},
    ],
    "ARA01": [
        {"s": 1, "fx": "pop", "ch": "🧠", "pos": HEAD_TOP, "size": 120, "shake": 10},
        {"s": 2, "fx": "pop", "ch": "📚", "pos": BESIDE, "size": 115},
        {"s": 5, "fx": "dim", "at": 0.3, "ramp": 1.1},
    ],
    "SAB01": [
        {"s": 1, "fx": "pop", "ch": "💂", "pos": BESIDE, "size": 120},
        {"s": 2, "fx": "pop", "ch": "☕", "pos": BESIDE, "size": 110, "at": 0.4},
        {"s": 3, "fx": "pop", "ch": "🪪", "pos": LEFT, "size": 105},
        {"s": 3, "fx": "pop", "ch": "✏", "pos": BESIDE, "size": 100, "at": 0.4},
        {"s": 4, "fx": "spotlight", "at": 0.45, "hold": 2.0},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (190, 320), "size": 70, "at": 0.55},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (548, 290), "size": 80, "at": 0.7},
    ],
    "AKT01": [
        {"s": 0, "fx": "spiral", "at": 0.1},
        {"s": 1, "fx": "pop", "ch": "🛑", "pos": BESIDE, "size": 105},
        {"s": 3, "fx": "smoke", "from": HEAD, "at": 0.15, "hold": 0.8},
    ],
    "SAY01": [
        {"s": 0, "fx": "fly", "ch": "🚀", "from": (90, 920), "to": (720, 40), "size": 120, "at": 0.55,
         "dur": 1.4},
        {"s": 2, "fx": "pop", "ch": "✏", "pos": BESIDE, "size": 100, "at": 0.4},
    ],
    "EZB01": [
        {"s": 0, "fx": "droop", "amt": 0.62, "at": 0.25},
        {"s": 0, "fx": "rise", "ch": "💤", "from": (565, 420), "dy": -190, "dx": 40, "size": 70,
         "at": 0.25, "every": 0.55, "life": 1.7},
        {"s": 1, "fx": "pop", "ch": "🗂", "pos": BESIDE, "size": 110},
        {"s": 4, "fx": "frown"},
        {"s": 4, "fx": "pop", "ch": "💢", "pos": (545, 330), "size": 80, "shake": 8},
    ],
    "KAY01": [
        {"s": (0, 2), "fx": "pulse", "ch": "❤", "pos": BESIDE, "size": 105, "bpm": 150},
        {"s": 3, "fx": "ring", "grow": True},
        {"s": 4, "fx": "ring", "grow": False},
        {"s": (5, 6), "fx": "pulse", "ch": "❤", "pos": BESIDE, "size": 100, "bpm": 58, "hold": 0.6},
    ],
    "KOT01": [
        {"s": 0, "fx": "pop", "ch": "⏳", "pos": BESIDE, "size": 110, "at": 0.4},
        {"s": (0, 3), "fx": "cloud", "leave_at": 0.35},
        {"s": 4, "fx": "pop", "ch": "☀", "pos": HEAD_TOP, "size": 140, "hold": 1.0},
    ],
    "MOL01": [
        {"s": (0, 1), "fx": "smoke", "from": EARS, "hold": 0.3},
        {"s": 0, "fx": "pop", "ch": "🚨", "pos": HEAD_TOP, "size": 110, "flash": True, "at": 0.45},
        {"s": 2, "fx": "pop", "ch": "💧", "pos": BESIDE, "size": 100, "at": 0.4},
        {"s": 3, "fx": "rise", "ch": "❄", "from": (360, -40), "dy": 520, "dx": 0, "spread": 330, "size": 50,
         "every": 0.16, "life": 2.0, "hold": 0.5},
    ],
    "HIL01": [
        {"s": 1, "fx": "shake", "dur": 0.7, "amp": 7},
        {"s": 1, "fx": "pop", "ch": "💢", "pos": (545, 330), "size": 80, "shake": 8},
        {"s": 2, "fx": "pop", "ch": "🔬", "pos": BESIDE, "size": 110, "at": 0.15},
        {"s": 3, "fx": "pop", "ch": "🔭", "pos": BESIDE, "size": 120, "at": 0.45, "hold": 0.8},
    ],
    "NET01": [
        {"s": 0, "fx": "pop", "ch": "🛑", "pos": BESIDE, "size": 105},
        {"s": 1, "fx": "flutter", "ch": "🦋", "from": (-60, 250), "to": (790, 320), "size": 90, "at": 0.35,
         "dur": 2.6},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (305, 508), "size": 48, "at": 0.45, "bob": 0},
        {"s": 4, "fx": "pop", "ch": "✨", "pos": (532, 476), "size": 40, "at": 0.55, "bob": 0},
    ],
    "FB01": [
        {"s": 0, "fx": "pop", "ch": "❓", "pos": (170, 300), "size": 70},
        {"s": 0, "fx": "pop", "ch": "❓", "pos": (560, 285), "size": 80, "at": 0.25},
        {"s": 0, "fx": "pop", "ch": "❓", "pos": HEAD_TOP, "size": 65, "at": 0.5},
        {"s": (1, 3), "fx": "menu", "hold": 0.8},
    ],
    "DES01": [],   # destek klibi bilerek sakin: efekt yok
}

STAGE = {"droop": "face", "noblink": "face", "frown": "face",
         "dim": "post", "spotlight": "post", "shake": "post", "timer": "post", "menu": "post", "ring": "post"}


# ---------------------------------------------------------------- çizim yardımcıları
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_io(p):
    return p * p * (3 - 2 * p)


def ease_back(p):
    c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


@lru_cache(maxsize=None)
def emoji(ch: str, size: int, tint: float = 1.0):
    f = ImageFont.truetype(EMOJI_FONT, int(size))
    im = Image.new("RGBA", (int(size * 2), int(size * 2)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((size * 0.3, size * 0.3), ch, font=f, embedded_color=True)
    bb = im.getbbox()
    if not bb:
        raise ValueError(f"emoji çizilemedi: {ch!r}")
    a = np.asarray(im.crop(bb)).astype(np.float32)
    return a[..., [2, 1, 0]] * tint, a[..., 3] / 255


@lru_cache(maxsize=64)
def card(lines: tuple[tuple[str, int], ...]):
    """Koyu, yuvarlak köşeli bilgi kartı (sayaç, menü)."""
    fonts = [ImageFont.truetype(TEXT_FONT, s) for _, s in lines]
    pad, gap = 26, 8
    w = int(max(f.getlength(t) for (t, _), f in zip(lines, fonts))) + 2 * pad
    h = sum(s for _, s in lines) + gap * (len(lines) - 1) + 2 * pad + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=(38, 22, 15, 225), outline=(244, 196, 120, 255), width=3)
    y = pad
    for (t, s), f in zip(lines, fonts):
        d.text((w // 2, y), t, font=f, fill=(244, 236, 220, 255), anchor="mt")
        y += s + gap
    a = np.asarray(im).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3] / 255


def paste(img, spr, cx, cy, alpha=1.0, scale=1.0, angle=0.0, sx=1.0):
    rgb, a = spr
    if alpha <= 0.01 or scale <= 0.02:
        return
    h, w = a.shape
    if scale != 1 or sx != 1:
        w, h = max(1, int(w * scale * sx)), max(1, int(h * scale))
        rgb, a = cv2.resize(rgb, (w, h)), cv2.resize(a, (w, h))
    if angle:
        d = int(math.hypot(w, h)) + 2
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        M[0, 2] += (d - w) / 2
        M[1, 2] += (d - h) / 2
        rgb, a = cv2.warpAffine(rgb, M, (d, d)), cv2.warpAffine(a, M, (d, d))
        w = h = d
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(img.shape[1], x0 + w), min(img.shape[0], y0 + h)
    if xa >= xb or ya >= yb:
        return
    s = (a[ya - y0:yb - y0, xa - x0:xb - x0] * alpha)[..., None]
    img[ya:yb, xa:xb] = rgb[ya - y0:yb - y0, xa - x0:xb - x0] * s + img[ya:yb, xa:xb] * (1 - s)


def envelope(t, t0, t1, fin=0.2, fout=0.25):
    if t < t0 or t > t1 + fout:
        return 0.0
    return clamp((t - t0) / fin) * (clamp((t1 + fout - t) / fout) if t > t1 else 1.0)


# ---------------------------------------------------------------- efektler
def fx_pop(img, t, t0, t1, e):
    v = envelope(t, t0, t1)
    if not v:
        return
    lt = t - t0
    sc = ease_back(clamp(lt / 0.3))
    bob = math.sin(2 * math.pi * 1.1 * lt) * e.get("bob", 6)
    ang = math.sin(2 * math.pi * 9 * lt) * e.get("shake", 0)
    if e.get("flash"):
        v *= 0.45 + 0.55 * (math.sin(2 * math.pi * 3.5 * lt) > 0)
    paste(img, emoji(e["ch"], e.get("size", 110)), e["pos"][0], e["pos"][1] + bob, v, sc, ang)


def fx_pulse(img, t, t0, t1, e):
    v = envelope(t, t0, t1, fin=0.3, fout=0.4)
    if not v:
        return
    ph = ((t - t0) * e["bpm"] / 60) % 1
    beat = math.exp(-((ph - 0.08) / 0.06) ** 2) + 0.6 * math.exp(-((ph - 0.28) / 0.06) ** 2)
    paste(img, emoji(e["ch"], e.get("size", 110)), *e["pos"], v, 1 + 0.2 * beat)


def fx_fly(img, t, t0, t1, e):
    p = (t - t0) / max(t1 - t0, 1e-3)
    if not 0 <= p <= 1:
        return
    m = clamp((p - e.get("start", 0.0)) / (1 - e.get("start", 0.0)))   # start'a kadar yerinde bekler
    q = ease_io(m) if not e.get("spin") else m ** 1.6
    x = e["from"][0] + (e["to"][0] - e["from"][0]) * q
    y = e["from"][1] + (e["to"][1] - e["from"][1]) * q
    paste(img, emoji(e["ch"], e.get("size", 110)), x, y, clamp(p / 0.1), 1.0, -e.get("spin", 0) * m)


def fx_flutter(img, t, t0, t1, e):
    p = (t - t0) / max(t1 - t0, 1e-3)
    if not 0 <= p <= 1:
        return
    lt = t - t0
    x = e["from"][0] + (e["to"][0] - e["from"][0]) * p
    y = e["from"][1] + (e["to"][1] - e["from"][1]) * p + 38 * math.sin(2 * math.pi * 0.9 * lt)
    flap = 0.3 + 0.7 * abs(math.sin(2 * math.pi * 4.5 * lt))
    paste(img, emoji(e["ch"], e.get("size", 90)), x, y, 1.0, 1.0, -70 + 12 * math.sin(lt * 5), sx=flap)


def fx_rise(img, t, t0, t1, e):
    """Belirli aralıklarla doğan, yükselen/düşen ve sönen parçacık emojiler (💤, ❄)."""
    spr_size, life, every = e.get("size", 60), e["life"], e["every"]
    n = int((t1 - t0) / every) + 1
    for i in range(n):
        tb = t0 + i * every
        lt = t - tb
        if not 0 <= lt <= life:
            continue
        r = random.Random(i)
        p = lt / life
        x = e["from"][0] + e.get("dx", 0) * p + r.uniform(-1, 1) * e.get("spread", 0) \
            + 10 * math.sin(lt * 3 + i)
        y = e["from"][1] + e["dy"] * p
        a = clamp(lt / 0.2) * clamp((1 - p) / 0.35)
        sc = (0.55 + 0.6 * p) if e["dy"] < 0 else r.uniform(0.6, 1.1)
        paste(img, emoji(e["ch"], spr_size), x, y, a, sc, 20 * math.sin(lt * 2 + i))


def fx_smoke(img, t, t0, t1, e):
    life, every = 1.6, 0.11
    pts = []
    for k, (ex, ey, vx) in enumerate(e["from"]):
        n = int((t1 - t0) / every) + 1
        for i in range(n):
            lt = t - (t0 + i * every)
            if not 0 <= lt <= life:
                continue
            r = random.Random(k * 10007 + i)
            p = lt / life
            x = ex + vx * lt * 3.0 + 22 * math.sin(lt * 2.6 + r.uniform(0, 6)) + r.uniform(-14, 14)
            y = ey - 115 * lt - 25 * lt * lt
            rad = 16 + 46 * math.sqrt(p) + r.uniform(-5, 5)
            a = 0.9 * clamp(lt / 0.12) * (1 - p) ** 1.2
            pts.append((x, y, rad, a, r.uniform(0.72, 1.0)))
    if not pts:
        return
    x0 = int(max(0, min(p[0] - p[2] for p in pts) - 30))
    x1 = int(min(W, max(p[0] + p[2] for p in pts) + 30))
    y0 = int(max(0, min(p[1] - p[2] for p in pts) - 30))
    y1 = int(min(H, max(p[1] + p[2] for p in pts) + 30))
    if x0 >= x1 or y0 >= y1:
        return
    al = np.zeros((y1 - y0, x1 - x0), np.float32)
    sh = np.zeros_like(al)
    for x, y, rad, a, g in pts:
        tmp = np.zeros_like(al)
        cv2.circle(tmp, (int(x - x0), int(y - y0)), int(rad), a, -1, cv2.LINE_AA)
        al = al + tmp - al * tmp
        sh = np.where(tmp > 0, g, sh)          # yeni puf öndekini örter: ayrık puflar
    al = np.clip(cv2.GaussianBlur(al, (0, 0), 3.5), 0, 0.9)[..., None]
    sh = cv2.GaussianBlur(sh, (0, 0), 3.5)[..., None]
    col = np.array([214, 216, 222], np.float32) * np.clip(sh, 0.7, 1.0)
    roi = img[y0:y1, x0:x1]
    roi[:] = col * al + roi * (1 - al)


@lru_cache(maxsize=None)
def crack_layer():
    (cx, cy), r = LENSES[0]
    lay = np.zeros((H, W), np.float32)
    rng = random.Random(7)
    hit = (cx + 38, cy - 40)

    def jag(p, ang, length):
        pts, (x, y) = [p], p
        steps = int(length / 14)
        for _ in range(steps):
            ang += rng.uniform(-0.45, 0.45)
            x, y = x + 14 * math.cos(ang), y + 14 * math.sin(ang)
            pts.append((x, y))
        return np.array(pts, np.int32)

    lines = [jag(hit, a, rng.uniform(70, 150)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    lines.append(jag((cx - r, cy + 30), -0.35, 2 * r + 20))           # "ikiye bölündü": boydan boya çizgi
    for ln in lines:
        cv2.polylines(lay, [ln], False, 1.0, 2, cv2.LINE_AA)
    cv2.circle(lay, hit, 6, 1.0, -1, cv2.LINE_AA)
    mask = np.zeros_like(lay)
    cv2.circle(mask, (cx, cy), r - 4, 1.0, -1, cv2.LINE_AA)
    return lay * mask, mask


def fx_crack(img, t, t0, t1, e):
    v = envelope(t, t0, t1, fin=0.06, fout=0.5)
    if not v:
        return
    lay, mask = crack_layer()
    flash = clamp(1 - (t - t0) / 0.25) * 0.55
    if flash > 0:
        img[:] = img * (1 - flash * mask[..., None]) + 255 * flash * mask[..., None]
    a = (lay * v * 0.9)[..., None]
    img[:] = np.array([248, 250, 252], np.float32) * a + img * (1 - a)
    sh = (np.roll(lay, (2, 1), (0, 1)) * v * 0.45)[..., None]
    img[:] = img * (1 - sh)


def fx_spiral(img, t, t0, t1, e):
    v = envelope(t, t0, t1, fin=0.35, fout=0.35)
    if not v:
        return
    lt = t - t0
    for (cx, cy), r in LENSES:
        paste(img, emoji("🌀", int(r * 1.55)), cx, cy, 0.78 * v, 1.0, 300 * lt)


def fx_cloud(img, t, t0, t1, e):
    leave = e["_leave"]
    v = envelope(t, t0, t1 + 10, fin=0.4)
    if not v:
        return
    lt = t - t0
    x, y = HEAD_TOP[0], HEAD_TOP[1] + 5 * math.sin(lt * 1.6)
    if t > leave:
        p = clamp((t - leave) / 1.6)
        x += 520 * ease_io(p)
        y -= 90 * p
        v *= 1 - p
    paste(img, emoji("🌧", 230, 0.5), x, y, v * 0.95)


def fx_dim(img, t, t0, t1, e):
    p = clamp((t - t0) / e.get("ramp", 1.2))
    if p <= 0:
        return
    img *= 1 - 0.5 * p * dim_mask()[..., None]


@lru_cache(maxsize=None)
def dim_mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-(((xx - 115) / 210) ** 2 + ((yy - 200) / 170) ** 2))
    return np.clip(0.85 + 0.6 * lamp, 0, 1.25)


@lru_cache(maxsize=None)
def spot_mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 360) / 330) ** 2 + ((yy - 600) / 430) ** 2)
    return np.clip((d - 0.75) / 0.45, 0, 1)


def fx_spotlight(img, t, t0, t1, e):
    v = envelope(t, t0, t1, fin=0.35, fout=0.4)
    if v:
        img *= 1 - 0.55 * v * spot_mask()[..., None]


def fx_timer(img, t, t0, t1, e):
    v = envelope(t, t0, t1)
    if not v:
        return
    lt = max(0.0, t - t0)
    left = 25 * 60 - int(lt)
    spr = card(((f"{left // 60:02d}:{left % 60:02d}", 64),))
    sc = ease_back(clamp(lt / 0.3))
    paste(img, spr, 390, 118, v, sc)
    paste(img, emoji("⏱", 70), 390 - spr[1].shape[1] / 2 * sc - 10, 118, v, sc)


def fx_menu(img, t, t0, t1, e):
    v = envelope(t, t0, t1)
    if v:
        spr = card((("HAYRİ'NİN MENÜSÜ", 26), ("Ders · Plan · Odak · Stres", 40)))
        paste(img, spr, W / 2, 118, v, ease_back(clamp((t - t0) / 0.3)))


def fx_ring(img, t, t0, t1, e):
    v = envelope(t, t0, t1, fin=0.25, fout=0.3)
    if not v:
        return
    p = ease_io(clamp((t - t0) / max(t1 - t0, 1e-3)))
    r = 210 + 140 * (p if e["grow"] else 1 - p)
    lay = np.zeros((H, W), np.float32)
    cv2.ellipse(lay, (360, 600), (int(r), int(r * 1.12)), 0, 0, 360, 1.0, 7, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 2.5)[..., None] * v * 0.85
    img[:] = np.array([250, 235, 190], np.float32) * lay + img * (1 - lay)


FX = {"pop": fx_pop, "pulse": fx_pulse, "fly": fx_fly, "flutter": fx_flutter, "rise": fx_rise,
      "smoke": fx_smoke, "crack": fx_crack, "spiral": fx_spiral, "cloud": fx_cloud, "dim": fx_dim,
      "spotlight": fx_spotlight, "timer": fx_timer, "menu": fx_menu, "ring": fx_ring}


# ---------------------------------------------------------------- zaman çizelgesi
class Timeline:
    def __init__(self, clip_id: str, spans: list[tuple[float, float]], total: float):
        self.items = []
        for e in EFFECTS.get(clip_id, []):
            a, b = e["s"] if isinstance(e["s"], tuple) else (e["s"], e["s"])
            if b >= len(spans):
                raise ValueError(f"{clip_id}: efekt cümle {b} istiyor, repliğin {len(spans)} cümlesi var")
            s0, s1 = spans[a]
            t0 = s0 + e.get("at", 0.0) * (s1 - s0)
            t1 = t0 + e["dur"] if "dur" in e else spans[b][1] + e.get("hold", 0.35)
            if e["fx"] == "dim":
                t1 = total + 1
            e = dict(e)
            if e["fx"] == "cloud":
                ls0, ls1 = spans[b]
                e["_leave"] = ls0 + e["leave_at"] * (ls1 - ls0)
            self.items.append((STAGE.get(e["fx"], "pre"), t0, t1, e))

    def face(self, t: float) -> dict:
        out = {"droop": 0.0, "noblink": False, "frown": 0.0}
        for stage, t0, t1, e in self.items:
            if stage != "face":
                continue
            if e["fx"] == "droop":
                v = envelope(t, t0, t1, fin=0.5, fout=0.08)
                out["droop"] = max(out["droop"], v * e["amt"] * (1 + 0.06 * math.sin(t * 2.2)))
            elif e["fx"] == "noblink" and t0 <= t <= t1:
                out["noblink"] = True
            elif e["fx"] == "frown":
                out["frown"] = max(out["frown"], envelope(t, t0, t1, fin=0.15, fout=0.25))
        return out

    def draw(self, img: np.ndarray, t: float, stage: str) -> np.ndarray:
        for st, t0, t1, e in self.items:
            if st == stage and e["fx"] != "shake":
                FX[e["fx"]](img, t, t0, t1, e)
        if stage == "post":
            for st, t0, t1, e in self.items:
                if e["fx"] == "shake" and t0 <= t <= t1:
                    k = 1 - (t - t0) / (t1 - t0)
                    dx = e["amp"] * k * math.sin(2 * math.pi * 17 * (t - t0))
                    dy = e["amp"] * k * math.cos(2 * math.pi * 13 * (t - t0)) * 0.6
                    M = np.float32([[1, 0, dx], [0, 1, dy]])
                    img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        return img
