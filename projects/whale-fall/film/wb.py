"""Shots 36-79: the dive, squid and ambergris, the family and codas, killer whales."""
from wlib import *
from realism.whale import squid_real

def wd(p, i): return w(p, ts(i) - .3)

@pshot(36)
def s36(ctx, t, T):
    seascape(ctx, T, 560, "day")
    blows = [ts(36) + .3, ts(36) + 2.6, ts(36) + 5.2]
    surface_whale(ctx, T, 1150, 560, .6, flip=True, wet=1, amp=.05)
    bx, by = wpt(1150, 560 + 42 * .6, .6, .47, 0, True)
    for b in blows: blow(ctx, bx, by - 10, T, b, 1.3 * (1 - .15 * blows.index(b)))
    hero_boat(ctx, 380, 600, T, .7, "think", look=(1, 0))

@pshot(37)
def s37(ctx, t, T):
    seascape(ctx, T, 600, "day")
    a0 = wd("its back arches", 37); u = seg(T, a0 + .2, wd("slides straight down", 37) + 1.0)
    if T < a0 + .6: surface_whale(ctx, T, 960, 600, .6, wet=1, amp=.05)
    fluke_up(ctx, 960, 600, 1.3, u, T)
    waterline(ctx, T, 600, .0)
    label(ctx, "A PERFECT WIDE FAN", 960, 160, seg(T, wd("perfect wide fan", 37), wd("perfect wide fan", 37) + .4), 32)

@pshot(38)
def s38(ctx, t, T):
    seascape(ctx, T, 560, "day")
    for k in range(4): rr = 40 + k * 40 + 30 * seg(T, ts(38), te(38)); ell(ctx, 960, 580, rr, rr * .18); stroke(ctx, "#EAF6FB", 3, .5 * (1 - k / 4) * (1 - seg(T, ts(38), te(38))))
    hero_boat(ctx, 560, 600, T, .75, "worried", look=(1, .3))
    icon(ctx, "clock", 1500, 300, 1.6, T * .8)
    label(ctx, "~ AN HOUR", 1500, 470, seg(T, wd("better part of an hour", 38) - .2, wd("better part of an hour", 38) + .3), 34)

c39 = Cam([(0, 960, 540, 1.0, 0)], hand=3)
@pshot(39)
def s39(ctx, t, T):
    u = seg(T, ts(39), te(39)); d = lerp(50, 1000, smooth(u))
    deep(ctx, T, d, rays=d < 700)
    sperm_whale(ctx, 960, 520, .75, T, angle=70, amp=.6)
    gauge(ctx, d, "HUNTING DIVE"); depth_strip(ctx, d)
    label(ctx, "400 m - 1 KM DOWN", 960, 900, seg(T, wd("four hundred meters", 39), wd("four hundred meters", 39) + .4), 34)

