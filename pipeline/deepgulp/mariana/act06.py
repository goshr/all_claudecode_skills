"""Shots 66-93: step off the boat and sink through the zones."""
from kit2 import *
from act04 import boat

def wd(p, i): return w(p, ts(i) - .3)

ZONES = [(0, 200, "SUNLIGHT ZONE", "#7FE3FF"), (200, 1000, "TWILIGHT ZONE", "#5AA8D8"), (1000, 4000, "MIDNIGHT ZONE", "#8A7AE8"),
         (4000, 6000, "ABYSSAL ZONE", "#B8AE96"), (6000, 11000, "HADAL ZONE", "#FF8A7A")]

def water_at(depth):
    """Background colours for a depth in metres (light fades, colour drains)."""
    k = clamp(math.log10(max(1, depth)) / 4.05)
    top = mix("#4FB8E0", "#010509", k ** .8); bot = mix("#1C6F9C", "#000204", k ** .7)
    return top, bot

def deep(ctx, T, depth, rays=True, snow_n=120, glints=0.0):
    top, bot = water_at(depth)
    ctx.set_source(lin(0, 0, 0, H, [(0, top, 1), (1, bot, 1)])); ctx.paint()
    if rays and depth < 900:
        a = clamp(1 - depth / 900) * .5
        for i in range(6): X.beam(ctx, 200 + i * 300, -40, 90 + (i - 3) * 3, 5, 1400, c="#E8FBFF", a=a, t=T, seed=i)
    X.snow(ctx, T, snow_n, seed=101, layer_z=.7, a=.35 + .25 * clamp(depth / 1000), fall=-20)
    if glints:
        for i in range(16):
            x = hash1(i, 61) * W; y = hash1(i, 62) * H; f = max(0, math.sin(T * (1 + hash1(i, 63) * 2) + i * 3))
            glow(ctx, x, y, 18, "#8AE8FF", glints * f ** 4); ell(ctx, x, y, 2, 2); fill(ctx, "#BFF6FF", glints * f ** 4)

def gauge(ctx, depth, zone_name=None, a=1.0):
    zn, zc = next(((z[2], z[3]) for z in ZONES if z[0] <= depth < z[1]), ("HADAL ZONE", "#FF8A7A"))
    depth_gauge(ctx, 110, 130, depth, zone_name or zn, a, zc)

def depth_strip(ctx, depth, a=1.0):
    """Right-side mini strip of all zones with a marker at the current depth (log-ish scale)."""
    x, y0, y1 = 1820, 120, 900
    f = lambda d: y0 + (y1 - y0) * (d / 11000) ** .6
    for d0, d1, n, c in ZONES:
        ctx.rectangle(x, f(d0), 24, f(d1) - f(d0)); fill(ctx, c, .55 * a)
        text(ctx, n.split()[0], x - 12, (f(d0) + f(d1)) / 2 + 8, 18, c, "cond", bold=True, align="right", a=a)
    yy = f(depth); poly(ctx, [(x + 30, yy), (x + 52, yy - 12), (x + 52, yy + 12)]); fill(ctx, "#FFFFFF", a)

@pshot(66, "fade", .4)
def s66(ctx, t, T):
    u = smooth(seg(T, wd("step off", 66) - .2, wd("start sinking", 66) + .4))
    seascape(ctx, T, 500, "day")
    ctx.rectangle(0, 520, W, H - 520); fill(ctx, "#1C6F9C", .35 * u)
    boat(ctx, 760, 520, T, 1.4)
    dx = 860 + 300 * u; dy = 440 + (520 - 440) * 0 + 520 * ease_in(seg(u, .3, 1)) - 80 * there_and_back(seg(u, 0, .4))
    diver_p(ctx, dx, dy, .7, T, "diver", 1, "happy" if u < .5 else "shock", dict(r="up") if u > .3 else None, look=(1, .3), shadow=False)
    if u > .55: wt.splash(ctx, 1160, 520, T, wd("start sinking", 66), 1.3)
    label(ctx, "NOW... YOU", 960, 140, seg(T, ts(66) + .2, ts(66) + .7), 36)

