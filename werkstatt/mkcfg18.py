import json, sys, os
S='/home/user/wurdest-du-eher/werkstatt'
BK='/home/user/wurdest-du-eher/was_waehlst_du/_werkzeug/bilderbank/'
vid,rd,hold=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
A=f'{S}/{vid}/assets/'
SPEC={
'wyr23':[(1,'تصحى وكل الناس ناسينك','wyr12_forgot_a.webp','أنت تنسى كل الناس','wyr12_forgot_b.webp',[44,56]),
 (2,'يوم في الفضاء','wyr12_space.webp','يوم في أعماق البحر','wyr12_deepsea.webp',[61,39]),
 (3,'لامبورغيني وردي','wyr12_pinklambo.webp','كامري من ذهب','wyr12_goldcamry.webp',[45,55]),
 (4,'تعلق في مصعد مع ثالث شخص يطلع لك عند المشاركة','wyr12_lift_a.webp','تعلق لحالك 3 ساعات','wyr12_lift_b.webp',[39,61]),
 (5,'تعطس كل ما أحد يناديك','wyr12_sneeze.webp','تنام ليلة جنب واحد يشخر','wyr12_snore.webp',[53,47]),
 (6,'تعرف كل أسرار أهلك','wyr11_secrets_a.webp','أهلك يعرفون كل أسرارك','wyr11_secrets_b.webp',[71,29])],
'wyr24':[(1,'صيف كامل بدون مكيف','wyr7_hot.webp','ما تاكل رز شهر كامل','wyr8_kabsa.webp',[38,62]),
 (2,'يطيح جوالك في الماء','wyr7_phonewater.webp','تنسى رمز جوالك','wyr6_passcode.webp',[49,51]),
 (3,'تضيع مفاتيح سيارتك كل يوم','wyr13_keys.webp','يخلص بنزينك في نص الطريق','wyr14_nogas.webp',[55,45]),
 (4,'تحلق شعر ثالث شخص يطلع لك عند المشاركة','wyr8_clip_a.webp','هو يحلق شعرك','wyr8_clip_b.webp',[64,36]),
 (6,'سنة بدون جوال','wyr16_nophone.webp','سنة بدون أصحاب','wyr16_nofriends.webp',[46,54])],
'wyr25':[('1b','الرياض','wyr14_riyadh.webp','جدة','wyr14_jeddah.webp',[51,49]),
 (2,'أذربيجان','wyr11_baku.webp','جورجيا','wyr11_georgia.webp',[48,52]),
 (3,'موستنق','wyr9_mustang.webp','رانجلر','wyr11_wrangler.webp',[44,56]),
 (4,'تسافر أسبوع مع ثالث شخص يطلع لك عند المشاركة','wyr6_airport.webp','تنام ليلة لحالك في الصحراء','wyr6_desert_tent.webp',[57,43]),
 (5,'ماليزيا','wyr7_kl.webp','نيويورك','wyr8_ny.webp',[52,48]),
 (6,'تشوف الشبح','wyr2_h4a.png','الشبح يشوفك وأنت ما تشوفه','wyr2_h4b.png',[47,53])]}

SPEC['wyr26']=[(1,'يرن جوالك كل ما تنام','wyr17_ringing.webp','تشرب الشاي بدون سكر سنة كاملة','wyr11_tea.webp',[57,43]),
 (2,'يطيح أكلك على ثوبك','wyr16_stain.webp','تنكسر شاشة جوالك','wyr4_cracked.webp',[61,39]),
 (3,'تاكل ليمونة كاملة','wyr5_lemon.png','تحلق شعرك صفر','wyr5_bald.webp',[68,32]),
 (4,'تعطي جوالك يوم كامل لثالث شخص يطلع لك عند المشاركة','wyr4_phonefriend.webp','ينقطع عنك النت أسبوع','wyr5_nointernet.webp',[34,66]),
 (5,'تنحرم من الكورة سنة كاملة','wyr10_notv.webp','ما تشرب شاي ولا قهوة شهر كامل','wyr7_nocoffee.webp',[48,52])]
SPEC['wyr27']=[(1,'تصحى كل يوم الساعة 4 الفجر','wyr9_alarm.webp','يخلص شحن جوالك كل يوم الظهر','wyr8_battery.webp',[44,56]),
 (2,'تشرب كاسة ماء مالح','wyr6_saltwater.webp','تاكل أحرّ فلفل في العالم','wyr3_chili.webp',[53,47]),
 (3,'تمشي حافي 10 كيلو','wyr4_barefoot.webp','تدوس على قطعة ليقو كل يوم الصبح','wyr10_lego.webp',[41,59]),
 ('4b','ثالث شخص يطلع لك عند المشاركة ينشر أي شي من حسابك','wyr9_phone.webp','يقرأ آخر رسالة في جوالك','wyr16_read_b.webp',[29,71]),
 (5,'ما يكون معك حظ سنة كاملة','wyr3_badluck.webp','تنام بدون مخدة شهر كامل','wyr9_pillow.webp',[37,63])]

SPEC['wyr28']=[('1c','أبوك يقرأ كل محادثاتك','dadchats.jpg','أصحابك يشوفون سجل البحث حقك','searchhist.jpg',[41,59]),
 (2,'تتكلم بصوت بطة طول عمرك','duckvoice.jpg','تمشي زي البطريق','penguin.jpg',[47,53]),
 (3,'برجر بحجم سيارة','wyr12_bigburger.webp','100 برجر صغير','wyr12_miniburger.webp',[52,48]),
 (4,'تتصل على ثالث شخص يطلع لك عند المشاركة وتقول له أحبك','wyr5_call.webp','تحط صورته خلفية جوالك','wyr15_wallpaper_a.webp',[36,64]),
 (5,'تقول كل اللي في بالك بصوت عالي','thinkaloud.jpg','تسمع كل اللي يقولونه عنك','hearall.jpg',[33,67])]
SPEC['wyr29']=[(1,'تصحى وشنبك محلوق','mustache2.jpg','حواجبك محلوقة','eyebrows.jpg',[58,42]),
 (2,'كل ما تكذب يحمر وجهك','redface.jpg','كل ما تتوتر تضحك','nervouslaugh.jpg',[44,56]),
 ('3b','تلبس أسبوع اللي يختاره لك ثالث شخص يطلع لك عند المشاركة','wyr14_outfit_a.webp','أنت تختار لبسه','wyr14_outfit_b.webp',[38,62]),
 (4,'ثالث شخص يطلع لك عند المشاركة يختار اسم ولدك','wyr10_baby.webp','أنت تختار اسم ولده','wyr10_writing.webp',[27,73]),
 (5,'تتغدى مع ثالث شخص يطلع لك عند المشاركة','wyr13_lunch_a.webp','هو ياكل غداك','wyr13_lunch_b.webp',[61,39])]

