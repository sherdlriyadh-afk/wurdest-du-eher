import sys, json, numpy as np, subprocess
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')
res = {}
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    segs,_ = m.transcribe(a, language='ar', beam_size=5, word_timestamps=True)
    words = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
    orw = [w for w in words if w[2].replace('ّ','') in ('ولا','ولّا','وله','ولاء')]
    # speech start/end by energy
    e = np.array([np.sqrt(np.mean(a[i:i+160]**2)) for i in range(0, len(a)-160, 160)])
    act = np.where(e > 0.01)[0]
    res[f] = dict(start=float(act[0]/100), end=float(act[-1]/100+0.05), **{'or': float(orw[0][0]) if orw else None}, text=' '.join(w[2] for w in words))
print(json.dumps(res, ensure_ascii=False, indent=1))
