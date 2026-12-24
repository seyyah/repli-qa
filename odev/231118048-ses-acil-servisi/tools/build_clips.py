#!/usr/bin/env python3
"""Klip setini sıfırdan üretir. Yalnızca klipleri yeniden üretmek için gerekir (Windows + Pillow + imageio-ffmpeg).

Her klip: sorun -> bozuk ses -> neden -> düzeltilmiş ses -> çözüm.
Bozuk sesler gerçek sinyal işlemeyle üretilir (kırpma, 50 Hz, yankı, faz iptali...).
"""
import json
import math
import random
import struct
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "klipler"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR, W, H, FPS = 44100, 640, 360, 15
BG, FG, MUTED = "#14181d", "#f2efe6", "#8d99a6"
RED, GREEN, AMBER = "#ff5a4f", "#4fd08a", "#ffc24a"
DEMO_SEC = 3.4

# clip_id -> (bozuk filtre, düzeltilmiş filtre). [v] konuşma, [m] müzik; çıktı [o].
DEMOS = {
    "CLIP_01": ("[v]volume=22dB,asoftclip=type=hard,volume=-9dB[o]", "[v]anull[o]"),
    "COMP_01": ("[v]volume='if(lt(mod(t,1.7),0.85),0.07,1.2)':eval=frame[o]",
                "[v]volume='if(lt(mod(t,1.7),0.85),0.07,1.2)':eval=frame,acompressor=threshold=0.02:ratio=9:attack=3:release=60:makeup=6[o]"),
    "NOISE_01": ("anoisesrc=r=44100:a=0.09:c=white:d=3.4[n];[v]volume=0.6[q];[q][n]amix=inputs=2:normalize=0[o]", "[v]anull[o]"),
    "HUM_01": ("aevalsrc='0.22*sin(314.16*t)+0.16*sin(628.3*t)+0.12*sin(942.5*t)+0.07*sin(1570.8*t)':s=44100:d=3.4[n];[v]volume=0.7[q];[q][n]amix=inputs=2:normalize=0[o]", "[v]anull[o]"),
    "POP_01": ("aevalsrc='0.95*sin(502*t)*exp(-22*mod(t,0.8))':s=44100:d=3.4[n];[v]volume=0.7[q];[q][n]amix=inputs=2:normalize=0[o]", "[v]highpass=f=80[o]"),
    "SIB_01": ("[v]treble=g=20:f=5500,volume=-3dB[o]", "[v]anull[o]"),
    "ROOM_01": ("[v]aecho=0.8:0.7:37|61|97|143|211|290:0.6|0.55|0.5|0.42|0.35|0.28[o]", "[v]anull[o]"),
    "MUD_01": ("[m]equalizer=f=300:t=h:w=250:g=12,lowpass=f=900[o]", "[m]equalizer=f=300:t=h:w=250:g=-3[o]"),
    "MASK_01": ("[v]volume=0.28[q];[m]volume=1.1[k];[q][k]amix=inputs=2:normalize=0[o]",
                "[m]equalizer=f=2800:t=h:w=2000:g=-9,volume=0.4[k];[v][k]amix=inputs=2:normalize=0[o]"),
    # Ters fazlı kopyayla mono toplama: ilk yarı tek kanal, ikinci yarı L + R.
    "PHASE_01": ("[m]asplit[a][b];[b]volume='if(lt(t,1.7),0,-0.95)':eval=frame[c];[a][c]amix=inputs=2:normalize=0[o]", "[m]anull[o]"),
    "LATENCY_01": ("[v]asplit[a][b];[b]adelay=280,volume=0.9[c];[a][c]amix=inputs=2:normalize=0[o]", "[v]anull[o]"),
    "CRACKLE_01": ("[m]volume='if(lt(mod(t*1.0,0.31),0.045),0,1)':eval=frame:precision=double[o]", "[m]anull[o]"),
    "SRATE_01": ("[v]asetrate=48000,aresample=44100[o]", "[v]anull[o]"),
    "FEEDBACK_01": ("aevalsrc='min(0.55,0.004*exp(1.9*t))*sin(2*PI*2600*t)':s=44100:d=3.4[n];[v]volume=0.7[q];[q][n]amix=inputs=2:normalize=0[o]", "[v]anull[o]"),
}


def speech(text):
    """Türkçe ses İngilizce terimi yanlış okuyor: ekranda doğru yazım, seste okunuş kullanılır."""
    return text.replace("de-esser", "di eser")


