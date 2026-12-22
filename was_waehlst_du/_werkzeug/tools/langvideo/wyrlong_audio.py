"""Soundtrack for wyr_long.py: intro/outro voice, per-round voice + whoosh/pop/tick/ding, final-card impact, upbeat loop.
Usage: python3 wyrlong_audio.py cfg.json timeline.json out.m4a"""
import json, sys, subprocess, numpy as np
SR = 44100
cfg = json.load(open(sys.argv[1])); tl = json.load(open(sys.argv[2])); out = sys.argv[3]
total = tl['total']; SEG = tl['segments']; N = int(total * SR) + SR
rng = np.random.default_rng(1)
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
def add(buf, x, at, g=1.0):
    s = int(at * SR); e = min(N, s + len(x))
    if e > s: buf[s:e] += g * x[:e - s]
def env(n, a, r):
    tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / r)
def fade_edges(x, ms=12):
    n = int(ms / 1000 * SR); x = x.copy()
    if len(x) > 2 * n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x
def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    y = np.cumsum(x); y -= np.convolve(y, np.ones(40) / 40, 'same')
    return (y / np.abs(y).max() * np.sin(np.linspace(0, np.pi, n)) * 0.5).astype(np.float32)
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * env(n, 0.002, 0.04)).astype(np.float32)
def tick():
    n = int(0.05 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2600 * tt) * env(n, 0.0005, 0.008)).astype(np.float32)
def ding():
    n = int(1.2 * SR); tt = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1318 * tt) + 0.6 * np.sin(2 * np.pi * 1976 * tt) + 0.3 * np.sin(2 * np.pi * 2637 * tt)) * env(n, 0.002, 0.35) * 0.4).astype(np.float32)
def boom():
    n = int(2.2 * SR); tt = np.arange(n) / SR
    b = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-tt * 8)) / SR) * env(n, 0.003, 0.7)
    nz = rng.standard_normal(n); nz = np.convolve(nz, np.ones(30) / 30, 'same') * env(n, 0.001, 0.15)
    return ((b + 0.6 * nz) * 0.9).astype(np.float32)

voice_cache = {}
def vload(f):
    if f not in voice_cache: voice_cache[f] = load(f)
    return voice_cache[f]
music_dip = []   # (from, to, gain)
for S in SEG:
    t0 = S['t0']
    if S['kind'] == 'intro':
        v = vload(cfg['intro']['voice']); add(voice, fade_edges(v[:int((cfg['intro']['end'] + 0.1) * SR)]), 0.0)
        add(fx, whoosh(0.4), 0.0, 0.5); add(fx, pop(), 0.12, 0.4); add(fx, pop(), 0.70, 0.4)
        add(fx, pop(), 2.46, 0.3); add(fx, ding(), 6.55, 0.5); add(fx, whoosh(0.35), S['length'] - 0.35, 0.45)
    elif S['kind'] == 'final':
        add(fx, boom(), t0 + 0.02, 1.0); add(fx, whoosh(0.5), t0 + S['length'] - 0.45, 0.5)
        music_dip.append((t0, t0 + S['length'] + SEG[-2]['length'], 0.35))
    elif S['kind'] == 'outro':
        o = cfg['outro']; v = vload(o['voice'])
        add(voice, fade_edges(v[:int((o['end'] + 0.1) * SR)]), S['voice_at'])
        add(fx, whoosh(0.4), t0, 0.5); add(fx, pop(), t0 + 0.1, 0.4)
        add(fx, pop(), t0 + 1.6, 0.3); add(fx, ding(), t0 + 5.3, 0.6)
        add(fx, whoosh(0.4), t0 + S['endscreen_at'] - 0.2, 0.45)
    else:
        r = cfg['rounds'][S['idx']]
        vs = vload(r['voice']); seg = vs[int(r['start'] * SR):int(r['end'] * SR)]
        add(voice, fade_edges(seg), S['voice_at'])
        add(fx, whoosh(), t0, 0.5); add(fx, pop(), t0 + 0.1, 0.35)
        add(fx, whoosh(), t0 + S['or_rel'] - 0.05, 0.5); add(fx, pop(), t0 + S['or_rel'], 0.35)
        tt_ = t0 + S['voice_end'] + 0.1
        while tt_ < t0 + S['reveal'] - 0.05:
            add(fx, tick(), tt_, 0.5); tt_ += 0.25
        add(fx, ding(), t0 + S['reveal'], 0.8)
        add(fx, whoosh(0.3), t0 + S['length'] - 0.4, 0.4)

# upbeat loop, key moves every ~3 minutes so 9 minutes don't feel like one loop
bpm = 118; beat = 60 / bpm
def pluck(f, d=0.35):
    n = int(d * SR); x = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x)) * env(n, 0.003, 0.12)).astype(np.float32)
def kick():
    n = int(0.25 * SR); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-x * 30)) / SR) * env(n, 0.002, 0.09)).astype(np.float32)
def hat():
    n = int(0.04 * SR); x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(4) / 4, 'same')
    return (x * env(n, 0.0005, 0.01)).astype(np.float32)
prog = [[523, 659, 784, 659], [440, 523, 659, 523], [349, 440, 523, 440], [392, 494, 587, 494]]
shifts = [0, 2, -2, 1]
b = 0; t = 0.0
while t < total:
    sh = 2 ** (shifts[min(3, int(t // 150))] / 12)
    chord = prog[(b // 4) % 4]
    add(mus, kick(), t, 0.6)
    if t > 9: add(mus, hat(), t + beat / 2, 0.12)
    for k in range(2): add(mus, pluck(chord[(b * 2 + k) % 4] * sh), t + k * beat / 2, 0.25)
    b += 1; t += beat
tt = np.arange(N) / SR
g = np.ones(N, np.float32)
for a, bnd, gain in music_dip:
    m = (tt >= a) & (tt < bnd); g[m] = gain
g = np.convolve(g, np.ones(int(0.5 * SR)) / int(0.5 * SR), 'same').astype(np.float32)
g *= np.clip((total - tt) / 2.0, 0, 1).astype(np.float32)        # fade out over the last 2 s
mus *= g
# duck music under voice
k = int(0.05 * SR); ve = np.sqrt(np.convolve(voice ** 2, np.ones(k) / k, 'same'))
ve = np.convolve(ve, np.ones(int(0.2 * SR)) / int(0.2 * SR), 'same')
duck = 1 - 0.5 * np.clip(ve / (ve.max() * 0.3 + 1e-9), 0, 1)
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))
voice *= 0.25 / rms(voice); mus *= 0.25 / rms(mus) * 10 ** (-12 / 20)
fx *= 0.25 / (rms(fx) + 1e-9) * 10 ** (-10 / 20)
mix = voice + mus * duck + fx
mix /= np.abs(mix).max() / 0.95
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                '-ar', '44100', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-t', str(total), out], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
print('audio ok', total)
