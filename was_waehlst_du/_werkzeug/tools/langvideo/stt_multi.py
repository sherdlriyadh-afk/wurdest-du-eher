import sys, numpy as np, subprocess
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
for f in sys.argv[1:]:
    raw=subprocess.run(['ffmpeg','-v','error','-t','6','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ar',beam_size=5,word_timestamps=True)
    print('==',f)
    print(' '.join(f'{w.word.strip()}@{w.start:.2f}-{w.end:.2f}' for s in segs for w in s.words))
