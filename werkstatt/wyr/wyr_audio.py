"""Soundtrack for wyr.py: voice per round + whoosh/pop/tick/ding + light upbeat loop.
Usage: python3 wyr_audio.py config.json timeline.json out.m4a"""
import json, sys, subprocess, numpy as np
SR = 44100
cfg = json.load(open(sys.argv[1])); tl = json.load(open(sys.argv[2])); out = sys.argv[3]
total = tl['total']; T = tl['timeline']; N = int(total * SR) + SR
rng = np.random.default_rng(1)
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
voice_src = load(cfg['voice'])
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
def add(buf, x, at, g=1.0):
    s = int(at * SR); e = min(N, s + len(x))
    if e > s: buf[s:e] += g * x[:e - s]
def env(n, a, r):
    tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / r)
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
for r, R in zip(cfg['rounds'], T):
    seg = voice_src[int(r['start'] * SR):int(r['end'] * SR)]
    add(voice, seg, R['voice_at'])
    t0 = R['t0']
    add(fx, whoosh(), t0, 0.5); add(fx, pop(), t0 + 0.1, 0.35)
    add(fx, whoosh(), t0 + R['or_rel'] - 0.05, 0.5); add(fx, pop(), t0 + R['or_rel'], 0.35)
    tt_ = t0 + R['voice_end'] + 0.1
    while tt_ < t0 + R['reveal'] - 0.05:
        add(fx, tick(), tt_, 0.5); tt_ += 0.25
    add(fx, ding(), t0 + R['reveal'], 0.8)
    add(fx, whoosh(0.3), t0 + R['length'] - 0.4, 0.4)
# light loop 118 bpm: soft kick + plucked major arpeggio
bpm = 118; beat = 60 / bpm
def pluck(f, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * env(n, 0.003, 0.12)).astype(np.float32)
def kick():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-tt * 30)) / SR) * env(n, 0.002, 0.09)).astype(np.float32)
prog = [[523, 659, 784, 659], [440, 523, 659, 523], [349, 440, 523, 440], [392, 494, 587, 494]]
b = 0; t = 0.0
while t < total:
    chord = prog[(b // 4) % 4]
    add(mus, kick(), t, 0.6)
    for k in range(2):
        add(mus, pluck(chord[(b * 2 + k) % 4]), t + k * beat / 2, 0.25)
    b += 1; t += beat
# duck music under voice
k = int(0.05 * SR); ve = np.sqrt(np.convolve(voice ** 2, np.ones(k) / k, 'same'))
ve = np.convolve(ve, np.ones(int(0.2 * SR)) / int(0.2 * SR), 'same')
duck = 1 - 0.5 * np.clip(ve / (ve.max() * 0.3 + 1e-9), 0, 1)
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))
voice *= 0.25 / rms(voice); mus *= 0.25 / rms(mus) * 10 ** (-14 / 20)
fx *= 0.25 / (rms(fx) + 1e-9) * 10 ** (-10 / 20)
mix = voice + mus * duck + fx
mix /= np.abs(mix).max() / 0.95
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', '-t', str(total), out], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
print('audio ok', total)
