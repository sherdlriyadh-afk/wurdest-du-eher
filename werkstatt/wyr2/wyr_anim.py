"""'ماذا تختار؟' in the channel's animated stick-figure style (cairo).
Usage: python3 wyr_anim.py config.json out.mp4 [preview_times]
config: {"title": "...", "rounds": [{"a": {"label", "panel"}, "b": {...}, "pct": [a,b], "voice": mp3, "start","end","or"}]}
Panels are drawn by functions in panels.py (name -> fn(ctx, w, h, t))."""
import json, math, sys, subprocess
sys.path.insert(0, '/home/user/wurdest-du-eher/werkstatt/proj')
import cairo
from render import W, H, ease, rgb, circle, rrect, glow, text_block, draw_layer, FONT_XB, FONT_B, LINE, GOLD
import panels

FPS = 30
MID = 960
PW, PH = 920, 540
REVEAL_DELAY, HOLD, OUT_T = 1.5, 1.25, 0.3
TOP = ((0.20, 0.27, 0.58), (0.10, 0.13, 0.33))      # brighter night blue
BOT = ((0.42, 0.17, 0.42), (0.20, 0.07, 0.22))      # plum

def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def ar(n): return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def timeline(rounds):
    t, tl = 0.0, []
    for i, r in enumerate(rounds):
        lead = 0.0 if i == 0 else 0.15
        vd = r['end'] - r['start']
        reveal = max(lead + vd + REVEAL_DELAY, 3.4)
        tl.append(dict(t0=t, voice_at=t + lead, or_rel=lead + r['or'] - r['start'], voice_end=lead + vd,
                       reveal=reveal, length=reveal + HOLD + OUT_T + 0.1))
        t += tl[-1]['length']
    return tl, t + 0.1

def half_bg(ctx, y0, y1, cols):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *cols[0]); g.add_color_stop_rgb(1, *cols[1])
    ctx.set_source(g); ctx.rectangle(0, y0, W, y1 - y0); ctx.fill()

