"""Shots 137-176: life at the bottom."""
from kit2 import *
from act06 import deep, gauge, depth_strip

def wd(p, i): return w(p, ts(i) - .3)

@pshot(137, "fade", .3)
def s137(ctx, t, T):
    deep(ctx, T, 40)
    wt.creature(ctx, "shark", kf(T, [(ts(137), -600), (te(137), 1300)]), 560, 2.4, T, speed=1.8)
    label(ctx, "MEGALODON?", 960, 160, seg(T, wd("Megalodon", 137) - .1, wd("Megalodon", 137) + .3), 44)
    xmark(ctx, 1500, 260, 70, seg(T, wd("Megalodon", 137) + .5, wd("Megalodon", 137) + 1.0))

@pshot(138, "cut")
def s138(ctx, t, T):
    deep(ctx, T, 20); wt.caustics(ctx, T, 0, 500, .1)
    wt.creature(ctx, "whale", kf(T, [(ts(138), 1500), (te(138), 900)]), 360, 1.2, T, flip=True, speed=1.4)
    wt.creature(ctx, "shark", kf(T, [(ts(138), 200), (te(138), 700, "out")]), 620, 2.0, T, jaw=.5 * smooth(seg(T, wd("warm-water whales", 138), wd("warm-water whales", 138) + .6)), speed=2.0)
    bignum(ctx, "EXTINCT ~3.6 MILLION YEARS", 960, 920 - 60, seg(T, wd("three point six million", 138) - .2, wd("three point six million", 138) + .4), 52, "#FF8A7A")

@pshot(139, "cut")
def s139(ctx, t, T):
    deep(ctx, T, 8000, rays=False)
    fr = smooth(seg(T, wd("freeze", 139) - .2, wd("starve", 139) + .6))
    wt.creature(ctx, "shark", 960, 540, 2.2, T, mode="sil", speed=.6 * (1 - fr), amp=1 - fr, a=1 - .7 * fr)
    ctx.set_source(rad(960, 540, 100, 700, [(0, "#DFF3FF", .25 * fr), (1, "#DFF3FF", 0)])); ctx.paint()
    label(ctx, "WOULD FREEZE AND STARVE", 960, 860, seg(T, wd("freeze", 139) - .2, wd("freeze", 139) + .3), 34, "#DFF3FF")

@pshot(140, "cut")
def s140(ctx, t, T):
    deep(ctx, T, 8000, rays=False)
    g = smooth(seg(T, ts(140) + .3, te(140)))
    glow(ctx, 960, 540, 60 + 160 * g, "#F7C9CF", .5 * g)
    label(ctx, "IT BREAKS THE RULES", 960, 860, seg(T, wd("breaks the rules", 140) - .1, wd("breaks the rules", 140) + .4), 36)

@pshot(141, "cut")
def s141(ctx, t, T):
    d = lerp(6500, 8000, smooth(seg(T, ts(141), te(141) - 1)))
    deep(ctx, T, d, rays=False); gauge(ctx, d); depth_strip(ctx, d)
    bignum(ctx, "8,000 m", 960, 520, seg(T, ts(141) + .3, ts(141) + .7), 120, sub="26,000+ FEET")

def snail_scene(ctx, T, x, y, s, xray=0.0, lights=True):
    floor(ctx, T, 860, "ivory")
    if lights: lit(ctx, x, y + 60, 650, .55)
    snailfish(ctx, x, y, s, T, xray=xray)

@pshot(142, "cut")
def s142(ctx, t, T):
    x = kf(T, [(ts(142), 1700), (te(142), 980, "out")])
    snail_scene(ctx, T, x, 520, 1.3)
    label(ctx, "SMALL · PALE · PINK", 960, 160, seg(T, wd("pale pink fish", 142) - .2, wd("pale pink fish", 142) + .3), 34, "#F7C9CF")

c143 = Cam([(0, 960, 540, 1.6, 0)], hand=2)
@pshot(143, "cut")
def s143(ctx, t, T):
    c143.apply(ctx, t); snail_scene(ctx, T, 960, 540, 1.3); reset(ctx)
    wt.callout(ctx, (1080, 470), (1400, 260), "NO SCALES", None, seg(T, ts(143), ts(143) + .6), "#FFFFFF", 36)

