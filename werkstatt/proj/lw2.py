import math, random, sys, subprocess
import cairo
import render as R
from render import (W, H, FPS, ease, lerp, rgb, circle, rrect, glow, face, figure, moon, stars, text_block,
                    draw_layer, phone, vignette, background, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP)
from lw import woman, skyline, HAIR, GREY

OFF = 0.4          # voice starts after 0.4 s of black
END = 82.52 + OFF + 1.3
BRO = (0.30, 0.34, 0.46)

def hud(ctx, text, alpha=1.0, y=78):
    s, w, h = text_block([(text, (0.75, 0.79, 0.9), set(), GOLD)], 34, FONT_B, maxw=600, shadow=False)
    bw = w - 80 + 40
    ctx.save(); ctx.push_group()
    rgb(ctx, (0.05, 0.06, 0.14), 0.85); rrect(ctx, W / 2 - bw / 2, y - 27, bw, 54, 8); ctx.fill_preserve()
    rgb(ctx, LINE, 0.35); ctx.set_line_width(2); ctx.stroke()
    ctx.set_source_surface(s, W / 2 - w / 2, y - h / 2 + 2); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def counter_box(ctx, label, value, y=330, accent=GOLD, a=1.0):
    s1, w1, h1 = text_block([(label, LINE, set(), GOLD)], 32, FONT_B, maxw=560, shadow=False)
    s2, w2, h2 = text_block([(value, accent, set(), GOLD)], 64, FONT_XB, maxw=700, shadow=False)
    bw = max(w1, w2) - 40
    ctx.save(); ctx.push_group()
    rgb(ctx, (0.04, 0.05, 0.12), 0.9); rrect(ctx, W / 2 - bw / 2, y - 70, bw, 150, 12); ctx.fill_preserve()
    rgb(ctx, accent, 0.6); ctx.set_line_width(3); ctx.stroke()
    ctx.set_source_surface(s1, W / 2 - w1 / 2, y - 70 - 18); ctx.paint()
    ctx.set_source_surface(s2, W / 2 - w2 / 2, y - 30); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def ar(n): return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def tower(ctx, x, base, hgt, lit=1.0, floors=7):
    glow(ctx, x, base - hgt, 260, (0.8, 0.85, 1.0), 0.25 * lit)
    rgb(ctx, (0.08, 0.09, 0.19))
    ctx.move_to(x - 90, base); ctx.line_to(x - 55, base - hgt); ctx.line_to(x + 55, base - hgt); ctx.line_to(x + 90, base); ctx.close_path(); ctx.fill()
    for i in range(floors):
        yy = base - (i + 0.5) * hgt / floors
        ww = lerp(160, 100, (i + 0.5) / floors)
        rgb(ctx, (0.55, 0.6, 0.78), 0.18 + 0.1 * (i == floors - 1))
        ctx.rectangle(x - ww / 2 + 10, yy - 4, ww - 20, 8); ctx.fill()
    rgb(ctx, (0.9, 0.93, 1.0), lit); circle(ctx, x, base - hgt - 14, 10); ctx.fill()

# ------------------------------------------------------------------ scenes
def sc_hook(ctx, t, d):
    moon(ctx, 820, 480, 30); stars(ctx, 5, 45, 900)
    z = 1 + 0.16 * ease(t / d)
    ctx.save(); ctx.translate(590, 1030); ctx.scale(z, z); ctx.translate(-590, -1030)
    skyline(ctx, True, t); ctx.restore()
    rgb(ctx, (0.03, 0.04, 0.1)); ctx.rectangle(0, 1470, W, 500); ctx.fill()

