import math, random, sys, subprocess
import cairo
from render import (W, H, FPS, ease, lerp, rgb, circle, rrect, glow, face, figure, text_block,
                    draw_layer, phone, vignette, background, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP)
from lw2 import hud, ar
from call import DAD, BRO, dad, dad_face, bro, you, door, room_bg, vcard, car
import call2
from call2 import wardrobe, ICE, mirror

END = 65.49 + 0.9

def open_wardrobe(ctx, t):
    x, y, w, h = 190, 470, 700, 1000
    rgb(ctx, (0.14, 0.12, 0.13)); ctx.rectangle(x - 20, y - 20, w + 40, h + 40); ctx.fill()
    rgb(ctx, (0.02, 0.02, 0.04)); ctx.rectangle(x + 150, y, w - 300, h); ctx.fill()
    # father's jacket on hanger
    rgb(ctx, (0.45, 0.47, 0.55)); ctx.set_line_width(5); ctx.move_to(x + 250, y + 90); ctx.line_to(x + 450, y + 90); ctx.stroke()
    rgb(ctx, DAD); ctx.move_to(x + 290, y + 130); ctx.line_to(x + 410, y + 130); ctx.line_to(x + 440, y + 520); ctx.line_to(x + 260, y + 520); ctx.close_path(); ctx.fill()
    rgb(ctx, (0.12, 0.13, 0.22)); ctx.set_line_width(4); ctx.move_to(x + 350, y + 135); ctx.line_to(x + 350, y + 520); ctx.stroke()
    # shelf + glowing phone
    rgb(ctx, (0.2, 0.17, 0.18)); ctx.rectangle(x + 150, y + 640, w - 300, 22); ctx.fill()
    pulse = 0.7 + 0.3 * math.sin(t * 5)
    glow(ctx, x + 350, y + 600, 260, (0.75, 0.85, 1.0), 0.45 * pulse)
    rgb(ctx, INK); rrect(ctx, x + 300, y + 520, 100, 122, 14); ctx.fill()
    rgb(ctx, (0.8, 0.88, 1.0), pulse); rrect(ctx, x + 308, y + 528, 84, 106, 10); ctx.fill()
    # open doors (angled)
    for side in (0, 1):
        dx = x if side == 0 else x + w - 150
        rgb(ctx, (0.2, 0.17, 0.18)); ctx.rectangle(dx, y, 150, h); ctx.fill()
        rgb(ctx, (0.12, 0.1, 0.11))
        for i in range(22): ctx.rectangle(dx + 22, y + 40 + i * 42, 106, 14); ctx.fill()

def sc_hook(ctx, t, d):
    room_bg(ctx); open_wardrobe(ctx, t)

def sc_recap(ctx, t, d):
    room_bg(ctx)
    def scr(c):
        s, w, h = text_block([('أبي', (1, 1, 1), set(), GOLD)], 70, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -340); c.paint()
        rgb(c, (0.3, 0.33, 0.45)); circle(c, 0, -150, 80); c.fill()
        dad_face(c, 0, -160, 48, 'smile')
        rgb(c, (0.85, 0.87, 0.93)); rrect(c, -165, -20, 330, 200, 24); c.fill()
        s, w, h = text_block([('الذي معك', INK, set(), GOLD), ('ليس أخاك.', RED, set(), GOLD)], 46, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, 80 - h / 2); c.paint_with_alpha(ease((t - 3.2) / 0.3))
    phone(ctx, W / 2, 980, 1.2, scr)

