import math, random, sys, subprocess
import cairo
from render import (W, H, FPS, ease, lerp, rgb, circle, rrect, glow, face, figure, moon, stars, text_block,
                    draw_layer, phone, vignette, background, FONT_XB, FONT_B, INK, LINE, ORANGE, GOLD, RED, LAMP)
from lw2 import hud, ar, counter_box

END = 66.85 + 0.9
DAD = (0.26, 0.29, 0.40)
BRO = (0.25, 0.34, 0.40)
GREEN = (0.30, 0.62, 0.42)

def dad_face(ctx, x, y, r, kind='smile', ghost=1.0):
    face(ctx, x, y, r, kind)
    rgb(ctx, LINE, 0.85 * ghost); ctx.set_line_width(r * 0.1); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r * 0.32, y + r * 0.28); ctx.curve_to(x - r * 0.1, y + r * 0.18, x + r * 0.1, y + r * 0.18, x + r * 0.32, y + r * 0.28); ctx.stroke()
    ctx.set_line_width(r * 0.06)
    for sx in (-1, 1):
        ctx.move_to(x + sx * r * 0.18, y - r * 0.42); ctx.line_to(x + sx * r * 0.55, y - r * 0.46); ctx.stroke()

def dad(ctx, x, y, s, kind='smile', arm=0.0):
    figure(ctx, x, y, s, shirt=DAD, kind=kind, arm=arm)
    hr = 26 * s; sh = y - 158 * s
    dad_face(ctx, x, sh - hr - 4 * s, hr, kind)

def bro(ctx, x, y, s, kind='neutral', arm=0.0):
    figure(ctx, x, y, s, shirt=BRO, kind=kind, arm=arm, tuft=True)

def you(ctx, x, y, s, kind='neutral', arm=0.0):
    figure(ctx, x, y, s, shirt=ORANGE, kind=kind, arm=arm)

def call_screen(name, sub, t, ring=True):
    def scr(c):
        s, w, h = text_block([(name, (1, 1, 1), set(), GOLD)], 80, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -330); c.paint()
        pulse = 0.55 + 0.45 * abs(math.sin(t * 4)) if ring else 1.0
        s, w, h = text_block([(sub, LINE, set(), GOLD)], 40, FONT_B, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -235); c.paint_with_alpha(pulse)
        if ring:
            for k in range(2):
                rr = 110 + ((t * 90 + k * 60) % 120)
                rgb(c, LINE, max(0, 0.5 - (rr - 110) / 240)); c.set_line_width(4); circle(c, 0, -20, rr); c.stroke()
        rgb(c, (0.3, 0.33, 0.45)); circle(c, 0, -20, 105); c.fill()
        c.save(); circle(c, 0, -20, 105); c.clip()
        rgb(c, DAD); c.arc(0, 110, 95, math.pi, 2 * math.pi); c.fill()
        dad_face(c, 0, -40, 55, 'smile')
        c.restore()
        rgb(c, RED); circle(c, -100, 280, 50); c.fill()
        rgb(c, GREEN); circle(c, 100, 280, 50); c.fill()
        rgb(c, (1, 1, 1)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-122, 280); c.line_to(-78, 280); c.stroke()
        c.move_to(85, 268); c.line_to(100, 290); c.line_to(118, 268); c.stroke()
    return scr

def door(ctx, t, knocks=(), dx=290, dy=420, dw=500, dh=1060, shadows=True):
    shake = 0
    for k in knocks:
        if k <= t < k + 0.12: shake = 7 * math.sin((t - k) * 120)
    dx += shake
    rgb(ctx, (0.17, 0.14, 0.15)); ctx.rectangle(dx, dy, dw, dh); ctx.fill()
    rgb(ctx, (0.25, 0.21, 0.22)); ctx.set_line_width(8)
    ctx.rectangle(dx + dw * 0.1, dy + dh * 0.06, dw * 0.8, dh * 0.36); ctx.stroke()
    ctx.rectangle(dx + dw * 0.1, dy + dh * 0.49, dw * 0.8, dh * 0.44); ctx.stroke()
    rgb(ctx, (0.6, 0.62, 0.7)); circle(ctx, dx + dw - dw * 0.12, dy + dh * 0.53, dw * 0.036); ctx.fill()
    gy = dy + dh
    g = cairo.LinearGradient(0, gy, 0, gy + dh * 0.17)
    g.add_color_stop_rgba(0, *LAMP, 0.55); g.add_color_stop_rgba(1, *LAMP, 0)
    ctx.set_source(g); ctx.rectangle(dx, gy, dw, dh * 0.17); ctx.fill()
    rgb(ctx, LAMP, 0.9); ctx.rectangle(dx, gy - 6, dw, 8); ctx.fill()
    if shadows:
        rgb(ctx, (0.02, 0.02, 0.05))
        ctx.rectangle(dx + dw * 0.3, gy - 6, dw * 0.14, 8); ctx.fill(); ctx.rectangle(dx + dw * 0.56, gy - 6, dw * 0.14, 8); ctx.fill()

