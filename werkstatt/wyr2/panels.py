"""Animated scene panels (local coords w x h) in the channel's stick-figure style, slightly brighter."""
import math, random, sys
sys.path.insert(0, '/home/user/wurdest-du-eher/werkstatt/proj')
import cairo
from render import ease, rgb, circle, rrect, glow, face, figure, text_block, draw_layer, phone, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP
from call import DAD, BRO, dad, bro, you, door, call_screen

SKY = ((0.16, 0.20, 0.44), (0.07, 0.09, 0.22))
WARM = ((0.36, 0.22, 0.20), (0.14, 0.08, 0.10))

def sky(ctx, w, h, cols=SKY):
    g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *cols[0]); g.add_color_stop_rgb(1, *cols[1])
    ctx.set_source(g); ctx.rectangle(0, 0, w, h); ctx.fill()

def stars(ctx, w, h, n=30, seed=1):
    rnd = random.Random(seed)
    for _ in range(n):
        rgb(ctx, (0.9, 0.92, 1.0), rnd.uniform(0.3, 0.9)); circle(ctx, rnd.uniform(0, w), rnd.uniform(0, h * 0.6), rnd.uniform(1, 2.6)); ctx.fill()

def moon(ctx, x, y, r=34):
    glow(ctx, x, y, r * 4, (0.85, 0.9, 1.0), 0.25)
    rgb(ctx, (0.92, 0.94, 1.0)); circle(ctx, x, y, r); ctx.fill()

def ground(ctx, w, h, y, col=(0.06, 0.07, 0.15)):
    rgb(ctx, col); ctx.rectangle(0, y, w, h - y); ctx.fill()

w_limit = 920
def chip(ctx, text, x, y, col=GOLD, size=40):
    from PIL import ImageFont
    s, tw, th = text_block([(text, (0.05, 0.05, 0.1), set(), GOLD)], size, FONT_XB, maxw=500, shadow=False)
    bw, bh = ImageFont.truetype(FONT_XB, size).getlength(text, direction='rtl', language='ar') + size, size * 1.5
    x = min(x, w_limit - bw / 2 - 20)
    rgb(ctx, col); rrect(ctx, x - bw / 2, y - bh / 2, bw, bh, bh / 2); ctx.fill()
    draw_layer(ctx, s, x, y + 3, tw, th)

def big_text(ctx, text, x, y, size, col=(1, 1, 1), alpha=1.0):
    s, tw, th = text_block([(text, col, set(), GOLD)], size, FONT_XB, maxw=800)
    draw_layer(ctx, s, x, y, tw, th, alpha=alpha)

def fog(ctx, w, h, t, y, a=0.18):
    for i in range(3):
        x = ((t * (20 + i * 12) + i * 300) % (w + 400)) - 200
        rgb(ctx, (0.85, 0.88, 1.0), a); ctx.save(); ctx.translate(x, y + i * 18); ctx.scale(1, 0.18); circle(ctx, 0, 0, 260); ctx.restore(); ctx.fill()

def ghost(ctx, x, y, s, a=0.8, t=0.0):
    yy = y + 6 * math.sin(t * 2.2)
    ctx.save(); ctx.push_group()
    rgb(ctx, (0.92, 0.95, 1.0))
    ctx.move_to(x - 60 * s, yy); ctx.line_to(x - 60 * s, yy - 120 * s); ctx.arc(x, yy - 120 * s, 60 * s, math.pi, 0); ctx.line_to(x + 60 * s, yy)
    for k in range(4, -1, -1):
        ctx.line_to(x - 60 * s + k * 30 * s, yy + (16 * s if k % 2 else 0))
    ctx.close_path(); ctx.fill()
    rgb(ctx, INK); circle(ctx, x - 22 * s, yy - 125 * s, 12 * s); ctx.fill(); circle(ctx, x + 22 * s, yy - 125 * s, 12 * s); ctx.fill()
    ctx.save(); ctx.translate(x, yy - 85 * s); ctx.scale(1, 1.4); circle(ctx, 0, 0, 10 * s); ctx.restore(); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def hourglass(ctx, x, y, s, t, col=GOLD):
    rgb(ctx, (0.75, 0.6, 0.4)); ctx.rectangle(x - 70 * s, y - 120 * s, 140 * s, 14 * s); ctx.fill(); ctx.rectangle(x - 70 * s, y + 106 * s, 140 * s, 14 * s); ctx.fill()
    rgb(ctx, (0.85, 0.9, 1.0), 0.35)
    ctx.move_to(x - 55 * s, y - 106 * s); ctx.line_to(x + 55 * s, y - 106 * s); ctx.line_to(x + 6 * s, y); ctx.line_to(x + 55 * s, y + 106 * s)
    ctx.line_to(x - 55 * s, y + 106 * s); ctx.line_to(x - 6 * s, y); ctx.close_path(); ctx.fill()
    k = (t * 0.25) % 1.0
    rgb(ctx, col)
    top = 1 - k
    ctx.move_to(x - 48 * s * top, y - 96 * s * top); ctx.line_to(x + 48 * s * top, y - 96 * s * top); ctx.line_to(x, y - 4 * s); ctx.close_path(); ctx.fill()
    ctx.move_to(x - 48 * s, y + 100 * s); ctx.line_to(x + 48 * s, y + 100 * s); ctx.line_to(x + 48 * s * (1 - k * 0.6), y + 100 * s - 70 * s * k); ctx.line_to(x - 48 * s * (1 - k * 0.6), y + 100 * s - 70 * s * k); ctx.close_path(); ctx.fill()
    ctx.set_line_width(3 * s); ctx.move_to(x, y - 4 * s); ctx.line_to(x, y + 100 * s); ctx.stroke()

