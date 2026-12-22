"""'لو خيروك' long-form (16:9) renderer – same look as the Shorts (pink/blue, cards, OR badge, countdown ring).
Usage: python3 wyr_long.py cfg.json out.mp4 [preview_times | --chunk k/n]
Right half pink = option A (read first, RTL), left half blue = option B."""
import json, math, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
CX = W // 2
CARD_W, CARD_H = 800, 450
CARD_Y, LABEL_Y, BADGE_Y = 440, 828, 440
A_X, B_X = CX + 480, CX - 480
REVEAL_DELAY, HOLD, OUT_T, LEAD = 2.6, 1.5, 0.25, 0.15
YEL = (255, 229, 0)
FINAL_LEN = 2.0

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def ar(n): return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

class Txt:
    cache = {}
    def __init__(self, font): self.font = font
    def render(self, text, size, color=(255, 255, 255), maxw=860, stroke=None, shadow=True):
        key = (text, size, color, maxw, stroke, shadow)
        if key in Txt.cache: return Txt.cache[key]
        f = ImageFont.truetype(self.font, size)
        stroke = stroke if stroke is not None else max(3, size // 11)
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
            if shadow:
                ds.text((x + 4, y + 6), l, font=f, fill=(0, 0, 0, 150), direction='rtl', language='ar', stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
            d.text((x, y), l, font=f, fill=color + (255,), direction='rtl', language='ar', stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        if shadow:
            sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(img); img = sh
        Txt.cache[key] = img
        return img

def fit_label(txt, text, maxw=840):
    for size in (84, 76, 68, 60, 54, 48):
        im = txt.render(text, size, maxw=maxw)
        if im.size[1] < size * 1.25 * 2 + 80: return im
    return im

def card(path, cw=CARD_W, ch=CARD_H, radius=30):
    im = Image.open(path).convert('RGB')
    r = cw / ch; w, h = im.size
    if w / h > r: nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / r); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((cw, ch), Image.LANCZOS).convert('RGBA')
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius, fill=255)
    im.putalpha(mask)
    out = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0))
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((30, 40, 30 + cw, 40 + ch), radius, fill=(0, 0, 0, 110))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    out.alpha_composite(im, (30, 30))
    ImageDraw.Draw(out).rounded_rectangle((30, 30, 30 + cw - 1, 30 + ch - 1), radius, outline=(255, 255, 255, 230), width=5)
    return out

def paste_center(frame, im, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.size[0] * scale)), max(1, int(im.size[1] * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 1.0:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))

def sub_pill(txt):
    im = Image.new('RGBA', (560, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 559, 169), 85, fill=(229, 9, 20, 255))
    t = txt.render('اشترك', 96, maxw=400, stroke=0, shadow=False)
    im.alpha_composite(t, (int(330 - t.size[0] / 2), int(85 - t.size[1] / 2) + 4))
    bx, by = 120, 78
    d.pieslice((bx - 36, by - 50, bx + 36, by + 22), 180, 360, fill=(255, 255, 255))
    d.polygon([(bx - 36, by - 14), (bx + 36, by - 14), (bx + 48, by + 28), (bx - 48, by + 28)], fill=(255, 255, 255))
    d.rounded_rectangle((bx - 54, by + 22, bx + 54, by + 34), 6, fill=(255, 255, 255))
    d.ellipse((bx - 12, by + 33, bx + 12, by + 53), fill=(255, 255, 255))
    d.ellipse((bx - 7, by - 62, bx + 7, by - 48), fill=(255, 255, 255))
    return im

