"""Thumbnail set v3: three different styles, every arrow points at the tiny diver ("you")."""
import sys, numpy as np
from fx import *
import thumb2 as T2
from thumb2 import layer, scratch, S, WW, HH
from wlib import sonar
from diver import scuba
from PIL import Image

def arrow(c, pts, tip, col="#FF2A1F", lw=16):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    c.move_to(x0, y0); c.curve_to(x1, y1, x2, y2, x3, y3); stroke(c, col, lw)
    tx, ty, ang = tip
    c.save(); c.translate(tx, ty); c.rotate(ang)
    c.move_to(34, 0); c.line_to(-22, -30); c.line_to(-22, 30); c.close_path(); fill(c, col); c.restore()

def ring(c, x, y, r, col="#FF2A1F", lw=7):
    c.arc(x, y, r, 0, 6.2832); stroke(c, col, lw)

def compose(base, fg):
    f = layer(fg).astype(np.float32) / 255
    al = f[..., 3:4]; col = f[..., [2, 1, 0]]
    return np.clip(base * (1 - al) + col, 0, 1)

def save(img, out):
    Image.fromarray((img * 255).astype(np.uint8)).save(out)

def starbg(seed=4, k=.0009):
    bg = np.zeros((HH, WW, 3), np.float32); rng = np.random.default_rng(seed); m = rng.random((HH, WW)) < k
    bg[m] = rng.random((m.sum(), 1)) * .5; return bg

# ---- V1: Depth Theory scratchboard. Giant sinking whale + hagfish, tiny diver above, arrow to diver.
def v1(out, words):
    T2.LX, T2.LY = 1150, 520
    def subj(c):
        c.save(); c.translate(1250, 760); c.rotate(.18); c.translate(-1250, -760)
        carcass(c, 1450, 780, .82, 2.0, 1.0, .55, 0)
        c.restore()
        for k, (x, y, a) in enumerate([(900, 560, .5), (1100, 520, -.2), (1430, 560, .3), (1650, 650, -.5), (1780, 820, .7),
                                       (1050, 960, .2), (1450, 1010, -.3), (760, 760, .9)]):
            hagfish(c, x, y, .85, 2.0 + k * .4, a, 1, k)
    img = np.maximum(starbg(), scratch(layer(subj)))
    def fg(c):
        sonar(c, 330, 430, 1.3, 0, ang=35, spread=40, n=5, period=.6, rmax=300, c="#FFFFFF", a=.45)
        scuba(c, 250, 390, .2, 1.3, expr="scared", beam=1.0, ang=.6)
        W1, W2 = words
        x = text(c, W1 + " ", 60, 175, 160, "#FFFFFF", "cond", bold=True)
        text(c, W2, 60 + x, 175, 160, "#FF2A1F", "cond", bold=True)
        arrow(c, [(600, 235), (590, 300), (520, 340), (380, 360)], (362, 362, 3.0))
    save(compose(img, fg), out)

# ---- V2: BlackWater style. Colour scene from the film, serif words, arrow to the diver.
def v2(out, words):
    def all_(c):
        c.set_source_rgb(0, 0, 0); c.paint()
        c.set_source(rad(980, 620, 40, 1150, [(0, "#1F4F5E", 1), (.6, "#0A2430", 1), (1, "#02080C", 1)])); c.paint()
        seafloor(c, 0, y=900, snow=True)
        c.set_operator(cairo.OPERATOR_ADD)
        c.set_source(rad(1050, 650, 30, 900, [(0, "#2A5C6E", .9), (1, "#000000", 0)])); c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        sleeper_shark(c, 1600, 470, .62, 2.0, flip=True, jaw=.6)
        carcass(c, 1080, 800, .78, 2.0, 1.0, .9, 0)
        for k, (x, y, a) in enumerate([(820, 790, .4), (1200, 860, -.3), (1450, 770, .8), (640, 840, -.6), (1000, 735, .1)]):
            hagfish(c, x, y, .75, 2.0 + k, a, 1, k)
        octopus(c, 1500, 900, .7, 2.0)
        crab(c, 520, 960, .8, 2.0)
        c.set_source(rad(960, 540, 500, 1250, [(0, "#000000", 0), (1, "#000000", .7)])); c.paint()
        scuba(c, 300, 300, .26, 1.3, expr="scared", beam=1.0, ang=.5)
        W1, W2 = words
        text(c, W1, 760, 170, 120, "#FFFFFF", "Caladea", bold=True)
        text(c, W2, 760, 330, 190, "#FFFFFF", "Caladea", bold=True)
        arrow(c, [(740, 260), (640, 270), (560, 300), (470, 320)], (455, 323, 3.0))
    save(compose(np.zeros((HH, WW, 3), np.float32), all_), out)

# ---- V3: Moth Light scale shot. Bright blue water, giant skeleton covered in red worms, a tiny diver, few words.
def v3(out, words):
    def all_(c):
        seafloor(c, 0, y=860, snow=True)
        c.save(); c.rectangle(0, 0, 1920, 800); c.clip()
        c.set_source(lin(0, 0, 0, 800, [(0, "#2AA3D6", 1), (.6, "#137BAE", 1), (1, "#0B5C86", 1)])); c.paint(); c.restore()
        c.set_operator(cairo.OPERATOR_ADD)
        c.set_source(rad(900, -200, 100, 1300, [(0, "#4FB8E0", .5), (1, "#000000", 0)])); c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        skeleton(c, 80, 790, 1.55, 2.0, 1.0, osedax=1.0, mats=.3)
        for k, x in enumerate(range(760, 1660, 80)):
            osedax(c, x, 690 - (x - 760) * .02, .55, 2.0 + k * .3, 1, 0, 1, k)
        scuba(c, 1640, 400, .24, 1.3, flip=True, expr="wow", beam=1.0, ang=-.35)
        W1, W2 = words
        text(c, W1, 70, 170, 150, "#FFFFFF", "cond", bold=True, shadow=("#00131F", 0, 7, .8))
        text(c, W2, 70, 320, 150, "#FFD23A", "cond", bold=True, shadow=("#00131F", 0, 7, .8))
        arrow(c, [(820, 150), (1150, 100), (1430, 160), (1530, 300)], (1545, 322, 1.0))
    save(compose(np.zeros((HH, WW, 3), np.float32), all_), out)

if __name__ == "__main__":
    {"v1": v1, "v2": v2, "v3": v3}[sys.argv[1]](sys.argv[2], tuple(sys.argv[3].split("|")))