def car_interior(c, x0, y0, w, h, t, flash=0.0):
    c.save(); c.rectangle(x0, y0, w, h); c.clip()
    rgb(c, (0.03, 0.035, 0.08)); c.rectangle(x0, y0, w, h); c.fill()
    # windshield + road
    rgb(c, (0.07, 0.08, 0.17)); c.rectangle(x0, y0, w, h * 0.55); c.fill()
    rgb(c, (0.12, 0.13, 0.22)); c.move_to(x0 + w * 0.45, y0 + h * 0.28); c.line_to(x0 + w * 0.55, y0 + h * 0.28); c.line_to(x0 + w * 0.95, y0 + h * 0.55); c.line_to(x0 + w * 0.05, y0 + h * 0.55); c.close_path(); c.fill()
    rgb(c, (0.6, 0.62, 0.7), 0.7)
    for i in range(5):
        k = ((t * 1.6 + i / 5) % 1.0)
        yy = y0 + h * (0.29 + 0.26 * k * k); ww = 3 + 14 * k
        c.rectangle(x0 + w * 0.5 - ww / 2, yy, ww, 6 + 30 * k); c.fill()
    rgb(c, (0.02, 0.02, 0.05)); c.rectangle(x0, y0 + h * 0.55, w, h * 0.45); c.fill()
    # brother driving (left), father filming (right)
    s = h / 900
    bro(c, x0 + w * 0.32, y0 + h * 1.1, 2.6 * s, kind='smile', arm=1.8)
    dad(c, x0 + w * 0.72, y0 + h * 1.1, 2.6 * s, kind='smile', arm=2.3)
    rgb(c, (0.85, 0.9, 1.0)); rrect(c, x0 + w * 0.8, y0 + h * 0.48, 34 * s, 60 * s, 6 * s); c.fill()
    # dashboard in front so they sit
    rgb(c, (0.06, 0.065, 0.13)); c.rectangle(x0, y0 + h * 0.8, w, h * 0.2); c.fill()
    rgb(c, LINE, 0.25); c.set_line_width(4); c.move_to(x0, y0 + h * 0.8); c.line_to(x0 + w, y0 + h * 0.8); c.stroke()
    rgb(c, (0.25, 0.26, 0.35)); c.set_line_width(18 * s); circle(c, x0 + w * 0.32, y0 + h * 0.8, 110 * s); c.stroke()
    if flash > 0:
        rgb(c, (1, 1, 1), flash); c.paint()
    c.restore()