# ----------------------------------------------------------- horror set
def cemetery(ctx, w, h, t):
    sky(ctx, w, h); stars(ctx, w, h, 30, 3); moon(ctx, 760, 110)
    ground(ctx, w, h, 380)
    for i, x in enumerate((120, 300, 620, 800)):
        rgb(ctx, (0.45, 0.48, 0.58)); rrect(ctx, x - 50, 250 + (i % 2) * 20, 100, 150, 20); ctx.fill()
        rgb(ctx, (0.3, 0.32, 0.4)); ctx.rectangle(x - 30, 300 + (i % 2) * 20, 60, 8); ctx.fill()
    fog(ctx, w, h, t, 400)
    you(ctx, 460, 520, 2.0, kind='scared', arm=0.3 * math.sin(t * 8))
    rgb(ctx, (0.3, 0.35, 0.55)); rrect(ctx, 380, 470, 170, 40, 16); ctx.fill()  # blanket

def haunted_house(ctx, w, h, t):
    sky(ctx, w, h); stars(ctx, w, h, 25, 5); moon(ctx, 150, 100, 30)
    ground(ctx, w, h, 440)
    rgb(ctx, (0.08, 0.08, 0.16)); ctx.rectangle(300, 200, 340, 250); ctx.fill()
    ctx.move_to(270, 210); ctx.line_to(470, 80); ctx.line_to(670, 210); ctx.close_path(); ctx.fill()
    ctx.rectangle(560, 110, 30, 70); ctx.fill()
    flick = 1.0 if (int(t * 7) % 5) else 0.2
    for i, (x, y) in enumerate(((340, 250), (520, 250), (430, 150))):
        lit = (i == 1)
        rgb(ctx, LAMP if lit else (0.2, 0.22, 0.35), flick if lit else 1); ctx.rectangle(x, y, 70, 70); ctx.fill()
        if lit: glow(ctx, x + 35, y + 35, 110, LAMP, 0.35 * flick)
        rgb(ctx, INK); ctx.set_line_width(3); ctx.move_to(x, y); ctx.line_to(x + 50, y + 70); ctx.stroke()
    rgb(ctx, (0.18, 0.12, 0.12)); ctx.rectangle(445, 350, 60, 100); ctx.fill()
    for k in range(3):
        bx = (t * 90 + k * 210) % (w + 100) - 50; by = 80 + 40 * math.sin(t * 3 + k)
        rgb(ctx, INK); ctx.move_to(bx - 18, by); ctx.line_to(bx, by + 8 + 6 * math.sin(t * 20)); ctx.line_to(bx + 18, by); ctx.line_to(bx, by + 4); ctx.close_path(); ctx.fill()
    chip(ctx, '٧ أيام', 800, 470)

def own_number(ctx, w, h, t):
    sky(ctx, w, h, ((0.12, 0.13, 0.28), (0.05, 0.05, 0.12)))
    ctx.save(); ctx.translate(w / 2, h / 2 + 10); ctx.scale(0.62, 0.62); ctx.translate(-w / 2 / 0.62 + w / 2 / 0.62, 0)
    shake = 6 * math.sin(t * 70) if (t % 0.8) < 0.35 else 0
    phone(ctx, shake, 0, 1.0, call_screen('رقمي أنا', 'يتصل…', t)); ctx.restore()

def door_3am(ctx, w, h, t):
    sky(ctx, w, h, ((0.12, 0.12, 0.24), (0.05, 0.05, 0.1)))
    knocks = [((t % 2.0) - 0.2 + k * 0.35) for k in range(3)]
    ctx.save(); ctx.translate(0, 0)
    shake = 0
    for k in range(3):
        kt = (t % 2.0) - k * 0.35
        if 0 <= kt < 0.1: shake = 5 * math.sin(kt * 120)
    door(ctx, 0, dx=330 + shake, dy=40, dw=260, dh=420)
    ctx.restore()
    rgb(ctx, (0.04, 0.04, 0.09)); ctx.rectangle(0, 470, w, 70); ctx.fill()
    chip(ctx, '٣:٠٠', 760, 110, col=RED)