def room_bg(ctx):
    rgb(ctx, (0.06, 0.065, 0.14)); ctx.paint()
    rgb(ctx, (0.035, 0.04, 0.09)); ctx.rectangle(0, 1480, W, 500); ctx.fill()

def car(ctx, x, y, s, rot=0.0, lit=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rgb(ctx, (0.13, 0.14, 0.24)); rrect(ctx, -220, -70, 440, 110, 30); ctx.fill()
    rgb(ctx, (0.13, 0.14, 0.24)); rrect(ctx, -120, -150, 230, 100, 40); ctx.fill()
    rgb(ctx, (0.25, 0.3, 0.45), 0.8); rrect(ctx, -100, -135, 90, 70, 14); ctx.fill(); rrect(ctx, 5, -135, 90, 70, 14); ctx.fill()
    rgb(ctx, (0.9, 0.92, 1.0), 0.6); ctx.set_line_width(3)
    for a in range(5):
        ctx.move_to(40, -100); ctx.line_to(40 + math.cos(a * 1.3) * 45, -100 + math.sin(a * 1.3) * 30); ctx.stroke()
    rgb(ctx, INK); circle(ctx, -130, 45, 42); ctx.fill(); circle(ctx, 130, 45, 42); ctx.fill()
    rgb(ctx, RED, 0.9 * lit); rrect(ctx, -225, -50, 18, 30, 4); ctx.fill()
    glow(ctx, -225, -35, 60, RED, 0.4 * lit)
    rgb(ctx, LAMP, lit); rrect(ctx, 205, -50, 18, 26, 4); ctx.fill()
    ctx.restore()

# ------------------------------------------------------------------ scenes
def sc_hook(ctx, t, d):
    room_bg(ctx)
    door(ctx, t, dx=640, dy=520, dw=330, dh=700)
    shake = 6 * math.sin(t * 70) if (t % 0.8) < 0.35 else 0
    phone(ctx, 420 + shake, 1000, 1.0, call_screen('أبي', 'يتصل…', t))
    s, w, h = text_block([('٣:١٧', LINE, set(), GOLD)], 60, FONT_XB, maxw=300, shadow=True)
    draw_layer(ctx, s, 805, 450, w, h)

def sc_knock(ctx, t, d):
    room_bg(ctx)
    door(ctx, t, knocks=(0.1, 0.45, 0.8))

def sc_split(ctx, t, d):
    room_bg(ctx)
    ctx.save(); ctx.rectangle(0, 0, W / 2, H); ctx.clip()
    phone(ctx, W / 4, 980, 0.95, call_screen('أبي', 'يتصل…', t)); ctx.restore()
    ctx.save(); ctx.rectangle(W / 2, 0, W / 2, H); ctx.clip()
    door(ctx, t, dx=W / 2 + 60, dy=560, dw=420, dh=880); ctx.restore()
    rgb(ctx, LINE, 0.5); ctx.set_line_width(4); ctx.move_to(W / 2, 420); ctx.line_to(W / 2, 1460); ctx.stroke()
    s, w, h = text_block([('؟', GOLD, set(), GOLD)], 160, FONT_XB, maxw=200, shadow=True)
    draw_layer(ctx, s, W / 2, 960, w, h, alpha=ease((t - 0.6) / 0.3))

def sc_crash(ctx, t, d):
    stars(ctx, 2, 40, 900, 0.4)
    rgb(ctx, (0.04, 0.045, 0.1)); ctx.rectangle(0, 1150, W, 900); ctx.fill()
    rgb(ctx, (0.12, 0.13, 0.22)); ctx.rectangle(760, 500, 26, 680); ctx.fill()
    glow(ctx, 773, 520, 200, LAMP, 0.25 * (0.6 + 0.4 * (int(t * 9) % 4 != 0)))
    car(ctx, 520 + 10 * math.sin(t * 40) * max(0, 1 - t), 1110, 1.25, rot=-0.12, lit=0.5 + 0.5 * (int(t * 7) % 3 != 0))
    for i in range(6):
        sx = 700 + i * 12; sy = 1020 - ((t * 60 + i * 40) % 260)
        rgb(ctx, (0.6, 0.62, 0.7), 0.12); circle(ctx, sx + math.sin(sy / 40) * 20, sy, 30 + i * 4); ctx.fill()

def sc_rooms(ctx, t, d):
    room_bg(ctx)
    rgb(ctx, (0.08, 0.085, 0.17)); ctx.rectangle(60, 520, 460, 900); ctx.fill(); ctx.rectangle(560, 520, 460, 900); ctx.fill()
    rgb(ctx, LINE, 0.2); ctx.set_line_width(4); ctx.rectangle(60, 520, 460, 900); ctx.stroke(); ctx.rectangle(560, 520, 460, 900); ctx.stroke()
    # beds
    for bx in (100, 600):
        rgb(ctx, (0.16, 0.17, 0.28)); rrect(ctx, bx, 1200, 380, 110, 16); ctx.fill()
        rgb(ctx, (0.75, 0.77, 0.85), 0.8); rrect(ctx, bx + 10, 1180, 90, 40, 14); ctx.fill()
    # brother lying awake (right), you (left)
    ctx.save(); ctx.translate(655, 1170); face(ctx, 0, 0, 44, 'neutral', look=-0.8 * min(1, t / 2)); ctx.restore()
    rgb(ctx, BRO); rrect(ctx, 700, 1160, 260, 50, 20); ctx.fill()
    ctx.save(); ctx.translate(155, 1170); face(ctx, 0, 0, 44, 'neutral'); ctx.restore()
    rgb(ctx, ORANGE); rrect(ctx, 200, 1160, 260, 50, 20); ctx.fill()
    # dad photo with black ribbon on the wall between
    px, py = 690, 680
    rgb(ctx, (0.55, 0.5, 0.42)); ctx.rectangle(px, py, 200, 240); ctx.fill()
    rgb(ctx, (0.22, 0.2, 0.22)); ctx.rectangle(px + 14, py + 14, 172, 212); ctx.fill()
    ctx.save(); ctx.rectangle(px + 14, py + 14, 172, 212); ctx.clip()
    rgb(ctx, DAD); ctx.arc(px + 100, py + 260, 90, math.pi, 2 * math.pi); ctx.fill()
    dad_face(ctx, px + 100, py + 110, 55, 'smile'); ctx.restore()
    rgb(ctx, INK); ctx.set_line_width(22); ctx.move_to(px + 120, py); ctx.line_to(px + 200, py + 80); ctx.stroke()

def sc_bill(ctx, t, d):
    def scr(c):
        s, w, h = text_block([('الفاتورة الشهرية', (1, 1, 1), set(), GOLD)], 36, FONT_XB, maxw=360, shadow=False)
        c.set_source_surface(s, -w / 2, -330); c.paint()
        rgb(c, (0.85, 0.87, 0.93)); rrect(c, -165, -230, 330, 440, 24); c.fill()
        rows = [('الرقم: أبي', INK), ('٤٩ ريال', INK), ('مدفوعة', (0.2, 0.45, 0.3)), ('الشهر ٣٦', RED)]
        y = -210
        for i, (txt, col) in enumerate(rows):
            a = ease((t - 0.2 - i * 0.6) / 0.25)
            s, w, h = text_block([(txt, col, set(), GOLD)], 46, FONT_XB, maxw=300, shadow=False)
            c.set_source_surface(s, -w / 2, y); c.paint_with_alpha(a); y += 95
    phone(ctx, W / 2, 980, 1.2, scr)

def sc_voicemail(ctx, t, d):
    room_bg(ctx)
    glow(ctx, 600, 1000, 300, (0.7, 0.8, 1.0), 0.25)
    you(ctx, 520, 1430, 3.0, kind='neutral', arm=2.6)
    rgb(ctx, (0.8, 0.88, 1.0)); rrect(ctx, 650, 855, 36, 66, 8); ctx.fill()
    # voicemail bubble
    bx, by = 560, 520
    rgb(ctx, (0.85, 0.87, 0.93)); rrect(ctx, bx - 40, by, 470, 170, 30); ctx.fill()
    s, w, h = text_block([('البريد الصوتي · أبي', INK, set(), GOLD)], 36, FONT_XB, maxw=430, shadow=False)
    ctx.set_source_surface(s, bx + 190 - w / 2, by - 20); ctx.paint()
    for i in range(14):
        hh = 14 + 40 * abs(math.sin(t * 6 + i * 0.9))
        rgb(ctx, DAD); rrect(ctx, bx + i * 28, by + 115 - hh / 2, 14, hh, 6); ctx.fill()

def sc_clock(ctx, t, d):
    cx, cy, r = W / 2, 960, 330
    glow(ctx, cx, cy, 520, (0.7, 0.78, 1.0), 0.15)
    rgb(ctx, (0.92, 0.93, 0.97)); circle(ctx, cx, cy, r); ctx.fill()
    rgb(ctx, INK); ctx.set_line_width(6)
    for i in range(12):
        a = i * math.pi / 6
        ctx.move_to(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82); ctx.line_to(cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94); ctx.stroke()
    ha = -math.pi / 2 + (3 + 17 / 60) * math.pi / 6
    ma = -math.pi / 2 + 17 * math.pi / 30
    sa = -math.pi / 2 + (int(t) + 50) * math.pi / 30
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(18); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ha) * r * 0.5, cy + math.sin(ha) * r * 0.5); ctx.stroke()
    ctx.set_line_width(11); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ma) * r * 0.75, cy + math.sin(ma) * r * 0.75); ctx.stroke()
    rgb(ctx, RED); ctx.set_line_width(4); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(sa) * r * 0.85, cy + math.sin(sa) * r * 0.85); ctx.stroke()
    rgb(ctx, INK); circle(ctx, cx, cy, 16); ctx.fill()