SPEC['wyr30']=[(1,'تصحى وسنونك الأمامية طايحة','teeth.jpg','حواجبك صارت حاجب واحد','unibrow.jpg',[46,54]),
 (2,'أبوك يختار لبسك سنة كاملة','dadoutfit.jpg','جدك يختار قصة شعرك','grandpacut.jpg',[57,43]),
 (3,'تنادي الأستاذ ماما قدام الفصل','teachermom.jpg','تطيح قدام كل المدرسة','schoolfall.jpg',[48,52]),
 (4,'تطبخ عشاء لثالث شخص يطلع لك عند المشاركة','wyr11_cook_a.webp','هو يطبخ لك','wyr11_cook_b.webp',[62,38]),
 (5,'يصورونك وأنت نايم وفمك مفتوح','sleepfilm.jpg','يسمعون صوتك وأنت تغني في الحمام','showersing.jpg',[39,61])]
SPEC['wyr31']=[(1,'تصحى وأذونك كبيرة زي الفيل','hearall.jpg','خشمك طويل زي بينوكيو','longnose.jpg',[53,47]),
 (2,'تنسى اسمك قدام المدير','forgotname.jpg','تحضن المدير وتقول له يا خالي','hugboss.jpg',[64,36]),
 (3,'تتابعني','follow_fixed.png','ما يكون معك حظ 3 سنين','wyr3_badluck.webp',[96,4]),
 (4,'تسكن سنة مع ثالث شخص يطلع لك عند المشاركة','wyr7_roommates.webp','تتضارب معه','wyr3_fight.webp',[41,59]),
 (5,'نغمة جوالك أغنية أطفال سنة كاملة','babyring.jpg','صورتك في البروفايل صورة جدك','grandpapic.jpg',[45,55])]

SPEC['wyr32']=[(1,'تصحى وخشمك طويل زي بينوكيو','wyr31_longnose.webp','حواجبك صارت حاجب واحد','wyr30_unibrow.webp',[52,48]),
 (2,'تنادي الأستاذ ماما قدام الفصل','wyr30_teachermom.webp','تنسى اسمك قدام المدير','wyr31_forgotname.webp',[45,55]),
 (3,'تعطس كل ما أحد يناديك','wyr12_sneeze.webp','تضحك كل ما تتوتر','wyr29_nervouslaugh.webp',[58,42]),
 ('4b','ثالث شخص يطلع لك عند المشاركة يحلق شعرك','wyr8_clip_b.webp','جدك يختار قصة شعرك','wyr30_grandpacut.webp',[34,66]),
 (5,'يصورونك وأنت نايم وفمك مفتوح','wyr30_sleepfilm.webp','نغمة جوالك أغنية أطفال سنة كاملة','wyr31_babyring.webp',[56,44])]
SPEC['wyr33']=[('1b','تصحى بدون شنب','wyr29_mustache.webp','أذونك صارت كبيرة زي الفيل','wyr28_hearall.webp',[61,39]),
 (2,'تحضن المدير وتقول له يا خالي','wyr31_hugboss.webp','تطيح قدام كل المدرسة','wyr30_schoolfall.webp',[47,53]),
 (3,'تتابعني','follow_fixed.png','ما يكون معك حظ 3 سنين','wyr3_badluck.webp',[96,4]),
 (4,'تحط صورة ثالث شخص يطلع لك عند المشاركة خلفية جوالك','wyr15_wallpaper_a.webp','هو يحط صورتك خلفية جواله','wyr15_wallpaper_b.webp',[38,62]),
 (5,'أبوك يختار لبسك سنة كاملة','wyr30_dadoutfit.webp','أصحابك يشوفون سجل البحث حقك','wyr28_searchhist.webp',[42,58])]

SPEC['wyr34']=[(1,'تتكلم بصوت بطة طول عمرك','wyr28_duckvoice.webp','تمشي زي البطريق','wyr28_penguin.webp',[48,52]),
 (2,'كنتاكي','wyr7_chicken.webp','ماكدونالدز','wyr7_mcd.webp',[53,47]),
 (3,'تتابعني','follow_fixed.png','أبوك يقرأ كل محادثاتك','wyr28_dadchats.webp',[95,5]),
 (4,'تتصل على ثالث شخص يطلع لك عند المشاركة وتقول له أحبك','wyr5_call.webp','تتضارب معه','wyr3_fight.webp',[39,61]),
 ('6x','يطيح أكلك على ثوبك','wyr16_stain.webp','تنكسر شاشة جوالك','wyr4_cracked.webp',[59,41]),
 (5,'تعطس كل ما أحد يناديك','wyr12_sneeze.webp','تقول كل اللي في بالك بصوت عالي','wyr28_thinkaloud.webp',[57,43])]
SPEC['wyr35']=[(1,'البحر','wyr5_beach.webp','الجبل','wyr5_mountain.webp',[51,49]),
 (2,'كل ما تكذب يحمر وجهك','wyr29_redface.webp','تنادي الأستاذ ماما قدام الفصل','wyr30_teachermom.webp',[55,45]),
 (3,'تتابعني','follow_fixed.png','تدوس على قطعة ليقو كل يوم الصبح','wyr10_lego.webp',[96,4]),
 (4,'ثالث شخص يطلع لك عند المشاركة يختار اسم ولدك','wyr10_baby.webp','يختار لبسك أسبوع كامل','wyr14_outfit_a.webp',[33,67]),
 (5,'أصحابك يسمعونك وأنت تغني في الحمام','wyr30_showersing.webp','يشوفون سجل البحث حقك','wyr28_searchhist.webp',[44,56])]

SPEC['wyr36']=[(1,'تصحى بدون حواجب','wyr29_eyebrows.webp','خشمك طويل زي بينوكيو','wyr31_longnose.webp',[54,46]),
 (2,'كبسة','wyr_kabsa.png','مندي','wyr_mandi.png',[49,51]),
 (3,'تتابعني','follow_fixed.png','يرن جوالك كل ما تنام','wyr17_ringing.webp',[95,5]),
 (4,'تسكن سنة مع ثالث شخص يطلع لك عند المشاركة','wyr7_roommates.webp','تعطيه جوالك يوم كامل','wyr4_phonefriend.webp',[46,54]),
 ('6x','تاكل ليمونة كاملة','wyr5_lemon.png','تحلق شعرك صفر','wyr5_bald.webp',[66,34]),
 (5,'تحضن المدير وتقول له يا خالي','wyr31_hugboss.webp','تنادي الأستاذ ماما قدام الفصل','wyr30_teachermom.webp',[43,57])]
