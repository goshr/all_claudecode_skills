"""Shots 1-35: the knock, the three tricks, the head as a speaker."""
from wlib import *

def wd(p, i): return w(p, ts(i) - .3)
SEA = 600

c1 = Cam([(0, 960, 540, 1.0, 0), (8, 1000, 560, 1.18, 0, "io")], hand=3)
@pshot(1, "fade", .8)
def s1(ctx, t, T):
    c1.apply(ctx, t); seascape(ctx, T, SEA, "dawn")
    ctx.set_source(lin(0, SEA, 0, H, [(0, "#4A3A7A", .35), (1, "#1A1040", .5)])); ctx.rectangle(0, SEA, W, H - SEA); ctx.fill()
    hero_boat(ctx, 1000, SEA + 40, T, .7, "neutral", look=(1, .1))
    ctx.identity_matrix(); reset(ctx)

@pshot(2)
def s2(ctx, t, T):
    split(ctx, T, 300, deep=1.0)
    ctx.set_source(lin(0, 300, 0, H, [(0, "#5A3A8A", .0), (1, "#2A1050", .55)])); ctx.rectangle(0, 300, W, H - 300); ctx.fill()
    hero_boat(ctx, 760, 300, T, 1.2, "think", look=(.6, 1))
    waterline(ctx, T, 300, .0)
    label(ctx, "THOUSANDS OF METERS DEEP", 1350, 820, seg(T, wd("so deep", 2), wd("so deep", 2) + .4), 30)

@pshot(3)
def s3(ctx, t, T):
    seascape(ctx, T, 520, "day")
    r = smooth(seg(T, wd("the sea breaks open", 3) - .1, wd("rises out of the water", 3) + .8))
    surface_whale(ctx, T, 980, 520 + 60 * (1 - r), .55, flip=True, wet=1, amp=.05)
    if r < .99: ctx.rectangle(0, 520, W, H - 520); ctx.set_source(lin(0, 520, 0, H, [(0, "#3E8FB8", 1 - r), (1, "#0D3350", 1 - r)])); ctx.fill()
    for i in range(10):
        ph = clamp(seg(T, wd("the sea breaks open", 3), wd("the sea breaks open", 3) + 1.5))
        ell(ctx, 700 + i * 60, 520 - 30 * math.sin(ph * math.pi) * hash1(i, 2), 14, 8); fill(ctx, "#FFFFFF", .5 * (1 - ph))
    label(ctx, "THE SIZE OF A BUS", 960, 160, seg(T, wd("size of a bus", 3), wd("size of a bus", 3) + .4), 30)

c4 = Cam([(0, 960, 540, 1.3, 0), (6, 900, 520, 1.45, 0, "io")], hand=4)
@pshot(4)
def s4(ctx, t, T):
    c4.apply(ctx, t); seascape(ctx, T, 560, "day")
    surface_whale(ctx, T, 1100, 560, .55, flip=True, blow_t=wd("cloud of spray", 4) + .1, wet=1, amp=.05)
    ctx.identity_matrix(); reset(ctx)
    label(ctx, "THE BLOW SHOOTS LEFT", 960, 160, seg(T, wd("angled to the left", 4), wd("angled to the left", 4) + .4), 30)

@pshot(5)
def s5(ctx, t, T):
    split(ctx, T, 380)
    sperm_whale(ctx, 1050, 560, .75, T, flip=True, amp=.3)
    waterline(ctx, T, 380, .15)
    hero_boat(ctx, 420, 380, T, .9, "shock" if T > wd("noticed you", 5) else "neutral", look=(1, .4))
    label(ctx, "SPERM WHALE", 1050, 300, seg(T, wd("sperm whale", 5), wd("sperm whale", 5) + .4), 40)

def hull_inside(ctx, T, knocks=(), mood="worried", hand=None):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#8FC4E0", 1), (.35, "#D8EEF6", 1), (.36, "#7A5A3A", 1), (1, "#4A3020", 1)])); ctx.paint()
    for i in range(9): ctx.move_to(0, 420 + i * 80); ctx.line_to(W, 400 + i * 84); stroke(ctx, "#3A2416", 3, .6)
    shake = 3 * max([pulse(T, k, .01, .15) for k in knocks] + [0])
    ctx.save(); ctx.translate(shake * math.sin(T * 90), 0)
    st.person(ctx, 900, 900, 1.6, T, "hero", 1, mood, hand, look=(0, 1) if knocks else (1, .2), sit=True, shadow=True)
    rrect(ctx, 820, 880, 420, 60, 10); fs(ctx, "#5A3A22", "#2A1A10", 4)
    ctx.restore()
    for k in knocks: knock(ctx, 960, 980, T, [k])

