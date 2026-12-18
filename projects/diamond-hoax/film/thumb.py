"""Cover (no spoiler): Charles Tiffany peers at a glowing diamond through his loupe while sly Arnold holds the open bag
of gems. Text 'SPOT THE LIE?' asks, never answers (the planted field and the $20,000 stones stay hidden).
Pairs with "How Two Cousins Fooled Tiffany In 1872" (title.py 100)."""
import sys
from shots import *

cam = clamp_cam((1000, 1300, 1.0), 'tiffany')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tiffany'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (20, 10, 30, 120)))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((120, 900, 1000, 1700), fill=(255, 220, 120, 120))
f.alpha_composite(g.filter(ImageFilter.GaussianBlur(100)))
# Tiffany, left: loupe in one hand, the big diamond held up in the other
U = 1.1
tx, ty = s2w(cam, 290, 1880)
tp = arm_to('tiffany', P(0, 84, 'wow', look=(0.7, -0.2)), tx, ty, cam, U, {'l': (tx - 210 * U, ty - 330 * U), 'r': (tx + 230 * U, ty - 380 * U)})
tp['holds'] = [grip('gem_diamond', lambda: s_gem('diamond'), cam, 1.4, 'r', anchor=(0.5, 0.9)),
               grip('loupe', s_loupe, cam, 1.2, 'l', anchor=(0.2, 0.55), angle=20), FIST(('l', 'r'))]
th = put_actor(f, A('tiffany'), tp, tx, ty, cam, U)
hx, hy = th['r'][2]
put_ui(f, 'sp1', s_sparkle, hx + 60, hy - 330, s=1.3, clamp=False); put_ui(f, 'sp2', s_sparkle, hx - 40, hy - 250, s=0.9, clamp=False)
# Arnold, right: sly grin, open bag of gems
ax, ay = s2w(cam, 740, 1880)
ap = arm_to('arnold', P(0, 81, 'sly', look=(-0.6, 0)), ax, ay, cam, U, {'r': (ax + 200 * U, ay - 330 * U)})
ap['holds'] = [grip('bag_o', lambda: s_bag(True), cam, 0.8, 'r', anchor=(0.5, 0.25)), FIST(('r',))]
put_actor(f, A('arnold'), ap, ax, ay, cam, U)
ui_text(f, 'SPOT THE LIE?', W / 2, 560, 160, GOLD)
ui_text(f, '1872', W / 2, 760, 100, WHITE)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