SPEC['wyr37']=[(1,'آيفون','wyr3_iphone.webp','سامسونج','wyr3_samsung.webp',[52,48]),
 (2,'جدك يختار قصة شعرك','wyr30_grandpacut.webp','تحلق شعرك صفر','wyr5_bald.webp',[41,59]),
 (3,'تتابعني','follow_fixed.png','تنام بدون مخدة شهر كامل','wyr9_pillow.webp',[96,4]),
 (4,'تتغدى مع ثالث شخص يطلع لك عند المشاركة','wyr13_lunch_a.webp','تطبخ له عشاء','wyr11_cook_a.webp',[63,37]),
 ('6x','تشرب كاسة ماء مالح','wyr6_saltwater.webp','تاكل أحرّ فلفل في العالم','wyr3_chili.webp',[51,49]),
 (5,'يصورونك وأنت نايم وفمك مفتوح','wyr30_sleepfilm.webp','يشوفون سجل البحث حقك','wyr28_searchhist.webp',[48,52])]

SPEC['wyr38']=[(1,'ترسل فويس بالغلط في قروب العايلة','familyvoice.jpg','تنام في الفصل وتشخر','classsnore.jpg',[57,43]),
 (2,'قطوة تتكلم','talkcat.jpg','كلب يحل واجباتك','homeworkdog.jpg',[38,62]),
 (3,'تتابعني','follow_fixed.png','شحن جوالك دايم 1%','wyr8_battery.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يسوق فيك سنة','crazydriver.jpg','أنت تصير سواقه سنة','chauffeur.jpg',[44,56]),
 (5,'سنة كاملة تاكل بس تمر','dates.jpg','سنة كاملة تاكل بس خبز','bread.jpg',[61,39])]

SPEC['wyr39']=[(1,'أسد في بيتك','gm17_lion.webp','تمساح في مسبحك','gm18_crocodile.webp',[46,54]),
 (2,'تفطر فول كل يوم','gm19_foul.webp','تتعشى بيض كل يوم','gm20_eggs.webp',[52,48]),
 (3,'تتابعني','follow_fixed.png','سماعاتك تضيع كل يوم','gm05_earbuds.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يختار سيارتك','gm11_grandpacar.webp','يختار وظيفتك','gm12_chickencostume.webp',[63,37]),
 (5,'تروح الدوام على جمل','gm03_camel.webp','تروح المدرسة على حصان','gm04_horse.webp',[44,56])]
SPEC['wyr40']=[(1,'تضحك بصوت عالي في عرس','gm01_wedlaugh.webp','تطيح بوجهك في صحن الكبسة','gm02_kabsafall.webp',[58,42]),
 (2,'كبسة بدون لحم','gm09_kabsanomeat.webp','برجر بدون صوص','gm10_burgernosauce.webp',[47,53]),
 (3,'تتابعني','follow_fixed.png','النت يعلق عليك في كل قيم','gm06_gamelag.webp',[96,4]),
 (4,'ثالث شخص يطلع لك عند المشاركة يرقص قدام كل المدرسة','gm13_schooldance.webp','يغني في الإذاعة','gm14_micvoice.webp',[55,45]),
 (5,'تروح الدوام بالشبشب','gm15_flipflops.webp','تروح وثوبك مقلوب','gm16_thobeinside.webp',[61,39])]
SPEC['wyr41']=[(1,'تروح الدوام بسيارة أطفال','gm35_toycar.webp','بسيارة وردية كلها ورود','gm36_pinkcar.webp',[53,47]),
 (2,'شاورما بدون ثوم','gm31_shawarmanogarlic.webp','بيتزا بالأناناس','gm32_pineapple.webp',[56,44]),
 (3,'تتابعني','follow_fixed.png','بطنك يطلع أصوات في كل اجتماع','gm38_stomach.webp',[94,6]),
 (4,'تدفع الحساب عن ثالث شخص يطلع لك عند المشاركة','gm39_paybill.webp','هو يدفع عنك','gm40_nowallet.webp',[38,62]),
 (5,'تصير ملياردير','wyr17_billionaire.webp','ما تمرض أبد','wyr19_strong.webp',[48,52])]
SPEC['wyr42']=[(1,'تسجل هدف في مرماك','gm27_owngoal.webp','تطيح وأنت تحتفل بالهدف','gm28_goalfall.webp',[41,59]),
 (2,'الأستاذ يقرأ رسالتك قدام الفصل','gm26_noteread.webp','امتحان رياضيات مفاجئ','gm25_mathexam.webp',[45,55]),
 (3,'تتابعني','follow_fixed.png','تجلس في كل طيارة بين اثنين يشخرون','gm24_planesnore.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يصير مديرك','gm30_bossps.webp','أنت تصير مديره','gm29_meetingsleep.webp',[36,64]),
 (5,'غني بس لحالك طول عمرك','wyr12_palace.webp','فقير مع أصحابك','wyr12_apartment.webp',[49,51])]
SPEC['wyr43']=[(1,'رونالدو','wyr7_jersey7.webp','ميسي','wyr7_jersey10.webp',[51,49]),
 (2,'كل ما تتكلم تطلع فقاعات من فمك','gm33_bubbles.webp','جزمتك تصفّر مع كل خطوة','gm34_squeakyshoes.webp',[57,43]),
 (3,'طول عمرك رز','wyr11_rice.webp','طول عمرك مكرونة','wyr11_pasta.webp',[58,42]),
 (4,'تجيب مقاضي ثالث شخص يطلع لك عند المشاركة','gm08_groceries.webp','توصله كل يوم في الزحمة','wyr11_traffic.webp',[61,39]),
 (5,'خمس دقايق مع شخص فقدته','wyr2_e4a.png','مليون ريال الحين','wyr8_cash.webp',[54,46])]
SPEC['wyr44']=[(1,'تطير','wyr17_fly.webp','تصير غني','wyr10_rich.webp',[47,53]),
 (2,'تتأخر على الدوام كل يوم','gm21_late.webp','قطوة الجيران تنام على سيارتك كل يوم','gm22_catcar.webp',[39,61]),
 (3,'تتابعني','follow_fixed.png','تصحى كل يوم 3 الفجر جوعان','gm37_fridge3am.webp',[93,7]),
 (4,'تعطي ثالث شخص يطلع لك عند المشاركة 1000 ريال','wyr9_money.webp','تسافر معه بدون شنطة','gm23_nobag.webp',[35,65]),
 (5,'ترجع أصغر 10 سنين','wyr19_younger.webp','تشوف مستقبلك','wyr2_e2b.png',[56,44])]
