import math, json, subprocess, sys, random
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 24
P = '/home/user/wurdest-du-eher/werkstatt'
FONT_XB = P + '/fonts/Tajawal-ExtraBold.ttf'
FONT_B = P + '/fonts/Tajawal-Bold.ttf'

# palette (dark, one accent per scene)
NAVY_TOP = (0.20, 0.23, 0.34)
NAVY_MID = (0.07, 0.085, 0.21)
NAVY_BOT = (0.024, 0.047, 0.13)
INK = (0.04, 0.05, 0.10)
LINE = (0.80, 0.84, 0.95)
ORANGE = (0.85, 0.47, 0.25)
GOLD = (0.96, 0.75, 0.33)
RED = (0.88, 0.22, 0.25)
LAMP = (1.0, 0.85, 0.55)

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- text layers
_cache = {}
def pil_to_surface(img):
    img = img.convert('RGBA')
    a = np.array(img).astype(np.float32)
    al = a[..., 3:4] / 255.0
    rgb = a[..., :3] * al
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]).astype(np.uint8)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride), dtype=np.uint8)
    buf[:, :w * 4] = bgra.reshape(h, w * 4)
    surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
    return surf

def rgb255(c): return tuple(int(v * 255) for v in c)

def text_block(lines, size, font=FONT_XB, maxw=960, shadow=True, align='center', gap=1.25):
    """lines: list of (text, color, highlight_words(set), hl_color). Returns surface, w, h."""
    key = (json.dumps([[l[0], l[1], sorted(l[2]), l[3]] for l in lines]), size, font, maxw, shadow)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(font, size)
    space = f.getlength(' ', direction='rtl', language='ar') or size * 0.25
    rows = []  # each row: list of (word, color)
    for text, col, hls, hlc in lines:
        words = text.split(' ')
        row, roww = [], 0
        for wd in words:
            ww = f.getlength(wd, direction='rtl', language='ar')
            clean = wd.strip('…،.!؟:')
            c = hlc if (clean in hls or wd in hls) else col
            if row and roww + space + ww > maxw:
                rows.append(row); row, roww = [], 0
            row.append((wd, c, ww)); roww += (space if len(row) > 1 else 0) + ww
        if row: rows.append(row)
    lh = int(size * gap)
    pad = 40
    img = Image.new('RGBA', (maxw + 2 * pad, lh * len(rows) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for ri, row in enumerate(rows):
        total = sum(w for _, _, w in row) + space * (len(row) - 1)
        x = pad + (maxw - total) / 2 + total  # start at right edge
        y = pad + ri * lh
        for wd, c, ww in row:
            x -= ww
            d.text((x, y), wd, font=f, fill=rgb255(c) + (255,), direction='rtl', language='ar')
            x -= space
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        alpha = img.split()[3].filter(ImageFilter.GaussianBlur(size * 0.12))
        alpha = alpha.point(lambda v: min(255, int(v * 2.2)))
        sh.paste((4, 7, 22, 255), (0, 0), alpha)
        sh.alpha_composite(img)
        img = sh
    s = pil_to_surface(img)
    res = (s, img.size[0], img.size[1])
    _cache[key] = res
    return res

def draw_layer(ctx, surf, cx, cy, w, h, alpha=1.0, scale=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale)
    ctx.set_source_surface(surf, -w / 2, -h / 2); ctx.paint_with_alpha(alpha); ctx.restore()

# ---------------------------------------------------------------- primitives
def rgb(ctx, c, a=1.0): ctx.set_source_rgba(c[0], c[1], c[2], a)

def circle(ctx, x, y, r): ctx.new_sub_path(); ctx.arc(x, y, r, 0, 2 * math.pi)

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def glow(ctx, x, y, r, c, a=0.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); circle(ctx, x, y, r); ctx.fill()

def face(ctx, x, y, r, kind='neutral', glasses=False, outline=True, t=0.0, look=0.0):
    rgb(ctx, INK); circle(ctx, x, y, r); ctx.fill_preserve()
    if outline:
        rgb(ctx, LINE, 0.9); ctx.set_line_width(max(2, r * 0.05)); ctx.stroke()
    else: ctx.new_path()
    ex = r * 0.36; ey = -r * 0.12; er = r * 0.2
    if kind == 'scared': er = r * 0.24
    for sx in (-1, 1):
        cx, cy = x + sx * ex + look * r * 0.1, y + ey
        rgb(ctx, (0.95, 0.96, 1.0)); circle(ctx, cx, cy, er); ctx.fill()
        rgb(ctx, INK); circle(ctx, cx + look * er * 0.3, cy, er * (0.55 if kind != 'scared' else 0.4)); ctx.fill()
        rgb(ctx, (1, 1, 1)); circle(ctx, cx - er * 0.2 + look * er * 0.3, cy - er * 0.2, er * 0.14); ctx.fill()
        if glasses:
            rgb(ctx, LINE); ctx.set_line_width(r * 0.06); circle(ctx, cx, cy, er * 1.45); ctx.stroke()
    if glasses:
        rgb(ctx, LINE); ctx.set_line_width(r * 0.05)
        ctx.move_to(x - ex + er * 1.45, y + ey); ctx.line_to(x + ex - er * 1.45, y + ey); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == 'neutral':
        rgb(ctx, LINE); ctx.set_line_width(r * 0.06)
        ctx.move_to(x - r * 0.18, y + r * 0.42); ctx.line_to(x + r * 0.18, y + r * 0.42); ctx.stroke()
    elif kind == 'smile':
        rgb(ctx, LINE); ctx.set_line_width(r * 0.07)
        ctx.arc(x, y + r * 0.22, r * 0.28, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    elif kind == 'scared':
        rgb(ctx, LINE); ctx.set_line_width(r * 0.06); circle(ctx, x, y + r * 0.48, r * 0.1); ctx.stroke()
        ctx.move_to(x - r * 0.6, y - r * 0.52); ctx.line_to(x - r * 0.18, y - r * 0.44); ctx.stroke()
        ctx.move_to(x + r * 0.6, y - r * 0.52); ctx.line_to(x + r * 0.18, y - r * 0.44); ctx.stroke()
    elif kind == 'grin':
        # wide grin wider than face
        rgb(ctx, (0.96, 0.97, 1.0))
        ctx.save(); ctx.translate(x, y + r * 0.3); ctx.scale(1.0, 0.45)
        ctx.arc(0, 0, r * 0.85, 0.05 * math.pi, 0.95 * math.pi); ctx.close_path(); ctx.restore(); ctx.fill()
        rgb(ctx, INK); ctx.set_line_width(r * 0.025)
        for i in range(-6, 7):
            xx = x + i * r * 0.12
            ctx.move_to(xx, y + r * 0.3); ctx.line_to(xx, y + r * 0.3 + r * 0.38 * math.sqrt(max(0, 1 - (i * 0.12 / 0.85) ** 2))); ctx.stroke()

def figure(ctx, x, y, s=1.0, shirt=ORANGE, kind='neutral', glasses=False, arm=0.0, walk=0.0, tuft=False, dark=False):
    """x,y = feet center. s = scale (head r = 26*s)."""
    hr = 26 * s
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    leg = 80 * s; torso = 78 * s
    hip = y - leg; sh = hip - torso
    lw = 9 * s
    sw = math.sin(walk) * 0.45
    rgb(ctx, INK); ctx.set_line_width(lw)
    for k in (-1, 1):
        ctx.move_to(x, hip); ctx.line_to(x + math.sin(sw * k) * leg, hip + math.cos(sw * k) * leg); ctx.stroke()
    if dark:
        rgb(ctx, INK)
    else:
        rgb(ctx, shirt)
    rrect(ctx, x - 15 * s, sh, 30 * s, torso, 10 * s); ctx.fill()
    rgb(ctx, INK); ctx.set_line_width(lw * 0.85)
    ctx.move_to(x - 10 * s, sh + 8 * s); ctx.line_to(x - 22 * s - math.sin(-sw) * 10 * s, sh + 70 * s); ctx.stroke()
    ax = x + 10 * s; ay = sh + 8 * s
    ang = math.pi / 2 - arm
    ctx.move_to(ax, ay); ctx.line_to(ax + math.cos(ang) * 62 * s, ay + math.sin(ang) * 62 * s); ctx.stroke()
    face(ctx, x, sh - hr - 4 * s, hr, kind, glasses)
    if tuft:
        rgb(ctx, INK); ctx.set_line_width(4 * s)
        for i in (-1, 0, 1):
            ctx.move_to(x + i * 6 * s, sh - 2 * hr - 2 * s); ctx.line_to(x + i * 9 * s, sh - 2 * hr - 14 * s); ctx.stroke()

def moon(ctx, x=880, y=150, r=26, a=0.9):
    glow(ctx, x, y, r * 3, (0.8, 0.85, 1.0), 0.18)
    rgb(ctx, (0.82, 0.86, 0.96), a); circle(ctx, x, y, r); ctx.fill()

def stars(ctx, seed=3, n=40, ymax=900, a=0.6):
    rnd = random.Random(seed)
    for _ in range(n):
        rgb(ctx, (0.8, 0.85, 1.0), a * rnd.uniform(0.3, 1)); circle(ctx, rnd.uniform(0, W), rnd.uniform(0, ymax), rnd.uniform(1, 2.5)); ctx.fill()

def station(ctx, lit=0.0, y0=1180, sc=1.0, people=None):
    # horizon / desert
    rgb(ctx, (0.05, 0.06, 0.15)); ctx.rectangle(0, y0 - 40, W, H); ctx.fill()
    # road
    rgb(ctx, (0.035, 0.04, 0.11))
    ctx.move_to(W / 2 - 40, y0 - 40); ctx.line_to(W / 2 + 40, y0 - 40); ctx.line_to(W / 2 + 520, H); ctx.line_to(W / 2 - 520, H); ctx.close_path(); ctx.fill()
    rgb(ctx, (0.55, 0.58, 0.68), 0.7)
    for i in range(7):
        yy = y0 + i * i * 22 + i * 30; hh = 14 + i * 8
        ctx.rectangle(W / 2 - 3 - i, yy, 6 + i * 2, hh); ctx.fill()
    # store
    bx, by, bw, bh = 140, y0 - 330, 400, 290
    rgb(ctx, (0.09, 0.1, 0.2)); ctx.rectangle(bx, by, bw, bh); ctx.fill()
    rgb(ctx, LINE, 0.35); ctx.set_line_width(4); ctx.rectangle(bx, by, bw, bh); ctx.stroke()
    win = (0.03, 0.035, 0.08)
    if lit > 0:
        glow(ctx, bx + bw / 2, by + 150, 420, (0.75, 0.85, 1.0), 0.35 * lit)
    rgb(ctx, tuple(lerp(win[i], (0.78, 0.88, 1.0)[i], lit) for i in range(3))); ctx.rectangle(bx + 40, by + 50, bw - 80, 170); ctx.fill()
    if lit > 0:
        rgb(ctx, (0.5, 0.6, 0.85), 0.6 * lit); ctx.set_line_width(4)
        for k in range(1, 4):
            ctx.move_to(bx + 40 + k * (bw - 80) / 4, by + 50); ctx.line_to(bx + 40 + k * (bw - 80) / 4, by + 220); ctx.stroke()
    # sign pole
    rgb(ctx, (0.12, 0.13, 0.24)); ctx.rectangle(95, y0 - 560, 10, 520); ctx.fill()
    rrect(ctx, 70, y0 - 600, 60, 46, 6); ctx.fill()
    # canopy
    cx0 = 640
    rgb(ctx, (0.12, 0.13, 0.24)); ctx.rectangle(cx0 + 30, y0 - 360, 12, 330); ctx.fill(); ctx.rectangle(cx0 + 300, y0 - 360, 12, 330); ctx.fill()
    rgb(ctx, tuple(lerp(0.55, 0.92, lit) for _ in range(3))); ctx.rectangle(cx0, y0 - 400, 360, 34); ctx.fill()
    rgb(ctx, (0.55, 0.16, 0.2)); ctx.rectangle(cx0, y0 - 410, 360, 10); ctx.fill()
    if lit > 0:
        for lx in (cx0 + 90, cx0 + 270):
            g = cairo.LinearGradient(0, y0 - 366, 0, y0 - 20)
            g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.35 * lit); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
            ctx.set_source(g); ctx.move_to(lx - 20, y0 - 366); ctx.line_to(lx + 20, y0 - 366); ctx.line_to(lx + 110, y0 - 20); ctx.line_to(lx - 110, y0 - 20); ctx.close_path(); ctx.fill()
    # pumps (the single accent)
    for px in (cx0 + 95, cx0 + 215):
        rgb(ctx, (0.62, 0.17, 0.2)); rrect(ctx, px, y0 - 150, 46, 110, 6); ctx.fill()
        rgb(ctx, (0.15, 0.05, 0.07)); ctx.rectangle(px + 10, y0 - 135, 26, 22); ctx.fill()

def vignette(ctx):
    g = cairo.RadialGradient(W / 2, H * 0.48, H * 0.25, W / 2, H * 0.48, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.55)
    ctx.set_source(g); ctx.paint()

def background(ctx):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *NAVY_TOP); g.add_color_stop_rgb(0.22, *NAVY_MID); g.add_color_stop_rgb(1, *NAVY_BOT)
    ctx.set_source(g); ctx.paint()

def frames_wall(ctx, t, years, show, last_face=None, last_alpha=0.0, cx=W / 2, cy=900, cols=3, size=270, kinds=None):
    gap = 40
    rows = (len(years) + cols - 1) // cols
    tw = cols * size + (cols - 1) * gap
    for i, yr in enumerate(years):
        r, c = divmod(i, cols)
        x = cx + tw / 2 - (c + 1) * size - c * gap  # RTL order
        y = cy - rows * (size + 70) / 2 + r * (size + 70)
        a = ease(show[i]) if i < len(show) else 1
        if a <= 0: continue
        ctx.save(); ctx.push_group()
        rgb(ctx, (0.05, 0.06, 0.14)); ctx.rectangle(x, y, size, size); ctx.fill()
        rgb(ctx, (0.32, 0.36, 0.5)); ctx.set_line_width(8); ctx.rectangle(x, y, size, size); ctx.stroke()
        ctx.save(); ctx.rectangle(x + 4, y + 4, size - 8, size - 8); ctx.clip()
        k = kinds[i] if kinds else 'grin'
        if k == 'empty':
            pass
        elif k == 'ghost':
            pass
        else:
            sh = ORANGE if k in ('you', 'young') else (0.35, 0.36, 0.42)
            rgb(ctx, sh); ctx.arc(x + size / 2, y + size + 10, size * 0.42, math.pi, 2 * math.pi); ctx.fill()
            fk = {'you': 'neutral', 'young': 'smile'}.get(k, 'grin')
            face(ctx, x + size / 2, y + size * 0.42, size * 0.24, fk, glasses=True)
        ctx.restore()
        if k == 'empty':
            rgb(ctx, LINE, 0.4); ctx.set_line_width(3); ctx.set_dash([10, 10]); ctx.rectangle(x + 20, y + 20, size - 40, size - 40); ctx.stroke(); ctx.set_dash([])
        if last_face and i == len(years) - 1 and last_alpha > 0:
            ctx.save(); ctx.rectangle(x + 4, y + 4, size - 8, size - 8); ctx.clip()
            ctx.push_group()
            rgb(ctx, ORANGE); ctx.arc(x + size / 2, y + size + 10, size * 0.42, math.pi, 2 * math.pi); ctx.fill()
            face(ctx, x + size / 2, y + size * 0.42, size * 0.24, last_face, glasses=True)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(last_alpha); ctx.restore()
        ts, tw2, th = text_block([(yr, (0.62, 0.66, 0.78), set(), GOLD)], 46, FONT_B, maxw=240, shadow=False)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
        draw_layer(ctx, ts, x + size / 2, y + size + 38, tw2, th, alpha=a)

def card(ctx, x, y, w, h, num, label, icon, active, a=1.0, sc=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.push_group()
    rgb(ctx, (0.06, 0.07, 0.16)); rrect(ctx, -w / 2, -h / 2, w, h, 22); ctx.fill_preserve()
    rgb(ctx, GOLD if active else LINE, 0.95 if active else 0.45); ctx.set_line_width(6); ctx.stroke()
    if icon == 'gen':
        glow(ctx, 0, 10, 170, LAMP, 0.35 if active else 0.1)
        rgb(ctx, (0.2, 0.22, 0.32)); rrect(ctx, -80, -30, 160, 100, 12); ctx.fill()
        rgb(ctx, INK);
        for i in range(6): ctx.rectangle(-60 + i * 18, -10, 8, 60); ctx.fill()
        rgb(ctx, RED if not active else GOLD); circle(ctx, 55, -5, 12); ctx.fill()
    else:
        rnd = random.Random(7)
        for _ in range(14):
            ex, ey = rnd.uniform(-110, 110), rnd.uniform(-90, 90)
            rgb(ctx, (0.9, 0.92, 1.0), 0.8); circle(ctx, ex - 6, ey, 4); circle(ctx, ex + 6, ey, 4); ctx.fill()
    ns, nw, nh = text_block([(num, GOLD if active else LINE, set(), GOLD)], 96, FONT_XB, maxw=200, shadow=False)
    ctx.set_source_surface(ns, -nw / 2, -h / 2 - 30); ctx.paint()
    ls, lw_, lh = text_block([(label, (1, 1, 1), set(), GOLD)], 50, FONT_XB, maxw=280, shadow=False)
    ctx.set_source_surface(ls, -lw_ / 2, h / 2 - 120); ctx.paint()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def phone(ctx, x, y, sc, screen_fn):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    glow(ctx, 0, 0, 520, (0.75, 0.82, 1.0), 0.22)
    # hand
    rgb(ctx, ORANGE); rrect(ctx, -250, 160, 140, 520, 60); ctx.fill()
    rgb(ctx, INK); rrect(ctx, -200, -400, 400, 800, 50); ctx.fill_preserve()
    rgb(ctx, LINE, 0.6); ctx.set_line_width(5); ctx.stroke()
    g = cairo.LinearGradient(0, -370, 0, 370)
    g.add_color_stop_rgb(0, 0.16, 0.19, 0.32); g.add_color_stop_rgb(1, 0.07, 0.08, 0.18)
    ctx.set_source(g); rrect(ctx, -180, -375, 360, 750, 34); ctx.fill()
    screen_fn(ctx)
    rgb(ctx, INK); circle(ctx, -60, 460, 0); ctx.fill()
    ctx.restore()

def paper(ctx, x, y, w, h, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rgb(ctx, (0, 0, 0), 0.35); ctx.rectangle(-w / 2 + 12, -h / 2 + 16, w, h); ctx.fill()
    rgb(ctx, (0.84, 0.85, 0.88)); ctx.rectangle(-w / 2, -h / 2, w, h); ctx.fill()
    rgb(ctx, (0.6, 0.63, 0.72), 0.5); ctx.set_line_width(2)
    for i in range(1, int(h / 60)):
        ctx.move_to(-w / 2 + 30, -h / 2 + i * 60); ctx.line_to(w / 2 - 30, -h / 2 + i * 60); ctx.stroke()
    ctx.restore()

def lamp_table(ctx, a=1.0):
    glow(ctx, W / 2, 1050, 700, LAMP, 0.22 * a)
    rgb(ctx, (0.08, 0.07, 0.12)); ctx.rectangle(0, 1180, W, 740); ctx.fill()
    rgb(ctx, (0.2, 0.18, 0.2), 0.8); ctx.rectangle(0, 1180, W, 6); ctx.fill()
    # lamp
    rgb(ctx, (0.15, 0.16, 0.25)); ctx.rectangle(W / 2 - 3, 0, 6, 420); ctx.fill()
    rgb(ctx, (0.2, 0.2, 0.28)); ctx.move_to(W / 2 - 90, 500); ctx.line_to(W / 2 + 90, 500); ctx.line_to(W / 2 + 40, 420); ctx.line_to(W / 2 - 40, 420); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, 500, 0, 1250)
    g.add_color_stop_rgba(0, *LAMP, 0.32 * a); g.add_color_stop_rgba(1, *LAMP, 0)
    ctx.set_source(g); ctx.move_to(W / 2 - 90, 500); ctx.line_to(W / 2 + 90, 500); ctx.line_to(W / 2 + 420, 1300); ctx.line_to(W / 2 - 420, 1300); ctx.close_path(); ctx.fill()
    rgb(ctx, LAMP, a); ctx.move_to(W / 2 - 90, 500); ctx.line_to(W / 2 + 90, 500); ctx.line_to(W / 2 + 80, 510); ctx.line_to(W / 2 - 80, 510); ctx.close_path(); ctx.fill()

# ---------------------------------------------------------------- scenes
YEARS6 = ['١٩٨٧', '١٩٩٣', '٢٠٠١', '٢٠٠٨', '٢٠١٦', '؟']

def sc_hook(ctx, t, d):
    z = 1.0 + 0.10 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 950); ctx.scale(z, z); ctx.translate(-W / 2, -950)
    frames_wall(ctx, t, YEARS6, [1] * 6, last_face='neutral', last_alpha=0.18 + 0.25 * ease((t - 1.0) / 2.0),
                kinds=['grin'] * 5 + ['empty'])
    ctx.restore()

def sc_station(ctx, t, d):
    moon(ctx, 860, 520)
    stars(ctx, 4, 50, 1000)
    station(ctx, lit=0.0)
    figure(ctx, 545, 1500, 1.9, kind='neutral')

def sc_managers(ctx, t, d):
    show = [ease((t - 0.2 - i * 0.45) / 0.35) for i in range(5)]
    frames_wall(ctx, t, YEARS6[:5] + [''], show + [1], kinds=['grin'] * 5 + ['empty'])

def sc_crowd(ctx, t, d):
    moon(ctx, 860, 520, a=0.6)
    dark = ease(t / 0.8)
    station(ctx, lit=0.0)
    # torn paper falling (first second)
    if t < 2.4:
        for i in range(10):
            rnd = random.Random(i)
            px = rnd.uniform(150, 930); py = 500 + (t * rnd.uniform(250, 420)) + rnd.uniform(-200, 100)
            ctx.save(); ctx.translate(px, py); ctx.rotate(t * rnd.uniform(-3, 3))
            rgb(ctx, (0.8, 0.82, 0.88), 1 - t / 2.4); ctx.rectangle(-18, -12, 36, 24); ctx.fill(); ctx.restore()
    rgb(ctx, (0, 0.01, 0.04), 0.55 * dark); ctx.paint()
    rnd = random.Random(11)
    pts = []
    for i in range(40):
        side = i % 2
        x = rnd.uniform(30, 330) if side == 0 else rnd.uniform(760, 1050)
        if i % 5 == 0: x = rnd.uniform(60, 1020)
        y = rnd.uniform(1180, 1750)
        pts.append((y, x, rnd.uniform(2.0, d - 1.5)))
    pts.sort()
    for y, x, ap in pts:
        a = ease((t - ap) / 0.6)
        if a <= 0: continue
        s = 0.8 + (y - 1180) / 700
        ctx.push_group(); figure(ctx, x, y, s, dark=True, kind='grin'); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    figure(ctx, 540, 1640, 1.2, kind='scared')

def sc_pull(ctx, t, d):
    jit = math.sin(t * 60) * 4
    glow(ctx, W / 2, 1000, 600, (0.6, 0.65, 0.9), 0.12)
    figure(ctx, 330, 1880, 3.9, kind='scared', arm=0.15)
    figure(ctx, 790 + jit, 1900, 3.4, kind='scared', arm=1.25 + 0.12 * math.sin(t * 12), tuft=True)

def sc_choose(ctx, t, d):
    a2 = 1 - 0.7 * ease((t - 0.3) / 0.5)
    s1 = 1 + 0.12 * ease((t - 0.3) / 0.5)
    card(ctx, 300, 900, 440, 640, '٢', 'الظلام', 'eyes', False, a=a2)
    card(ctx, 780, 900, 440, 640, '١', 'الأنوار', 'gen', True, a=1, sc=s1)

PULLS = [0.9, 2.0, 3.1]
def sc_generator(ctx, t, d):
    on = ease((t - PULLS[2] - 0.1) / 0.3)
    glow(ctx, W / 2, 1000, 800, LAMP, 0.3 * on)
    cx, cy = W / 2, 1050
    rgb(ctx, (0.17, 0.19, 0.3)); rrect(ctx, cx - 330, cy - 200, 660, 420, 30); ctx.fill_preserve()
    rgb(ctx, LINE, 0.4); ctx.set_line_width(5); ctx.stroke()
    rgb(ctx, INK)
    for i in range(10): ctx.rectangle(cx - 280 + i * 42, cy - 120, 18, 260); ctx.fill()
    # lever angle
    ang = -0.9
    for p in PULLS:
        if p - 0.25 < t < p + 0.35:
            k = (t - (p - 0.25)) / 0.6; ang = -0.9 + 1.5 * math.sin(k * math.pi)
    rgb(ctx, (0.55, 0.58, 0.7)); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    px, py = cx + 250, cy - 200
    ctx.move_to(px, py); ctx.line_to(px + math.cos(ang - math.pi / 2) * 240, py + math.sin(ang - math.pi / 2) * 240); ctx.stroke()
    rgb(ctx, INK); circle(ctx, px, py, 22); ctx.fill()
    lc = RED if on < 0.5 else GOLD
    glow(ctx, cx + 200, cy + 150, 90, lc, 0.6)
    rgb(ctx, lc); circle(ctx, cx + 200, cy + 150, 24); ctx.fill()
    n = sum(1 for p in PULLS if t >= p)
    if n:
        nums = ['١', '٢', '٣']
        s, w, h = text_block([(nums[n - 1], GOLD if n == 3 else LINE, set(), GOLD)], 220, FONT_XB, maxw=300)
        draw_layer(ctx, s, W / 2, 620, w, h, alpha=1.0, scale=1 + 0.15 * max(0, 1 - (t - PULLS[n - 1]) * 4))
    if PULLS[2] < t < PULLS[2] + 0.4:
        rgb(ctx, (1, 0.96, 0.85), 0.8 * (1 - (t - PULLS[2]) / 0.4)); ctx.paint()

def sc_ring(ctx, t, d):
    cx, cy = W / 2, 1020
    glow(ctx, cx, cy, 380, LAMP, 0.35)
    rgb(ctx, (0.16, 0.18, 0.28)); ctx.rectangle(cx - 150, cy - 110, 150, 200); ctx.fill()
    rgb(ctx, (0.75, 0.82, 0.95), 0.9); ctx.rectangle(cx + 20, cy - 140, 120, 230); ctx.fill()
    rgb(ctx, (0.62, 0.17, 0.2)); ctx.rectangle(cx + 60, cy - 90, 20, 30); ctx.fill(); ctx.rectangle(cx + 60, cy + 10, 20, 30); ctx.fill()
    R = 360; n = 40
    for i in range(n):
        a = i * 2 * math.pi / n + t * 0.9
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        face(ctx, x, y, 24, 'neutral', outline=True, look=-math.sin(a))
    rgb(ctx, LINE, 0.15); ctx.set_line_width(3); circle(ctx, cx, cy, R + 40); ctx.stroke(); circle(ctx, cx, cy, R - 40); ctx.stroke()

def sc_smile(ctx, t, d):
    z = 1 + 0.05 * ease(t / d)
    ctx.save(); ctx.translate(W / 2 - 60, 820); ctx.scale(z, z)
    rgb(ctx, ORANGE); ctx.arc(0, 620, 400, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, 0, 0, 260, 'grin' if t > 0.8 else 'smile')
    for k in (-1, 1):
        rgb(ctx, INK); ctx.set_line_width(5)
    ctx.restore()
    # hand with glasses
    gx, gy = 840, 1230 - 40 * ease(t / 1.2)
    rgb(ctx, INK); rrect(ctx, gx - 45, gy + 10, 90, 260, 40); ctx.fill()
    rgb(ctx, LINE); ctx.set_line_width(14)
    circle(ctx, gx - 70, gy - 20, 60); ctx.stroke(); circle(ctx, gx + 70, gy - 20, 60); ctx.stroke()
    ctx.move_to(gx - 10, gy - 20); ctx.line_to(gx + 10, gy - 20); ctx.stroke()

def sc_thanks(ctx, t, d):
    s, w, h = text_block([('١٩٨٧', (0.3, 0.33, 0.48), set(), GOLD)], 330, FONT_XB, maxw=900, shadow=False)
    draw_layer(ctx, s, W / 2, 470, w, h, alpha=ease((t - 1.5) / 1.0) * 0.9)
    figure(ctx, W / 2, 2050, 4.6, kind='smile', tuft=True)

def sc_leave(ctx, t, d):
    moon(ctx, 700, 560, 34)
    stars(ctx, 9, 60, 1100)
    rgb(ctx, (0.05, 0.06, 0.15)); ctx.rectangle(0, 1250, W, H); ctx.fill()
    rgb(ctx, (0.04, 0.05, 0.12))
    ctx.move_to(0, 1300); ctx.curve_to(300, 1230, 600, 1320, W, 1260); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    k = ease(t / d)
    s = lerp(1.3, 0.35, k)
    figure(ctx, lerp(560, 640, k), lerp(1650, 1290, k), s, kind='neutral', walk=t * 7, tuft=True)
    # you in foreground with glasses (back view approx)
    figure(ctx, 210, 2130, 3.6, kind='neutral', glasses=True)

def sc_first(ctx, t, d):
    z = 1 + 0.25 * ease(t / d)
    ctx.save(); ctx.translate(W / 2, 980); ctx.scale(z, z); ctx.translate(-W / 2, -980)
    size = 520; x, y = W / 2 - size / 2, 700
    rgb(ctx, (0.05, 0.06, 0.14)); ctx.rectangle(x, y, size, size); ctx.fill()
    rgb(ctx, (0.32, 0.36, 0.5)); ctx.set_line_width(14); ctx.rectangle(x, y, size, size); ctx.stroke()
    ctx.save(); ctx.rectangle(x + 7, y + 7, size - 14, size - 14); ctx.clip()
    rgb(ctx, ORANGE); ctx.arc(W / 2, y + size + 20, size * 0.42, math.pi, 2 * math.pi); ctx.fill()
    face(ctx, W / 2, y + size * 0.42, size * 0.24, 'smile', glasses=True)
    rgb(ctx, INK); ctx.set_line_width(9)
    for i in (-1, 0, 1):
        ctx.move_to(W / 2 + i * 18, y + size * 0.18 - 4); ctx.line_to(W / 2 + i * 26, y + size * 0.18 - 40); ctx.stroke()
    ctx.restore()
    s, w, h = text_block([('١٩٨٧', GOLD, set(), GOLD)], 64, FONT_XB, maxw=300, shadow=False)
    draw_layer(ctx, s, W / 2, y + size + 70, w, h)
    ctx.restore()

def sc_lastframe(ctx, t, d):
    z = 1 + 0.12 * ease(t / d)
    ctx.save(); ctx.translate(780, 1050); ctx.scale(z, z); ctx.translate(-780, -1050)
    frames_wall(ctx, t, YEARS6[:5] + ['٢٠٢٦'], [1] * 6, last_face='neutral', last_alpha=ease((t - 1.6) / 0.8),
                kinds=['young'] + ['grin'] * 4 + ['empty'])
    ctx.restore()

def sc_phone(ctx, t, d):
    def scr(c):
        s, w, h = text_block([('أمي', (1, 1, 1), set(), GOLD)], 70, FONT_XB, maxw=320, shadow=False)
        c.set_source_surface(s, -w / 2, -260); c.paint()
        face(c, 0, -40, 80, 'smile', outline=True)
        k = ease((t - 2.0) / 0.6)
        s2, w2, h2 = text_block([('٢٠٣٤ / ١١ / ٢٤', LINE if k < 1 else GOLD, set(), GOLD)], 46, FONT_B, maxw=340, shadow=False)
        c.set_source_surface(s2, -w2 / 2, 120); c.paint_with_alpha(0.3 + 0.7 * k)
    phone(ctx, W / 2, 1050, 1.0 + 0.04 * ease(t / d), scr)

def sc_missed(ctx, t, d):
    def scr(c):
        n = int(312 * ease(t / 2.2))
        digits = str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
        glow(c, 0, -80, 220, RED, 0.35)
        rgb(c, RED); circle(c, 0, -80, 120); c.fill()
        s, w, h = text_block([(digits, (1, 1, 1), set(), GOLD)], 110, FONT_XB, maxw=300, shadow=False)
        c.set_source_surface(s, -w / 2, -80 - h / 2 + 6); c.paint()
        s2, w2, h2 = text_block([('مكالمة فائتة', (1, 1, 1), set(), GOLD)], 50, FONT_XB, maxw=340, shadow=False)
        c.set_source_surface(s2, -w2 / 2, 80); c.paint()
        s3, w3, h3 = text_block([('أمي', LINE, set(), GOLD)], 44, FONT_B, maxw=340, shadow=False)
        c.set_source_surface(s3, -w3 / 2, 160); c.paint()
    phone(ctx, W / 2, 1050, 1.0, scr)

def sc_paper(ctx, t, d):
    lamp_table(ctx)
    paper(ctx, W / 2, 1330, 520, 360, -0.06)
    rgb(ctx, (0.15, 0.15, 0.2)); ctx.save(); ctx.translate(W / 2 + 220, 1420); ctx.rotate(0.9); ctx.rectangle(-8, -150, 16, 300); ctx.fill(); ctx.restore()

def sc_rule(ctx, t, d):
    lamp_table(ctx)
    paper(ctx, W / 2, 1100, 900, 760, -0.03)
    s, w, h = text_block([('القاعدة الأولى:', (0.12, 0.14, 0.24), set(), GOLD)], 70, FONT_XB, maxw=760, shadow=False)
    draw_layer(ctx, s, W / 2, 870, w, h)
    s2, w2, h2 = text_block([('إذا ارتجف الشاب الجديد…', (0.15, 0.17, 0.3), set(), GOLD), ('لا تصدقه.', (0.6, 0.12, 0.16), set(), GOLD)], 64, FONT_B, maxw=760, shadow=False)
    k = ease((t - 0.6) / 2.2)
    ctx.save(); ctx.rectangle(W / 2 + w2 / 2 - w2 * k, 0, w2 * k + 2, H); ctx.clip()
    draw_layer(ctx, s2, W / 2, 1130, w2, h2); ctx.restore()

def sc_vote(ctx, t, d):
    card(ctx, 300, 900, 440, 640, '٢', 'الظلام', 'eyes', True, a=ease(t / 0.4))
    card(ctx, 780, 900, 440, 640, '١', 'الأنوار', 'gen', False, a=ease(t / 0.4))

SCENES = [
    # fn, title lines, caption, highlight words, sfx
    (sc_hook,      [('الإطار الأخير…', (1, 1, 1))], 'الإطار الأخير على الجدار… لم يعد فارغًا.', {'فارغًا'}),
    (sc_station,   [('أنت عامل ليلي…', (1, 1, 1)), ('في محطة وقود صحراوية', GOLD)], 'أنت عامل ليلي في محطة وقود صحراوية.', {'ليلي'}),
    (sc_managers,  [('كل من حفظ القواعد…', (1, 1, 1)), ('صار المدير', GOLD)], 'وكل من حفظ قواعدها قبلك… صار المدير.', {'المدير'}),
    (sc_crowd,     [('أربعون رجلًا…', (1, 1, 1)), ('بوجهك', GOLD)], 'الليلة مزقت الورقة، فانطفأ كل شيء… وظهر حول المحطة أربعون رجلًا بوجهك.', {'أربعون', 'بوجهك'}),
    (sc_pull,      [('أعد الأنوار!', (1, 1, 1))], 'والشاب الجديد يشد كمك: أعد الأنوار!', {'الأنوار!', 'الأنوار'}),
    (sc_choose,    [('فاخترت…', (1, 1, 1)), ('الأنوار', GOLD)], 'فاخترت الأنوار.', {'الأنوار'}),
    (sc_generator, [('ثلاث مرات…', (1, 1, 1))], 'سحبت ذراع المولد ثلاث مرات… وفي الثالثة عاد الضوء.', {'ثلاث', 'الضوء'}),
    (sc_ring,      [('وعادوا إلى الركض…', (1, 1, 1))], 'وعاد الرجال إلى الركض في دائرتهم… كأن شيئًا لم يحدث.', {'الركض'}),
    (sc_smile,     [('كان يبتسم…', (1, 1, 1)), ('وفي يده نظارة المدير', GOLD)], 'التفت إلى الشاب… كان يبتسم، وفي يده نظارة المدير.', {'نظارة'}),
    (sc_thanks,    [('شكرًا…', (1, 1, 1))], 'قال بهدوء: شكرًا… أنا أنتظر من يعيد الأنوار منذ ١٩٨٧.', {'١٩٨٧.', '١٩٨٧'}),
    (sc_leave,     [('وخرج إلى الصحراء…', (1, 1, 1))], 'ثم وضع النظارة على وجهك… وخرج إلى الصحراء.', {'النظارة'}),
    (sc_first,     [('الوحيد الذي وثقت به…', (1, 1, 1)), ('كان أول مدير', GOLD)], 'الشخص الوحيد الذي وثقت به الليلة… كان أول مدير.', {'أول'}),
    (sc_lastframe, [('الإطار الأخير…', (1, 1, 1)), ('فيه وجهك', GOLD)], 'نظرت إلى الجدار. الإطار الأخير… فيه وجهك.', {'وجهك.', 'وجهك'}),
    (sc_phone,     [('تتصل بأمك…', (1, 1, 1))], 'أخرجت هاتفك لتتصل بأمك… التاريخ على الشاشة: ٢٠٣٤.', {'٢٠٣٤.', 'بأمك…'}),
    (sc_missed,    [('٣١٢ مكالمة فائتة', (1, 1, 1))], 'و٣١٢ مكالمة فائتة.', {'فائتة.'}),
    (sc_paper,     [('ورقة جديدة…', (1, 1, 1)), ('بخط يدك', GOLD)], 'وعلى الطاولة ورقة جديدة… بخط يدك.', {'يدك.'}),
    (sc_rule,      [('القاعدة الأولى', (1, 1, 1))], 'القاعدة الأولى: إذا ارتجف الشاب الجديد… لا تصدقه.', {'تصدقه.'}),
    (sc_vote,      [('هل كنت ستختار الظلام؟', (1, 1, 1))], 'هل كنت ستختار الظلام؟ اكتب ١ أو ٢.', {'١', '٢.'}),
]

def caption_chunks(text, dur):
    parts = [p.strip() for p in text.replace('…', '…|').split('|') if p.strip()]
    # merge very short parts
    merged = []
    for p in parts:
        if merged and len(p) < 8: merged[-1] += ' ' + p
        else: merged.append(p)
    total = sum(len(p) for p in merged)
    out, t0 = [], 0.0
    for p in merged:
        dd = dur * len(p) / total
        out.append((t0, t0 + dd, p)); t0 += dd
    return out

def build_timeline(durs, lead=0.6, gap=0.2, tail=1.4):
    tl, t = [], 0.0
    for i, d in enumerate(durs):
        vs = t + (lead if i == 0 else 0)
        ve = vs + d
        end = ve + (tail if i == len(durs) - 1 else gap)
        tl.append(dict(start=t, vstart=vs, vend=ve, end=end))
        t = end
    return tl

def main():
    durs = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    only = int(sys.argv[3]) if len(sys.argv) > 3 else None  # preview single scene index
    tl = build_timeline(durs)
    json.dump(tl, open(out + '.timeline.json', 'w'))
    total = tl[-1]['end']
    nframes = int(math.ceil(total * FPS))
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); background(cairo.Context(bg))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    if only is None:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    si = 0
    frames_iter = range(nframes)
    if only is not None:
        s = tl[only]; frames_iter = [int((s['start'] + f * (s['end'] - s['start'])) * FPS) for f in (0.15, 0.5, 0.92)]
    for fi in frames_iter:
        t = fi / FPS
        while si < len(tl) - 1 and t >= tl[si]['end']: si += 1
        if only is not None:
            si = only
        fn, title, cap, hls = SCENES[si]
        seg = tl[si]
        lt = t - seg['start']; d = seg['end'] - seg['start']
        ctx.set_source_surface(bg); ctx.paint()
        ctx.save(); fn(ctx, lt, d); ctx.restore()
        vignette(ctx)
        # title
        tlines = [(tx, c, set(), GOLD) for tx, c in title]
        size = 74 if si == 0 else 86
        ts, tw, th = text_block(tlines, size, FONT_XB, maxw=980)
        ta = ease(lt / 0.25)
        draw_layer(ctx, ts, W / 2, 150 + th / 2 - 40, tw, th, alpha=ta)
        # captions
        vlt = t - seg['vstart']
        for c0, c1, ctext in caption_chunks(cap, seg['vend'] - seg['vstart']):
            if c0 - 0.05 <= vlt < c1 + (0.25 if c1 >= seg['vend'] - seg['vstart'] - 0.01 else 0):
                cs, cw, ch = text_block([(ctext, (1, 1, 1), hls, GOLD)], 50, FONT_B, maxw=900)
                draw_layer(ctx, cs, W / 2, 1520, cw, ch, alpha=1.0)
                break
        # transitions: hook fades from black, other scenes quick dip
        if si == 0:
            rgb(ctx, (0, 0, 0), 1 - ease(lt / 0.9)); ctx.paint()
        else:
            if lt < 0.12: rgb(ctx, (0, 0, 0), 0.6 * (1 - lt / 0.12)); ctx.paint()
        if si == len(tl) - 1 and d - lt < 0.6:
            rgb(ctx, (0, 0, 0), 1 - (d - lt) / 0.6); ctx.paint()
        surf.flush()
        if only is not None:
            surf.write_to_png(f'{out}_s{only:02d}_{fi}.png')
        else:
            ff.stdin.write(bytes(surf.get_data()))
    if only is None:
        ff.stdin.close(); ff.wait()
    print('frames', nframes, 'dur', total)

if __name__ == '__main__':
    main()
