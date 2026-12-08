"""SAMPLE 0:00 - 1:52.6 of the Mariana Trench film. Every beat is locked to a spoken word via WordTiming.
Run: python3 sample.py stills 4,20 | all --out sample.mp4"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
SKILL = Path(open(HERE / "skill_path.txt").read().strip())
sys.path.insert(0, str(SKILL / "scripts")); sys.path.insert(0, str(HERE))
from techcm import *
from techcm import water as wt
from techcm import stick as st
from realism import tex as X
from realism.props import trieste
from realism.wordalign import WordTiming

WT = WordTiming.load(HERE / "timing.json")
w = lambda p, after=0: WT.word(p, after)            # film time a phrase starts
END = 112.9
film = Film(finish=dict(grain=.012, vignette=.22, bloom=.12), fade_in=.6, fade_out=.5)

# ---------------- cast: different heads, hair, clothes so nobody looks alike
st.CHARS["walsh"] = dict(head="#F3DEC2", top="#2D4A7A", legs="#1F2433", hair="short", haircol="#2A1E14", eye="#1A1622")
st.CHARS["piccard"] = dict(head="#E2BE98", top="#6B7A45", legs="#3A3428", hair="short", haircol="#8A8478", eye="#1A1622")
st.CHARS["engineer"] = dict(head="#C98E62", top="#E0A938", legs="#2B2D42", hair="short", haircol="#111111", eye="#1A1622")
RIM = "#FFC27A"

def glasses(ctx, P, s, face=1, look=(0, 0)):
    hx, hy = P["head"]
    for dx in (-13, 15):
        ex = hx + (12 + look[0] * 7 + dx) * s * face; ey = hy + (-6 + look[1] * 6) * s
        ctx.new_path(); ctx.arc(ex, ey, 11 * s, 0, TAU); stroke(ctx, "#1A1622", 3 * s)
    ctx.move_to(hx + (12 + look[0] * 7 - 2) * s * face, hy + (-6 + look[1] * 6) * s); ctx.line_to(hx + (12 + look[0] * 7 + 4) * s * face, hy + (-6 + look[1] * 6) * s); stroke(ctx, "#1A1622", 3 * s)

def label(ctx, s, x, y, u, size=34, c="#FFFFFF", sub=None, align="center", role="cond"):
    """Clean on-screen label with a soft dark plate so it always reads."""
    if u <= 0: return
    a = smooth(u); wdt = text_w(ctx, s, role, size, True, track=.12) + 36
    x0 = x - wdt / 2 if align == "center" else x - 18
    rrect(ctx, x0, y - size - 10, wdt, size + 24, 8); fill(ctx, "#05101A", .55 * a)
    text(ctx, s, x, y, size, c, role, bold=True, track=.12, align=align, a=a)
    if sub: text(ctx, sub, x, y + size * .95, size * .62, "#BFE3EE", "mono", align=align, a=a * smooth(seg(u, .4, 1)))

ABYSS = ("#1A6A8C", "#0A2E48", "#03101C")
def abyss(ctx, t, seed=3, depth=.55):
    X.abyss_bg(ctx, t, depth=depth, seed=seed, tint=ABYSS)
    X.snow(ctx, t, 120, seed=seed + 1, layer_z=.45, a=.45, fall=-28)

def sub_scene(ctx, t, cam, x, y, s, lamps=1, crack=0, interior=1, near_snow=True):
    abyss(ctx, t)
    cam.apply(ctx, t)
    info = trieste(ctx, x, y, s, t, lamps=lamps, crack=crack, interior=interior)
    ctx.identity_matrix()
    for i, (lx, ly) in enumerate(info["lamps"]):
        X.beam(ctx, lx, ly, 95 + 18 * (1 if i else -1), 16, 900 * s / .8, a=.55 * lamps, t=t, seed=i)
        glow(ctx, lx, ly, 60, "#fff2cf", .6 * lamps)
    lx, ly = info["lamps"][0]
    X.snow(ctx, t, 170, seed=2, layer_z=1.0, a=.55, fall=-40, light=(lx, ly, .2, 1, 22, 900))
    if near_snow: X.snow(ctx, t, 18, seed=5, layer_z=2.0, a=.25, fall=-60)
    return info

# ---------------- the cabin world (one set, fixed positions; shots are cameras on it)
WIN = (1500, 420)
def cabin(ctx, t, T, walsh=None, piccard=None, shake=0.0, cam=None):
    """Inside the Trieste sphere. walsh/piccard = dict(mood, look, lean, hands, x)."""
    if cam: cam.apply(ctx, t, .35)
    ctx.set_source(rad(1150, 430, 60, 1400, [(0, "#6E6352", 1), (.45, "#3A342B", 1), (1, "#16130F", 1)])); ctx.paint()
    for k in range(4):                                  # curved weld rings of the sphere
        ctx.new_path(); ctx.arc(1500, 1700, 1500 - k * 230, 3.35, 4.75); stroke(ctx, "#1C1813", 9, .7)
        ctx.new_path(); ctx.arc(1500, 1700, 1494 - k * 230, 3.35, 4.75); stroke(ctx, "#C9A777", 2.5, .25)
        for j in range(14):
            a = 3.4 + j * .1; r = 1500 - k * 230 - 14
            ell(ctx, 1500 + r * math.cos(a), 1700 + r * math.sin(a), 4, 4); fill(ctx, "#C9A777", .22)
    # gauge cluster (left)
    for i, (gx, gy) in enumerate([(230, 280), (400, 230), (290, 450)]):
        ell(ctx, gx, gy, 66, 66); fill(ctx, "#1A1510")
        ell(ctx, gx, gy, 58, 58); ctx.set_source(rad(gx - 10, gy - 12, 4, 62, [(0, "#FFF7E2", 1), (1, "#D8C59A", 1)])); ctx.fill()
        for k in range(11):
            aa = -2.3 + k * .46; ctx.move_to(gx + 44 * math.cos(aa), gy + 44 * math.sin(aa)); ctx.line_to(gx + 53 * math.cos(aa), gy + 53 * math.sin(aa))
        stroke(ctx, "#2A2018", 2.4)
        a = -2.3 + 3.2 * (.5 + .2 * i) + .06 * noise1(T * 2.2, i) + .25 * shake * math.sin(T * 40 + i)
        ctx.move_to(gx, gy); ctx.line_to(gx + 44 * math.cos(a), gy + 44 * math.sin(a)); stroke(ctx, "#C0392B", 3.5)
        ell(ctx, gx, gy, 6, 6); fill(ctx, "#222")
        text(ctx, ("DEPTH", "PRESS", "O2")[i], gx, gy + 30, 15, "#3A2E22", "mono", align="center")
    # ballast panel + abort switch (right of gauges)
    rrect(ctx, 380, 560, 220, 150, 10); fs(ctx, "#2A2620", "#0E0C0A", 4)
    text(ctx, "BALLAST", 490, 600, 20, "#E8D9B8", "cond", bold=True, align="center", track=.1)
    rrect(ctx, 460, 620, 60, 70, 8); fs(ctx, "#B03A2E", "#0E0C0A", 3)
    text(ctx, "ABORT", 490, 720, 15, "#E06A5A", "mono", align="center")
    if cam: ctx.identity_matrix(); cam.apply(ctx, t, .7)
    # viewport
    wx, wy = WIN
    for r_, c_ in ((118, "#0F0E0C"), (96, "#4A443A"), (74, "#1B1A18")):
        ell(ctx, wx, wy, r_, r_); fill(ctx, c_)
    ell(ctx, wx, wy, 56, 56); ctx.set_source(rad(wx, wy, 0, 56, [(0, "#2A7FA5", 1), (1, "#04131F", 1)])); ctx.fill()
    for i in range(18):
        sx = wx + (hash1(i, 3) - .5) * 96; sy = wy - 50 + ((hash1(i, 4) * 100 - T * 12) % 100)
        if (sx - wx) ** 2 + (sy - wy) ** 2 < 52 ** 2: ell(ctx, sx, sy, 1.6, 1.6); fill(ctx, "#E6FAFF", .8)
    if T >= w("jagged white fracture") + .8:
        ctx.move_to(wx - 55, wy - 6); ctx.line_to(wx - 16, wy + 5); ctx.line_to(wx + 3, wy - 11); ctx.line_to(wx + 26, wy + 7); ctx.line_to(wx + 55, wy - 2)
        stroke(ctx, "#FFFFFF", 2.2, .9)
    glow(ctx, wx, wy, 190, "#58B8E0", .22)
    if cam: ctx.identity_matrix(); cam.apply(ctx, t, 1.0)
    # seats
    for bx, by, bw in ((1080, 880 - 84, 240), (740, 980 - 108, 300)):
        rrect(ctx, bx - bw / 2, by - 6, bw, 26, 6); ctx.set_source(lin(0, by - 6, 0, by + 20, [(0, "#8A7E68", 1), (1, "#2A241B", 1)])); ctx.fill()
        ctx.rectangle(bx - bw / 2 + 22, by + 20, 14, 160); ctx.rectangle(bx + bw / 2 - 36, by + 20, 14, 160); fill(ctx, "#15120E")
    jx = shake * 10 * math.sin(T * 47); jy = shake * 6 * math.sin(T * 39 + 1)
    P = W_ = None
    if piccard is not None:
        p = piccard; s = 1.05
        P = st.person(ctx, p.get("x", 1080) + jx, 880 + jy, s, T, "piccard", 1, p["mood"], p.get("hands"), look=p.get("look", (1, -.1)),
                      lean=p.get("lean", 0), sit=True, rim=RIM, blink_at=p.get("blink"))
        glasses(ctx, P, s, 1, p.get("look", (1, -.1)))
    if walsh is not None:
        q = walsh; s = 1.35
        W_ = st.person(ctx, q.get("x", 760) - jx, 980 - jy, s, T, "walsh", q.get("face", 1), q["mood"], q.get("hands"), look=q.get("look", (1, -.1)),
                       lean=q.get("lean", 0), sit=True, rim=RIM, blink_at=q.get("blink"))
    if cam: ctx.identity_matrix()
    return P, W_

def shot(t0, t1, name, trans="cut", td=.35):
    def deco(fn):
        film.scene(t0, t1, name=name, trans=trans, td=td)(lambda ctx, t, S: fn(ctx, t, S.T))
        return fn
    return deco

# ===================================================================== ACT 1
T_BANG = w("gunshot")
T_BALL = w("barely wide enough")
T_NOGUN = w("Except nobody")
T_SHUD = w("The hull shuddered")
T_NAMES = w("When Swiss oceanographer")
T_FRAC = w("a jagged white fracture")
T_OUT = w("Outside that cracked pane")
T_IF = w("If that crack jumped")
T_SLAM = w("It would slam shut")
T_FALL = w("They'd been falling")
T_SUN = w("The sunlit surface")
T_PULL = w("One pull on the ballast")
T_GAUGE = w("Walsh looked at the gauges")
T_LISTEN = w("Piccard listened")
T_ABORT = w("Neither man touched")
T_KEPT = w("They kept sinking")
T_DATE = w("That happened on January")
T_ENG = w("And here's the part")
T_MARS = w("sixty-six years later")
T_ROVER = w("rovers rolling")
T_PROBE = w("and probes that have left")
T_YET = w("Yet less than seven miles")
T_TITLE = w("It's called the Mariana Trench")

# 1 - darkness, lamps arrive, depth readout
c1 = Cam([(0, 960, 540, 1.0, 0), (T_BANG, 960, 560, 1.06, 0, "io")], hand=3)
@shot(0, T_BANG, "abyss open")
def s1(ctx, t, T):
    rev = smooth(seg(T, .2, 2.6))
    sub_scene(ctx, T, c1, kf(T, [(0, 1250), (T_BANG, 1040, "out")]), kf(T, [(0, 260), (T_BANG, 430, "out")]), .62, lamps=rev, interior=rev)
    ctx.set_source_rgba(0, 0, 0, .6 * (1 - rev)); ctx.paint()
    u = seg(T, .3, 1.2)
    text(ctx, count(0, 30000, smooth(seg(T, .3, 2.2)), "{:,.0f}") + " FT", 120, 140, 54, "#E6F6FF", "mono", a=smooth(u))
    text(ctx, "BELOW THE PACIFIC", 122, 180, 22, "#9CC9DB", "cond", bold=True, track=.2, a=smooth(seg(T, .8, 1.6)))

# 2 - the bang on the word "gunshot"
c2 = Cam([(0, 960, 540, 1.0, 0), (T_BALL - T_BANG, 980, 540, 1.1, 0, "io")], hand=4); c2.shake(.12, 30, 1.0)
@shot(T_BANG, T_BALL, "the bang", "cut")
def s2(ctx, t, T):
    sub_scene(ctx, T, c2, 1150, -330, 3.4, crack=smooth(seg(T, T_BANG + .1, T_BANG + .6)), interior=1 - .3 * pulse(T, T_BANG + .1, .02, .5))
    flash(ctx, .9 * pulse(T, T_BANG + .1, .01, .3))

# 3 - blueprint: the tiny ball, two men knee to knee
@shot(T_BALL, T_NOGUN, "tiny ball", "dip", .3)
def s3(ctx, t, T):
    u = seg(T, T_BALL, T_BALL + 1.0)
    wt.hud_bg(ctx, T, "TRIESTE  -  CREW SPHERE", "CAST STEEL  /  1960", u)
    cx, cy, R = 960, 560, 300
    ctx.new_path(); ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + TAU * smooth(seg(T, T_BALL + .2, T_BALL + 1.4))); stroke(ctx, "#7FE3FF", 5)
    ctx.new_path(); ctx.arc(cx, cy, R - 30, -math.pi / 2, -math.pi / 2 + TAU * smooth(seg(T, T_BALL + .5, T_BALL + 1.6))); stroke(ctx, "#7FE3FF", 2, .6)
    k = smooth(seg(T, w("two men") - .2, w("two men") + .5))
    if k > 0:
        st.person(ctx, 820, 790, 1.0, T, "walsh", 1, "worried", look=(1, 0), sit=True, a=k, shadow=False)
        P = st.person(ctx, 1100, 790, 1.0, T, "piccard", -1, "worried", look=(1, 0), sit=True, a=k, shadow=False); glasses(ctx, P, 1.0, -1, (1, 0))
    wt.dim_bar(ctx, cx - R, cx + R, cy + R + 50, "2.16 m  (7 FT)", smooth(seg(T, T_BALL + 1.0, T_BALL + 2.0)))

# 4 - nobody was holding a gun: eyes dart around
c4 = Cam([(0, 960, 600, 1.12, 0), (T_SHUD - T_NOGUN, 940, 620, 1.22, 0, "io")], hand=3)
@shot(T_NOGUN, T_SHUD, "no gun", "cut")
def s4(ctx, t, T):
    dart = (math.sin((T - T_NOGUN) * 4.2), -.2)
    cabin(ctx, t, T, walsh=dict(mood="shock", look=dart), piccard=dict(mood="worried", look=(-dart[0], -.3)), cam=c4)

# 5 - the hull shudders; bodies rattle
c5 = Cam([(0, 960, 560, 1.05, 0), (T_NAMES - T_SHUD, 960, 560, 1.12, 0)], hand=3)
c5.shake(.15, 26, 1.6); c5.shake(w("rattle") - T_SHUD, 18, 1.2)
@shot(T_SHUD, T_NAMES, "shudder", "cut")
def s5(ctx, t, T):
    sh = max(pulse(T, T_SHUD + .1, .03, 1.6), pulse(T, w("rattle"), .03, 1.2))
    cabin(ctx, t, T, walsh=dict(mood="shock" if T < w("rattle") + .8 else "worried", look=(0, -.2)),
          piccard=dict(mood="angry", look=(1, .1)), shake=sh, cam=c5)
    # frost creeping on the cold wall on "freezing"
    f = smooth(seg(T, w("freezing"), w("freezing") + 1.5))
    if f > 0:
        ctx.set_source(rad(1900, 80, 30, 700, [(0, "#DFF3FF", .35 * f), (1, "#DFF3FF", 0)])); ctx.paint()
        text(ctx, "~7 °C", 1720, 140, 30, "#DFF3FF", "mono", a=f)

# 6 - names; both lean toward the viewport
c6 = Cam([(0, 960, 560, 1.0, 0), (T_FRAC - T_NAMES, 1180, 520, 1.25, 0, "io")], hand=3)
@shot(T_NAMES, T_FRAC, "names", "cut")
def s6(ctx, t, T):
    lean = smooth(seg(T, w("leaned") , w("leaned") + 1.6))
    P, Wa = cabin(ctx, t, T, walsh=dict(mood="worried", look=(1, -.3), lean=26 * lean, x=760 + 70 * lean),
                  piccard=dict(mood="think", look=(1, -.35), lean=18 * lean, x=1080 + 40 * lean), cam=c6)
    if P:
        px, py = c6.to_screen(t, *P["top"]); qx, qy = c6.to_screen(t, *Wa["top"])
        label(ctx, "JACQUES PICCARD", px, py - 30, seg(T, w("Jacques Piccard"), w("Jacques Piccard") + .5), 30, sub="SWISS OCEANOGRAPHER")
        label(ctx, "DON WALSH", qx, qy - 30, seg(T, w("Don Walsh"), w("Don Walsh") + .5), 30, sub="US NAVY LIEUTENANT")

# 7 - extreme close-up of the viewport: the fracture draws on the spoken word
@shot(T_FRAC, T_OUT, "fracture", "cut")
def s7(ctx, t, T):
    ctx.set_source(rad(960, 540, 300, 1100, [(0, "#2C2820", 1), (1, "#0C0B09", 1)])); ctx.paint()
    z = kf(T, [(T_FRAC, 1.0), (T_OUT, 1.12, "io")]); ctx.translate(960, 540); ctx.scale(z, z); ctx.translate(-960, -540)
    for r_, c_ in ((470, "#14120F"), (430, "#5A5246"), (390, "#26231E")):
        ell(ctx, 960, 540, r_, r_); fill(ctx, c_)
    ctx.save(); ell(ctx, 960, 540, 360, 360); ctx.clip()
    X.abyss_bg(ctx, T, depth=.4, seed=9, tint=ABYSS)
    X.beam(ctx, 1500, -100, 120, 20, 1400, a=.5, t=T, seed=8)
    X.snow(ctx, T, 160, seed=31, layer_z=1.1, a=.6, fall=-30, light=(1500, -100, -.5, 1, 26, 1400))
    # faint reflection of the two faces in the glass
    st.person(ctx, 820, 1150, 1.6, T, "walsh", -1, "shock", look=(-1, 0), a=.10, shadow=False)
    st.person(ctx, 1150, 1120, 1.4, T, "piccard", -1, "worried", look=(-1, 0), a=.08, shadow=False)
    # the crack
    u = smooth(seg(T, w("fracture") - .1, w("fracture") + .5))
    pts = [(560, 520), (700, 556), (790, 500), (905, 575), (1010, 488), (1120, 560), (1240, 515), (1360, 540)]
    p = part(pts, u)
    if len(p) > 1:
        ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#FFFFFF", 4, .95)
        ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#BFEFFF", 10, .18)
        for (a, b), (c, d) in (((790, 500), (760, 430)), ((905, 575), (930, 650)), ((1120, 560), (1170, 620))):
            if u > .6: ctx.move_to(a, b); ctx.line_to(lerp(a, c, seg(u, .6, 1)), lerp(b, d, seg(u, .6, 1))); stroke(ctx, "#FFFFFF", 2.2, .8)
    gl = seg(T, w("fracture") + .6, w("fracture") + 1.8)                 # glint sweep
    if 0 < gl < 1: ctx.move_to(560 + 800 * gl - 60, 300); ctx.line_to(560 + 800 * gl + 60, 780); stroke(ctx, "#FFFFFF", 30, .12 * math.sin(gl * math.pi))
    ctx.restore(); ctx.identity_matrix()
    label(ctx, "OUTER PLEXIGLAS WINDOW", 960, 1010, seg(T, w("Plexiglas") - .3, w("Plexiglas") + .3), 30)

# 8 - outside: the sea pushing in, 8 tons per square inch
@shot(T_OUT, T_IF, "8 tons", "whip", .4)
def s8(ctx, t, T):
    abyss(ctx, T, seed=12, depth=.5)
    # sphere wall section with the cracked window, seen from outside
    ell(ctx, 960, 560, 330, 330); ctx.set_source(rad(860, 450, 20, 360, [(0, "#B9C4C9", 1), (.6, "#5B666D", 1), (1, "#1A2228", 1)])); ctx.fill()
    ell(ctx, 960, 560, 120, 120); fill(ctx, "#2A3238"); ell(ctx, 960, 560, 92, 92); ctx.set_source(rad(950, 550, 0, 92, [(0, "#FFD38A", 1), (1, "#9A5A1C", 1)])); ctx.fill()
    ctx.move_to(870, 550); ctx.line_to(925, 566); ctx.line_to(960, 540); ctx.line_to(1000, 572); ctx.line_to(1050, 556); stroke(ctx, "#FFFFFF", 2.5)
    k = smooth(seg(T, T_OUT + .4, T_OUT + 2))
    for i in range(16):                                  # pressure arrows from every direction, breathing inward
        a = i / 16 * TAU; pul = .5 + .5 * math.sin(T * 3 - i * .4)
        r0 = 720 - 60 * pul; r1 = 360
        arrow(ctx, [(960 + r0 * math.cos(a), 560 + r0 * math.sin(a)), (960 + r1 * math.cos(a), 560 + r1 * math.sin(a))], "#7FE3FF", 9, k, seed=i)
    u = seg(T, w("eight tons") - .2, w("eight tons") + 1.2)
    if u > 0:
        rrect(ctx, 1380, 170, 420, 190, 14); fill(ctx, "#05101A", .7 * smooth(u))
        text(ctx, count(0, 8, smooth(u), "{:.0f}") + " TONS", 1590, 270, 78, wt.AMBER, "display", align="center", a=smooth(u))
        text(ctx, "ON EVERY SQUARE INCH", 1590, 325, 26, "#E6F6FF", "cond", bold=True, align="center", track=.12, a=smooth(seg(T, w("square inch") - .4, w("square inch"))))

# 9 - blueprint: outer pane cracked, crack creeping to the inner pane
@shot(T_IF, T_SLAM, "what-if", "cut")
def s9(ctx, t, T):
    wt.hud_bg(ctx, T, "VIEWPORT  -  CROSS SECTION", "TWO PLEXIGLAS PANES", seg(T, T_IF, T_IF + .8))
    for i, (x0, c) in enumerate(((620, "#7FE3FF"), (1180, "#7FE3FF"))):
        poly(ctx, [(x0, 300), (x0 + 120, 330), (x0 + 120, 790), (x0, 820)]); fs(ctx, "#0E3A52", c, 4)
        text(ctx, ("OUTER PANE", "INNER PANE")[i], x0 + 60, 870, 28, c, "cond", bold=True, align="center", track=.1)
    text(ctx, "SEA", 360, 560, 40, "#7FE3FF", "cond", bold=True, align="center"); text(ctx, "CABIN", 1560, 560, 40, "#FFC27A", "cond", bold=True, align="center")
    ctx.move_to(640, 420); ctx.line_to(690, 470); ctx.line_to(660, 540); ctx.line_to(720, 610); stroke(ctx, "#FFFFFF", 4)
    u = smooth(seg(T, w("inner glass") - .6, w("inner glass") + .8))
    if u > 0: dashes(ctx, [(740, 560), (960, 520), (1180, 560)], "#FF5A4A", 5, u)
    if u >= 1: ctx.move_to(1200, 430); ctx.line_to(1250, 500); ctx.line_to(1220, 580); stroke(ctx, "#FF5A4A", 4, .5 + .5 * math.sin(T * 9))
    label(ctx, "WOULDN'T LEAK IN...", 960, 210, seg(T, w("leak in") - .4, w("leak in") + .2), 34, "#FF8A7A")

# 10 - collapse in a millisecond; nerve signal loses the race
@shot(T_SLAM, T_FALL, "millisecond", "cut")
def s10(ctx, t, T):
    wt.hud_bg(ctx, T, "IF THE WINDOW FAILED", None, 1)
    ts = w("slam shut")
    ctx.new_path(); ctx.arc(560, 470, 230, 0, TAU); stroke(ctx, "#7FE3FF", 4)
    k = smooth(seg(T, ts, ts + .25))
    for i in range(10):
        a = i / 10 * TAU; r0 = 420 - 190 * k
        arrow(ctx, [(560 + r0 * math.cos(a), 470 + r0 * math.sin(a)), (560 + (r0 - 120) * math.cos(a), 470 + (r0 - 120) * math.sin(a))], "#FF5A4A", 10, 1, seed=i)
    flash(ctx, .5 * pulse(T, ts + .2, .01, .3), "#FF5A4A")
    if T >= w("millisecond") - .2:
        a = smooth(seg(T, w("millisecond") - .2, w("millisecond") + .3))
        text(ctx, "0.001 s", 560, 790, 80, "#FF5A4A", "display", align="center", a=a)
    # race: water vs nerve
    u = seg(T, w("nerve") - .3, w("brains") + .4)
    if u > 0:
        a = smooth(seg(u, 0, .15))
        text(ctx, "WATER", 1040, 360, 30, "#FF5A4A", "cond", bold=True, a=a); rrect(ctx, 1040, 380, 700, 30, 6); fill(ctx, "#FF5A4A", a)
        text(ctx, "NERVE SIGNAL TO BRAIN", 1040, 520, 30, "#7FE3FF", "cond", bold=True, a=a)
        rrect(ctx, 1040, 540, 700, 30, 6); stroke(ctx, "#7FE3FF", 2, a); rrect(ctx, 1040, 540, max(4, 700 * .08 * smooth(u)), 30, 6); fill(ctx, "#7FE3FF", a)
        text(ctx, "~0.1 s", 1040, 610, 24, "#BFE3EE", "mono", a=a)
        if u > .6: wt.stamp(ctx, 1390, 760, "TOO SLOW", T, w("brains") - .1, size=80)

# 11-12 - the long fall: a tall water column; camera rides down then up to the sun
COL_TOP, COL_H = 0, 6400                                 # world: 0 = surface, 6400 = abyss
def column(ctx, T, cam_y, sub_y):
    """Vertical cross-section world drawn for a camera centred at cam_y (world px)."""
    top = H / 2 - cam_y
    ctx.set_source(lin(0, top - 600, 0, top + COL_H, [(0, "#BFE6F5", 1), (.06, "#4FB3D9", 1), (.10, "#1C6F9C", 1), (.3, "#0B3550", 1), (.6, "#04182A", 1), (1, "#01060C", 1)])); ctx.paint()
    if top > -400:                                       # sky + sun + waves at the surface
        ctx.rectangle(0, top - 2000, W, 2000); ctx.set_source(lin(0, top - 600, 0, top, [(0, "#7EC4E0", 1), (1, "#E8F6FA", 1)])); ctx.fill()
        glow(ctx, 1450, top - 330, 160, "#FFF6D8", .9); ell(ctx, 1450, top - 330, 60, 60); fill(ctx, "#FFF8E0")
        ctx.move_to(0, top)
        for x in range(0, W + 40, 40): ctx.line_to(x, top + 8 * math.sin(x * .012 + T * 2))
        ctx.line_to(W, top + 60); ctx.line_to(0, top + 60); ctx.close_path(); fill(ctx, "#3FA2CF", .9)
        for i in range(6):
            X.beam(ctx, 300 + i * 260, top, 90 + (i - 3) * 4, 5, 1400, c="#E8FBFF", a=.35, t=T, seed=i)
    X.snow(ctx, T, 90, seed=41, layer_z=.8, a=.4, fall=-10, cam=(0, cam_y * .2))
    sy = sub_y - cam_y + H / 2
    if -200 < sy < H + 200:
        trieste(ctx, 960, sy, .22, T, lamps=1 if sub_y > 1500 else .3)
        glow(ctx, 960, sy + 40, 90, "#FFF2CF", .35)
    return top

c11 = Cam([(0, 960, 540, 1.0, 0)], hand=2)
@shot(T_FALL, T_SUN, "4 hours", "fade", .5)
def s11(ctx, t, T):
    u = seg(T, T_FALL, T_SUN); cy = lerp(3800, 5200, smooth(u)); sy = cy + 40
    column(ctx, T, cy, sy)
    # clock spinning
    cx, ccy, r = 1580, 300, 110
    ell(ctx, cx, ccy, r, r); fs(ctx, "#05101A", "#E6F6FF", 4)
    for k in range(12): a = k / 12 * TAU; ctx.move_to(cx + (r - 14) * math.cos(a), ccy + (r - 14) * math.sin(a)); ctx.line_to(cx + (r - 4) * math.cos(a), ccy + (r - 4) * math.sin(a))
    stroke(ctx, "#E6F6FF", 3)
    hh = -math.pi / 2 + (T - T_FALL) * 1.2; mm = -math.pi / 2 + (T - T_FALL) * 12
    ctx.move_to(cx, ccy); ctx.line_to(cx + 55 * math.cos(hh), ccy + 55 * math.sin(hh)); stroke(ctx, "#E6F6FF", 7)
    ctx.move_to(cx, ccy); ctx.line_to(cx + 85 * math.cos(mm), ccy + 85 * math.sin(mm)); stroke(ctx, wt.AMBER, 4)
    label(ctx, "4+ HOURS IN THE DARK", cx, ccy + 180, seg(T, w("four hours") - .3, w("four hours") + .3), 32)

@shot(T_SUN, T_PULL, "6 miles", "cut")
def s12(ctx, t, T):
    up = smooth(seg(T, T_SUN, w("six miles") + .6)); down = smooth(seg(T, w("six miles") + 1.4, T_PULL))
    cy = lerp(lerp(5200, 300, up), 5200, down)
    top = column(ctx, T, cy, 5240)
    k = smooth(seg(T, w("six miles") - .2, w("six miles") + .8))
    if k > 0:
        x = 360; y0 = top; y1 = 5240 - cy + H / 2
        ctx.move_to(x, max(-50, y0)); ctx.line_to(x, min(H + 50, y1)); stroke(ctx, wt.AMBER, 6, k)
        label(ctx, "~6 MILES OF WATER ABOVE", 600, 560, k, 36, wt.AMBER)

# 13 - the ballast lever and the 'what if' insert
c13 = Cam([(0, 640, 640, 1.6, 0), (T_GAUGE - T_PULL, 620, 650, 1.75, 0, "io")], hand=3)
@shot(T_PULL, T_GAUGE, "ballast", "cut")
def s13(ctx, t, T):
    hov = 6 * math.sin(T * 2.4)
    cabin(ctx, t, T, walsh=dict(mood="worried", face=-1, look=(1, .3), hands=dict(r=(112 + hov, 40))), piccard=None, cam=c13)
    gx, gy = c13.to_screen(t, 490, 640)
    label(ctx, "BALLAST RELEASE", gx, gy - 140, seg(T, w("ballast release") - .3, w("ballast release") + .3), 32, wt.AMBER)
    # inset: iron shot streams out, the sub rises to air and light
    u = seg(T, w("iron shot") - .4, w("iron shot") + .2)
    if u > 0:
        ix, iy, ir = 1500, 360, 260; a = smooth(u)
        ctx.save(); ell(ctx, ix, iy, ir, ir); ctx.clip()
        sunk = smooth(seg(T, w("rising back") - .2, w("safety") + .4))
        ctx.set_source(lin(0, iy - ir, 0, iy + ir, [(0, mix("#BFE6F5", "#0B3550", 1 - sunk), 1), (1, "#03101C", 1)])); ctx.paint()
        sy = iy + 60 - 200 * sunk
        trieste(ctx, ix, sy, .26, T)
        for i in range(26):
            ph = (T * 1.5 + hash1(i, 7)) % 1
            ell(ctx, ix - 60 + 70 * (i % 2) + 10 * hash1(i, 2), sy + 60 + ph * 220, 4, 4); fill(ctx, "#9AA4AA", a * (1 - ph))
        if sunk > 0: glow(ctx, ix, iy - ir, 260, "#FFE9B0", .5 * sunk)
        ctx.restore()
        ell(ctx, ix, iy, ir, ir); stroke(ctx, "#FFFFFF", 5, a)
        text(ctx, "WHAT IF?", ix, iy + ir + 46, 30, "#FFFFFF", "cond", bold=True, align="center", track=.15, a=a)
        label(ctx, "AIR  ·  WARMTH  ·  SAFETY", ix, iy - ir - 24, seg(T, w("rising back"), w("safety") + .2), 26, "#FFE9B0")

# 14 - Walsh reads the gauges
c14 = Cam([(0, 520, 520, 1.45, 0), (T_LISTEN - T_GAUGE, 540, 530, 1.6, 0, "io")], hand=3)
@shot(T_GAUGE, T_LISTEN, "gauges", "cut")
def s14(ctx, t, T):
    look = (kf(T, [(T_GAUGE, -1), (T_GAUGE + 1, -.6), (T_LISTEN, -1)]), -1)
    cabin(ctx, t, T, walsh=dict(mood="think", face=-1, look=(1, -.8 + .3 * math.sin(T * 1.3)), x=700), piccard=None, cam=c14)

# 15 - Piccard listens to the steel groan
c15 = Cam([(0, 1150, 640, 1.55, 0), (T_ABORT - T_LISTEN, 1170, 630, 1.7, 0, "io")], hand=3)
@shot(T_LISTEN, T_ABORT, "listening", "cut")
def s15(ctx, t, T):
    cabin(ctx, t, T, walsh=None, piccard=dict(mood="worried", look=(-.3, -1), hands=dict(r="chin")), cam=c15)
    g = seg(T, w("groaning") - .2, w("groaning") + 1.6)
    if 0 < g < 1:
        for k in range(3):
            r = 120 + (g * 900 + k * 160) % 520
            ctx.new_path(); ctx.arc(1500, 120, r, 2.0, 3.0); stroke(ctx, "#FFE2B0", 4, .5 * (1 - g))

# 16 - the abort switch; a look; a tiny nod
c16 = Cam([(0, 760, 650, 1.25, 0), (T_KEPT - T_ABORT, 780, 650, 1.32, 0, "io")], hand=3)
@shot(T_ABORT, T_KEPT, "abort", "cut")
def s16(ctx, t, T):
    turn = smooth(seg(T, w("abort") + .2, w("abort") + .7))
    cabin(ctx, t, T, walsh=dict(mood="angry" if turn > .5 else "worried", face=-1 if turn < .5 else 1, look=(1, lerp(.5, -.2, turn))),
          piccard=dict(mood="smirk" if turn > .5 else "worried", look=(lerp(-1, -1, turn), lerp(.4, -.1, turn))), cam=c16)
    sx, sy = c16.to_screen(t, 490, 655)
    glow(ctx, sx, sy, 90, "#FF4A3A", .35 + .25 * math.sin(T * 6))

# 17 - they kept sinking
c17 = Cam([(0, 960, 540, 1.0, 0)], hand=2)
@shot(T_KEPT, T_DATE, "keep sinking", "cut")
def s17(ctx, t, T):
    sub_scene(ctx, T, c17, 960, kf(T, [(T_KEPT, 380), (T_DATE, 1100, "in")]), .6)

# ===================================================================== ACT 2 (start)
# 18 - journal date card
@shot(T_DATE, T_ENG, "date", "dip", .4)
def s18(ctx, t, T):
    u = seg(T, T_DATE, T_DATE + 1.2)
    wt.journal(ctx, T, ["The Trieste", "touches the deepest", "point on Earth"], u, date="JAN 23, 1960", title="CHALLENGER DEEP",
               underline=(1, "deepest"), ink_u=seg(T, w("nineteen sixty") - .2, w("nineteen sixty") + .6))

# 19 - the part that bothers engineers today
c19 = Cam([(0, 960, 600, 1.05, 0), (T_MARS - T_ENG, 1000, 600, 1.15, 0, "io")], hand=3)
@shot(T_ENG, T_MARS, "engineers", "cut")
def s19(ctx, t, T):
    c19.apply(ctx, t); st.office(ctx, T, True)
    st.table(ctx, 960, 900, 520, 170)
    # monitor with a trench depth chart
    rrect(ctx, 990, 600, 300, 190, 10); fs(ctx, "#0A1E2E", "#1A1622", 6)
    pts = [(1010, 630), (1060, 640), (1110, 700), (1140, 770), (1170, 700), (1220, 645), (1270, 635)]
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; stroke(ctx, "#7FE3FF", 4)
    text(ctx, "?", 1140, 680, 40, "#FF8A7A", "display", align="center", a=.5 + .5 * math.sin(T * 3))
    scratch = 1 if w("engineers") - .2 < T < w("engineers") + 1.6 else 0
    hand_ = dict(r="head") if scratch else dict(r="table")
    st.person(ctx, 720, 900, 1.15, T, "engineer", 1, "worried" if scratch else "think", hand_, look=(1, .2), sit=True, rim="#9FE3FF")
    ctx.identity_matrix()
    label(ctx, "OCEAN ENGINEERS, TODAY", 960, 120, seg(T, w("engineers"), w("engineers") + .5), 30)

# 20 - Mars maps
def stars(ctx, T, n=220, seed=7, drift=0.0):
    ctx.set_source(rad(960, 540, 100, 1300, [(0, "#0B1330", 1), (1, "#02030A", 1)])); ctx.paint()
    for i in range(n):
        x = (hash1(i, seed) * W - drift * (0.3 + hash1(i, seed + 2))) % W; y = hash1(i, seed + 1) * H
        r = .6 + 1.6 * hash1(i, seed + 3) ** 3; ell(ctx, x, y, r, r); fill(ctx, "#FFFFFF", .35 + .6 * hash1(i, seed + 4) * (.7 + .3 * math.sin(T * 2 + i)))

@shot(T_MARS, T_ROVER, "mars", "whip", .4)
def s20(ctx, t, T):
    stars(ctx, T, drift=(T - T_MARS) * 8)
    cx, cy, R = 960, 560, 330
    glow(ctx, cx, cy, R * 1.4, "#FF8A5A", .25)
    ell(ctx, cx, cy, R, R); ctx.set_source(rad(cx - 120, cy - 120, 20, R * 1.1, [(0, "#E9885A", 1), (.6, "#B4502E", 1), (1, "#4A1A0E", 1)])); ctx.fill()
    ctx.save(); ell(ctx, cx, cy, R, R); ctx.clip()
    rot = (T - T_MARS) * 22
    for i in range(14):                                   # surface features drifting with rotation
        fx = cx - R + ((hash1(i, 3) * 2 * R + rot) % (2 * R)); fy = cy - R * .8 + hash1(i, 4) * R * 1.6
        ell(ctx, fx, fy, 20 + 50 * hash1(i, 5), 10 + 20 * hash1(i, 6)); fill(ctx, "#7A2E18", .35)
    ell(ctx, cx, cy - R + 20, 120, 40); fill(ctx, "#FFF2E8", .7)
    g = smooth(seg(T, w("high-definition") - .2, w("maps of Mars") + .6))
    for k in range(-6, 7):                                # HD map grid painting over the globe
        x = cx + k * 50; ctx.move_to(x, cy - R); ctx.line_to(x, cy - R + 2 * R * g); stroke(ctx, "#7FE3FF", 1.5, .6)
        y = cy + k * 50; ctx.move_to(cx - R, y); ctx.line_to(cx - R + 2 * R * g, y); stroke(ctx, "#7FE3FF", 1.5, .6)
    ctx.restore()
    ctx.set_source(rad(cx + 140, cy + 120, R * .4, R * 1.05, [(0, "#000", 0), (1, "#000", .65)])); ell(ctx, cx, cy, R, R); ctx.fill()
    label(ctx, "HIGH-DEFINITION MAPS OF MARS", 960, 990, seg(T, w("maps of Mars") - .2, w("maps of Mars") + .4), 34)

# 21 - a rover rolls across red dust
@shot(T_ROVER, T_PROBE, "rover", "cut")
def s21(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, 640, [(0, "#C98A5E", 1), (1, "#E8B48A", 1)])); ctx.paint()
    off = (T - T_ROVER) * 40
    for k, (y, c, amp) in enumerate(((560, "#B0623A", 60), (620, "#9A4F2C", 40))):
        ctx.move_to(0, H)
        for x in range(0, W + 40, 40): ctx.line_to(x, y - amp * (.5 + .5 * math.sin((x + off * (k + 1) * .3) * .004 + k)))
        ctx.line_to(W, H); ctx.close_path(); fill(ctx, c)
    ctx.rectangle(0, 700, W, H - 700); ctx.set_source(lin(0, 700, 0, H, [(0, "#B5653C", 1), (1, "#7A3A1E", 1)])); ctx.fill()
    for i in range(40):
        x = (hash1(i, 9) * W * 1.5 - off * 3) % (W + 200) - 100; y = 720 + hash1(i, 8) * 340
        ell(ctx, x, y, 6 + 18 * hash1(i, 7), 4 + 6 * hash1(i, 7)); fill(ctx, "#5A2A14", .55)
    rx = kf(T, [(T_ROVER, 300), (T_PROBE, 1300, "io")]); ry = 840
    ctx.move_to(0, ry + 32); ctx.line_to(rx - 120, ry + 32); stroke(ctx, "#6A2E16", 6, .6)        # tracks
    ctx.move_to(0, ry + 42); ctx.line_to(rx - 120, ry + 42); stroke(ctx, "#6A2E16", 6, .6)
    for i in range(8):                                    # dust kicked up behind
        ph = (T * 1.3 + i / 8) % 1; ell(ctx, rx - 150 - 120 * ph, ry + 20 - 50 * ph, 12 + 30 * ph, 10 + 24 * ph); fill(ctx, "#E2A27A", .35 * (1 - ph))
    # rover
    rrect(ctx, rx - 120, ry - 70, 240, 60, 10); fs(ctx, "#E8E2D6", "#2A2420", 4)
    ctx.move_to(rx + 60, ry - 70); ctx.line_to(rx + 60, ry - 150); stroke(ctx, "#2A2420", 6)
    rrect(ctx, rx + 34, ry - 180, 56, 34, 6); fs(ctx, "#E8E2D6", "#2A2420", 4); ell(ctx, rx + 70, ry - 163, 8, 8); fill(ctx, "#1A1622")
    rrect(ctx, rx - 150, ry - 90, 120, 14, 4); fs(ctx, "#2B3A6A", "#2A2420", 3)
    for k in range(3):
        wx = rx - 90 + k * 90; ell(ctx, wx, ry + 14, 26, 26); fs(ctx, "#3A3430", "#1A1412", 4)
        a = (T * 4) % TAU; ctx.move_to(wx, ry + 14); ctx.line_to(wx + 20 * math.cos(a), ry + 14 + 20 * math.sin(a)); stroke(ctx, "#8A8278", 3)
    label(ctx, "ROVERS ON RED DUST", 960, 130, seg(T, w("red dust") - .4, w("red dust") + .2), 34)

# 22 - probes leaving the solar system
@shot(T_PROBE, T_YET, "probe", "cut")
def s22(ctx, t, T):
    stars(ctx, T, seed=11, drift=(T - T_PROBE) * 30)
    glow(ctx, 160, 540, 260, "#FFE6A0", .35); ell(ctx, 160, 540, 14, 14); fill(ctx, "#FFF6D8")
    u = seg(T, w("solar system") - .3, w("solar system") + .8)
    ctx.new_path(); ctx.arc(-900, 540, 1900, -.5, .5); stroke(ctx, "#7FE3FF", 3, .25 + .5 * smooth(u)); dashes(ctx, [(1000, 100), (1000, 980)], "#7FE3FF", 0, 0)
    text(ctx, "EDGE OF THE SOLAR WIND", 1030, 160, 24, "#7FE3FF", "mono", a=smooth(u))
    px = kf(T, [(T_PROBE, 520), (T_YET, 1480, "io")]); py = 520 + 20 * math.sin(T * .5)
    ctx.save(); ctx.translate(px, py); ctx.rotate(-.2)
    ell(ctx, 0, 0, 70, 70); fs(ctx, "#E8E2D6", "#2A2420", 4); ell(ctx, 0, 0, 14, 14); fill(ctx, "#8A8278")
    rrect(ctx, -30, 50, 60, 40, 6); fs(ctx, "#C9A777", "#2A2420", 3)
    ctx.move_to(0, 90); ctx.line_to(-110, 130); ctx.move_to(0, 90); ctx.line_to(110, 120); stroke(ctx, "#C9C2B6", 4)
    ctx.restore()
    glow(ctx, px, py, 80, "#FFFFFF", .15)
    label(ctx, "PROBES BEYOND THE PLANETS", 960, 1000, seg(T, T_PROBE + .2, T_PROBE + .8), 30)

# 23 - and yet: our own ocean, 7 miles down
@shot(T_YET, T_TITLE, "our ocean", "cut")
def s23(ctx, t, T):
    u = smooth(seg(T, T_YET, w("waves") + .6)); d = smooth(seg(T, w("waves") + .6, w("trench") + .6))
    cy = lerp(-200, 300, u) + 5600 * d
    top = column(ctx, T, cy, -9999)
    if d > .6:                                            # trench walls rise out of the black
        k = smooth(seg(d, .6, 1)); base = H + 40
        ctx.move_to(0, base); ctx.line_to(0, 560); ctx.line_to(560, 640); ctx.line_to(820, 1000); ctx.line_to(1100, 1000); ctx.line_to(1360, 640); ctx.line_to(W, 560); ctx.line_to(W, base); ctx.close_path()
        ctx.set_source(lin(0, 560, 0, H, [(0, "#0E2638", k), (1, "#02080E", k)])); ctx.fill()
        ctx.move_to(0, 560); ctx.line_to(560, 640); ctx.line_to(820, 1000); ctx.line_to(1100, 1000); ctx.line_to(1360, 640); ctx.line_to(W, 560); stroke(ctx, "#3F8FB5", 3, .6 * k)
    label(ctx, "< 7 MILES DOWN", 1500, 300, seg(T, w("seven miles") - .2, w("seven miles") + .4), 36, wt.AMBER)
    e = seg(T, w("properly explore") - .2, w("properly explore") + 1.0)
    if e > 0:                                            # a tiny light probing the dark, then giving out
        glow(ctx, 960, 820, 120, "#FFF2CF", .6 * (1 - smooth(seg(e, .5, 1))))

# 24 - title
@shot(T_TITLE, END, "title", "fade", .4)
def s24(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#0A2E48", 1), (1, "#01060C", 1)])); ctx.paint()
    X.snow(ctx, T, 120, seed=51, layer_z=.8, a=.45, fall=-20)
    ctx.move_to(0, H); ctx.line_to(0, 560); ctx.line_to(560, 640); ctx.line_to(820, 1000); ctx.line_to(1100, 1000); ctx.line_to(1360, 640); ctx.line_to(W, 560); ctx.line_to(W, H); ctx.close_path()
    fill(ctx, "#02080E")
    u = seg(T, w("Mariana Trench", T_TITLE) - .15, w("Mariana Trench", T_TITLE) + .7)
    s = "THE MARIANA TRENCH"; n = int(len(s) * smooth(u) + .999)
    text(ctx, s[:n], 960, 470, 120, "#E6F6FF", "display", align="center", track=.06, a=1)
    text(ctx, "10,935 m  ·  35,876 ft", 960, 540, 34, "#9CC9DB", "mono", align="center", a=smooth(seg(u, .6, 1)))

# ===================================================================== SOUND (every cue on its word)
film.voice("voice.mp3")
film.bed("underwater", 0, T_DATE, .9)
film.bed("drone", 0, T_DATE, .35)
film.bed("room", T_NOGUN, T_FALL, .35)
film.bed("room", T_PULL, T_KEPT, .35)
film.bed("room", T_ENG, T_MARS, .6)
film.bed("air", T_MARS, T_YET, .5)
film.bed("underwater", T_YET + 1.2, END, .7)
film.bed("tense", T_TITLE - 2, END, .4)
film.cue(.4, "sonar", gain=.35)
film.cue(T_BANG - .02, "gunshot", gain=1.0).cue(T_BANG + .02, "sfx", file="impactmetal-heavy-002", gain=.7).cue(T_BANG + .05, "boom", weight=1.2, gain=.6)
film.cue(T_BALL - .2, "whoosh", gain=.3).cue(T_BALL + .3, "data", dur=1.2, gain=.4)
film.cue(T_NOGUN + .1, "heartbeat", gain=.6)
film.cue(T_SHUD + .05, "sfx", file="impactmetal-heavy-002", gain=.6).cue(w("rattle") - .02, "sfx", file="impactmetal-heavy-002", gain=.5)
film.cue(w("Jacques Piccard"), "swish", gain=.3).cue(w("Don Walsh"), "swish", gain=.3)
film.cue(w("fracture") - .05, "sfx", file="impactglass-light-001", gain=.7)
film.cue(T_OUT - .1, "whoosh", gain=.4).cue(w("eight tons") - .1, "impact", weight=1.0, gain=.5)
film.cue(w("inner glass") - .5, "riser", dur=2.0, gain=.35)
film.cue(w("slam shut") + .15, "impact", weight=1.5, gain=.8).cue(w("millisecond") - .1, "tick", gain=.6)
film.cue(w("brains") - .1, "stamp", gain=.7)
film.cue(T_FALL, "whoosh", dur=1.5, gain=.35).cue(w("six miles") - .3, "whoosh", gain=.4)
film.cue(w("iron shot") - .1, "bubbles", gain=.5)
for k in range(3): film.cue(T_GAUGE + .3 + k * .6, "tick", gain=.35)
film.cue(w("groaning") - .1, "sfx", file="creak1", gain=.8)
film.cue(T_ABORT + .2, "heartbeat", gain=.6)
film.cue(T_KEPT + .1, "boom", weight=1.0, gain=.6)
film.cue(T_DATE + .2, "scratch", dur=1.2, gain=.5).cue(w("nineteen sixty"), "stamp", gain=.5)
film.cue(T_MARS - .1, "whoosh", gain=.4).cue(w("maps of Mars"), "data", dur=1.0, gain=.35)
film.cue(T_ROVER + .1, "whoosh", gain=.25)
film.cue(T_YET + .8, "splash", gain=.6).cue(T_YET + 1.2, "bubbles", gain=.5)
film.cue(w("Mariana Trench", T_TITLE) - .05, "boom", weight=1.6, gain=.8)

if __name__ == "__main__":
    film._dur = END
    film.run()
