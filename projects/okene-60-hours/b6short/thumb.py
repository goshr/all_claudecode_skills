"""B6-style thumbnails painted in code (same art as the Short): 1080x1920 Shorts cover + 1280x720."""
import sys, math
sys.path.insert(0, '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos/scripts')
from props import *
from short import actor
from cast import CAST, helmet

def big_text(c, lines, x, y, size, fill, lh=1.0, sw=None):
    for i, s in enumerate(lines):
        yy = y + i * size * lh
        text(c, s, x + 6, yy + 8, size, fill=(0, 0, 0), stroke=(0, 0, 0), sw=(sw or size * .22) + 6, a=.55)
        text(c, s, x, yy, size, fill=fill, stroke=hexc('#171319'), sw=sw or size * .22)

def scene(c, W, H, head_xy, hsz, glove_xy, gs, ga):
    vgrad(c, 0, 0, W, H, [(0, (.06, .20, .27, 1)), (1, (.01, .04, .08, 1))])
    texture_layer(c, 0, 0, W, H, 6, .25)
    light_rays(c, W, 0, H * .8, a=.07, n=5)
    gx, gy = glove_xy
    glow(c, gx, gy, 380 * gs, (1, .93, .65), .55)
    hx, hy = head_xy
    head(c, hx, hy, hsz, view='front', expr='shocked', skin=CAST['nico']['skin'], hair=CAST['nico']['hair'],
         hair_col=CAST['nico']['hair_col'], seed=31, look=(-.8, .5))
    helmet(c, hx, hy, hsz, 'front')
    hand(c, gx, gy, gs, ang=ga, col='#3A3F48', sleeve='#2A2E36', glove=True, grip=.55, arm_len=900)
    ha = -.8                                    # Harrison's arm rises from the dark below-left
    wx, wy = gx + 10 * gs, gy + 4 * gs          # the glove's wrist
    ox = wx - math.cos(ha) * 40 * gs * 1.05; oy = wy - math.sin(ha) * 40 * gs * 1.05
    hand(c, ox, oy, gs * 1.05, ang=ha, col='#6E4630', grip=1.0, arm_len=1400, seed=88)
    bubbles(c, 0, 0, W, H, 3.3, n=26, seed=8, rise=150, size=1.2 * gs)
    debris(c, W, H, 1.0, n=18)

def save(surf, name):
    surf.write_to_png(name)

# 9:16 Shorts cover
W, H = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
scene(c, W, H, (650, 900), 2.05, (520, 1420), 1.75, math.pi + .1)
g = cairo.RadialGradient(W / 2, H * .5, H * .3, W / 2, H * .5, H * .8)
g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .05, .02, .04, .5); c.set_source(g); c.paint()
big_text(c, ["STILL", "BREATHING"], W / 2, 300, 150, (1, .86, .25))
save(s, 'qc/thumb_short_9x16.png')

# 16:9
W, H = 1280, 720
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
scene(c, W, H, (1010, 330), 1.2, (660, 470), 1.15, math.pi + .1)
g = cairo.RadialGradient(W / 2, H * .5, H * .3, W / 2, H * .5, H * .9)
g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .05, .02, .04, .5); c.set_source(g); c.paint()
big_text(c, ["STILL", "BREATHING"], 360, 140, 104, (1, .86, .25))
save(s, 'qc/thumb_16x9.png')
print('ok')
