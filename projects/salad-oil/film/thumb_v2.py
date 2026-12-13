"""Cover v2: X-ray tank (all water, thin oil skin), smug Tino with a moneybag, shocked banker; 'IT'S NOT OIL' with OIL struck out.
Pairs with the title 'He Turned Water Into $150 Million' (no shared words). Text inside the IG 3:4 crop (y 240..1680)."""
import sys
from shots import *

cam = clamp_cam((1300, 1390, 1.0), 'tank_farm')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tank_farm'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (10, 10, 30, 120)))
put_ui(f, 'tcut_20', lambda: s_tank_cut(1.0, 0.08), W / 2, 1030, s=1.05)
ui_text(f, 'WATER', W / 2, 960, 100, BLUE)
put_actor(f, A('tino'), dict(expr='smug', look=(0.5, -0.1), arms={'l': (-60, 120), 'r': (40, 148)},
                             holds=[grip('mbag', s_moneybag, cam, 0.85, 'l', anchor=(0.5, 0.15))]), 1030, 2300, cam, 1.12)
put_actor(f, A('banker'), dict(expr='shock', face=-1, look=(-0.5, -0.2), arms={'l': (-130, -40), 'r': (130, -40)}), 1590, 2300, cam, 1.12)
ui_text(f, "IT'S NOT", W / 2, 270, 150, WHITE)
ui_text(f, 'OIL', W / 2, 450, 210, GOLD)
d = ImageDraw.Draw(f)
d.line([(W / 2 - 210, 420), (W / 2 + 210, 375)], fill=(20, 10, 10), width=46)
d.line([(W / 2 - 210, 420), (W / 2 + 210, 375)], fill=RED, width=30)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v2.jpg'
f.convert('RGB').save(out, quality=92); print(out)