def build_timeline(cfg):
    segs = []; t = 0.0
    intro_len = cfg['intro']['end'] + 0.45
    segs.append(dict(kind='intro', t0=0.0, length=intro_len)); t = intro_len
    n = len(cfg['rounds'])
    for i, r in enumerate(cfg['rounds']):
        if i == n - 1 and cfg.get('final_card'):
            segs.append(dict(kind='final', t0=t, length=FINAL_LEN)); t += FINAL_LEN
        dur = r['end'] - r['start']
        reveal = max(LEAD + dur + REVEAL_DELAY, 3.6)
        length = reveal + HOLD + OUT_T + 0.15
        segs.append(dict(kind='round', idx=i, t0=t, voice_at=t + LEAD, or_rel=LEAD + r['or'] - r['start'],
                         voice_end=LEAD + dur, reveal=reveal, length=length))
        t += length
    o = cfg['outro']; olen = 0.2 + o['end'] + 0.5 + o['endscreen']
    segs.append(dict(kind='outro', t0=t, length=olen, voice_at=t + 0.2, voice_end=0.2 + o['end'], endscreen_at=0.2 + o['end'] + 0.5))
    t += olen
    return segs, t

def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    global REVEAL_DELAY, HOLD
    REVEAL_DELAY = cfg.get('reveal_delay', REVEAL_DELAY); HOLD = cfg.get('hold', HOLD)
    preview, chunk = None, None
    if len(sys.argv) > 3:
        if sys.argv[3] == '--chunk': chunk = [int(v) for v in sys.argv[4].split('/')]
        else: preview = [float(x) for x in sys.argv[3].split(',')]
    txt = Txt(cfg['fonts'] + '/Tajawal-ExtraBold.ttf')
    top_c = tuple(cfg['top_color']); bot_c = tuple(cfg['bottom_color'])
    rounds = cfg['rounds']; NR = len(rounds)
    segs, total = build_timeline(cfg)
    if not chunk or chunk[0] == 0:
        json.dump(dict(segments=segs, total=total), open(out + '.timeline.json', 'w'))
    print('total', round(total, 2), 'sec', flush=True)
    base = Image.new('RGBA', (W, H), bot_c + (255,))
    ImageDraw.Draw(base).rectangle((CX, 0, W, H), fill=top_c + (255,))
    divider = base.copy(); ImageDraw.Draw(divider).rectangle((CX - 6, 0, CX + 6, H), fill=(0, 0, 0, 255))
    or_lbl = txt.render(cfg.get('or_word', 'أو'), 52, maxw=200, stroke=3)
    pill = sub_pill(txt)
    # lazy caches (cards are loaded only for the rounds this process renders)
    cards, labels = {}, {}
    def get_round(i):
        if i not in cards:
            r = rounds[i]
            cards[i] = (card(r['a']['img']), card(r['b']['img']))
            labels[i] = (fit_label(txt, r['a']['label']), fit_label(txt, r['b']['label']))
        return cards[i], labels[i]
    intro_cards = [card(p, 400, 225, 22) for p in cfg['intro']['cards']]
    nframes = int(total * FPS)
    if preview: frames = [int(x * FPS) for x in preview]
    elif chunk:
        k, n = chunk; per = math.ceil(nframes / n); frames = range(k * per, min(nframes, (k + 1) * per))
    else: frames = range(nframes)
    if not preview:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)

    def counter(frame, i, alpha=1.0):
        t = txt.render(f'سؤال {ar(i + 1)} من {ar(NR)}', 44, maxw=600, stroke=0, shadow=False)
        w = t.size[0] + 40; h = 74
        p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 37, fill=(10, 10, 14, 235), outline=YEL + (255,), width=4)
        p.alpha_composite(t, (20, int(h / 2 - t.size[1] / 2) + 3))
        paste_center(frame, p, CX, 70, alpha=alpha)

    def progress(frame, p):
        d = ImageDraw.Draw(frame)
        d.rectangle((0, H - 16, W, H), fill=(0, 0, 0, 255))
        d.rectangle((int(W * (1 - p)), H - 13, W, H), fill=YEL + (255,))

    def badge(frame, ring=None, glow=0.0):
        d = ImageDraw.Draw(frame)
        d.ellipse((CX - 58, BADGE_Y - 58, CX + 58, BADGE_Y + 58), fill=(0, 0, 0, 255))
        if ring is not None:
            d.arc((CX - 70, BADGE_Y - 70, CX + 70, BADGE_Y + 70), -90, -90 + 360 * (1 - ring), fill=YEL + (255,), width=10)
        paste_center(frame, or_lbl, CX, BADGE_Y - 2)

    for fi in frames:
        t = fi / FPS
        S = max((s for s in segs if s['t0'] <= t), key=lambda s: s['t0']); tau = t - S['t0']
        frame = divider.copy()
        if S['kind'] == 'intro':
            L = S['length']; out_k = ease((tau - (L - 0.35)) / 0.35)
            pos = [(CX + 690, 190, -6), (CX - 690, 190, 6), (CX + 690, 880, 5), (CX - 690, 880, -5)]
            for j, (im, (x, y, rot)) in enumerate(zip(intro_cards, pos)):
                k = ease((tau - 0.1 * j) / 0.45)
                dx = (1 - k) * (700 if x > CX else -700) + out_k * (900 if x > CX else -900)
                fy = 8 * math.sin(t * 1.6 + j)
                paste_center(frame, im, x + dx, y + fy, rot=rot)
            sc = (0.6 + 0.4 * back(tau / 0.4)) * (1 + 0.015 * math.sin(t * 3)) * (1 - 0.4 * out_k)
            paste_center(frame, txt.render('لو خيروك', 220, maxw=1600), CX, 400, alpha=1 - out_k, scale=sc)
            if tau > 0.68:
                paste_center(frame, txt.render(f'{ar(NR)} سؤال', 130, color=YEL, maxw=1000), CX, 600,
                             alpha=1 - out_k, scale=0.7 + 0.3 * back((tau - 0.68) / 0.35))
            if 2.44 < tau < 6.52:
                paste_center(frame, txt.render('وآخر سؤال… أصعب سؤال في حياتك', 66, maxw=1400), CX, 770,
                             alpha=ease((tau - 2.44) / 0.25), scale=0.85 + 0.15 * back((tau - 2.44) / 0.3))
            elif tau >= 6.52:
                paste_center(frame, txt.render('جاهز؟', 100, color=YEL, maxw=800), CX, 780,
                             alpha=1 - out_k, scale=0.7 + 0.3 * back((tau - 6.52) / 0.3))
        elif S['kind'] == 'final':
            dk = Image.new('RGBA', (W, H), (0, 0, 0, 150)); frame.alpha_composite(dk)
            out_k = ease((tau - (S['length'] - 0.3)) / 0.3)
            shake = 6 * math.sin(tau * 60) * max(0, 1 - tau / 0.4)
            paste_center(frame, txt.render('السؤال الأخير', 170, maxw=1600), CX + shake, 440,
                         alpha=1 - out_k, scale=(0.5 + 0.5 * back(tau / 0.35)) * (1 + 0.3 * out_k))
            if tau > 0.45:
                paste_center(frame, txt.render('أصعب سؤال في الفيديو…', 72, color=YEL, maxw=1400), CX, 650,
                             alpha=ease((tau - 0.45) / 0.25) * (1 - out_k))
            progress(frame, (NR - 1) / NR)
        elif S['kind'] == 'outro':
            es = S['endscreen_at']
            if tau < es:
                k_out = ease((tau - (es - 0.35)) / 0.35)
                paste_center(frame, txt.render('وصلت للنهاية!', 150, maxw=1600), CX, 290,
                             alpha=1 - k_out, scale=0.6 + 0.4 * back(tau / 0.35))
                if tau > 1.6:
                    paste_center(frame, txt.render('كم سؤال اخترت فيه مثل الأغلبية؟', 74, maxw=1600), CX, 500,
                                 alpha=ease((tau - 1.6) / 0.25) * (1 - k_out))
                    paste_center(frame, txt.render('اكتب الرقم في التعليقات', 66, color=YEL, maxw=1400), CX, 610,
                                 alpha=ease((tau - 2.0) / 0.25) * (1 - k_out))
                if tau > 5.3:
                    paste_center(frame, pill, CX, 820, alpha=1 - k_out,
                                 scale=(0.6 + 0.4 * back((tau - 5.3) / 0.35)) * (1 + 0.04 * math.sin((tau - 5.3) * 6)))
            else:
                e = tau - es; k = ease(e / 0.4)
                fade = ease((tau - (S['length'] - 1.2)) / 1.2)
                paste_center(frame, txt.render('كمّل مع هذا الفيديو', 70, maxw=900), B_X, 190, alpha=k)
                ph = Image.new('RGBA', (816, 459), (0, 0, 0, 0))
                ImageDraw.Draw(ph).rounded_rectangle((0, 0, 815, 458), 26, fill=(0, 0, 0, 70), outline=(255, 255, 255, 255), width=6)
                paste_center(frame, ph, B_X, 560, alpha=k)
                ci = Image.new('RGBA', (380, 380), (0, 0, 0, 0))
                ImageDraw.Draw(ci).ellipse((0, 0, 379, 379), fill=(0, 0, 0, 70), outline=(255, 255, 255, 255), width=6)
                paste_center(frame, ci, A_X, 520, alpha=k)
                paste_center(frame, txt.render('اشترك', 80, maxw=700), A_X, 800, alpha=k)
                if fade > 0:
                    frame.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * fade))))
            if tau < es: progress(frame, 1.0)
        else:
            i = S['idx']; r = rounds[i]
            (ca, cb), (la_im, lb_im) = get_round(i)
            out_k = ease((tau - (S['length'] - OUT_T - 0.15)) / OUT_T)
            tin = ease(tau / 0.25)
            paste_center(frame, ca, A_X + (1 - tin) * 960 + out_k * 960, CARD_Y)
            b_in = ease((tau - S['or_rel'] + 0.05) / 0.25)
            if b_in > 0: paste_center(frame, cb, B_X - (1 - b_in) * 960 - out_k * 960, CARD_Y)
            rv = tau - S['reveal']
            if rv < 0:
                a1 = ease((tau - 0.1) / 0.2)
                paste_center(frame, la_im, A_X, LABEL_Y, alpha=a1, scale=0.85 + 0.15 * back(tau / 0.3))
                a2 = ease((tau - S['or_rel']) / 0.2)
                if a2 > 0: paste_center(frame, lb_im, B_X, LABEL_Y, alpha=a2, scale=0.85 + 0.15 * back((tau - S['or_rel']) / 0.3))
            else:
                pa, pb = r['pct']; k = ease(rv / 0.5); win = 0 if pa >= pb else 1
                for side, (p, x) in enumerate(((pa, A_X), (pb, B_X))):
                    col = YEL if side == win else (255, 255, 255)
                    im = txt.render(f'{ar(int(round(p * k)))}%', 128 if side == win else 100, color=col, maxw=600)
                    sc = 1.0 + (0.18 * math.sin(min(1, rv / 0.35) * math.pi) if side == win else 0)
                    paste_center(frame, im, x + (out_k * 960 if side == 0 else -out_k * 960), LABEL_Y, alpha=1 - out_k, scale=sc)
            ring = None
            if S['voice_end'] < tau < S['reveal']:
                ring = (tau - S['voice_end']) / (S['reveal'] - S['voice_end'])
            badge(frame, ring)
            counter(frame, i)
            progress(frame, (i + min(1, tau / S['length'])) / NR)
        if preview: frame.convert('RGB').save(f'{out}_{t:06.2f}.png')
        else: ff.stdin.write(frame.tobytes())
    if not preview:
        ff.stdin.close(); ff.wait()
    print('done', total)

if __name__ == '__main__':
    main()
