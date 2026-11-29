"""Procedural mini-suite for the audio showcase. Deterministic, seed 42."""
import json
import math
from pathlib import Path

import numpy as np

OUT = Path('E:/dsh/插件/creative-taste-showcase/demos')
OUT.mkdir(parents=True, exist_ok=True)

SR = 22050
BPM = 110
BARS = 8
BEATS = 4
DUR = BARS * BEATS * 60 / BPM
t = np.arange(int(SR * DUR), dtype=np.float64) / SR
rng = np.random.default_rng(42)


def env(n, attack_ms=8, release_ms=120):
    a = max(1, int(SR * attack_ms / 1000))
    r = max(1, int(SR * release_ms / 1000))
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    e[-r:] = np.linspace(1, 0, r)
    return e


def note(freq, start, length, amp=1.0, kind='sine', detune=0.0, fm=0.0):
    n = int(SR * length)
    local = np.arange(n) / SR
    phase = 2 * np.pi * freq * local
    if kind == 'bell':
        phase += 2.4 * np.sin(2 * np.pi * freq * 2.01 * local)
        body = np.sin(phase) + 0.35 * np.sin(phase * 2.0 + 0.6)
    else:
        body = np.sin(phase) + (0.4 * np.sin(2 * np.pi * (freq + detune) * local) if detune else 0)
    e = env(n, 6, int(length * 700))
    out = np.zeros_like(t)
    i = int(SR * start)
    seg = out[i:i + n]
    if len(seg) == n:
        out[i:i + n] = body * e * amp
    return out


bass, pad, bell = np.zeros_like(t), np.zeros_like(t), np.zeros_like(t)
beat = 60 / BPM
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
          (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
roots = [55.0, 43.65, 65.41, 49.0]
melody = [440.0, 523.25, 659.25, 587.33, 523.25, 440.0, 392.0, 493.88]

# pad: one chord per bar, 180 ms crossfade into the next
for bar in range(BARS):
    start = bar * 4 * beat
    chord = chords[bar % 4]
    seg_len = 4 * beat + 0.18
    for f in chord:
        pad += note(f, start, seg_len, amp=0.11, kind='pad', detune=1.3)

# bass: roots on beats 1 and 3, slight timing jitter from seeded PRNG
for bar in range(BARS):
    root = roots[bar % 4]
    for b in (0, 2):
        jitter = rng.uniform(-0.008, 0.008)
        bass += note(root, bar * 4 * beat + b * beat + jitter, beat * 0.9, amp=0.30, kind='sine')

# bell melody: two notes per bar, seeded choice from a fixed scale, never random pitch drift
for bar in range(BARS):
    for half in range(2):
        idx = (bar * 2 + half) % len(melody)
        start = bar * 4 * beat + half * 2 * beat
        bell += note(melody[idx], start, 0.42, amp=0.22, kind='bell')

# airy noise bed, amplitude modulated, not uniform white noise
noise = rng.standard_normal(len(t)) * (0.012 + 0.008 * np.sin(2 * np.pi * 0.11 * t))

# simple short reverb on the bell stem
for d_ms, fb in ((60, 0.21), (97, 0.16), (139, 0.12)):
    d = int(SR * d_ms / 1000)
    tail = np.zeros_like(bell)
    tail[d:] = bell[:-d] * fb
    bell += tail * 0.20

sig = bass + pad + bell + noise
sig /= np.max(np.abs(sig)) + 1e-9
rms = np.sqrt(np.mean(sig ** 2)) + 1e-9
sig = sig * (10 ** (-16 / 20)) / rms
sig = np.clip(sig, -10 ** (-1 / 20), 10 ** (-1 / 20))
pcm = (sig * 32767).astype('<i2')

path = OUT / 'audio-03-mini-suite.wav'
with path.open('wb') as f:
    f.write(b'RIFF'); f.write((36 + len(pcm) * 2).to_bytes(4, 'little')); f.write(b'WAVEfmt ')
    f.write((16).to_bytes(4, 'little')); f.write((1).to_bytes(2, 'little')); f.write((1).to_bytes(2, 'little'))
    f.write((SR).to_bytes(4, 'little')); f.write((SR * 2).to_bytes(4, 'little'))
    f.write((2).to_bytes(2, 'little')); f.write((16).to_bytes(2, 'little'))
    f.write(b'data'); f.write((len(pcm) * 2).to_bytes(4, 'little')); f.write(pcm.tobytes())

params = {
    'seed': 42, 'bpm': BPM, 'bars': BARS, 'beats_per_bar': BEATS,
    'duration_s': round(float(DUR), 3), 'sample_rate': SR,
    'stems': ['bass', 'pad', 'bell', 'noise-bed'],
    'chord_cycle': ['Am', 'F', 'C', 'G'],
    'crossfade_ms': 180, 'timing_jitter_ms': 8,
    'reverb_tails_ms': [60, 97, 139],
    'loudness_target_lufs': -16, 'true_peak_limit_dbtp': -1,
    'random_source': 'numpy.default_rng(42)', 'forbidden': 'Math.random()',
}
(OUT / 'audio-03-params.json').write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding='utf-8')

# compact envelope preview
img_w, img_h = 640, 120
from PIL import Image, ImageDraw
img = Image.new('RGB', (img_w, img_h), (37, 43, 59))
d = ImageDraw.Draw(img)
step = max(1, len(sig) // img_w)
for x in range(img_w):
    chunk = sig[x * step:(x + 1) * step]
    v = float(np.mean(np.abs(chunk))) if len(chunk) else 0.0
    h = int(v * 150)
    d.line([(x, 60 - h), (x, 60 + h)], fill=(232, 184, 75))
d.line([(0, 60), (img_w, 60)], fill=(119, 117, 129))
img.save(OUT / 'audio-03-waveform.png')
print(path.name, path.stat().st_size, 'bytes;', DUR, 's')
