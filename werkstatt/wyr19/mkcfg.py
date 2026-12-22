import json, sys
S='/home/user/wurdest-du-eher/werkstatt'
A=S+'/wyr19/assets/'; BK='/home/user/wurdest-du-eher/was_waehlst_du/_werkzeug/bilderbank/'
rd,hold=float(sys.argv[1]),float(sys.argv[2])
base=json.load(open(S+'/wyr7/cfg.json'))
cfg={k:v for k,v in base.items() if k!='rounds'}
cfg.update(reveal_delay=rd, hold=hold, digits='en'); cfg['rounds']=[]
R=[('أقوى إنسان في العالم',A+'strong.webp','أذكى إنسان في العالم',A+'smart.webp',[47,53],4.441,2.12),
   ('ما تحتاج تنام أبد',BK+'wyr11_night.webp','ما تحتاج تاكل أبد',A+'nofood.webp',[56,44],4.284,2.04),
   ('تتكلم كل اللغات',A+'languages.webp','تتكلم مع الحيوانات',A+'animals.webp',[62,38],4.127,2.08),
   ('توقف الوقت',A+'stoptime.webp','ترجع الوقت 10 ثواني',BK+'wyr2_e4b.png',[51,49],3.971,1.60),
   ('10 ملايين دولار',A+'money.webp','ترجع أصغر 10 سنين',A+'younger.webp',[58,42],4.284,2.08),
   ('تصير مشهور',A+'famous.webp','غني ومحد يعرفك',BK+'wyr10_rich.webp',[31,69],4.049,1.52)]
for i,(a,ia,b,ib,p,e,o) in enumerate(R,1):
    cfg['rounds'].append(dict(a=dict(label=a,img=ia),b=dict(label=b,img=ib),pct=p,voice=A+(f'v{i}b.mp3' if i==3 else f'v{i}.mp3'),start=0.0,end=e,**{'or':o}))
json.dump(cfg,open(S+'/wyr19/cfg.json','w'),ensure_ascii=False,indent=1)
