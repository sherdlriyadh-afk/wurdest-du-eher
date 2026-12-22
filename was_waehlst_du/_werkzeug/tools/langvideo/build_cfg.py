import json, os
S = os.path.dirname(os.path.abspath(__file__)) + '/..'
S = os.path.abspath(S)
def L(f): return json.load(open(f'{S}/{f}'))
def fix(r, base, voice=None):
    r = json.loads(json.dumps(r))
    for k in 'ab':
        p = r[k]['img']; r[k]['img'] = p if p.startswith('/') else f'{S}/{base}/{p}'
    v = voice or r.get('voice')
    r['voice'] = v if v.startswith('/') else f'{S}/{base}/{v}'
    return r
old = {}
c = L('wyr/config.json')
for i, k in enumerate(['E1', 'E2', 'E3', 'E4', 'E5']): old[k] = fix(c['rounds'][i], 'wyr', c['voice'])
c = L('wyr2/cfgp_horror.json')
for i, k in enumerate(['H1', 'H2', 'H3', 'H4']): old[k] = fix(c['rounds'][i], 'wyr2')
c = L('wyr2/cfgp_emotion.json')
for i, k in enumerate(['M1', 'M2', 'M3', 'M4']): old[k] = fix(c['rounds'][i], 'wyr2')
c = L('wyr3/cfg_mix.json')
for i, k in [(0, 'G1'), (1, 'G2'), (3, 'G4'), (4, 'G5')]: old[k] = fix(c['rounds'][i], 'wyr3')
c = L('wyr4/cfg.json')
for i, k in [(0, 'K1'), (1, 'K2'), (3, 'K4'), (4, 'K5')]: old[k] = fix(c['rounds'][i], 'wyr4')
c = L('wyr5/cfg.json')
for i, k in [(0, 'V1'), (1, 'V2'), (3, 'V4'), (4, 'V5'), (5, 'V6'), (6, 'V7'), (7, 'V8')]: old[k] = fix(c['rounds'][i], 'wyr5')
c = L('wyr6/cfg.json')
for i, k in [(0, 'W1'), (1, 'W2'), (3, 'W4'), (4, 'W5'), (5, 'W6'), (6, 'W7'), (7, 'W8')]: old[k] = fix(c['rounds'][i], 'wyr6')
# trim the "خلّنا نشوف ..." intros (measured silence gaps)
for k, st in [('E1', 1.52), ('H1', 2.38), ('M1', 1.98), ('G1', 1.57), ('K1', 1.42), ('V1', 1.51), ('W1', 1.20)]:
    old[k]['start'] = st
