"""Thumbnail set v4: v4 fixed (arrow to the diver) + three new styles. Every arrow points at the tiny diver."""
import sys, numpy as np
from fx import *
import thumb2 as T2
from thumb2 import layer, scratch, WW, HH
from thumb3 import arrow, ring, compose, save, starbg
from wlib import sonar
from diver import scuba


# ---- v4 (fixed): scratchboard skull covered in worms; the arrow now points at the diver, not the worms.
def v4(out, words):
    T2.LX, T2.LY = 1250, 640
    img = np.maximum(starbg(), scratch(layer(T2.subject)))
    def fg(c):
        sonar(c, 760, 900, 1.35, 0, ang=-35, spread=35, n=5, period=.6, rmax=380, c="#FFFFFF", a=.5)
        scuba(c, 640, 930, .2, 1.3, expr="scared", beam=1.0, ang=-.3)
        W1, W2 = words
        x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
        text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
        arrow(c, [(330, 250), (250, 480), (330, 760), (540, 880)], (560, 892, .55))
    save(compose(img, fg), out)


# ---- v5: depth-gauge infographic. Tiny diver near the light at 40 m, the whale far below at 3,000 m.
def v5(out, words):
    def all_(c):
        c.set_source(lin(0, 0, 0, 1080, [(0, "#1E7FB0", 1), (.28, "#0B3F5E", 1), (.6, "#04131F", 1), (1, "#010407", 1)])); c.paint()
        c.set_operator(cairo.OPERATOR_ADD)
        c.set_source(rad(700, -150, 50, 700, [(0, "#7FD3F5", .55), (1, "#000000", 0)])); c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        # depth gauge on the left
        c.move_to(120, 60); c.line_to(120, 1040); stroke(c, "#FFFFFF", 6, a=.8)
        for y, lab in ((90, "0 M"), (250, "40 M"), (560, "1,000 M"), (980, "3,000 M")):
            c.move_to(100, y); c.line_to(150, y); stroke(c, "#FFFFFF", 6, a=.8)
            text(c, lab, 165, y + 14, 38, "#FFFFFF" if lab != "3,000 M" else "#FF2A1F", "cond", bold=True)
        # the whale on the floor, far below, lit faintly
        c.set_source(rad(1200, 980, 40, 700, [(0, "#2A5C6E", .9), (1, "#000000", 0)])); c.paint()
        carcass(c, 1280, 990, .62, 2.0, 1.0, .9, 0)
        for k, (x, y, a) in enumerate([(1000, 965, .3), (1350, 930, -.4), (1600, 990, .6)]):
            hagfish(c, x, y, .55, 2.0 + k, a, 1, k)
        scuba(c, 760, 250, .2, 1.3, expr="scared", beam=1.0, ang=1.1)
        W1, W2 = words
        text(c, W1, 1040, 190, 150, "#FFFFFF", "cond", bold=True, shadow=("#00131F", 0, 7, .8))
        text(c, W2, 1040, 340, 150, "#FF2A1F", "cond", bold=True, shadow=("#00131F", 0, 7, .8))
        ring(c, 772, 262, 70)
        arrow(c, [(1020, 300), (960, 360), (900, 330), (860, 300)], (846, 290, 3.6))
    save(compose(np.zeros((HH, WW, 3), np.float32), all_), out)


# ---- v6: monster close-up. A giant sleeper shark fills the frame; the diver is tiny in its torch beam; yellow words.
def v6(out, words):
    def all_(c):
        c.set_source(rad(1250, 620, 60, 1200, [(0, "#20493F", 1), (.55, "#0A1E1C", 1), (1, "#010605", 1)])); c.paint()
        seafloor(c, 0, y=960, snow=True)
        carcass(c, 760, 1000, .7, 2.0, 1.0, .7, 0)
        for k, (x, y, a) in enumerate([(380, 930, .4), (620, 900, -.4), (900, 940, .7), (1100, 1000, -.2), (260, 1010, .2)]):
            hagfish(c, x, y, .7, 2.0 + k, a, 1, k)
        sleeper_shark(c, 1500, 560, 2.5, 2.0, flip=True, jaw=1.0)
        c.set_source(rad(960, 540, 600, 1250, [(0, "#000000", 0), (1, "#000000", .75)])); c.paint()
        scuba(c, 470, 600, .26, 1.3, expr="scared", beam=1.0, ang=-.1)
        W1, W2 = words
        for i, w in enumerate((W1, W2)):
            text(c, w, 70, 175 + 160 * i, 150, "#FFD23A" if i else "#FFFFFF", "cond", bold=True, shadow=("#000000", 0, 8, .9))
        ring(c, 484, 614, 85, "#FFD23A")
        arrow(c, [(560, 330), (650, 400), (650, 500), (590, 560)], (575, 572, 2.4), col="#FFD23A")
    save(compose(np.zeros((HH, WW, 3), np.float32), all_), out)


