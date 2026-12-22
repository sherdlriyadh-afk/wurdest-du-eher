import json, sys, glob, subprocess, math
import numpy as np

SR = 44100
OFF=0.4
out = sys.argv[2]
total = 82.52 + OFF + 1.3
N = int(total * SR) + SR
rng = np.random.default_rng(5)

def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768

def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    # one-pole via cumulative trick (vectorised with lfilter-free approach)
    from itertools import accumulate
    return np.array(list(accumulate(x, lambda p, v: p + a * (v - p))), dtype=np.float32)

voice = np.zeros(N, np.float32)
v = load('el_voice.mp3'); st = int(OFF * SR); voice[st:st + len(v)] += v[:N - st]
voice /= (np.abs(voice).max() + 1e-6); voice *= 0.9

t = np.arange(N) / SR
# dark drone: low fifths + slow swell
drone = (0.5 * np.sin(2 * np.pi * 55 * t) + 0.3 * np.sin(2 * np.pi * 82.4 * t + 1) + 0.15 * np.sin(2 * np.pi * 110.3 * t + 2))
drone *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 9.0) ** 2
# desert wind: filtered noise with slow movement
noise = rng.standard_normal(N).astype(np.float32)
wind = lowpass(noise, 0.02)
wind = wind / (np.abs(wind).max() + 1e-6) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 13 + 0.5) ** 2)
music = 0.11 * drone + 0.10 * wind
# fade in/out
fade = np.clip(t / 1.5, 0, 1) * np.clip((total - t) / 1.2, 0, 1)
music *= fade

sfx = np.zeros(N, np.float32)
def add(x, at, gain=1.0):
    s = int(at * SR); e = min(N, s + len(x)); sfx[s:e] += gain * x[:e - s]

def env(n, a=0.005, r=0.3):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / r)

def boom(dur=2.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 60 * np.exp(-tt * 1.2) + 30
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.7)).astype(np.float32)

def rip(dur=0.6):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    x = x - lowpass(x, 0.15)
    crack = (np.sin(np.arange(n) / SR * 2 * np.pi * 37) > 0.2)
    return x * env(n, 0.01, 0.25) * (0.5 + 0.5 * crack)

def clunk():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 140 * tt) * env(n, 0.002, 0.06) + 0.5 * lowpass(rng.standard_normal(n).astype(np.float32), 0.3) * env(n, 0.001, 0.03)
    return x.astype(np.float32)

def powerdown(dur=1.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 120 * np.exp(-tt * 2.5) + 20
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * env(n, 0.01, 0.5)).astype(np.float32)

def powerup(dur=2.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 30 + 70 * (1 - np.exp(-tt * 3))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * 100 * tt)
    return (x * np.minimum(1, tt / 0.2) * np.clip((dur - tt) / 0.8, 0, 1) * 0.5).astype(np.float32)

def buzz(dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 170 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0) * np.minimum(1, tt / 0.01) * np.clip((dur - tt) / 0.05, 0, 1) * 0.35).astype(np.float32)

def scratch(dur=2.0):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); x = x - lowpass(x, 0.3)
    m = (np.sin(np.arange(n) / SR * 2 * np.pi * 6) > -0.3).astype(np.float32)
    return x * m * 0.12

def ping():
    n = int(0.5 * SR); tt = np.arange(n) / SR
    return ((np.sin(2*np.pi*880*tt) + 0.5*np.sin(2*np.pi*1320*tt)) * env(n, 0.003, 0.12) * 0.5).astype(np.float32)
def click():
    n = int(0.12 * SR); x = rng.standard_normal(n).astype(np.float32)
    return x * env(n, 0.001, 0.012)
def knock():
    n = int(0.4 * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*95*tt) * env(n, 0.002, 0.07) + 0.6*lowpass(rng.standard_normal(n).astype(np.float32), 0.2) * env(n, 0.001, 0.03)).astype(np.float32)
O = OFF
add(boom(), 0.5, 0.6)                          # hook
for k in range(8): add(buzz(0.16), O + 18.7 + k * 0.11, 0.3)   # phones light up
add(boom(1.8), O + 22.2, 0.35)                 # 4 billion
add(boom(1.5), O + 25.7, 0.4); add(boom(1.5), O + 32.0, 0.35); add(boom(2.0), O + 35.55, 0.5)  # rules
add(ping(), O + 48.95, 0.7)                    # whatsapp message
add(click(), O + 54.4, 0.9)                    # light switch
for k in range(17): add(buzz(0.06), O + 57.5 + k * 0.17, 0.18)  # screens
for k in (0.15, 0.6, 1.05): add(knock(), O + 61.16 + k, 1.0)  # knocks
add(boom(2.5), O + 75.1, 0.55)                 # red line
add(boom(2.5), O + 77.2, 0.35)
# duck music under voice
vol = np.abs(voice)
venv = lowpass(vol, 0.0008)
duck = 1 - 0.45 * np.clip(venv / (venv.max() + 1e-6) * 3, 0, 1)
mix = voice + music * duck + 0.6 * sfx
mix /= (np.abs(mix).max() + 1e-6) / 0.95
pcm = (mix * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', out], input=pcm, check=True)
print('audio ok', total)
