"""Replikleri yazgi-tts-1 ile seslendirir (Apache-2.0, yerel): Dr. Ugur male-01, Bay Bug male-03.
Kullanim: python tts.py jobs.json   (jobs: [{who, text, serious, out}]). Uretilmis dosya atlanir."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from yazgi_tts import RATE, YazgiTTS

VOICE = {'U': 'male-01', 'B': 'male-03'}
jobs = [j for j in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')) if not Path(j['out']).exists()]
tts = YazgiTTS() if jobs else None


def trim(x, db=-42):
    w = int(0.01 * RATE)
    e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same'))
    on = np.where(e > 10 ** (db / 20) * np.abs(x).max())[0]
    return x[max(0, on[0] - int(0.03 * RATE)): on[-1] + int(0.06 * RATE)].copy()


for n, j in enumerate(jobs):
    x = trim(np.asarray(tts.say(j['text'], voice=VOICE[j['who']]), dtype=np.float32).squeeze())
    k = int(0.01 * RATE)
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    sf.write(j['out'], x / (np.abs(x).max() + 1e-9) * 0.9, RATE)
    print(f"{n + 1}/{len(jobs)} {j['who']} {len(x) / RATE:.1f} sn  {j['text'][:60]}", flush=True)
