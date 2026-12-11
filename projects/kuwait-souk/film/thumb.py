"""Shorts cover: shocked traders in the garage, a giant bounced check, 'IT BOUNCED'."""
import sys
from shots import *

cam = clamp_cam((1170, 1580, 1.2), 'garage')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('garage'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 70)))
put_actor(f, A('trader3'), dict(expr='shock', arms={'l': (-120, -150), 'r': (120, -150)}, look=(0, -0.4)), 900, 1880, cam, 0.72)
put_actor(f, A('trader2'), dict(expr='shock', face=-1, arms={'l': (-120, -150), 'r': (120, -150)}, look=(-0.3, -0.4)), 1440, 1880, cam, 0.72)
for i in range(14):
    r = random.Random(i)
    put_ui(f, 'chk_s', CHK, r.uniform(60, 1020), r.uniform(1480, 1900), s=0.55, angle=r.uniform(-50, 50))
put_ui(f, 'chk_s', CHK, W / 2, 1240, s=1.2, angle=8)
put_ui(f, 'bounced', s_bounced, W / 2, 1240, s=1.25, angle=-10)
ui_text(f, 'IT BOUNCED', W / 2, 330, 150, RED)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
