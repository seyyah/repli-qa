#!/usr/bin/env python3
"""Klip üreticisi: catalog.json'daki her klip için 1280x720 animasyonlu MP4 üretir.

Her klip; kategoriye özel animasyonlu bir çizim, başlık ve transkriptin cümle cümle
beliren adımlarından oluşur. Videolar sessizdir: arayüz klip oynarken transkripti
tarayıcının Türkçe sesiyle (Web Speech API) okur.

Gereksinim (yalnızca klipleri yeniden üretmek için): pip install playwright, ffmpeg
  python3 klipler/uret_klipler.py              # hepsi
  python3 klipler/uret_klipler.py SIGORTA_01   # tek klip
"""

import html
import json
import re
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE.parent / "src" / "catalog.json").read_text(encoding="utf-8"))
FPS, W, H = 20, 1280, 720
WORDS_PER_SEC = 2.3  # tarayıcı TTS'inin Türkçe hızına yakın

THEMES = {  # arka plan, vurgu, etiket
    "acil": ("#2a0f0e", "#ff5a4f", "ACİL DURUM"),
    "elektrik": ("#1f1b12", "#f2b632", "ELEKTRİK"),
    "isitma": ("#22140f", "#f07b3f", "ISITMA"),
    "tesisat": ("#0f1a22", "#4fb3e8", "TESİSAT"),
    "ev-bakimi": ("#141c14", "#6cc27a", "EV BAKIMI"),
    "idari": ("#18152a", "#9d8cf0", "RESMİ İŞLER"),
    "fallback": ("#1d1a17", "#c9b8a3", "BİLMİYORUM"),
}

ART = {
    "elektrik": """
<svg viewBox="0 0 200 240"><rect x="20" y="10" width="160" height="220" rx="12" fill="#2d2820" stroke="var(--acc)" stroke-width="4"/>
<g fill="#4a4234">""" + "".join(
        f'<rect x="{38 + i * 34}" y="60" width="24" height="120" rx="5"/>' for i in range(4)) + """</g>
<g fill="var(--acc)"><rect x="38" y="70" width="24" height="36" rx="4"/><rect x="72" y="70" width="24" height="36" rx="4"/>
<rect class="flip" x="106" y="70" width="24" height="36" rx="4"/><rect x="140" y="70" width="24" height="36" rx="4"/></g>
<text x="100" y="215" fill="var(--acc)" font-size="16" text-anchor="middle" font-weight="700">SİGORTA KUTUSU</text></svg>""",
    "isitma": """
<svg viewBox="0 0 200 200"><circle cx="100" cy="110" r="80" fill="#2e1d15" stroke="var(--acc)" stroke-width="6"/>
<path d="M40 110 A60 60 0 0 1 160 110" fill="none" stroke="#5a3a2a" stroke-width="14"/>
<path d="M100 50 A60 60 0 0 1 160 110" fill="none" stroke="var(--acc)" stroke-width="14"/>
<g class="needle"><line x1="100" y1="110" x2="100" y2="58" stroke="#fff" stroke-width="6" stroke-linecap="round"/></g>
<circle cx="100" cy="110" r="10" fill="#fff"/><text x="100" y="160" fill="#fff" font-size="22" text-anchor="middle" font-weight="700">1,5 bar</text></svg>""",
    "tesisat": """
<svg viewBox="0 0 200 220"><path d="M30 60 h90 a30 30 0 0 1 30 30 v20 h-30 v-15 a10 10 0 0 0 -10 -10 h-80z" fill="var(--acc)"/>
<rect x="60" y="35" width="24" height="25" rx="4" fill="var(--acc)"/><rect x="48" y="28" width="48" height="10" rx="5" fill="#cfe9f7"/>
<path class="drop" d="M135 125 c-10 14 -14 22 -14 28 a14 14 0 0 0 28 0 c0 -6 -4 -14 -14 -28z" fill="#cfe9f7"/>
<path d="M40 200 h130" stroke="#2c4352" stroke-width="8" stroke-linecap="round"/></svg>""",
    "ev-bakimi": """
<svg viewBox="0 0 200 200"><path d="M30 95 L100 35 L170 95" fill="none" stroke="var(--acc)" stroke-width="10" stroke-linejoin="round"/>
<rect x="48" y="90" width="104" height="90" fill="#22301f" stroke="var(--acc)" stroke-width="6"/>
<rect x="86" y="128" width="28" height="52" fill="var(--acc)"/>
<g class="swing"><circle cx="150" cy="40" r="14" fill="none" stroke="#fff" stroke-width="6"/><path d="M150 54 v40 m0 -12 h10 m-10 12 h10" stroke="#fff" stroke-width="6"/></g></svg>""",
    "idari": """
<svg viewBox="0 0 200 220"><rect x="40" y="20" width="120" height="170" rx="8" fill="#f3efff"/>
<g stroke="#b9b0dd" stroke-width="7" stroke-linecap="round"><path d="M62 55 h76"/><path d="M62 80 h76"/><path d="M62 105 h56"/><path d="M62 130 h70"/></g>
<g class="stamp"><circle cx="128" cy="160" r="30" fill="none" stroke="var(--acc)" stroke-width="6"/>
<path d="M114 160 l10 10 l20 -22" fill="none" stroke="var(--acc)" stroke-width="7" stroke-linecap="round"/></g></svg>""",
    "acil": """
<svg viewBox="0 0 200 200"><g class="pulse"><path d="M100 18 L188 172 H12 Z" fill="var(--acc)" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>
<rect x="91" y="70" width="18" height="56" rx="6" fill="#fff"/><circle cx="100" cy="148" r="10" fill="#fff"/></g></svg>""",
    "fallback": """
<svg viewBox="0 0 200 200"><g class="bob"><circle cx="100" cy="100" r="78" fill="none" stroke="var(--acc)" stroke-width="8"/>
<text x="100" y="135" fill="var(--acc)" font-size="110" font-weight="800" text-anchor="middle">?</text></g></svg>""",
}