@pshot(67, "cut")
def s67(ctx, t, T):
    hud(ctx, T, "WHY MACHINES FAIL", "CRUSH DEPTHS", seg(T, ts(67), ts(67) + .6))
    items = [("DIVER", 330, 140), ("MILITARY SUB", 600, 300), ("RESEARCH SUB", 4500, 470), ("TRIESTE-CLASS", 11000, 640)]
    for k, (n, dmax, x) in enumerate(items):
        x = 360 + k * 380; h = 640 * (dmax / 11000) ** .5
        a = smooth(seg(T, ts(67) + .5 + k * .8, ts(67) + 1.1 + k * .8))
        rrect(ctx, x - 50, 220, 100, h * a, 8); fill(ctx, ("#E8735A", "#E0A938", "#3FA7A0", "#7FE3FF")[k], .8)
        text(ctx, n, x, 900, 26, "#FFFFFF", "cond", bold=True, align="center", a=a)
        text(ctx, f"{dmax:,} m", x, 220 + h * a + 34, 24, "#E6F6FF", "mono", align="center", a=a)
        if k < 3 and a >= 1: xmark(ctx, x, 220 + h + 70, 22, seg(T, ts(67) + 1.3 + k * .8, ts(67) + 1.7 + k * .8))

c68 = Cam([(0, 960, 540, 1.0, 0), (5, 960, 560, 1.08, 0)], hand=3)
@pshot(68, "cut")
def s68(ctx, t, T):
    d = lerp(5, 200, seg(T, ts(68), te(68)))
    deep(ctx, T, d)
    wt.caustics(ctx, T, 0, 400, .08)
    diver_p(ctx, 960, 760 + 10 * math.sin(T), .9, T, "diver", 1, "happy", dict(r=paddle(T), l=paddle(T, 1)), look=(.4, .6), lean=12, shadow=False)
    wt.bubbles(ctx, 990, 480, T, ts(68), 9, 3)
    gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "SUNLIGHT ZONE  ·  0–200 m", 960, 180, seg(T, wd("Sunlight Zone", 68) - .1, wd("Sunlight Zone", 68) + .4), 36, "#7FE3FF")

@pshot(69, "cut")
def s69(ctx, t, T):
    deep(ctx, T, 60)
    wt.caustics(ctx, T, 0, 500, .1)
    wt.seabed(ctx, T, 900, "reef")
    for i in range(30):
        x = hash1(i, 71) * W; y = 150 + hash1(i, 72) * 600; ell(ctx, x + 20 * math.sin(T + i), y, 3, 3); fill(ctx, "#B8F0C8", .6)
    sx = kf(T, [(ts(69), -400), (te(69), 2300)])
    wt.school(ctx, sx, 360, T, 22, 4, .55)
    if T > wd("dolphins", 69) - .5: wt.creature(ctx, "dolphin", kf(T, [(wd("dolphins", 69) - .5, 2300), (te(69), 300)]), 560, .9, T, flip=True)
    if T > wd("sharks", 69) - .4: wt.creature(ctx, "shark", kf(T, [(wd("sharks", 69) - .4, -500), (te(69) + 1.5, 1600)]), 760, .9, T, speed=2.2)
    label(ctx, "PLANKTON  ·  REEFS · TUNA · DOLPHINS · SHARKS", 960, 140, seg(T, wd("microscopic plants", 69), wd("microscopic plants", 69) + .5), 30)

@pshot(70, "cut")
def s70(ctx, t, T):
    deep(ctx, T, 30); wt.caustics(ctx, T, 0, 600, .1)
    diver_p(ctx, 960, 760 + 16 * math.sin(T * .8), 1.1, T, "diver", 1, "happy", dict(r=paddle(T * .6, 0, 30), l=paddle(T * .6, 1, 30)), look=(.3, -.2 + nod(T, [ts(70) + .4])), lean=10 * math.sin(T * .6), shadow=False)
    wt.bubbles(ctx, 1000, 440, T, ts(70), 8, 5)