def sc_ring(ctx, t, d):
    room_bg(ctx)
    shake = 7 * math.sin(t * 70) if (t % 0.8) < 0.35 else 0
    phone(ctx, W / 2 + shake, 980, 1.2, call_screen('أبي', 'يتصل…', t))

def sc_live(ctx, t, d):
    def scr(c):
        s, w, h = text_block([('أبي', (1, 1, 1), set(), GOLD)], 80, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -330); c.paint()
        sec = int(t) + 1
        s, w, h = text_block([(f'٠٠:{ar(sec).rjust(2, "٠")}', GREEN, set(), GOLD)], 46, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -235); c.paint()
        for i in range(11):
            hh = 20 + 120 * abs(math.sin(t * 7 + i * 0.7)) * (0.5 + 0.5 * math.sin(i))
            rgb(c, LINE); rrect(c, -150 + i * 28, 20 - hh / 2, 14, hh, 6); c.fill()
        s, w, h = text_block([('ليس تسجيلًا', RED, set(), GOLD)], 44, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, 190); c.paint_with_alpha(ease((t - 0.5) / 0.3))
    room_bg(ctx)
    phone(ctx, W / 2, 980, 1.2, scr)

def sc_listen(ctx, t, d):
    z = 1 + 0.06 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 1000); ctx.scale(z, z); ctx.translate(-W / 2, -1000)
    glow(ctx, 760, 900, 380, (0.7, 0.8, 1.0), 0.25)
    rgb(ctx, ORANGE); ctx.arc(W / 2, 1650, 430, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, W / 2, 960, 270, 'scared', look=0.5)
    rgb(ctx, INK); rrect(ctx, 760, 760, 110, 230, 26); ctx.fill()
    rgb(ctx, (0.8, 0.88, 1.0), 0.9); rrect(ctx, 772, 775, 86, 200, 18); ctx.fill()
    ctx.restore()