# ---- v7: "night shift" glow. Dark skeleton whose bones glow orange with bacteria mats; diver in silhouette.
def v7(out, words):
    T2.LX, T2.LY = 900, 760
    def subj(c):
        skeleton(c, 60, 860, 1.6, 2.0, 1.0, osedax=.5, mats=1.0)
    img = np.maximum(starbg(7), scratch(layer(subj)) * .8)
    glow = layer(lambda c: (c.set_source(rad(950, 820, 50, 900, [(0, "#FF8A2A", .55), (1, "#000000", 0)])), c.paint()))
    gl = glow[..., [2, 1, 0]].astype(np.float32) / 255
    img = np.clip(img * (1 + gl * 2.2) + gl * .6, 0, 1)
    def fg(c):
        scuba(c, 1560, 380, .22, 1.3, flip=True, expr="wow", beam=1.0, ang=.5)
        W1, W2 = words
        text(c, W1, 70, 170, 140, "#FFFFFF", "Caladea", bold=True)
        text(c, W2, 70, 330, 170, "#FF8A2A", "Caladea", bold=True)
        arrow(c, [(1000, 160), (1250, 120), (1420, 200), (1500, 320)], (1512, 345, 1.1))
    save(compose(img, fg), out)


# ---- FINAL: v4 tuned for the feed. Bigger diver with a red ring, so the "you" is readable at 120 px.
def final(out, words):
    T2.LX, T2.LY = 1250, 640
    img = np.maximum(starbg(), scratch(layer(T2.subject)))
    def fg(c):
        sonar(c, 800, 880, 1.6, 0, ang=-35, spread=35, n=5, period=.6, rmax=420, c="#FFFFFF", a=.55)
        scuba(c, 640, 910, .32, 1.3, expr="scared", beam=1.0, ang=-.3)
        ring(c, 650, 912, 105, lw=8)
        W1, W2 = words
        x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
        text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
        arrow(c, [(330, 250), (240, 470), (260, 680), (465, 790)], (487, 803, .55), lw=20)
    save(compose(img, fg), out)


# ---- FINAL v2: no ring. The diver gets a soft white glow so it still reads at 120 px; the arrow stops short of it.
def final2(out, words):
    T2.LX, T2.LY = 1250, 640
    img = np.maximum(starbg(), scratch(layer(T2.subject)))
    def fg(c):
        c.set_source(rad(640, 900, 10, 150, [(0, "#FFFFFF", .32), (.5, "#BFD8E8", .12), (1, "#000000", 0)])); c.paint()
        sonar(c, 800, 880, 1.6, 0, ang=-35, spread=35, n=5, period=.6, rmax=420, c="#FFFFFF", a=.55)
        scuba(c, 640, 900, .36, 1.3, expr="scared", beam=1.0, ang=-.3)
        W1, W2 = words
        x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
        text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
        arrow(c, [(330, 250), (240, 480), (280, 700), (450, 810)], (472, 822, .55), lw=20)
    save(compose(img, fg), out)


# ---- FINAL v3 (Depth Theory formula, checked on YouTube's top 20): no ring, thin arrow,
# the tiny diver is made visible by a bright torch beam cutting toward the skull.
def final3(out, words):
    T2.LX, T2.LY = 1250, 640
    img = np.maximum(starbg(), scratch(layer(T2.subject)))
    def fg(c):
        import math
        x0, y0 = 668, 902
        for k, (spread, alpha) in enumerate(((.30, .10), (.20, .16), (.11, .28))):
            ang = -.62
            c.move_to(x0, y0)
            c.line_to(x0 + 620 * math.cos(ang - spread), y0 + 620 * math.sin(ang - spread))
            c.line_to(x0 + 620 * math.cos(ang + spread), y0 + 620 * math.sin(ang + spread))
            c.close_path()
            c.set_source(rad(x0, y0, 5, 620, [(0, "#FFFFFF", alpha * 2.6), (.5, "#FFFFFF", alpha), (1, "#FFFFFF", 0)])); c.fill()
        sonar(c, 640, 905, 1.6, 0, ang=150, spread=40, n=4, period=.6, rmax=260, c="#FFFFFF", a=.5)
        scuba(c, 640, 910, .26, 1.3, expr="scared", beam=0.0, ang=-.6)
        W1, W2 = words
        x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
        text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
        arrow(c, [(420, 240), (380, 480), (420, 690), (560, 835)], (575, 852, .85), lw=12)
    save(compose(img, fg), out)


