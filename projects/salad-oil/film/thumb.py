"""Shorts/IG cover: shocked inspector holds an oil-tipped dipstick beside an X-ray tank (thin oil over water), 'THE STICK LIED'.
Text kept inside the IG grid 3:4 crop (y 240..1680); faces clear of text."""
import sys
from shots import *

cam = clamp_cam((1300, 1390, 1.0), 'tank_farm')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tank_farm'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (10, 10, 30, 90)))
put_ui(f, 'tcut_20', lambda: s_tank_cut(1.0, 0.08), 760, 1180, s=1.15)
ui_text(f, 'OIL', 760, 860, 64, GOLD)
ui_text(f, 'WATER', 760, 1300, 90, BLUE)
pose = dict(expr='shock', face=-1, look=(-0.4, -0.2), arms={'l': (-120, -60), 'r': (40, 148)}, holds=[FIST(('l',))])
h = put_actor(f, A('insp'), pose, 1150, 2120, cam, 1.15)
stick_from_hand(f, cam, h, 'l', 0.12)
ui_text(f, 'THE STICK', W / 2, 300, 150, WHITE)
ui_text(f, 'LIED', W / 2, 470, 190, RED)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
