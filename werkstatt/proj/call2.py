import math, random, sys, subprocess
import cairo
from render import (W, H, FPS, ease, lerp, rgb, circle, rrect, glow, face, figure, text_block,
                    draw_layer, phone, vignette, background, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP)
from lw2 import hud, ar
from call import (DAD, BRO, GREEN, dad, dad_face, bro, you, door, room_bg, vcard, call_screen)

END = 68.75 + 0.9
ICE = (0.7, 0.85, 1.0)

def mirror(ctx, x):
    ctx.translate(x, 0); ctx.scale(-1, 1); ctx.translate(-x, 0)

def hug(ctx, cx, y, s, tremble=0.0, cold=0.0):
    j = tremble * math.sin(time_now * 55) * 3
    figure(ctx, cx - 38 * s, y, s, shirt=ORANGE, kind='neutral', arm=1.35)
    ctx.save(); mirror(ctx, cx + 38 * s + j)
    figure(ctx, cx + 38 * s + j, y, s, shirt=BRO, kind='scared', arm=1.35, tuft=True)
    ctx.restore()
    if cold > 0:
        rnd = random.Random(9)
        for i in range(14):
            px = cx + rnd.uniform(-90, 90) * s / 2; py = y - 160 * s + rnd.uniform(-20, 60) * s / 2 - (time_now * 30 % 60)
            rgb(ctx, ICE, 0.6 * cold); circle(ctx, px, py, 3 + rnd.uniform(0, 4)); ctx.fill()
        glow(ctx, cx, y - 150 * s, 120 * s / 2, ICE, 0.35 * cold)

def room_view(ctx, x0, y0, w, h, slats=True, tremble=0.0):
    """Your room as seen from inside the wardrobe."""
    ctx.save(); ctx.rectangle(x0, y0, w, h); ctx.clip()
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgb(0, 0.1, 0.1, 0.18); g.add_color_stop_rgb(1, 0.05, 0.05, 0.1)
    ctx.set_source(g); ctx.rectangle(x0, y0, w, h); ctx.fill()
    glow(ctx, x0 + w * 0.75, y0 + h * 0.3, w * 0.5, LAMP, 0.25)
    rgb(ctx, (0.16, 0.17, 0.28)); rrect(ctx, x0 + w * 0.05, y0 + h * 0.68, w * 0.4, h * 0.14, 10); ctx.fill()
    door(ctx, 0, dx=x0 + w * 0.7, dy=y0 + h * 0.15, dw=w * 0.22, dh=h * 0.7, shadows=False)
    hug(ctx, x0 + w * 0.5, y0 + h * 0.95, h / 400, tremble=tremble)
    if slats:
        n = 9
        for i in range(n + 1):
            yy = y0 + i * h / n
            rgb(ctx, (0.02, 0.02, 0.04), 0.88); ctx.rectangle(x0, yy - h / n * 0.2, w, h / n * 0.38); ctx.fill()
        rgb(ctx, (0.02, 0.02, 0.04), 0.9); ctx.rectangle(x0, y0, w * 0.06, h); ctx.fill(); ctx.rectangle(x0 + w * 0.94, y0, w * 0.06, h); ctx.fill()
    ctx.restore()

def photo_msg_screen(t, caption=None, stamp='قبل ١٠ ثوانٍ'):
    def scr(c):
        s, w, h = text_block([('أبي', (1, 1, 1), set(), GOLD)], 56, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -360); c.paint()
        room_view(c, -165, -260, 330, 400, slats=True)
        rgb(c, LINE, 0.5); c.set_line_width(3); c.rectangle(-165, -260, 330, 400); c.stroke()
        if caption:
            rgb(c, (0.85, 0.87, 0.93)); rrect(c, -165, 160, 330, 205, 22); c.fill()
            s, w, h = text_block(caption, 36, FONT_XB, maxw=300, shadow=False)
            c.set_source_surface(s, -w / 2, 262 - h / 2); c.paint()
        else:
            s, w, h = text_block([(stamp, LINE, set(), GOLD)], 34, FONT_B, maxw=300, shadow=False)
            c.set_source_surface(s, -w / 2, 150); c.paint()
    return scr