@pshot(71, "cut")
def s71(ctx, t, T):
    deep(ctx, T, 20)
    sq = smooth(seg(T, wd("squeezing their lungs", 71) - .3, wd("squeezing their lungs", 71) + .6))
    ear = smooth(seg(T, wd("eardrums", 71) - .3, wd("eardrums", 71) + .3))
    diver_p(ctx, 760, 820, 1.4, T, "diver", 1, "worried" if sq < .5 else "tired", dict(r="head", l="chest") if ear > .5 else dict(r="chest"), look=(.4, 0), shadow=False)
    for i in range(10):
        a = i / 10 * TAU; r0 = 420 - 60 * math.sin(T * 3 + i); arrow(ctx, [(760 + r0 * math.cos(a), 480 + r0 * math.sin(a) * .8), (760 + 230 * math.cos(a), 480 + 230 * math.sin(a) * .8)], "#7FE3FF", 7, .8, seed=i)
    rrect(ctx, 1300, 300, 420, 360, 16); fill(ctx, "#05101A", .6)
    for sgn in (-1, 1):                                   # lungs icon squeezing
        ell(ctx, 1510 + sgn * 70, 470, 60 * (1 - .3 * sq), 110 * (1 - .2 * sq)); fs(ctx, "#E8735A", "#FFFFFF", 3)
    text(ctx, "20 m: 3 ATM", 1510, 630, 32, "#FFFFFF", "cond", bold=True, align="center")
    gauge(ctx, 20)

@pshot(72, "cut")
def s72(ctx, t, T):
    u = seg(T, ts(72), te(72)); d = lerp(150, 260, u)
    top, bot = water_at(d); ctx.set_source(lin(0, 0, 0, H, [(0, top, 1), (1, bot, 1)])); ctx.paint()
    for i in range(6):
        off = seg(T, ts(72) + .3 + i * .35, ts(72) + .5 + i * .35)
        X.beam(ctx, 200 + i * 300, -40, 90 + (i - 3) * 3, 5, 1400, c="#E8FBFF", a=.45 * (1 - off), t=T, seed=i)
    X.snow(ctx, T, 120, seed=103, layer_z=.7, a=.45, fall=-40)
    diver_p(ctx, 960, kf(T, [(ts(72), 500), (te(72), 900)]), .8, T, "diver", 1, "worried" if T < wd("changes fast", 72) else "shock", dict(r=paddle(T * 1.4), l=paddle(T * 1.4, 1)), look=(0, -1), shadow=False)
    gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "THE WORLD CHANGES FAST", 960, 160, seg(T, wd("changes fast", 72) - .2, wd("changes fast", 72) + .3), 34)

@pshot(73, "cut")
def s73(ctx, t, T):
    d = lerp(200, 1000, seg(T, ts(73), te(73))); deep(ctx, T, d, rays=False)
    gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "TWILIGHT ZONE  ·  200–1,000 m", 960, 520, seg(T, wd("Twilight Zone", 73) - .1, wd("Twilight Zone", 73) + .4), 44, "#5AA8D8")

@pshot(74, "cut")
def s74(ctx, t, T):
    k = seg(T, ts(74), te(74)); deep(ctx, T, lerp(300, 600, k), rays=False)
    ctx.set_source(rad(960, 300, 50, 1100, [(0, "#9FD8F0", .25 * (1 - k)), (1, "#9FD8F0", 0)])); ctx.paint()
    label(ctx, "COLD · DIM · BLUE", 960, 520, seg(T, wd("cold, dim blue haze", 74) - .2, wd("cold, dim blue haze", 74) + .4), 40, "#BFE3EE")

@pshot(75, "cut")
def s75(ctx, t, T):
    deep(ctx, T, 500, rays=False)
    wl = smooth(seg(T, wd("for plants to grow", 75) - .2, wd("for plants to grow", 75) + .8))
    ctx.save(); ctx.translate(700, 520); ctx.rotate(.8 * wl); icon(ctx, "plant", 0, 0, 2.2, T, a=1 - .5 * wl); ctx.restore()
    xmark(ctx, 700, 520, 140, seg(T, wd("for plants to grow", 75) + .3, wd("for plants to grow", 75) + .8))
    f = seg(T, wd("fresh food", 75) - .2, wd("fresh food", 75) + .4)
    label(ctx, "NO PLANTS = NO FRESH FOOD", 1300, 540, f, 36, "#FF8A7A")