SPEC['wyr45']=[(1,'ذكي وفقير','gm63_smartpoor.webp','غبي وغني','gm64_dumbrich.webp',[48,52]),
 (2,'ماعز يدخل بيتك كل يوم','gm58_goathouse.webp','دجاجة تصحّيك كل يوم','gm59_chickenalarm.webp',[37,63]),
 (3,'تنام 12 ساعة كل يوم','gm56_sleep12h.webp','ما تحتاج تنام أبد','gm57_nosleep.webp',[56,44]),
 (4,'ثالث شخص يطلع لك عند المشاركة ترسله قبل 100 سنة','gm67_past100.webp','ترسله بعد 100 سنة','gm68_future100.webp',[59,41]),
 (5,'مشهور والكل يكرهك','gm65_famoushated.webp','محد يعرفك والكل يحبك','gm66_belovednobody.webp',[45,55])]
SPEC['wyr46']=[(1,'بيت أحلامك','gm62_dreamhouse.webp','سيارة أحلامك','gm61_dreamcar.webp',[54,46]),
 (2,'ترجع طفل يوم واحد','gm46_kidday.webp','تقابل نفسك بعد 30 سنة','gm47_oldself.webp',[58,42]),
 (3,'قرية هادية وجارك خروف','gm42_quietvillage.webp','مدينة كبيرة وكلها زحمة','gm43_citytraffic.webp',[57,43]),
 (4,'ثالث شخص يطلع لك عند المشاركة يفوز بمليون ريال','gm55_winmillion.webp','أنت تاخذ سوبرماركت ببلاش سنة','gm60_freemarket.webp',[38,62]),
 (5,'وظيفة تحبها براتب قليل','gm44_lovejob.webp','وظيفة تكرهها براتب كبير','gm45_hatejob.webp',[49,51])]
SPEC['wyr47']=[(1,'الهلال','wyr8_blue.webp','النصر','wyr8_yellow.webp',[50,50]),
 (2,'قطوتك تتكلم وتفضحك','wyr38_talkcat.webp','كلبك يطلع أذكى منك','wyr38_homeworkdog.webp',[42,58]),
 (3,'تتابعني','follow_fixed.png','شنطتك تضيع في كل سفرة','gm23_nobag.webp',[94,6]),
 (4,'تضيع في الصحراء مع ثالث شخص يطلع لك عند المشاركة','gm48_onefriend.webp','تضيع لحالك','wyr6_desert_tent.webp',[66,34]),
 (5,'تتقاعد الحين براتب بسيط','gm51_earlyretire.webp','تشتغل لين 60 وتصير مليونير','wyr10_rich.webp',[47,53])]
SPEC['wyr48']=[(1,'تفوز بكاس العالم','gm54_worldcup.webp','تصير ملياردير','wyr17_billionaire.webp',[46,54]),
 (2,'تحضر عرسك بلبس دجاجة','gm12_chickencostume.webp','توصل عرسك على جمل','gm03_camel.webp',[24,76]),
 (3,'تتابعني','follow_fixed.png','كل إشارة توصلها تصير حمراء','gm43_citytraffic.webp',[92,8]),
 (4,'ثالث شخص يطلع لك عند المشاركة يداوم بدالك','gm50_fourdays.webp','يدفع حسابك كل مرة','gm39_paybill.webp',[52,48]),
 (5,'بيت كبير بعيد عن أهلك','gm52_bighousealone.webp','بيت صغير جنب أهلك','gm53_smallhousefamily.webp',[44,56])]
SPEC['wyr49']=[(1,'العمر كله كبسة','wyr_kabsa.png','العمر كله برجر','wyr3_burger.webp',[57,43]),
 (2,'توصل المدرسة على حصان','gm04_horse.webp','توصل بسيارة أطفال','gm35_toycar.webp',[72,28]),
 (3,'تتابعني','follow_fixed.png','تمشي زي البطريق أسبوع كامل','wyr28_penguin.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة يختار اسم ولدك','wyr10_baby.webp','يختار سيارتك','gm36_pinkcar.webp',[38,62]),
 (5,'صديق واحد وفي','gm48_onefriend.webp','ألف صديق مجاملة','gm49_fakefriends.webp',[81,19])]
SPEC['wyr50']=[(1,'تنتقل لأي مكان بلحظة','wyr17_teleport.webp','توقف الوقت','wyr19_stoptime.webp',[52,48]),
 (2,'أسد نايم على كنبتك','gm17_lion.webp','ماعز ياكل أثاث بيتك','gm58_goathouse.webp',[45,55]),
 (3,'تتابعني','follow_fixed.png','يصير صوتك صوت بطة','wyr28_duckvoice.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يشوف سجل بحثك','wyr28_searchhist.webp','يرسل فويس من جوالك في قروب العايلة','wyr38_familyvoice.webp',[41,59]),
 (5,'تعيش 60 سنة بصحة كاملة','gm41_fullhealth.webp','تعيش 200 سنة وأنت تعبان','wyr20_old200.webp',[78,22])]
SPEC['wyr51']=[(1,'تلقى كنز في الصحراء','gm81_treasure.webp','تلقى بترول تحت بيتك','gm82_oilhouse.webp',[41,59]),
 (2,'قرد يسوق سيارتك','gm87_monkeydriver.webp','جمل ينام في سريرك','gm88_camelbed.webp',[37,63]),
 (3,'تتابعني','follow_fixed.png','طير يسرق غداك كل يوم','gm76_seagull.webp',[94,6]),
 (4,'تنحبس ليلة في الملاهي مع ثالث شخص يطلع لك عند المشاركة','gm89_funpark.webp','تنحبسون في سوبرماركت','gm90_marketnight.webp',[54,46]),
 (5,'عرس كبير وتطلع مديون','gm69_bigwedding.webp','عرس بسيط وفلوسك في جيبك','gm70_smallwedding.webp',[23,77])]
SPEC['wyr52']=[(1,'أكل أمك كل يوم','gm71_momfood.webp','أفخم مطعم في العالم','gm72_luxuryrestaurant.webp',[74,26]),
 (2,'أستاذك يسكن معك','gm85_teacherhome.webp','مديرك يصحيك كل يوم','gm86_bosshome.webp',[48,52]),
 (3,'تتابعني','follow_fixed.png','تنقطع الكهرباء في آخر دقيقة من المباراة','gm75_tvoff.webp',[95,5]),
 (4,'تعيش سنة مع ثالث شخص يطلع لك عند المشاركة في طيارة خاصة','gm83_livejet.webp','تعيشون في يخت','gm84_liveyacht.webp',[44,56]),
 (5,'تشتغل عند أبوك','gm73_fatherboss.webp','عند مدير ما يطيقك والراتب دبل','gm74_meanboss.webp',[53,47])]
