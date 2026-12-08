"""Thumbnail in the reference video's visual language: black, monochrome engraved whales growing in size,
tiny human, two-word headline white + red, red arrow to the human. python3 thumb2.py [text variant]"""
import sys, math, subprocess, cairo, numpy as np
from kit2 import *
from wlib import hero_boat
from realism.whale import sperm_whale

V = sys.argv[1] if len(sys.argv) > 1 else "move"
HEAD = {"move": ("DON'T", "MOVE.."), "engine": ("ENGINE", "OFF.."), "knock": ("IT'S", "KNOCKING..")}[V]
K = 2; W_, H_ = 1920 * K, 1080 * K
SEA = 330

# ---------- layer 1: everything that becomes monochrome
s1 = cairo.ImageSurface(cairo.FORMAT_RGB24, W_, H_); c = cairo.Context(s1); c.scale(K, K)
c.set_source_rgb(0, 0, 0); c.paint()
# faint surface: a thin bright line under the headline, nothing else (pure black like the reference)
c.set_source(lin(0, SEA - 3, 0, SEA + 60, [(0, "#B8B8B8", .8), (.08, "#3A3A3A", .5), (1, "#000000", 0)]))
c.rectangle(0, SEA - 3, 1920, 63); c.fill()
hero_boat(c, 300, SEA, 0.0, s=.8, mood="shock", look=(1, .6))

def whale_at(hx, hy, s, ang, jaw):
    d = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 8))
    p = sperm_whale(d, 0, 0, s, 2.0, angle=ang, flip=True, jaw=jaw, amp=0)["head_front"]
    glow(c, hx + 160 * s, hy + 60 * s, 340 * s, "#FFFFFF", .10)              # rim of light on the head
    return sperm_whale(c, hx - p[0], hy - p[1], s, 2.0, angle=ang, flip=True, jaw=jaw, amp=0, scars=True, wet=.4)

whale_at(620, 560, .58, 58, 0.0)      # far, small
whale_at(1010, 600, .92, 58, .12)     # closer
whale_at(1470, 640, 1.45, 58, .42)    # biggest, jaw open, runs off frame
# clicks: wavefronts from the middle whale toward the boat (like the reference's rings)
for k in range(5):
    c.arc(600, 545, 60 + k * 52, math.radians(-175), math.radians(-105)); stroke(c, "#FFFFFF", 3.5, .85 - k * .14)
s1.flush()

# monochrome + engraving: contrast curve, fine stipple and hatch where the image is mid-grey
a = np.ndarray((H_, W_, 4), np.uint8, s1.get_data()).astype(np.float32)
g = (.30 * a[..., 2] + .59 * a[..., 1] + .11 * a[..., 0]) / 255
g = np.clip((g - .06) * 1.35, 0, 1) ** .9
rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H_, 0:W_]
hatch = (np.sin((xx * .8 + yy * 1.2) * 1.1) * .5 + .5)
mid = np.clip(1 - abs(g - .45) * 2.2, 0, 1)
g = g * (1 - .4 * mid * (hatch > .55)) + rng.normal(0, .035, g.shape) * (g > .05)
spark = rng.random(g.shape) > .99965                                          # specks in the black water
g = np.where(spark & (yy > SEA * K), np.maximum(g, rng.random(g.shape) * .8 + .2), g)
g = (np.clip(g, 0, 1) * 255).astype(np.uint8)
base = np.dstack([g, g, g, np.full_like(g, 255)]).copy()
out = cairo.ImageSurface.create_for_data(base, cairo.FORMAT_RGB24, W_, H_)

# ---------- layer 2: red accents + headline, drawn in colour on top
c = cairo.Context(out); c.scale(K, K)
for k in range(2):                                                            # knock rings on the hull
    c.save(); c.translate(305, SEA + 14); c.scale(1, .32); c.arc(0, 0, 70 + k * 40, 0, 2 * math.pi); c.restore()
    stroke(c, "#FF1A1A", 5 - 2 * k, .9 - .3 * k)
a1, a2 = HEAD
font(c, "display", 200)
w1 = c.text_extents(a1 + " ").x_advance
x0, y0 = 50, 205
for s_, x_, col in ((a1, x0, "#FFFFFF"), (a2, x0 + w1, "#FF1A1A")):
    c.move_to(x_, y0); c.text_path(s_); fill(c, col)
# red arrow from under the headline, curving down to the boat
c.move_to(470, 250); c.curve_to(470, 290, 420, 300, 372, 305); stroke(c, "#FF1A1A", 12, 1)
c.move_to(352, 307); c.line_to(392, 284); c.line_to(392, 326); c.close_path(); fill(c, "#FF1A1A")
out.flush()

big = "thumb2_big.png"; out.write_to_png(big)
dst = f"thumbnail_ref_{V}.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", big, "-vf", "scale=1280:720:flags=lanczos,unsharp=5:5:0.5", "-q:v", "2", dst], check=True)
print(dst)