@pshot(144, "cut")
def s144(ctx, t, T):
    c143.apply(ctx, t); snail_scene(ctx, T, 960, 540, 1.3, xray=smooth(seg(T, wd("see its liver", 144) - .4, wd("see its liver", 144) + .3))); reset(ctx)
    label(ctx, "SEE-THROUGH SKIN", 960, 160, seg(T, wd("so clear", 144) - .1, wd("so clear", 144) + .4), 34)

@pshot(145, "cut")
def s145(ctx, t, T):
    floor(ctx, T, 860, "ivory"); lit(ctx, 960, 600, 650, .55)
    ctx.save(); ctx.translate(960, 540); ctx.scale(1 + .04 * math.sin(T * 5), 1 - .04 * math.sin(T * 5)); snailfish(ctx, 0, 0, 1.5, T); ctx.restore()
    label(ctx, "SOFT, ALMOST GELATINOUS", 960, 160, seg(T, wd("gelatinous", 145) - .3, wd("gelatinous", 145) + .3), 34)

@pshot(146, "cut")
def s146(ctx, t, T):
    hud(ctx, T, "SPECIES FILE", None, 1)
    ctx.save(); ctx.translate(560, 520); snailfish(ctx, 0, 0, 1.4, T); ctx.restore()
    u = seg(T, wd("Pseudoliparis swirei", 146) - .2, wd("Pseudoliparis swirei", 146) + 1.2)
    text(ctx, typed("Pseudoliparis swirei", u), 1000, 480, 64, "#FFFFFF", "serif", italic=True)
    text(ctx, "THE MARIANA SNAILFISH", 1000, 560, 40, wt.AMBER, "cond", bold=True, track=.14, a=smooth(seg(T, wd("Mariana snailfish", 146) - .1, wd("Mariana snailfish", 146) + .4)))