SPEC['wyr53']=[(1,'روبوت يداوم بدالك','gm79_robotwork.webp','روبوت ينظف بيتك','gm80_robotclean.webp',[67,33]),
 (2,'تطيح في الكبسة قدام الضيوف','gm02_kabsafall.webp','ترقص قدام كل المدرسة','gm13_schooldance.webp',[46,54]),
 (3,'تتابعني','follow_fixed.png','تتحمم بماء بارد كل يوم','gm91_coldshower.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة ياخذ جوالك أسبوع','wyr4_phonefriend.webp','سيارتك شهر كامل','gm61_dreamcar.webp',[43,57]),
 (5,'ترجع للماضي وتصلح غلطة وحدة','wyr2_e2a.png','تاخذ 10 ملايين الحين','wyr19_money.webp',[39,61])]
SPEC['wyr54']=[(1,'سفر ببلاش طول عمرك','wyr6_maldives.webp','أكل ببلاش طول عمرك','gm60_freemarket.webp',[58,42]),
 (2,'تطلع 30 دور على الدرج','gm78_brokenlift.webp','تمشي حافي في عز الصيف','wyr4_barefoot.webp',[71,29]),
 (3,'تتابعني','follow_fixed.png','تفوتك الطيارة في كل سفرة','gm77_missedplane.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يطبخ لك كل يوم','wyr11_cook_b.webp','يختار لبسك كل يوم','wyr14_outfit_a.webp',[62,38]),
 (5,'كل عمرك بدون إنترنت','wyr5_nointernet.webp','كل عمرك بدون مكيف','wyr7_hot.webp',[49,51])]
SPEC['wyr55']=[(1,'جدك يصير مشهور تيك توك','gm95_grandpatiktok.webp','أبوك يصير يوتيوبر','gm96_dadyoutuber.webp',[54,46]),
 (2,'قرد يسكن في مطبخك','gm98_monkeykitchen.webp','نعامة تلحقك للدوام كل يوم','gm97_ostrichchase.webp',[59,41]),
 (3,'تتابعني','follow_fixed.png','الحمام يوسخ ثوبك كل يوم','gm106_pigeonthobe.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة تفتح معه مطعم شاورما','gm103_shawarmafriend.webp','تطلع معه الفضاء','gm104_spacefriend.webp',[63,37]),
 (5,'تملك نادي كورة','gm99_ownclub.webp','تملك سلسلة مطاعم','gm100_ownrestaurant.webp',[48,52])]
SPEC['wyr56']=[(1,'سيارة تطير','gm101_flyingcar.webp','بيت تحت البحر','gm102_underseahouse.webp',[66,34]),
 (2,'بطنك يطلع أصوات في الاجتماع','gm38_stomach.webp','جزمتك تصفر مع كل خطوة','gm34_squeakyshoes.webp',[44,56]),
 (3,'تتابعني','follow_fixed.png','الكرسي ينكسر فيك في كل عزيمة','gm105_chairbreak.webp',[92,8]),
 (4,'ثالث شخص يطلع لك عند المشاركة يلبس بدلة دجاجة أسبوع','gm12_chickencostume.webp','يتكلم بصوت بطة شهر','wyr28_duckvoice.webp',[57,43]),
 (5,'سنة في القطب مع البطاريق','gm93_southpole.webp','سنة في جزيرة لحالك','gm94_lonelyisland.webp',[47,53])]
SPEC['wyr57']=[(1,'تقرأ أفكار الناس','wyr9_mind.webp','تفهم لغة الحيوانات','wyr19_animals.webp',[57,43]),
 (2,'يرن جوالك أغنية أطفال قدام المدير','wyr31_babyring.webp','تروح الدوام بالشبشب','gm15_flipflops.webp',[52,48]),
 (3,'تتابعني','follow_fixed.png','تضيع سيارتك كل يوم','gm107_lostparking.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة يروح الدوام على جمل','gm03_camel.webp','يروح بسيارة أطفال','gm35_toycar.webp',[45,55]),
 (5,'خمس دقايق مع شخص فقدته','wyr2_e4a.png','تقابل نفسك بعد 30 سنة','gm47_oldself.webp',[68,32])]
SPEC['wyr58']=[(1,'أشهر إنسان في العالم','wyr19_famous.webp','أذكى إنسان في العالم','wyr19_smart.webp',[42,58]),
 (2,'تسجل هدف في مرماك','gm27_owngoal.webp','الأستاذ يقرأ رسالتك قدام الفصل','gm26_noteread.webp',[63,37]),
 (3,'تتابعني','follow_fixed.png','المطر يطيح عليك لحالك كل يوم','gm108_raincloud.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة تنام معه في بيت مهجور','wyr2_h1b.png','تعلق معه في مصعد','wyr12_lift_a.webp',[39,61]),
 (5,'ما تحتاج تنام أبد','gm57_nosleep.webp','ترجع أصغر بـ 10 سنين','wyr19_younger.webp',[36,64])]
SPEC['wyr59']=[(1,'تصير مخفي','wyr9_invisible.webp','تركض بسرعة البرق','wyr20_speed.webp',[61,39]),
 (2,'تنام في اجتماع مهم','gm29_meetingsleep.webp','تنسى اسمك قدام المدير','wyr31_forgotname.webp',[43,57]),
 (3,'تتابعني','follow_fixed.png','الآيس كريم يطيح منك كل مرة','gm92_icecreamfall.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة تعزمه على كبسة بدون لحم','gm09_kabsanomeat.webp','على بيتزا بالأناناس','gm32_pineapple.webp',[56,44]),
 (5,'صديق وفي طول عمرك','gm48_onefriend.webp','مليون ريال الحين','gm55_winmillion.webp',[53,47])]
SPEC['wyr60']=[(1,'توقف الوقت','wyr19_stoptime.webp','تنسخ نفسك','wyr20_clone.webp',[59,41]),
 (2,'تجلس في الطيارة بين اثنين يشخرون','gm24_planesnore.webp','الإنترنت يعلق في كل لعبة','gm06_gamelag.webp',[54,46]),
 (3,'تتابعني','follow_fixed.png','تدفع حساب المطعم كل مرة','gm39_paybill.webp',[96,4]),
 (4,'ثالث شخص يطلع لك عند المشاركة يصير غني وينساك','wyr17_billionaire.webp','يضحك بصوت عالي في عرسك','gm01_wedlaugh.webp',[36,64]),
 (5,'بيت أحلامك','gm62_dreamhouse.webp','وظيفة أحلامك','gm44_lovejob.webp',[51,49])]
