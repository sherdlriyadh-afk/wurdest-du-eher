import math, random, sys
import cairo
import render as R
from render import (W, H, ease, lerp, rgb, circle, rrect, glow, face, figure, moon, stars, text_block,
                    draw_layer, phone, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP)

HAIR = (0.13, 0.11, 0.16)
GREY = (0.33, 0.35, 0.42)

def woman(ctx, x, y, s=1.0, kind='neutral', arm=0.0, look=0.0):
    hr = 26 * s
    sh = y - 80 * s - 78 * s
    hy = sh - hr - 4 * s
    # long hair behind head
    rgb(ctx, HAIR)
    rrect(ctx, x - hr * 1.18, hy - hr * 1.12, hr * 2.36, hr * 2.9, hr * 1.0); ctx.fill()
    figure(ctx, x, y, s, kind=kind, arm=arm)
    # fringe
    rgb(ctx, HAIR)
    ctx.save(); circle(ctx, x, hy, hr); ctx.clip()
    ctx.move_to(x - hr * 1.1, hy - hr * 0.35); ctx.curve_to(x - hr * 0.4, hy - hr * 0.75, x + hr * 0.5, hy - hr * 0.55, x + hr * 1.1, hy - hr * 0.2)
    ctx.line_to(x + hr * 1.1, hy - hr * 1.2); ctx.line_to(x - hr * 1.1, hy - hr * 1.2); ctx.close_path(); ctx.fill()
    ctx.restore()
    rgb(ctx, LINE, 0.9); ctx.set_line_width(max(2, hr * 0.05)); circle(ctx, x, hy, hr); ctx.stroke()

def skyline(ctx, lit_window=True, t=0.0):
    rnd = random.Random(21)
    x = -20
    tgt = None
    while x < W + 20:
        bw = rnd.uniform(110, 200); bh = rnd.uniform(380, 900)
        top = 1500 - bh
        rgb(ctx, (0.06 + rnd.uniform(0, 0.02), 0.07, 0.16)); ctx.rectangle(x, top, bw - 8, bh + 500); ctx.fill()
        for wy in range(int(top + 40), 1480, 70):
            for wx in range(int(x + 20), int(x + bw - 40), 46):
                rgb(ctx, (0.1, 0.11, 0.22)); ctx.rectangle(wx, wy, 22, 34); ctx.fill()
                dd = (wx - 580) ** 2 + (wy - 1040) ** 2
                if tgt is None or dd < tgt[2]:
                    tgt = (wx, wy, dd)
        x += bw
    if lit_window and tgt:
        wx, wy, _ = tgt
        glow(ctx, wx + 11, wy + 17, 140, LAMP, 0.45)
        rgb(ctx, LAMP); ctx.rectangle(wx, wy, 22, 34); ctx.fill()
    return tgt

def sc_hook(ctx, t, d):
    moon(ctx, 820, 480, 30)
    stars(ctx, 5, 45, 900)
    z = 1 + 0.18 * ease(t / d)
    ctx.save(); ctx.translate(590, 1030); ctx.scale(z, z); ctx.translate(-590, -1030)
    skyline(ctx, True, t)
    ctx.restore()
    rgb(ctx, (0.03, 0.04, 0.1)); ctx.rectangle(0, 1470, W, 500); ctx.fill()

