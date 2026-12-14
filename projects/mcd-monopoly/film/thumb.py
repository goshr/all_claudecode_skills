"""Cover: smug Jerry slips the gold $1,000,000 piece into his blazer pocket while a sad customer holds TRY AGAIN.
Text 'RIGGED?' (asks, never answers). Pairs with "McDonald's Paid Him To Stop Cheaters. He Took $24M". IG 3:4 safe."""
import sys
from shots import *

cam = clamp_cam((900, 1300, 1.05), 'restaurant')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('restaurant'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (20, 0, 10, 90)))
U = 1.4
cx, cy = s2w(cam, 230, 2000)                                   # sad customer, left, holding the losing sticker
ch = s2w(cam, 300, 1640)
cp = arm_to('you', P(0, 92, 'sad_closed', look=(0.4, 0)), cx, cy, cam, 1.25, {'r': ch})
cp['holds'] = [grip('try_s', s_tryagain, cam, 0.8, 'r', anchor=(0.5, 0.6))]
jx, jy = s2w(cam, 740, 2080)                                   # Jerry, right, piece going into his pocket
jp = P(0, 91, 'smug', look=(-0.5, 0.1))
put_actor(f, A('you'), cp, cx, cy, cam, 1.25)
put_actor(f, A('jerry'), jp, jx, jy, cam, U)
fx, fy, fr = FACES[-1][0] / 2 + FACES[-1][2] / 2, FACES[-1][1] / 2 + FACES[-1][3] / 2, (FACES[-1][2] - FACES[-1][0]) / 2
px, py = fx + fr * 0.52, fy + fr * 1.6
put_ui(f, 'pc', s_piece('BOARDWALK', '$1,000,000'), px, py - 40, s=1.0, angle=-12, clamp=False)
pw = fr * 0.6
ImageDraw.Draw(f).rectangle((px - pw / 2, py + 4, px + pw / 2, py + fr * 0.4), fill=(31, 43, 74, 255), outline=(23, 19, 25, 255), width=6)
d = ImageDraw.Draw(f)
for w_, col in ((46, (20, 6, 6)), (30, (236, 60, 50))):         # red arrow onto the piece
    d.line([(1040, 1250), (px + 90, py - 120)], fill=col, width=w_)
a = (px + 60, py - 80)
d.polygon([a, (a[0] + 110, a[1] - 20), (a[0] + 40, a[1] - 110)], fill=(236, 60, 50), outline=(20, 6, 6), width=8)
ui_text(f, 'RIGGED?', W / 2, 600, 240, RED)
ui_text(f, '$24,000,000', W / 2, 830, 125, GOLD)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
