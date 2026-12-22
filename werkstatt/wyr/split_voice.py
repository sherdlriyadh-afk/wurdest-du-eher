"""Find round boundaries in one voice file: refine approx times to local energy minima; also refine 'or' word starts."""
import json, sys, subprocess, numpy as np
SR = 44100
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
hop = int(0.01 * SR)
e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
def refine(t, win=0.25):
    i0, i1 = max(0, int((t - win) * 100)), min(len(e) - 1, int((t + win) * 100))
    return (i0 + int(np.argmin(e[i0:i1]))) / 100
cuts = [refine(float(x)) for x in sys.argv[2].split(',')]          # boundaries between rounds
ors = [refine(float(x), 0.12) for x in sys.argv[3].split(',')]     # approx start of 'ولّا'
dur = len(a) / SR
# trim trailing silence of last round
last = len(e) - 1
while last > 0 and e[last] < 0.01: last -= 1
bounds = [0.0] + cuts + [last / 100 + 0.05]
print(json.dumps([dict(start=bounds[i], end=bounds[i + 1], **{'or': ors[i]}) for i in range(len(ors))]))