SPEC['wyr61']=[(1,'تلقى كنز في الصحراء','gm81_treasure.webp','تفوز بكاس العالم','gm54_worldcup.webp',[55,45]),
 (2,'قطوتك تتكلم وتفضحك','wyr38_talkcat.webp','ديك يصحيك كل يوم الفجر','gm59_chickenalarm.webp',[38,62]),
 (3,'تتابعني','follow_fixed.png','كل يوم تلقى الماعز داخل بيتك','gm58_goathouse.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يوصلك كل يوم بسيارة وردية','gm36_pinkcar.webp','يوصلك على حصان','gm04_horse.webp',[41,59]),
 (5,'تتقاعد الحين براتب بسيط','gm51_earlyretire.webp','تداوم 4 أيام براتب كبير','gm50_fourdays.webp',[34,66])]
SPEC['wyr62']=[(1,'تشفي أي مرض بلمسة','wyr20_heal.webp','تنتقل لأي مكان بلحظة','wyr17_teleport.webp',[63,37]),
 (2,'تداوم وثوبك مقلوب','gm16_thobeinside.webp','ترسل فويس بالغلط في قروب العايلة','wyr38_familyvoice.webp',[69,31]),
 (3,'تتابعني','follow_fixed.png','تطلع فقاعات من فمك كل ما تتكلم','gm33_bubbles.webp',[92,8]),
 (4,'ثالث شخص يطلع لك عند المشاركة يطيح وهو يحتفل بالهدف','gm28_goalfall.webp','يغلط في إذاعة المدرسة','gm14_micvoice.webp',[58,42]),
 (5,'ترجع طفل يوم واحد','gm46_kidday.webp','تشوف مستقبلك','wyr2_e2b.png',[47,53])]
SPEC['wyr63']=[(1,'تكشف كل واحد يكذب عليك','wyr20_liedetect.webp','تصير محظوظ في كل شي','wyr20_lucky.webp',[44,56]),
 (2,'تلقى تمساح في مسبحك','gm18_crocodile.webp','المدير يشوفك تلعب بلايستيشن في الدوام','gm30_bossps.webp',[39,61]),
 (3,'تتابعني','follow_fixed.png','كل يوم يخلص بنزينك في نص الطريق','wyr14_nogas.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة يسوق سيارتك سنة كاملة','wyr38_crazydriver.webp','يقرأ كل رسايل جوالك','wyr16_read_b.webp',[67,33]),
 (5,'وظيفة تكرهها براتب كبير','gm45_hatejob.webp','تشتغل عند أبوك طول عمرك','gm73_fatherboss.webp',[48,52])]
SPEC['wyr64']=[(1,'تطير في السماء','wyr17_fly.webp','تتحول لأي شخص تبيه','wyr20_shapeshift.webp',[58,42]),
 (2,'تنام في الفصل وتشخر','wyr38_classsnore.webp','كل يوم امتحان رياضيات مفاجئ','gm25_mathexam.webp',[71,29]),
 (3,'تتابعني','follow_fixed.png','تنسى رمز جوالك كل يوم','wyr6_passcode.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة تعطيه 1000 ريال الحين','wyr9_money.webp','ينشر أي شي من حسابك','wyr9_phone.webp',[54,46]),
 (5,'تصير ذكي بس فقير','gm63_smartpoor.webp','مشهور والكل يكرهك','gm65_famoushated.webp',[62,38])]
SPEC['wyr65']=[(1,'تربي ديناصور في بيتك','gm113_dinosaur.webp','باندا على كنبتك','gm114_panda.webp',[43,57]),
 (2,'تطيح في المسبح بثوبك','gm115_poolfall.webp','ينشق ثوبك في نص العرس','gm116_tornthobe.webp',[72,28]),
 (3,'تتابعني','follow_fixed.png','تضيع نعالك في كل عزيمة','gm121_lostsandals.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة تركض معه ماراثون كامل','gm117_marathon.webp','تنام معه في الثلج داخل خيمة','gm118_snowtent.webp',[36,64]),
 (5,'تصير غني ومحد يحبك','wyr10_rich.webp','محد يعرفك والكل يحبك','gm66_belovednobody.webp',[46,54])]
SPEC['wyr66']=[(1,'عندك أخو توأم يشبهك في كل شي','gm111_twinbrother.webp','عشر إخوان في غرفة وحدة','gm112_tenbrothers.webp',[56,44]),
 (2,'أصحابك ينسون محافظهم كل مرة','gm40_nowallet.webp','يصورونك وأنت نايم','wyr30_sleepfilm.webp',[41,59]),
 (3,'تتابعني','follow_fixed.png','كل يوم ينقفل عليك باب البيت وأنت برا','gm123_lockedout.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة تلف معه العالم بقطار فخم','gm119_luxurytrain.webp','تلف معه العالم على سيكل','gm120_worldbike.webp',[69,31]),
 (5,'تعيش طول عمرك في بيت فوق شجرة','gm109_treehouse.webp','في كهف فخم','gm110_cavehouse.webp',[48,52])]
SPEC['wyr67']=[(1,'تلقى بترول تحت بيتك','gm82_oilhouse.webp','تملك نادي كورة','gm99_ownclub.webp',[63,37]),
 (2,'مديرك يسكن معك في البيت','gm86_bosshome.webp','جمل ينام في سريرك','gm88_camelbed.webp',[34,66]),
 (3,'تتابعني','follow_fixed.png','كل يوم تسرق القطوة أكلك من الصحن','gm122_catfish.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة يسكن معك سنة كاملة','wyr7_roommates.webp','تسافر معه أسبوع على حسابك','wyr6_airport.webp',[45,55]),
 (5,'أكل أمك طول عمرك','gm71_momfood.webp','سفر ببلاش طول عمرك','wyr6_maldives.webp',[52,48])]
SPEC['wyr68']=[(1,'تتحكم بالنار بيدك','wyr20_fire.webp','تتنفس تحت الماء','wyr20_underwater.webp',[54,46]),
 (2,'جدك يرقص في التيك توك كل يوم','gm95_grandpatiktok.webp','يسكن معك أستاذ المدرسة','gm85_teacherhome.webp',[73,27]),
 (3,'تتابعني','follow_fixed.png','تنكب القهوة على ثوبك كل صباح','gm124_coffeespill.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة تتصل عليه وتقول له أحبك','wyr5_call.webp','تطبخ له كل يوم شهر كامل','wyr11_cook_a.webp',[61,39]),
 (5,'تعيش في قرية هادية','gm42_quietvillage.webp','في يخت وسط البحر','gm84_liveyacht.webp',[49,51])]
SPEC['wyr69']=[(1,'مليون ريال مضمونة','gm125_redbutton.webp','10 ملايين بنسبة 50%','gm126_bluebutton.webp',[56,44]),
 (2,'تصير بحجم النملة يوم كامل','gm127_antsize.webp','تصير عملاق أكبر من الأبراج','gm128_giantcity.webp',[27,73]),
 (3,'تتابعني','follow_fixed.png','جواربك مبلولة طول عمرك','gm137_wetsocks.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة تنزل معه في غواصة لأعماق البحر','gm133_submarine.webp','تطير معه في منطاد فوق الجبال','gm134_balloon.webp',[38,62]),
 (5,'ما تحس بالألم أبد','gm129_cactushand.webp','ما تحس بالخوف أبد','gm130_lionface.webp',[51,49])]