BASE_CSS = """
*{box-sizing:border-box;margin:0}
body{width:1280px;height:720px;overflow:hidden;font-family:Inter,DejaVu Sans,sans-serif;color:#f6efe6;background:var(--bg)}
.brand{position:absolute;left:48px;top:36px;font-weight:800;letter-spacing:.12em;font-size:18px;opacity:.75}
.brand b{color:var(--acc)}
.art{position:absolute;left:60px;top:150px;width:380px;height:420px;display:flex;align-items:center;justify-content:center;
     animation:pop .6s ease-out both}
.art svg{width:330px;height:330px}
.right{position:absolute;left:500px;top:80px;width:720px}
.tag{display:inline-block;background:var(--acc);color:#111;font-weight:800;font-size:16px;letter-spacing:.1em;padding:6px 14px;border-radius:99px;
     animation:fadeup .5s .1s both}
h1{font-size:44px;line-height:1.15;margin:18px 0 26px;animation:fadeup .6s .25s both}
.step{display:flex;gap:16px;align-items:flex-start;font-size:25px;line-height:1.35;padding:12px 16px;border-radius:14px;margin-bottom:8px;
      opacity:.0;animation-name:fadeup,hl;animation-fill-mode:both,none;animation-timing-function:ease-out,linear}
.step .n{flex:none;width:38px;height:38px;border-radius:50%;background:var(--acc);color:#111;font-weight:800;font-size:20px;
         display:flex;align-items:center;justify-content:center;margin-top:1px}
.bar{position:absolute;left:0;bottom:0;height:8px;background:var(--acc);width:0;animation:grow linear both}
.flip{animation:flip 2s ease-in-out infinite}
.needle{transform-origin:100px 110px;animation:needle 2.4s ease-out both}
.drop{animation:drop 1.2s ease-in infinite}
.swing{transform-origin:150px 26px;animation:swing 2s ease-in-out infinite}
.stamp{transform-origin:128px 160px;animation:stamp .5s 1s ease-out both}
.pulse{transform-origin:100px 110px;animation:pulse 1s ease-in-out infinite}
.bob{animation:bob 2s ease-in-out infinite}
@keyframes pop{from{opacity:0;transform:scale(.85)}to{opacity:1;transform:none}}
@keyframes fadeup{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes hl{0%,100%{background:rgba(255,255,255,.10)}}
@keyframes grow{to{width:100%}}
@keyframes flip{0%,40%{transform:translateY(0)}50%,90%{transform:translateY(72px)}100%{transform:translateY(0)}}
@keyframes needle{from{transform:rotate(-80deg)}to{transform:rotate(0)}}
@keyframes drop{from{transform:translateY(0);opacity:1}to{transform:translateY(60px);opacity:0}}
@keyframes swing{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(12deg)}}
@keyframes stamp{from{opacity:0;transform:scale(1.8)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.07)}}
@keyframes bob{0%,100%{transform:translateY(-8px)}50%{transform:translateY(8px)}}
.call{position:absolute;left:60px;bottom:56px;display:flex;gap:14px}
.call span{background:#fff;color:#b3261e;font-weight:800;font-size:28px;padding:10px 20px;border-radius:12px}
"""


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def clip_page(clip: dict) -> tuple[str, float]:
    bg, acc, tag = THEMES[clip["category"]]
    t, steps = 1.2, []
    for i, s in enumerate(sentences(clip["transcript"]), 1):
        dur = max(2.4, len(s.split()) / WORDS_PER_SEC)
        steps.append(f'<div class="step" style="animation-delay:{t:.2f}s,{t:.2f}s;animation-duration:.5s,{dur:.2f}s">'
                     f'<span class="n">{i}</span><span>{html.escape(s)}</span></div>')
        t += dur
    total = t + 1.5
    call = ""
    if clip["category"] == "acil":
        call = '<div class="call"><span>187 Doğalgaz</span><span>112 Acil</span></div>'
    body = f"""<div class="brand">İLK EVİM · <b>EV ACİL SERVİSİ</b></div>
<div class="art">{ART[clip['category']]}</div>{call}
<div class="right"><span class="tag">{tag}</span><h1>{html.escape(clip['title'])}</h1>{''.join(steps)}</div>
<div class="bar" style="animation-duration:{total:.2f}s"></div>"""
    return _doc(bg, acc, body), total


