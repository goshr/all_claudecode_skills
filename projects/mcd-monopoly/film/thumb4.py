"""Cover v2 (no spoiler): a faceless shadow thief lifts the glowing $1,000,000 Boardwalk piece out of the game
while a shocked customer holds TRY AGAIN. Text 'WHO TOOK IT?' asks, never answers: the thief's identity
(the security chief) stays hidden until the video. Pairs with "Why Nobody Ever Won McDonald's Monopoly" (title.py 94)."""
import sys
from shots import *

cam = clamp_cam((900, 1300, 1.05), 'restaurant')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('restaurant'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (25, 0, 15, 140)))
# warm glow behind the thief's raised hand
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((150, 1150, 900, 1900), fill=(255, 200, 60, 150))
f.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
# shadow thief, right: arm raised, the piece in his fist
tx, ty = s2w(cam, 745, 1860)
hand = s2w(cam, 580, 1420)
tp = arm_to('jerry', P(0, 91, 'smug', look=(-0.4, 0)), tx, ty, cam, 1.45, {'l': hand})
tp['holds'] = [FIST(('l',))]
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
th = put_actor(lay, A('jerry'), tp, tx, ty, cam, 1.45)
x0, y0, x1, y1, _ = FACES[-1]; fx, fy, fr = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
a = lay.getchannel('A')
rim = Image.new('RGBA', (W, H), (250, 220, 160, 255)); rim.putalpha(a.filter(ImageFilter.MaxFilter(7)).point(lambda v: v // 2))
dark = Image.new('RGBA', (W, H), (16, 16, 26, 255)); dark.putalpha(a)
f.alpha_composite(rim); f.alpha_composite(dark)
hx, hy = th['l'][2]
d = ImageDraw.Draw(f)
for ex in (-0.36, 0.30):   # glowing eyes: the only "face" he gets
    cx, cy = fx + ex * fr, fy - 0.02 * fr
    d.ellipse((cx - 34, cy - 14, cx + 34, cy + 14), fill=(255, 250, 230, 255))
    d.ellipse((cx - 30 - 8, cy - 10, cx - 30 + 14, cy + 10), fill=(16, 16, 26, 255))
g2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).ellipse((hx - 330, hy - 300, hx + 270, hy + 180), fill=(255, 205, 70, 170))
f.alpha_composite(g2.filter(ImageFilter.GaussianBlur(60)))
put_ui(f, 'pc', s_piece('BOARDWALK', '$1,000,000'), hx + 20, hy - 90, s=1.05, angle=-10, clamp=False)
put_ui(f, 'sp1', s_sparkle, hx + 230, hy - 120, s=1.2, clamp=False); put_ui(f, 'sp2', s_sparkle, hx - 200, hy - 30, s=1.0, clamp=False)
# shocked customer, left foreground, holding his losing sticker
cx_, cy_ = s2w(cam, 220, 1870)
ch = s2w(cam, 320, 1500)
cp = arm_to('you', P(0, 92, 'shock', look=(0.5, -0.5)), cx_, cy_, cam, 1.25, {'r': ch})
cp['holds'] = [grip('try_s', s_tryagain, cam, 0.85, 'r', anchor=(0.0, 0.55))]
put_actor(f, A('you'), cp, cx_, cy_, cam, 1.25)
ui_text(f, 'WHO TOOK IT?', W / 2, 420, 190, GOLD)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v4.jpg'
f.convert('RGB').save(out, quality=92); print(out)