def sc_calls(ctx, t, d):
    split = d * 0.38
    if t < split:
        # woman in dark room, by the window, phone at ear
        rgb(ctx, (0.1, 0.12, 0.24)); ctx.rectangle(620, 520, 340, 520); ctx.fill()
        rgb(ctx, (0.2, 0.23, 0.38), 0.6); ctx.set_line_width(10); ctx.rectangle(620, 520, 340, 520); ctx.stroke()
        ctx.move_to(790, 520); ctx.line_to(790, 1040); ctx.stroke()
        moon(ctx, 870, 640, 20)
        rgb(ctx, (0.04, 0.045, 0.1)); ctx.rectangle(0, 1380, W, 600); ctx.fill()
        glow(ctx, 590, 990, 300, (0.7, 0.8, 1.0), 0.3)
        woman(ctx, 430, 1800, 3.8, kind='neutral', arm=2.6)
        rgb(ctx, (0.8, 0.88, 1.0)); rrect(ctx, 570, 955, 40, 74, 9); ctx.fill()
    else:
        k = t - split
        second = k > (d - split) * 0.5
        name = 'أختي' if second else 'أمي'
        def scr(c):
            s, w, h = text_block([(name, (1, 1, 1), set(), GOLD)], 76, FONT_XB, maxw=320, shadow=False)
            c.set_source_surface(s, -w / 2, -300); c.paint()
            rgb(c, (0.3, 0.32, 0.45)); circle(c, 0, -60, 90); c.fill()
            rgb(c, HAIR); rrect(c, -62, -140, 124, 150, 50); c.fill()
            face(c, 0, -60, 52, 'neutral', outline=False)
            kk = (k % ((d - split) * 0.5)) / ((d - split) * 0.5)
            s2, w2, h2 = text_block([('الرقم غير موجود', RED, set(), GOLD)], 46, FONT_XB, maxw=340, shadow=False)
            c.set_source_surface(s2, -w2 / 2, 90); c.paint_with_alpha(ease((kk - 0.35) / 0.2))
            rgb(c, RED); circle(c, 0, 290, 46); c.fill()
            rgb(c, (1, 1, 1)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(-20, 290); c.line_to(20, 290); c.stroke()
        phone(ctx, W / 2, 1000, 0.95, scr)

def sc_news(ctx, t, d):
    cx, cy = W / 2, 930
    glow(ctx, cx, cy, 650, (0.6, 0.7, 1.0), 0.18)
    rgb(ctx, INK); rrect(ctx, cx - 470, cy - 300, 940, 580, 20); ctx.fill_preserve()
    rgb(ctx, LINE, 0.4); ctx.set_line_width(6); ctx.stroke()
    rgb(ctx, (0.1, 0.12, 0.24)); ctx.rectangle(cx - 440, cy - 270, 880, 520); ctx.fill()
    rgb(ctx, RED); ctx.rectangle(cx - 440, cy + 150, 880, 100); ctx.fill()
    s, w, h = text_block([('عاجل: اختفاء كل نساء العالم', (1, 1, 1), set(), GOLD)], 50, FONT_XB, maxw=860, shadow=False)
    draw_layer(ctx, s, cx, cy + 200, w, h)
    v = 3.9 * ease((t - 0.3) / 2.6)
    txt = f'{v:.1f}'.replace('.', '.').translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) + ' مليار'
    s, w, h = text_block([(txt, (1, 1, 1), set(), GOLD)], 150, FONT_XB, maxw=860, shadow=False)
    draw_layer(ctx, s, cx, cy - 80, w, h)
    s, w, h = text_block([('امرأة', LINE, set(), GOLD)], 60, FONT_B, maxw=860, shadow=False)
    draw_layer(ctx, s, cx, cy + 70, w, h)
    rgb(ctx, (0.12, 0.13, 0.22)); ctx.rectangle(cx - 20, cy + 280, 40, 120); ctx.fill(); ctx.rectangle(cx - 160, cy + 390, 320, 24); ctx.fill()