@pshot(6)
def s6(ctx, t, T):
    hull_inside(ctx, T, mood="worried", hand=dict(r=(60, 150)))
    label(ctx, "YOU FEEL IT", 960, 150, seg(T, wd("You feel it", 6), wd("You feel it", 6) + .4), 34)

@pshot(7)
def s7(ctx, t, T):
    try: ks = [WT.word("tock", ts(7) - .2, n) for n in (0, 1, 2)]
    except Exception: ks = []
    hull_inside(ctx, T, knocks=ks, mood="shock")
    for k, t0 in enumerate(ks):
        u = seg(T, t0, t0 + .3)
        if u > 0: text(ctx, "TOCK", 560 + k * 400, 300, 90, "#FFFFFF", "display", align="center", a=smooth(u) * (1 - seg(T, t0 + 1.5, t0 + 2)), shadow=("#000000", 0, 4, .6))

@pshot(8)
def s8(ctx, t, T):
    split(ctx, T, 260)
    hero_boat(ctx, 760, 260, T, .8, "shock", look=(0, 1))
    sperm_whale(ctx, 900, 720, .7, T, amp=.25)
    hp = wpt(900, 720, .7, .5, .4)
    for k in range(5):
        r = ((T * 1.5 + k / 5) % 1) * 520
        ctx.new_path(); ctx.arc(hp[0], hp[1], r, math.radians(-150), math.radians(-60)); stroke(ctx, "#9AF7FF", 4, .8 * (1 - r / 520))
    label(ctx, "IT SEES YOU WITH SOUND", 1300, 160, seg(T, wd("with sound", 8), wd("with sound", 8) + .4), 32, "#9AF7FF")