def ff(*args):
    p = subprocess.run([FFMPEG, "-y", "-v", "error", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(p.stderr[-1500:])


def seconds(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("bahnschrift.ttf" if bold else "segoeui.ttf"), size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def synth_music(path, dur):
    """Dört akorluk kısa döngü: testere dişi akor, bas ve vuruş."""
    chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7), (164.8, 207.7, 246.9)]
    rnd, data = random.Random(7), bytearray()
    for i in range(int(dur * SR)):
        t = i / SR
        ch, b = chords[int(t / (dur / 4)) % 4], t % 0.425
        s = sum(2 * ((f * t) % 1) - 1 for f in ch) * 0.07 * math.exp(-1.5 * (t % 0.85))
        s += 0.22 * math.sin(2 * math.pi * ch[0] / 2 * t)
        s += 0.5 * math.sin(2 * math.pi * 55 * b) * math.exp(-14 * b)
        s += 0.08 * rnd.uniform(-1, 1) * math.exp(-60 * ((t + 0.2125) % 0.425))
        data += struct.pack("<h", int(max(-1, min(1, s)) * 26000))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(bytes(data))


def slide(path, clip_id, title, tag, color, text="", spectro=None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, H], fill=color)
    d.text((34, 22), title, font=font(30, True), fill=FG)
    d.text((34, 64), tag, font=font(19, True), fill=color)
    if spectro:
        im.paste(Image.open(spectro).convert("RGB").resize((W - 68, 150)), (34, 98))
    else:
        for n, line in enumerate(wrap(d, text, font(25), W - 80)):
            d.text((34, 108 + n * 36), line, font=font(25), fill=FG)
    im.save(path)


def build(clip_id, info, tmp):
    title, segs = info["title"], []
    fb = info["category"] == "fallback"

    def talk(key, tag, color):
        png = tmp / f"{clip_id}_{key}.png"
        slide(png, clip_id, title, tag, color, info[key])
        segs.append((png, tmp / f"{clip_id}_{key}.wav"))

    def demo(idx, tag, color):
        wav, spec, png = (tmp / f"{clip_id}_d{idx}{s}" for s in (".wav", "_s.png", ".png"))
        ff("-i", tmp / "voice.wav", "-i", tmp / "music.wav", "-filter_complex",
           DEMOS[clip_id][idx].replace("[v]", "[0:a]").replace("[m]", "[1:a]") + ";[o]alimiter=limit=0.6:level=0,apad[z]",
           "-map", "[z]", "-t", DEMO_SEC, "-ar", SR, "-ac", 1, wav)
        ff("-i", wav, "-lavfi", "showspectrumpic=s=572x150:legend=0:scale=log:stop=10000:color=" + ("fire" if idx == 0 else "viridis"), spec)
        slide(png, clip_id, title, tag, color, spectro=spec)
        segs.append((png, wav))

    if fb:
        talk("sorun", "SES ACİL SERVİSİ", AMBER)
        talk("cozum", "NE YAPABİLİRSİNİZ?", GREEN)
    else:
        talk("sorun", "ŞİKÂYET", AMBER)
        demo(0, "DİNLEYİN: SORUNLU", RED)
        talk("neden", "NEDEN OLUYOR?", AMBER)
        demo(1, "DİNLEYİN: DÜZELTİLMİŞ", GREEN)
        talk("cozum", "ÇÖZÜM", GREEN)

    inputs, graph, total = [], "", 0
    for n, (png, wav) in enumerate(segs):
        dur = seconds(wav) + 0.25
        total += dur
        inputs += ["-loop", 1, "-framerate", FPS, "-t", f"{dur:.3f}", "-i", png, "-i", wav]
        graph += f"[{2*n+1}:a]aresample={SR},aformat=channel_layouts=mono,apad,atrim=0:{dur:.3f}[a{n}];"
    pairs = "".join(f"[{2*n}:v][a{n}]" for n in range(len(segs)))
    graph += (f"{pairs}concat=n={len(segs)}:v=1:a=1[v][a];[a]asplit[a1][a2];"
              f"[a2]showwaves=s={W-68}x76:mode=cline:rate={FPS}:colors=0x8d99a6[wv];"
              f"[v][wv]overlay=34:268:shortest=1,format=yuv420p[out]")
    dest = OUT / f"{clip_id}.mp4"
    ff(*inputs, "-filter_complex", graph, "-map", "[out]", "-map", "[a1]", "-c:v", "libx264", "-preset", "slow", "-crf", 27,
       "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", dest)
    ff("-ss", 0.5, "-i", dest, "-frames:v", 1, "-q:v", 4, OUT / f"{clip_id}.jpg")
    return clip_id, round(total, 1), dest.stat().st_size