def sc_video(ctx, t, d):
    room_bg(ctx)
    def scr(c):
        s, w, h = text_block([('الفيديوهات', (1, 1, 1), set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -350); c.paint()
        car_interior(c, -170, -250, 340, 300, 0.0)
        rgb(c, (0, 0, 0), 0.35); c.rectangle(-170, -250, 340, 300); c.fill()
        rgb(c, (1, 1, 1), 0.9); c.move_to(-25, -140); c.line_to(35, -100); c.line_to(-25, -60); c.close_path(); c.fill()
        s, w, h = text_block([('٢٠٢٣ · ٣:١٧', GOLD, set(), GOLD)], 44, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, 70); c.paint_with_alpha(ease((t - 2.0) / 0.3))
        s, w, h = text_block([('مدة الفيديو ٠:٠٩', LINE, set(), GOLD)], 32, FONT_B, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, 140); c.paint()
    phone(ctx, W / 2, 980, 1.25, scr)

def sc_car(ctx, t, d):
    car_interior(ctx, 0, 380, W, 1150, t)
    rgb(ctx, RED, 0.9 if int(t * 2) % 2 == 0 else 0.2); circle(ctx, 80, 440, 14); ctx.fill()
    s, w, h = text_block([('REC', RED, set(), GOLD)], 34, FONT_XB, maxw=200, shadow=False)
    ctx.set_source_surface(s, 100, 416); ctx.paint()

def sc_crash(ctx, t, d):
    if t < 1.45:
        car_interior(ctx, 0, 380, W, 1150, t + 4.6, flash=ease((t - 0.1) / 0.5))
        if t > 0.6:
            rgb(ctx, (1, 1, 1), 1 - ease((t - 0.6) / 0.8)); ctx.paint()
    else:
        rgb(ctx, (0.01, 0.01, 0.02)); ctx.paint()
    if t > 1.45:
        rnd = random.Random(5)
        cx, cy = 560, 900
        rgb(ctx, (0.85, 0.88, 0.95), 0.75); ctx.set_line_width(3)
        for i in range(16):
            a = i * 2 * math.pi / 16 + rnd.uniform(-0.15, 0.15)
            px, py = cx, cy
            for k in range(4):
                nx = px + math.cos(a + rnd.uniform(-0.3, 0.3)) * rnd.uniform(60, 160); ny = py + math.sin(a + rnd.uniform(-0.3, 0.3)) * rnd.uniform(60, 160)
                ctx.move_to(px, py); ctx.line_to(nx, ny); ctx.stroke(); px, py = nx, ny
        for r in (80, 190, 330):
            ctx.set_line_width(2); circle(ctx, cx, cy, r + rnd.uniform(-10, 10)); ctx.stroke()

def sc_cry(ctx, t, d):
    room_bg(ctx)
    glow(ctx, W / 2, 950, 500, ICE, 0.14)
    rgb(ctx, BRO); ctx.arc(W / 2, 1680, 430, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, W / 2, 950, 280, 'neutral', look=0.0)
    rgb(ctx, INK); ctx.set_line_width(14)
    for i in (-1, 0, 1):
        ctx.move_to(W / 2 + i * 50, 675); ctx.line_to(W / 2 + i * 70, 600); ctx.stroke()
    for sx in (-1, 1):
        k = (t * 0.45 + (0.5 if sx > 0 else 0)) % 1.0
        rgb(ctx, ICE, 0.9 * (1 - k)); circle(ctx, W / 2 + sx * 100, 1000 + k * 260, 14); ctx.fill()

def grave(ctx, x, y, label, a=1.0):
    ctx.save(); ctx.push_group()
    rgb(ctx, (0.12, 0.11, 0.13)); ctx.save(); ctx.translate(x, y + 40); ctx.scale(1, 0.3); circle(ctx, 0, 0, 190); ctx.restore(); ctx.fill()
    rgb(ctx, (0.5, 0.52, 0.6)); rrect(ctx, x - 70, y - 230, 140, 260, 18); ctx.fill()
    s, w, h = text_block([(label, INK, set(), GOLD)], 50, FONT_XB, maxw=200, shadow=False)
    ctx.set_source_surface(s, x - w / 2, y - 160); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def sc_graves(ctx, t, d):
    rgb(ctx, (0.05, 0.055, 0.12)); ctx.rectangle(0, 1180, W, 900); ctx.fill()
    grave(ctx, 330, 1200, 'أخي', a=ease((t - 1.6) / 0.4))
    grave(ctx, 750, 1200, 'أبي', a=1.0)

def sc_hospital(ctx, t, d):
    room_bg(ctx)
    rgb(ctx, (0.75, 0.78, 0.85), 0.08); ctx.rectangle(0, 0, W, 1480); ctx.fill()
    door(ctx, 0, dx=330, dy=520, dw=420, dh=940, shadows=False)
    rgb(ctx, (0.6, 0.7, 0.85), 0.5); ctx.rectangle(470, 600, 140, 160); ctx.fill()
    rgb(ctx, (0.85, 0.87, 0.93)); rrect(ctx, 400, 420, 280, 80, 10); ctx.fill()
    s, w, h = text_block([('غرفة ٣١٧', INK, set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
    draw_layer(ctx, s, 540, 462, w, h)
    k = ease((t - 2.2) / 0.4)
    if k > 0:
        rgb(ctx, RED, 0.9); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(300, 520); ctx.line_to(300 + 480 * k, 520 + 940 * k); ctx.stroke()
        ctx.move_to(780, 520); ctx.line_to(780 - 480 * k, 520 + 940 * k); ctx.stroke()

def sc_plates(ctx, t, d):
    glow(ctx, W / 2, 900, 650, LAMP, 0.25)
    rgb(ctx, (0.2, 0.2, 0.28)); ctx.move_to(W / 2 - 90, 520); ctx.line_to(W / 2 + 90, 520); ctx.line_to(W / 2 + 40, 440); ctx.line_to(W / 2 - 40, 440); ctx.close_path(); ctx.fill()
    rgb(ctx, (0.15, 0.16, 0.25)); ctx.rectangle(W / 2 - 3, 0, 6, 440); ctx.fill()
    rgb(ctx, (0.14, 0.12, 0.14)); rrect(ctx, 90, 1080, 900, 60, 10); ctx.fill()
    rgb(ctx, (0.1, 0.09, 0.11)); ctx.rectangle(150, 1140, 30, 340); ctx.fill(); ctx.rectangle(900, 1140, 30, 340); ctx.fill()
    for px, full in ((340, True), (740, False)):
        rgb(ctx, (0.85, 0.86, 0.9)); ctx.save(); ctx.translate(px, 1070); ctx.scale(1, 0.3); circle(ctx, 0, 0, 120); ctx.restore(); ctx.fill()
        if full:
            rgb(ctx, (0.55, 0.4, 0.3)); ctx.save(); ctx.translate(px, 1062); ctx.scale(1, 0.3); circle(ctx, 0, 0, 70); ctx.restore(); ctx.fill()
    you(ctx, 300, 1480, 2.4, kind='neutral')
    # empty chair
    rgb(ctx, (0.18, 0.16, 0.18)); ctx.rectangle(690, 980, 16, 500); ctx.fill(); ctx.rectangle(690, 1250, 160, 20); ctx.fill()
    if t > 3.2:
        a = ease((t - 3.2) / 0.3)
        for k in range(3):
            if t > 3.3 + k * 0.45:
                s, w, h = text_block([('طق', LINE, set(), GOLD)], 60, FONT_XB, maxw=200, shadow=True)
                draw_layer(ctx, s, 860 + k * 40, 560 + k * 80, w, h, alpha=a)

def sc_stay(ctx, t, d):
    room_bg(ctx)
    door(ctx, 0, dx=330, dy=430, dw=420, dh=1050, shadows=False)
    rgb(ctx, LAMP, 0.25); ctx.rectangle(330, 430, 420, 1050); ctx.fill()
    bro(ctx, 540, 1470, 3.6, kind='smile')

def sc_light(ctx, t, d):
    room_bg(ctx)
    k = ease(t / 2.0)
    glow(ctx, 800, 900, 700, LAMP, 0.5 * k)
    rgb(ctx, LAMP, 0.6 * k); ctx.rectangle(640, 380, 360, 1100); ctx.fill()
    ctx.push_group(); dad(ctx, 820, 1470, 3.0, kind='smile', arm=0.9 * k); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.25 + 0.6 * k)
    bro(ctx, 470, 1470, 3.2, kind='smile', arm=0.6)
    you(ctx, 170, 1520, 3.2, kind='scared')
    rnd = random.Random(2)
    for i in range(10):
        rgb(ctx, ICE, 0.5); circle(ctx, 470 + rnd.uniform(-70, 70), 1200 - ((t * 40 + i * 30) % 200), 4); ctx.fill()

def hands_icon(c):
    rgb(c, ORANGE); rrect(c, -110, -15, 110, 40, 18); c.fill()
    rgb(c, BRO); rrect(c, 0, -15, 110, 40, 18); c.fill()
    rgb(c, INK); circle(c, -5, 5, 30); c.fill(); circle(c, 10, 5, 30); c.fill()
    glow(c, 0, 5, 90, LAMP, 0.25)

def light_icon(c):
    glow(c, 40, -10, 120, LAMP, 0.5)
    rgb(c, LAMP, 0.7); c.rectangle(10, -110, 70, 210); c.fill()
    dad(c, 45, 100, 0.65, kind='smile')
    bro(c, -40, 100, 0.65, kind='smile')

def sc_vote(ctx, t, d):
    hi1 = 1.0 if 4.3 < t < 6.6 else 0.0
    hi2 = 1.0 if t >= 6.6 else 0.0
    vcard(ctx, 780, 920, 440, 660, '١', 'ابقَ معي', hands_icon, a=ease(t / 0.25), hi=hi1, lsize=46)
    vcard(ctx, 300, 920, 440, 660, '٢', 'اذهب مع أبي', light_icon, a=ease(t / 0.25), hi=hi2, lsize=46)

SC = [
    (0.00,  sc_hook,     [('هاتف أبيك…', (1, 1, 1)), ('الذي اختفى ليلة الحادث', GOLD)]),
    (5.64,  sc_recap,    [('أبوك الميت قال…', (1, 1, 1))]),
    (11.60, sc_video,    [('فيديو واحد…', (1, 1, 1))]),
    (18.84, sc_car,      [('وأخوك يقود…', (1, 1, 1))]),
    (23.42, sc_crash,    [('ضوء أبيض…', (1, 1, 1))]),
    (26.92, sc_cry,      [('ويبكي…', (1, 1, 1))]),
    (31.28, sc_graves,   [('كانت جنازتين', (1, 1, 1))]),
    (35.44, sc_hospital, [('قالوا: في المستشفى…', (1, 1, 1))]),
    (39.66, sc_plates,   [('صحنين كل ليلة', (1, 1, 1))]),
    (45.44, sc_stay,     [('لم أبقَ لأخيفك…', (1, 1, 1))]),
    (49.76, sc_light,    [('أبي جاء ليأخذني', (1, 1, 1))]),
    (56.44, sc_vote,     [('ماذا تقول له؟', (1, 1, 1))]),
]

CAPS = [
    (0.00, 3.00, 'فتحت الخزانة… فوجدت هاتف أبيك.', 'هاتف'),
    (3.00, 5.64, 'الهاتف الذي اختفى ليلة الحادث.', 'اختفى'),
    (5.64, 8.92, 'أبوك الميت اتصل بك الليلة… وقال:', 'الميت'),
    (8.92, 11.60, '«الذي معك ليس أخاك.»', 'ليس'),
    (11.60, 13.60, 'على الشاشة فيديو واحد.', 'فيديو'),
    (13.60, 15.80, 'مسجل قبل ٣ سنوات…', '٣'),
    (15.80, 18.84, 'الساعة ٣:١٧.', '٣:١٧.'),
    (18.84, 20.26, 'داخل السيارة.', 'السيارة.'),
    (20.26, 21.98, 'أبوك يضحك ويصور…', 'يضحك'),
    (21.98, 23.42, 'وأخوك يقود.', 'يقود.'),
    (23.42, 24.88, 'ثم ضوء أبيض…', 'أبيض…'),
    (24.88, 26.92, 'وصوت زجاج يتكسر.', 'يتكسر.'),
    (26.92, 28.56, 'تلتفت إلى أخيك.', 'أخيك.'),
    (28.56, 31.28, 'ما زال ممسكًا بيدك… ويبكي.', 'ويبكي.'),
    (31.28, 32.78, '«لم يكذبوا عليك…', 'يكذبوا'),
    (32.78, 35.44, 'كانت جنازتين. أنا وأبي.»', 'جنازتين.'),
    (35.44, 37.76, '«قالوا لك إنني في المستشفى…', 'المستشفى…'),
    (37.76, 39.66, 'لأنك لم تكن ستتحمل.»', 'ستتحمل.»'),
    (39.66, 43.54, 'ومن يومها… تضع صحنين على العشاء كل ليلة.', 'صحنين'),
    (43.54, 45.44, 'وتطرق بابي قبل أن تنام.', 'بابي'),
    (45.44, 47.22, '«أنا لم أبقَ لأخيفك…', 'لأخيفك…'),
    (47.22, 49.76, 'بقيت لأنك لم تتركني أرحل.»', 'أرحل.»'),
    (49.76, 52.70, 'يداه باردتان… لكنه يبتسم:', 'يبتسم:'),
    (52.70, 54.32, '«أبي جاء ليأخذني.', 'ليأخذني.'),
    (54.32, 56.50, 'هل تسمح لي أن أذهب؟»', 'أذهب؟»'),
    (56.50, 60.70, 'أخوك الميت يطلب أن تتركه يرحل. ماذا تقول له؟', 'يرحل.'),
    (60.70, 63.12, 'اكتب ١: ابقَ معي…', '١:'),
    (63.12, 99.0, 'أو ٢: اذهب مع أبي.', '٢:'),
]

def main():
    out = sys.argv[1]
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    starts = [s[0] for s in SC]; ends = starts[1:] + [END]
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); background(cairo.Context(bg))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    nframes = int(END * FPS)
    if only is None:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        frames = range(nframes)
    else:
        frames = [int(x * FPS) for x in only]
    for fi in frames:
        t = fi / FPS; call2.time_now = t
        si = max(i for i in range(len(SC)) if starts[i] <= t)
        _, fn, title = SC[si]
        lt = t - starts[si]; d = ends[si] - starts[si]
        ctx.set_source_surface(bg); ctx.paint()
        ctx.save(); fn(ctx, lt, d); ctx.restore()
        vignette(ctx)
        hud(ctx, 'ماذا تقول له؟  ١ ابقَ معي · ٢ اذهب مع أبي')
        ts, tw, th = text_block([(tx, c, set(), GOLD) for tx, c in title], 84, FONT_XB, maxw=1000)
        draw_layer(ctx, ts, W / 2, 205 + th / 2 - 40, tw, th, alpha=1.0 if si == 0 else ease(lt / 0.15))
        for c0, c1, txt, hl in CAPS:
            if c0 - 0.05 <= t < c1:
                cs, cw, ch = text_block([(txt, (1, 1, 1), {hl}, GOLD)], 54, FONT_B, maxw=900)
                draw_layer(ctx, cs, W / 2, 1560, cw, ch)
                break
        if si > 0 and lt < 0.08:
            rgb(ctx, (0, 0, 0), 0.5 * (1 - lt / 0.08)); ctx.paint()
        surf.flush()
        if only is None: ff.stdin.write(bytes(surf.get_data()))
        else: surf.write_to_png(f'{out}_{t:05.1f}.png')
    if only is None:
        ff.stdin.close(); ff.wait()
    print('done', nframes / FPS)

if __name__ == '__main__':
    main()
