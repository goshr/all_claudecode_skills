"""Cover v6 = v5 with a SHOCKED inspector, bigger cast and a red arrow onto WATER.
Cover v5 (Portugal-style story scene): smug Tino secretly hoses WATER into an OIL tank (cut-away: all water,
thin oil skin), fooled inspector proudly holds up a dipstick with an oil tip, money bags at Tino's feet.
Text '$150M OF WATER'. Pairs with 'He Fooled 51 Banks With Fake Oil Tanks' (title.py 100). IG 3:4 safe."""
import sys
from shots import *

cam = clamp_cam((1300, 1440, 1.05), 'tank_farm')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tank_farm'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (10, 0, 30, 110)))
TX, TY, TS = 540, 1060, 1.0                                               # tank cut-away (screen), behind the cast
put_ui(f, 'tcut5', lambda: s_tank_cut(1.0, 0.06), TX, TY, s=TS)
ui_text(f, 'OIL', TX + 60, 800, 70, WHITE)
ui_text(f, 'WATER', TX, 1060, 120, WHITE)
U = 0.95
tx, ty = s2w(cam, 215, 1900)                                              # Tino, left
nz = s2w(cam, 420, 1560)
tp = arm_to('tino', P(0, 71, 'smug', look=(0.6, -0.4)), tx, ty, cam, U, {'r': nz})
tp['holds'] = [FIST(('r',))]
for k in range(5):                                                        # money bags at his feet
    put_sprite(f, 'bag', s_moneybag, tx - 100 + (k % 3) * 110, ty + 20 - (k // 3) * 110, cam, 0.45)
ix, iy = s2w(cam, 870, 1900)                                              # inspector, right: fooled by the oil tip
st = s2w(cam, 690, 1420)
ip = arm_to('insp', P(0, 72, 'shock', face=-1, look=(-0.6, -0.6)), ix, iy, cam, U, {'l': st})
ip['holds'] = [FIST(('l',))]
put_sprite(f, 'dip5', lambda: s_dipstick2(0.14), st[0], st[1] - 40, cam, 0.5, (0.5, 0.0))
th = put_actor(f, A('tino'), tp, tx, ty, cam, U)
put_actor(f, A('insp'), ip, ix, iy, cam, U)
d = ImageDraw.Draw(f)
hx, hy = th['r'][2]                                                       # hose from Tino's fist over the tank lip
hose = [(hx - 60, hy + 140), (hx, hy), (hx + 10, 900), (330, 650), (400, 625)]
for w_, col in ((40, (20, 20, 20)), (26, (60, 140, 70))):
    d.line(hose, fill=col, width=w_, joint='curve')
for w_, col in ((44, (20, 30, 60)), (28, (90, 170, 240)), (8, (210, 240, 255))):
    d.line([(405, 625), (440, 650), (450, 740)], fill=col, width=w_, joint='curve')
d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=(250, 226, 200), outline=(20, 20, 20), width=6)  # fist over the hose
for w_, col in ((46, (20, 6, 6)), (30, (236, 60, 50))):                   # red arrow onto WATER
    d.line([(930, 660), (880, 880)], fill=col, width=w_)
d.polygon([(850, 985), (810, 860), (940, 880)], fill=(236, 60, 50), outline=(20, 6, 6), width=8)
ui_text(f, '$150M', W / 2, 340, 210, GOLD)
ui_text(f, 'OF WATER', W / 2, 520, 140, BLUE)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v6.jpg'
f.convert('RGB').save(out, quality=92); print(out)