def loop_page() -> tuple[str, float]:
    bg, acc = "#1d1a17", "#c2622d"
    body = """<div class="brand">İLK EVİM · <b>EV ACİL SERVİSİ</b></div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px">
<svg viewBox="0 0 200 200" width="260" height="260"><path d="M30 95 L100 35 L170 95" fill="none" stroke="var(--acc)" stroke-width="10" stroke-linejoin="round"/>
<rect x="48" y="90" width="104" height="90" fill="#2a231d" stroke="var(--acc)" stroke-width="6"/>
<g class="look"><circle cx="100" cy="128" r="22" fill="none" stroke="#fff" stroke-width="7"/><path d="M116 144 l18 18" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g></svg>
<div style="font-size:40px;font-weight:700">Düşünüyorum<span class="d1">.</span><span class="d2">.</span><span class="d3">.</span></div>
<div style="font-size:22px;opacity:.7">Sigorta mı, kombi mi, musluk mu?</div></div>
<style>.look{animation:look 3s ease-in-out infinite}
@keyframes look{0%,100%{transform:translateX(-26px)}50%{transform:translateX(26px)}}
.d1,.d2,.d3{animation:blink 1.5s infinite both}.d2{animation-delay:.25s}.d3{animation-delay:.5s}
@keyframes blink{0%,60%,100%{opacity:.15}30%{opacity:1}}</style>"""
    return _doc(bg, acc, body), 6.0  # 6 sn: tüm animasyon periyotları (1.5, 3) buna tam bölünür -> dikişsiz döngü


def _doc(bg: str, acc: str, body: str) -> str:
    return f"<!doctype html><html><head><meta charset='utf-8'><style>:root{{--bg:{bg};--acc:{acc}}}{BASE_CSS}</style></head><body>{body}</body></html>"


def render(page, doc: str, seconds: float, out: Path):
    page.set_content(doc)
    page.wait_for_timeout(150)  # font yüklensin
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE)
    for f in range(int(seconds * FPS)):
        ms = f * 1000 / FPS
        page.evaluate("ms => document.getAnimations().forEach(a => { a.pause(); a.currentTime = ms; })", ms)
        ff.stdin.write(page.screenshot(type="jpeg", quality=88))
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg hata: {out}")


def main():
    only = set(sys.argv[1:])
    jobs = [(CATALOG["wait_loop"]["id"], loop_page())] + [(c["id"], clip_page(c)) for c in CATALOG["clips"]]
    with sync_playwright() as p:
        import os
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        page = browser.new_page(viewport={"width": W, "height": H})
        for cid, (doc, secs) in jobs:
            if only and cid not in only:
                continue
            out = HERE / f"{cid}.mp4"
            render(page, doc, secs, out)
            print(f"{cid}: {secs:.1f} sn, {out.stat().st_size // 1024} KB")
        browser.close()


if __name__ == "__main__":
    main()