def wardrobe(ctx, t, gap=0.15, breathe=0.0, eyes=0.0):
    x, y, w, h = 240, 470, 600, 1000
    rgb(ctx, (0.14, 0.12, 0.13)); ctx.rectangle(x - 20, y - 20, w + 40, h + 40); ctx.fill()
    gw = 18 + gap * 120
    rgb(ctx, (0.0, 0.0, 0.01)); ctx.rectangle(x + w / 2 - gw / 2, y, gw, h); ctx.fill()
    if breathe > 0:
        b = 0.5 + 0.5 * math.sin(t * 2.6)
        glow(ctx, x + w / 2, y + h * 0.35, 120 + 40 * b, (0.6, 0.65, 0.8), 0.12 * breathe * b)
    if eyes > 0:
        for sx in (-1, 1):
            rgb(ctx, (0.95, 0.96, 1.0), eyes); circle(ctx, x + w / 2 + sx * gw * 0.22, y + h * 0.33, 7); ctx.fill()
    for side in (0, 1):
        dx = x + side * (w / 2 + gw / 2); dw = w / 2 - gw / 2
        rgb(ctx, (0.2, 0.17, 0.18)); ctx.rectangle(dx, y, dw, h); ctx.fill()
        rgb(ctx, (0.12, 0.1, 0.11))
        for i in range(14):
            ctx.rectangle(dx + 30, y + 60 + i * 34, dw - 60, 14); ctx.fill()
        for i in range(8):
            ctx.rectangle(dx + 30, y + 600 + i * 40, dw - 60, 16); ctx.fill()
        rgb(ctx, (0.6, 0.62, 0.7)); circle(ctx, dx + (dw - 24 if side == 0 else 24), y + h * 0.52, 9); ctx.fill()

# ------------------------------------------------------------------ scenes
def sc_hook(ctx, t, d):
    room_bg(ctx)
    phone(ctx, W / 2, 1010, 1.22, photo_msg_screen(t))

def sc_photo_full(ctx, t, d):
    z = 1 + 0.08 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 960); ctx.scale(z, z); ctx.translate(-W / 2, -960)
    room_view(ctx, 0, 380, W, 1150, slats=True)
    ctx.restore()