# image paths for the paths that were relative inside photo/ or assets/
I = {  # image bank
    'burger': 'wyr3/assets/burger.webp', 'shawarma': 'wyr/assets/shawarma.png', 'pizza': 'wyr3/assets/pizza.webp',
    'kabsa': 'wyr/assets/kabsa.png', 'sushi': 'wyr5/assets/sushi.webp', 'mandi': 'wyr/assets/mandi.png',
    'icecream': 'wyr6/assets/icecream.webp', 'kunafa': 'wyr/assets/kunafa.png', 'chocolate': 'wyr6/assets/chocolate.webp',
    'baklava': 'wyr/assets/baklava.png', 'falafel': 'wyr/assets/falafel.png', 'broasted': 'wyr5/assets/broasted.webp',
    'ferrari': 'wyr4/assets/ferrari.webp', 'mercedes': 'wyr3/assets/mercedes.webp', 'lambo': 'wyr4/assets/lambo.webp',
    'bmw': 'wyr3/assets/bmw.webp', 'gclass': 'wyr5/assets/gclass.webp', 'patrol': 'wyr6/assets/patrol.webp',
    'dubai': 'wyr5/assets/dubai.webp', 'maldives': 'wyr6/assets/maldives.webp', 'london': 'wyr5/assets/london.webp',
    'switzerland': 'wyr6/assets/switzerland.webp', 'h1a': 'wyr2/photo/h1a.png', 'h3a': 'wyr2/photo/h3a.png',
    'h4a': 'wyr2/photo/h4a.png', 'h2a': 'wyr2/photo/h2a.png', 'h1b': 'wyr2/photo/h1b.png', 'h2b': 'wyr2/photo/h2b.png',
    'lemon': 'wyr/assets/lemon.png', 'saltwater': 'wyr6/assets/saltwater.webp', 'chili': 'wyr3/assets/chili.webp',
    'bald': 'wyr5/assets/bald.webp', 'cracked': 'wyr4/assets/cracked.webp', 'nointernet': 'wyr5/assets/nointernet.webp',
    'passcode': 'wyr6/assets/passcode.webp', 'barefoot': 'wyr4/assets/barefoot.webp', 'console': 'wyr4/assets/console_white.webp',
    'iphone': 'wyr3/assets/iphone.webp', 'xbox': 'wyr4/assets/xbox.webp', 'samsung': 'wyr3/assets/samsung.webp',
    'coffee': 'wyr4/assets/coffee.webp', 'tea': 'wyr4/assets/tea.webp', 'beach': 'wyr5/assets/beach.webp',
    'winter': 'wyr5/assets/winter.webp', 'landcruiser': 'wyr5/assets/landcruiser.webp', 'badluck': 'wyr3/assets/badluck.webp',
    'subscribe': 'wyrlong/assets/subscribe.png',
}
# new lines: key -> (voice, labelA, imgA, labelB, imgB, pct, or, end)
NEW = {
 'N1': ('n_burger_shawarma', 'برجر', 'burger', 'شاورما', 'shawarma', [45, 55], 1.20, 2.56),
 'N2': ('n_pizza_kabsa', 'بيتزا', 'pizza', 'كبسة', 'kabsa', [41, 59], 1.44, 2.40),
 'N3': ('n_sushi_mandi', 'سوشي', 'sushi', 'مندي', 'mandi', [28, 72], 1.32, 2.24),
 'N4': ('n_ice_kunafa', 'آيس كريم', 'icecream', 'كنافة', 'kunafa', [47, 53], 1.48, 2.80),
 'N5': ('n_choc_baklava', 'شوكولاتة', 'chocolate', 'بقلاوة', 'baklava', [52, 48], 1.52, 2.96),
 'N6': ('n_falafel_broasted', 'فلافل', 'falafel', 'بروستد', 'broasted', [39, 61], 1.28, 2.72),
 'N7': ('n_ferrari_mercedes', 'فيراري', 'ferrari', 'مرسيدس', 'mercedes', [46, 54], 1.04, 2.24),
 'N8': ('n_lambo_bmw', 'لامبورغيني', 'lambo', 'بي إم دبليو', 'bmw', [58, 42], 1.44, 3.12),
 'N9': ('n_gclass_patrol', 'جي كلاس', 'gclass', 'باترول', 'patrol', [44, 56], 1.40, 2.80),
 'N10': ('n_dubai_maldives', 'تسافر دبي', 'dubai', 'المالديف', 'maldives', [49, 51], 1.48, 2.72),
 'N11': ('n_london_swiss', 'لندن', 'london', 'سويسرا', 'switzerland', [43, 57], 1.24, 2.56),
 'N12': ('n_cemetery_station', 'تنام ليلة في مقبرة', 'h1a', 'ليلة في محطة وقود مهجورة', 'h3a', [36, 64], 2.24, 4.48),
 'N13': ('n_ghost_number', 'تشوف شبح', 'h4a', 'يتصل بك رقمك أنت', 'h2a', [55, 45], 1.60, 4.00),
 'N14': ('n_house_knock', 'تنام في بيت مهجور', 'h1b', 'أحد يطرق بابك الساعة ٣ الفجر', 'h2b', [42, 58], 1.92, 4.88),
 'N15': ('n_lemon_salt', 'تاكل ليمونة كاملة', 'lemon', 'تشرب كاسة ماء مالح', 'saltwater', [61, 39], 2.00, 4.08),
 'N16': ('n_chili_bald', 'تاكل أحرّ فلفل في العالم', 'chili', 'تحلق شعرك صفر', 'bald', [57, 43], 2.56, 4.16),
 'N17': ('n_cracked_nonet', 'تنكسر شاشة جوالك', 'cracked', 'ينقطع عنك النت أسبوع', 'nointernet', [48, 52], 2.00, 4.16),
 'N18': ('n_passcode_barefoot', 'تنسى رمز جوالك', 'passcode', 'تمشي حافي ١٠ كيلو', 'barefoot', [66, 34], 1.84, 3.92),
 'N19': ('n_ps_iphone', 'بلايستيشن جديد', 'console', 'آيفون جديد', 'iphone', [47, 53], 1.80, 3.60),
 'N20': ('n_xbox_samsung', 'إكس بوكس جديد', 'xbox', 'سامسونج جديد', 'samsung', [38, 62], 1.72, 3.52),
 'N21': ('n_coffee_ice', 'قهوة', 'coffee', 'آيس كريم', 'icecream', [51, 49], 1.08, 2.56),
 'N22': ('n_tea_choc', 'شاي', 'tea', 'شوكولاتة', 'chocolate', [46, 54], 1.08, 2.40),
 'N23': ('n_summer_winter', 'صيف على البحر', 'beach', 'شتاء جنب الدفاية', 'winter', [45, 55], 1.64, 3.60),
 'N24': ('n_merc_lc', 'مرسيدس', 'mercedes', 'لاندكروزر', 'landcruiser', [43, 57], 1.20, 2.72),
 'S1': ('sub1', 'تشترك في القناة', 'subscribe', 'ما يكون معك حظ سنة كاملة', 'badluck', [95, 5], 1.84, 4.88),
 'S2': ('sub2', 'تشترك في القناة', 'subscribe', 'تنكسر شاشة جوالك بكرة', 'cracked', [96, 4], 1.72, 4.00),
 'S3': ('sub3', 'تشترك في القناة', 'subscribe', 'ينقطع عنك النت شهر كامل', 'nointernet', [97, 3], 1.84, 4.72),
}
for k, (v, la, ia, lb, ib, pct, o, e) in NEW.items():
    old[k] = dict(a=dict(label=la, img=f'{S}/{I[ia]}'), b=dict(label=lb, img=f'{S}/{I[ib]}'), pct=pct,
                  voice=f'{S}/wyrlong/assets/{v}.mp3', start=0.0, end=e, **{'or': o})