@pshot(76, "cut")
def s76(ctx, t, T):
    deep(ctx, T, 650, rays=False, snow_n=60)
    lanternfish_school(ctx, T, 700, 420, 18, 4)
    ch = seg(T, wd("eats its neighbor", 76) - .2, wd("eats its neighbor", 76) + 1.0)
    if 0 < ch < 1:
        x = lerp(1500, 900, smooth(ch)); wt.creature(ctx, "fish", x, 600, 1.4, T, flip=True, jaw=there_and_back(seg(ch, .6, 1)))
    snow_u = seg(T, wd("waits for dead flakes", 76) - .5, te(76))
    X.snow(ctx, T, int(80 + 260 * snow_u), seed=107, layer_z=1.0, a=.7, fall=40)
    X.snow(ctx, T, int(30 * snow_u), seed=108, layer_z=2.0, a=.35, fall=70)
    label(ctx, "MARINE SNOW", 960, 160, seg(T, wd("marine snow", 76) - .1, wd("marine snow", 76) + .4), 44, "#E6F6FF", sub="DEAD SKIN · SCALES · WASTE")

@pshot(77, "cut")
def s77(ctx, t, T):
    deep(ctx, T, 332, rays=False)
    y = 560; k = smooth(seg(T, ts(77) + .1, ts(77) + .8))
    dashes(ctx, [(0, y), (W, y)], "#FFFFFF", 4, k)
    label(ctx, "332 m  —  DEEPEST SCUBA DIVE EVER", 960, y - 40, k, 34, "#FFFFFF")
    diver_p(ctx, 760, y - 20 + 8 * math.sin(T), 1.0, T, "diver", 1, "worried", dict(r=paddle(T * .8), l=paddle(T * .8, 1)), look=(.2, .8), shadow=False)
    gauge(ctx, 332); depth_strip(ctx, 332)

@pshot(78, "cut")
def s78(ctx, t, T):
    deep(ctx, T, 340, rays=False)
    y = 560; red = smooth(seg(T, wd("one meter deeper", 78) - .2, wd("one meter deeper", 78) + .4))
    ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, mix("#FFFFFF", "#FF4A3A", red), 6)
    fade = smooth(seg(T, wd("runs out of answers", 78) - .6, wd("runs out of answers", 78) + .4))
    diver_p(ctx, 760, y - 20, 1.0, T, "diver", 1, "shock", look=(0, .8), a=1 - .85 * fade, shadow=False)
    if T > wd("rigid metal hull", 78) - .3:
        sy = kf(T, [(wd("rigid metal hull", 78) - .3, 300), (te(78), 820, "io")]); trieste(ctx, 1260, sy, .3, T)
    label(ctx, "BEYOND THIS: ONLY A RIGID METAL HULL", 960, 180, seg(T, wd("rigid metal hull", 78), wd("rigid metal hull", 78) + .5), 32, "#FF8A7A")

@pshot(79, "cut")
def s79(ctx, t, T):
    d = lerp(400, 950, seg(T, ts(79), te(79))); deep(ctx, T, d, rays=False)
    X.snow(ctx, T, 60, seed=109, layer_z=1.4, a=.4, fall=600)
    gauge(ctx, d); depth_strip(ctx, d)

@pshot(80, "cut")
def s80(ctx, t, T):
    deep(ctx, T, 1000, rays=False); gauge(ctx, 1000); depth_strip(ctx, 1000)
    bignum(ctx, "1,000 m", 960, 560, seg(T, ts(80) + .1, ts(80) + .5), 130)

@pshot(81, "cut")
def s81(ctx, t, T):
    deep(ctx, T, 1000, rays=False, snow_n=60)
    k = seg(T, ts(81), te(81))
    X.beam(ctx, 960, -60, 90, 6, 900, c="#9FD8F0", a=.35 * (1 - smooth(seg(k, .2, .8))), t=T)
    label(ctx, "THE LAST LIGHT", 960, 520, seg(T, ts(81) + .2, ts(81) + .7), 40)