@pshot(147, "cut")
def s147(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#0A2E48", 1), (1, "#01060C", 1)])); ctx.paint()
    top, bot = 120, 960; f = lambda ft: top + (bot - top) * (ft - 24000) / (36000 - 24000)
    for ft in range(24000, 36001, 2000):
        y = f(ft); ctx.move_to(200, y); ctx.line_to(230, y); stroke(ctx, "#E6F6FF", 3, .6); text(ctx, f"{ft:,} FT", 240, y + 8, 22, "#E6F6FF", "mono", a=.7)
    k1 = smooth(seg(T, wd("twenty-seven thousand four hundred and sixty", 147) - .3, wd("twenty-seven thousand four hundred and sixty", 147) + .5))
    y1 = f(27460); snailfish(ctx, 1000, y1, .6, T, a=k1); dashes(ctx, [(420, y1), (1700, y1)], "#F7C9CF", 3, k1)
    label(ctx, "DEEPEST FISH RECOVERED  ·  27,460 FT", 1300, y1 - 50, k1, 28, "#F7C9CF")
    k2 = smooth(seg(T, wd("twenty-seven thousand nine hundred foot wall", 147) - .3, wd("twenty-seven thousand nine hundred foot wall", 147) + .5))
    y2 = f(27900); ctx.rectangle(420, y2, 1300 * k2, bot - y2); fill(ctx, "#FF5A4A", .18); ctx.move_to(420, y2); ctx.line_to(420 + 1300 * k2, y2); stroke(ctx, "#FF5A4A", 6)
    label(ctx, "~27,900 FT: LIMIT FOR ANY BONY FISH", 1100, y2 + 70, k2, 30, "#FF8A7A")

@pshot(148, "cut")
def s148(ctx, t, T):
    hud(ctx, T, None, None, 1)
    ctx.save(); ctx.translate(520, 520); snailfish(ctx, 0, 0, 1.1, T); ctx.restore()
    text(ctx, "VS", 960, 560, 90, "#FFFFFF", "display", align="center")
    cr = smooth(seg(T, wd("shatter a warship", 148) - .3, wd("shatter a warship", 148) + .5))
    nuke_sub(ctx, 1440, 520, .55, cr, T)
    label(ctx, "FRAGILE?", 520, 300, seg(T, wd("fragile enough", 148) - .2, wd("fragile enough", 148) + .3), 34, "#F7C9CF")

@pshot(149, "cut")
def s149(ctx, t, T):
    deep(ctx, T, 8000, rays=False); lit(ctx, 960, 560, 600, .4)
    for i in range(8):
        y = 200 + i * 90; ctx.move_to(0, y)
        for x in range(0, W + 30, 30): ctx.line_to(x, y + 20 * math.sin(x * .006 - T * 1.5 + i))
        stroke(ctx, "#7FE3FF", 2, .3)
    ctx.save(); ctx.translate(960, 540 + 20 * math.sin(T * 1.5)); ctx.rotate(.1 * math.sin(T * 1.5)); snailfish(ctx, 0, 0, 1.4, T); ctx.restore()
    label(ctx, "IT BENDS WITH THE OCEAN", 960, 160, seg(T, wd("bends with it", 149) - .2, wd("bends with it", 149) + .3), 34)

@pshot(150, "cut")
def s150(ctx, t, T):
    hud(ctx, T, "SURFACE FISH", "AIR-FILLED SWIM BLADDER", 1)
    wt.creature(ctx, "fish", 960, 540, 3.0, T, mode="blueprint", speed=2)
    k = smooth(seg(T, wd("swim bladders", 150) - .3, wd("swim bladders", 150) + .4))
    ell(ctx, 940, 530, 120 * k, 40 * k + .1); fill(ctx, "#FFD45A", .6); ell(ctx, 940, 530, 120 * k, 40 * k + .1); stroke(ctx, "#FFD45A", 3)
    label(ctx, "SWIM BLADDER (AIR)", 960, 820, k, 30, "#FFD45A")

@pshot(151, "cut")
def s151(ctx, t, T):
    hud(ctx, T, "AT 8,000 m", None, 1)
    col = smooth(seg(T, wd("collapse in an instant", 151) - .2, wd("collapse in an instant", 151) + .2))
    wt.creature(ctx, "fish", 600, 540, 2.2, T, mode="blueprint", speed=2)
    ell(ctx, 590, 535, 90 * (1 - .9 * col) + 1, 30 * (1 - .9 * col) + 1); fill(ctx, "#FF5A4A", .6)
    xmark(ctx, 600, 540, 120, seg(T, wd("collapse in an instant", 151) + .2, wd("collapse in an instant", 151) + .6))
    k = smooth(seg(T, wd("doesn't have one", 151) - .3, wd("doesn't have one", 151) + .3))
    ctx.save(); ctx.translate(1350, 540); snailfish(ctx, 0, 0, 1.2, T, a=k); ctx.restore()
    label(ctx, "SNAILFISH: NO BLADDER", 1350, 760, k, 30, "#6CCB5F")

@pshot(152, "cut")
def s152(ctx, t, T):
    hud(ctx, T, "SKULL NOT FULLY FUSED", "BONE FLEXES INSTEAD OF SNAPPING", 1)
    fl = 12 * math.sin(T * 3)
    for k, (x0, y0, x1, y1) in enumerate(((760, 420, 940, 400 + fl), (980, 400 - fl, 1160, 420), (760, 640, 940, 660 - fl), (980, 660 + fl, 1160, 640))):
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 60, y0 - 60, x1 - 60, y1 - 60, x1, y1); stroke(ctx, "#E6F6FF", 10)
    for y in (410, 650): ell(ctx, 960, y, 12, 12); stroke(ctx, "#FFD45A", 4)
    ell(ctx, 960, 530, 200, 160); stroke(ctx, "#7FE3FF", 3, .4)

