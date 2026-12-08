"""Thumbnail v2: competitor-style scratchboard (white engraving on black), red words, red arrow."""
import sys, numpy as np
from fx import *
from wlib import sonar
from diver import scuba

S = 2; WW, HH = 1920 * S, 1080 * S

def layer(draw):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, HH); c = cairo.Context(surf); c.scale(S, S); draw(c)
    surf.flush(); a = np.ndarray((HH, WW, 4), np.uint8, surf.get_data()).copy(); return a

def scratch(a, seed=1):
    """Turn a colour layer into white engraving lines on black; keep strong reds in colour."""
    f = a[..., :3].astype(np.float32) / 255; al = a[..., 3].astype(np.float32) / 255
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    L = (.3 * r + .59 * g + .11 * b) / np.maximum(al, 1e-3)
    yy0, xx0 = np.mgrid[0:HH, 0:WW].astype(np.float32)
    light = np.clip(1.15 - np.hypot(xx0 - LX * S, yy0 - LY * S) / (1300 * S), .15, 1)
    shade = np.clip(1 - np.abs((yy0 / S) - 520) / 700, .3, 1)
    L = L * light * shade * .95
    gy, gx = np.gradient(L); edge = np.clip(np.hypot(gx, gy) * 9, 0, 1)
    yy, xx = np.mgrid[0:HH, 0:WW].astype(np.float32)
    rng = np.random.default_rng(seed); n = rng.random((HH // 16 + 1, WW // 16 + 1)).astype(np.float32)
    n = np.kron(n, np.ones((16, 16), np.float32))[:HH, :WW]
    ph = (xx * .3 + yy * .95 + n * 6) / (5.0 * S)
    hatch = (np.sin(ph * 2 * np.pi) * .5 + .5)
    lines = np.clip((L * 1.25 - hatch) * 5, 0, 1)
    dots = (rng.random((HH, WW)) < L * .05).astype(np.float32)
    w = np.clip(np.maximum(lines * .9, edge) + dots * .6, 0, 1) * al
    red = np.clip((r - np.maximum(g, b)) * 3 - .5, 0, 1) * al
    out = np.zeros((HH, WW, 3), np.float32)
    for k in range(3): out[..., k] = w * (1 - red)
    out[..., 0] += red * np.clip(r * 1.4, 0, 1); out[..., 1] += red * g * 1.1; out[..., 2] += red * b * 1.1
    return np.clip(out, 0, 1)

LX, LY = 1250, 640
def subject(c):
    c.save(); c.translate(960, 560); c.rotate(-.10); c.translate(-960, -560)
    skeleton(c, -520, 640, 2.5, 2.0, 1.0, osedax=.6, mats=0.0)
    c.restore()
    for k, (x, y, sc) in enumerate([(880, 462, .75), (960, 458, .9), (1040, 455, .8), (1120, 452, .95), (1200, 450, .8), (1290, 448, .9), (1380, 446, .75),
                                    (1470, 444, .85), (1560, 444, .7), (1650, 446, .6), (1000, 700, .6), (1180, 690, .65), (1360, 672, .6)]):
        osedax(c, x, y, sc, 2.0 + k * .3, 1, 0, 1, k)

def fg(c, words):
    sonar(c, 760, 900, 1.35, 0, ang=-35, spread=35, n=5, period=.6, rmax=380, c="#FFFFFF", a=.5)
    scuba(c, 640, 930, .2, 1.3, flip=False, expr="scared", beam=1.0, ang=-.3)
    W1, W2 = words
    x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
    text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
    c.move_to(640, 230); c.curve_to(700, 300, 760, 340, 830, 360); stroke(c, "#FF2A1F", 16)
    c.move_to(870, 368); c.line_to(810, 320); c.line_to(800, 400); c.close_path(); fill(c, "#FF2A1F")

if __name__ == "__main__":
    out, words = sys.argv[1], tuple(sys.argv[2].split("|"))
    bg = np.zeros((HH, WW, 3), np.float32)
    rng = np.random.default_rng(4); st_ = rng.random((HH, WW)) < .0009
    bg[st_] = rng.random((st_.sum(), 1)) * .5
    sub = scratch(layer(subject)); img = np.maximum(bg, sub)
    f = layer(lambda c: fg(c, words)).astype(np.float32) / 255
    al = f[..., 3:4]; col = f[..., [2, 1, 0]]
    img = img * (1 - al) + col
    from PIL import Image
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)