def gas_station(ctx, w, h, t):
    ctx.save(); ctx.scale(w / 1080, w / 1080); ctx.translate(0, -720)
    g = cairo.LinearGradient(0, 720, 0, 1400); g.add_color_stop_rgb(0, 0.16, 0.18, 0.4); g.add_color_stop_rgb(1, 0.06, 0.07, 0.17)
    ctx.set_source(g); ctx.rectangle(0, 720, 1080, 700); ctx.fill()
    import render
    render.station(ctx, lit=0.85 if int(t * 6) % 7 else 0.15, y0=1260)
    figure(ctx, 520, 1340, 1.7, kind='scared')
    ctx.restore()

def share_card(ctx, w, h, t):
    sky(ctx, w, h, ((0.30, 0.16, 0.36), (0.12, 0.06, 0.16)))
    p = 1 + 0.06 * math.sin(t * 5)
    ctx.save(); ctx.translate(w / 2, 220); ctx.scale(p, p)
    glow(ctx, 0, 0, 200, GOLD, 0.3)
    rgb(ctx, GOLD); circle(ctx, 0, 0, 120); ctx.fill()
    rgb(ctx, INK); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(-50, 40); ctx.curve_to(-50, -20, -10, -35, 40, -35); ctx.stroke()
    ctx.move_to(15, -70); ctx.line_to(55, -35); ctx.line_to(15, 0); ctx.stroke()
    ctx.restore()
    you(ctx, 230, 540, 1.8, kind='smile', arm=1.2)
    bro(ctx, 690, 540, 1.8, kind='smile', arm=1.2)

def see_ghost(ctx, w, h, t):
    sky(ctx, w, h, ((0.14, 0.16, 0.34), (0.06, 0.06, 0.14)))
    ground(ctx, w, h, 470, (0.05, 0.05, 0.11))
    ghost(ctx, 620, 440, 1.6, 0.85, t)
    you(ctx, 280, 520, 2.0, kind='scared')

def ghost_behind(ctx, w, h, t):
    sky(ctx, w, h, ((0.10, 0.11, 0.24), (0.04, 0.04, 0.1)))
    a = 0.25 + 0.15 * math.sin(t * 1.5)
    ghost(ctx, 560, 400, 1.6, a, t)
    rgb(ctx, (0.18, 0.2, 0.32)); rrect(ctx, 200, 400, 520, 90, 16); ctx.fill()
    glow(ctx, 470, 330, 160, (0.8, 0.88, 1.0), 0.35)
    you(ctx, 430, 440, 1.4, kind='neutral', arm=2.0)
    rgb(ctx, (0.85, 0.92, 1.0)); rrect(ctx, 468, 300, 26, 44, 5); ctx.fill()

# ----------------------------------------------------------- emotional set
def know_when(ctx, w, h, t):
    sky(ctx, w, h, ((0.22, 0.2, 0.4), (0.09, 0.08, 0.18)))
    rgb(ctx, (0.95, 0.95, 0.97)); rrect(ctx, 130, 90, 360, 360, 26); ctx.fill()
    rgb(ctx, RED); rrect(ctx, 130, 90, 360, 90, 26); ctx.fill(); ctx.rectangle(130, 150, 360, 30); ctx.fill()
    big_text(ctx, '٢٠٥٢', 310, 135, 60)
    s, tw, th = text_block([('١٤', INK, set(), GOLD)], 150, FONT_XB, maxw=300, shadow=False)
    draw_layer(ctx, s, 310, 320, tw, th)
    hourglass(ctx, 700, 280, 1.4, t)

def know_how(ctx, w, h, t):
    sky(ctx, w, h, ((0.18, 0.16, 0.34), (0.07, 0.06, 0.14)))
    fog(ctx, w, h, t, 420, 0.22)
    figure(ctx, 460, 520, 2.1, kind='neutral', dark=True)
    big_text(ctx, '؟', 460 + 8 * math.sin(t * 2), 150, 190, GOLD)

