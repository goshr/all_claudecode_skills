"""Proof-of-quality: opening of the Mariana Trench film (0 - 14.5 s), rendered with the realism layer."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
SKILL = Path(open(HERE / "skill_path.txt").read().strip())
sys.path.insert(0, str(SKILL / "scripts")); sys.path.insert(0, str(HERE))
from techcm import *
from techcm import core as C
from realism import tex as X
from realism.props import trieste
from techcm import stick as st
st.CHARS["walsh"] = dict(head="#F3E3C8", top="#2F3E5C", legs="#1F2433", hair="short", haircol="#2A2018", eye="#1A1622")
st.CHARS["piccard"] = dict(head="#EBCFB2", top="#5E6B45", legs="#2B2D42", hair="short", haircol="#6A6258", eye="#1A1622")

film = Film(finish=dict(grain=0, vignette=0, bloom=.14), fade_in=.8, fade_out=.3)

# --- shot 1 (0 - 7.3): total darkness; the lamps glide in from the right, Trieste reveals as it sinks through frame
cam1 = Cam([(0, 960, 540, 1.0, 0), (7.3, 960, 560, 1.10, 0, "io")], hand=4)
@film.scene(0, 7.3, name="descent")
def s1(ctx, t, S):
    X.abyss_bg(ctx, t, depth=.75, seed=3, tint=("#0d4a68", "#04182a", "#01060c"))
    X.snow(ctx, t, 140, seed=1, layer_z=.45, a=.35, fall=-30)
    cam1.apply(ctx, t)
    y = kf(t, [(0, 180), (7.3, 470, "out")]); x = kf(t, [(0, 1180), (7.3, 1010, "io")])
    s = .78
    reveal = smooth(seg(t, .3, 3.0))
    info = trieste(ctx, x, y, s, t, lamps=reveal, crack=0, interior=.9 * reveal)
    ctx.identity_matrix()
    for i, (lx, ly) in enumerate(info["lamps"]):
        X.beam(ctx, lx, ly, 95 + 18 * (1 if i else -1), 16, 900, a=.55 * reveal, t=t, seed=i)
        glow(ctx, lx, ly, 70, "#fff2cf", .6 * reveal)
    lx, ly = info["lamps"][0]
    X.snow(ctx, t, 200, seed=2, layer_z=1.0, a=.5, fall=-40, light=(lx, ly, 0.2, 1, 22, 900))
    # dark overlay that the lamps "burn" through
    ctx.set_source_rgba(0, 0, 0, .55 * (1 - reveal)); ctx.paint()
    X.snow(ctx, t, 26, seed=5, layer_z=2.2, a=.35, fall=-60)

# --- shot 2 (7.3 - 14.5): close on the sphere. The "gunshot": white flash, shake, the crack draws across the window
cam2 = Cam([(0, 960, 540, 1.0, 0), (6.4, 980, 540, 1.08, 0, "io")], hand=5)
BANG = 0.9
cam2.shake(BANG, 26, .9)
@film.scene(7.3, 14.5, name="the crack", trans="dip", td=.35)
def s2(ctx, t, S):
    X.abyss_bg(ctx, t + 20, depth=.8, seed=8, tint=("#0d4a68", "#04182a", "#01060c"))
    X.snow(ctx, t, 120, seed=11, layer_z=.5, a=.3, fall=-25)
    cam2.apply(ctx, t)
    info = trieste(ctx, 1150, -330, 3.4, t + 7, lamps=1, crack=smooth(seg(t, BANG, BANG + .5)), interior=1 - .25 * pulse(t, BANG, .02, .5))
    ctx.identity_matrix()
    wx, wy = info["window"]
    glow(ctx, wx, wy, 220, "#ffb347", .35)
    lx, ly = info["lamps"][1]
    X.beam(ctx, lx, ly, 100, 18, 1100, a=.5, t=t, seed=4)
    X.snow(ctx, t, 180, seed=12, layer_z=1.1, a=.5, fall=-35, light=(lx, ly, .1, 1, 24, 1100))
    X.snow(ctx, t, 30, seed=13, layer_z=2.4, a=.3, fall=-70)
    flash(ctx, .85 * pulse(t, BANG, .01, .25))
    # caption, documentary lower-left
    u = seg(t, 1.8, 2.6)
    if u > 0:
        text(ctx, "CHALLENGER DEEP", 110, 900, 30, "#cfe6ee", "cond", bold=True, track=.25, a=smooth(u))
        text(ctx, "~10,900 m  ·  JAN 23, 1960", 110, 945, 26, "#8fb4c2", "mono", a=smooth(seg(t, 2.2, 3.0)))

# --- shot 3 (14.5 - 28): inside the sphere. Two men lean toward the tiny viewport; amber instrument light.
cam3 = Cam([(0, 1100, 600, 1.15, 0), (13.5, 1180, 590, 1.32, 0, "io")], hand=5)
@film.scene(14.5, 28.0, name="inside the sphere", trans="fade", td=.5)
def s3(ctx, t, S):
    cam3.apply(ctx, t, .3)
    # curved steel wall of the sphere, dark, with weld ring + rivets, lit by a small lamp
    ctx.set_source(rad(980, 420, 50, 1300, [(0, "#3a3226", 1), (.5, "#14120f", 1), (1, "#050505", 1)])); ctx.paint()
    X.fbm2(10, 10, 0)
    for k in range(3):
        ctx.new_path(); ctx.arc(1500, 1500, 1250 - k * 260, 3.3, 4.8)
        ctx.set_source_rgba(0, 0, 0, .55); ctx.set_line_width(10); ctx.stroke()
        ctx.new_path(); ctx.arc(1500, 1500, 1244 - k * 260, 3.3, 4.8)
        ctx.set_source_rgba(1, .8, .5, .08); ctx.set_line_width(3); ctx.stroke()
    # instrument panel left: gauges with live needles
    for i, (gx, gy) in enumerate([(250, 300), (420, 250), (300, 470)]):
        ell(ctx, gx, gy, 62, 62); ctx.set_source(rad(gx, gy, 5, 66, [(0, "#efe3c4", 1), (.85, "#b8a57a", 1), (1, "#1a1510", 1)])); ctx.fill()
        a = -2.3 + 3.2 * (.55 + .25 * i + .04 * noise1(t * 1.5, i)) + .3 * pulse(t, 0, .01, 1) ; ctx.new_path()
        for k in range(11):
            aa = -2.3 + k * .46; ctx.move_to(gx + 48 * math.cos(aa), gy + 48 * math.sin(aa)); ctx.line_to(gx + 56 * math.cos(aa), gy + 56 * math.sin(aa))
        ctx.set_source_rgba(.1, .08, .05, .9); ctx.set_line_width(2); ctx.stroke()
        ctx.move_to(gx, gy); ctx.line_to(gx + 46 * math.cos(a), gy + 46 * math.sin(a)); ctx.set_source_rgba(.7, .1, .05, 1); ctx.set_line_width(3); ctx.stroke()
        ell(ctx, gx, gy, 6, 6); ctx.set_source_rgba(.1, .1, .1, 1); ctx.fill()
    ctx.identity_matrix(); cam3.apply(ctx, t, .7)
    # the viewport: tiny conical window on the right, faint blue-black, lamp-lit snow beyond
    wx, wy = 1500, 430
    for r_, c_ in ((110, "#0c0c0c"), (88, "#2a2a28"), (60, "#101418")):
        ell(ctx, wx, wy, r_, r_); ctx.set_source(rad(wx - 20, wy - 20, 5, r_, [(0, mix_hex(c_, .3), 1), (1, c_, 1)])); ctx.fill()
    ell(ctx, wx, wy, 44, 44); ctx.set_source(rad(wx, wy, 0, 44, [(0, "#1d4f6a", 1), (1, "#02080d", 1)])); ctx.fill()
    for i in range(14):
        sx = wx + (hash1(i, 3) - .5) * 70; sy = wy - 40 + ((hash1(i, 4) * 80 + t * 9) % 80)
        if (sx - wx) ** 2 + (sy - wy) ** 2 < 40 ** 2: ell(ctx, sx, sy, 1.4, 1.4); ctx.set_source_rgba(.8, .95, 1, .7); ctx.fill()
    glow(ctx, wx, wy, 160, "#3a8fb7", .18)
    # the crack, already there from the bang
    ctx.move_to(wx - 44, wy - 5); ctx.line_to(wx - 12, wy + 4); ctx.line_to(wx + 4, wy - 9); ctx.line_to(wx + 22, wy + 6); ctx.line_to(wx + 44, wy - 1)
    ctx.set_source_rgba(1, 1, 1, .85); ctx.set_line_width(1.8); ctx.stroke()
    ctx.identity_matrix(); cam3.apply(ctx, t, 1.0)
    lean = smooth(seg(t, 1.0, 5.0))
    lk = (1, -.15 - .1 * lean)
    lean = smooth(seg(t, 1.0, 5.0))
    # steel bench seats bolted to the sphere wall
    for bx, by, bw in ((1060 + 30 * lean, 880 - 80 * 1.05, 230), (730 + 60 * lean, 980 - 80 * 1.35, 300)):
        ctx.rectangle(bx - bw / 2, by - 6, bw, 26); ctx.set_source(lin(0, by - 6, 0, by + 20, [(0, "#6b6355", 1), (1, "#1a1712", 1)])); ctx.fill()
        ctx.rectangle(bx - bw / 2 + 20, by + 20, 14, 140); ctx.rectangle(bx + bw / 2 - 34, by + 20, 14, 140); ctx.set_source_rgba(.08, .07, .06, 1); ctx.fill()
        ctx.move_to(bx - bw / 2, by - 6); ctx.line_to(bx + bw / 2, by - 6); ctx.set_source_rgba(1, .75, .4, .35); ctx.set_line_width(2); ctx.stroke()
    # both seated, facing the viewport (+x); Walsh near (bigger), Piccard behind; warm rim from the window side
    PI = st.person(ctx, 1080 + 30 * lean, 880, 1.05, t, "piccard", 1, "worried", dict(r=(70 + 20 * lean, -20)), look=lk, lean=.25 * lean,
              sit=True, rim="#FFB060", rim_side=1, blink_at=[3.1, 8.4])
    WA = st.person(ctx, 760 + 60 * lean, 980, 1.35, t, "walsh", 1, "worried", dict(r=(80 + 30 * lean, -10)), look=lk, lean=.35 * lean,
              sit=True, rim="#FFB060", rim_side=1, blink_at=[2.2, 6.9, 11.5])
    ctx.identity_matrix()
    ctx.set_source(rad(1500, 430, 150, 1500, [(0, "#000", 0), (.45, "#000", .25), (1, "#000", .7)])); ctx.paint()
    glow(ctx, 1500, 430, 400, "#ff9a3a", .12)
    X.snow(ctx, t, 50, seed=21, layer_z=.6, a=.12, fall=6, c="#ffd9a0")   # dust in the cabin air
    u = seg(t, 1.5, 2.4)
    if u > 0:
        px_, py_ = cam3.to_screen(t, *PI["top"]); wx_, wy_ = cam3.to_screen(t, *WA["top"])
        text(ctx, "JACQUES PICCARD", px_, py_ - 40, 30, "#f4dcb0", "cond", bold=True, track=.2, align="center", a=smooth(u) * (1 - seg(t, 9, 10)))
        text(ctx, "DON WALSH", wx_, wy_ - 40, 30, "#f4dcb0", "cond", bold=True, track=.2, align="center", a=smooth(seg(t, 2.3, 3.1)) * (1 - seg(t, 9, 10)))

def mix_hex(c, k):
    r = rgb(c); return "#%02x%02x%02x" % tuple(int(min(255, (v + (1 - v) * k) * 255)) for v in r)

@film.overlay
def post(ctx, T, fi):
    X.lens_post(ctx.get_target(), fi, ca=1.5, grain=.07, vignette=.6)

film.voice("voice.mp3")
film.bed("underwater", 0, 14.5, .9)
film.bed("room", 14.5, 28, .6)
film.cue(14.5 + 3.0, "sfx", file="impactmetal-heavy-002", gain=.15)
film.cue(0.2, "sonar", gain=.35)
film.cue(7.3 + BANG - .03, "gunshot", gain=1.0)
film.cue(7.3 + BANG, "impact", weight=1.4, gain=.8)
film.cue(7.3 + BANG + .05, "sfx", file="impactmetal-heavy-002", gain=.6)

if __name__ == "__main__":
    import os; os.environ.setdefault("TECHCM_DUR", "28")
    film._dur = 28.0
    film.run()
