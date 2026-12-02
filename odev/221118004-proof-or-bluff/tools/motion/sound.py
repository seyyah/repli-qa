"""Klip sesi: sahne olaylari (sfx.json) + muzik + Dr. Ugur'un sesi. Kullanim: python sound.py <klip klasoru>"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'audio'))
from ftsynth import *  # noqa: E402,F403
from ftextras import stamp, tick, tom  # noqa: E402

d = Path(sys.argv[1]).resolve()
cfg, clip, sfx = (json.loads((d / n).read_text(encoding='utf-8')) for n in ('project.json', 'clip.json', 'sfx.json'))
seed(7)


def env(n, a, r):
    return np.minimum(1, np.arange(n) / (a * SR)) * np.exp(-np.arange(n) / SR / r)


def tone(f0, f1, dur, r, h=0.0):
    t = tarr(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    p = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(p) + h * np.sin(2 * p) + h * 0.5 * np.sin(3 * p)) * env(len(t), 0.005, r)


def noise(dur, lo, hi, r):
    n = int(dur * SR)
    return filt(rng.standard_normal(n), 'bandpass', [lo, hi]) * env(n, 0.004, r)


def boing():
    t = tarr(0.6)
    return np.sin(2 * np.pi * np.cumsum(190 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3) + 120 * t) / SR) * np.exp(-t / 0.22)


def snore():
    t = tarr(1.3)
    g = np.sin(np.pi * np.clip(t / 0.7, 0, 1)) + 0.5 * np.sin(np.pi * np.clip((t - 0.75) / 0.5, 0, 1))
    return filt(rng.standard_normal(len(t)), 'bandpass', [90, 420]) * g * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 27 * t))) * 1.6


def squawk():
    t = tarr(0.34)
    f = 900 + 500 * np.sin(2 * np.pi * 6 * t)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 70 * t))) * env(len(t), 0.01, 0.12) * 0.5


def real(name):
    """Gercek kayit (examples/bug-otopsisi/ses/<ad>.wav). Dosya yoksa o ses atlanir."""
    f = Path(__file__).resolve().parent / 'ses' / f'{name}.wav'
    if not f.exists():
        return None
    import wave as wv
    with wv.open(str(f)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768


m = Mix(cfg['duration'], 120, 1.0, d / 'out' / 'bed.wav')


def play(t, k, g):
    if k == 'boom': m.impact(t, 0.75 * g, bright=False); m.add(t, noise(1.0, 60, 2500, 0.25), 0.4 * g, 0, 0.5)
    elif k == 'crash': m.add(t, noise(1.1, 900, 9000, 0.22), 0.4 * g, 0.2, 0.4); m.add(t, tom(90, 0.2), 0.5 * g); [m.add(t + 0.07 * i, pluck(midi(84 + (i * 5) % 14), 0.12), 0.12 * g, 0.5 - 0.25 * i) for i in range(5)]
    elif k == 'thud': m.add(t, tom(95, 0.14), 0.7 * g)
    elif k == 'boing': m.add(t, boing(), 0.4 * g, 0.1, 0.2)
    elif k == 'pop': m.add(t, pop(720, 0.07), 0.35 * g, 0.1, 0.2)
    elif k == 'whoosh': m.whoosh(t, 0.5, 500, 5000, 0.3 * g)
    elif k == 'slide': m.add(t, tone(900, 180, 0.6, 0.4, 0.2), 0.22 * g, 0.2, 0.2)
    elif k == 'powerdown': m.add(t, tone(420, 40, 1.2, 0.6, 0.5), 0.3 * g, 0, 0.3)
    elif k == 'riser': m.riser(t, t + 1.0, gain=0.22 * g)
    elif k == 'rumble': m.add(t, noise(2.6, 40, 400, 1.6), 0.5 * g, 0, 0.2)
    elif k == 'alarm': [m.add(t + 0.22 * i, tone(880 if i % 2 else 660, 880 if i % 2 else 660, 0.2, 0.12, 0.5), 0.14 * g, 0.2) for i in range(5)]
    elif k == 'coin': [m.add(t + 0.07 * i, bell(midi(88 + 5 * i), 0.4), 0.12 * g, 0.3 * i) for i in range(2)]
    elif k in ('tick', 'tickloud'): m.add(t, tick(2400), 0.5 * g); m.add(t, tom(300, 0.03), 0.25 * g) if k == 'tickloud' else None
    elif k == 'clunk': m.add(t, tom(150, 0.08), 0.55 * g); m.add(t, noise(0.1, 800, 4000, 0.03), 0.3 * g)
    elif k == 'type': m.typing(t, t + 0.9, 16, 0.2 * g)
    elif k in ('blip', 'blip2'): [m.add(t + 0.08 * i, blip(midi((74 if k == 'blip' else 67) + [0, 4, 2, 7][i])), 0.14 * g, -0.4 if k == 'blip' else 0.4, 0.2) for i in range(4)]
    elif k == 'ding': m.add(t, bell(midi(91), 1.0), 0.2 * g, 0.2, 0.4)
    elif k == 'magic': [m.add(t + 0.05 * i, bell(midi(76 + [0, 3, 7, 10, 14, 19][i]), 0.5), 0.09 * g, -0.5 + 0.2 * i, 0.6) for i in range(6)]
    elif k == 'tune': [m.add(t + 0.14 * i, pluck(midi(72 + [0, 4, 7, 12, 7][i])), 0.18 * g, 0, 0.3) for i in range(5)]
    elif k == 'domino': [m.add(t + 0.06 * i, tick(1400 + 90 * i), 0.3 * g, -0.6 + 0.09 * i) for i in range(14)]
    elif k == 'steps': [m.add(t + 0.16 * i, tom(220 - 20 * (i % 2), 0.05), 0.3 * g, -0.2 + 0.1 * i) for i in range(6)]
    elif k == 'firework': m.add(t, tone(500, 1500, 0.3, 0.3), 0.08 * g); m.add(t + 0.32, noise(0.9, 300, 7000, 0.2), 0.28 * g, (hash_(t) - 0.5), 0.6)
    elif k == 'paper': m.add(t, noise(0.28, 2500, 9000, 0.09), 0.3 * g, 0.2)
    elif k == 'glass': m.add(t, bell(midi(98), 0.35), 0.09 * g, 0.25, 0.2); m.add(t + 0.03, bell(midi(103), 0.2), 0.06 * g, 0.25, 0.2); m.add(t, noise(0.05, 2500, 8000, 0.015), 0.14 * g, 0.25)
    elif k == 'blow': m.add(t, filt(rng.standard_normal(int(0.5 * SR)), 'bandpass', [400, 2200]) * np.sin(np.pi * np.linspace(0, 1, int(0.5 * SR))) ** 2, 0.14 * g)
    elif k == 'drum': [m.add(t + 0.07 * i, tom(260 - 14 * (i % 4), 0.03), 0.22 * g, -0.3) for i in range(12)]
    elif k in ('slurp', 'gulp', 'ahh'):
        y = real(k)
        if y is not None: m.add(t, y, {'slurp': 1.0, 'gulp': 0.8, 'ahh': 0.6}[k] * g, 0.1, 0.05)
    elif k == 'flutter': [m.add(t + 0.05 * i, noise(0.05, 400, 2000, 0.02), 0.2 * g, 0.4) for i in range(16)]
    elif k == 'snore': m.add(t, snore(), 0.3 * g, 0.2)
    elif k == 'squawk': m.add(t, squawk(), 0.3 * g, 0.1, 0.2); m.add(t + 0.2, squawk(), 0.2 * g, 0.1, 0.2)
    elif k == 'ping': m.add(t, bell(midi(93), 1.4), 0.1 * g, 0.2, 0.7)
    elif k == 'hum': m.pad(t, [40, 47, 52], dur=4.5, att=1.2, gain=0.22 * g, cutoff=500)
    elif k == 'low': m.pad(t, [36, 43, 48], dur=3.5, att=0.8, gain=0.25 * g, cutoff=450)
    elif k == 'stamp': stamp(m, t, 110, 0.6 * g)
    else: raise SystemExit('bilinmeyen ses: ' + k)


def hash_(x):
    return (np.sin(x * 127.1 + 311.7) * 43758.5453) % 1


# zemin: sorgu odasi. Oda ugultusu, saat, alcak gerilim tonu; korku artinca kalp atisi.
lines = [l for sg in clip['segs'] for l in sg['lines']]
ev = next((l for l in lines if l['ev']), None)
conf = next((l for l in lines if l['g']), None)
dur = cfg['duration']
bars = int(np.ceil(dur / 2))
room = filt(rng.standard_normal(int(dur * SR)), 'bandpass', [70, 420]) * 0.018
m.add(0, room, 1.0, 0)
if clip['ciddi']:
    for b in range(0, bars, 2):
        m.pad(m.at(b), [45, 52, 57, 60] if (b // 2) % 2 == 0 else [41, 48, 53, 57], dur=4, att=1.2, rel=1.5, gain=0.2, cutoff=700)
else:
    for sec in range(int(dur)):
        m.add(sec, tick(1500 if sec % 2 else 1250), 0.045, 0.35, 0.25)
    if clip.get('coz'):
        for b in range(0, bars, 2):
            m.pad(m.at(b), [45, 52, 57, 60] if (b // 2) % 2 == 0 else [43, 50, 55, 59], dur=4.2, att=1.2, rel=1.6, gain=0.11, cutoff=620)
    if clip['no']:
        for b in range(0, bars, 2):
            t0 = m.at(b)
            hook = [l for l in clip['segs'][0]['lines'] if l['tv']]
            if hook and t0 < hook[-1]['t1'] - 1:
                m.pad(t0, [33, 34, 45], dur=4.2, att=0.8, rel=1.6, gain=0.2, cutoff=900)
            tense = 0 if ev is None or t0 < ev['t0'] - 6 else (1 if conf is None or t0 < conf['t1'] else 0.35)
            m.pad(t0, [33, 40, 45] if (b // 2) % 2 == 0 else [32, 39, 44], dur=4.2, att=1.4, rel=1.8, gain=0.13 + 0.07 * tense, cutoff=420 + 380 * tense)
            if tense == 1:
                m.pad(t0, [69, 70], dur=4.2, att=2.2, rel=1.8, gain=0.035, cutoff=1500)
        if ev and conf:
            t0, k = ev['t0'] - 1.0, 0
            while t0 < conf['t1'] + 1.5:
                for d_, g_ in ((0, 0.5), (0.21, 0.34)):
                    m.add(t0 + d_, tom(52, 0.1), g_ * min(1, 0.35 + k * 0.09), 0)
                t0 += max(0.62, 0.95 - k * 0.03)
                k += 1
for t, k, g in sfx:
    if t < cfg['duration']:
        play(t, k, g)
m.render(reverb=0.28, drive=1.15, peak=0.7, fade_out=0.03 if clip['id'].startswith('WAIT') else 0.5)

# ses ustte: muzik sesin altinda kisilir, -14 LUFS
out = d / 'out' / 'audio.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', str(d / 'voice.f32'), '-i', str(d / 'out' / 'bed.wav'), '-filter_complex',
                '[0:a]loudnorm=I=-16:TP=-2,aresample=48000,asplit[v][k];[1:a]aresample=48000,volume=0.55[b];[b][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=260[bd];'
                '[v]pan=stereo|c0=c0|c1=c0[vs];[vs][bd]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.84,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000[o]',
                '-map', '[o]', '-t', str(cfg['duration']), str(out)], check=True)
loudness(out)
