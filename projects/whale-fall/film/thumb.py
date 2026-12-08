"""YouTube thumbnail in the film's own style: black water, the whale, a tiny diver, few words."""
import sys
from fx import *
from wlib import sonar

def draw(ctx, variant):
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.set_source(rad(1250, 380, 40, 1100, [(0, "#12324A", 1), (.55, "#061522", 1), (1, "#000000", 1)])); ctx.paint()
    sonar(ctx, 1560, 250, 1.3, 0, ang=200, spread=40, n=4, period=.7, rmax=520, a=.45)
    # whale on the dark floor, half eaten
    ctx.save(); ctx.translate(0, 0)
    ctx.set_source(rad(1060, 820, 50, 760, [(0, "#3A4652", 1), (1, "#000000", 0)])); ctx.paint()
    seafloor(ctx, 0, y=930, snow=False)
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(rad(1150, 420, 30, 950, [(0, "#1B4766", .9), (.6, "#0A2233", .5), (1, "#000000", 0)])); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    sleeper_shark(ctx, 1560, 560, .55, 2.0, flip=True, jaw=.5, a=.85)
    carcass(ctx, 1000, 790, .7, 2.0, 1.0, .8, .0)
    for k, (hx, hy, an) in enumerate([(820, 760, .4), (1180, 830, -.3), (1420, 745, .9), (600, 820, -.6)]):
        hagfish(ctx, hx, hy, .7, 2.0 + k, an, 1, k)
    ctx.restore()
    # tiny diver with torch on the whale
    scuba(ctx, 1500, 260, .30, 1.3, flip=True, expr="scared", beam=.9, ang=.35)
    # words
    W1, W2 = variant
    text(ctx, W1, 90, 230, 150, "#FFFFFF", "cond", bold=True, shadow=("#000000", 0, 8, .8))
    text(ctx, W2, 90, 395, 150, "#FF3B30", "cond", bold=True, shadow=("#000000", 0, 8, .8))
    # red arrow to the diver
    ctx.move_to(560, 450); ctx.curve_to(600, 560, 680, 640, 790, 680); stroke(ctx, "#FF3B30", 14)
    ctx.move_to(815, 690); ctx.line_to(750, 700); ctx.line_to(785, 640); ctx.close_path(); fill(ctx, "#FF3B30")

if __name__ == "__main__":
    out = sys.argv[1]; v = tuple(sys.argv[2].split("|"))
    S = 2
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920 * S, 1080 * S); ctx = cairo.Context(surf); ctx.scale(S, S)
    draw(ctx, v); surf.write_to_png(out)