@pshot(82, "cut")
def s82(ctx, t, T):
    ctx.set_source_rgb(.0, .01, .02); ctx.paint(); X.snow(ctx, T, 50, seed=111, layer_z=.6, a=.25, fall=-10)
    for k, (kind, p) in enumerate((("sun", "no sunrise"), ("clock", "no noon"), ("season", "no seasons"))):
        on = seg(T, wd(p, 82) - .3, wd(p, 82)); off = seg(T, wd(p, 82) + .2, wd(p, 82) + .9)
        a = smooth(on) * (1 - .35 * smooth(off))
        icon(ctx, kind, 560 + k * 400, 480, 1.6, T * 2, a=a); xmark(ctx, 560 + k * 400, 480, 90, off)
        text(ctx, p.upper(), 560 + k * 400, 680, 32, "#FFFFFF", "cond", bold=True, align="center", a=smooth(on))
    label(ctx, "~10 KM MORE TO THE FLOOR", 960, 180, seg(T, wd("nearly ten kilometers", 82) - .2, wd("nearly ten kilometers", 82) + .4), 30)

@pshot(83, "cut")
def s83(ctx, t, T):
    ctx.set_source_rgb(0, 0, .005); ctx.paint()
    lit(ctx, 960, 540, 300, .25); X.snow(ctx, T, 80, seed=113, layer_z=1.0, a=.5, fall=-20, light=(960, 540, 0, 1, 180, 300))
    label(ctx, "PERMANENT BLACK", 960, 840, seg(T, ts(83) + .3, ts(83) + .9), 36, "#9AA4AA")

@pshot(84, "cut")
def s84(ctx, t, T):
    d = lerp(1000, 4000, seg(T, ts(84), te(84))); deep(ctx, T, d, rays=False, glints=.8)
    gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "MIDNIGHT ZONE  ·  1,000–4,000 m", 960, 520, seg(T, wd("Midnight Zone", 84) - .1, wd("Midnight Zone", 84) + .4), 44, "#8A7AE8")

@pshot(85, "cut")
def s85(ctx, t, T):
    deep(ctx, T, 3682, rays=False, glints=.5); depth_strip(ctx, 3682)
    k = smooth(seg(T, wd("three thousand six hundred and eighty-two", 85) - .3, wd("three thousand six hundred and eighty-two", 85) + .4))
    dashes(ctx, [(0, 600), (1760, 600)], wt.AMBER, 4, k)
    bignum(ctx, "3,682 m", 960, 520, k, 100, sub="AVERAGE DEPTH OF ALL OCEANS")

@pshot(86, "cut")
def s86(ctx, t, T):
    deep(ctx, T, 3000, rays=False)
    icon(ctx, "thermo", 960, 470, 2.6, T)
    fr = smooth(seg(T, wd("just above freezing", 86) - .3, wd("just above freezing", 86) + .5))
    ctx.set_source(rad(960, 470, 50, 500, [(0, "#DFF3FF", .3 * fr), (1, "#DFF3FF", 0)])); ctx.paint()
    label(ctx, "JUST ABOVE FREEZING  (~2–4 °C)", 960, 820, fr, 36, "#DFF3FF")

@pshot(87, "cut")
def s87(ctx, t, T):
    deep(ctx, T, 2000, rays=False, glints=1.0)
    for i in range(3):
        x = 300 + i * 600 + 60 * math.sin(T * .4 + i); y = 500 + 120 * math.sin(T * .3 + i * 2)
        ell(ctx, x, y, 140, 40); fill(ctx, "#000000", .5); glow(ctx, x + 100, y - 10, 20, "#9AF7FF", .5 + .5 * math.sin(T * 3 + i))
    label(ctx, "LIFE STILL HUNTS", 960, 180, seg(T, wd("life finds a way", 87), wd("life finds a way", 87) + .5), 36)

