import sys, json
sys.path.insert(0, '.')
from wyr_long import Txt, card, paste_center
from PIL import Image, ImageDraw, ImageFilter
S = '/home/user/wurdest-du-eher/werkstatt'
txt = Txt(S + '/fonts/Tajawal-ExtraBold.ttf')
W, H = 1280, 720; CX = W // 2
def make(right_img, left_img, out, sub='٦٢ سؤال'):
    im = Image.new('RGBA', (W, H), (0, 84, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle((CX, 0, W, H), fill=(255, 20, 140, 255))
    # light rays behind cards
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((CX + 60, 180, W - 20, 620), fill=(255, 255, 255, 70)); g.ellipse((20, 180, CX - 60, 620), fill=(255, 255, 255, 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(im); d.rectangle((CX - 7, 0, CX + 7, H), fill=(0, 0, 0, 255))
    ca = card(right_img, 560, 315, 26); cb = card(left_img, 560, 315, 26)
    paste_center(im, ca, CX + 315, 375, rot=-3)
    paste_center(im, cb, CX - 315, 375, rot=3)
    d = ImageDraw.Draw(im)
    d.ellipse((CX - 82, 375 - 82, CX + 82, 375 + 82), fill=(0, 0, 0, 255), outline=(255, 229, 0, 255), width=8)
    paste_center(im, txt.render('أو', 86, maxw=200, stroke=0, shadow=False), CX, 375)
    paste_center(im, txt.render('لو خيروك', 150, maxw=1200, stroke=14), CX, 108)
    paste_center(im, txt.render(sub, 104, color=(255, 229, 0), maxw=1000, stroke=12), CX, 610, rot=-2)
    im.convert('RGB').save(out, quality=92)
make(S + '/wyr4/assets/lambo.webp', S + '/wyr2/photo/h4a.png', '/home/user/wurdest-du-eher/was_waehlst_du/Thumbnail_A_auto_vs_geist.jpg')
make(S + '/wyr3/assets/burger.webp', S + '/wyr/assets/shawarma.png', '/home/user/wurdest-du-eher/was_waehlst_du/Thumbnail_B_essen.jpg')
make(S + '/wyr2/photo/e4a.png', S + '/wyr2/photo/e4b.png', '/home/user/wurdest-du-eher/was_waehlst_du/Thumbnail_C_schwerste_frage.jpg', sub='أصعب سؤال بالآخر')
print('ok')