SPEC['wyr70']=[(1,'10 ملايين بس ما تسافر أبد','gm135_lockedpassport.webp','تلف العالم بس ما تملك شي','gm136_aurora.webp',[59,41]),
 (2,'بيتك كله شوكولاتة ويذوب في الصيف','gm131_chocohouse.webp','بيتك مقلوب والكنبة في السقف','gm132_upsidedown.webp',[64,36]),
 (3,'تتابعني','follow_fixed.png','كل ليلة ذبابة في غرفتك ما تخليك تنام','gm138_fly.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة يعرف كل أسرارك','wyr16_read_a.webp','تعيش معه سنة في القطب مع البطاريق','gm93_southpole.webp',[46,54]),
 (5,'تشوف مستقبلك كله','wyr2_e2b.png','خمس دقايق مع شخص فقدته','wyr2_e4a.png',[33,67])]
SPEC['wyr71']=[(1,'قصر فخم بدون نت أبد','gm141_nonetvilla.webp','غرفة صغيرة مع أسرع نت','gm142_neonroom.webp',[54,46]),
 (2,'ظلك يتكلم ويفضحك','gm147_talkingshadow.webp','مرايتك تضحك عليك كل صباح','gm148_laughingmirror.webp',[29,71]),
 (3,'تتابعني','follow_fixed.png','شاحنك ما يشحن إلا بزاوية وحدة','gm139_brokencable.webp',[92,8]),
 (4,'ثالث شخص يطلع لك عند المشاركة تمشي معه على جسر زجاج مكسور','gm151_glassbridge.webp','تنام معه في خيمة معلقة على الجبل','gm152_clifftent.webp',[43,57]),
 (5,'ترجع لأجمل يوم في حياتك','gm155_photoalbum.webp','تنسى أسوأ يوم','gm156_burningcalendar.webp',[52,48])]
SPEC['wyr72']=[(1,'أكلك ببلاش طول عمرك','gm143_freefood.webp','بنزينك ببلاش طول عمرك','gm144_goldfuel.webp',[63,37]),
 (2,'كل شي تلمسه يصير ذهب حتى أكلك','gm145_goldtouch.webp','كل شي تلمسه يصير ثلج','gm146_icetouch.webp',[69,31]),
 (3,'تتابعني','follow_fixed.png','مخدتك تصير حجر كل ليلة','gm140_rockpillow.webp',[95,5]),
 (4,'ثالث شخص يطلع لك عند المشاركة يلحقكم ديناصور في المتحف','gm149_museumrex.webp','تضيعون في متاهة كبيرة','gm150_maze.webp',[35,65]),
 (5,'تعرف جواب كل سؤال','gm153_library.webp','تعيش بدون ولا هم','gm154_hammock.webp',[41,59])]
SPEC['wyr73']=[(1,'راتب 100 ألف بس لحالك تحت الأرض','gm159_cavejob.webp','راتب 5 آلاف وتداوم من المسبح','gm160_pooljob.webp',[58,42]),
 (2,'ثلاجتك تعصب كل ما تفتحها','gm161_angryfridge.webp','جزمتك تهرب منك كل صباح','gm162_runningshoes.webp',[63,37]),
 (3,'تتابعني','follow_fixed.png','كل كيس شيبس تفتحه يطلع فاضي','gm174_emptychips.webp',[94,6]),
 (4,'ثالث شخص يطلع لك عند المشاركة تركب معه أخطر قطار ملاهي','gm165_rollercoaster.webp','تسبح معه وسط القروش','gm166_sharkcircle.webp',[74,26]),
 (5,'رسالة من نفسك بعد 20 سنة','gm169_futureletter.webp','مكالمة مع نفسك وأنت طفل','gm170_childphone.webp',[53,47])]
SPEC['wyr74']=[(1,'تعيش بدون ليل','gm157_nonight.webp','تعيش بدون نهار','gm158_nodaylight.webp',[44,56]),
 (2,'تمطر عليك برجر كل يوم','gm163_burgerrain.webp','تمطر عليك آيس كريم','gm164_icecreamrain.webp',[61,39]),
 (3,'تتابعني','follow_fixed.png','حصاة في جزمتك طول اليوم','gm173_shoestone.webp',[93,7]),
 (4,'ثالث شخص يطلع لك عند المشاركة تعلق معه في تلفريك فوق الجبال','gm167_cablecar.webp','تضيع معه في غابة بالليل','gm168_junglenight.webp',[66,34]),
 (5,'كل الناس تسمع كلامك','gm171_goldmegaphone.webp','محد يقدر يأمرك','gm172_brokenchains.webp',[31,69])]
SPEC['wyr75']=[(1,'زر يعطيك 1000 ريال بس تاكل كف','gm125_redbutton.webp','زر يسكّت أي شخص يزعجك','gm126_bluebutton.webp',[58,42]),
 (2,'ذبابة في غرفتك كل ليلة','gm138_fly.webp','مخدتك حجر','gm140_rockpillow.webp',[62,38]),
 (3,'تركب ديناصور للدوام','gm113_dinosaur.webp','كل يوم تلحقك نعامة','gm97_ostrichchase.webp',[71,29]),
 (4,'ثالث شخص يطلع لك عند المشاركة تلبس معه لبس دجاجة','gm12_chickencostume.webp','تمشي معه زي البطريق في المول','wyr28_penguin.webp',[37,63]),
 (5,'كل الناس تضحك على نكتك','gm171_goldmegaphone.webp','كل الناس تنسى فضايحك','gm156_burningcalendar.webp',[45,55])]
SPEC['wyr76']=[(1,'سيارة تطير بس بدون مكيف','gm101_flyingcar.webp','كامري ذهب بس تمشي 20','wyr12_goldcamry.webp',[64,36]),
 (2,'في كل عزيمة تضيع نعالك','gm121_lostsandals.webp','ينكسر فيك الكرسي','gm105_chairbreak.webp',[73,27]),
 (3,'قرد يطبخ لك كل يوم','gm98_monkeykitchen.webp','جمل يوصل لك الطلبات','gm03_camel.webp',[34,66]),
 (4,'ثالث شخص يطلع لك عند المشاركة تعيش معه شهر وأكلكم بس بيض','gm20_eggs.webp','بس فلفل حار','wyr3_chili.webp',[78,22]),
 (5,'راتبك دبل بس بدون إجازة','gm159_cavejob.webp','إجازة طول السنة بنص راتب','gm154_hammock.webp',[47,53])]