def panel(ctx, name, cx, cy, t, alpha=1.0):
    if alpha <= 0: return
    x, y = cx - PW / 2, cy - PH / 2
    ctx.save(); ctx.push_group()
    rgb(ctx, (0, 0, 0), 0.35); rrect(ctx, x + 10, y + 16, PW, PH, 34); ctx.fill()
    ctx.save(); rrect(ctx, x, y, PW, PH, 34); ctx.clip()
    ctx.translate(x, y); getattr(panels, name)(ctx, PW, PH, t); ctx.restore()
    rgb(ctx, (1, 1, 1), 0.85); ctx.set_line_width(6); rrect(ctx, x, y, PW, PH, 34); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    prev = [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    R = cfg['rounds']; tl, total = timeline(R)
    json.dump(dict(timeline=tl, total=total), open(out + '.timeline.json', 'w'))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    if not prev:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    frames = [int(v * FPS) for v in prev] if prev else range(int(total * FPS))
    for fi in frames:
        t = fi / FPS
        i = max(k for k in range(len(tl)) if tl[k]['t0'] <= t); T = tl[i]; tau = t - T['t0']; r = R[i]
        half_bg(ctx, 0, MID, TOP); half_bg(ctx, MID, H, BOT)
        out_k = ease((tau - (T['length'] - OUT_T - 0.1)) / OUT_T)
        la, wa, ha = text_block([(r['a']['label'], (1, 1, 1), set(), GOLD)], 66, FONT_XB, maxw=940)
        lb, wb, hb = text_block([(r['b']['label'], (1, 1, 1), set(), GOLD)], 66, FONT_XB, maxw=940)
        top_lbl_y = 905 - (ha - 80) / 2; top_pan_y = min(470, top_lbl_y - (ha - 80) / 2 - PH / 2 - 20)
        bot_lbl_y = 1015 + (hb - 80) / 2; bot_pan_y = bot_lbl_y + (hb - 80) / 2 + PH / 2 + 20
        ain = ease((tau + (0.25 if i == 0 else 0)) / 0.28)
        bin_ = ease((tau - T['or_rel'] + 0.05) / 0.28)
        ctx.save(); ctx.translate((1 - ain) * W + out_k * W, 0); panel(ctx, r['a']['panel'], W / 2, top_pan_y, t); ctx.restore()
        if bin_ > 0:
            ctx.save(); ctx.translate(-(1 - bin_) * W - out_k * W, 0); panel(ctx, r['b']['panel'], W / 2, bot_pan_y, t); ctx.restore()
        rv = tau - T['reveal']
        if rv < 0:
            a1 = ease((tau + (0.3 if i == 0 else 0) - 0.1) / 0.2)
            draw_layer(ctx, la, W / 2, top_lbl_y, wa, ha, alpha=a1, scale=0.85 + 0.15 * back((tau + 0.3 * (i == 0)) / 0.3))
            a2 = ease((tau - T['or_rel']) / 0.2)
            if a2 > 0: draw_layer(ctx, lb, W / 2, bot_lbl_y, wb, hb, alpha=a2, scale=0.85 + 0.15 * back((tau - T['or_rel']) / 0.3))
        else:
            pa, pb = r['pct']; k = ease(rv / 0.5); win = 0 if pa >= pb else 1
            for side, (p, y) in enumerate(((pa, top_lbl_y), (pb, bot_lbl_y))):
                col = GOLD if side == win else (1, 1, 1)
                s, w, h = text_block([(f'{ar(int(round(p * k)))}%', col, set(), GOLD)], 104 if side == win else 84, FONT_XB, maxw=500)
                sc = 1 + (0.2 * math.sin(min(1, rv / 0.35) * math.pi) if side == win else 0)
                draw_layer(ctx, s, W / 2 + (out_k * W if side else -out_k * W), y, w, h, alpha=1 - out_k, scale=sc)
        # divider + badge
        rgb(ctx, (0.03, 0.03, 0.07)); ctx.rectangle(0, MID - 7, W, 14); ctx.fill()
        glow(ctx, W / 2, MID, 120, GOLD, 0.25)
        rgb(ctx, (0.03, 0.03, 0.07)); circle(ctx, W / 2, MID, 58); ctx.fill()
        rgb(ctx, GOLD); ctx.set_line_width(5); circle(ctx, W / 2, MID, 58); ctx.stroke()
        if T['voice_end'] < tau < T['reveal']:
            fr = (tau - T['voice_end']) / (T['reveal'] - T['voice_end'])
            rgb(ctx, (1, 1, 1)); ctx.set_line_width(9); ctx.new_path()
            ctx.arc(W / 2, MID, 70, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - fr)); ctx.stroke()
        s, w, h = text_block([('أو', GOLD, set(), GOLD)], 54, FONT_XB, maxw=200, shadow=False)
        draw_layer(ctx, s, W / 2, MID + 4, w, h)
        # title pill
        s, w, h = text_block([(cfg['title'], (1, 1, 1), set(), GOLD)], 40, FONT_XB, maxw=700, shadow=False)
        from PIL import ImageFont
        bw = ImageFont.truetype(FONT_XB, 40).getlength(cfg['title'], direction='rtl', language='ar') + 70
        rgb(ctx, (0.03, 0.03, 0.08), 0.75); rrect(ctx, W / 2 - bw / 2, 52, bw, 62, 31); ctx.fill()
        rgb(ctx, GOLD, 0.8); ctx.set_line_width(3); rrect(ctx, W / 2 - bw / 2, 52, bw, 62, 31); ctx.stroke()
        draw_layer(ctx, s, W / 2, 85, w, h)
        surf.flush()
        if prev: surf.write_to_png(f'{out}_{t:05.2f}.png')
        else: ff.stdin.write(bytes(surf.get_data()))
    if not prev: ff.stdin.close(); ff.wait()
    print('done', total)

if __name__ == '__main__':
    main()