TRICKS = (("BE FAST", 480), ("BE ARMORED", 960), ("HIDE", 1440))
def tricks(ctx, T, show=3, cross=0, glow_i=None):
    hud(ctx, T, "EVERY ANIMAL IN THE OCEAN SURVIVES BY...", None, 1)
    for i in range(show):
        name, x = TRICKS[i]; a = 1
        ctx.save(); ctx.translate(x, 520)
        if i == 0:
            wt.creature(ctx, "fish", 0, 0, 2.2, T * 3, speed=8)
            for k in range(5): ctx.move_to(-260 - k * 10, -40 + k * 20); ctx.line_to(-160, -40 + k * 20); stroke(ctx, "#7FE3FF", 4, .6)
        elif i == 1:
            ell(ctx, 0, 0, 130, 90); ctx.set_source(rad(-30, -30, 10, 140, [(0, "#8AA45A", 1), (1, "#3A4A22", 1)])); ctx.fill()
            for k in range(6): ell(ctx, -70 + (k % 3) * 70, -30 + (k // 3) * 55, 30, 22); stroke(ctx, "#22301A", 4)
            ell(ctx, 150, -10, 34, 26); fs(ctx, "#8AA45A", "#22301A", 3)
        else:
            vis = .25 + .2 * math.sin(T * 2)
            rrect(ctx, -150, -100, 300, 200, 30); fill(ctx, "#5A5046")
            for k in range(8): ctx.move_to(-30 + k * 10, 20); ctx.curve_to(-80 + k * 20, 80, -120 + k * 30, 60, -140 + k * 40, 100); stroke(ctx, "#B85A3A", 8, vis)
            ell(ctx, 0, -10, 60, 50); fill(ctx, "#B85A3A", vis)
        ctx.restore()
        text(ctx, name, x, 760, 44, "#FFFFFF" if glow_i != i else wt.AMBER, "cond", bold=True, align="center", track=.12)
        if i < cross: xmark(ctx, x, 520, 150, 1)

@pshot(9)
def s9(ctx, t, T): tricks(ctx, T, 0)
@pshot(10)
def s10(ctx, t, T): tricks(ctx, T, 1, glow_i=0)
@pshot(11)
def s11(ctx, t, T): tricks(ctx, T, 2, glow_i=1)
@pshot(12)
def s12(ctx, t, T): tricks(ctx, T, 3, glow_i=2)

@pshot(13)
def s13(ctx, t, T):
    deep(ctx, T, 400, rays=False)
    sperm_whale(ctx, kf(T, [(ts(13), 2300), (te(13), 700)]), 560, .8, T, flip=True)
    for k, (p, x) in enumerate((("It's not fast", 480), ("no armor", 960), ("can't hide", 1440))):
        u = seg(T, wd(p, 13) - .1, wd(p, 13) + .4)
        if u > 0: text(ctx, TRICKS[k][0], x, 220, 40, "#FFFFFF", "cond", bold=True, align="center", a=smooth(u)); xmark(ctx, x, 205, 60, u)

@pshot(14)
def s14(ctx, t, T): card(ctx, T, wd("fourth trick", 14) - .2, "TRICK #4 = ?", "BY THE END, YOU'LL KNOW", wt.AMBER)

def teaser(ctx, T, i, draw, title):
    ctx.set_source_rgb(.01, .03, .05); ctx.paint()
    xs = (90, 690, 1290)
    for k in range(3):
        x0 = xs[k]; on = k <= i
        rrect(ctx, x0, 200, 540, 560, 16); fill(ctx, "#0A2236", 1 if on else .3)
        if on:
            ctx.save(); rrect(ctx, x0, 200, 540, 560, 16); ctx.clip(); ctx.translate(x0 + 270, 480); draw[k](ctx, T); ctx.restore()
            rrect(ctx, x0, 200, 540, 560, 16); stroke(ctx, "#7FE3FF", 3)
            text(ctx, title[k], x0 + 270, 830, 32, "#FFFFFF", "cond", bold=True, align="center", track=.12)

def _tz1(c, T):
    seascape(c, T, 60, "dusk"); c.save(); c.translate(-960, -540); challenger(c, 1000, 600, .4, T); c.restore()
    sperm_whale(c, -60, 120, .22, T, angle=-8)
def _tz2(c, T):
    c.set_source_rgb(.02, .1, .16); c.paint()
    for k in range(6): whale_top(c, 110 * math.cos(k * TAU / 6), 110 * math.sin(k * TAU / 6), .25, math.degrees(k * TAU / 6) + 180, T)
    for k in range(3): whale_top(c, 230 * math.cos(T * .4 + k * 2), 230 * math.sin(T * .4 + k * 2), .2, math.degrees(T * .4 + k * 2) + 90, T, orca=True)
def _tz3(c, T):
    c.set_source(lin(0, -300, 0, 300, [(0, "#7EC4E0", 1), (.4, "#2E86B3", 1), (1, "#06223A", 1)])); c.paint()
    c.save(); c.translate(-960, -540); boat(c, 960, 420, T, .7); sperm_whale(c, 1000, 560, .3, T); c.restore()
TZ = (_tz1, _tz2, _tz3); TZT = ("WHY ONE SANK A SHIP", "THE ONLY HUNTER", "THE REAL DANGER")
@pshot(15)
def s15(ctx, t, T): teaser(ctx, T, 0, TZ, TZT)
@pshot(16)
def s16(ctx, t, T): teaser(ctx, T, 1, TZ, TZT)
@pshot(17)
def s17(ctx, t, T): teaser(ctx, T, 2, TZ, TZT)

c18 = Cam([(0, 960, 540, 1.0, 0), (10, 960, 560, 1.1, 0, "io")], hand=2)
@pshot(18)
def s18(ctx, t, T):
    c18.apply(ctx, t, .5); split(ctx, T, 430, time="dusk"); ctx.identity_matrix(); reset(ctx)
    sperm_whale(ctx, 960, 760, .7, T, amp=.3)
    waterline(ctx, T, 430, .15); hero_boat(ctx, 960, 430, T, .6, "think", look=(0, 1))
    u = seg(T, wd("This is why", 18), wd("This is why", 18) + 1.0)
    s_ = "WHY NOTHING WANTS TO FIGHT"; n = int(len(s_) * smooth(u) + .999)
    text(ctx, s_[:n], 960, 190, 82, "#FFFFFF", "display", align="center", shadow=("#000000", 0, 4, .6))
    text(ctx, "A SPERM WHALE", 960, 280, 82, "#FF5A4A", "display", align="center", a=smooth(seg(u, .8, 1)), shadow=("#000000", 0, 4, .6))

# ---- ACT 2: the head
c19 = Cam([(0, 1250, 540, 1.6, 0), (6, 1150, 540, 1.75, 0, "io")], hand=2)
@pshot(19, "fade", .4)
def s19(ctx, t, T):
    deep(ctx, T, 200, rays=True); c19.apply(ctx, t)
    sperm_whale(ctx, 900, 540, 1.0, T, amp=.4)
    ctx.identity_matrix(); reset(ctx)

@pshot(20)
def s20(ctx, t, T):
    seascape(ctx, T, 640, "day")
    sperm_whale(ctx, 1500, 760, 2.4, T, flip=True, amp=0, wet=.8)
    waterline(ctx, T, 640, .55)
    ctx.set_source(lin(0, 900, 0, H, [(0, "#000000", 0), (1, "#000000", .3)])); ctx.rectangle(0, 900, W, 180); ctx.fill()
    jp = wpt(1500, 760, 2.4, .35, .93, flip=True)
    label(ctx, "THE MOUTH", jp[0], 960, seg(T, wd("narrow jaw", 20) - .2, wd("narrow jaw", 20) + .3), 28)
    label(ctx, "A GIANT GRAY BLOCK", 700, 200, seg(T, wd("giant gray block", 20) - .2, wd("giant gray block", 20) + .3), 32)

def blue_whale_box(ctx, T, x=960, y=560, s=1.3, a=.9):
    sperm_whale(ctx, x, y, s, T * .3, amp=.08, a=a, scars=False)

@pshot(21)
def s21(ctx, t, T):
    hud(ctx, T, "THE HEAD", "~1/3 OF THE WHOLE ANIMAL", 1)
    blue_whale_box(ctx, T)
    h0, h1 = wpt(960, 560, 1.3, .17, 0), wpt(960, 560, 1.3, .5, 0)
    k = smooth(seg(T, wd("a third", 21) - .3, wd("a third", 21) + .5))
    ctx.rectangle(h0[0], 380, (h1[0] - h0[0]) * k, 300); fill(ctx, wt.AMBER, .18); ctx.rectangle(h0[0], 380, (h1[0] - h0[0]) * k, 300); stroke(ctx, wt.AMBER, 4, k)
    label(ctx, "1/3", (h0[0] + h1[0]) / 2, 350, k, 50, wt.AMBER)

@pshot(22)
def s22(ctx, t, T):
    deep(ctx, T, 200, rays=True)
    blue_whale_box(ctx, T, 960, 470, 1.15)
    k = smooth(seg(T, wd("sixteen meters", 22) - .2, wd("sixteen meters", 22) + 1.5))
    bus_px = 12 / 16 * 1150
    wt.wireframe(ctx, "bus", 960 - 575, 820, bus_px, k, T)
    wt.dim_bar(ctx, 960 - 575, 960 + 575, 930 - 60, "16 m  (52 FT)", k)
    bignum(ctx, count(0, 40, smooth(seg(T, wd("forty tonnes", 22) - .2, wd("forty tonnes", 22) + .8)), "{:.0f}") + "+ TONNES", 1560, 230, seg(T, wd("forty tonnes", 22) - .2, wd("forty tonnes", 22) + .2), 70)

@pshot(23)
def s23(ctx, t, T):
    hud(ctx, T, "THE HEAD ALONE", None, 1); blue_whale_box(ctx, T)
    h0, h1 = wpt(960, 560, 1.3, .17, 0), wpt(960, 560, 1.3, .5, 0)
    wt.dim_bar(ctx, h0[0], h1[0], 330, "5 m", smooth(seg(T, wd("five meters", 23) - .3, wd("five meters", 23) + .6)), size=50)

def head_cut(ctx, T, oil=1.0, show_path=0.0, spk=0.0):
    """Blueprint cutaway of the head: spermaceti case (oil) above, junk below, skull at the back."""
    hud(ctx, T, None, None, 1)
    x, y, s = 700, 560, 1.6
    sperm_whale(ctx, x, y, s, T * .2, amp=0, a=.35, scars=False)
    sk = wpt(x, y, s, .17, .5)
    # skull wall (curved dish)
    ctx.new_path(); ctx.arc(sk[0] - 40, sk[1], 120, -1.1, 1.1); stroke(ctx, "#E6F6FF", 10)
    case0, case1 = wpt(x, y, s, .2, .2), wpt(x, y, s, .48, .2)
    rrect(ctx, case0[0], case0[1] - 40, case1[0] - case0[0], 110, 50); fill(ctx, "#F5C242", .55 * oil); rrect(ctx, case0[0], case0[1] - 40, case1[0] - case0[0], 110, 50); stroke(ctx, "#F5C242", 3, oil)
    j0, j1 = wpt(x, y, s, .2, .6), wpt(x, y, s, .48, .6)
    for k in range(6): ell(ctx, j0[0] + 60 + k * (j1[0] - j0[0] - 80) / 5, j0[1] + 10, 40, 38); stroke(ctx, "#9AF7FF", 3, .7 * oil)
    lips = wpt(x, y, s, .47, .1)
    return case0, case1, j0, j1, lips, sk

@pshot(24)
def s24(ctx, t, T):
    k = smooth(seg(T, wd("pale, waxy oil", 24) - .3, wd("pale, waxy oil", 24) + .6))
    head_cut(ctx, T, k)
    label(ctx, "A CHAMBER OF OIL", 1500, 300, k, 34, wt.AMBER)

@pshot(25)
def s25(ctx, t, T):
    head_cut(ctx, T, 1)
    label(ctx, "SPERMACETI", 1500, 300, seg(T, wd("spermaceti", 25), wd("spermaceti", 25) + .4), 44, wt.AMBER, sub="NAMED BY WHALERS")

@pshot(26)
def s26(ctx, t, T):
    head_cut(ctx, T, 1)
    for k, (p, txt) in enumerate((("a float", "A FLOAT?"), ("battering ram", "A BATTERING RAM?"))):
        label(ctx, txt, 1500, 300 + k * 140, seg(T, wd(p, 26) - .2, wd(p, 26) + .3), 38)

@pshot(27)
def s27(ctx, t, T):
    c0, c1, j0, j1, lips, sk = head_cut(ctx, T, 1)
    u = smooth(seg(T, wd("speaker", 27) - .4, wd("speaker", 27) + .2))
    cx, cy = (c0[0] + c1[0]) / 2, c0[1] + 60
    for r in (70, 50, 30): ell(ctx, cx, cy, r * u, r * u); stroke(ctx, "#FFFFFF", 5, u)
    label(ctx, "A SPEAKER", 1500, 300, seg(T, wd("speaker", 27), wd("speaker", 27) + .4), 50, "#FFFFFF")

@pshot(28)
def s28(ctx, t, T):
    c0, c1, j0, j1, lips, sk = head_cut(ctx, T, 1)
    a0 = wd("pair of lips", 28); a1 = wd("travels backward", 28); a2 = wd("bounces off", 28); a3 = wd("fires forward", 28); a4 = wd("out into the water", 28)
    snap = pulse(T, wd("snap shut", 28), .02, .4)
    ell(ctx, lips[0], lips[1], 18 + 6 * snap, 10 - 6 * snap); fs(ctx, "#FF8A7A", "#FFFFFF", 3)
    label(ctx, "PHONIC LIPS", lips[0], lips[1] - 40, seg(T, a0, a0 + .4), 26)
    # pulse path: lips -> back along the oil -> skull -> forward through the junk -> water
    path = [(lips[0], lips[1] + 20), ((c0[0] + c1[0]) / 2, c0[1] + 10), (sk[0] - 40, sk[1] - 30), (sk[0] - 40, sk[1] + 30), ((j0[0] + j1[0]) / 2, j0[1] + 10), (j1[0] + 60, j1[1] + 10), (1780, j1[1] + 10)]
    u = seg(T, a1, a4 + .8)
    if u > 0:
        p = part(path, u); ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#FFFFFF", 6, .9)
        hd, _ = at(path, u); glow(ctx, hd[0], hd[1], 50, "#FFFFFF", .7); ell(ctx, hd[0], hd[1], 10, 10); fill(ctx, "#FFFFFF")
    for k, (tt, txt, y) in enumerate(((a1, "THROUGH THE OIL", 200), (a2, "OFF THE SKULL", 260), (a3, "OUT THROUGH THE 'JUNK'", 320))):
        label(ctx, txt, 1500, y + 60, seg(T, tt, tt + .3), 28, wt.AMBER)
    if T > a4: sonar(ctx, 1600, j1[1] + 10, T, a4, ang=0, spread=30, rmax=400)

@pshot(29)
def s29(ctx, t, T):
    split(ctx, T, 300)
    hero_boat(ctx, 960, 300, T, 1.0, "shock", look=(0, 1))
    sperm_whale(ctx, 980, 820, .55, T)
    hp = wpt(980, 820, .55, .5, .4)
    for k in range(4):
        r = ((T * 1.3 + k / 4) % 1) * 520; ctx.new_path(); ctx.arc(hp[0], hp[1], r, math.radians(-140), math.radians(-40)); stroke(ctx, "#FFFFFF", 5, .8 * (1 - r / 520))
    label(ctx, "THE LOUDEST ANIMAL ON EARTH", 960, 160, seg(T, wd("loudest sound", 29), wd("loudest sound", 29) + .4), 36, wt.AMBER)

@pshot(30)
def s30(ctx, t, T):
    hud(ctx, T, "A SPERM WHALE CLICK", "MEASURED IN WATER", 1)
    u = smooth(seg(T, wd("two hundred and thirty", 30) - .2, wd("decibels", 30) + .3))
    bignum(ctx, "~" + count(0, 230, u, "{:.0f}") + " dB", 960, 580, seg(T, wd("two hundred and thirty", 30) - .3, wd("two hundred and thirty", 30)), 170, plate=False)

@pshot(31)
def s31(ctx, t, T):
    hud(ctx, T, "DIFFERENT SCALES", None, 1)
    rrect(ctx, 360, 360, 500, 300, 16); stroke(ctx, "#7FE3FF", 3); text(ctx, "IN WATER", 610, 430, 40, "#7FE3FF", "cond", bold=True, align="center")
    rrect(ctx, 1060, 360, 500, 300, 16); stroke(ctx, "#E6F6FF", 3); text(ctx, "IN AIR", 1310, 430, 40, "#E6F6FF", "cond", bold=True, align="center")
    ctx.save(); ctx.translate(1310, 560); poly(ctx, [(-90, -20), (60, -20), (100, 0), (60, 20), (-90, 20)]); fs(ctx, "#C9D2DA", "#1A2028", 3); ctx.restore()
    sperm_whale(ctx, 610, 570, .2, T)
    text(ctx, "NOT THE SAME", 960, 580, 50, "#FF8A7A", "display", align="center", a=smooth(seg(T, wd("different scale", 31), wd("different scale", 31) + .4)))
    xmark(ctx, 1310, 560, 90, seg(T, wd("jet engine", 31), wd("jet engine", 31) + .5))

@pshot(32)
def s32(ctx, t, T):
    ctx.set_source_rgb(.0, .01, .02); ctx.paint()
    sperm_whale(ctx, 420, 560, .45, T)
    hp = wpt(420, 560, .45, .5, .4)
    t0 = wd("fire a click", 32); t1 = wd("hear the echo", 32)
    if T >= t0:
        r = min(1300, (T - t0) * 900); ctx.new_path(); ctx.arc(hp[0], hp[1], r, -.35, .35); stroke(ctx, "#9AF7FF", 5, .8)
    if T >= t1 - .3:
        r2 = min(1160, (T - t1 + .3) * 900); ctx.new_path(); ctx.arc(1580, 560, r2, math.pi - .35, math.pi + .35); stroke(ctx, "#FFD45A", 4, .8 * (1 - r2 / 1300))
    squid(ctx, 1580, 560, .45, T, flip=True)
    glow(ctx, 1580, 560, 140, "#9AF7FF", .25 * smooth(seg(T, t0 + 1.2, t0 + 1.6)))
    label(ctx, "HUNDREDS OF METERS AWAY", 1100, 160, seg(T, wd("hundreds of meters", 32), wd("hundreds of meters", 32) + .4), 32)

@pshot(33)
def s33(ctx, t, T):
    ctx.set_source_rgb(.0, .02, .04); ctx.paint()
    for k in range(70):                              # sonar 'echo image' of the boat and you
        x = 960 + (hash1(k, 3) - .5) * 900; y = 470 + (hash1(k, 4) - .5) * 160
        a = .4 + .6 * math.sin(T * 3 + k) ** 2
        ell(ctx, x, y, 6, 3); fill(ctx, "#9AF7FF", .5 * a)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    poly(ctx, spline_pts([(560, 440), (1360, 440), (1410, 400), (1330, 520), (600, 520), (520, 400)], 4, True)); stroke(ctx, "#9AF7FF", 5, .8)
    st.person(ctx, 900, 470, .55, T, "hero", 1, "neutral", sit=True, shadow=False, a=.5)
    ctx.restore()
    for k, (p, txt) in enumerate((("how big your boat is", "SIZE"), ("what it's made of", "MATERIAL"), ("sitting in it", "YOU"))):
        label(ctx, txt, 560 + k * 400, 800, seg(T, wd(p, 33) - .1, wd(p, 33) + .3), 34, "#9AF7FF")

@pshot(34)
def s34(ctx, t, T):
    tricks(ctx, T, 3, cross=3)
    k = smooth(seg(T, wd("see in the dark", 34) - .3, wd("see in the dark", 34) + .3))
    if k > 0:
        ctx.set_source_rgba(0, 0, 0, .55 * k); ctx.paint()
        label(ctx, "BUT IT CAN SEE IN THE DARK", 960, 540, k, 48, "#9AF7FF")

@pshot(35)
def s35(ctx, t, T):
    seascape(ctx, T, 560, "day")
    surface_whale(ctx, T, 960, 560, .6, blow_t=ts(35) + .5, wet=1, amp=.05)
    label(ctx, "WHERE IT EATS...", 960, 160, seg(T, wd("where it eats", 35), wd("where it eats", 35) + .4), 34)

film.bed("surface", 0, ts(9), .7).bed("wind", 0, ts(9), .3)
film.bed("tense", ts(9), ts(19), .25).bed("surface", ts(15), ts(19), .4)
film.bed("underwater", ts(19), ts(36), .5)
film.cue(wd("the sea breaks open", 3), "splash", gain=.8).cue(wd("rises out of the water", 3), "whoosh", dur=1.2, gain=.4)
film.cue(wd("cloud of spray", 4) + .1, "whoosh", dur=1.5, lo=60, hi=900, gain=.8)
film.cue(wd("sperm whale", 5), "boom", weight=1.2, gain=.5)
for n in (0, 1, 2):
    try: film.cue(WT.word("tock", ts(7) - .2, n) - .02, "sfx", file="impactplank-medium-000", gain=.7)
    except Exception: pass
film.cue(ts(8) + .2, "sonar", gain=.5)
for i in (10, 11, 12): film.cue(ts(i), "pop", gain=.4)
for p in ("It's not fast", "no armor", "can't hide"): film.cue(wd(p, 13), "glitch", gain=.3)
film.cue(wd("fourth trick", 14) - .2, "riser", dur=1.2, gain=.35)
for i in (15, 16, 17): film.cue(ts(i), "whoosh", gain=.35)
film.cue(wd("This is why", 18), "boom", weight=1.5, gain=.7)
film.cue(wd("pale, waxy oil", 24), "ding", gain=.3)
film.cue(wd("speaker", 27), "boom", weight=1.0, gain=.5)
film.cue(wd("snap shut", 28) - .02, "tick", gain=.8)
film.cue(ts(29) + .2, "sonar", gain=.5)
film.cue(wd("two hundred and thirty", 30), "data", dur=1.2, gain=.35)
film.cue(wd("fire a click", 32), "tick", gain=.8).cue(wd("hear the echo", 32), "sonar", gain=.4)
film.cue(ts(33) + .2, "sonar", gain=.4)
film.cue(ts(35) + .5, "whoosh", dur=1.4, lo=60, hi=900, gain=.6)
