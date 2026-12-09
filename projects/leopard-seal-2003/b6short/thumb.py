"""Shorts cover (1080x1920) in the same B6 art as the Short: a leopard seal rising under a lone snorkeller."""
import sys
sys.path.insert(0, '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos/scripts')
from short import *

def big_text(c, lines, x, y, size, fill, lh=1.05):
    for i, s in enumerate(lines):
        yy = y + i * size * lh
        text(c, s, x + 6, yy + 8, size, fill=(0, 0, 0), stroke=(0, 0, 0), sw=size * .22 + 6, a=.55)
        text(c, s, x, yy, size, fill=fill, stroke=hexc('#171319'), sw=size * .22)

W_, H_ = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_); c = cairo.Context(s)
vgrad(c, 0, 0, W_, H_, [(0, (.62, .84, .88, 1)), (.16, (.24, .54, .64, 1)), (.6, (.05, .17, .26, 1)), (1, (.01, .03, .06, 1))])
texture_layer(c, 0, 0, W_, H_, 9, .2); light_rays(c, W_, 300, 1500, a=.16, n=7)
silhouette(c, (.04, .10, .16, .95), lambda: swimmer(c, 'kirsty', 470, 340, .75, 0.4, kick=.6))
leopard_seal(c, 520, 1250, 1.25, rot=-1.2, jaw=.9, phase=1.0, wave=.6)
bubbles(c, 300, 300, 500, 900, 1.3, n=14, seed=4, rise=140)
g = cairo.RadialGradient(W_ / 2, H_ * .5, H_ * .3, W_ / 2, H_ * .5, H_ * .8)
g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .05, .02, .04, .5); c.set_source(g); c.paint()
big_text(c, ["IT CHOSE", "HER"], 540, 1560, 150, (.98, .86, .4))
s.write_to_png('qc/thumb_9x16.png'); print('thumb ok')