def go_past(ctx, w, h, t):
    sky(ctx, w, h, ((0.30, 0.22, 0.20), (0.12, 0.08, 0.08)))
    cx, cy, r = 300, 270, 180
    glow(ctx, cx, cy, 280, LAMP, 0.25)
    rgb(ctx, (0.95, 0.93, 0.88)); circle(ctx, cx, cy, r); ctx.fill()
    rgb(ctx, INK); ctx.set_line_width(5)
    for i in range(12):
        a = i * math.pi / 6
        ctx.move_to(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82); ctx.line_to(cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94); ctx.stroke()
    ma = -math.pi / 2 - t * 2.5; ha = -math.pi / 2 - t * 0.4
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(14); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ha) * r * 0.5, cy + math.sin(ha) * r * 0.5); ctx.stroke()
    ctx.set_line_width(9); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ma) * r * 0.75, cy + math.sin(ma) * r * 0.75); ctx.stroke()
    rgb(ctx, GOLD); ctx.set_line_width(10); ctx.new_path(); ctx.arc_negative(cx, cy, r + 30, -0.3, -2.2); ctx.stroke()
    you(ctx, 700, 520, 2.0, kind='neutral')

def see_future(ctx, w, h, t):
    sky(ctx, w, h, ((0.12, 0.24, 0.48), (0.05, 0.1, 0.24)))
    rnd = random.Random(4); x = 0
    while x < w:
        bw = rnd.uniform(60, 120); bh = rnd.uniform(120, 300)
        rgb(ctx, (0.1, 0.16, 0.32)); ctx.rectangle(x, 420 - bh, bw - 6, bh); ctx.fill()
        for wy in range(int(420 - bh + 20), 410, 34):
            rgb(ctx, (0.5, 0.85, 1.0), 0.6 if rnd.random() > 0.4 else 0.15); ctx.rectangle(x + 12, wy, bw - 30, 8); ctx.fill()
        x += bw
    glow(ctx, w / 2, 200, 260, (0.6, 0.9, 1.0), 0.3)
    ground(ctx, w, h, 420, (0.04, 0.07, 0.16))
    ctx.save(); ctx.translate(w / 2, 0); ctx.scale(-1, 1); ctx.translate(-w / 2, 0)
    you(ctx, w / 2, 540, 1.9, kind='neutral'); ctx.restore()

def no_phone(ctx, w, h, t):
    sky(ctx, w, h, ((0.2, 0.18, 0.36), (0.08, 0.07, 0.15)))
    rgb(ctx, INK); rrect(ctx, 320, 70, 200, 380, 30); ctx.fill()
    rgb(ctx, (0.35, 0.45, 0.75)); rrect(ctx, 334, 90, 172, 340, 22); ctx.fill()
    k = ease((t % 3.0) / 0.6)
    rgb(ctx, RED); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(280, 60); ctx.line_to(280 + 280 * k, 60 + 400 * k); ctx.stroke()
    ctx.move_to(560, 60); ctx.line_to(560 - 280 * k, 60 + 400 * k); ctx.stroke()
    chip(ctx, '٣٦٥ يوم', 730, 420)

def comment_name(ctx, w, h, t):
    sky(ctx, w, h, ((0.36, 0.18, 0.34), (0.14, 0.06, 0.14)))
    rgb(ctx, (0.96, 0.96, 0.98)); rrect(ctx, 260, 70, 520, 200, 40); ctx.fill()
    ctx.move_to(330, 260); ctx.line_to(300, 330); ctx.line_to(400, 265); ctx.close_path(); ctx.fill()
    n = int(t * 4) % 6
    s, tw, th = text_block([('اسمه…' if n < 5 else 'اسمه…|', INK, set(), GOLD)], 64, FONT_XB, maxw=420, shadow=False)
    draw_layer(ctx, s, 560, 170, tw, th)
    hb = 1 + 0.15 * abs(math.sin(t * 4))
    ctx.save(); ctx.translate(330, 165); ctx.scale(hb, hb); rgb(ctx, RED)
    ctx.move_to(0, 30); ctx.curve_to(-60, -10, -30, -55, 0, -25); ctx.curve_to(30, -55, 60, -10, 0, 30); ctx.fill(); ctx.restore()
    you(ctx, 470, 530, 1.3, kind='smile', arm=1.9)

def five_minutes(ctx, w, h, t):
    sky(ctx, w, h, WARM)
    glow(ctx, w / 2, 260, 400, LAMP, 0.45 + 0.08 * math.sin(t * 2))
    ctx.save(); ctx.translate(500, 0)
    dad(ctx, 0, 540, 2.0, kind='smile', arm=1.3); ctx.restore()
    ctx.save(); ctx.translate(390, 0); ctx.scale(-1, 1)
    you(ctx, 0, 540, 1.8, kind='smile', arm=1.3); ctx.restore()
    chip(ctx, '٥:٠٠', 780, 90)

def ten_years(ctx, w, h, t):
    sky(ctx, w, h, ((0.14, 0.22, 0.36), (0.05, 0.09, 0.16)))
    hourglass(ctx, 300, 280, 1.7, t)
    big_text(ctx, '+١٠ سنين', 640, 270, 96, GOLD)
