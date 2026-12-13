"""Cover v3 (max click): giant smug Tino holds up a glass, water with a thin skin of oil; '$150M FOR THIS?'.
Pairs with a title that does not repeat the cover words. Text and face inside the IG 3:4 crop (y 240..1680)."""
import sys
from shots import *

cam = clamp_cam((1300, 1300, 1.0), 'tank_farm')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('tank_farm'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (40, 0, 10, 150)))            # dark red mood
U = 1.8
fx, fy = s2w(cam, 360, 2040)                                              # feet far below the frame: head-and-shoulders close-up
gx, gy = s2w(cam, 805, 1430)                                              # where the glass is held up
pose = arm_to('tino', P(0, 71, 'smug', look=(0.7, -0.4)), fx, fy, cam, U, {'r': (gx, gy)})
pose['holds'] = [grip('glass', s_glass, cam, 1.1, 'r', anchor=(0.5, 0.66))]
put_actor(f, A('tino'), pose, fx, fy, cam, U)
d = ImageDraw.Draw(f)
for w_, col in ((46, (20, 6, 6)), (30, (236, 60, 50))):                   # red arrow from the text to the glass
    d.line([(860, 660), (830, 900)], fill=col, width=w_)
    d.polygon([(824, 1000), (760, 880), (900, 892)] if w_ == 30 else [(823, 1022), (742, 870), (918, 884)], fill=col)
ui_text(f, '$150M', W / 2, 370, 250, GOLD)
ui_text(f, 'FOR THIS?', W / 2, 565, 150, WHITE)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail_v3.jpg'
f.convert('RGB').save(out, quality=92); print(out)
