import json,sys,subprocess,time,collections
S='/home/user/wurdest-du-eher/werkstatt'
st,mp=sys.argv[1:3]
d=json.load(open(st)); M={l.split()[2]:(l.split()[0],l.split()[1]) for l in open(mp) if l.strip()}
print('done',d.get('all_completed'),'fail',d.get('has_failures'))
T=collections.defaultdict(dict)
urls={}
for g in d.get('generations',[]):
    if g.get('status')!='completed': continue
    sid=g['content_url'].split('/content_generation/')[1].split('/')[0]; urls[sid]=g['content_url']
words={}
for m in d.get('media',[]):
    sid=m['url'].split('/content_generation/')[1].split('/')[0]; words[sid]=m.get('words')
for sid,u in urls.items():
    if sid not in M: continue
    v,n=M[sid]; f=f'{S}/{v}/assets/{n}'
    for i in range(5):
        if subprocess.run(['curl','-sf','-o',f,u]).returncode==0: break
        time.sleep(2)
    else: print('FAIL',n); continue
    if n.endswith('.mp3'):
        w=words.get(sid) or []; o=[x['start'] for x in w if x['text'].startswith('ولّا')]
        dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
        T[v][n[:-4]]=dict(orr=o[0] if o else None,dur=round(dur,3)); print(v,n,T[v][n[:-4]])
    else: print(v,n,'ok')
for v in T:
    p=f'{S}/{v}/assets/timing.json'
    try: old=json.load(open(p))
    except Exception: old={}
    old.update(T[v]); json.dump(old,open(p,'w'),indent=1)
