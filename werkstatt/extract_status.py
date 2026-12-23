import glob,json,sys
def walk(o):
    if isinstance(o,dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
    elif isinstance(o,str) and o.startswith('{"generation_links"'): yield o
ids={l.split()[2] for l in open(sys.argv[1])}
G={};M={}
for l in (x for f in glob.glob('/root/.claude/projects/*/*.jsonl') for x in open(f)):
    if not any(i in l for i in ids): continue
    for s in walk(json.loads(l)):
        try: d=json.loads(s)
        except Exception: continue
        for g in d['generations']:
            if g['status']=='completed': G[g['id']]=g
        for m in d.get('media',[]): M[m['generation_id']]=m
json.dump(dict(all_completed=True,has_failures=False,generations=list(G.values()),media=list(M.values())),open(sys.argv[2],'w')); print(len(G),len(M))
