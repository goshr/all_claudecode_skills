"""Scratchboard-engraving thumbnail (style of the reference: black, etched monochrome whales, red accents).
python3 thumb3.py [move|engine|knock]"""
import sys, math, subprocess, cairo, numpy as np
from scipy import ndimage as nd
from kit2 import *
from wlib import hero_boat
from realism.whale import sperm_whale

V = sys.argv[1] if len(sys.argv) > 1 else "move"
HEAD = {"move": ("DON'T", "MOVE.."), "engine": ("ENGINE", "OFF.."), "knock": ("IT'S", "KNOCKING..")}[V]
K = 2; W_, H_ = 1920 * K, 1080 * K
SEA = 470
WHALES = [(690, 640, .8, 62, 0.0), (1080, 680, 1.15, 62, .12), (1530, 700, 1.7, 62, .45)]   # head x, y, size, angle, jaw

def surf():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W_, H_); c = cairo.Context(s); c.scale(K, K)
    c.set_source_rgb(0, 0, 0); c.paint(); return s, c
def gray(s):
    s.flush(); a = np.ndarray((H_, W_, 4), np.uint8, s.get_data()).astype(np.float32)
    return (.30 * a[..., 2] + .59 * a[..., 1] + .11 * a[..., 0]) / 255
def place(c, hx, hy, sc, ang, jaw):
    d = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 8))
    p = sperm_whale(d, 0, 0, sc, 2.0, angle=ang, flip=True, jaw=jaw, amp=0)["head_front"]
    sperm_whale(c, hx - p[0], hy - p[1], sc, 2.0, angle=ang, flip=True, jaw=jaw, amp=0, scars=True, wet=0)

rng = np.random.default_rng(11)
def noise(sig):
    n = nd.gaussian_filter(rng.standard_normal((H_, W_)).astype(np.float32), sig); return n / (n.std() + 1e-6)

out = np.zeros((H_, W_), np.float32)
yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
for i, w in enumerate(WHALES):                       # far to near, so nearer whales cover farther ones
    s, c = surf(); place(c, *w); L = gray(s)
    M = (L > .03).astype(np.float32)
    M = nd.binary_erosion(M > .5, iterations=1).astype(np.float32)
    # volume: height from distance-to-edge, lit from the upper left (toward the surface)
    d = nd.distance_transform_edt(M)
    h = nd.gaussian_filter(np.sqrt(d) * 1.0, 9 * K)
    gy, gx = np.gradient(h)
    nx, ny, nz = -gx * 14, -gy * 14, np.ones_like(h); nn = np.sqrt(nx * nx + ny * ny + 1)
    lx, ly, lz = -.55, -.7, .45; ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((nx * lx + ny * ly + nz * lz) / (nn * ln), 0, 1)
    shade = .04 + .78 * lam ** 1.6
    # engraved detail: the drawing's own lines (scars, wrinkles, eye, mouth) as high-pass, plus fine etching
    hp = np.clip((L - nd.gaussian_filter(L, 5 * K)) * 3.5, 0, .8)
    n1 = noise(4 * K)
    cracks = np.exp(-(n1 / .07) ** 2) * .22 * lam
    stip = (noise(.7 * K) > 2.0) * .35 * lam
    rim = np.exp(-d / (1.2 * K)) * .5 * (lam > .25)
    detail = (L > .78) * .6
    skin = shade + hp + cracks + stip + rim + detail
    hx, hy = w[0] * K, w[1] * K                       # bodies fade into black away from the head
    fade = np.clip(1.25 - np.hypot(xx - hx, yy - hy) / (w[2] * 760 * K), 0, 1) ** 1.2
    skin = np.clip(skin, 0, 1) * (.18 + .82 * fade)
    out = out * (1 - M) + skin * M

# sound rings from the middle whale's mouth up toward the boat
s, c = surf()
for k in range(9):
    c.arc(1010, 760, 50 + k * 34, math.radians(-215), math.radians(-120)); stroke(c, "#FFFFFF", 2.2, .9 - k * .085)
out = np.maximum(out, gray(s))
# surface line, boat (engraved white), specks
s, c = surf()
c.set_source(lin(0, SEA - 2, 0, SEA + 50, [(0, "#DDDDDD", .9), (.1, "#444444", .4), (1, "#000000", 0)])); c.rectangle(0, SEA - 2, 1920, 52); c.fill()
hero_boat(c, 280, SEA, 0.0, s=.75, mood="shock", look=(1, .6))
B = gray(s); out = np.where(B > .02, B, out)
spark = (rng.random((H_, W_)) > .9996) & (out < .05)
out = np.where(spark, rng.random((H_, W_)) * .7 + .3, out)
g = (np.clip(out, 0, 1) * 255).astype(np.uint8)
img = np.dstack([g, g, g, np.full_like(g, 255)]).copy()
o = cairo.ImageSurface.create_for_data(img, cairo.FORMAT_RGB24, W_, H_)

# red + white headline (heavy rounded sans like the reference) and the long red arrow
c = cairo.Context(o); c.scale(K, K)
a1, a2 = HEAD
c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(165)
w1 = c.text_extents(a1 + " ").x_advance
for s_, x_, col in ((a1, 40, "#FFFFFF"), (a2, 40 + w1, "#FF1A1A")):
    c.move_to(x_ + 5, 175 + 6); c.text_path(s_); fill(c, "#000000", .9)
    c.move_to(x_, 175); c.text_path(s_); fill(c, col)
c.move_to(560, 230); c.curve_to(470, 260, 340, 300, 300, 395); stroke(c, "#FF1A1A", 11, 1)
c.move_to(292, 425); c.line_to(276, 380); c.line_to(318, 392); c.close_path(); fill(c, "#FF1A1A")
for k in range(2):                                   # knock rings on the hull
    c.save(); c.translate(285, SEA + 12); c.scale(1, .3); c.arc(0, 0, 95 + k * 45, 0, 2 * math.pi); c.restore()
    stroke(c, "#FF1A1A", 4 - k * 1.5, .9 - .35 * k)
o.flush()
big = "thumb3_big.png"; o.write_to_png(big)
dst = f"thumbnail_etched_{V}.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", big, "-vf", "scale=1280:720:flags=lanczos,unsharp=5:5:0.7", "-q:v", "2", dst], check=True)
print(dst)