def sc_men(ctx, t, d):
    rnd = random.Random(3)
    rows = [(900, 0.8, 9), (1060, 1.05, 7), (1290, 1.45, 5), (2170, 2.3, 4)]
    for ri, (y, s, n) in enumerate(rows):
        for i in range(n):
            x = (i + 0.5) * W / n + rnd.uniform(-25, 25)
            on = ease((t - 0.3 - abs(x - W / 2) / 1200 - (3 - ri) * 0.12) / 0.15)
            hr = 26 * s; sh = y - 158 * s; hy = sh - hr - 4 * s
            if on > 0:
                glow(ctx, x, hy, hr * 2.6, (0.75, 0.85, 1.0), 0.3 * on)
            figure(ctx, x, y, s, shirt=GREY, kind='neutral', arm=1.9)
            px = x + 10 * s + math.cos(math.pi / 2 - 1.9) * 62 * s
            py = sh + 8 * s + math.sin(math.pi / 2 - 1.9) * 62 * s
            rgb(ctx, (0.15, 0.17, 0.27)); rrect(ctx, px - 9 * s, py - 16 * s, 18 * s, 32 * s, 4 * s); ctx.fill()
            if on > 0:
                rgb(ctx, (0.85, 0.92, 1.0), on); rrect(ctx, px - 7 * s, py - 14 * s, 14 * s, 26 * s, 3 * s); ctx.fill()

RULES = ['آخر امرأة في مدينتكم.', 'أحضروها إلى البرج خلال ٧ أيام…', 'وتعود كل النساء.']

def sms(ctx, t, d, nlines, last=False):
    def scr(c):
        s, w, h = text_block([('رقم مجهول', LINE, set(), GOLD)], 40, FONT_B, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -350); c.paint()
        rgb(c, (0.85, 0.87, 0.93)); rrect(c, -172, -265, 344, 440 if not last else 600, 26); c.fill()
        y = -235
        for i, line in enumerate(RULES):
            a = ease((t - 0.25 - i * nlines[i]) / 0.3) if not last else 1
            s, w, h = text_block([(line, (0.08, 0.09, 0.18), set(), GOLD)], 40, FONT_XB, maxw=320, shadow=False)
            c.set_source_surface(s, -w / 2, y); c.paint_with_alpha(a)
            y += h - 62
        if last:
            a = ease((t - 0.2) / 0.4)
            s, w, h = text_block([('ولا تصدقوا أي كلمة تقولها.', RED, set(), GOLD)], 42, FONT_XB, maxw=320, shadow=False)
            c.set_source_surface(s, -w / 2, y - 10); c.paint_with_alpha(a)
    return scr

def sc_rules(ctx, t, d):
    phone(ctx, W / 2, 930, 1.3, sms(ctx, t, d, [0, 2.1, 1.6]))

def sc_last(ctx, t, d):
    z = 1.3 + 0.08 * ease(t / d)
    phone(ctx, W / 2, 930 + 40 * ease(t / d), z, sms(ctx, t, d, [0, 0, 0], last=True))

R.SCENES = [
    (sc_hook,  [('الساعة الثالثة فجرًا…', (1, 1, 1)), ('إلا أنتِ', GOLD)], 'في الساعة الثالثة فجرًا… اختفت كل نساء العالم. إلا أنتِ.', {'أنتِ.'}),
    (sc_calls, [('اتصلتِ بأمك…', (1, 1, 1))], 'اتصلتِ بأمك… الرقم غير موجود. بأختك… غير موجود.', {'موجود.'}),
    (sc_news,  [('٣.٩ مليار امرأة…', (1, 1, 1)), ('في ثانية واحدة', GOLD)], 'فتحتِ الأخبار: ٣.٩ مليار امرأة… اختفين في ثانية واحدة.', {'٣.٩'}),
    (sc_men,   [('رسالة واحدة…', (1, 1, 1)), ('إلى كل رجل على الأرض', GOLD)], 'وفي نفس الدقيقة، وصلت رسالة إلى هاتف كل رجل على الأرض.', {'رسالة'}),
    (sc_rules, [('الرسالة', (1, 1, 1))], 'آخر امرأة في مدينتكم. أحضروها إلى البرج خلال ٧ أيام… وتعود كل النساء.', {'٧', 'البرج'}),
    (sc_last,  [('القاعدة الأخيرة…', (1, 1, 1))], 'ولا تصدقوا أي كلمة تقولها.', {'تصدقوا'}),
]

if __name__ == '__main__':
    R.main()