def sc_name(ctx, t, d):
    # building cross-section, 6 floors x 3 flats; you on floor 4, flat 12
    bx, by, fw, fh = 150, 470, 260, 122
    for fl in range(6):
        for k in range(3):
            x = bx + k * fw; y = by + (5 - fl) * fh
            me = (fl == 3 and k == 2)
            rgb(ctx, (0.09, 0.1, 0.2) if not me else (0.13, 0.13, 0.22)); ctx.rectangle(x, y, fw - 10, fh - 10); ctx.fill()
            rgb(ctx, LINE, 0.15); ctx.set_line_width(2); ctx.rectangle(x, y, fw - 10, fh - 10); ctx.stroke()
    rgb(ctx, (0.15, 0.16, 0.28)); ctx.rectangle(bx - 20, by + 6 * fh, 3 * fw + 30, 16); ctx.fill()
    a = ease((t - 2.6) / 0.5)
    x = bx + 2 * fw; y = by + 2 * fh
    glow(ctx, x + fw / 2, y + fh / 2, 200, LAMP, 0.35)
    rgb(ctx, LAMP, 0.25); ctx.rectangle(x, y, fw - 10, fh - 10); ctx.fill()
    rgb(ctx, GOLD, 0.4 + 0.6 * a); ctx.set_line_width(5); ctx.rectangle(x - 6, y - 6, fw + 2, fh + 2); ctx.stroke()
    woman(ctx, x + fw / 2 - 5, y + fh - 14, 0.62)
    # labels
    rows = [('ليان', 0.0), ('٢٢ عامًا', 0.8), ('الطابق ٤ · الشقة ١٢', 2.8)]
    for i, (txt, at) in enumerate(rows):
        aa = ease((t - at) / 0.35)
        s, w, h = text_block([(txt, (1, 1, 1) if i else GOLD, set(), GOLD)], 64 if i == 0 else 50, FONT_XB, maxw=700, shadow=True)
        draw_layer(ctx, s, W / 2, 1255 + i * 70, w, h, alpha=aa)

def sc_knows(ctx, t, d):
    z = 1 + 0.06 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 1050); ctx.scale(z, z); ctx.translate(-W / 2, -1050)
    glow(ctx, W / 2, 1000, 520, (0.7, 0.78, 1.0), 0.18)
    rgb(ctx, HAIR); rrect(ctx, W / 2 - 300, 640, 600, 760, 260); ctx.fill()
    rgb(ctx, ORANGE); ctx.arc(W / 2, 1640, 420, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, W / 2, 940, 250, 'neutral', look=0.6 * math.sin(t * 1.4))
    rgb(ctx, HAIR); ctx.save(); circle(ctx, W / 2, 940, 250); ctx.clip()
    ctx.move_to(W / 2 - 270, 860); ctx.curve_to(W / 2 - 100, 700, W / 2 + 120, 760, W / 2 + 270, 830); ctx.line_to(W / 2 + 270, 650); ctx.line_to(W / 2 - 270, 650); ctx.close_path(); ctx.fill(); ctx.restore()
    rgb(ctx, LINE, 0.9); ctx.set_line_width(12); circle(ctx, W / 2, 940, 250); ctx.stroke()
    ctx.restore()
    counter_box(ctx, 'نساء على الأرض', '١', y=500, accent=GOLD, a=ease(t / 0.4))

def sc_men(ctx, t, d):
    rnd = random.Random(3)
    rows = [(900, 0.8, 9), (1060, 1.05, 7), (1290, 1.45, 5), (2170, 2.3, 4)]
    t_on = 3.4
    for ri, (y, s, n) in enumerate(rows):
        for i in range(n):
            x = (i + 0.5) * W / n + rnd.uniform(-25, 25)
            on = ease((t - t_on - abs(x - W / 2) / 1200 - (3 - ri) * 0.12) / 0.15)
            hr = 26 * s; sh = y - 158 * s; hy = sh - hr - 4 * s
            if on > 0: glow(ctx, x, hy, hr * 2.6, (0.75, 0.85, 1.0), 0.3 * on)
            figure(ctx, x, y, s, shirt=GREY, kind='neutral', arm=1.9)
            px = x + 10 * s + math.cos(math.pi / 2 - 1.9) * 62 * s
            py = sh + 8 * s + math.sin(math.pi / 2 - 1.9) * 62 * s
            rgb(ctx, (0.15, 0.17, 0.27)); rrect(ctx, px - 9 * s, py - 16 * s, 18 * s, 32 * s, 4 * s); ctx.fill()
            if on > 0:
                rgb(ctx, (0.85, 0.92, 1.0), on); rrect(ctx, px - 7 * s, py - 14 * s, 14 * s, 26 * s, 3 * s); ctx.fill()
    k = ease((t - 6.9) / 1.4)
    if t > 6.8:
        n = int(4_000_000_000 * k)
        counter_box(ctx, 'رجال وصلتهم الرسالة', ar(f'{n:,}').replace(',', '\u00a0'), y=520, accent=LINE, a=ease((t - 6.8) / 0.3))

