import sys, json, numpy as np, subprocess
from faster_whisper import WhisperModel
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
a=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768
m=WhisperModel('small',device='cpu',compute_type='int8')
segs,_=m.transcribe(a,language='ar',beam_size=5,word_timestamps=True)
words=[]
for s in segs:
    print(f'{s.start:6.2f}-{s.end:6.2f} {s.text}')
    for w in s.words: words.append((w.start,w.end,w.word.strip()))
json.dump(words,open(sys.argv[2],'w'),ensure_ascii=False)
