"""Cover v4 (data-backed): tank stencilled OIL, cut open: it is all water, gushing from a bullet hole.
Shocked banker close-up. Text 'ALL WATER'. Pairs with 'He Fooled 51 Banks With Fake Oil Tanks' (score 100)."""
import sys
from shots import *

cam = clamp_cam((1300, 1390, 1.0), 'tank_farm')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tank_farm'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (10, 10, 40, 140)))
TX, TY, TS = 600, 1110, 1.05                                              # tank cut-away, left half
put_ui(f, 'tcut4', lambda: s_tank_cut(1.0, 0.05), TX, TY, s=TS)
d = ImageDraw.Draw(f)
x0, y0 = TX - 300 * TS * 0.95, 1180                                      # solid water jet arcing out of a hole
pts = [(x0 - 330 * k / 20, y0 + 40 * k / 20 + 560 * (k / 20) ** 2) for k in range(21)]
for w_, col in ((86, (20, 30, 60)), (66, (90, 170, 240)), (22, (200, 235, 255))):
    d.line(pts, fill=col, width=w_, joint='curve')
d.ellipse([x0 - 360, 1700, x0 - 120, 1800], fill=(90, 170, 240), outline=(20, 30, 60), width=8)   # puddle
d.ellipse([x0 - 26, 1154, x0 + 26, 1206], fill=(15, 15, 25))              # the hole
ui_text(f, 'OIL', TX, 1000, 190, GOLD)                                     # the lie stencilled on the tank
put_actor(f, A('banker'), dict(expr='shock', face=-1, look=(-0.8, -0.3), arms={'l': (-70, -150), 'r': (80, -150)}),
          *s2w(cam, 860, 2250), cam, 1.45)
ui_text(f, 'ALL', W / 2, 380, 190, WHITE)
ui_text(f, 'WATER', W / 2, 580, 230, BLUE)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v4.jpg'
f.convert('RGB').save(out, quality=92); print(out)
