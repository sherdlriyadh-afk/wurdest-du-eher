import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1] if len(sys.argv)>1 else 'small', compute_type='int8')
for f in sys.argv[2:]:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ar',vad_filter=True,beam_size=5)
    print('==',f)
    for s in segs: print(f'{s.start:6.1f} {s.end:6.1f} {s.text}')