c88 = Cam([(0, 960, 540, 1.0, 0)], hand=3)
@pshot(88, "cut")
def s88(ctx, t, T):
    deep(ctx, T, 2500, rays=False, glints=.6)
    a1, a2, a3 = wd("giant squid", 88), wd("sperm whales", 88), wd("anglerfish", 88)
    if T < a2 + .6:
        squid(ctx, kf(T, [(a1 - .2, 1500), (a2 + .6, 800)]), 520, 1.3, T, flip=True)
        label(ctx, "GIANT SQUID", 960, 160, seg(T, a1, a1 + .4), 36)
    if a2 - .2 < T < a3 + .2:
        wt.creature(ctx, "whale", kf(T, [(a2 - .2, 1700), (a3 + .2, 700)]), kf(T, [(a2 - .2, 200), (a3 + .2, 520)]), 1.4, T, angle=18, flip=True, speed=1.6)
        label(ctx, "SPERM WHALE · ONE BREATH", 960, 160, seg(T, a2, a2 + .4), 36)
    if T > a3 - .2:
        ctx.set_source_rgba(0, 0, .01, .6 * smooth(seg(T, a3 - .2, a3 + .4))); ctx.paint()
        angler(ctx, 960, 560, 2.2, T)
        label(ctx, "ANGLERFISH", 960, 160, seg(T, a3, a3 + .4), 36, "#9AF7FF")

@pshot(89, "cut")
def s89(ctx, t, T):
    deep(ctx, T, 4000, rays=False); gauge(ctx, 4000); depth_strip(ctx, 4000)
    bignum(ctx, "BOTTOM?", 960, 560, seg(T, wd("close to the bottom", 89) - .2, wd("close to the bottom", 89) + .3), 110, "#FFFFFF")