def sc_knock2(ctx, t, d):
    room_bg(ctx)
    door(ctx, t, knocks=(0.2, 0.65, 1.1))
    if t > 3.6:
        s, w, h = text_block([('افتح.', (1, 1, 1), set(), GOLD)], 90, FONT_XB, maxw=600, shadow=True)
        draw_layer(ctx, s, W / 2, 1000, w, h, alpha=ease((t - 3.6) / 0.2))

def family_photo(ctx, t, ghost_bro=0.0, ghost_dad=0.0):
    z = 1 + 0.05 * ease(t / 4)
    ctx.save(); ctx.translate(W / 2, 980); ctx.scale(z, z); ctx.rotate(-0.025); ctx.translate(-W / 2, -980)
    rgb(ctx, (0.8, 0.78, 0.74)); ctx.rectangle(130, 520, 820, 900); ctx.fill()
    g = cairo.LinearGradient(0, 560, 0, 1290)
    g.add_color_stop_rgb(0, 0.3, 0.27, 0.27); g.add_color_stop_rgb(1, 0.16, 0.14, 0.16)
    ctx.set_source(g); ctx.rectangle(170, 560, 740, 720); ctx.fill()
    ctx.save(); ctx.rectangle(170, 560, 740, 720); ctx.clip()
    glow(ctx, 760, 640, 300, LAMP, 0.3)
    ctx.push_group(); dad(ctx, 360, 1270, 2.5, 'smile'); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - 0.85 * ghost_dad)
    ctx.push_group(); bro(ctx, 560, 1270, 2.2, 'smile'); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - 0.85 * ghost_bro)
    you(ctx, 740, 1270, 2.0, 'smile')
    ctx.restore()
    s, w, h = text_block([('٢٠٢٣', (0.35, 0.33, 0.33), set(), GOLD)], 44, FONT_XB, maxw=300, shadow=False)
    draw_layer(ctx, s, W / 2, 1345, w, h)
    ctx.restore()