def sc_rule1(ctx, t, d):
    stars(ctx, 8, 40, 1000)
    rnd = random.Random(4)
    x = -10
    while x < W:
        bw = rnd.uniform(90, 170); bh = rnd.uniform(150, 420)
        rgb(ctx, (0.06, 0.07, 0.16)); ctx.rectangle(x, 1420 - bh, bw - 6, bh + 600); ctx.fill(); x += bw
    tower(ctx, W / 2, 1430, 820, lit=0.6 + 0.4 * math.sin(t * 3) ** 2)
    rgb(ctx, (0.03, 0.04, 0.1)); ctx.rectangle(0, 1420, W, 600); ctx.fill()
    if t > 1.7:
        days = 7
        counter_box(ctx, 'الوقت المتبقي', '٧ أيام', y=470, accent=GOLD, a=ease((t - 1.7) / 0.3))

def sc_rule2(ctx, t, d):
    tower(ctx, W / 2, 1180, 560, lit=0.9)
    rgb(ctx, (0.04, 0.05, 0.12)); ctx.rectangle(0, 1170, W, 800); ctx.fill()
    rgb(ctx, (0.08, 0.09, 0.18)); ctx.move_to(W / 2 - 40, 1180); ctx.line_to(W / 2 + 40, 1180); ctx.line_to(W / 2 + 330, H); ctx.line_to(W / 2 - 330, H); ctx.close_path(); ctx.fill()
    k = ease(t / d)
    s = lerp(1.3, 0.85, k)
    woman(ctx, W / 2, lerp(1450, 1320, k), s)
    # men stand aside, not touching
    for sx in (-1, 1):
        for j in range(3):
            figure(ctx, W / 2 + sx * (300 + j * 110), 1330 + j * 40, 0.9 + j * 0.15, shirt=GREY, kind='neutral')

def sc_rule3(ctx, t, d):
    glow(ctx, 380, 1050, 420, (0.7, 0.78, 1.0), 0.15)
    rgb(ctx, HAIR); rrect(ctx, 150, 720, 420, 560, 180); ctx.fill()
    rgb(ctx, ORANGE); ctx.arc(360, 1560, 300, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, 360, 950, 180, 'neutral')
    rgb(ctx, LINE, 0.9); ctx.set_line_width(9); circle(ctx, 360, 950, 180); ctx.stroke()
    # speech bubble
    bx, by = 600, 620
    rgb(ctx, (0.85, 0.87, 0.93)); rrect(ctx, bx, by, 380, 230, 40); ctx.fill()
    ctx.move_to(bx + 60, by + 220); ctx.line_to(bx - 10, by + 320); ctx.line_to(bx + 130, by + 225); ctx.close_path(); ctx.fill()
    rgb(ctx, INK)
    for i in range(3): circle(ctx, bx + 120 + i * 70, by + 115, 18); ctx.fill()
    k = ease((t - 1.9) / 0.35)
    if k > 0:
        rgb(ctx, RED); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(bx + 40, by + 30); ctx.line_to(bx + 40 + 300 * k, by + 30 + 170 * k); ctx.stroke()
        ctx.move_to(bx + 340, by + 30); ctx.line_to(bx + 340 - 300 * k, by + 30 + 170 * k); ctx.stroke()

