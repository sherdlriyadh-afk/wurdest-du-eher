"""Procedural score for Part 3: tension (heartbeat + rising strings) -> crash -> sad piano."""
import numpy as np, sys, subprocess

SR = 44100
TOTAL = float(sys.argv[2]) if len(sys.argv) > 2 else 66.4
CRASH = 23.45      # "white light"
SAD = 31.2         # brother explains
FINAL = 56.5       # question
N = int(TOTAL * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)

def note(f): return 440.0 * 2 ** ((f - 69) / 12)

def onepole(x, a):
    # vectorised one-pole lowpass via FFT-free recursion in chunks (fast enough with numpy loop over blocks)
    y = np.empty_like(x); acc = 0.0
    for i in range(0, len(x), 4096):
        blk = x[i:i + 4096]
        out = np.empty_like(blk)
        for j, v in enumerate(blk):
            acc += a * (v - acc); out[j] = acc
        y[i:i + 4096] = out
    return y

def fftconv(x, ir):
    n = len(x) + len(ir) - 1
    nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]

def reverb_ir(sec=2.8, decay=3.0):
    n = int(sec * SR); tt = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-tt * decay)
    ir[0] = 1.0
    return ir / np.abs(ir).sum() * 40

def env_ar(n, a, r):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / r)

def seg(a, b):
    return (t >= a) & (t < b)

def fade(a, b, up=True):
    x = np.clip((t - a) / max(1e-3, b - a), 0, 1)
    return x if up else 1 - x

music = np.zeros(N)

# 1) dark pad (D minor), slow breathing; louder in tension, softer in sad part
pad = np.zeros(N)
for m, amp in [(38, 0.5), (45, 0.35), (50, 0.25), (53, 0.18)]:
    f = note(m)
    pad += amp * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 0.5) + 0.12 * np.sin(2 * np.pi * 3 * f * t + 1.1))
pad *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 7.5) ** 2
pad_gain = 0.55 * fade(0, 2) * (1 - 0.6 * fade(SAD - 1, SAD + 2)) + 0.25 * fade(FINAL - 2, FINAL + 3)
music += 0.16 * pad * pad_gain

# 2) heartbeat, speeding up towards the crash
hb = np.zeros(N)
def thump(n=int(0.18 * SR), f0=62):
    tt = np.arange(n) / SR
    f = f0 * np.exp(-tt * 6) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ar(n, 0.003, 0.06)
th = thump()
pos = 0.3
while pos < CRASH - 0.2:
    bpm = 62 + 58 * (pos / CRASH) ** 1.6
    for off, g in ((0, 1.0), (0.22, 0.7)):
        s = int((pos + off) * SR)
        if s + len(th) < N: hb[s:s + len(th)] += g * th
    pos += 60 / bpm
music += 0.55 * hb

# 3) tremolo strings rising into the crash (filtered saw)
def saw(f): return 2 * ((t * f) % 1.0) - 1
strings = np.zeros(N)
for m in (62, 65, 69, 74):
    strings += saw(note(m) * (1 + 0.003 * np.sin(2 * np.pi * 5 * t + m)))
strings = onepole(strings / 4, 0.06)
trem = 0.55 + 0.45 * np.sin(2 * np.pi * 7 * t)
rise = fade(8, CRASH) ** 2 * (t < CRASH)
music += 0.38 * strings * trem * rise

# 4) clock tick over the "3:17" line
tick = rng.standard_normal(int(0.02 * SR)) * env_ar(int(0.02 * SR), 0.0005, 0.004)
for k in range(8):
    s = int((15.8 + k * 0.5) * SR); music[s:s + len(tick)] += 0.25 * tick

# 5) the crash: impact + glass + sub drop, then a sucked-out silence
n = int(3.0 * SR); tt = np.arange(n) / SR
impact = (np.sin(2 * np.pi * np.cumsum(55 * np.exp(-tt * 1.5) + 25) / SR) * env_ar(n, 0.002, 0.8)
          + 0.8 * onepole(rng.standard_normal(n), 0.4) * env_ar(n, 0.001, 0.25))
glass = np.zeros(n)
for k in range(40):
    f = rng.uniform(2500, 7000); st = int(rng.uniform(0, 0.9) * SR); ln = int(rng.uniform(0.05, 0.3) * SR)
    if st + ln < n:
        glass[st:st + ln] += np.sin(2 * np.pi * f * np.arange(ln) / SR) * env_ar(ln, 0.001, 0.05) * rng.uniform(0.2, 0.6)
s = int(CRASH * SR)
music[s:s + n] += 0.9 * impact + 0.35 * glass
music *= 1 - 0.85 * seg(CRASH + 1.2, CRASH + 2.2) * np.clip(1 - (t - CRASH - 1.2), 0, 1)  # dip after hit

# 6) sad piano motif (D minor), from SAD to end
def piano(f, dur=2.6, vel=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * h * tt + h) * np.exp(-tt * (1.6 + h * 0.9)) for h, a in [(1, 1.0), (2, 0.45), (3, 0.22), (4, 0.1), (5, 0.06)])
    return vel * x * np.minimum(1, tt / 0.004)
motif = [(74, 0.0), (72, 0.75), (69, 1.5), (65, 2.25), (67, 3.0), (69, 3.75), (62, 4.5)]
bass = [(38, 0.0), (34, 3.0)]          # D, Bb
pn = np.zeros(N)
bar = 6.0
k = 0
start = SAD + 0.4
while start + k * bar < TOTAL - 1:
    b0 = start + k * bar
    for m, o in motif:
        s = int((b0 + o) * SR); x = piano(note(m), vel=0.55)
        e = min(N, s + len(x)); pn[s:e] += x[:e - s]
    for m, o in bass:
        s = int((b0 + o) * SR); x = piano(note(m), dur=3.5, vel=0.6)
        e = min(N, s + len(x)); pn[s:e] += x[:e - s]
    k += 1
pn = pn + 0.6 * fftconv(pn, reverb_ir())
music += 0.32 * pn

# 7) final swell under the question
sw = sum(np.sin(2 * np.pi * note(m) * t) for m in (50, 57, 62, 65)) / 4
music += 0.12 * sw * fade(FINAL, FINAL + 3) * fade(TOTAL - 1.2, TOTAL, up=False)

# global reverb tail + fade out
music = music + 0.25 * fftconv(music, reverb_ir(2.0, 4.0))
music *= fade(TOTAL - 1.0, TOTAL, up=False)
music /= np.abs(music).max() + 1e-9
np.save(sys.argv[1], music.astype(np.float32))
print('music ok', TOTAL)