# ---- FINAL v4: like Depth Theory, the arrow crosses only empty black water. The skull moves down,
# the diver floats in front of the snout and lights the worms; the arrow runs from "BONE.." to the diver.
def final4(out, words):
    T2.LX, T2.LY = 1150, 760
    def subj(c):
        c.save(); c.translate(-60, 130); T2.subject(c); c.restore()
    img = np.maximum(starbg(), scratch(layer(subj)))
    def fg(c):
        import math
        x0, y0 = 1710, 380
        for spread, alpha in ((.30, .10), (.20, .16), (.11, .28)):
            ang = math.pi - .55
            c.move_to(x0, y0)
            c.line_to(x0 + 600 * math.cos(ang - spread), y0 + 600 * math.sin(ang - spread))
            c.line_to(x0 + 600 * math.cos(ang + spread), y0 + 600 * math.sin(ang + spread))
            c.close_path()
            c.set_source(rad(x0, y0, 5, 600, [(0, "#FFFFFF", alpha * 2.6), (.5, "#FFFFFF", alpha), (1, "#FFFFFF", 0)])); c.fill()
        sonar(c, 1690, 395, 1.6, 0, ang=200, spread=40, n=4, period=.6, rmax=240, c="#FFFFFF", a=.5)
        scuba(c, 1730, 370, .26, 1.3, flip=True, expr="scared", beam=0.0, ang=.55)
        W1, W2 = words
        x = text(c, W1 + " ", 70, 175, 165, "#FFFFFF", "cond", bold=True)
        text(c, W2, 70 + x, 175, 165, "#FF2A1F", "cond", bold=True)
        arrow(c, [(1330, 150), (1500, 110), (1640, 170), (1690, 280)], (1697, 302, 1.35), lw=12)
    save(compose(img, fg), out)


# ---- FINAL v5: the Depth Theory layout measured from their top thumbnails.
# Giant engraved dead whale, head facing left, filling the right ~65%; tiny diver bottom-left with a thin dotted torch spray;
# sonar rings from the head toward the diver; thin red arrow from under the words down to the diver.
def final5(out, words, font_role="sans"):
    import math
    T2.LX, T2.LY = 1050, 520
    def subj(c):
        c.save(); c.translate(2420, 640); c.scale(-1, 1)
        carcass(c, 0, 0, 1.8, 2.0, 1.0, .75, 0)
        c.restore()
        for k, (x, y, a) in enumerate([(930, 520, .5), (1180, 760, -.3), (1500, 420, .2), (1700, 860, .6)]):
            hagfish(c, x, y, 1.1, 2.0 + k, a, 1, k)
    img = np.maximum(starbg(5, .0012), scratch(layer(subj)))
    def fg(c):
        for k in range(7):
            r = 110 + k * 55
            c.arc(720, 640, r, math.radians(150), math.radians(212)); stroke(c, "#FFFFFF", 2.2, .55 - k * .06)
        rr = np.random.default_rng(9); x0, y0 = 296, 820
        for _ in range(420):
            d = rr.uniform(0, 1) ** .7 * 170; a_ = rr.normal(-.32, .09)
            ell(c, x0 + d * math.cos(a_), y0 + d * math.sin(a_), 1.2, 1.2); fill(c, "#FFFFFF", .75 * (1 - d / 190))
        scuba(c, 262, 836, .15, 1.3, expr="scared", beam=0.0, ang=-.32)
        W1, W2 = words
        x = text(c, W1 + " ", 50, 160, 118, "#FFFFFF", font_role, bold=True)
        text(c, W2, 50 + x, 160, 118, "#FF1A1A", font_role, bold=True)
        arrow(c, [(560, 225), (470, 420), (360, 640), (300, 760)], (292, 776, 2.05), col="#FF1A1A", lw=9)
    save(compose(img, fg), out)


if __name__ == "__main__":
    {"final": final, "final5": final5, "final4": final4, "final3": final3, "final2": final2, "v4": v4, "v5": v5, "v6": v6, "v7": v7}[sys.argv[1]](sys.argv[2], tuple(sys.argv[3].split("|")))
