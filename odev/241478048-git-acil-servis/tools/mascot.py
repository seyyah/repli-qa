"""Nöbetçi Dr. Reflog maskotu: kodla çizilen özgün, telifsiz karakter.

Her klipte terminalin sağındaki "nöbet masası"nda durur:
  - konuşurken ağzı sesin şiddetine göre açılır, kaşları oynar, göz kırpar
  - pozlar arasında kollar ve bakış yumuşakça geçer (0.35 sn)
  - bekleme döngüsünde sessiz kısımda "iş yapar": stetoskobunu dinler, laptopta
    yazar, sıradaki hastalara ve saatine bakar
Kullanım: make_clips.py içinden `frames(...)` ile kare kare RGBA üretilir.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

CW, CH = 230, 256   # maskot alanı (çıktı pikseli)
S = 3               # süper örnekleme (kenar yumuşatma için)
BLEND_S = 0.35      # poz geçiş süresi

SKIN, SKIN_D = (241, 200, 160), (214, 168, 128)
HAIR = (58, 44, 38)
COAT, COAT_D = (236, 241, 245), (186, 198, 208)
SCRUB = (61, 220, 132)
MIRROR, MIRROR_D = (200, 214, 224), (140, 156, 168)
INK = (30, 30, 36)
DESK, DESK_D = (52, 63, 72), (38, 47, 54)
LAPTOP, LAPTOP_D = (150, 162, 172), (104, 116, 126)
AMBER = (255, 181, 71)
SHOULDER_L, SHOULDER_R = (74, 196), (156, 196)


@dataclass(frozen=True)
class Pose:
    left: tuple[float, float]       # sol el
    right: tuple[float, float]      # sağ el
    look: tuple[float, float] = (0, 0)
    brow: float = 0                 # + kalkık, - çatık
    prop: str = ""


POSES = {
    "talk":      Pose((86, 236), (144, 236)),
    "wave":      Pose((86, 236), (192, 128), brow=0.6),
    "stetho":    Pose((86, 236), (150, 128), look=(4, 2), brow=0.7, prop="stetho"),
    "laptop":    Pose((98, 228), (132, 228), look=(0, 5), brow=-0.2, prop="laptop"),
    "patients":  Pose((86, 236), (172, 158), look=(-5, -2), brow=0.5, prop="patients"),
    "watch":     Pose((104, 176), (144, 236), look=(-3, 5), brow=0.3, prop="watch"),
    "clipboard": Pose((86, 222), (144, 210), look=(0, 3), brow=0.4, prop="clipboard"),
    "stop":      Pose((86, 236), (176, 150), brow=-0.8, prop="palm"),
    "shrug":     Pose((38, 184), (192, 184), look=(0, -2), brow=0.9, prop="palms"),
}


def _lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def _smooth(k: float) -> float:
    k = min(max(k, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def _font(size: int) -> ImageFont.FreeTypeFont:
    for name in ("C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


class Painter:
    def __init__(self):
        self.big = _font(15 * S)
        self.small = _font(11 * S)

    # koordinatlar çıktı pikseli cinsinden yazılır, burada S ile büyütülür
    def _p(self, *v):
        return [x * S for x in v]

    def _arm(self, d, shoulder, hand, side):
        sx, sy = shoulder
        hx, hy = hand
        # iki kemikli IK: üst kol + ön kol sabit boy; dirsek hep aşağı/dışa bakar
        l1, l2 = 46.0, 48.0
        dx, dy = hx - sx, hy - sy
        dist = min(math.hypot(dx, dy), l1 + l2 - 0.5) or 1
        hx, hy = sx + dx / math.hypot(dx, dy) * dist, sy + dy / math.hypot(dx, dy) * dist
        a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        h = math.sqrt(max(0.0, l1 * l1 - a * a))
        ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
        px, py = sx + ux * a, sy + uy * a
        cands = [(px - uy * h, py + ux * h), (px + uy * h, py - ux * h)]
        ex, ey = max(cands, key=lambda e: e[1] + side * (e[0] - sx) * 0.25)
        for col, w in ((COAT_D, 22), (COAT, 17)):
            d.line(self._p(sx, sy, ex, ey, hx, hy), fill=col, width=w * S, joint="curve")
            d.ellipse(self._p(ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2), fill=col)

    def _hand(self, d, x, y, r=9):
        d.ellipse(self._p(x - r, y - r, x + r, y + r), fill=SKIN, outline=SKIN_D, width=2 * S)

    def draw(self, pose: Pose, props: dict[str, float], mouth: float, blink: bool, t: float,
             bob: float, typing: float, queue_slide: float) -> Image.Image:
        im = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        p = self._p
        by = bob + mouth * 1.5
        o = lambda *v: [x * S + (by * S if i % 2 else 0) for i, x in enumerate(v)]  # noqa: E731

        # sıradaki hastalar tabelası (arkada, soldan kayarak gelir)
        a = props.get("patients", 0)
        if a > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            x0 = 2 - (1 - queue_slide) * 60      # yalnızca kafanın solundaki boş şeritte
            ld.rounded_rectangle(p(x0, 8, x0 + 50, 92), radius=8 * S, fill=(24, 34, 41), outline=AMBER, width=2 * S)
            ld.text(p(x0 + 25, 20), "SIRA", font=self.small, fill=AMBER, anchor="mm")
            ld.text(p(x0 + 25, 42), "3", font=self.big, fill=AMBER, anchor="mm")
            for k in range(3):
                cx = x0 + 12 + k * 13
                ld.ellipse(p(cx - 4, 60, cx + 4, 68), fill=(150, 165, 175))
                ld.pieslice(p(cx - 6, 68, cx + 6, 84), 180, 360, fill=(150, 165, 175))
            self._paste(im, lay, a)

        # gövde: önlük + forma + stetoskop
        d.rounded_rectangle(p(30, 178, 200, 300), radius=42 * S, fill=COAT)
        d.polygon(p(88, 178, 115, 228, 142, 178), fill=SCRUB)
        d.line(p(88, 178, 106, 246), fill=COAT_D, width=3 * S)
        d.line(p(142, 178, 124, 246), fill=COAT_D, width=3 * S)
        d.rectangle(p(102, 152, 128, 182), fill=SKIN_D)
        st = props.get("stetho", 0)
        if st < 0.5:
            d.arc(p(70, 162, 160, 238), 20, 160, fill=INK, width=4 * S)
            d.ellipse(p(140, 216, 158, 234), fill=MIRROR_D, outline=INK, width=2 * S)
        # yaka kartı
        d.rounded_rectangle(p(150, 236, 196, 252), radius=4 * S, fill=SCRUB)

        # kafa
        d.ellipse(o(55, 40, 175, 166), fill=SKIN)
        d.ellipse(o(48, 92, 66, 120), fill=SKIN_D)
        d.ellipse(o(164, 92, 182, 120), fill=SKIN_D)
        d.chord(o(54, 30, 176, 120), 180, 360, fill=HAIR)
        d.pieslice(o(54, 48, 110, 104), 180, 270, fill=HAIR)
        d.line(o(56, 72, 174, 72), fill=INK, width=5 * S)
        d.ellipse(o(96, 46, 134, 84), fill=MIRROR, outline=MIRROR_D, width=3 * S)
        d.ellipse(o(108, 58, 122, 72), fill=(250, 252, 255))

        lx, ly = pose.look
        for cx in (92, 138):
            if blink:
                d.line(o(cx - 9, 108, cx + 9, 108), fill=INK, width=3 * S)
            else:
                d.ellipse(o(cx - 9, 98, cx + 9, 118), fill=(255, 255, 255))
                d.ellipse(o(cx - 4 + lx, 103 + ly, cx + 5 + lx, 113 + ly), fill=INK)
                d.ellipse(o(cx - 1 + lx, 104 + ly, cx + 2 + lx, 107 + ly), fill=(255, 255, 255))
            lift = pose.brow * 4 + mouth * 3
            tilt = -pose.brow * 2 if cx < 115 else pose.brow * 2
            d.line(o(cx - 11, 92 - lift - tilt, cx + 11, 92 - lift + tilt), fill=HAIR, width=3 * S)
        d.ellipse(o(72, 121, 88, 133), fill=(240, 160, 150))
        d.ellipse(o(142, 121, 158, 133), fill=(240, 160, 150))
        if mouth < 0.1:
            d.arc(o(102, 124, 128, 143), 15, 165, fill=INK, width=3 * S)
        else:
            oh = 4 + mouth * 15
            w = 9 + mouth * 3
            d.ellipse(o(115 - w, 137 - oh / 2, 115 + w, 137 + oh / 2), fill=(110, 30, 40))
            d.chord(o(115 - 7, 137 - oh / 2, 115 + 7, 137 - oh / 2 + 6), 0, 180, fill=(255, 255, 255))

        # masa
        d.rectangle(p(0, 238, CW, CH), fill=DESK)
        d.line(p(0, 238, CW, 238), fill=(78, 92, 102), width=2 * S)

        # kollar + eller
        lh, rh = pose.left, pose.right
        if props.get("laptop", 0) > 0.5:      # klavyede parmak tıkırtısı
            lh = (lh[0], lh[1] - 3 * max(0.0, math.sin(typing)))
            rh = (rh[0], rh[1] - 3 * max(0.0, math.sin(typing + 2.1)))
        self._arm(d, SHOULDER_L, lh, -1)
        self._arm(d, SHOULDER_R, rh, 1)

        # el aksesuarları
        if st > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.line(p(100, 176, 112, 205, rh[0] - 6, rh[1] + 14), fill=INK, width=4 * S, joint="curve")
            ld.ellipse(p(rh[0] - 12, rh[1] - 16, rh[0] + 10, rh[1] + 6), fill=MIRROR, outline=INK, width=3 * S)
            self._paste(im, lay, st)
        w_ = props.get("watch", 0)
        if w_ > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            x, y = lh
            ld.rectangle(p(x - 12, y + 8, x + 12, y + 14), fill=INK)
            ld.ellipse(p(x - 9, y + 2, x + 9, y + 20), fill=(250, 250, 250), outline=INK, width=2 * S)
            ang = t * 4
            ld.line(p(x, y + 11, x + 6 * math.cos(ang), y + 11 + 6 * math.sin(ang)), fill=(220, 60, 60), width=2 * S)
            self._paste(im, lay, w_)
        cb = props.get("clipboard", 0)
        if cb > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle(p(62, 186, 120, 248), radius=4 * S, fill=(196, 150, 96), outline=(140, 100, 60), width=2 * S)
            ld.rectangle(p(68, 194, 114, 244), fill=(250, 250, 246))
            ld.rounded_rectangle(p(80, 182, 102, 192), radius=3 * S, fill=(120, 130, 140))
            for k in range(3):
                ld.line(p(74, 206 + k * 10, 100 - k * 6, 206 + k * 10), fill=(150, 160, 170), width=2 * S)
            ld.text(p(104, 230), "?", font=self.big, fill=(230, 80, 90), anchor="mm")
            ld.line(p(rh[0] - 4, rh[1] - 4, rh[0] - 18, rh[1] + 18), fill=(40, 90, 200), width=4 * S)
            self._paste(im, lay, cb)

        # laptop (ellerin arkasında, gövdenin önünde)
        lp = props.get("laptop", 0)
        if lp > 0.02:
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle(p(64, 176, 166, 238), radius=6 * S, fill=LAPTOP, outline=LAPTOP_D, width=2 * S)
            # kapakta dal (branch) simgesi
            ld.line(p(104, 194, 104, 222), fill=(240, 244, 246), width=4 * S)
            ld.line(p(104, 214, 126, 200), fill=(240, 244, 246), width=4 * S)
            for cx, cy in ((104, 194), (104, 222), (126, 198)):
                ld.ellipse(p(cx - 5, cy - 5, cx + 5, cy + 5), fill=SCRUB)
            ld.rectangle(p(54, 236, 176, 244), fill=LAPTOP_D)
            self._paste(im, lay, lp)
        if lp <= 0.5:  # laptopta yazarken eller kapağın arkasında kalır
            self._hand(d, *lh)
            self._hand(d, *rh)
        if props.get("palm", 0) > 0.02 or props.get("palms", 0) > 0.02:
            pa = max(props.get("palm", 0), props.get("palms", 0))
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            hands = [rh] if props.get("palm", 0) >= props.get("palms", 0) else [lh, rh]
            for hx, hy in hands:
                ld.rounded_rectangle(p(hx - 12, hy - 18, hx + 12, hy + 10), radius=8 * S, fill=SKIN, outline=SKIN_D, width=2 * S)
                for k in range(4):
                    fx = hx - 9 + k * 6
                    ld.rounded_rectangle(p(fx - 2.5, hy - 28 + abs(k - 1.5) * 3, fx + 2.5, hy - 14), radius=2 * S, fill=SKIN)
            self._paste(im, lay, pa)
        if props.get("patients", 0) > 0.5:     # "bir dakika" işaret parmağı
            x, y = rh
            d.rounded_rectangle(p(x - 3, y - 24, x + 3, y - 6), radius=3 * S, fill=SKIN, outline=SKIN_D, width=1 * S)
        return im.resize((CW, CH), Image.LANCZOS)

    @staticmethod
    def _paste(base: Image.Image, layer: Image.Image, alpha: float) -> None:
        if alpha < 0.999:
            a = layer.getchannel("A").point(lambda v: int(v * alpha))
            layer.putalpha(a)
        base.alpha_composite(layer)


def speech_levels(pcm: bytes, sample_rate: int, n_frames: int, fps: int) -> list[float]:
    """16-bit mono PCM -> kare başına 0..1 ses şiddeti (yumuşatılmış)."""
    import array
    a = array.array("h", pcm)
    hop = sample_rate // fps
    raw = []
    for i in range(n_frames):
        seg = a[i * hop:(i + 1) * hop]
        raw.append(math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768 if len(seg) else 0.0)
    nz = sorted(v for v in raw if v > 0.002)
    ref = nz[int(len(nz) * 0.95)] if nz else 1.0
    out, sm = [], 0.0
    for v in raw:
        sm = sm * 0.35 + min(1.0, v / ref) * 0.65
        out.append(sm if sm > 0.08 else 0.0)
    return out


def frames(timeline: list[tuple[float, str]], levels: list[float], fps: int, loop: bool = False):
    """timeline: [(başlangıç_sn, poz_adı), ...] sıralı. Her kare için RGBA görüntü üretir."""
    n = len(levels)
    total = n / fps
    painter = Painter()
    cycles = max(1, round(total / 2.9))
    for i in range(n):
        t = i / fps
        idx = max(k for k, (t0, _) in enumerate(timeline) if t0 <= t + 1e-9)
        t0, name = timeline[idx]
        prev = timeline[idx - 1][1] if idx > 0 else (timeline[-1][1] if loop else name)
        k = _smooth((t - t0) / BLEND_S)
        a, b = POSES[prev], POSES[name]
        pose = Pose(_lerp(a.left, b.left, k), _lerp(a.right, b.right, k), _lerp(a.look, b.look, k),
                    a.brow + (b.brow - a.brow) * k)
        props: dict[str, float] = {}
        if a.prop:
            props[a.prop] = props.get(a.prop, 0) + (1 - k)
        if b.prop:
            props[b.prop] = props.get(b.prop, 0) + k
        if name == "wave":   # el sallama
            rx, ry = pose.right
            pose = Pose(pose.left, (rx + 10 * math.sin(t * 9) * k, ry), pose.look, pose.brow)
        talk_gesture = levels[i] * 10 if name == "talk" else 0
        if talk_gesture:
            rx, ry = pose.right
            pose = Pose(pose.left, (rx, ry - talk_gesture), pose.look, pose.brow)
        bob = math.sin(2 * math.pi * cycles * t / total) * 2
        blink = (t % 3.4) < 0.12 and not (loop and t > total - 0.2)
        yield painter.draw(pose, props, levels[i], blink, t, bob, t * 14, _smooth((t - t0) / 0.6))
