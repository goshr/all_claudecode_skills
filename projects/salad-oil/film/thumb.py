"""Shorts/IG cover v2: shocked inspector checks a note with a magnifier, smug Reis behind a cash pile, 'NOT ONE FAKE'.
Text kept inside the IG grid 3:4 crop (y 240..1680); faces clear of text."""
import sys
from shots import *

cam = clamp_cam((1000, 1440, 1.05), 'bank_hall')
f = Image.new('RGBA', (W, H), (0, 0, 0, 255))
img, res = WORLD('bank_hall'); blit_world(f, img, res, cam)
f.alpha_composite(Image.new('RGBA', (W, H), (10, 0, 20, 110)))
for k in range(16):  # cash stack beside Reis
    put_sprite(f, 'note_s', NOTE, 560 + (k % 2) * 8, 2000 - k * 26, cam, 0.42, angle=(k % 3 - 1) * 3)
put_actor(f, A('reis'), dict(expr='smug', look=(0.6, 0), arms={'l': (-40, 140), 'r': (60, 40)}), 760, 2000, cam, 1.05)
put_actor(f, A('inspector'), dict(expr='shock', face=-1, look=(-0.2, 0.5), arms={'l': (-120, -20), 'r': (110, -20)},
                                  holds=[grip('note_s', NOTE, cam, 0.34, 'l', anchor=(0.8, 0.5))]), 1250, 2040, cam, 1.1)
put_ui(f, 'note_big', NOTE, W / 2 + 20, 1450, s=0.95, angle=-6)
put_ui(f, 'magnifier', s_magnifier, W / 2 + 130, 1430, s=1.6)
ui_text(f, 'LISBON 1925', W / 2, 640, 70, GOLD)
ui_text(f, 'NOT ONE', W / 2, 300, 160, WHITE)
ui_text(f, 'FAKE', W / 2, 470, 200, RED)
f = film_look(f.convert('RGB'), 0.0)
out = sys.argv[1] if len(sys.argv) > 1 else 'out/thumbnail.jpg'
f.convert('RGB').save(out, quality=92); print(out)
