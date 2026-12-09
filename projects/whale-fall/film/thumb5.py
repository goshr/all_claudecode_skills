"""Final thumbnail in the Depth Theory layout (measured from their top 4 thumbnails, Dec 2026):
giant engraved whale head facing left over the right ~65%, tiny diver bottom-left with a thin dotted torch spray,
sonar rings between them, two-word heavy headline white + red with '..', thin red arrow from the words to the diver.
python3 thumb5.py out.png "WORD1|WORD2.." """
import sys, math, numpy as np
sys.path.append("/home/user/whale")
from fx import *
import thumb2 as T2
from thumb2 import layer, scratch, WW, HH
from thumb3 import arrow, compose, save, starbg
from diver import scuba
from realism.whale import sperm_whale

HX, HY, S_ = 700, 560, 3.4           # where the whale's nose sits, and its scale (body length 2,250 px)

def wounds(c):
    """Scavenger bites on the flank (torn, uneven) and two hagfish pushing into them (shift 1 of the film)."""
    for k, (bx, by, L, rot) in enumerate(((1330, 420, 95, .3), (1640, 640, 120, -.2), (1900, 380, 80, .5))):
        for f, col, al in ((1.0, "#D8C8BC", .6), (.78, "#9E1C22", .95), (.42, "#2A0A0D", .95)):
            pts = []
            for j in range(18):
                an = j * 6.2832 / 18; rj = 1 + .35 * (hash1(k * 31 + j, 7 + int(f * 10)) - .5)
                px, py = L * f * rj * math.cos(an), L * .55 * f * rj * math.sin(an)
                pts.append((bx + px * math.cos(rot) - py * math.sin(rot), by + px * math.sin(rot) + py * math.cos(rot)))
            poly(c, spline_pts(pts, 4, True)); fill(c, col, al)
    hagfish(c, 1400, 380, 1.15, 2.0, -2.7, 1, 0)
    hagfish(c, 1720, 600, 1.2, 3.0, 2.9, 1, 1)

def subj(c):
    sperm_whale(c, 0, 0, S_, 2.0, angle=8, flip=True, jaw=.35, amp=0, scars=True, wet=.4)

def build(out, words):
    T2.LX, T2.LY = 1100, 520
    def body(c):
        d = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 8, 8))
        p = sperm_whale(d, 0, 0, S_, 2.0, angle=8, flip=True, jaw=.35, amp=0)["head_front"]
        c.push_group(); c.save(); c.translate(HX - p[0], HY - p[1]); subj(c); c.restore()
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(.85, .88, .9, .38); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source(); c.paint()
        wounds(c)
    img = np.maximum(starbg(5, .0012), scratch(layer(body)))
    def fg(c):
        for k in range(7):                                   # sonar rings from the head toward the diver
            c.arc(HX + 10, HY + 120, 120 + k * 50, math.radians(150), math.radians(215)); stroke(c, "#FFFFFF", 2.2, .5 - k * .055)
        rr = np.random.default_rng(9); x0, y0 = 300, 822   # thin dotted torch spray
        for _ in range(380):
            d = rr.uniform(0, 1) ** .7 * 160; a_ = rr.normal(-.3, .08)
            ell(c, x0 + d * math.cos(a_), y0 + d * math.sin(a_), 1.2, 1.2); fill(c, "#FFFFFF", .75 * (1 - d / 180))
        scuba(c, 266, 838, .15, 1.3, expr="scared", beam=0.0, ang=-.3)
        W1, W2 = words
        c.select_font_face("Inter Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(128)
        w1 = c.text_extents(W1 + " ").x_advance
        for s_, x_, col in ((W1, 46, "#FFFFFF"), (W2, 46 + w1, "#FF1A1A")):
            c.move_to(x_, 172); c.text_path(s_); fill(c, col)
        arrow(c, [(560, 232), (470, 430), (365, 640), (305, 760)], (297, 778, 2.05), col="#FF1A1A", lw=9)
    save(compose(img, fg), out)

if __name__ == "__main__":
    build(sys.argv[1], tuple(sys.argv[2].split("|")))