ORDER = ('E1 K2 S1 V5 H2 N3 G2 E3 W7 N9 K1 H4 W6 N16 M2 E2 W2 G1 N12 V7 G5 S2 N4 K4 N10 E5 N7 H1 N18 W1 '
         'V4 V8 N1 M1 N20 V1 N15 W5 N13 N2 K5 S3 N8 V2 M3 N19 E4 N14 W4 N22 N17 G4 N11 V6 N6 H3 N24 N21 N23 N5 W8 M4').split()
assert len(ORDER) == 62 and len(set(ORDER)) == 62 and set(ORDER) == set(old), (len(ORDER), set(old) - set(ORDER))
cfg = dict(fonts=f'{S}/fonts', top_color=[255, 20, 140], bottom_color=[0, 84, 255], or_word='أو', music='upbeat',
           reveal_delay=2.6, hold=1.5,
           intro=dict(voice=f'{S}/wyrlong/assets/intro.mp3', end=8.2,
                      cards=[f'{S}/{I[x]}' for x in ('burger', 'lambo', 'dubai', 'h4a')]),
           outro=dict(voice=f'{S}/wyrlong/assets/outro.mp3', end=7.72, endscreen=12.0),
           final_card=True, rounds=[dict(old[k], id=k) for k in ORDER])
for r in cfg['rounds']:
    for k in 'ab': assert os.path.exists(r[k]['img']), r[k]['img']
    assert os.path.exists(r['voice']), r['voice']
json.dump(cfg, open(f'{S}/wyrlong/cfg.json', 'w'), ensure_ascii=False, indent=1)
print('rounds', len(cfg['rounds']))