def chat_phone(ctx, t, show_msg_at=None, typing_from=None):
    def scr(c):
        rgb(c, (0.1, 0.12, 0.2)); rrect(c, -180, -375, 360, 130, 34); c.fill()
        rgb(c, (0.3, 0.33, 0.45)); circle(c, -120, -300, 34); c.fill()
        s, w, h = text_block([('سكان العمارة', (1, 1, 1), set(), GOLD)], 38, FONT_XB, maxw=260, shadow=False)
        c.set_source_surface(s, 150 - w + 40 - 40, -350); c.paint()
        s, w, h = text_block([('٤٠ مشاركًا', LINE, set(), GOLD)], 28, FONT_B, maxw=260, shadow=False)
        c.set_source_surface(s, 150 - w + 40 - 40, -312); c.paint()
        if typing_from is not None and t >= typing_from and (show_msg_at is None or t < show_msg_at):
            rgb(c, (0.85, 0.87, 0.93)); rrect(c, 20, 140, 140, 70, 30); c.fill()
            for i in range(3):
                rgb(c, INK, 0.4 + 0.6 * (int(t * 6) % 3 == i)); circle(c, 55 + i * 35, 175, 10); c.fill()
        if show_msg_at is not None and t >= show_msg_at:
            a = ease((t - show_msg_at) / 0.25)
            rgb(c, (0.85, 0.87, 0.93), a); rrect(c, -150, 20, 320, 210, 22); c.fill()
            s, w, h = text_block([('أبو سامي', (0.55, 0.3, 0.2), set(), GOLD)], 30, FONT_XB, maxw=280, shadow=False)
            c.set_source_surface(s, 150 - w + 20, 0); c.paint_with_alpha(a)
            s, w, h = text_block([('الشقة ١٢…', INK, set(), GOLD), ('الضوء ما زال مضاءً.', INK, set(), GOLD)], 38, FONT_XB, maxw=290, shadow=False)
            c.set_source_surface(s, 10 - w / 2, 40); c.paint_with_alpha(a)
            s, w, h = text_block([('٠٦:٤٨ ✓✓', (0.4, 0.45, 0.6), set(), GOLD)], 24, FONT_B, maxw=200, shadow=False)
            c.set_source_surface(s, -150 - 20, 175); c.paint_with_alpha(a)
    phone(ctx, W / 2, 960, 1.25, scr)

def sc_whatsapp(ctx, t, d):
    chat_phone(ctx, t)
    ctx.save(); ctx.translate(W / 2, 960); ctx.scale(1.25, 1.25)
    for i in range(40):
        r, c = divmod(i, 5)
        a = ease((t - 0.3 - i * 0.05) / 0.2) * 0.75
        if a <= 0: continue
        ctx.push_group(); face(ctx, -120 + c * 60, -190 + r * 58, 20, 'neutral'); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def sc_neighbor(ctx, t, d):
    chat_phone(ctx, t, show_msg_at=0.75, typing_from=0.0)

def facade(ctx, cols, rows, x0, y0, ww, wh, gx, gy, fill=(0.1, 0.11, 0.22)):
    pos = []
    for r in range(rows):
        for c in range(cols):
            x = x0 + c * (ww + gx); y = y0 + r * (wh + gy)
            rgb(ctx, fill); ctx.rectangle(x, y, ww, wh); ctx.fill(); pos.append((x, y))
    return pos

def sc_lightoff(ctx, t, d):
    rgb(ctx, (0.07, 0.08, 0.17)); ctx.rectangle(120, 380, 840, 1600); ctx.fill()
    pos = facade(ctx, 3, 5, 190, 470, 200, 200, 60, 70)
    x, y = pos[3 * 1 + 2]
    off = t > 0.75
    if not off:
        glow(ctx, x + 100, y + 100, 260, LAMP, 0.4)
        rgb(ctx, LAMP, 0.9); ctx.rectangle(x, y, 200, 200); ctx.fill()
    else:
        rgb(ctx, (0.04, 0.045, 0.1)); ctx.rectangle(x, y, 200, 200); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, 200, 200); ctx.clip()
    woman(ctx, x + 100, y + 260, 0.95)
    ctx.restore()
    rgb(ctx, (0.2, 0.22, 0.32)); ctx.set_line_width(6); ctx.rectangle(x, y, 200, 200); ctx.stroke()
    if 0.75 < t < 0.85:
        rgb(ctx, (0, 0, 0), 0.5); ctx.paint()