def sc_whisper(ctx, t, d):
    family_photo(ctx, t, ghost_bro=ease((t - 1.5) / 0.8))

def sc_cry(ctx, t, d):
    if t < 3.5:
        room_bg(ctx); door(ctx, t)
        for i in range(3):
            yy = 1490 + ((t * 80 + i * 50) % 120)
            rgb(ctx, (0.7, 0.8, 1.0), 0.5); circle(ctx, 540 + (i - 1) * 60, yy, 6); ctx.fill()
    else:
        family_photo(ctx, t, ghost_dad=ease((t - 3.6) / 0.8))

def sc_both(ctx, t, d):
    room_bg(ctx)
    ctx.save(); ctx.rectangle(0, 0, W / 2, H); ctx.clip()
    phone(ctx, W / 4, 900, 0.8, call_screen('أبي', 'مكالمة جارية', t, ring=False)); ctx.restore()
    ctx.save(); ctx.rectangle(W / 2, 0, W / 2, H); ctx.clip()
    door(ctx, t, dx=W / 2 + 90, dy=560, dw=360, dh=720); ctx.restore()
    rgb(ctx, LINE, 0.5); ctx.set_line_width(4); ctx.move_to(W / 2, 420); ctx.line_to(W / 2, 1460); ctx.stroke()
    marks = [(0.5, 'اسمك'), (2.6, 'السيارة')]
    for i, (at, txt) in enumerate(marks):
        a = ease((t - at) / 0.25)
        s, w, h = text_block([(txt, GOLD, set(), GOLD)], 52, FONT_XB, maxw=400, shadow=True)
        for xx in (W / 4, 3 * W / 4):
            yy = 1310 + i * 80
            draw_layer(ctx, s, xx + 30, yy, w, h, alpha=a)
            if a > 0:
                cx = xx + 30 - (w - 80) / 2 - 45
                rgb(ctx, GOLD, a); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.move_to(cx - 18, yy + 2); ctx.line_to(cx - 4, yy + 16); ctx.line_to(cx + 20, yy - 14); ctx.stroke()