@pshot(40)
def s40(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#3FA2CF", 1), (.25, "#0B3550", 1), (1, "#000204", 1)])); ctx.paint()
    top, bot = 90, 980; f = lambda m: top + (bot - top) * m / 2200
    for m in range(0, 2201, 500): ctx.move_to(200, f(m)); ctx.line_to(240, f(m)); stroke(ctx, "#E6F6FF", 3, .7); text(ctx, f"{m:,} m", 250, f(m) + 9, 24, "#E6F6FF", "mono")
    k = smooth(seg(T, wd("two thousand meters", 40) - .4, wd("two thousand meters", 40) + .6))
    yy = lerp(f(400), f(2050), k); sperm_whale(ctx, 1000, yy, .3, T, angle=70)
    dashes(ctx, [(300, f(2000)), (1800, f(2000))], wt.AMBER, 4, k)
    label(ctx, "DEEPEST MEASURED: 2,000+ m", 1300, f(2000) - 30, k, 34, wt.AMBER)
    label(ctx, "2 KM OF BLACK WATER ABOVE IT", 1300, 300, seg(T, wd("two kilometers of black water", 40), wd("two kilometers of black water", 40) + .4), 30)

@pshot(41)
def s41(ctx, t, T):
    deep(ctx, T, 2000, rays=False)
    sperm_whale(ctx, 960, 560, .55, T, amp=.3)
    k = smooth(seg(T, ts(41) + .3, ts(41) + 1.5))
    for i in range(16):
        a = i / 16 * TAU; r0 = 620 - 60 * math.sin(T * 2 + i)
        arrow(ctx, [(960 + r0 * math.cos(a), 560 + r0 * .7 * math.sin(a)), (960 + 380 * math.cos(a), 560 + 260 * math.sin(a))], "#7FE3FF", 8, k, seed=i)
    bignum(ctx, "x200", 960, 200, seg(T, wd("two hundred times", 41) - .2, wd("two hundred times", 41) + .3), 90, sub="THE PRESSURE YOU FEEL NOW")

@pshot(42)
def s42(ctx, t, T):
    hud(ctx, T, "YOUR LUNGS", None, 1)
    k = smooth(seg(T, wd("crushed flat", 42) - .3, wd("crushed flat", 42) + .3))
    for sg in (-1, 1): ell(ctx, 960 + sg * 110, 540, 100 * (1 - .4 * k), 180 * (1 - .75 * k)); fs(ctx, "#E8735A", "#FFFFFF", 4)
    for i in range(8):
        a = i / 8 * TAU; arrow(ctx, [(960 + 420 * math.cos(a), 540 + 300 * math.sin(a)), (960 + 260 * math.cos(a), 540 + 200 * math.sin(a))], "#FF8A7A", 8, 1, seed=i)

@pshot(43)
def s43(ctx, t, T):
    hud(ctx, T, "THE WHALE FOLDS FIRST", "RIBS BEND · LUNGS COLLAPSE ON PURPOSE", 1)
    x, y, s = 960, 560, 1.3
    sperm_whale(ctx, x, y, s, T * .2, amp=0, a=.35, scars=False)
    k = smooth(seg(T, wd("ribs fold inward", 43) - .3, wd("lungs collapse", 43) + .8))
    for i in range(9):
        p0 = wpt(x, y, s, .12 - i * .045, .05); p1 = wpt(x, y, s, .12 - i * .045, .95)
        mx = (p0[0] + p1[0]) / 2 + 30 - 40 * k
        ctx.move_to(*p0); ctx.curve_to(mx, p0[1] + 30, mx, p1[1] - 30, *p1); stroke(ctx, "#E6F6FF", 5, .8)
    lc = wpt(x, y, s, -.03, .45)
    ell(ctx, lc[0], lc[1], 240 * (1 - .7 * k), 70 * (1 - .7 * k)); fs(ctx, "#E8735A", "#FFFFFF", 3, .8)
    sq = seg(T, wd("squeezing the air out", 43) - .2, wd("squeezing the air out", 43) + 1.2)
    if sq > 0:
        for i in range(10):
            ph = (sq * 2 + i / 10) % 1; ell(ctx, lc[0] + 200 * ph, lc[1] - 30 + 6 * i, 6, 6); fill(ctx, "#9AF7FF", 1 - ph)
    label(ctx, "IT ISN'T BREATHING DOWN THERE", 960, 900, seg(T, wd("isn't breathing", 43), wd("isn't breathing", 43) + .4), 30)

@pshot(44)
def s44(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#3A0E12", 1), (1, "#0A0204", 1)])); ctx.paint()
    z = kf(T, [(ts(44), 1.0), (te(44), 1.2, "io")])
    for i in range(14):
        y = 160 + i * 60; ctx.move_to(0, y); ctx.curve_to(600, y - 20, 1300, y + 20, W, y); stroke(ctx, "#5A0E14", 36, .8)
        ctx.move_to(0, y); ctx.curve_to(600, y - 20, 1300, y + 20, W, y); stroke(ctx, "#2A0408", 4, .8)
    m = smooth(seg(T, wd("myoglobin", 44) - .4, wd("myoglobin", 44) + .3))
    for i in range(40):
        x = (hash1(i, 3) * W + T * 30) % W; y = 160 + hash1(i, 4) * 800
        glow(ctx, x, y, 26 * z, "#FF6A5A", .3 * m); ell(ctx, x, y, 8, 8); fill(ctx, "#FFB0A0", .8 * m)
        text(ctx, "O2", x + 12, y - 8, 16, "#FFFFFF", "mono", a=.7 * m)
    label(ctx, "MYOGLOBIN: OXYGEN STORED IN MUSCLE", 960, 180, m, 36)
    label(ctx, "MEAT SO DARK IT'S ALMOST BLACK", 960, 900, seg(T, wd("almost black", 44), wd("almost black", 44) + .4), 30)

@pshot(45)
def s45(ctx, t, T):
    hud(ctx, T, "ITS OWN AIR TANK", None, 1)
    x, y, s = 960, 560, 1.3
    sperm_whale(ctx, x, y, s, T * .3, amp=.05, a=.8, scars=False)
    k = smooth(seg(T, wd("air tank", 45) - .3, wd("air tank", 45) + .5))
    p0, p1 = wpt(x, y, s, .25, .3), wpt(x, y, s, -.35, .3)
    rrect(ctx, p1[0], p1[1], (p0[0] - p1[0]) * k, 120, 60); stroke(ctx, wt.AMBER, 6, k)
    label(ctx, "THE TANK IS ITS OWN BODY", 960, 900, seg(T, wd("its own body", 45), wd("its own body", 45) + .4), 34, wt.AMBER)

@pshot(46)
def s46(ctx, t, T):
    deep(ctx, T, 1500, rays=False)
    sperm_whale(ctx, kf(T, [(ts(46), 1700), (te(46), 300)]), 600, .6, T, flip=True)
    u = smooth(seg(T, wd("forty five minutes", 46) - .2, wd("more than an hour", 46) + .4))
    bignum(ctx, count(0, 60, u, "{:.0f}") + "+ MIN", 960, 260, seg(T, wd("forty five minutes", 46) - .2, wd("forty five minutes", 46)), 100, sub="ON ONE BREATH")

@pshot(47)
def s47(ctx, t, T):
    deep(ctx, T, 1500, rays=False, glints=1)
    label(ctx, "WHAT'S DOWN THERE?", 960, 540, seg(T, ts(47) + .3, ts(47) + .8), 46)

@pshot(48)
def s48(ctx, t, T):
    deep(ctx, T, 900, rays=False)
    for i in range(14):
        x = (200 + i * 140 + 30 * math.sin(T + i) - (T - ts(48)) * 40) % 2100 - 90; y = 300 + 420 * hash1(i, 5)
        squid_real(ctx, x, y, .25 + .12 * hash1(i, 6), T + i, flip=i % 2 == 0)
    bignum(ctx, "~1 TONNE", 960, 880 - 20, seg(T, wd("a tonne of food", 48) - .2, wd("a tonne of food", 48) + .3), 80, sub="OF FOOD A DAY")

@pshot(49)
def s49(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#5A4030", 1), (1, "#2A1A10", 1)])); ctx.paint()
    for i in range(12): ctx.move_to(0, 300 + i * 70); ctx.line_to(W, 290 + i * 72); stroke(ctx, "#3A2416", 3, .6)
    n = int(clamp(seg(T, wd("squid beaks", 49) - .5, te(49) - 1)) * 60)
    for i in range(n): beak(ctx, 560 + 800 * hash1(i, 3), 560 + 300 * hash1(i, 4) - 80 * hash1(i, 9), .6 + .5 * hash1(i, 5), hash1(i, 6) * 6)
    label(ctx, "BEAKS BY THE HUNDREDS", 960, 160, seg(T, wd("by the hundreds", 49), wd("by the hundreds", 49) + .4), 34)
    label(ctx, "IMPOSSIBLE TO DIGEST", 960, 240, seg(T, wd("impossible to digest", 49), wd("impossible to digest", 49) + .4), 28, "#FF8A7A")

@pshot(50)
def s50(ctx, t, T):
    hud(ctx, T, "WHERE THE BEAKS CAME FROM", None, 1)
    k1 = seg(T, wd("giant squid", 50) - .2, wd("giant squid", 50) + .5); k2 = seg(T, wd("colossal squid", 50) - .2, wd("colossal squid", 50) + .5)
    if k1 > 0: ctx.save(); ctx.translate(760, 420); squid_real(ctx, 0, 0, .9 * smooth(k1) + .01, T); ctx.restore(); text(ctx, "GIANT SQUID", 700, 560, 34, "#FFFFFF", "cond", bold=True, align="center", a=smooth(k1))
    if k2 > 0: ctx.save(); ctx.translate(1240, 700); squid_real(ctx, 0, 0, 1.05 * smooth(k2) + .01, T, flip=True, hue="#B04A58"); ctx.restore(); text(ctx, "COLOSSAL SQUID", 1280, 860, 34, "#FF8A7A", "cond", bold=True, align="center", a=smooth(k2))
    label(ctx, "HEAVIEST INVERTEBRATE ON EARTH", 1280, 940, seg(T, wd("heaviest invertebrates", 50), wd("heaviest invertebrates", 50) + .4), 26)

c51 = Cam([(0, 1300, 520, 2.6, 0), (8, 1250, 520, 2.9, 0, "io")], hand=2)
@pshot(51)
def s51(ctx, t, T):
    deep(ctx, T, 300, rays=True); c51.apply(ctx, t)
    sperm_whale(ctx, 960, 560, .9, T, amp=.1)
    k = smooth(seg(T, wd("Colossal squid suckers come with hooks", 51) - .3, wd("with hooks", 51) + .5))
    for i in range(8):
        cx, cy = wpt(960, 560, .9, .44 - .2 * hash1(i, 7), .25 + .4 * hash1(i, 8))
        ctx.move_to(cx - 8, cy); ctx.curve_to(cx - 4, cy - 10, cx + 4, cy - 10, cx + 8, cy - 2); stroke(ctx, "#FF8A7A", 3, k)
    ctx.identity_matrix(); reset(ctx)
    label(ctx, "SUCKER SCARS", 760, 220, seg(T, wd("round scars", 51), wd("round scars", 51) + .4), 34)
    label(ctx, "HOOK MARKS", 760, 300, k, 30, "#FF8A7A")

@pshot(52)
def s52(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1100, [(0, "#3A2A1A", 1), (1, "#120A04", 1)])); ctx.paint()
    rrect(ctx, 360, 160, 1200, 720, 8); fs(ctx, "#8A6A3A", "#2A1A0A", 30)
    ctx.save(); rrect(ctx, 380, 180, 1160, 680, 4); ctx.clip()
    ctx.set_source(lin(0, 180, 0, 860, [(0, "#3A5A6A", 1), (1, "#0A1A22", 1)])); ctx.paint()
    sperm_whale(ctx, 820, 560, .55, T * .3, angle=-15, jaw=.6)
    ctx.save(); ctx.translate(1180, 470); squid_real(ctx, 0, 0, .8, T, flip=True); ctx.restore()
    grade(ctx, "#C8A060", .35)
    ctx.restore()
    label(ctx, "AN EPIC BATTLE?", 960, 980 - 70, seg(T, wd("epic battle", 52), wd("epic battle", 52) + .4), 32)

@pshot(53)
def s53(ctx, t, T):
    ctx.set_source_rgb(.02, .03, .05); ctx.paint()
    rrect(ctx, 780, 400, 300, 200, 20); fs(ctx, "#2A3644", "#9AA4AA", 4); ell(ctx, 930, 500, 60, 60); stroke(ctx, "#9AA4AA", 6)
    xmark(ctx, 930, 500, 170, seg(T, wd("No one has ever filmed", 53), wd("No one has ever filmed", 53) + .5))
    label(ctx, "NEVER FILMED", 960, 760, seg(T, wd("ever filmed", 53), wd("ever filmed", 53) + .4), 46, "#FF8A7A")
    for k, p in enumerate(("the scars", "the beaks", "very full stomach")):
        label(ctx, p.upper(), 560 + k * 400, 900, seg(T, wd(p, 53), wd(p, 53) + .3), 28)

@pshot(54)
def s54(ctx, t, T):
    hud(ctx, T, "INSIDE THE GUT", None, 1)
    x, y, s = 960, 540, 1.4
    sperm_whale(ctx, x, y, s, T * .2, amp=0, a=.35, scars=False)
    g0 = wpt(x, y, s, -.08, .6)
    ctx.move_to(g0[0] + 260, g0[1] - 20)
    for k in range(40): u = k / 39; ctx.line_to(g0[0] + 260 - u * 620, g0[1] + 10 * math.sin(u * 9 + T * .6) + 30 * u)
    stroke(ctx, "#B0505E", 46, .55)
    k = smooth(seg(T, wd("waxy lump", 54) - .3, wd("it hardens", 54) + .5))
    bx, by = g0[0] - 60, g0[1] + 8
    for i in range(6): beak(ctx, bx - 20 + 22 * (i % 3), by - 12 + 22 * (i // 3), .35, i)
    ambergris(ctx, bx, by, .7 * k + .01, a=k * .85)
    glow(ctx, bx, by, 120, wt.AMBER, .25 * k)
    label(ctx, "BEAKS GET STUCK", 960, 820, seg(T, wd("get stuck", 54), wd("get stuck", 54) + .4), 30)
    label(ctx, "WRAPPED IN WAX", 960, 880, seg(T, wd("waxy lump", 54), wd("waxy lump", 54) + .4), 30, wt.AMBER)

@pshot(55)
def s55(ctx, t, T):
    seascape(ctx, T, 360, "day")
    ctx.rectangle(0, 620, W, H - 620); ctx.set_source(lin(0, 620, 0, H, [(0, "#E8D9B0", 1), (1, "#C9B27A", 1)])); ctx.fill()
    for k in range(3): yy = 600 + 10 * math.sin(T + k); ctx.move_to(0, yy + k * 6); ctx.line_to(W, yy + k * 6); stroke(ctx, "#FFFFFF", 4, .6)
    ambergris(ctx, 820, 760, 1.4)
    label(ctx, "AMBERGRIS", 820, 600, seg(T, wd("ambergris", 55), wd("ambergris", 55) + .4), 48, wt.AMBER)
    g = smooth(seg(T, wd("more for it than for gold", 55) - .3, wd("more for it than for gold", 55) + .4))
    for i in range(3): rrect(ctx, 1240 + i * 30, 820 - i * 34, 200, 60, 8); fs(ctx, "#F5C242", "#8A6A10", 3, g)
    label(ctx, "WORTH MORE THAN GOLD", 1340, 600, g, 32, "#F5C242")

@pshot(56)
def s56(ctx, t, T):
    hud(ctx, T, "WHAT IT HAS INSTEAD", None, 1)
    items = (("a voice that sees", "A VOICE THAT SEES", 480), ("a body that dives", "A BODY THAT DIVES", 960), ("a stomach full", "A STOMACH OF MONSTERS", 1440))
    for p, txt, x in items:
        u = seg(T, wd(p, 56) - .1, wd(p, 56) + .4)
        if u > 0:
            ell(ctx, x, 480, 110, 110); stroke(ctx, "#9AF7FF", 4, smooth(u))
            if "VOICE" in txt: sonar(ctx, x - 40, 480, T, 0, ang=0, spread=40, rmax=120)
            elif "DIVES" in txt: arrow(ctx, [(x, 400), (x, 560)], "#9AF7FF", 14, smooth(u))
            else: beak(ctx, x, 480, .9)
            text(ctx, txt, x, 660, 30, "#FFFFFF", "cond", bold=True, align="center", a=smooth(u))

@pshot(57, "cut")
def s57(ctx, t, T):
    split(ctx, T, 540)
    sperm_whale(ctx, 960, 860, .5, T)
    u = seg(T, wd("at the top", 57) - .2, wd("at the top", 57) + .4)
    text(ctx, "?", 960, 380, 220, "#FFFFFF", "display", align="center", a=smooth(u), shadow=("#000000", 0, 6, .5))
    label(ctx, "SAFE AT THE BOTTOM", 960, 1000 - 90, seg(T, wd("at the bottom", 57), wd("at the bottom", 57) + .4), 28)

# ---- ACT 5: the family
@pshot(58, "fade", .5)
def s58(ctx, t, T):
    seascape(ctx, T, 560, "day")
    hero_boat(ctx, 960, 600, T, .9, "tired", look=(1, .2))
    icon(ctx, "clock", 1560, 260, 1.4, (T - ts(58)) * 3)
    label(ctx, "20 ... 30 MINUTES", 1560, 420, seg(T, wd("Then thirty", 58), wd("Then thirty", 58) + .4), 30)

@pshot(59)
def s59(ctx, t, T):
    seascape(ctx, T, 560, "day")
    for k in range(4):
        b = wd("Several", 59) - .4 + k * .5
        blow(ctx, 1200 + k * 130, 555, T, b, .6)
    hero_boat(ctx, 500, 600, T, .9, "shock", look=(1, -.1))

def family(ctx, T, sea_y, x0, s=.4, dive=None, stay_i=0, cam=0):
    """Females and calves at the surface; dive=(t0) makes all but stay_i fluke down."""
    pos = [(x0, 0, s), (x0 + 520 * s / .4, 30, s * .95), (x0 + 1050 * s / .4, 10, s), (x0 + 330 * s / .4, 70, s * .45), (x0 + 820 * s / .4, 80, s * .42)]
    for i, (x, dy, ss) in enumerate(pos):
        calf = i >= 3
        gone = 0 if dive is None or calf or i == stay_i else smooth(clamp((T - dive - i * .6) / 2.5))
        if gone < 1: surface_whale(ctx, T, x, sea_y + dy + 120 * gone, ss, wet=.8, amp=.1)
        if 0 < gone < 1: fluke_up(ctx, x - 80, sea_y, ss * 2, gone, T)
    return pos

@pshot(60)
def s60(ctx, t, T):
    seascape(ctx, T, 520, "day")
    family(ctx, T, 540, 320, .38)
    label(ctx, "FEMALES AND THEIR YOUNG", 960, 160, seg(T, wd("Females", 60), wd("Females", 60) + .4), 32)

@pshot(61)
def s61(ctx, t, T):
    seascape(ctx, T, 520, "day")
    pos = family(ctx, T, 540, 320, .38, dive=wd("When the adults dive", 61), stay_i=1)
    k = seg(T, wd("One stays behind", 61), wd("One stays behind", 61) + .4)
    if k > 0: x, dy, ss = pos[1]; ell(ctx, x, 540 + dy, 260, 90); stroke(ctx, wt.AMBER, 4, smooth(k))
    label(ctx, "ONE STAYS BEHIND", 960, 160, k, 32, wt.AMBER)

@pshot(62)
def s62(ctx, t, T):
    split(ctx, T, 400)
    gi = int((T - ts(62)) / 3) % 3
    for i in range(3):
        x = 420 + i * 540
        if i == gi: sperm_whale(ctx, x, 460, .3, T, amp=.15); ell(ctx, x, 460, 190, 60); stroke(ctx, wt.AMBER, 4)
        else: sperm_whale(ctx, x, 820, .3, T, angle=60 if (T * 2 + i) % 2 < 1 else 70)
    for k in range(2): sperm_whale(ctx, 700 + k * 540, 480, .14, T + k)
    waterline(ctx, T, 400, .1)
    label(ctx, "A BABYSITTING ROTA", 960, 160, seg(T, wd("babysitting rota", 62), wd("babysitting rota", 62) + .4), 34, wt.AMBER)
    label(ctx, "CALVES CAN'T DIVE DEEP YET", 960, 1000 - 70, seg(T, wd("can't dive deep yet", 62), wd("can't dive deep yet", 62) + .4), 28)

@pshot(63)
def s63(ctx, t, T):
    deep(ctx, T, 120, rays=True)
    for i in range(4): sperm_whale(ctx, kf(T, [(ts(63), 2200 + i * 150), (te(63), 600 + i * 220)]), 380 + i * 110, .35 - .05 * (i % 2), T + i, flip=True)
    yr = int(lerp(0, 40, seg(T, ts(63), te(63))))
    label(ctx, f"{yr} YEARS TOGETHER", 960, 900, seg(T, ts(63) + .3, ts(63) + .8), 32)
    label(ctx, "AND THEY TALK", 960, 160, seg(T, wd("they talk", 63), wd("they talk", 63) + .4), 36, "#9AF7FF")

def coda(ctx, T, x0, y, pattern, t0, col="#9AF7FF", scale=1.0):
    """Draw a coda as spikes; pattern = list of gaps (s); pause shown as a longer gap."""
    x = x0
    for i, g in enumerate(pattern):
        x += g * 220 * scale
        on = T >= t0 + sum(pattern[:i + 1]) * .6
        h = 90 * scale
        ctx.move_to(x, y - h); ctx.line_to(x, y + h); stroke(ctx, col, 8 * scale, 1 if on else .15)
    ctx.move_to(x0, y); ctx.line_to(x + 60, y); stroke(ctx, col, 2, .4)

@pshot(64)
def s64(ctx, t, T):
    hud(ctx, T, "CODAS", "RHYTHMS OF CLICKS, LIKE MORSE CODE", 1)
    t0 = wd("Click, click, click", 64) - .1
    coda(ctx, T, 420, 520, [0, .5, .5, 1.4, .5], t0)
    label(ctx, "CLICK · CLICK · CLICK · PAUSE · CLICK", 960, 760, seg(T, t0, t0 + .4), 30, "#9AF7FF")

@pshot(65)
def s65(ctx, t, T):
    P = real_map(ctx, T, (-125, -30, -40, 35), labels=(("PACIFIC", -112, -18), ("ATLANTIC", -48, 10)))
    regions = (("#F5C242", -95, 0, 260, 150), ("#9AF7FF", -80, -14, 200, 120), ("#FF8A7A", -61, 15, 120, 70))
    for i, (c, lon, lat, rx, ry) in enumerate(regions):
        k = smooth(seg(T, wd("clans", 65) - .3 + i * .5, wd("clans", 65) + .3 + i * .5))
        x, y = P.xy(lon, lat); ell(ctx, x, y, rx * k + 1, ry * k + 1); fill(ctx, c, .25); ell(ctx, x, y, rx * k + 1, ry * k + 1); stroke(ctx, c, 4, k)
        coda(ctx, T, x - 60, y, [0, .3 + .2 * i, .3, .6 - .1 * i], 0, c, .35)
    label(ctx, "CLANS WITH THEIR OWN DIALECTS", 960, 160, seg(T, wd("dialects", 65), wd("dialects", 65) + .4), 32)
    label(ctx, "SAME WATER - RARELY MIX", 960, 1000 - 60, seg(T, wd("rarely mix", 65), wd("rarely mix", 65) + .4), 28)

@pshot(66)
def s66(ctx, t, T):
    hud(ctx, T, "THE BIGGEST BRAIN EVER", None, 1)
    k = smooth(seg(T, wd("eight kilograms", 66) - .3, wd("eight kilograms", 66) + .5))
    for r, x, lbl in ((210, 760, "SPERM WHALE ~8 kg"), (100, 1300, "HUMAN ~1.4 kg")):
        rr = r * (k if r > 150 else 1)
        ell(ctx, x, 520, rr, rr * .75); ctx.set_source(rad(x - rr * .3, 480, 10, rr, [(0, "#F7C9CF", 1), (1, "#B86A78", 1)])); ctx.fill()
        for j in range(6): ctx.new_path(); ctx.arc(x - rr * .2 + j * rr * .08, 520, rr * (.3 + j * .1), 3.6, 5.6); stroke(ctx, "#8A4A58", 3, .6)
        text(ctx, lbl, x, 800, 32, "#FFFFFF", "cond", bold=True, align="center", a=1 if r < 150 else k)

@pshot(67)
def s67(ctx, t, T):
    lab(ctx, T)
    rrect(ctx, 1150, 330, 560, 330, 12); fs(ctx, "#0A1E2E", "#1A2028", 5)
    for i in range(30):
        x = 1180 + i * 17; h = 20 + 80 * abs(math.sin(i * 1.7 + T * 2))
        ctx.move_to(x, 500 - h); ctx.line_to(x, 500 + h); stroke(ctx, "#9AF7FF", 4, .7)
    k = seg(T, wd("building blocks", 67) - .3, wd("building blocks", 67) + 1.0)
    for i in range(4):
        bx = lerp(400 + i * 120, 600 + (i % 2) * 120, smooth(k)); by = lerp(300, 380 + (i // 2) * 80, smooth(k))
        rrect(ctx, bx, by, 100, 60, 8); fs(ctx, ("#F5C242", "#9AF7FF", "#FF8A7A", "#6CCB5F")[i], "#1A1622", 3)
    st.person(ctx, 1000, 900, 1.2, T, "scientist", 1, "think", dict(r="chin"), look=(1, -.1), rim="#9FE3FF")
    label(ctx, "THOUSANDS OF CODAS RECORDED", 960, 160, seg(T, wd("thousands of codas", 67), wd("thousands of codas", 67) + .4), 30)

@pshot(68)
def s68(ctx, t, T):
    deep(ctx, T, 150, rays=True)
    sperm_whale(ctx, 600, 560, .45, T, amp=.2); sperm_whale(ctx, 1320, 600, .42, T + 1, flip=True, amp=.2)
    for i in range(6):
        ph = (T * .8 + i / 6) % 1; x = lerp(800, 1100, ph) if i % 2 == 0 else lerp(1100, 800, ph)
        ell(ctx, x, 520 + 20 * math.sin(i), 6, 6); fill(ctx, "#9AF7FF", 1 - abs(ph - .5) * 2)
    label(ctx, "?", 960, 300, seg(T, wd("Nobody knows yet", 68), wd("Nobody knows yet", 68) + .4), 80)

@pshot(69)
def s69(ctx, t, T): card(ctx, T, wd("It's each other", 69) - .2, "TRICK #4", "EACH OTHER", wt.AMBER)

# ---- ACT 6: killer whales
@pshot(70, "fade", .5)
def s70(ctx, t, T):
    deep(ctx, T, 300, rays=True)
    for i in range(3):
        x = (T * 120 + i * 700) % 2400 - 200; wt.creature(ctx, "orca", x, 300 + i * 220, 1.0, T, mode="sil", a=.35)

@pshot(71)
def s71(ctx, t, T):
    deep(ctx, T, 100, rays=True)
    wt.creature(ctx, "orca", kf(T, [(ts(71), -400), (te(71), 900, "out")]), 560, 1.6, T, speed=3)
    label(ctx, "THE KILLER WHALE", 960, 160, seg(T, ts(71) + .1, ts(71) + .5), 40)

@pshot(72)
def s72(ctx, t, T):
    z = kf(T, [(ts(72), 1.0), (te(72), 1.35, "io")])
    P = real_map(ctx, T, (-130, 30, -112, 43), highlight=("United States",), hl_col="#E8D9B0", labels=(("CALIFORNIA", -119.5, 37.3), ("PACIFIC OCEAN", -126, 34)), zoom=z)
    map_pin(ctx, P, -122.3, 36.6, T, seg(T, wd("off the coast of California", 72) - .2, wd("off the coast of California", 72) + .5))
    u = seg(T, wd("November", 72) - .1, wd("nineteen ninety seven", 72) + 1.0)
    s_ = "NOVEMBER 1997"; text(ctx, s_[:int(len(s_) * smooth(u) + .999)], 480, 220, 84, "#FFFFFF", "display", align="center", shadow=("#000000", 0, 4, .6))
    label(ctx, "~35 ORCAS  vs  9 SPERM WHALES", 480, 320, seg(T, wd("thirty five", 72), wd("thirty five", 72) + .4), 32, "#FFFFFF")

@pshot(73)
def s73(ctx, t, T):
    deep(ctx, T, 60, rays=True)
    for i in range(4): sperm_whale(ctx, kf(T, [(ts(73), 1300 + i * 90), (te(73), 1500 + i * 90)]), 360 + i * 120, .3, T + i, flip=True)
    for i in range(6): wt.creature(ctx, "orca", kf(T, [(ts(73), -300 - i * 120), (te(73), 900 + i * 40)]), 300 + i * 100, .8, T + i, speed=4)
    label(ctx, "TOO FAST TO OUTRUN", 960, 160, seg(T, ts(73) + .3, ts(73) + .8), 32)

def marguerite(ctx, T, k, orcas=0.0, label_u=0.0):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#2E86B3", 1), (1, "#0A2A44", 1)])); ctx.paint()
    for i in range(30): ctx.move_to(0, i * 40 + 10 * math.sin(T + i)); ctx.line_to(W, i * 40 + 10 * math.sin(T + i + 1)); stroke(ctx, "#FFFFFF", 1.5, .08)
    n = 7
    for i in range(n):
        a = i / n * TAU; r_far = 520; r_in = 150
        r = lerp(r_far, r_in, k); ang = math.degrees(a) + 180 * k + (1 - k) * 40
        whale_top(ctx, 960 + r * math.cos(a), 540 + r * math.sin(a), .42, ang if k > .5 else math.degrees(a) + 90, T)
    for i in range(2): whale_top(ctx, 940 + i * 40, 530 + i * 30, .18, 30 + i * 60, T)
    for i in range(6):
        a = T * .35 + i * TAU / 6; r = 430
        whale_top(ctx, 960 + r * math.cos(a), 540 + r * math.sin(a), .3, math.degrees(a) + 90, T, orca=True, a=orcas)
    if label_u > 0: label(ctx, "THE MARGUERITE", 960, 160, label_u, 42, wt.AMBER)

@pshot(74)
def s74(ctx, t, T):
    marguerite(ctx, T, smooth(seg(T, wd("swam into a circle", 74) - .2, wd("like the petals", 74) + .3)))
    label(ctx, "HEADS IN · TAILS OUT", 960, 1000 - 60, seg(T, wd("heads pressed together", 74), wd("heads pressed together", 74) + .4), 30)

@pshot(75)
def s75(ctx, t, T):
    marguerite(ctx, T, 1, label_u=seg(T, wd("marguerite", 75), wd("marguerite", 75) + .4))
    label(ctx, "WEAKEST IN THE CENTER", 960, 900, seg(T, wd("weakest whales", 75), wd("weakest whales", 75) + .4), 28)

@pshot(76)
def s76(ctx, t, T):
    marguerite(ctx, T, 1, orcas=smooth(seg(T, ts(76), ts(76) + 1)))
    icon(ctx, "clock", 1680, 180, 1.0, (T - ts(76)) * 2)
    label(ctx, "FOR HOURS", 1680, 300, seg(T, wd("went on for hours", 76), wd("went on for hours", 76) + .4), 28)
    label(ctx, "DOZENS OF PREDATORS TO BREAK A GROUP OF NINE", 960, 1000 - 60, seg(T, wd("group of nine", 76) - .4, wd("group of nine", 76) + .2), 26, "#FF8A7A")

@pshot(77)
def s77(ctx, t, T):
    deep(ctx, T, 100, rays=True)
    sperm_whale(ctx, 600, 560, .6, T)
    for i in range(3): wt.creature(ctx, "orca", kf(T, [(ts(77), 1300 + i * 60), (te(77), 2300 + i * 60, "in")]), 300 + i * 160, .7, T + i, flip=False, speed=4)
    label(ctx, "NOT WORTH THE FIGHT", 960, 160, seg(T, wd("not worth the fight", 77), wd("not worth the fight", 77) + .4), 36)

film.bed("surface", ts(36), ts(39), .6).bed("underwater", ts(39), ts(58), .55).bed("drone", ts(40), ts(48), .3)
film.bed("room", ts(49), ts(50), .5).bed("surface", ts(55), ts(56), .5)
film.bed("surface", ts(58), ts(63), .6).bed("underwater", ts(63), ts(78), .5).bed("warm", ts(63), ts(70), .25).bed("tense", ts(70), ts(78), .35)
for k in range(3): film.cue(ts(36) + .3 + k * 2.3, "whoosh", dur=1.2, lo=60, hi=900, gain=.45)
film.cue(wd("its back arches", 37) + .3, "splash", gain=.6)
film.cue(ts(39), "whoosh", dur=1.5, gain=.3)
film.cue(wd("two hundred times", 41), "boom", weight=1.0, gain=.4)
film.cue(wd("crushed flat", 42), "sfx", file="impactmetal-medium-001", gain=.4)
film.cue(wd("ribs fold inward", 43), "sfx", file="creak2", gain=.5)
film.cue(wd("myoglobin", 44), "ding", gain=.3)
film.cue(wd("a tonne of food", 48), "data", dur=.8, gain=.3)
film.cue(wd("squid beaks", 49), "sfx", file="impactplank-medium-002", gain=.3)
film.cue(wd("giant squid", 50), "pop", gain=.3).cue(wd("colossal squid", 50), "boom", weight=.8, gain=.35)
film.cue(wd("ever filmed", 53), "stamp", gain=.5)
film.cue(wd("ambergris", 55), "ding", gain=.4)
for k in range(4): film.cue(wd("Several", 59) - .4 + k * .5, "whoosh", dur=1.0, lo=60, hi=900, gain=.3)
film.cue(wd("When the adults dive", 61) + .5, "splash", gain=.4)
for k, g in enumerate([0, .5, .5, 1.4, .5]): film.cue(wd("Click, click, click", 64) - .1 + sum([0, .5, .5, 1.4, .5][:k + 1]) * .6, "tick", gain=.6)
film.cue(wd("eight kilograms", 66), "boom", weight=.8, gain=.4)
film.cue(ts(71) + .2, "whoosh", dur=1.0, gain=.5)
film.cue(wd("swam into a circle", 74), "whoosh", dur=1.5, gain=.3).cue(wd("marguerite", 75), "ding", gain=.35)