def build_loop(tmp):
    """8 saniyelik kusursuz döngü: bütün hareketler 8 saniyenin tam böleni."""
    dur, frames = 8, tmp / "loop"
    frames.mkdir()
    synth_music(tmp / "loopm.wav", 3.4)
    for f in range(dur * FPS):
        t = f / FPS
        beat = math.exp(-5 * (t % 0.5))
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        for i in range(24):
            lvl = 0.25 + 0.3 * beat + 0.25 * (0.5 + 0.5 * math.sin(2 * math.pi * (t * (1 + i % 3) / 2 + i * 0.37)))
            for k in range(int(lvl * 12)):
                x, y = 18 + i * 25.5, H - 16 - k * 13
                d.rectangle([x, y, x + 18, y + 8], fill=RED if k > 8 else AMBER if k > 6 else "#2f7a55")
        cx, cy = W / 2 + 10 * math.sin(math.pi * t / 2), 128 - 9 * beat
        d.rounded_rectangle([cx - 13, cy + 40, cx + 13, 236], 8, fill="#3b444e")
        d.ellipse([cx - 58, cy - 66, cx + 58, cy + 54], fill="#b9c2cb")
        for g in range(-2, 3):
            d.arc([cx - 58 + abs(g) * 5, cy - 6 + g * 20 - 12, cx + 58 - abs(g) * 5, cy - 6 + g * 20 + 12], 0, 180, fill="#8a949e", width=2)
        d.rounded_rectangle([cx - 62, cy + 14, cx + 62, cy + 30], 6, fill="#59636d")
        look, blink = 7 * math.sin(math.pi * t / 2), t % 4 > 3.8
        for ex in (-22, 22):
            if blink:
                d.line([cx + ex - 13, cy - 20, cx + ex + 13, cy - 20], fill=BG, width=4)
            else:
                d.ellipse([cx + ex - 14, cy - 34, cx + ex + 14, cy - 6], fill="white")
                d.ellipse([cx + ex + look - 6, cy - 26, cx + ex + look + 6, cy - 14], fill=BG)
        d.text((W / 2, 22), "Sizi dinliyorum…", font=font(22, True), fill=FG, anchor="mm")
        im.save(frames / f"{f:03}.png")
    # 0,5 sn vuruş; konuşma ilk 4 saniyede
    ff("-framerate", FPS, "-i", frames / "%03d.png", "-i", tmp / "looptalk.wav", "-filter_complex",
       f"aevalsrc='0.35*sin(345*mod(t,0.5))*exp(-16*mod(t,0.5))+0.10*sin(2*PI*110*t)*exp(-3*mod(t,1))+0.05*sin(2*PI*(220+55*floor(mod(t,4)))*t)*exp(-5*mod(t+0.25,0.5))':s={SR}:d={dur}[b];"
       f"[1:a]aresample={SR},aformat=channel_layouts=mono,adelay=500,volume=0.55[s];[b][s]amix=inputs=2:normalize=0:duration=first[a]",
       "-map", "0:v", "-map", "[a]", "-t", dur, "-c:v", "libx264", "-preset", "slow", "-crf", 27, "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", OUT / "BEKLEME.mp4")
    ff("-i", OUT / "BEKLEME.mp4", "-frames:v", 1, "-q:v", 4, OUT / "BEKLEME.jpg")


def main():
    texts = json.loads((ROOT / "tools/klip_metinleri.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        jobs = [{"out": str(tmp / f"{c}_{k}.wav"), "text": speech(i[k])} for c, i in texts.items() for k in ("sorun", "neden", "cozum") if i[k]]
        jobs += [{"out": str(tmp / "voice0.wav"), "text": "Bir iki, bir iki. Ses deneme, sesim nasıl geliyor?"},
                 {"out": str(tmp / "looptalk.wav"), "text": "Bir iki. Bir iki. Ses deneme."}]
        (tmp / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "tools/tts.ps1"), "-Jobs", str(tmp / "jobs.json")], check=True)
        ff("-i", tmp / "voice0.wav", "-af", "silenceremove=start_periods=1:start_threshold=-45dB,volume=-2dB", "-t", DEMO_SEC, "-ar", SR, "-ac", 1, tmp / "voice.wav")
        synth_music(tmp / "music.wav", DEMO_SEC)
        with ThreadPoolExecutor(3) as ex:
            loop = ex.submit(build_loop, tmp)
            durations = {}
            for cid, dur, size in ex.map(lambda kv: build(*kv, tmp), texts.items()):
                durations[cid] = dur
                print(f"{cid:12} {dur:5.1f} sn {size // 1024:5} KB", flush=True)
            loop.result()
    catalog = {"wait_loop": "klipler/BEKLEME.mp4", "clips": [
        {"id": c, "category": i["category"], "title": i["title"], "duration": durations[c],
         "video": f"klipler/{c}.mp4", "poster": f"klipler/{c}.jpg",
         "transcript": " ".join(i[k] for k in ("sorun", "neden", "cozum") if i[k])} for c, i in texts.items()]}
    (ROOT / "src/catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(main())