@pshot(153, "cut")
def s153(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#3A1A2A", 1), (1, "#0A0408", 1)])); ctx.paint()
    z = kf(T, [(ts(153), 1.0), (te(153), 1.25, "io")])
    for i in range(40):
        x = 960 + (hash1(i, 1) - .5) * 1500 * z; y = 540 + (hash1(i, 2) - .5) * 800 * z
        ell(ctx, x, y, 40 * z, 40 * z); fill(ctx, "#B0505E", .25)
    k = smooth(seg(T, wd("T M A O", 153) - .3, wd("T M A O", 153) + .4))
    for i in range(16):
        x = 960 + 420 * math.cos(i / 16 * TAU + T * .2); y = 540 + 260 * math.sin(i / 16 * TAU + T * .2)
        glow(ctx, x, y, 30, "#9AF7FF", .6 * k); ell(ctx, x, y, 10, 10); fill(ctx, "#E6FFFF", k)
    bignum(ctx, "TMAO", 960, 580, k, 120, "#9AF7FF", sub="A PROTEIN-STABILISING MOLECULE")

@pshot(154, "cut")
def s154(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#2A1A2A", 1), (1, "#0A0408", 1)])); ctx.paint()
    pts = [(700, 540), (780, 420), (880, 600), (980, 430), (1080, 620), (1180, 460), (1240, 560)]
    sq = smooth(seg(T, wd("twisting them out of shape", 154) - .3, wd("twisting them out of shape", 154) + .6))
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; stroke(ctx, "#F7C9CF", 14)
    sc = smooth(seg(T, wd("microscopic scaffolding", 154) - .3, wd("microscopic scaffolding", 154) + .6))
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; ctx.move_to(x0, y0); ctx.line_to(x1, y0 + 160); ctx.move_to(x1, y1); ctx.line_to(x0, y1 - 160); stroke(ctx, "#9AF7FF", 3, .7 * sc)
    for i in range(10):
        a = i / 10 * TAU; r0 = 520 - 40 * math.sin(T * 3 + i); arrow(ctx, [(960 + r0 * math.cos(a), 540 + r0 * math.sin(a) * .7), (960 + 360 * math.cos(a), 540 + 360 * math.sin(a) * .7)], "#FF8A7A", 7, sq, seed=i)
    label(ctx, "PROTEIN HELD IN SHAPE", 960, 880, sc, 30, "#9AF7FF")

@pshot(155, "cut")
def s155(ctx, t, T):
    u = seg(T, ts(155), te(155))
    up = smooth(seg(u, 0, .4)); melt = smooth(seg(T, wd("loses form", 155) - .3, wd("fragile mass", 155) + .3))
    top, bot = mix("#03101C", "#7EC4E0", up), mix("#000308", "#3FA2CF", up)
    ctx.set_source(lin(0, 0, 0, H, [(0, top, 1), (1, bot, 1)])); ctx.paint()
    snailfish(ctx, 960, lerp(700, 520, up), 1.4, T * (1 - melt), melt=melt)
    label(ctx, "BROUGHT TO THE SURFACE", 960, 160, seg(T, ts(155) + .3, ts(155) + .8), 32)

@pshot(156, "fade", .4)
def s156(ctx, t, T):
    d = lerp(8000, 9000, seg(T, ts(156), te(156))); deep(ctx, T, d, rays=False); gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "NOT THE BOTTOM", 960, 520, seg(T, ts(156) + .5, ts(156) + 1.0), 44)

@pshot(157, "cut")
def s157(ctx, t, T):
    d = lerp(9000, 10200, seg(T, ts(157), te(157))); deep(ctx, T, d, rays=False); gauge(ctx, d); depth_strip(ctx, d)
    turn = smooth(seg(T, wd("biological ceiling", 157) - .6, wd("biological ceiling", 157) + .4))
    snailfish(ctx, kf(T, [(ts(157), 700), (te(157), 1000)]), 380 - 60 * turn, .8, T, flip=turn > .5)
    dashes(ctx, [(0, 460), (1760, 460)], "#FF5A4A", 4, turn)
    label(ctx, "SNAILFISH CEILING", 960, 520, turn, 30, "#FF8A7A")

@pshot(158, "cut")
def s158(ctx, t, T):
    deep(ctx, T, 10500, rays=False)
    g = smooth(seg(T, ts(158), te(158)))
    ctx.set_source_rgba(.25, .45, .2, .18 * g); ctx.paint()
    label(ctx, "CHEMISTRY TURNS HOSTILE", 960, 540, seg(T, wd("chemistry itself turns hostile", 158) - .1, wd("chemistry itself turns hostile", 158) + .4), 44, "#C8F08A")

@pshot(159, "cut")
def s159(ctx, t, T):
    hud(ctx, T, None, None, 1)
    k = smooth(seg(T, wd("carbonate compensation depth", 159) - .3, wd("carbonate compensation depth", 159) + .6))
    dashes(ctx, [(100, 540), (1820, 540)], "#C8F08A", 5, k)
    label(ctx, "CARBONATE COMPENSATION DEPTH", 960, 500, k, 40, "#C8F08A")

def shell(ctx, x, y, s, eaten=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, spline_pts([(-80, 0), (-60, -50), (0, -70), (60, -50), (80, 0), (0, 20)], 6, True))
    ctx.set_source(lin(0, -70, 0, 20, [(0, "#E8735A", 1 - eaten), (1, "#A8463A", 1 - eaten)])); ctx.fill()
    for k in range(int(10 * eaten)): ell(ctx, -60 + hash1(k, 5) * 120, -50 + hash1(k, 6) * 60, 8 + 10 * eaten, 8 + 10 * eaten); fill(ctx, "#0A2236")
    ctx.restore()

@pshot(160, "cut")
def s160(ctx, t, T):
    hud(ctx, T, "CALCIUM CARBONATE", "THE MINERAL OF SHELLS", 1)
    e = smooth(seg(T, wd("dissolving calcium carbonate", 160) - .2, te(160)))
    for k, x in enumerate((560, 960, 1360)):
        shell(ctx, x, 560, 1.4, e)
        for i in range(5):
            ph = (T * .8 + i / 5 + k * .3) % 1; ell(ctx, x - 40 + 20 * i, 520 - 120 * ph, 5, 5); fill(ctx, "#C8F08A", e * (1 - ph))
    for k, p in enumerate(("crabs", "shrimp", "shellfish")): text(ctx, p.upper(), 560 + k * 400, 700, 30, "#FFFFFF", "cond", bold=True, align="center", a=smooth(seg(T, wd(p, 160) - .1, wd(p, 160) + .3)))

@pshot(161, "cut")
def s161(ctx, t, T):
    floor(ctx, T, 760, "ivory"); lit(ctx, 960, 760, 600, .5)
    land = smooth(seg(T, ts(161), ts(161) + 1.2))
    shell(ctx, 960, lerp(200, 740, land), 1.6, smooth(seg(T, wd("slowly eats it away", 161) - .6, te(161))))
    label(ctx, "THE OCEAN EATS IT", 960, 160, seg(T, wd("slowly eats it away", 161) - .2, wd("slowly eats it away", 161) + .3), 34)

def lander(ctx, x, y, s=1.0, trap_n=0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-120, 120); ctx.line_to(-80, -100); ctx.line_to(80, -100); ctx.line_to(120, 120); stroke(ctx, "#C9D2DA", 8)
    ell(ctx, -60, -130, 50, 50); ell(ctx, 60, -130, 50, 50); fs(ctx, "#E8D040", "#2A2A2A", 4)
    rrect(ctx, -70, 20, 140, 90, 8); fs(ctx, "#3A4A5A", "#C9D2DA", 3)
    for k in range(5): ctx.move_to(-70 + k * 35, 20); ctx.line_to(-70 + k * 35, 110); stroke(ctx, "#C9D2DA", 2)
    ctx.restore()

@pshot(162, "cut")
def s162(ctx, t, T):
    floor(ctx, T, 820, "ivory")
    d0, up0 = wd("dropped baited traps", 162), wd("hauled back swarms", 162)
    y = kf(T, [(d0 - .5, -300), (d0 + 2.0, 690, "out"), (up0, 690), (up0 + 2.5, -300, "in")])
    lit(ctx, 960, 820, 500, .5)
    lander(ctx, 960, y, 1.1)
    if y < 680:
        for i in range(5): amphipod(ctx, 930 + (i % 3) * 30, y + 50 + (i // 3) * 20, .3, T)
    n = int(clamp(seg(T, d0 + 2.0, up0)) * 14)
    for i in range(n):
        ax = 960 + (hash1(i, 7) - .5) * 600 + 40 * math.sin(T + i); ay = 800 + hash1(i, 8) * 40
        amphipod(ctx, ax, ay, .5, T, flip=hash1(i, 9) > .5)
    label(ctx, "HIRONDELLEA GIGAS", 960, 160, seg(T, wd("Hirondellea gigas", 162) - .1, wd("Hirondellea gigas", 162) + .4), 36, sub="~2-INCH SCAVENGER")

@pshot(163, "cut")
def s163(ctx, t, T):
    lab(ctx, T)
    rrect(ctx, 900, 560, 120, 180, 20); fs(ctx, "#BFE3FF", "#1A2028", 3); amphipod(ctx, 960, 650, .45, T)
    mid = (ts(163) + te(163)) / 2
    st.person(ctx, 700, 900, 1.15, T, "scientist", 1, "think", dict(r="front") if T < mid else dict(r="chin"), look=(1, .3), talk=talking(T, [(ts(163) + .3, mid)]), rim="#9FE3FF")
    st.person(ctx, 1220, 900, 1.15, T, "biologist", -1, "worried", dict(r="head") if T < mid else dict(r="front"), look=(-1, .3), talk=talking(T, [(mid + .2, te(163) - .2)]), rim="#9FE3FF", rim_side=-1)
    cbubble(ctx, 960, 300, 300, 180, seg(T, ts(163) + .4, ts(163) + 1.0), lambda c: text(c, "WHY NO DISSOLVING?", 0, 10, 28, "#1A1622", "cond", bold=True, align="center"))

@pshot(164, "cut")
def s164(ctx, t, T):
    lab(ctx, T)
    on = smooth(seg(T, wd("blasted those shells with X-rays", 164) - .2, wd("blasted those shells with X-rays", 164) + .4))
    ctx.rectangle(1300, 460, 220, 150); fill(ctx, "#0A1E2E"); amphipod(ctx, 1410, 540, .45, T, metal=0)
    sy = 470 + ((T * 140) % 130); ctx.move_to(1300, sy); ctx.line_to(1520, sy); stroke(ctx, "#7FFF9A", 3, on)
    st.person(ctx, 1000, 900, 1.2, T, "kobayashi", 1, "think" if on < 1 else "happy", dict(r="point") if on > .5 else dict(r=(110, -60)), look=(1, -.1 + nod(T, [wd("see what they were made of", 164)])), rim="#9FE3FF")
    label(ctx, "TOYO UNIVERSITY  ·  2019", 640, 200, seg(T, wd("Toyo University", 164) - .1, wd("Toyo University", 164) + .4), 32, sub="TEAM LED BY HIDEKI KOBAYASHI")

@pshot(165, "cut")
def s165(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#0A1E2E", 1), (1, "#02080E", 1)])); ctx.paint()
    rrect(ctx, 260, 200, 1400, 640, 16); fs(ctx, "#05101A", "#7FE3FF", 3)
    k = seg(T, ts(165) + .2, ts(165) + 2.0)
    ctx.move_to(300, 780)
    for i in range(130):
        x = 300 + i * 10; v = 20 + 40 * hash1(i, 3)
        if 70 < i < 80: v = 520 * math.exp(-((i - 75) / 2.5) ** 2) + v
        if i / 130 > k: break
        ctx.line_to(x, 780 - v)
    stroke(ctx, "#7FFF9A", 3)
    if k > .6: label(ctx, "Al", 1050, 220 + 40, seg(k, .6, 1), 48, "#FFFFFF")

@pshot(166, "cut")
def s166(ctx, t, T):
    floor(ctx, T, 860, "ivory"); lit(ctx, 960, 640, 600, .6)
    m = smooth(seg(T, wd("coated in aluminum", 166) - .3, wd("coated in aluminum", 166) + .5))
    amphipod(ctx, 960, 600, 2.4, T, metal=m)
    label(ctx, "COATED IN ALUMINUM", 960, 160, m, 44, "#DDE6EE")

@pshot(167, "cut")
def s167(ctx, t, T):
    hud(ctx, T, None, None, 1)
    k1 = smooth(seg(T, wd("bolted metal plates", 167) - .2, wd("bolted metal plates", 167) + .3))
    for i in range(3): rrect(ctx, 360 + i * 110, 420, 100, 160, 6); fs(ctx, "#8A949C", "#1A2028", 3, k1)
    xmark(ctx, 520, 500, 140, seg(T, wd("obviously", 167) - .1, wd("obviously", 167) + .3))
    k2 = smooth(seg(T, wd("aluminum hydroxide gel", 167) - .4, wd("aluminum hydroxide gel", 167) + .4))
    amphipod(ctx, 1320, 520, 1.6, T, metal=k2)
    label(ctx, "ALUMINUM HYDROXIDE GEL", 1320, 760, k2, 32, "#DDE6EE", sub="A THIN, LIVING SHIELD")

@pshot(168, "cut")
def s168(ctx, t, T):
    hud(ctx, T, "HOW IT WORKS", None, 1)
    poly(ctx, spline_pts([(400, 540), (700, 420), (1300, 430), (1500, 540), (1300, 650), (700, 660)], 6, True)); fs(ctx, "#F3E6D2", "#8A7A66", 4, .9)
    e = smooth(seg(T, wd("swallows seafloor sediment", 168) - .2, wd("swallows seafloor sediment", 168) + .8))
    for i in range(12):
        x = lerp(1600, 1100 - i * 40, e); ell(ctx, x, 540 + 30 * math.sin(i), 10, 10); fill(ctx, "#8A7A5A")
    ac = smooth(seg(T, wd("natural acid", 168) - .2, wd("natural acid", 168) + .4))
    ell(ctx, 900, 540, 220, 70); fill(ctx, "#C8F08A", .35 * ac); text(ctx, "ACID", 900, 552, 30, "#2A3A10", "cond", bold=True, align="center", a=ac)
    io = seg(T, wd("aluminum ions", 168) - .2, te(168))
    for i in range(10):
        ph = (io * 1.5 + i / 10) % 1; x = 900 + (hash1(i, 3) - .5) * 300; y = lerp(540, 300, ph)
        ell(ctx, x, y, 12, 12); fs(ctx, "#DDE6EE", "#5A6A7A", 2, io > 0 and 1 or 0); text(ctx, "Al", x, y + 5, 12, "#1A2028", "mono", align="center", a=1 if io > 0 else 0)
    label(ctx, "PULLS ALUMINUM FROM THE MUD", 960, 860, seg(T, wd("aluminum ions", 168) - .1, wd("aluminum ions", 168) + .4), 30)

@pshot(169, "cut")
def s169(ctx, t, T):
    deep(ctx, T, 10900, rays=False); lit(ctx, 960, 560, 600, .5)
    g = smooth(seg(T, wd("protective gel", 169) - .3, wd("coats its shell", 169) + .4))
    amphipod(ctx, 960, 560, 2.2, T, metal=g)
    for i in range(10):
        a = i / 10 * TAU; r = 360 - 80 * (T * 2 % 1)
        arrow(ctx, [(960 + 520 * math.cos(a), 560 + 340 * math.sin(a)), (960 + r * math.cos(a), 560 + r * .65 * math.sin(a))], "#C8F08A", 6, smooth(seg(T, wd("blocks the ocean", 169) - .3, wd("blocks the ocean", 169) + .3)), seed=i)
    label(ctx, "A CHEMICAL SHIELD", 960, 160, g, 36, "#DDE6EE")

@pshot(170, "cut")
def s170(ctx, t, T):
    floor(ctx, T, 820, "ivory")
    lit(ctx, 960, 760, 300, .7); amphipod(ctx, 960, 740, .8, T, metal=1)
    label(ctx, "THE AUDACITY OF EVOLUTION", 960, 200, seg(T, wd("audacity", 170) - .1, wd("audacity", 170) + .4), 36)

@pshot(171, "cut")
def s171(ctx, t, T):
    floor(ctx, T, 820, "ivory"); lit(ctx, 960, 700, 500, .7)
    ctx.save(); ctx.translate(960, 640); ctx.scale(2.6, 2.6); amphipod(ctx, 0, 0, 1, T, metal=1); ctx.restore()
    glow(ctx, 960, 620, 360, "#BFE3FF", .25 + .1 * math.sin(T * 2))
    label(ctx, "REFINING METAL OUT OF DIRT", 960, 160, seg(T, wd("refining metal out of dirt", 171) - .1, wd("refining metal out of dirt", 171) + .4), 36, "#DDE6EE")

@pshot(172, "cut")
def s172(ctx, t, T):
    floor(ctx, T, 760, "ivory", cam_x=(T - ts(172)) * 120); lit(ctx, 960, 780, 700, .5)
    label(ctx, "EVEN STRANGER NEIGHBOURS", 960, 200, seg(T, ts(172) + .3, ts(172) + .8), 34)

@pshot(173, "cut")
def s173(ctx, t, T):
    floor(ctx, T, 700, "ivory", cam_x=(T - ts(173)) * 20); lit(ctx, 960, 760, 800, .55)
    for i, (x, y, s) in enumerate(((560, 780, 1.2), (1000, 820, 1.6), (1420, 790, 1.1), (1750, 860, .9), (250, 860, .8))):
        xeno(ctx, x, y, s, T, i + 1)
    label(ctx, "XENOPHYOPHORES", 960, 170, seg(T, wd("xenophyophores", 173) - .1, wd("xenophyophores", 173) + .4), 42, sub="GIANT SINGLE-CELLED ORGANISMS")
    k = seg(T, wd("thirty centimeters", 173) - .2, wd("thirty centimeters", 173) + .4)
    if k > 0: wt.dim_bar(ctx, 1000 - 176, 1000 + 176, 940 - 60, "UP TO 30 cm", smooth(k), size=32)
    label(ctx, "SCRIPPS INSTITUTION OF OCEANOGRAPHY", 960, 320, seg(T, wd("Scripps", 173) - .1, wd("Scripps", 173) + .4), 28)

@pshot(174, "cut")
def s174(ctx, t, T):
    floor(ctx, T, 760, "ivory"); lit(ctx, 960, 760, 800, .5)
    for i in range(4): cucumber(ctx, (300 + i * 450 + (T - ts(174)) * 25) % 2100 - 100, 640 + 60 * math.sin(i * 2), 1.4 - i * .15, T)
    label(ctx, "VIOLET SEA CUCUMBERS", 960, 170, seg(T, wd("sea cucumbers", 174) - .1, wd("sea cucumbers", 174) + .4), 38, "#C9A8F0")

@pshot(175, "cut")
def s175(ctx, t, T):
    floor(ctx, T, 800, "ivory"); lit(ctx, 960, 760, 900, .55)
    snailfish(ctx, 600, 460, .9, T); cucumber(ctx, 1300, 660, 1.2, T)
    for i in range(6): amphipod(ctx, 820 + i * 70, 780 + 10 * math.sin(i), .45, T, metal=.6)
    xeno(ctx, 1600, 840, .9, T, 3)

@pshot(176, "cut")
def s176(ctx, t, T):
    floor(ctx, T, 800, "ivory"); lit(ctx, 960, 760, 900, .55)
    snailfish(ctx, 600, 460, .9, T); cucumber(ctx, 1300, 660, 1.2, T)
    for i in range(6): amphipod(ctx, 820 + i * 70, 780 + 10 * math.sin(i), .45, T, metal=.6)
    label(ctx, "LIFE REWROTE ITS OWN CHEMISTRY", 960, 220, seg(T, wd("rewrote its own chemistry", 176) - .1, wd("rewrote its own chemistry", 176) + .4), 38, "#9AF7FF")

film.bed("underwater", ts(137), ts(177), .5).bed("drone", ts(139), ts(177), .3)
film.bed("room", ts(163), ts(165), .5)
film.cue(wd("Megalodon", 137) + .5, "glitch", gain=.4)
film.cue(wd("warm-water whales", 138), "splash", gain=.4)
film.cue(wd("freeze", 139), "sfx", file="creak1", gain=.3)
film.cue(ts(140) + .3, "riser", dur=2.0, gain=.3)
film.cue(ts(141) + .3, "lock", gain=.4)
film.cue(wd("pale pink fish", 142) - .4, "bell", gain=.25)
film.cue(ts(143) + .1, "tick", gain=.4).cue(wd("see its liver", 144) - .3, "data", dur=.6, gain=.3)
film.cue(wd("Pseudoliparis swirei", 146) - .2, "keys", n=10, rate=12, gain=.35).cue(wd("Mariana snailfish", 146), "stamp", gain=.4)
film.cue(wd("twenty-seven thousand nine hundred foot wall", 147), "impact", weight=1.0, gain=.5)
film.cue(wd("shatter a warship", 148), "sfx", file="impactmetal-heavy-000", gain=.5)
film.cue(wd("collapse in an instant", 151), "pop", gain=.5)
film.cue(wd("T M A O", 153), "ding", gain=.35)
film.cue(wd("loses form", 155), "whoosh", dur=1.2, gain=.25)
film.cue(wd("biological ceiling", 157), "lock", gain=.4)
film.cue(wd("carbonate compensation depth", 159), "stamp", gain=.4)
film.cue(wd("slowly eats it away", 161), "bubbles", gain=.4)
film.cue(wd("dropped baited traps", 162) + 1.9, "sfx", file="impactmetal-medium-003", gain=.5)
film.cue(wd("blasted those shells with X-rays", 164), "data", dur=1.5, gain=.4)
film.cue(ts(165) + .2, "data", dur=1.8, gain=.35)
film.cue(wd("coated in aluminum", 166), "ding", gain=.5)
film.cue(wd("aluminum hydroxide gel", 167), "ding", gain=.35)
film.cue(wd("xenophyophores", 173), "bell", gain=.25)