def sc_opposite(ctx, t, d):
    rgb(ctx, (0.08, 0.085, 0.18)); ctx.rectangle(0, 300, W, 1700); ctx.fill()
    pos = facade(ctx, 4, 6, 70, 420, 200, 160, 40, 50, fill=(0.05, 0.055, 0.12))
    rnd = random.Random(17)
    order = rnd.sample(range(len(pos)), 17)
    n = 0
    for k, idx in enumerate(order):
        at = 1.6 + k * 0.17
        a = ease((t - at) / 0.2)
        x, y = pos[idx]
        if a > 0:
            n += 1
            cx, cy = x + rnd.uniform(60, 140), y + rnd.uniform(60, 110)
            glow(ctx, cx, cy, 90, (0.8, 0.88, 1.0), 0.45 * a)
            rgb(ctx, (0.9, 0.95, 1.0), a); rrect(ctx, cx - 9, cy - 15, 18, 30, 4); ctx.fill()
    for x, y in pos:  # curtains
        rgb(ctx, (0.55, 0.58, 0.7), 0.16)
        ctx.move_to(x, y); ctx.curve_to(x + 40, y + 60, x + 20, y + 120, x + 50, y + 160); ctx.line_to(x, y + 160); ctx.close_path(); ctx.fill()
        ctx.move_to(x + 200, y); ctx.curve_to(x + 160, y + 60, x + 180, y + 120, x + 150, y + 160); ctx.line_to(x + 200, y + 160); ctx.close_path(); ctx.fill()
        rgb(ctx, (0.2, 0.22, 0.32)); ctx.set_line_width(5); ctx.rectangle(x, y, 200, 160); ctx.stroke()
    if n:
        counter_box(ctx, 'شاشات', ar(n), y=1720, accent=GOLD)

KNOCKS = [0.15, 0.6, 1.05]
def sc_door(ctx, t, d):
    shake = 0
    for k in KNOCKS:
        if k <= t < k + 0.12: shake = 6 * math.sin((t - k) * 120)
    rgb(ctx, (0.06, 0.065, 0.14)); ctx.rectangle(0, 0, W, H); ctx.fill()
    dx, dy, dw, dh = 290 + shake, 420, 500, 1060
    rgb(ctx, (0.17, 0.14, 0.15)); ctx.rectangle(dx, dy, dw, dh); ctx.fill()
    rgb(ctx, (0.25, 0.21, 0.22)); ctx.set_line_width(8)
    ctx.rectangle(dx + 50, dy + 60, dw - 100, 380); ctx.stroke(); ctx.rectangle(dx + 50, dy + 520, dw - 100, 470); ctx.stroke()
    rgb(ctx, (0.6, 0.62, 0.7)); circle(ctx, dx + dw - 60, dy + 560, 18); ctx.fill()
    rgb(ctx, (0.75, 0.8, 0.95)); circle(ctx, dx + dw / 2, dy + 260, 12); ctx.fill()
    # light under door with two shadows (feet)
    gy = dy + dh
    g = cairo.LinearGradient(0, gy, 0, gy + 180)
    g.add_color_stop_rgba(0, *LAMP, 0.55); g.add_color_stop_rgba(1, *LAMP, 0)
    ctx.set_source(g); ctx.rectangle(dx, gy, dw, 180); ctx.fill()
    rgb(ctx, LAMP, 0.9); ctx.rectangle(dx, gy - 6, dw, 8); ctx.fill()
    rgb(ctx, (0.02, 0.02, 0.05))
    ctx.rectangle(dx + 150, gy - 6, 70, 8); ctx.fill(); ctx.rectangle(dx + 280, gy - 6, 70, 8); ctx.fill()
    rgb(ctx, (0.03, 0.035, 0.08)); ctx.rectangle(0, gy + 2, dx, 600); ctx.fill(); ctx.rectangle(dx + dw, gy + 2, W, 600); ctx.fill()