def sc_battery(ctx, t, d):
    cx, cy = W / 2, 960
    blink = 1.0 if int(t * 3) % 2 == 0 else 0.35
    rgb(ctx, LINE, 0.9); ctx.set_line_width(16); rrect(ctx, cx - 300, cy - 150, 560, 300, 40); ctx.stroke()
    rgb(ctx, LINE, 0.9); rrect(ctx, cx + 270, cy - 60, 40, 120, 12); ctx.fill()
    glow(ctx, cx - 255, cy, 160, RED, 0.4 * blink)
    rgb(ctx, RED, blink); rrect(ctx, cx - 275, cy - 125, 40, 250, 12); ctx.fill()
    s, w, h = text_block([('3%', RED, set(), GOLD)], 150, FONT_XB, maxw=500, shadow=True)
    draw_layer(ctx, s, cx + 20, cy + 5, w, h, alpha=blink)

def phone_icon(c):
    rgb(c, INK); rrect(c, -55, -95, 110, 190, 18); c.fill()
    rgb(c, (0.3, 0.33, 0.45)); rrect(c, -46, -82, 92, 164, 12); c.fill()
    c.save(); rrect(c, -46, -82, 92, 164, 12); c.clip()
    rgb(c, DAD); c.arc(0, 70, 50, math.pi, 2 * math.pi); c.fill()
    dad_face(c, 0, -5, 30, 'smile'); c.restore()

def door_icon(c):
    rgb(c, (0.17, 0.14, 0.15)); c.rectangle(-60, -100, 120, 200); c.fill()
    rgb(c, (0.6, 0.62, 0.7)); circle(c, 38, 5, 9); c.fill()
    rgb(c, LAMP, 0.85); c.rectangle(-60, 100, 120, 6); c.fill()
    rgb(c, (0.02, 0.02, 0.05)); c.rectangle(-30, 100, 18, 6); c.fill(); c.rectangle(10, 100, 18, 6); c.fill()

def vcard(ctx, x, y, w, h, num, label, icon, a=1.0, hi=0.0, lsize=56):
    ctx.save(); ctx.translate(x, y); ctx.push_group()
    rgb(ctx, (0.06, 0.07, 0.16)); rrect(ctx, -w / 2, -h / 2, w, h, 22); ctx.fill_preserve()
    rgb(ctx, GOLD if hi > 0.5 else LINE, 0.9 if hi > 0.5 else 0.55); ctx.set_line_width(6); ctx.stroke()
    ctx.save(); ctx.translate(0, 0); ctx.scale(1.5, 1.5); icon(ctx); ctx.restore()
    ns, nw, nh = text_block([(num, GOLD, set(), GOLD)], 100, FONT_XB, maxw=200, shadow=False)
    ctx.set_source_surface(ns, -nw / 2, -h / 2 - 30); ctx.paint()
    ls, lw_, lh = text_block([(label, (1, 1, 1), set(), GOLD)], lsize, FONT_XB, maxw=400, shadow=False)
    ctx.set_source_surface(ls, -lw_ / 2, h / 2 - 130); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def sc_vote(ctx, t, d):
    hi1 = 1.0 if 1.2 < t < 2.6 else 0.0
    hi2 = 1.0 if t >= 2.6 else 0.0
    vcard(ctx, 780, 920, 440, 660, '١', 'أبوك', phone_icon, a=ease(t / 0.25), hi=hi1)
    vcard(ctx, 300, 920, 440, 660, '٢', 'أخوك', door_icon, a=ease(t / 0.25), hi=hi2)

SC = [
    (0.00,  sc_hook,      [('أبوك الميت يتصل…', (1, 1, 1))]),
    (1.98,  sc_knock,     [('وأخوك يطرق الباب', (1, 1, 1))]),
    (4.74,  sc_split,     [('واحد منهما فقط…', (1, 1, 1)), ('حقيقي', GOLD)]),
    (7.74,  sc_crash,     [('قبل ٣ سنوات…', (1, 1, 1))]),
    (11.50, sc_rooms,     [('أخوك نجا…', (1, 1, 1))]),
    (16.18, sc_bill,      [('ما زلت تدفع…', (1, 1, 1))]),
    (19.64, sc_voicemail, [('فقط لتسمع صوته', (1, 1, 1))]),
    (23.08, sc_clock,     [('الساعة ٣:١٧', (1, 1, 1))]),
    (26.58, sc_ring,      [('رقمه يتصل…', (1, 1, 1))]),
    (28.56, sc_live,      [('وهذه المرة…', (1, 1, 1))]),
    (31.26, sc_listen,    [('لا تفتح الباب', (1, 1, 1)), ('لأخيك', GOLD)]),
    (34.96, sc_knock2,    [('ثلاث طرقات…', (1, 1, 1))]),
    (41.66, sc_whisper,   [('أخوك مات معي…', (1, 1, 1))]),
    (47.46, sc_cry,       [('أبوك هو الذي مات…', (1, 1, 1))]),
    (53.66, sc_both,      [('الاثنان يعرفان…', (1, 1, 1))]),
    (59.14, sc_battery,   [('البطارية…', (1, 1, 1))]),
    (62.26, sc_vote,      [('من تصدق؟', (1, 1, 1))]),
]

