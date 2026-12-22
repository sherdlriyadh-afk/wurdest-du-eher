"""'ماذا تختار؟' (this-or-that) TikTok video renderer.
Usage: python3 wyr.py config.json out.mp4 [preview_times]
config: {"voice": path, "fonts": dir, "top_color": [r,g,b], "bottom_color": [r,g,b],
         "rounds": [{"a": {"label", "img"}, "b": {"label", "img"}, "pct": [a, b],
                     "start": s, "end": e, "or": t}]}   # start/end/or = times inside the voice file
"""
import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
MID = 960
CARD_W, CARD_H = 960, 540
TOP_IMG_Y, TOP_LBL_Y = 520, 860
BOT_LBL_Y, BOT_IMG_Y = 1060, 1360
REVEAL_DELAY = 1.9      # thinking time after the voice line ends
HOLD = 1.5              # time the percentages stay
OUT_T = 0.25

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def back(x):  # overshoot pop
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

class Txt:
    cache = {}
    def __init__(self, font): self.font = font
    def render(self, text, size, color=(255, 255, 255), maxw=920, stroke=None):
        key = (text, size, color, maxw)
        if key in Txt.cache: return Txt.cache[key]
        f = ImageFont.truetype(self.font, size)
        stroke = stroke or max(3, size // 11)
        words = text.split(' '); lines, cur = [], ''
        for w in words:
            cand = (cur + ' ' + w).strip()
            if f.getlength(cand, direction='rtl', language='ar') > maxw and cur:
                lines.append(cur); cur = w
            else: cur = cand
        lines.append(cur)
        lh = int(size * 1.25); pad = stroke * 3 + 10
        wmax = max(int(f.getlength(l, direction='rtl', language='ar')) for l in lines)
        img = Image.new('RGBA', (wmax + 2 * pad, lh * len(lines) + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
        for i, l in enumerate(lines):
            lw = f.getlength(l, direction='rtl', language='ar')
            x = pad + (wmax - lw) / 2; y = pad + i * lh
            ds.text((x + 4, y + 6), l, font=f, fill=(0, 0, 0, 150), direction='rtl', language='ar', stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
            d.text((x, y), l, font=f, fill=color + (255,), direction='rtl', language='ar', stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(img)
        Txt.cache[key] = sh
        return sh

def fit_label(txt, text, maxw=920):
    for size in (84, 72, 64, 58, 52):
        im = txt.render(text, size, maxw=maxw)
        if im.size[1] < size * 1.25 * 2 + 80: return im
    return im

def card(path):
    im = Image.open(path).convert('RGB')
    r = CARD_W / CARD_H; w, h = im.size
    if w / h > r: nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / r); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((CARD_W, CARD_H), Image.LANCZOS).convert('RGBA')
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), 34, fill=255)
    im.putalpha(mask)
    out = Image.new('RGBA', (CARD_W + 60, CARD_H + 60), (0, 0, 0, 0))
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((30, 40, 30 + CARD_W, 40 + CARD_H), 34, fill=(0, 0, 0, 110))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    out.alpha_composite(im, (30, 30))
    return out

def paste_center(frame, im, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.size[0] * scale)), max(1, int(im.size[1] * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))

EN_DIGITS = False  # cfg "digits": "en" -> Western digits 0-9
def ar_digits(n): return str(n) if EN_DIGITS else str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def build_timeline(rounds, lead=0.0):
    t = lead; tl = []
    for i, r in enumerate(rounds):
        dur_voice = r['end'] - r['start']
        or_rel = r['or'] - r['start']
        reveal = max(dur_voice + REVEAL_DELAY, 3.6)
        length = reveal + HOLD + OUT_T + 0.15
        tl.append(dict(t0=t, voice_at=t + (0.0 if i == 0 else 0.15), or_rel=or_rel + (0.0 if i == 0 else 0.15),
                       voice_end=dur_voice + (0.0 if i == 0 else 0.15), reveal=reveal, length=length))
        t += length
    return tl, t

def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    globals()['EN_DIGITS'] = cfg.get('digits') == 'en'
    global REVEAL_DELAY, HOLD
    REVEAL_DELAY = cfg.get('reveal_delay', REVEAL_DELAY); HOLD = cfg.get('hold', HOLD)
    preview = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    fontdir = cfg['fonts']
    txt = Txt(fontdir + '/Tajawal-ExtraBold.ttf')
    top_c = tuple(cfg.get('top_color', [255, 20, 140])); bot_c = tuple(cfg.get('bottom_color', [0, 84, 255]))
    rounds = cfg['rounds']
    tl, total = build_timeline(rounds)
    total += 0.2
    json.dump(dict(timeline=tl, total=total), open(out + '.timeline.json', 'w'))
    cards = [(card(r['a']['img']), card(r['b']['img'])) for r in rounds]
    labels = [(fit_label(txt, r['a']['label']), fit_label(txt, r['b']['label'])) for r in rounds]
    base = Image.new('RGBA', (W, H), bot_c + (255,))
    ImageDraw.Draw(base).rectangle((0, 0, W, MID), fill=top_c + (255,))
    or_lbl = txt.render(cfg.get('or_word', 'أو'), 50, maxw=200, stroke=3)
    frames = [int(x * FPS) for x in preview] if preview else range(int(total * FPS))
    if not preview:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in frames:
        t = fi / FPS
        i = max(k for k in range(len(tl)) if tl[k]['t0'] <= t) if t >= tl[0]['t0'] else 0
        R = tl[i]; tau = t - R['t0']
        frame = base.copy()
        la_im, lb_im = labels[i]
        TOP_LBL_Y = 912 - la_im.size[1] / 2
        TOP_IMG_Y = min(400, TOP_LBL_Y - la_im.size[1] / 2 - 300)
        BOT_LBL_Y = 1008 + lb_im.size[1] / 2
        BOT_IMG_Y = BOT_LBL_Y + lb_im.size[1] / 2 + 300
        out_k = ease((tau - (R['length'] - OUT_T - 0.15)) / OUT_T)
        # top card: in from the right (frame 0 of the video already almost in place)
        tin = ease((tau + (0.18 if i == 0 else 0.0)) / 0.25)
        x_top = W / 2 + (1 - tin) * W - out_k * W
        paste_center(frame, cards[i][0], x_top, TOP_IMG_Y)
        b_in = ease((tau - R['or_rel'] + 0.05) / 0.25)
        x_bot = W / 2 - (1 - b_in) * W + out_k * W
        if b_in > 0: paste_center(frame, cards[i][1], x_bot, BOT_IMG_Y)
        rv = tau - R['reveal']
        # labels -> percentages
        if rv < 0:
            la = ease((tau + (0.3 if i == 0 else 0) - 0.1) / 0.2)
            paste_center(frame, labels[i][0], W / 2, TOP_LBL_Y, alpha=la, scale=0.85 + 0.15 * back((tau + 0.3 * (i == 0)) / 0.3))
            lb = ease((tau - R['or_rel']) / 0.2)
            if lb > 0: paste_center(frame, labels[i][1], W / 2, BOT_LBL_Y, alpha=lb, scale=0.85 + 0.15 * back((tau - R['or_rel']) / 0.3))
        else:
            pa, pb = rounds[i]['pct']
            k = ease(rv / 0.5)
            win = 0 if pa >= pb else 1
            for side, (p, y) in enumerate(((pa, TOP_LBL_Y), (pb, BOT_LBL_Y))):
                val = int(round(p * k))
                col = (255, 229, 0) if side == win else (255, 255, 255)
                im = txt.render(f'{ar_digits(val)}%', 96 if side == win else 80, color=col, maxw=500)
                sc = 1.0 + (0.18 * math.sin(min(1, rv / 0.35) * math.pi) if side == win else 0)
                paste_center(frame, im, W / 2 + (out_k * W if side else -out_k * W), y, alpha=1 - out_k, scale=sc)
        # divider + OR badge with countdown ring
        d = ImageDraw.Draw(frame)
        d.rectangle((0, MID - 6, W, MID + 6), fill=(0, 0, 0, 255))
        d.ellipse((W / 2 - 56, MID - 56, W / 2 + 56, MID + 56), fill=(0, 0, 0, 255))
        wait0 = R['voice_end']
        if wait0 < tau < R['reveal']:
            frac = (tau - wait0) / (R['reveal'] - wait0)
            d.arc((W / 2 - 66, MID - 66, W / 2 + 66, MID + 66), -90, -90 + 360 * (1 - frac), fill=(255, 229, 0, 255), width=9)
        paste_center(frame, or_lbl, W / 2, MID - 2)
        if preview: frame.convert('RGB').save(f'{out}_{t:05.2f}.png')
        else: ff.stdin.write(frame.tobytes())
    if not preview:
        ff.stdin.close(); ff.wait()
    print('done', total)

if __name__ == '__main__':
    main()
