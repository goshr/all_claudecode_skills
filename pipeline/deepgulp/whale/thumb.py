"""YouTube thumbnail for the sperm whale film: 1280x720 JPEG, drawn with the film's own art.
python3 thumb.py [variant]   variant: knock (default) | hello"""
import sys, math, cairo
from kit2 import *
from wlib import hero_boat, sonar
from realism.whale import sperm_whale

V = sys.argv[1] if len(sys.argv) > 1 else "knock"
K = 2                                                     # draw at 3840x2160, downscale for crispness
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 1920 * K, 1080 * K)
ctx = cairo.Context(surf); ctx.scale(K, K)
SEA = 400

# night sky + thin bright surface, then near-black deep water (high contrast like the reference)
ctx.set_source(lin(0, 0, 0, SEA, [(0, "#05070D", 1), (1, "#1B2A3A", 1)])); ctx.rectangle(0, 0, 1920, SEA); ctx.fill()
ctx.set_source(lin(0, SEA, 0, 1080, [(0, "#0E3550", 1), (.25, "#071C2C", 1), (1, "#010407", 1)])); ctx.rectangle(0, SEA, 1920, 780); ctx.fill()
for i in range(5):                                        # faint god rays from the surface
    X.beam(ctx, 250 + i * 330, SEA, 92 + (i - 2) * 5, 4, 900, c="#CFF6FF", a=.16, t=1.0, seed=i)
X.snow(ctx, 3.0, 140, seed=9, layer_z=.8, a=.55, fall=-10, cam=(0, 0))

# the whale: huge, rising from the dark toward the boat, head up-left
WS, ANG = 1.9, 34
_d = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 8))
p0 = sperm_whale(_d, 0, 0, WS, 2.0, angle=ANG, flip=True, jaw=.3, amp=0)["head_front"]   # where the head lands
TX, TY = 1010, 600                                        # head target: just below and right of the boat
glow(ctx, TX + 120, TY + 80, 600, "#2C7FA8", .45)         # light around the head so it reads
pts = sperm_whale(ctx, TX - p0[0], TY - p0[1], WS, 2.0, angle=ANG, flip=True, jaw=.3, amp=0, scars=True, wet=.3)

# clicks: wavefronts from the head up to the boat
hx, hy = 1120, 540                                         # top of the head block
for k in range(5):
    r = 90 + k * 70
    ctx.arc(hx, hy, r, math.radians(-200), math.radians(-120)); stroke(ctx, "#9AF7FF", 5 - k * .6, .85 - k * .13)

# tiny boat + scared viewer on the surface
ctx.set_source(lin(0, SEA - 6, 0, SEA + 10, [(0, "#9FD8EE", .9), (1, "#0E3550", 0)])); ctx.rectangle(0, SEA - 4, 1920, 14); ctx.fill()
hero_boat(ctx, 760, SEA, 0.0, s=1.25, mood="shock", look=(1, .6))

# red impact rings on the hull: the knock
for k in range(3):
    ctx.save(); ctx.translate(770, SEA + 30); ctx.scale(1, .35); ctx.arc(0, 0, 120 + k * 55, 0, 2 * math.pi); ctx.restore()
    stroke(ctx, "#FF1E1E", 7 - 2 * k, .9 - .25 * k)

# headline: 2 words, white + red, giant
if V == "hello":
    a, b = "IT'S SAYING", "HELLO.."
else:
    a, b = "IT'S", "KNOCKING.."
font(ctx, "display", 175)
wa = ctx.text_extents(a + " ").x_advance; wb = ctx.text_extents(b).x_advance
x0 = 60; y0 = 200
for s_, x_, c in ((a, x0, "#FFFFFF"), (b, x0 + wa, "#FF1E1E")):
    ctx.move_to(x_ + 6, y0 + 7); ctx.text_path(s_); fill(ctx, "#000000", .8)
    ctx.move_to(x_, y0); ctx.text_path(s_); fill(ctx, c)

ctx.set_source_rgba(0, 0, 0, 0)
big = "thumb_big.png"; surf.write_to_png(big)
import subprocess
out = f"thumbnail_{V}.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", big, "-vf", "scale=1280:720:flags=lanczos,unsharp=5:5:0.6", "-q:v", "2", out], check=True)
print(out)
