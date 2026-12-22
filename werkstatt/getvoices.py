import json,sys,subprocess,time
st,sess,out=sys.argv[1:4]
d=json.load(open(st)); names={l.split()[1]:l.split()[0] for l in open(sess) if l.strip()}
assert d['all_completed'] and not d['has_failures'], 'not done'
T={}
for m in d['media']:
    sid=m['url'].split('/content_generation/')[1].split('/')[0]; n=names[sid]; f=f'{out}/{n}.mp3'
    for i in range(5):
        if subprocess.run(['curl','-sf','-o',f,m['url']]).returncode==0: break
        time.sleep(2)
    else: print('FAIL',n); continue
    w=m['words']; o=[x['start'] for x in w if x['text'].startswith('ولّا') or x['text'].startswith('ولا')]
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    T[n]=dict(prompt=m['prompt'],orr=o[0] if o else None,last=w[-1]['end'],dur=round(dur,3))
for n in sorted(T,key=lambda x:int(x[1:])): print(n,T[n])
json.dump(T,open(f'{out}/timing.json','w'),ensure_ascii=False,indent=1)