CAPS = [
    (0.00, 1.98, 'أبوك الميت يتصل بك…', 'الميت'),
    (1.98, 4.74, 'وأخوك يطرق الباب.', 'يطرق'),
    (4.74, 7.74, 'واحد منهما فقط… حقيقي.', 'حقيقي.'),
    (7.74, 11.50, 'أبوك مات قبل ٣ سنوات في حادث سيارة.', 'حادث'),
    (11.50, 12.96, 'وأخوك نجا…', 'نجا…'),
    (12.96, 16.18, 'ومن يومها ينام في الغرفة المجاورة.', 'المجاورة.'),
    (16.18, 19.64, 'ما زلت تدفع فاتورة رقم أبيك كل شهر…', 'فاتورة'),
    (19.64, 23.08, 'فقط لتسمع صوته في البريد الصوتي.', 'صوته'),
    (23.08, 26.58, 'الليلة، الساعة ٣:١٧…', '٣:١٧…'),
    (26.58, 28.56, 'رقمه يتصل.', 'يتصل.'),
    (28.56, 31.26, 'وهذه المرة… ليس تسجيلًا.', 'تسجيلًا.'),
    (31.26, 32.30, '«اسمعني يا ولدي…', 'ولدي…'),
    (32.30, 34.96, 'لا تفتح الباب لأخيك.»', 'لأخيك.»'),
    (34.96, 38.56, 'ثم… ثلاث طرقات على باب غرفتك.', 'طرقات'),
    (38.56, 41.66, 'أخوك: «مع من تتكلم؟ افتح.»', 'افتح.»'),
    (41.66, 43.16, 'أبوك يهمس:', 'يهمس:'),
    (43.16, 45.10, '«أخوك مات معي في السيارة…', 'مات'),
    (45.10, 47.46, 'الذي خلف الباب ليس هو.»', 'ليس'),
    (47.46, 49.14, 'وأخوك يبكي خلف الباب:', 'يبكي'),
    (49.14, 50.96, '«أبوك هو الذي مات…', 'مات…'),
    (50.96, 53.66, 'والذي على الهاتف ليس هو.»', 'ليس'),
    (53.66, 56.08, 'الاثنان يعرفان اسمك وأنت صغير.', 'اسمك'),
    (56.08, 59.14, 'الاثنان يعرفان لون السيارة.', 'السيارة.'),
    (59.14, 62.26, 'بطارية الهاتف: 3%.', '3%.'),
    (62.26, 63.24, 'من تصدق؟', 'تصدق؟'),
    (63.24, 99.0, 'اكتب ١ لأبيك… أو ٢ لأخيك.', '١'),
]

def main():
    out = sys.argv[1]
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    starts = [s[0] for s in SC]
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
        _, fn, title = SC[si]
        lt = t - starts[si]; d = ends[si] - starts[si]
        ctx.set_source_surface(bg); ctx.paint()
        ctx.save(); fn(ctx, lt, d); ctx.restore()
        vignette(ctx)
        hud(ctx, 'من تصدق؟  ١ أبوك · ٢ أخوك')
        ts, tw, th = text_block([(tx, c, set(), GOLD) for tx, c in title], 92, FONT_XB, maxw=980)
        draw_layer(ctx, ts, W / 2, 205 + th / 2 - 40, tw, th, alpha=1.0 if si == 0 else ease(lt / 0.15))
        for c0, c1, txt, hl in CAPS:
            if c0 - 0.05 <= t < c1:
                cs, cw, ch = text_block([(txt, (1, 1, 1), {hl}, GOLD)], 54, FONT_B, maxw=900)
                draw_layer(ctx, cs, W / 2, 1540, cw, ch)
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