def sc_recap(ctx, t, d):
    room_bg(ctx)
    def scr(c):
        s, w, h = text_block([('أبي', (1, 1, 1), set(), GOLD)], 70, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -340); c.paint()
        rgb(c, (0.85, 0.87, 0.93)); rrect(c, -165, -170, 330, 200, 24); c.fill()
        s, w, h = text_block([('لا تفتح الباب', INK, set(), GOLD), ('لأخيك.', RED, set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -70 - h / 2); c.paint()
    phone(ctx, W / 2, 980, 1.2, scr)

def sc_open(ctx, t, d):
    room_bg(ctx)
    k = ease(t / 1.2)
    dx, dy, dw, dh = 290, 420, 500, 1060
    glow(ctx, dx + dw / 2, dy + dh / 2, 700, LAMP, 0.35 * k)
    rgb(ctx, LAMP, 0.85 * k); ctx.rectangle(dx, dy, dw, dh); ctx.fill()
    if k > 0.3:
        ctx.save(); ctx.push_group(); figure(ctx, dx + dw / 2, dy + dh - 10, 3.4, shirt=BRO, kind='neutral', tuft=True, dark=True); ctx.pop_group_to_source(); ctx.paint_with_alpha(min(1, (k - 0.3) * 2)); ctx.restore()
    # door leaf swinging
    leaf = dw * (1 - k * 0.85)
    rgb(ctx, (0.17, 0.14, 0.15)); ctx.rectangle(dx, dy, leaf, dh); ctx.fill()
    rgb(ctx, (0.25, 0.21, 0.22)); ctx.set_line_width(6); ctx.rectangle(dx, dy, leaf, dh); ctx.stroke()

def sc_hug(ctx, t, d):
    room_bg(ctx)
    glow(ctx, W / 2, 1000, 500, (0.7, 0.78, 1.0), 0.15)
    cold = ease((t - 3.6) / 0.6)
    hug(ctx, W / 2, 1460, 3.3, tremble=1.0, cold=cold)

def sc_battery(ctx, t, d):
    cx, cy = W / 2, 820
    blink = 1.0 if int(t * 3) % 2 == 0 else 0.35
    rgb(ctx, LINE, 0.9); ctx.set_line_width(14); rrect(ctx, cx - 260, cy - 120, 480, 240, 36); ctx.stroke()
    rrect(ctx, cx + 230, cy - 50, 34, 100, 10); ctx.fill()
    rgb(ctx, RED, blink); rrect(ctx, cx - 238, cy - 98, 18, 196, 8); ctx.fill()
    s, w, h = text_block([('1%', RED, set(), GOLD)], 130, FONT_XB, maxw=500, shadow=True)
    draw_layer(ctx, s, cx + 10, cy + 5, w, h, alpha=blink)
    a = ease((t - 2.3) / 0.3)
    if a > 0:
        ctx.save(); ctx.push_group()
        rgb(ctx, (0.85, 0.87, 0.93)); rrect(ctx, 140, 1150, 800, 170, 30); ctx.fill()
        rgb(ctx, (0.3, 0.33, 0.45)); circle(ctx, 850, 1235, 55); ctx.fill()
        dad_face(ctx, 850, 1228, 34, 'smile')
        s, w, h = text_block([('أبي', INK, set(), GOLD)], 46, FONT_XB, maxw=400, shadow=False)
        ctx.set_source_surface(s, 770 - w + 40, 1165); ctx.paint()
        s, w, h = text_block([('أرسل صورة', (0.35, 0.37, 0.48), set(), GOLD)], 38, FONT_B, maxw=400, shadow=False)
        ctx.set_source_surface(s, 770 - w + 40, 1225); ctx.paint()
        rgb(ctx, INK); rrect(ctx, 190, 1200, 90, 66, 12); ctx.fill(); rgb(ctx, (0.85, 0.87, 0.93)); circle(ctx, 235, 1233, 20); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def sc_photo2(ctx, t, d):
    room_bg(ctx)
    z = 1.2 + 0.1 * ease(t / d)
    phone(ctx, W / 2, 960, z, photo_msg_screen(t))

def sc_msg(ctx, t, d):
    room_bg(ctx)
    cap = [('أنا في الخزانة يا ولدي…', INK, set(), GOLD), ('افتح.', RED, set(), GOLD)]
    phone(ctx, W / 2, 900, 1.2, photo_msg_screen(t, caption=cap if t > 0.2 else None))

def sc_wardrobe(ctx, t, d):
    room_bg(ctx)
    wardrobe(ctx, t, gap=0.15 + 0.05 * ease(t / d), breathe=1.0)

def sc_pull(ctx, t, d):
    room_bg(ctx)
    glow(ctx, W / 2, 1000, 500, (0.7, 0.78, 1.0), 0.12)
    rgb(ctx, BRO); ctx.arc(W / 2, 1700, 420, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, W / 2, 980, 270, 'scared', look=-0.4 + 0.1 * math.sin(t * 20))
    rgb(ctx, INK); ctx.set_line_width(14)
    for i in (-1, 0, 1):
        ctx.move_to(W / 2 + i * 50, 715); ctx.line_to(W / 2 + i * 70, 640); ctx.stroke()
    # grip on your wrist
    rgb(ctx, ORANGE); rrect(ctx, -40, 1320, 520, 110, 50); ctx.fill()
    rgb(ctx, INK); circle(ctx, 470, 1375, 85); ctx.fill()

def sc_whisper(ctx, t, d):
    room_bg(ctx)
    wardrobe(ctx, t, gap=0.22, breathe=1.0, eyes=ease((t - 2.0) / 0.5) * 0.9)

def sc_funeral(ctx, t, d):
    if t < 4.1:
        rgb(ctx, (0.05, 0.055, 0.12)); ctx.rectangle(0, 1250, W, 800); ctx.fill()
        rgb(ctx, (0.12, 0.11, 0.13)); ctx.save(); ctx.translate(W / 2, 1300); ctx.scale(1, 0.35); circle(ctx, 0, 0, 260); ctx.restore(); ctx.fill()
        rgb(ctx, (0.5, 0.52, 0.6)); rrect(ctx, W / 2 - 40, 1130, 80, 150, 12); ctx.fill()
        xs = [130, 260, 820, 950]
        for x in xs: figure(ctx, x, 1420, 1.6, shirt=(0.3, 0.31, 0.36), kind='neutral')
        you(ctx, 390, 1450, 1.8, kind='neutral')
        # empty place where your brother should stand
        a = 0.5 + 0.5 * math.sin(t * 4)
        rgb(ctx, LINE, 0.6 * a); ctx.set_line_width(4); ctx.set_dash([12, 10])
        circle(ctx, 690, 1450 - 1.8 * 158 - 1.8 * 30, 1.8 * 26); ctx.stroke()
        ctx.rectangle(690 - 27, 1450 - 1.8 * 158, 54, 1.8 * 78); ctx.stroke(); ctx.set_dash([])
        s, w, h = text_block([('؟', GOLD, set(), GOLD)], 90, FONT_XB, maxw=200, shadow=True)
        draw_layer(ctx, s, 690, 1080, w, h, alpha=a)
    else:
        room_bg(ctx)
        rgb(ctx, (0.75, 0.78, 0.85), 0.08); ctx.rectangle(0, 0, W, 1480); ctx.fill()
        door(ctx, 0, dx=330, dy=520, dw=420, dh=940, shadows=False)
        rgb(ctx, (0.6, 0.7, 0.85), 0.5); ctx.rectangle(470, 600, 140, 160); ctx.fill()
        rgb(ctx, (0.85, 0.87, 0.93)); rrect(ctx, 400, 420, 280, 80, 10); ctx.fill()
        s, w, h = text_block([('غرفة ٣١٧', INK, set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
        draw_layer(ctx, s, 540, 462, w, h)

def sc_off(ctx, t, d):
    room_bg(ctx)
    def scr(c):
        rgb(c, (0.01, 0.01, 0.02)); rrect(c, -180, -375, 360, 750, 34); c.fill()
        a = 0.18 + 0.12 * ease((t - 0.6) / 0.8)
        c.push_group()
        rgb(c, ORANGE); c.arc(-30, 380, 170, math.pi, 2 * math.pi); c.fill()
        face(c, -30, 90, 110, 'scared')
        rgb(c, BRO); c.arc(110, 300, 110, math.pi, 2 * math.pi); c.fill()
        face(c, 110, -60, 70, 'smile' if t > 1.0 else 'neutral')
        c.pop_group_to_source(); c.paint_with_alpha(a)
    phone(ctx, W / 2, 960, 1.25, scr)

def wardrobe_icon(c):
    rgb(c, (0.2, 0.17, 0.18)); c.rectangle(-70, -100, 140, 200); c.fill()
    rgb(c, (0.0, 0.0, 0.01)); c.rectangle(-4, -100, 8, 200); c.fill()
    rgb(c, (0.12, 0.1, 0.11))
    for i in range(6): c.rectangle(-60, -85 + i * 16, 50, 7); c.fill(); c.rectangle(10, -85 + i * 16, 50, 7); c.fill()
    rgb(c, (0.95, 0.96, 1.0)); circle(c, -2, -40, 3); c.fill(); circle(c, 2, -40, 3); c.fill()

def run_icon(c):
    ctx = c
    figure(ctx, -30, 100, 0.75, shirt=ORANGE, kind='scared', walk=0.9)
    figure(ctx, 35, 100, 0.8, shirt=BRO, kind='neutral', walk=-0.9, tuft=True)

def sc_vote(ctx, t, d):
    hi1 = 1.0 if 1.4 < t < 5.9 else 0.0
    hi2 = 1.0 if t >= 5.9 else 0.0
    vcard(ctx, 780, 920, 440, 660, '١', 'الخزانة', wardrobe_icon, a=ease(t / 0.25), hi=hi1)
    vcard(ctx, 300, 920, 440, 660, '٢', 'أخوك', run_icon, a=ease(t / 0.25), hi=hi2)

SC = [
    (0.00,  sc_hook,       [('أبوك الميت أرسل صورة', (1, 1, 1)), ('من داخل خزانتك', GOLD)]),
    (4.20,  sc_photo_full, [('من داخل خزانتك…', (1, 1, 1))]),
    (7.30,  sc_recap,      [('قبل دقيقة…', (1, 1, 1))]),
    (11.68, sc_open,       [('لكنك صدقت أخاك', (1, 1, 1))]),
    (13.68, sc_hug,        [('يداه باردتان…', (1, 1, 1))]),
    (20.00, sc_battery,    [('رسالة أخيرة…', (1, 1, 1))]),
    (24.82, sc_photo2,     [('قبل ١٠ ثوانٍ', (1, 1, 1))]),
    (31.66, sc_msg,        [('أنا في الخزانة…', (1, 1, 1))]),
    (35.74, sc_wardrobe,   [('صوت أبيك يتنفس', (1, 1, 1))]),
    (40.46, sc_pull,       [('لا تفتحها!', (1, 1, 1))]),
    (46.10, sc_whisper,    [('اسأله…', (1, 1, 1)), ('لماذا لم يحضر جنازتي؟', GOLD)]),
    (51.02, sc_funeral,    [('في الجنازة…', (1, 1, 1))]),
    (58.62, sc_off,        [('انطفأ الهاتف', (1, 1, 1))]),
    (60.48, sc_vote,       [('ماذا تفعل؟', (1, 1, 1))]),
]

CAPS = [
    (0.00, 1.56, 'فتحت الباب لأخيك…', 'لأخيك…'),
    (1.56, 4.20, 'فأرسل لك أبوك الميت صورة.', 'الميت'),
    (4.20, 5.58, 'صورة غرفتك…', 'غرفتك…'),
    (5.58, 7.30, 'من داخل خزانتك.', 'خزانتك.'),
    (7.30, 9.78, 'قبل دقيقة، قال لك أبوك:', 'أبوك:'),
    (9.78, 11.68, '«لا تفتح الباب لأخيك.»', 'تفتح'),
    (11.68, 13.68, 'لكنك صدقت أخاك.', 'صدقت'),
    (13.68, 14.86, 'فتحت الباب.', 'الباب.'),
    (14.86, 17.32, 'أخوك عانقك وهو يرتجف…', 'يرتجف…'),
    (17.32, 20.00, 'يداه باردتان كالثلج.', 'كالثلج.'),
    (20.00, 22.42, 'بطارية الهاتف: 1%…', '1%…'),
    (22.42, 24.82, 'ورسالة أخيرة من رقم أبيك.', 'أبيك.'),
    (24.82, 28.08, 'صورة لك ولأخيك وأنتما تتعانقان…', 'تتعانقان…'),
    (28.08, 30.50, 'ملتقطة من داخل الخزانة.', 'الخزانة.'),
    (30.50, 31.66, 'قبل ١٠ ثوانٍ.', '١٠'),
    (31.66, 34.80, 'وتحتها: «أنا في الخزانة يا ولدي…', 'الخزانة'),
    (34.80, 35.74, 'افتح.»', 'افتح.»'),
    (35.74, 38.12, 'باب الخزانة مفتوح قليلًا…', 'مفتوح'),
    (38.12, 40.46, 'وخلفه صوت أبيك يتنفس.', 'يتنفس.'),
    (40.46, 42.34, 'أخوك يشد يدك:', 'يدك:'),
    (42.34, 44.48, '«لا تفتحها. أبونا مات…', 'مات…'),
    (44.48, 46.10, 'رأيته بعيني.»', 'بعيني.»'),
    (46.10, 47.96, 'والصوت من الخزانة يهمس:', 'يهمس:'),
    (47.96, 51.02, '«اسأله… لماذا لم يحضر جنازتي؟»', 'جنازتي؟»'),
    (51.02, 53.60, 'وتتذكر: في الجنازة…', 'الجنازة…'),
    (53.60, 55.14, 'أخوك لم يكن هناك.', 'هناك.'),
    (55.14, 56.68, 'قالوا إنه في المستشفى…', 'المستشفى…'),
    (56.68, 58.62, 'لكنك لم تزره ولا مرة.', 'مرة.'),
    (58.62, 60.48, 'ثم انطفأ الهاتف.', 'انطفأ'),
    (60.48, 62.02, 'أبوك في الخزانة…', 'الخزانة…'),
    (62.02, 63.86, 'وأخوك ممسك بيدك.', 'بيدك.'),
    (63.86, 66.38, 'اكتب ١ لتفتح الخزانة…', '١'),
    (66.38, 99.0, 'أو ٢ لتهرب مع أخيك.', '٢'),
]

time_now = 0.0

def main():
    global time_now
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
        t = fi / FPS; time_now = t
        si = max(i for i in range(len(SC)) if starts[i] <= t)
        _, fn, title = SC[si]
        lt = t - starts[si]; d = ends[si] - starts[si]
        ctx.set_source_surface(bg); ctx.paint()
        ctx.save(); fn(ctx, lt, d); ctx.restore()
        vignette(ctx)
        hud(ctx, 'ماذا تفعل؟  ١ الخزانة · ٢ أخوك')
        ts, tw, th = text_block([(tx, c, set(), GOLD) for tx, c in title], 76 if si == 0 else 88, FONT_XB, maxw=1000)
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