def sc_brother(ctx, t, d):
    # old warm photo: brother holding little sister's hand
    z = 1 + 0.06 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 1000); ctx.scale(z, z); ctx.rotate(-0.03); ctx.translate(-W / 2, -1000)
    rgb(ctx, (0.8, 0.78, 0.74)); ctx.rectangle(160, 520, 760, 900); ctx.fill()
    g = cairo.LinearGradient(0, 560, 0, 1300)
    g.add_color_stop_rgb(0, 0.3, 0.27, 0.27); g.add_color_stop_rgb(1, 0.16, 0.14, 0.16)
    ctx.set_source(g); ctx.rectangle(200, 560, 680, 700); ctx.fill()
    ctx.save(); ctx.rectangle(200, 560, 680, 700); ctx.clip()
    glow(ctx, 700, 650, 300, LAMP, 0.35)
    figure(ctx, 450, 1240, 2.6, shirt=BRO, kind='smile', arm=-0.5)
    woman(ctx, 640, 1240, 1.45, kind='smile', arm=0.6)
    ctx.restore()
    s, w, h = text_block([('٢٠٠٩', (0.35, 0.33, 0.33), set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
    draw_layer(ctx, s, W / 2, 1330, w, h)
    ctx.restore()

def sc_bphone(ctx, t, d):
    red_at = 5.85
    def scr(c):
        s, w, h = text_block([('رقم مجهول', LINE, set(), GOLD)], 36, FONT_B, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -350); c.paint()
        rgb(c, (0.85, 0.87, 0.93)); rrect(c, -172, -265, 344, 600, 26); c.fill()
        y = -240
        for line in ['آخر امرأة في مدينتكم.', 'أحضروها إلى البرج خلال ٧ أيام…', 'يجب أن تأتي بإرادتها.', 'لا تصدقوا أي كلمة تقولها.']:
            s, w, h = text_block([(line, (0.25, 0.27, 0.36), set(), GOLD)], 32, FONT_B, maxw=320, shadow=False)
            c.set_source_surface(s, -w / 2, y); c.paint(); y += h - 55
        rgb(c, (0.6, 0.62, 0.7)); c.set_line_width(2); c.move_to(-140, y + 25); c.line_to(140, y + 25); c.stroke()
        a = ease((t - red_at) / 0.4)
        s, w, h = text_block([('هي ستكذب عليك أولًا.', RED, set(), GOLD)], 44, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, y + 10); c.paint_with_alpha(a)
        if 3.0 < t < red_at:
            rgb(c, RED, 0.5 + 0.5 * math.sin(t * 8)); c.set_line_width(4); rrect(c, -150, y + 40, 300, 70, 12); c.stroke()
    ctx.save()
    zz = 1.25 + (0.06 * ease((t - red_at) / 1.2))
    phone(ctx, W / 2, 1000, zz, scr)
    ctx.restore()

def door_icon(c):
    rgb(c, (0.17, 0.14, 0.15)); c.rectangle(-70, -110, 140, 220); c.fill()
    rgb(c, (0.6, 0.62, 0.7)); circle(c, 45, 5, 10); c.fill()
    rgb(c, LAMP, 0.8); c.rectangle(-70, 110, 140, 6); c.fill()

def roof_icon(c):
    rgb(c, (0.12, 0.13, 0.24)); c.rectangle(-110, -10, 220, 130); c.fill()
    rgb(c, LINE, 0.6); c.set_line_width(5)
    for i in range(5): c.move_to(-120, -30 - i * 18 + 60); c.line_to(-60 + i * 30, -100 + 60); c.stroke()
    woman(c, 30, -10, 0.7)

def vcard(ctx, x, y, w, h, num, label, icon, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.push_group()
    rgb(ctx, (0.06, 0.07, 0.16)); rrect(ctx, -w / 2, -h / 2, w, h, 22); ctx.fill_preserve()
    rgb(ctx, LINE, 0.55); ctx.set_line_width(6); ctx.stroke()
    ctx.save(); ctx.translate(0, 10); ctx.scale(1.5, 1.5); icon(ctx); ctx.restore()
    ns, nw, nh = text_block([(num, GOLD, set(), GOLD)], 96, FONT_XB, maxw=200, shadow=False)
    ctx.set_source_surface(ns, -nw / 2, -h / 2 - 30); ctx.paint()
    ls, lw_, lh = text_block([(label, (1, 1, 1), set(), GOLD)], 50, FONT_XB, maxw=300, shadow=False)
    ctx.set_source_surface(ls, -lw_ / 2, h / 2 - 125); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def sc_vote(ctx, t, d):
    vcard(ctx, 780, 900, 440, 640, '١', 'الباب', door_icon, a=ease(t / 0.4))
    vcard(ctx, 300, 900, 440, 640, '٢', 'السطح', roof_icon, a=ease((t - 1.5) / 0.4))

# (start, fn, title lines, hud)  — times are voice-relative (before OFF)
SC = [
    (0.00,  sc_hook,     [('الساعة الثالثة فجرًا…', (1, 1, 1)), ('إلا أنتِ', GOLD)], 'اليوم ١ · ٠٣:٠٠'),
    (5.38,  sc_name,     [('آخر امرأة في العالم', (1, 1, 1))], 'اليوم ١ · ٠٣:٠٠'),
    (10.78, sc_knows,    [('لا أحد يعرف…', (1, 1, 1)), ('لكنكِ تعرفين', GOLD)], 'اليوم ١ · ٠٥:٥٩'),
    (15.28, sc_men,      [('رسالة واحدة…', (1, 1, 1)), ('إلى كل رجل على الأرض', GOLD)], 'اليوم ١ · ٠٦:١٣'),
    (25.68, sc_rule1,    [('القاعدة ١', GOLD)], 'الرسالة · القاعدة ١'),
    (31.98, sc_rule2,    [('القاعدة ٢', GOLD)], 'الرسالة · القاعدة ٢'),
    (35.52, sc_rule3,    [('القاعدة ٣', RED)], 'الرسالة · القاعدة ٣'),
    (40.08, sc_whatsapp, [('مجموعة العمارة', (1, 1, 1))], 'اليوم ١ · ٠٦:٤٠'),
    (48.24, sc_neighbor, [('أبو سامي يكتب…', (1, 1, 1))], 'اليوم ١ · ٠٦:٤٨'),
    (53.66, sc_lightoff, [('متأخرة…', (1, 1, 1))], 'اليوم ١ · ٠٦:٤٩'),
    (55.92, sc_opposite, [('العمارة المقابلة', (1, 1, 1))], 'اليوم ١ · ٠٦:٥٠'),
    (61.16, sc_door,     [('ثلاث طرقات…', (1, 1, 1))], 'اليوم ١ · ٠٦:٥٢'),
    (66.72, sc_brother,  [('أخوكِ…', (1, 1, 1)), ('الذي رباكِ', GOLD)], 'اليوم ١ · ٠٦:٥٢'),
    (69.24, sc_bphone,   [('على هاتفه…', (1, 1, 1)), ('سطر إضافي', RED)], 'هاتف أخيكِ'),
    (77.20, sc_vote,     [('ماذا تفعلين؟', (1, 1, 1))], 'اليوم ١ · ٠٦:٥٣'),
]

CAPS = [
    (0.00, 4.12, 'في الساعة الثالثة فجرًا… اختفت كل نساء العالم.', 'العالم.'),
    (4.12, 5.38, 'إلا أنتِ.', 'أنتِ.'),
    (5.38, 8.12, 'ليان. ٢٢ عامًا.', 'ليان.'),
    (8.12, 10.78, 'الطابق الرابع، الشقة ١٢.', '١٢.'),
    (10.78, 13.34, 'لا أحد يعرف من هي آخر امرأة.', 'آخر'),
    (13.34, 15.28, 'لكنكِ تعرفين.', 'تعرفين.'),
    (15.28, 18.64, 'الساعة ٦:١٣…', '٦:١٣…'),
    (18.64, 22.16, 'تصل رسالة إلى هاتف كل رجل على الأرض.', 'رسالة'),
    (22.16, 25.68, '٤ مليارات رجل… نفس الكلمات.', 'مليارات'),
    (25.68, 27.42, 'القاعدة الأولى:', 'الأولى:'),
    (27.42, 31.98, 'أحضروها إلى البرج خلال ٧ أيام… وتعود كل النساء.', 'البرج'),
    (31.98, 33.28, 'القاعدة الثانية:', 'الثانية:'),
    (33.28, 35.52, 'يجب أن تأتي بإرادتها.', 'بإرادتها.'),
    (35.52, 37.38, 'القاعدة الثالثة:', 'الثالثة:'),
    (37.38, 40.08, 'لا تصدقوا أي كلمة تقولها.', 'تصدقوا'),
    (40.08, 42.88, 'الساعة ٦:٤٠.', '٦:٤٠.'),
    (42.88, 46.30, 'مجموعة العمارة على الواتساب… ٤٠ رجلًا.', '٤٠'),
    (46.30, 48.24, 'ولا أحد يكتب شيئًا.', 'شيئًا.'),
    (48.24, 50.80, 'ثم يكتب جارك أبو سامي:', 'سامي:'),
    (50.80, 53.66, 'الشقة ١٢… الضوء ما زال مضاءً.', 'الضوء'),
    (53.66, 55.92, 'تطفئين الضوء. متأخرة.', 'متأخرة.'),
    (55.92, 57.62, 'في العمارة المقابلة…', 'المقابلة…'),
    (57.62, 61.16, '١٧ شاشة هاتف تضيء خلف الستائر.', '١٧'),
    (61.16, 63.24, 'ثلاث طرقات على الباب.', 'طرقات'),
    (63.24, 66.72, 'صوت أخيك: ليان… افتحي. أنا.', 'أخيك:'),
    (66.72, 69.24, 'أخوك الذي رباكِ بعد موت أبيك.', 'رباكِ'),
    (69.24, 72.30, 'لكن على هاتفه نفس الرسالة…', 'الرسالة…'),
    (72.30, 75.10, 'وتحتها سطر لم يصل لأحد غيره:', 'غيره:'),
    (75.10, 77.20, 'هي ستكذب عليك أولًا.', 'ستكذب'),
    (77.20, 80.28, 'هل تفتحين الباب؟ أم تهربين من السطح؟', 'الباب؟'),
    (80.28, 82.60, 'اكتبوا ١ أو ٢.', '١'),
]

def main():
    out = sys.argv[1]
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    starts = [s[0] + OFF for s in SC]; starts[0] = 0.0
    ends = starts[1:] + [END]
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
        t = fi / FPS
        si = max(i for i in range(len(SC)) if starts[i] <= t)
        _, fn, title, hudtxt = SC[si]
        lt = t - starts[si]; d = ends[si] - starts[si]
        ctx.set_source_surface(bg); ctx.paint()
        ctx.save(); fn(ctx, lt, d); ctx.restore()
        vignette(ctx)
        hud(ctx, hudtxt)
        ts, tw, th = text_block([(tx, c, set(), GOLD) for tx, c in title], 74 if si == 0 else 86, FONT_XB, maxw=980)
        draw_layer(ctx, ts, W / 2, 200 + th / 2 - 40, tw, th, alpha=ease(lt / 0.25))
        vt = t - OFF
        for c0, c1, txt, hl in CAPS:
            if c0 - 0.05 <= vt < c1:
                cs, cw, ch = text_block([(txt, (1, 1, 1), {hl}, GOLD)], 52, FONT_B, maxw=900)
                draw_layer(ctx, cs, W / 2, 1530, cw, ch)
                break
        if si == 0:
            rgb(ctx, (0, 0, 0), 1 - ease(t / 0.9)); ctx.paint()
        elif lt < 0.12:
            rgb(ctx, (0, 0, 0), 0.6 * (1 - lt / 0.12)); ctx.paint()
        if END - t < 0.7:
            rgb(ctx, (0, 0, 0), 1 - (END - t) / 0.7); ctx.paint()
        surf.flush()
        if only is None: ff.stdin.write(bytes(surf.get_data()))
        else: surf.write_to_png(f'{out}_{t:05.1f}.png')
    if only is None:
        ff.stdin.close(); ff.wait()
    print('done', nframes / FPS)

if __name__ == '__main__':
    main()
