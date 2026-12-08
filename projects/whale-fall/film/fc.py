"""Shots 55-94: shift two - Osedax, the bone-eating worm, and the Swedish experiment."""
from fx import *
from fb import card_bg

MONT = (-126.5, 33.0, -116.5, 40.0)
SWE = (2.0, 54.0, 26.0, 66.0)
WORLD = (-170.0, -55.0, 180.0, 75.0)
ATL = (-85.0, 0.0, 25.0, 70.0)

def macro_bg(ctx, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    X.snow(ctx, T, 50, seed=13, layer_z=.5, a=.3, fall=-8)

def bone_cut(ctx, T, y=600, h=420):
    """Cut-away bone: surface line at y, spongy interior below."""
    bone_block(ctx, -40, y, 2000, h + 100, T, 21)
    ctx.move_to(-40, y + 6); ctx.line_to(1960, y + 6); stroke(ctx, "#FFFFFF", 3, .5)

def male(ctx, x, y, s, T, k=0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(.4 * math.sin(T * 2 + k)); ctx.scale(s, s)
    ell(ctx, 0, 0, 18, 9); fs(ctx, "#B07AE0", "#4A2A70", 2, a)
    ctx.move_to(-18, 0); ctx.curve_to(-30, 6 * math.sin(T * 6 + k), -38, -4, -46, 2 * math.sin(T * 6 + k)); stroke(ctx, "#B07AE0", 3, a)
    ell(ctx, 10, -2, 2.5, 2.5); fill(ctx, "#2A1440", a)
    ctx.restore()

# 55 SHIFT TWO card
@pshot(55, "dip", .3)
def s55(ctx, t, T):
    card_bg(ctx, T, "#FF4A3A")
    card3(ctx, T, ts(55) + .05, 2, "THE BONE EATERS", "SHIFT TWO CLOCKS IN", "#FF4A3A")

# 56 back to the red fur in Monterey Canyon
@pshot(56, "whip", .3)
def s56(ctx, t, T):
    P = real_map(ctx, T, MONT, labels=[("CALIFORNIA", -119.5, 37.6), ("PACIFIC OCEAN", -124.2, 34.6)], zoom=kf(T, [(ts(56), 1.0), (te(56), 1.35)]))
    map_pin(ctx, P, -122.0, 36.75, T, on(T, wd("monterey canyon", 56), .6))
    label(ctx, "MONTEREY CANYON · 2002", 960, 150, on(T, wd("monterey canyon", 56)), 40)
    u = on(T, wd("red fur", 56), .5)
    if u > 0: frame_in(ctx, 1300, 600, 480 * smooth(u), 270 * smooth(u), lambda c: [macro_bg(c, T), bone_cut(c, T, 620)] and [osedax(c, 200 + k * 220, 626, 1.1, T, 1, 0, 1, k) for k in range(8)], "#FF4A3A")

# 57 the bones came up - the fur was worms
@pshot(57)
def s57(ctx, t, T):
    column(ctx, T, kf(T, [(ts(57), 2800), (te(57), 900)]))
    y = kf(T, [(ts(57), 760), (te(57), 420)])
    rov(ctx, 860, y, .9, T, 1)
    ctx.save(); ctx.translate(1110, y + 100); ctx.rotate(-.15)
    rrect(ctx, -10, -20, 260, 46, 22); fs(ctx, BONE[0], BONE[2], 4)
    for k in range(9): osedax(ctx, 10 + k * 28, -18, .25, T, 1, 0, 1, k)
    ctx.restore()
    um = on(T, wd("worms", 57), .5)
    magnifier(ctx, 1400, 300, 230, um, lambda c: [macro_bg(c, T), bone_cut(c, T, 380, 200), osedax(c, 1400, 386, 1.2, T, 1, 0, 1, 4), osedax(c, 1300, 386, 1.0, T, 1, 0, 1, 5)])
    label(ctx, "WORMS", 1400, 620, um, 40, "#FF6A5A")

# 58 each red plume was a female, a few cm long, breathing
@pshot(58)
def s58(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    osedax(ctx, 820, 766, 3.2, T, 1, 0, 1, 1)
    for k in range(6):   # breathing: plumes pull oxygen, tiny current lines
        ph = (T * .6 + k / 6) % 1; ctx.move_to(1100 + 30 * k, 200 + 400 * ph); ctx.line_to(1060 + 30 * k, 230 + 400 * ph); stroke(ctx, "#BFE3EE", 3, .4 * (1 - ph))
    label(ctx, "FEMALE", 1340, 300, on(T, wd("female", 58)), 44, "#FF6A5A")
    u = on(T, wd("few centimeters", 58), .5)
    if u > 0:   # vertical size bar beside the worm, on the dark water so it reads
        e = ease_out(u); y0, y1 = 760, 760 - 610 * e; x = 1010
        ctx.move_to(x, y0); ctx.line_to(x, y1); stroke(ctx, "#FFC24A", 5)
        for yy in (y0, y1): ctx.move_to(x - 18, yy); ctx.line_to(x + 18, yy); stroke(ctx, "#FFC24A", 5)
        label(ctx, "A FEW CM", 1150, 470, u, 40, "#FFC24A")
    label(ctx, "PLUMES = GILLS", 1400, 640, on(T, wd("breathe", 58)), 34)

# 59 green roots grown into the skeleton, like a plant
@pshot(59)
def s59(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 440, 600)
    g = smooth(seg(T, wd("green roots", 59), wd("green roots", 59) + 2.2))
    osedax(ctx, 860, 446, 2.6, T, 1, max(.05, g), 1, 1)
    up = on(T, wd("like a plant", 59), .5)
    if up > 0:
        icon(ctx, "plant", 1560, 330, 1.6, T, "#6CCB5F", smooth(up)); ctx.move_to(1460, 520); ctx.line_to(1520, 880); stroke(ctx, "#6CCB5F", 6, smooth(up))
    label(ctx, "GREEN ROOTS INSIDE THE BONE", 960, 150, on(T, wd("green roots", 59)), 40, "#7FC27A")

# 60-61 they named it Osedax - Latin for bone devourer
def name_plate(ctx, T, t0, big, sub=None, t1=None, c="#FF4A3A"):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    for k in range(7): osedax(ctx, 180 + k * 260, 766, 1.0 + .3 * hash1(k, 2), T, 1, 0, .8, k)
    u = on(T, t0, .5)
    ctx.save(); ctx.translate(960, 220); kk = max(.05, back_out(min(1, u))); ctx.scale(kk, kk)
    text(ctx, big, 0, 40, 150, "#FFFFFF", "display", align="center", italic=True, a=smooth(u), shadow=("#000000", 0, 5, .6)); ctx.restore()
    if sub: label(ctx, sub, 960, 330, on(T, t1 or t0, .5), 44, c)

@pshot(60)
def s60(ctx, t, T): name_plate(ctx, T, wd("osedax", 60), "Osedax")

@pshot(61)
def s61(ctx, t, T):
    name_plate(ctx, T, ts(61) - 2, "Osedax", "LATIN: \"BONE DEVOURER\"", wd("bone devourer", 61))
    photo_pop(ctx, T, ts(61) + .1, te(61) - ts(61) - .1, "osedax", 1500, 560, 520, "REAL OSEDAX")

# 62 here's the strange part
@pshot(62)
def s62(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300); osedax(ctx, 960, 766, 3.0, T, 1, 0, 1, 3)
    dark(ctx, 960, 520, 600, .8)
    label(ctx, "THE STRANGE PART", 960, 150, on(T, wd("strange part", 62)), 44, "#FFC24A")

# 63-65 no mouth, no stomach, no gut
@pshot(63)
def s63(ctx, t, T): anatomy(ctx, T, [("MOUTH", wd("mouth", 63))])
@pshot(64)
def s64(ctx, t, T): anatomy(ctx, T, [("MOUTH", ts(64) - 1), ("STOMACH", wd("stomach", 64))])
@pshot(65)
def s65(ctx, t, T): anatomy(ctx, T, [("MOUTH", ts(65) - 2), ("STOMACH", ts(65) - 1), ("GUT", wd("gut", 65))])

# 66 so how do you eat bone with nothing to eat it with?
@pshot(66)
def s66(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 700, 360); osedax(ctx, 700, 706, 2.6, T, 1, 0, 1, 3)
    thought(ctx, 1300, 380, on(T, wd("how", 66), .4), "?")
    label(ctx, "HOW DO YOU EAT BONE?", 960, 150, on(T, wd("eat bone", 66)), 44)

# 67 you let something else do it for you
@pshot(67)
def s67(ctx, t, T):
    macro_bg(ctx, T)
    osedax(ctx, 620, 760, 2.4, T, 1, 1, 1, 3)
    u = on(T, wd("something else", 67), .5)
    text(ctx, "+", 960, 560, 160, "#FFFFFF", "display", align="center", a=smooth(u))
    for k in range(30):
        x = 1320 + 140 * math.cos(k * 2.4 + T * .5) * hash1(k, 3); y = 500 + 100 * math.sin(k * 1.7 + T * .6) * hash1(k, 4)
        ell(ctx, x, y, 12 * smooth(u), 7 * smooth(u)); fs(ctx, "#FFE27A", "#8A7020", 2, smooth(u))
    label(ctx, "A PARTNER", 1320, 760, u, 40, "#FFE27A")

# 68 acid dissolves its way into the bone
@pshot(68)
def s68(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 380, 640)
    ta = wd("acid", 68); u = smooth(seg(T, ta, te(68)))
    osedax(ctx, 860, 386, 2.4, T, 1, 1, 1, 1, acid=1)
    for k in range(12):   # pits dissolving in the bone around the roots
        x = 860 + 340 * math.cos(k * .55 + .2) * hash1(k, 5); y = 560 + 200 * hash1(k, 6); r = 30 * u * (.5 + hash1(k, 7))
        ell(ctx, x, y, r, r * .8); fill(ctx, "#5A4A30", .6)
    label(ctx, "ACID", 1500, 300, on(T, ta), 48, "#C8F26A")
    label(ctx, "DISSOLVES THE BONE", 1500, 380, on(T, wd("dissolves", 68)), 32)

# 69 bacteria in the roots break down the fat
@pshot(69)
def s69(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 300, 720)
    osedax(ctx, 700, 306, 2.2, T, 1, 1, 1, 1, bacteria=1)
    tb, tf = wd("bacteria", 69), wd("fat", 69)
    def inside(c):
        c.set_source(rad(1400, 600, 10, 300, [(0, "#2E6A3A", 1), (1, "#0E2A16", 1)])); c.paint()
        for k in range(26):
            x = 1400 + 220 * math.cos(k * 2.3 + T * .4) * hash1(k, 9); y = 600 + 180 * math.sin(k * 1.3 + T * .3) * hash1(k, 8)
            c.save(); c.translate(x, y); c.rotate(k); ell(c, 0, 0, 16, 7); fs(c, "#FFE27A", "#8A7020", 2); c.restore()
        f = 1 - smooth(seg(T, tf, tf + 2.5))
        for k in range(8):
            x = 1400 + 160 * math.cos(k * .8); y = 600 + 120 * math.sin(k * .8); r = 22 * f
            if r > 1: ell(c, x, y, r, r); fill(c, "#FFD27A", .9)
    magnifier(ctx, 1400, 600, 300, on(T, tb, .5), inside)
    label(ctx, "BACTERIA", 1400, 230, on(T, tb), 40, "#FFE27A")
    label(ctx, "EAT THE FAT", 960, 600, on(T, tf), 38)

# 70 the worm lives on what the bacteria make
@pshot(70)
def s70(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 380, 640)
    osedax(ctx, 960, 386, 2.4, T, 1, 1, 1, 1, bacteria=1)
    u = seg(T, wd("lives on", 70), te(70))
    for k in range(10):   # food flowing up the roots into the trunk
        ph = (T * .8 + k / 10) % 1
        ell(ctx, 960 + 120 * math.cos(k) * (1 - ph), 700 - 400 * ph, 7, 7); fill(ctx, "#FFE27A", smooth(u) * (1 - ph * .5))
    label(ctx, "FOOD", 1300, 300, on(T, wd("bacteria make", 70)), 44, "#FFE27A")

# 71 neither one could do this alone
@pshot(71)
def s71(ctx, t, T):
    macro_bg(ctx, T)
    osedax(ctx, 600, 760, 2.0, T, 1, 1, 1, 3)
    for k in range(20):
        x = 1320 + 120 * math.cos(k * 2.4 + T * .5) * hash1(k, 3); y = 520 + 90 * math.sin(k * 1.7 + T * .6) * hash1(k, 4)
        ell(ctx, x, y, 12, 7); fs(ctx, "#FFE27A", "#8A7020", 2)
    ctx.move_to(760, 560); ctx.curve_to(960, 420, 1100, 420, 1220, 520); stroke(ctx, "#FFFFFF", 5, .7)
    ctx.move_to(1220, 600); ctx.curve_to(1100, 700, 960, 700, 760, 640); stroke(ctx, "#FFFFFF", 5, .7)
    label(ctx, "NEITHER COULD DO IT ALONE", 960, 150, on(T, wd("neither", 71)), 42)

# 72 a second problem (the lab)
@pshot(72)
def s72(ctx, t, T):
    tp = wd("second problem", 72)
    lab_room(ctx, T, [("sci_c", 1100, "think", dict(r="chin"), (1, .4), False), ("sci_a", 600, "worried", dict(r="chest"), (1, 0), T > tp - .5 and T < tp + 1)])
    label(ctx, "PROBLEM #2", 960, 150, on(T, tp), 46, "#FFC24A")

# 73 every worm was female
@pshot(73)
def s73(ctx, t, T):
    macro_bg(ctx, T)
    tf = wd("female", 73)
    for k in range(12):
        x = 260 + (k % 6) * 280; y = 470 + (k // 6) * 360
        osedax(ctx, x, y, .9, T, 1, 0, 1, k)
        u = on(T, tf + k * .06, .3)
        ell(ctx, x + 70, y - 170, 26, 26); fs(ctx, "#FF6A5A", "#FFFFFF", 3, smooth(u))
        text(ctx, "F", x + 70, y - 158, 34, "#FFFFFF", "display", align="center", a=smooth(u))
    label(ctx, "EVERY ONE: FEMALE", 960, 150, on(T, tf), 42)

# 74 where were the males?
@pshot(74)
def s74(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    for k in range(5): osedax(ctx, 300 + k * 330, 766, 1.4, T, 1, 0, 1, k)
    mx = kf(T, [(ts(74), 300), (te(74), 1600)])
    magnifier(ctx, mx, 420, 170, 1, lambda c: [macro_bg(c, T), text(c, "?", mx, 450, 120, "#FFC24A", "display", align="center")])
    label(ctx, "WHERE ARE THE MALES?", 960, 150, on(T, wd("males", 74)), 42)

# 75-78 inside her tube: dozens of microscopic males that never leave
def tube_view(ctx, T, n_males, zoom_u=0.0):
    macro_bg(ctx, T); bone_cut(ctx, T, 900, 200)
    s = 3.4
    osedax(ctx, 700, 906, s, T, 1, 0, 1, 2)
    # transparent tube around the trunk
    rrect(ctx, 700 - 34, 906 - 120 * s - 10, 68, 120 * s + 10, 30); stroke(ctx, "#BFE3EE", 3, .6)
    for k in range(n_males):
        male(ctx, 700 - 14 + 28 * hash1(k, 3), 906 - 40 - (120 * s - 80) * hash1(k, 4), .6, T, k)

@pshot(75)
def s75(ctx, t, T):
    tube_view(ctx, T, int(6 * smooth(on(T, wd("inside her", 75), .8))))
    label(ctx, "INSIDE HER", 1300, 300, on(T, wd("inside her", 75)), 48, "#B07AE0")

@pshot(76)
def s76(ctx, t, T):
    n = int(kf(T, [(ts(76), 6), (wd("dozens", 76) + 1.5, 24, "out")]))
    tube_view(ctx, T, n)
    label(ctx, "DOZENS OF TINY MALES", 1300, 300, on(T, wd("dozens", 76)), 42, "#B07AE0")
    label(ctx, "IN HER TUBE", 1300, 380, on(T, wd("tube", 76)), 32)

@pshot(77)
def s77(ctx, t, T):
    tube_view(ctx, T, 24)
    magnifier(ctx, 1350, 480, 280, on(T, wd("microscopic", 77), .4), lambda c: [macro_bg(c, T)] + [male(c, 1350, 480, 5, T, 1)])
    label(ctx, "MICROSCOPIC", 1350, 880 - 40, on(T, wd("microscopic", 77)), 42, "#B07AE0")

@pshot(78)
def s78(ctx, t, T):
    tube_view(ctx, T, 24)
    for k, (wrd, s) in enumerate((("never grow up", "NEVER GROW UP"), ("never leave", "NEVER LEAVE"), ("make sperm", "ONE JOB: MAKE SPERM"))):
        label(ctx, s, 1360, 300 + k * 130, on(T, wd(wrd, 78)), 42, "#FFC24A" if k == 2 else "#FFFFFF")

# 79 a bigger question (three scientists)
@pshot(79)
def s79(ctx, t, T):
    lab_room(ctx, T, [("sci_a", 520, "think", dict(r="chin"), (1, -.3), False), ("sci_b", 960, "think", dict(r="head"), (0, -.4), False),
                      ("sci_c", 1400, "think", dict(r="chin"), (-1, -.3), False)], scope=False)
    thought(ctx, 960, 260, on(T, wd("bigger question", 79), .4), "?")

# 80 one weird worm in one canyon?
@pshot(80)
def s80(ctx, t, T):
    P = real_map(ctx, T, MONT, labels=[("CALIFORNIA", -119.5, 37.6)])
    map_pin(ctx, P, -122.0, 36.75, T, 1)
    label(ctx, "ONE WORM. ONE CANYON?", 960, 150, on(T, wd("one weird worm", 80)), 44)

# 81 or everywhere, waiting for whales to drop?
@pshot(81)
def s81(ctx, t, T):
    P = real_map(ctx, T, WORLD)
    te_ = wd("everywhere", 81)
    for k, (lon, lat) in enumerate(((-122, 36.7), (-40, 30), (-25, -20), (10, 62), (140, 35), (160, -30), (60, -35), (-150, 20), (-60, 55), (100, 5))):
        x, y = P.xy(lon, lat); u = on(T, te_ + k * .12, .3)
        text(ctx, "?", x, y, 60, "#FFC24A", "display", align="center", a=smooth(u), shadow=("#000000", 0, 3, .6))
    label(ctx, "EVERYWHERE?", 960, 150, on(T, te_), 46)

# 82 only one way to find out
@pshot(82)
def s82(ctx, t, T):
    split(ctx, T, 520)
    small_boat(ctx, 960, 520, 1.3, T)
    label(ctx, "ONLY ONE WAY TO FIND OUT", 960, 150, on(T, wd("one way", 82)), 44, "#FFC24A")

# 83 Sweden, October 2003, a stranded minke whale
@pshot(83)
def s83(ctx, t, T):
    P = real_map(ctx, T, SWE, labels=[("SWEDEN", 15.5, 62.0), ("NORWAY", 8.5, 61.0)], zoom=kf(T, [(ts(83), 1.0), (te(83), 1.25)]))
    map_pin(ctx, P, 11.45, 58.25, T, on(T, wd("sweden", 83), .6))
    label(ctx, "OCTOBER 2003", 960, 150, on(T, wd("october", 83)), 40)
    u = on(T, wd("minke whale", 83), .5)
    if u > 0:
        def beach(c):
            c.set_source(lin(0, 0, 0, 600, [(0, "#9FC8DC", 1), (1, "#E8F2F6", 1)])); c.paint()
            c.rectangle(0, 600, W, 480); fill(c, "#D9C9A0"); c.rectangle(0, 560, W, 60); fill(c, "#5A8AA8")
            sinking_whale(c, T, 960, 640, .55, .03)
        frame_in(ctx, 1240, 560, 600 * smooth(u), 338 * smooth(u), beach, "#FFFFFF")
        label(ctx, "STRANDED MINKE WHALE", 1540, 520, u, 30)

# 84 towed it out into a fjord, sank it 125 m down, left it there
@pshot(84)
def s84(ctx, t, T):
    tt, tsk = wd("towed", 84), wd("sank", 84)
    sea = 380
    split(ctx, T, sea, deep=.7)
    for k in range(2):   # fjord cliffs
        sd = k * 2 - 1; ctx.move_to(960 + sd * 960, 0); ctx.line_to(960 + sd * 760, sea); ctx.line_to(960 + sd * 960, H); fill(ctx, "#3A4A40")
    bx = kf(T, [(ts(84), 300), (tsk, 900, "io")])
    small_boat(ctx, bx, sea, .9, T)
    wy = kf(T, [(ts(84), sea + 50), (tsk, sea + 50), (tsk + 2.5, 900, "in")])
    sinking_whale(ctx, T, bx + 380 if T < tsk else 1280, wy, .28, .15 * seg(T, tsk, tsk + 2.5))
    if T < tsk: ctx.move_to(bx + 160, sea - 10); ctx.line_to(bx + 290, wy - 20); stroke(ctx, "#E8D9A0", 3, .9)
    waterline(ctx, T, sea, .15)
    d = kf(T, [(tsk, 0), (tsk + 2.5, 125, "in")])
    if T > tsk: depth_gauge(ctx, 110, 130, d, "FJORD FLOOR" if d > 120 else "SINKING")
    label(ctx, "TOWED OUT", 960, 150, on(T, tt), 40)
    label(ctx, "LEFT THERE", 1500, 300, on(T, wd("left it there", 84)), 38, "#FFC24A")

# 85 ten months later
@pshot(85)
def s85(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#16283A", 1), (1, "#02060A", 1)])); ctx.paint()
    u = seg(T, wd("ten months", 85), wd("ten months", 85) + 1.4)
    mo = ("NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG")[min(9, int(10 * u))]
    rrect(ctx, 800, 300, 320, 360, 18); fs(ctx, "#F4F1E8", "#1A1622", 6); ctx.rectangle(800, 300, 320, 80); fill(ctx, "#C0392B")
    text(ctx, mo, 960, 560, 110, "#1A1622", "display", align="center")
    bignum(ctx, "10 MONTHS LATER", 960, 860, on(T, wd("ten months", 85), .5), 70, plate=False)

# 86 the bones were covered in Osedax
@pshot(86)
def s86(ctx, t, T):
    seafloor(ctx, T, FLOOR, light=(960, 640, 900))
    skeleton(ctx, 1000, FLOOR - 175 * .5, .5, T, osedax=smooth(seg(T, ts(86), wd("covered", 86) + .5)))
    rov(ctx, 300, 260, .5, T, 1)
    label(ctx, "COVERED IN OSEDAX", 960, 150, on(T, wd("covered", 86)), 44, "#FF6A5A")

# 87 a brand-new species, first in the Atlantic, far shallower
@pshot(87)
def s87(ctx, t, T):
    P = real_map(ctx, T, ATL, labels=[("ATLANTIC OCEAN", -38, 30)])
    map_pin(ctx, P, 11.45, 58.25, T, 1)
    wt.stamp(ctx, 1100, 300, "NEW SPECIES", T, wd("brand new species", 87), size=80)
    label(ctx, "FIRST EVER IN THE ATLANTIC", 700, 820, on(T, wd("first ever", 87)), 38)
    u = on(T, wd("far shallower", 87), .5)
    if u > 0:
        rrect(ctx, 1260, 520, 560, 300, 16); fill(ctx, "#05101A", .8 * smooth(u))
        for k, (lab_, d, c) in enumerate((("SWEDEN", 125, "#FFC24A"), ("MONTEREY", 2891, "#7FE3FF"))):
            x = 1360 + k * 260; hh = 220 * d / 2891
            ctx.rectangle(x, 560, 80, max(6, hh)); fill(ctx, c, smooth(u))
            text(ctx, f"{d:,} m", x + 40, 560 + max(6, hh) + 34, 26, "#FFFFFF", "mono", align="center", a=smooth(u))
            text(ctx, lab_, x + 40, 550, 24, c, "cond", bold=True, align="center", a=smooth(u))

# 88-90 named after what it looks like: Osedax mucofloris, the bone-eating snot flower
def snot(ctx, x, y, s, T, a=1.0):
    for k in range(9):
        ang = -math.pi / 2 + (k - 4) * .32
        r = 120 * s * (1 + .08 * math.sin(T * 2 + k))
        ell(ctx, x + r * math.cos(ang), y + r * math.sin(ang), 40 * s, 24 * s); fill(ctx, "#DDEFC6", .16 * a)
    ell(ctx, x, y - 60 * s, 90 * s, 70 * s); fill(ctx, "#E8F4D6", .12 * a)

@pshot(88)
def s88(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    osedax(ctx, 960, 766, 3.0, T, 1, 0, 1, 2)
    snot(ctx, 960, 400, 2.0, T, smooth(on(T, wd("looks like", 88), 1)))
    label(ctx, "NAMED FOR HOW IT LOOKS", 960, 150, on(T, wd("named it", 88)), 40)

@pshot(89)
def s89(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    osedax(ctx, 960, 766, 3.0, T, 1, 0, 1, 2); snot(ctx, 960, 400, 2.0, T)
    u = seg(T, wd("mucofloris", 89), wd("mucofloris", 89) + .8)
    rrect(ctx, 460, 120, 1000, 130, 16); fill(ctx, "#05101A", .7)
    text(ctx, typed("Osedax mucofloris", max(u, .35)), 960, 210, 84, "#FFFFFF", "display", italic=True, align="center")

@pshot(90)
def s90(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 760, 300)
    osedax(ctx, 960, 766, 3.0, T, 1, 0, 1, 2); snot(ctx, 960, 400, 2.0, T)
    rrect(ctx, 460, 120, 1000, 130, 16); fill(ctx, "#05101A", .7)
    text(ctx, "Osedax mucofloris", 960, 210, 84, "#FFFFFF", "display", italic=True, align="center")
    label(ctx, "THE BONE-EATING SNOT FLOWER", 960, 880 - 40, on(T, wd("snot flower", 90)), 46, "#C8F26A")

# 91 not a fluke
@pshot(91)
def s91(ctx, t, T):
    P = real_map(ctx, T, WORLD)
    for lon, lat in ((-122.0, 36.75), (11.45, 58.25)): map_pin(ctx, P, lon, lat, T, 1)
    tick(ctx, 960, 520, 220, a=smooth(on(T, wd("fluke", 91), .4)))
    label(ctx, "NOT A FLUKE", 960, 150, on(T, wd("fluke", 91)), 46)

# 92 somehow, across whole oceans, they find the bones
@pshot(92)
def s92(ctx, t, T):
    P = real_map(ctx, T, WORLD)
    src = [P.xy(-122.0, 36.75), P.xy(11.45, 58.25)]
    dst = [P.xy(-150, 10), P.xy(-30, 20), P.xy(-20, -30), P.xy(150, 25), P.xy(70, -25), P.xy(-80, -40)]
    u = seg(T, wd("whole oceans", 92), te(92))
    for k, (dx, dy) in enumerate(dst):
        sx, sy = src[k % 2]; v = smooth(clamp(u * 1.6 - k * .1))
        ctx.move_to(sx, sy); ctx.line_to(sx + (dx - sx) * v, sy + (dy - sy) * v); ctx.set_dash([8, 10]); stroke(ctx, "#FF6A5A", 3, .9); ctx.set_dash([])
        if v > .95:
            ctx.save(); ctx.translate(dx, dy); ctx.scale(.06, .06); skeleton_raw(ctx, 0, 0, 1, T); ctx.restore()
    label(ctx, "THEY FIND THE BONES", 960, 150, on(T, wd("find the bones", 92)), 42)

# 93 even the snot flower doesn't finish the job
@pshot(93)
def s93(ctx, t, T):
    floor_scene(ctx, T, osedax=.8)
    label(ctx, "NOT FINISHED", 960, 150, on(T, wd("finish the job", 93)), 44)

# 94 a third shift that can outlast every human watching it
@pshot(94)
def s94(ctx, t, T):
    floor_scene(ctx, T, osedax=.6, mats=.2 * seg(T, ts(94), te(94)))
    dark(ctx, 960, 620, 900, .55)
    st.person(ctx, 260, 980, .9, T, "sci_c", 1, "tired" if T > wd("outlast", 94) else "neutral", dict(r="chin"), look=(1, .2), shadow=False)
    icon(ctx, "clock", 260, 380, 1.4, T * 8 * (T > wd("outlast", 94)), "#E6F6FF")
    label(ctx, "SHIFT 3 OUTLASTS ANY HUMAN", 1100, 150, on(T, wd("outlast", 94)), 40, "#7FE3FF")

# ---------------- sound for act 3
film.bed("underwater", ts(55), ts(95), .45).bed("tense", ts(62), ts(72), .2).bed("room", ts(72), ts(73), .4).bed("room", ts(79), ts(80), .4)
film.bed("surface", ts(82), ts(85), .5).bed("wind", ts(82), ts(85), .25).bed("hopeful", ts(86), ts(92), .2)
film.cue(ts(55), "boom", weight=1.4, gain=.7).cue(ts(55) + .05, "whoosh", gain=.4)
film.cue(ts(56), "whoosh", gain=.4).cue(wd("monterey canyon", 56), "pop", gain=.4)
film.cue(wd("worms", 57), "riser", dur=.8, gain=.35)
film.cue(wd("green roots", 59), "data", dur=1.5, gain=.25)
film.cue(wd("osedax", 60), "boom", weight=1.0, gain=.5)
for i, p in ((63, "mouth"), (64, "stomach"), (65, "gut")): film.cue(wd(p, i), "glitch", gain=.35)
film.cue(wd("acid", 68), "bubbles", gain=.45)
film.cue(wd("female", 73), "pop", gain=.35)
film.cue(wd("inside her", 75), "riser", dur=.8, gain=.35).cue(wd("microscopic", 77), "tick", gain=.5)
film.cue(wd("everywhere", 81), "data", dur=1.0, gain=.3)
film.cue(wd("sweden", 83), "pop", gain=.4)
film.cue(wd("sank", 84), "splash", gain=.6).cue(wd("sank", 84) + .2, "bubbles", gain=.5)
film.cue(wd("ten months", 85), "tick", gain=.5)
film.cue(wd("brand new species", 87), "sfx", file="impactwood-heavy-000", gain=.7)
film.cue(wd("snot flower", 90), "pop", gain=.45)
film.cue(wd("outlast", 94), "heartbeat", gain=.45)
