import json, sys
S='/home/user/wurdest-du-eher/werkstatt'
BK='/home/user/wurdest-du-eher/was_waehlst_du/_werkzeug/bilderbank/'
vid,rd,hold=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
A=f'{S}/{vid}/assets/'
def im(x): return BK+x if x.startswith('wyr') else A+x
SPEC={
'wyr20':[('تقرأ أفكار الناس','wyr9_mind.webp','تشوف المستقبل','wyr2_e2b.png',[49,51]),
 ('تنسخ نفسك','clone.jpg','تتحول لأي شخص','shapeshift.jpg',[57,43]),
 ('تطير','wyr17_fly.webp','تتنفس تحت الماء','underwater.jpg',[64,36]),
 ('تاكل أي شي وما تسمن','wyr12_bigburger.webp','تنام ساعة وتصحى نشيط','wyr11_sunrise.webp',[54,46]),
 ('تشوف من ورا الجدران','xray.jpg','تسمع أي صوت من بعيد','hearing.jpg',[48,52]),
 ('تتحكم بالنار','fire.jpg','تتحكم بالثلج','ice.jpg',[52,48]),
 ('تنتقل لأي مكان بلحظة','wyr17_teleport.webp','تركض بسرعة البرق','speed.jpg',[45,55]),
 ('تشفي أي مرض بلمسة','heal.jpg','تعيش 200 سنة','old200.jpg',[66,34]),
 ('محظوظ في كل شي','lucky.jpg','تصير ملياردير','wyr17_billionaire.webp',[41,59]),
 ('تعرف إذا أحد يكذب عليك','liedetect.jpg','تكذب ومحد يكشفك','lie2.jpg',[69,31])],
'wyr21':[('بيتزا','wyr3_pizza.webp','شاورما','wyr_shawarma.png',[48,52]),
 ('كنتاكي','wyr7_chicken.webp','بروستد','wyr5_broasted.webp',[44,56]),
 ('آيفون مكسور','wyr4_cracked.webp','سامسونج جديد','wyr3_samsung.webp',[58,42]),
 ('بيبسي','wyr7_cola_blue.webp','كوكاكولا','wyr7_cola_red.webp',[47,53]),
 ('سوشي','wyr5_sushi.webp','مطبق','wyr10_mutabbaq.webp',[36,64]),
 ('بلايستيشن','wyr4_console_white.webp','آيفون جديد','wyr3_iphone.webp',[55,45]),
 ('شاي','wyr4_tea.webp','قهوة','wyr4_coffee.webp',[49,51]),
 ('لامبورغيني','wyr4_lambo.webp','رولز رويس','wyr8_rolls.webp',[53,47]),
 ('شوكولاتة','wyr6_chocolate.webp','آيس كريم','wyr6_icecream.webp',[46,54]),
 ('نايكي','wyr6_sneaker1.webp','أديداس','wyr6_sneaker2.webp',[57,43]),
 ('بي إم دبليو','wyr3_bmw.webp','مرسيدس','wyr3_mercedes.webp',[45,55]),
 ('الهلال','wyr8_blue.webp','النصر','wyr8_yellow.webp',[51,49])],
'wyr22':[('البحر','wyr5_beach.webp','الجبل','wyr5_mountain.webp',[52,48]),
 ('دبي','wyr5_dubai.webp','سويسرا','wyr6_switzerland.webp',[46,54]),
 ('تسلا','wyr9_tesla.webp','لاندكروزر','wyr6_landcruiser.webp',[38,62]),
 ('كشتة في البر','wyr10_kashta.webp','فندق 5 نجوم','wyr10_hotel.webp',[57,43]),
 ('يخلص شحن جوالك كل يوم الظهر','wyr8_battery.webp','ينقطع النت أسبوع','wyr5_nointernet.webp',[52,48]),
 ('صيف','wyr5_summer.webp','شتاء','wyr5_winter.webp',[38,62]),
 ('تعلق في الزحمة ساعتين كل يوم','wyr11_traffic.webp','تصحى كل يوم الساعة 4 الفجر','wyr9_alarm.webp',[47,53]),
 ('قصر لحالك','wyr12_palace.webp','شقة صغيرة مع أصحابك','wyr12_apartment.webp',[34,66]),
 ('تحلق شعرك صفر','wyr5_bald.webp','ما تشرب شاي ولا قهوة شهر كامل','wyr7_nocoffee.webp',[58,42]),
 ('تعرف متى تموت','wyr2_e1a.png','تعرف كيف تموت','wyr2_e1b.png',[49,51])]}
T=json.load(open(A+'timing.json'))
base=json.load(open(S+'/wyr7/cfg.json'))
cfg={k:v for k,v in base.items() if k!='rounds'}
cfg.update(reveal_delay=rd, hold=hold, digits='en'); cfg['rounds']=[]
import os
VK={'wyr22':['1c',2,3,4,5,6,7,8,9,11],'wyr21':[1,2,'3b',4,5,6,7,8,9,10,11,12]}.get(vid,list(range(1,len(SPEC[vid])+1)))
for i,(a,ia,b,ib,p) in enumerate(SPEC[vid],1):
    k=VK[i-1]; t=T[f'v{k}']; assert os.path.exists(im(ia)) and os.path.exists(im(ib)), (ia,ib)
    cfg['rounds'].append(dict(a=dict(label=a,img=im(ia)),b=dict(label=b,img=im(ib)),pct=p,voice=A+f'v{k}.mp3',start=0.0,end=t['dur'],**{'or':t['orr']}))
json.dump(cfg,open(f'{S}/{vid}/cfg.json','w'),ensure_ascii=False,indent=1)
print(vid,len(cfg['rounds']),'rounds')
