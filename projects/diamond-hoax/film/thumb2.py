"""Cover v2 (no spoiler): a shocked banker pushes a cash stack toward a glowing open bag of gems held by a faceless
shadow man (glowing eyes). Text '$500,000 / FOR THIS?' asks, never answers: the planted field, the geologist and
Tiffany stay hidden. Pairs with "Would You Buy This Bag Of Gems In 1872?" (title.py 100)."""
import sys
from shots import *

cam = clamp_cam((1000, 1300, 1.05), 'bank')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('bank'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (15, 10, 30, 150)))
# shadow man, right: holds the bag out at chest height
U = 1.4
tx, ty = s2w(cam, 800, 1860)
hand = s2w(cam, 640, 1420)
tp = arm_to('arnold', P(0, 91, 'smug', look=(-0.4, 0)), tx, ty, cam, U, {'l': hand})
tp['holds'] = [FIST(('l',))]
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
th = put_actor(lay, A('arnold'), tp, tx, ty, cam, U)
x0, y0, x1, y1, _ = FACES[-1]; fx, fy, fr = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
a = lay.getchannel('A')
rim = Image.new('RGBA', (W, H), (250, 220, 160, 255)); rim.putalpha(a.filter(ImageFilter.MaxFilter(7)).point(lambda v: v // 2))
dark = Image.new('RGBA', (W, H), (16, 16, 26, 255)); dark.putalpha(a)
f.alpha_composite(rim); f.alpha_composite(dark)
d = ImageDraw.Draw(f)
for ex in (-0.36, 0.30):   # glowing eyes: the only "face" he gets
    cx, cy = fx + ex * fr, fy - 0.02 * fr
    d.ellipse((cx - 34, cy - 14, cx + 34, cy + 14), fill=(255, 250, 230, 255))
    d.ellipse((cx - 38, cy - 10, cx - 16, cy + 10), fill=(16, 16, 26, 255))
hx, hy = th['l'][2]
g2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).ellipse((hx - 300, hy - 380, hx + 260, hy + 120), fill=(255, 225, 120, 170))
f.alpha_composite(g2.filter(ImageFilter.GaussianBlur(70)))
put_ui(f, 'bag_big', lambda: s_bag(True), hx - 20, hy - 60, s=1.6, clamp=False)
for k, (dx, dy, s) in enumerate(((-200, -230, 1.3), (170, -260, 1.1), (-60, -330, 0.9), (220, -80, 0.8))):
    put_ui(f, f'sp{k}', s_sparkle, hx + dx, hy + dy, s=s, clamp=False)
# shocked banker, left foreground: pushes the cash toward the bag
cx_, cy_ = s2w(cam, 225, 1880)
ch = s2w(cam, 390, 1560)
cp = arm_to('ralston', P(0, 92, 'shock', look=(0.6, -0.3)), cx_, cy_, cam, 1.15, {'r': ch})
cp['holds'] = [grip('cash_s', s_cash, cam, 0.9, 'r', anchor=(0.2, 0.5)), FIST(('r',))]
put_actor(f, A('ralston'), cp, cx_, cy_, cam, 1.15)
ui_text(f, '$500,000', W / 2, 400, 200, GREEN)
ui_text(f, 'FOR THIS?', W / 2, 610, 170, GOLD)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v2.jpg'
f.convert('RGB').save(out, quality=92); print(out)