@pshot(90, "cut")
def s90(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#0B3550", 1), (1, "#000204", 1)])); ctx.paint()
    x0, y0, y1 = 660, 120, 960
    rrect(ctx, x0, y0, 600, y1 - y0, 12); stroke(ctx, "#E6F6FF", 3, .6)
    f = 4000 / 10935; ctx.rectangle(x0, y0, 600, (y1 - y0) * f); fill(ctx, "#5AA8D8", .4)
    ym = y0 + (y1 - y0) * f; ctx.move_to(x0 - 40, ym); ctx.line_to(x0 + 640, ym); stroke(ctx, wt.AMBER, 5)
    text(ctx, "4,000 m — YOU ARE HERE", x0 + 660, ym + 10, 30, wt.AMBER, "cond", bold=True)
    text(ctx, "10,935 m — THE BOTTOM", x0 + 660, y1 + 10, 30, "#FF8A7A", "cond", bold=True)
    label(ctx, "NOT EVEN HALFWAY", 960, 560, seg(T, wd("halfway", 90) - .2, wd("halfway", 90) + .3), 48, "#FFFFFF")

@pshot(91, "cut")
def s91(ctx, t, T):
    floor(ctx, T, 640, "grey", cam_x=(T - ts(91)) * 50, depth=.4)
    for i in range(6):
        x = (300 + i * 320 - (T - ts(91)) * 50) % 2200 - 100
        ctx.move_to(x, 660); ctx.curve_to(x + 10, 600, x - 6, 560, x + 4, 520 + 8 * math.sin(T + i)); stroke(ctx, "#C9A8F0", 4, .7)
    gauge(ctx, 5000); depth_strip(ctx, 5000)
    label(ctx, "ABYSSAL ZONE  ·  4,000–6,000 m", 960, 300, seg(T, wd("Abyssal Zone", 91) - .1, wd("Abyssal Zone", 91) + .4), 40, "#B8AE96", sub="A SILENT DESERT OF GREY MUD")

c92 = Cam([(0, 700, 540, 1.0, 0), (10, 1100, 640, 1.08, 0, "io")], hand=2)
@pshot(92, "cut")
def s92(ctx, t, T):
    X.abyss_bg(ctx, T, depth=.7, seed=121, tint=ABYSS)
    c92.apply(ctx, t, 1)
    poly(ctx, [(-200, 600), (900, 620), (980, 700), (1060, 1300), (-200, 1300)]); ctx.set_source(lin(0, 600, 0, 1300, [(0, "#8A8A86", 1), (1, "#2A2A28", 1)])); ctx.fill()
    poly(ctx, [(1500, 640), (2400, 620), (2400, 1300), (1400, 1300), (1460, 760)]); ctx.set_source(lin(0, 600, 0, 1300, [(0, "#7A7A76", 1), (1, "#222220", 1)])); ctx.fill()
    reset(ctx)
    gauge(ctx, 6000 if T > wd("six thousand meters", 92) else 5600)
    label(ctx, "HADAL ZONE  ·  6,000 m +", 960, 220, seg(T, wd("Hadal Zone", 92) - .1, wd("Hadal Zone", 92) + .4), 44, "#FF8A7A", sub="NAMED AFTER HADES, GREEK GOD OF THE UNDERWORLD")

@pshot(93, "cut")
def s93(ctx, t, T):
    hud(ctx, T, "THE HADAL ZONE", None, 1)
    k1 = seg(T, wd("Less than two percent", 93) - .2, wd("Less than two percent", 93) + 1.0)
    wt.donut(ctx, 560, 520, 200, .02, "<2%", smooth(k1), sub="OF THE SEAFLOOR AREA")
    k2 = smooth(seg(T, wd("forty-five percent", 93) - .3, wd("forty-five percent", 93) + .8))
    rrect(ctx, 1100, 260, 140, 560, 10); stroke(ctx, "#E6F6FF", 3, .6)
    ctx.rectangle(1100, 820 - 560 * .45 * k2, 140, 560 * .45 * k2); fill(ctx, "#FF8A7A", .85)
    text(ctx, "45%", 1320, 820 - 560 * .45 * k2 / 2, 80, "#FF8A7A", "display", a=k2)
    text(ctx, "OF THE OCEAN'S DEPTH RANGE", 1170, 880, 26, "#E6F6FF", "cond", bold=True, align="center", a=k2)

# ---- sound
film.bed("surface", ts(66), ts(67), .6)
film.bed("underwater", ts(68), ts(94), .55)
film.bed("drone", ts(79), ts(94), .35)
film.cue(wd("start sinking", 66), "splash", gain=.8).cue(wd("start sinking", 66) + .2, "bubbles", gain=.5)
for k in range(3): film.cue(ts(67) + 1.3 + k * .8, "glitch", gain=.3)
film.cue(ts(68) + .2, "bubbles", gain=.4)
film.cue(wd("dolphins", 69), "swish", gain=.3).cue(wd("sharks", 69), "whoosh", gain=.35)
film.cue(wd("squeezing their lungs", 71), "heartbeat", gain=.5)
for i in range(6): film.cue(ts(72) + .3 + i * .35, "tick", gain=.25)
film.cue(wd("Twilight Zone", 73), "sonar", gain=.35)
film.cue(wd("marine snow", 76), "bell", gain=.25)
film.cue(ts(77) + .2, "heartbeat", gain=.6)
film.cue(wd("runs out of answers", 78), "boom", weight=1.0, gain=.5)
film.cue(ts(79), "whoosh", dur=2.0, gain=.35).cue(ts(80) + .1, "lock", gain=.5)
film.cue(wd("no sunrise", 82), "pop", gain=.3).cue(wd("no noon", 82), "pop", gain=.3).cue(wd("no seasons", 82), "pop", gain=.3)
film.cue(wd("Midnight Zone", 84), "sonar", gain=.4)
film.cue(wd("three thousand six hundred and eighty-two", 85), "data", dur=1.0, gain=.35)
film.cue(wd("giant squid", 88), "whoosh", gain=.35).cue(wd("sperm whales", 88), "boom", weight=.8, gain=.4).cue(wd("anglerfish", 88), "ding", gain=.3)
film.cue(wd("halfway", 90), "impact", weight=1.0, gain=.5)
film.cue(wd("Hadal Zone", 92), "boom", weight=1.4, gain=.6)
film.cue(wd("Less than two percent", 93), "data", dur=1.0, gain=.35).cue(wd("forty-five percent", 93), "data", dur=1.0, gain=.35)
