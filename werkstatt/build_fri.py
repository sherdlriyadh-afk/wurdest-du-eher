import json, subprocess, sys
S='/home/user/wurdest-du-eher/werkstatt'
BK='/home/user/wurdest-du-eher/was_waehlst_du/_werkzeug/bilderbank/'
base=json.load(open(S+'/wyr7/cfg.json'))
tim={}
for l in open(S+'/fri_timing.txt'):
    d,v,o,la=l.split(); tim[(d,v)]=(float(o[3:]),float(la[5:]))
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
SH={
'wyr13':(1.75,1.4,[
 ('كبسة',BK+'wyr_kabsa.png','مندي',BK+'wyr_mandi.png',[54,46]),
 ('كنافة',BK+'wyr_kunafa.png','تشيز كيك',BK+'wyr9_cheesecake.webp',[57,43]),
 ('تتابعني','L:follow_fixed.png','تضيع مفاتيح سيارتك كل يوم','L:keys.webp',[96,4]),
 ('تاهو',BK+'wyr10_tahoe.webp','لاندكروزر',BK+'wyr5_landcruiser.webp',[38,62]),
 ('تنام ليلة في مقبرة',BK+'wyr2_h1a.png','يطرق بابك أحد الساعة ٣ الفجر',BK+'wyr2_h2b.png',[41,59]),
 ('تكتب اسم أكلتك المفضلة في التعليقات','L:comment.png','تشرب كاسة ماء مالح',BK+'wyr6_saltwater.webp',[92,8]),
 ('باريس',BK+'wyr8_paris.webp','لندن',BK+'wyr5_london.webp',[52,48]),
 ('تتغدى أسبوع مع ثالث شخص يطلع لك عند المشاركة','L:lunch_a.webp','هو ياكل غداك كل يوم','L:lunch_b.webp',[64,36])]),
'wyr14':(1.6,1.25,[
 ('الرياض','L:riyadh.webp','جدة','L:jeddah.webp',[53,47]),
 ('سمبوسة',BK+'wyr10_samosa.webp','فلافل',BK+'wyr_falafel.png',[58,42]),
 ('تتابعني','L:follow_fixed.png','يخلص بنزينك في نص الطريق','L:nogas.webp',[96,4]),
 ('رنج روفر',BK+'wyr7_rangerover.webp','جي كلاس',BK+'wyr5_gclass.webp',[46,54]),
 ('صيفك في أبها',BK+'wyr10_abha.webp','صيفك في إسطنبول',BK+'wyr7_istanbul.webp',[44,56]),
 ('تكتب أول كلمة تجي في بالك في التعليقات','L:comment.png','تاكل أحرّ فلفل في العالم',BK+'wyr3_chili.webp',[93,7]),
 ('ليلة في بيت مهجور',BK+'wyr2_h1b.png','ليلة في محطة وقود مهجورة',BK+'wyr2_h3a.png',[47,53]),
 ('تلبس اللي يختاره ثالث شخص يطلع لك عند المشاركة','L:outfit_a.webp','أنت تختار لبسه','L:outfit_b.webp',[35,65])]),
'wyr15':(1.85,1.5,[
 ('رونالدو',BK+'wyr7_jersey7.webp','بنزيما','L:jersey9.webp',[55,45]),
 ('بقلاوة',BK+'wyr_baklava.png','تيراميسو',BK+'wyr9_tiramisu.webp',[55,45]),
 ('تتابعني','L:follow_fixed.png','٣ سنين بدون حظ',BK+'wyr3_badluck.webp',[97,3]),
 ('فيراري',BK+'wyr4_ferrari.webp','بورش',BK+'wyr7_porsche.webp',[48,52]),
 ('اليابان',BK+'wyr9_japan.webp','المالديف',BK+'wyr6_maldives.webp',[51,49]),
 ('تكتب كم ساعة نمت أمس في التعليقات','L:comment.png','تمشي حافي ١٠ كيلو',BK+'wyr4_barefoot.webp',[93,7]),
 ('شبح يشوفك وأنت ما تشوفه',BK+'wyr2_h4b.png','يتصل بك رقمك أنت',BK+'wyr2_h2a.png',[44,56]),
 ('تحط صورة ثالث شخص يطلع لك عند المشاركة خلفية جوالك','L:wallpaper_a.webp','هو يحط صورتك خلفية جواله','L:wallpaper_b.webp',[41,59])]),
}
import os
for d,(rd,hold,R) in SH.items():
    A=f'{S}/{d}/assets/'
    fix=lambda p: A+p[2:] if p.startswith('L:') else p
    cfg={k:v for k,v in base.items() if k!='rounds'}
    cfg['reveal_delay']=rd; cfg['hold']=hold; cfg['rounds']=[]
    tot=0
    for i,(a,ia,b,ib,p) in enumerate(R):
        v=A+f'v{i+1}.mp3'; o,la=tim[(d,f'v{i+1}')]; e=round(min(dur(v),la),3); tot+=e
        for x in (fix(ia),fix(ib)): assert os.path.exists(x),x
        cfg['rounds'].append(dict(a=dict(label=a,img=fix(ia)),b=dict(label=b,img=fix(ib)),pct=p,voice=v,start=0.0,end=e,**{'or':o}))
    json.dump(cfg,open(f'{S}/{d}/cfg.json','w'),ensure_ascii=False,indent=1)
    print(d,'sum',round(tot,2),'est',round(tot+8*(rd+hold)+3.4,2))
