"""Shorts/IG cover: grinning Reis fanning real escudos in front of the Bank of Portugal, 'ZERO FAKES'.
Text kept inside the IG grid 3:4 crop (y 240..1680); faces clear of text."""
import sys
from shots import *

cam = clamp_cam((900, 1330, 1.15), 'bop_facade')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('bop_facade'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 70)))
for i in range(12):  # notes on the ground
    r = random.Random(i)
    put_ui(f, 'note_s', NOTE, r.uniform(60, 1020), r.uniform(1640, 1900), s=0.6, angle=r.uniform(-50, 50), clamp=False)
pose = dict(expr='grin', arms={'l': (-110, -40), 'r': (110, -40)}, look=(0, 0),
            holds=[grip('note_s', NOTE, cam, 0.34, 'l', anchor=(0.8, 0.6)), grip('note_s', NOTE, cam, 0.34, 'r', anchor=(0.2, 0.6))])
put_actor(f, A('reis'), pose, 900, 2080, cam, 1.25)
for x, y, a in ((140, 700, -30), (950, 690, 25)):  # notes raining, kept off the face
    put_ui(f, 'note_s', NOTE, x, y, s=0.5, angle=a)
ui_text(f, 'ZERO FAKES', W / 2, 330, 170, (244, 196, 64))
ui_text(f, 'LISBON 1925', W / 2, 500, 80, WHITE)
f = film_look(f.convert('RGB'), 0.0) if 'film_look' in globals() else f
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