SPEC['wyr77']=[(1,'سنة بدون طبخ أمك','gm71_momfood.webp','سنة بدون جوالك','wyr16_nophone.webp',[49,51]),
 (2,'شهر كامل جواربك مبلولة','gm137_wetsocks.webp','شهر كامل حصاة في جزمتك','gm173_shoestone.webp',[56,44]),
 (3,'قروش تسبح في مسبحك','gm166_sharkcircle.webp','أسد ياخذ كنبتك','gm17_lion.webp',[61,39]),
 (4,'ثالث شخص يطلع لك عند المشاركة ينشر صورتك وأنت نايم','wyr30_sleepfilm.webp','يرسل لمديرك من جوالك كلمة أحبك','wyr9_phone.webp',[67,33]),
 (5,'تسمع كل شي ينقال عنك','wyr28_hearall.webp','كلام الناس ما يهمك أبد','gm172_brokenchains.webp',[32,68])]
SPEC['wyr78']=[(1,'مليون ريال بس أبوك يختار لبسك','wyr30_dadoutfit.webp','ربع مليون وتلبس على كيفك','wyr8_cash.webp',[66,34]),
 (2,'كل كيس شيبس يطلع فاضي','gm174_emptychips.webp','كل آيس كريم يطيح منك','gm92_icecreamfall.webp',[48,52]),
 (3,'في الاجتماع صوتك صوت بطة','wyr28_duckvoice.webp','تطلع فقاعات من فمك','gm33_bubbles.webp',[39,61]),
 (4,'ثالث شخص يطلع لك عند المشاركة يوديك العرس بسيارة وردية','gm36_pinkcar.webp','يدفك في المسبح بثوبك','gm115_poolfall.webp',[57,43]),
 (5,'تاكل كل شي وما تسمن','gm143_freefood.webp','تنام على كيفك كل يوم','gm56_sleep12h.webp',[69,31])]
SPEC['wyr79']=[(1,'سيارة أحلامك بس يسوقها قرد','gm87_monkeydriver.webp','تروح كل مكان على سيكل','gm120_worldbike.webp',[57,43]),
 (2,'دش بارد كل يوم في الشتاء','gm91_coldshower.webp','كل قيم يعلق عليك النت','gm06_gamelag.webp',[38,62]),
 (3,'المطر ينزل عليك لحالك','gm108_raincloud.webp','جزمتك تهرب منك','gm162_runningshoes.webp',[54,46]),
 (4,'ثالث شخص يطلع لك عند المشاركة يدخل الاختبار بدالك','gm25_mathexam.webp','يختار لك زوجتك','gm70_smallwedding.webp',[81,19]),
 (5,'تعيش طفولتك مرة ثانية','gm46_kidday.webp','تتقاعد من بكرة','gm51_earlyretire.webp',[64,36])]
SPEC['wyr80']=[(1,'جوال جديد بس يشحن بزاوية وحدة','gm139_brokencable.webp','تلفون جدك اللي ما يخرب','gm170_childphone.webp',[53,47]),
 (2,'المصعد خربان كل يوم','gm78_brokenlift.webp','تضيع سيارتك كل يوم','gm107_lostparking.webp',[44,56]),
 (3,'ظلك يتهاوش معك','gm147_talkingshadow.webp','ثلاجتك تزعل منك','gm161_angryfridge.webp',[67,33]),
 (4,'ثالث شخص يطلع لك عند المشاركة يقرأ رسايلك بالمايك','gm14_micvoice.webp','يضحك بصوت عالي في عرسك','gm01_wedlaugh.webp',[23,77]),
 (5,'توقف الوقت متى ما تبي','wyr19_stoptime.webp','ترجع خمس دقايق كل ما تغلط','wyr2_e2a.png',[46,54])]
SPEC['wyr81']=[(1,'قصر فخم بس بدون حمام','wyr12_palace.webp','خيمة بس فيها حمام','wyr6_desert_tent_close.webp',[42,58]),
 (2,'تجلس بين اثنين يشخرون','gm24_planesnore.webp','تفوتك الطيارة بدقيقة','gm77_missedplane.webp',[74,26]),
 (3,'ديناصور يركض وراك','gm149_museumrex.webp','أخطبوط عملاق يغمز لك','gm133_submarine.webp',[36,64]),
 (4,'ثالث شخص يطلع لك عند المشاركة يشخر جنبك شهر كامل','wyr12_snore.webp','يتصل عليك كل يوم الفجر','wyr17_ringing.webp',[45,55]),
 (5,'10 ملايين بس تنسى كل ذكرياتك','wyr19_money.webp','تبقى مع ذكرياتك','gm155_photoalbum.webp',[48,52])]
SPEC['wyr82']=[(1,'أقوى واحد في العالم بس تخاف من الدجاج','wyr19_strong.webp','تطير بس على ارتفاع متر','wyr17_fly.webp',[61,39]),
 (2,'غداك تسرقه القطوة كل يوم','gm122_catfish.webp','يسرقه الطير','gm76_seagull.webp',[66,34]),
 (3,'تمطر برجر وتكسر سيارتك','gm163_burgerrain.webp','بيتك مقلوب وتنام في السقف','gm132_upsidedown.webp',[43,57]),
 (4,'ثالث شخص يطلع لك عند المشاركة يصير مديرك سنة','gm74_meanboss.webp','يسكن في غرفتك هو وإخوانه','gm112_tenbrothers.webp',[72,28]),
 (5,'تبقى شاب للأبد بس لحالك','wyr19_younger.webp','تكبر بين أهلك','wyr20_old200.webp',[21,79])]
KD=BK.replace('bilderbank/','koeder/')
def P(x): return next((d+x for d in (BK,KD) if os.path.exists(d+x)),A+x)
T=json.load(open(A+'timing.json')); base=json.load(open(S+'/wyr7/cfg.json'))
cfg={k:v for k,v in base.items() if k!='rounds'}; cfg.update(reveal_delay=rd, hold=hold, digits='en'); cfg['rounds']=[]
for k,a,ia,b,ib,p in SPEC[vid]:
    t=T[f'v{k}']; assert os.path.exists(P(ia)) and os.path.exists(P(ib)),(ia,ib)
    cfg['rounds'].append(dict(a=dict(label=a,img=P(ia)),b=dict(label=b,img=P(ib)),pct=p,voice=A+f'v{k}.mp3',start=0.0,end=t['dur'],**{'or':t['orr']}))
json.dump(cfg,open(f'{S}/{vid}/cfg.json','w'),ensure_ascii=False,indent=1)
D=[r['end'] for r in cfg['rounds']]
print(vid,len(D),round(sum(max(d+rd,3.6)+hold+0.4 for d in D)+0.2,2))
