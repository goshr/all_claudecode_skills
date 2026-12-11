"""Shorts/IG cover v2: a PARKING sign + panicking traders + falling checks, '$90 BILLION / NEVER EXISTED'.
Text kept inside the IG grid 3:4 crop (y 240..1680)."""
import sys
from shots import *


def s_psign():
    def f(c):
        c.rect(20, 20, 300, 300, (30, 90, 190), outline=10, tex=0.03, hi=(0.3, 0.25, 0.08))
        c.text(170, 172, 'P', 240, (250, 250, 250))
    return sp(340, 340, f)


cam = clamp_cam((1170, 1580, 1.2), 'garage')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('garage'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 60)))
for i in range(14):  # pile on the floor
    r = random.Random(i)
    put_ui(f, 'chk_s', CHK, r.uniform(60, 1020), r.uniform(1560, 1900), s=0.55, angle=r.uniform(-50, 50))
put_actor(f, A('trader3'), dict(expr='shock', arms={'l': (-120, -150), 'r': (120, -150)}, look=(0, -0.4)), 880, 1980, cam, 0.75)
put_actor(f, A('trader2'), dict(expr='shock', face=-1, arms={'l': (-120, -150), 'r': (120, -150)}, look=(-0.3, -0.4)), 1460, 1980, cam, 0.75)
put_ui(f, 'psign', s_psign, W / 2, 800, s=0.8, angle=-4)
for i, (x, y, a) in enumerate(((150, 620, -30), (930, 610, 25), (300, 1480, 35), (880, 1450, -25))):  # checks raining, kept off faces
    put_ui(f, 'chk_s', CHK, x, y, s=0.42, angle=a)
ui_text(f, '$90 BILLION', W / 2, 300, 150, (244, 196, 64))
ui_text(f, 'NEVER EXISTED', W / 2, 470, 112, RED)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
