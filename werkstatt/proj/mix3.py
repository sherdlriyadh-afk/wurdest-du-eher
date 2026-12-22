import numpy as np, subprocess, sys
SR = 44100
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
voice = load('call3_voice.mp3')
music = np.load('music3.npy')
N = len(music)
v = np.zeros(N, np.float32); v[:min(N, len(voice))] = voice[:N]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))
v *= 0.25 / rms(v)
# envelope for ducking (50 ms window)
k = int(0.05 * SR)
env = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, mode='same'))
env = np.convolve(env, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
duck = 1 - 0.4 * np.clip(env / (env.max() * 0.35), 0, 1)
m = music * (0.25 / rms(music)) * 10 ** (-9 / 20) * duck
# a few extra sfx
rng = np.random.default_rng(3)
def add(x, at, g):
    s = int(at * SR); e = min(N, s + len(x)); m[s:e] += g * x[:e - s]
def creak(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 180 + 60 * np.sin(tt * 9)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 37 * tt) > 0.3) * np.exp(-tt * 2.5) * 0.15).astype(np.float32)
def knock():
    n = int(0.4 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 95 * tt) * np.exp(-tt / 0.07) * 0.6).astype(np.float32)
add(creak(), 0.0, 0.8)
for kk in range(3): add(knock(), 43.6 + kk * 0.45, 0.8)
mix = v + m
mix /= np.abs(mix).max() / 0.95
pcm = (mix * 32767).astype(np.int16).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', sys.argv[1]], input=pcm, check=True)
print('mix ok')
