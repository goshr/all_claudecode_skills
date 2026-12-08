"""Shots 95-140: shift three (the night shift), deep time, the whaling twist, payoff and the comment question."""
from fx import *
from fb import card_bg
from fc import macro_bg, bone_cut, WORLD

NATL = (-80.0, 20.0, 20.0, 72.0)

# 95 SHIFT THREE card
@pshot(95, "dip", .3)
def s95(ctx, t, T):
    card_bg(ctx, T, "#7FE3FF")
    card3(ctx, T, ts(95) + .05, 3, "THE NIGHT SHIFT", "THE SLOWEST CREW OF ALL", "#7FE3FF")

def bone_inside(ctx, T, bact=1.0, fat=1.0, gas=0.0):
    macro_bg(ctx, T); bone_cut(ctx, T, 420, 620)
    for k in range(int(60 * bact)):
        x = 80 + 1760 * hash1(k, 31); y = 480 + 520 * hash1(k, 32)
        ctx.save(); ctx.translate(x + 4 * math.sin(T + k), y); ctx.rotate(k); ell(ctx, 0, 0, 10, 4.5); fs(ctx, "#9FE8C8", "#2A6A50", 1.5); ctx.restore()
    for k in range(14):
        x = 200 + 1500 * hash1(k, 41); y = 520 + 440 * hash1(k, 42); r = 22 * fat * (.6 + .6 * hash1(k, 43))
        if r > 1: ell(ctx, x, y, r, r); fill(ctx, "#FFD27A", .85)
    if gas > 0:
        for k in range(26):
            ph = (T * .35 + k / 26) % 1; x = 120 + 1680 * hash1(k, 51) + 20 * math.sin(T * 2 + k)
            y = 440 - 340 * ph; r = 6 + 10 * hash1(k, 52)
            ell(ctx, x, y, r, r); fs(ctx, "#E8F07A", "#9AA040", 1.5, .7 * gas * (1 - ph))

# 96 bacteria inside the bones keep breaking down the fat
@pshot(96)
def s96(ctx, t, T):
    u = seg(T, wd("bacteria", 96), te(96))
    bone_inside(ctx, T, bact=.2 + .8 * smooth(u), fat=1 - .5 * u)
    # "once the scavengers and the worms are done": the last hagfish swims off, the last worm withers
    ws, ww = wdo("scavengers", 96, ts(96) + .3), wdo("worms", 96, ts(96) + 1.2)
    out = 1 - smooth(seg(T, ws, ws + 2.6))
    if out > 0: hagfish(ctx, 700 + 1300 * (1 - out), 300 - 20 * math.sin(T * 2), .8, T, 0, out, 3)
    wither = smooth(seg(T, ww, ww + 1.6))
    if wither < 1: osedax(ctx, 1300, 420, 1.1 * (1 - .6 * wither), T, 1 - wither, 1, 1 - wither, 2)
    for k, (txt, tw) in enumerate((("SCAVENGERS: DONE", ws), ("WORMS: DONE", ww))):
        a = on(T, tw) * (1 - on(T, wd("bacteria", 96) - .2))
        label(ctx, txt, 700 + 520 * k, 150, a, 36, "#9FB4C2")
    label(ctx, "BACTERIA INSIDE THE BONES", 960, 150, on(T, wd("bacteria", 96)), 40, "#9FE8C8")
    label(ctx, "BREAKING DOWN THE LAST FAT", 960, 240, on(T, wd("breaking down", 96)), 32)

# 97 they give off a gas
@pshot(97)
def s97(ctx, t, T):
    bone_inside(ctx, T, fat=.5, gas=smooth(seg(T, wd("gas", 97) - .5, wd("gas", 97) + 1)))
    label(ctx, "A GAS", 960, 150, on(T, wd("gas", 97)), 44, "#E8F07A")

# 98 hydrogen sulfide
@pshot(98)
def s98(ctx, t, T):
    bone_inside(ctx, T, fat=.45, gas=1)
    u = on(T, wd("hydrogen sulfide", 98), .5)
    if u > 0:
        a = smooth(u); cx, cy = 960, 300
        for sd in (-1, 1):
            ctx.move_to(cx, cy); ctx.line_to(cx + sd * 120, cy + 80); stroke(ctx, "#FFFFFF", 10, a)
            ell(ctx, cx + sd * 120, cy + 80, 38 * a, 38 * a); fs(ctx, "#F4F6F8", "#1A2028", 3, a); text(ctx, "H", cx + sd * 120, cy + 94, 36, "#1A2028", "display", align="center", a=a)
        ell(ctx, cx, cy, 64 * a, 64 * a); fs(ctx, "#F2D23A", "#6A5A10", 4, a); text(ctx, "S", cx, cy + 22, 60, "#3A3010", "display", align="center", a=a)
        label(ctx, "HYDROGEN SULFIDE · H2S", 960, 500 - 20, u, 40)

# 99 rotten-egg gas from volcanic vents
@pshot(99)
def s99(ctx, t, T):
    seafloor(ctx, T, 820, snow=True)
    vent(ctx, 700, 840, T, 1.1); vent(ctx, 1200, 850, T, .8)
    label(ctx, "ROTTEN EGG GAS", 960, 150, on(T, wd("rotten egg", 99)), 42, "#E8F07A")
    label(ctx, "VOLCANIC VENTS", 1500, 400, on(T, wd("volcanic vents", 99)), 36)

# 100 to most animals that gas is poison
@pshot(100)
def s100(ctx, t, T):
    seafloor(ctx, T, 820, snow=True); vent(ctx, 960, 840, T, 1.0)
    tp = wd("poison", 100)
    x = kf(T, [(ts(100), 1200), (tp, 1250), (te(100), 1650, "in")])
    grenadier(ctx, x, 420, .8, T, flip=T < tp, a=1 - .5 * seg(T, te(100) - .8, te(100)))
    u = on(T, tp, .4)
    ctx.save(); ctx.translate(560, 380); ctx.scale(max(.01, smooth(u)), max(.01, smooth(u)))
    ell(ctx, 0, -10, 70, 64); fs(ctx, "#F4F1E8", "#1A1622", 5); ell(ctx, -26, -14, 16, 18); fill(ctx, "#1A1622"); ell(ctx, 26, -14, 16, 18); fill(ctx, "#1A1622")
    rrect(ctx, -34, 40, 68, 36, 8); fs(ctx, "#F4F1E8", "#1A1622", 5); ctx.restore()
    label(ctx, "POISON", 560, 560, u, 44, "#FF4A3A")

# 101 but some deep-sea life runs on it
@pshot(101)
def s101(ctx, t, T):
    bone_inside(ctx, T, fat=.4, gas=1)
    u = smooth(on(T, wd("runs on it", 101), .8))
    glow(ctx, 960, 700, 700, "#9FE8C8", .35 * u)
    label(ctx, "SOME LIFE RUNS ON IT", 960, 150, on(T, wd("runs on it", 101)), 42, "#9FE8C8")

# 102 bacteria use it for energy the way plants use sunlight
@pshot(102)
def s102(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    ctx.move_to(960, 120); ctx.line_to(960, 940); stroke(ctx, "#FFFFFF", 3, .3)
    up = on(T, wd("plants", 102), .5); ub = on(T, wd("bacteria", 102), .5)
    icon(ctx, "sun", 480, 300, 1.6, T, "#FFD45A", smooth(up)); icon(ctx, "plant", 480, 620, 2.0, T, "#6CCB5F", smooth(up))
    label(ctx, "SUNLIGHT FEEDS PLANTS", 480, 860 - 40, up, 34)
    for k in range(18):
        x = 1440 + 120 * math.cos(k * 2.4 + T * .5) * hash1(k, 3); y = 620 + 80 * math.sin(k * 1.7 + T * .6) * hash1(k, 4)
        ctx.save(); ctx.translate(x, y); ctx.rotate(k); ell(ctx, 0, 0, 14, 6); fs(ctx, "#9FE8C8", "#2A6A50", 2, smooth(ub)); ctx.restore()
    for k in range(8):
        ph = (T * .4 + k / 8) % 1; ell(ctx, 1440 + 60 * math.sin(k), 420 - 120 * ph, 10, 10); fs(ctx, "#E8F07A", "#9AA040", 1.5, smooth(ub) * (1 - ph))
    label(ctx, "H2S FEEDS BACTERIA", 1440, 860 - 40, ub, 34, "#9FE8C8")
    label(ctx, "ENERGY", 960, 150, on(T, wd("energy", 102)), 44, "#FFC24A")

# 103-108 a whole new community moves in: mats, clams, mussels, snails, a reef
def reef_scene(ctx, T, mats, reef, lab_=None, lab_t=None, c="#FFFFFF"):
    floor_scene(ctx, T, osedax=.25, mats=mats, reef=reef, light=(960, 640, 1000))
    if lab_: label(ctx, lab_, 960, 150, on(T, lab_t), 44, c)

@pshot(103)
def s103(ctx, t, T):
    reef_scene(ctx, T, .25 * seg(T, wd("community", 103), te(103)), 0, "A WHOLE NEW COMMUNITY", wd("community", 103))
    minisub(ctx, 260, 300, .38, T, look=.8, expr="wow", beam_len=650)
@pshot(104)
def s104(ctx, t, T):
    reef_scene(ctx, T, .25 + .75 * smooth(seg(T, wd("white mats", 104), te(104))), 0, "WHITE BACTERIAL MATS", wd("white mats", 104))
    photo_pop(ctx, T, wd("white mats", 104) + .2, te(104) - wd("white mats", 104) - .2, "mats", 1500, 400, 500)
@pshot(105)
def s105(ctx, t, T): reef_scene(ctx, T, 1, .33 * smooth(seg(T, wd("clams", 105), wd("clams", 105) + .6)), "CLAMS", wd("clams", 105))
@pshot(106)
def s106(ctx, t, T): reef_scene(ctx, T, 1, .33 + .33 * smooth(seg(T, wd("mussels", 106), wd("mussels", 106) + .6)), "MUSSELS", wd("mussels", 106))
@pshot(107)
def s107(ctx, t, T): reef_scene(ctx, T, 1, .66 + .34 * smooth(seg(T, wd("snails", 107), wd("snails", 107) + .6)), "SNAILS", wd("snails", 107))
@pshot(108)
def s108(ctx, t, T):
    reef_scene(ctx, T, 1, 1, "A REEF ON A DEAD WHALE", wd("little reef", 108), "#7FE3FF")
    minisub(ctx, 260, 300, .38, T, look=.8, expr="wow", beam_len=650)

# 109 fifty years or more
@pshot(109)
def s109(ctx, t, T):
    reef_scene(ctx, T, 1, 1); dark(ctx, 960, 640, 900, .5)
    u = seg(T, wd("fifty years", 109), wd("fifty years", 109) + 1.4)
    wt.counter(ctx, 660, 120, 600, 200, "THE REEF KEEPS GOING", 0, 50, smooth(u), "{:,.0f}", c="#7FE3FF", unit="YEARS +")

# 110 a whale that died before you were born could still be feeding things now
@pshot(110)
def s110(ctx, t, T):
    reef_scene(ctx, T, 1, 1); dark(ctx, 960, 640, 900, .45)
    u = smooth(seg(T, wd("before you were born", 110), wd("right now", 110)))
    rrect(ctx, 300, 120, 1320, 260, 18); fill(ctx, "#05101A", .75)
    ctx.move_to(380, 250); ctx.line_to(1540, 250); stroke(ctx, "#7FE3FF", 4)
    text(ctx, "WHALE DIES", 380, 205, 30, "#FFFFFF", "cond", bold=True)
    bx = 380 + 600 * u; ell(ctx, bx, 250, 12, 12); fill(ctx, "#FFC24A")
    if u > .02: text(ctx, "YOU ARE BORN", 980, 205, 30, "#FFC24A", "cond", bold=True, align="center", a=smooth(seg(u, .5, 1)))
    text(ctx, "NOW: STILL FEEDING", 1540, 205, 30, "#7FE3FF", "cond", bold=True, align="right", a=smooth(on(T, wd("right now", 110))))
    st.person(ctx, bx, 362, .16 + .06 * u, T, "sci_b", 1, "happy", shadow=False, a=smooth(seg(u, .4, .7)))

# 111-112 nearly 500 species, at least 100 found nowhere else
def species_grid(ctx, T, n_on, hi=0):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    for k in range(n_on):
        x = 170 + (k % 25) * 66; y = 300 + (k // 25) * 32
        c = "#FFC24A" if k < hi else "#7FE3FF"
        kind = k % 4
        if kind == 0: ell(ctx, x, y, 14, 8); fill(ctx, c, .9)
        elif kind == 1: ell(ctx, x, y, 9, 9); fill(ctx, c, .9)
        elif kind == 2: ctx.move_to(x - 14, y); ctx.line_to(x + 14, y); stroke(ctx, c, 5, .9)
        else: poly(ctx, [(x, y - 10), (x + 10, y + 8), (x - 10, y + 8)]); fill(ctx, c, .9)

@pshot(111)
def s111(ctx, t, T):
    u = seg(T, wd("five hundred", 111), wd("five hundred", 111) + 2)
    species_grid(ctx, T, int(500 * smooth(u)))
    bignum(ctx, f"~{int(500 * smooth(u))} SPECIES", 960, 220, on(T, wd("five hundred", 111), .4), 70, c="#7FE3FF", plate=True)

@pshot(112)
def s112(ctx, t, T):
    u = seg(T, wd("hundred", 112), wd("hundred", 112) + 1.2)
    species_grid(ctx, T, 500, int(100 * smooth(u)))
    bignum(ctx, "100+ LIVE NOWHERE ELSE", 960, 220, on(T, wd("hundred", 112), .4), 66, plate=True)

# 113 their entire world is dead whales
@pshot(113)
def s113(ctx, t, T):
    seafloor(ctx, T, FLOOR)
    skeleton(ctx, 960, FLOOR - 175 * .35, .35, T, osedax=.5, mats=1, reef=1)
    lit(ctx, 960, 700, 420, .7); dark(ctx, 960, 700, 420, .96)
    label(ctx, "THEIR ENTIRE WORLD", 960, 150, on(T, wd("entire world", 113)), 44)

# 114-116 deep time: fossils, plesiosaurs, sea turtles, 100 million years
@pshot(114)
def s114(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#3A2E20", 1), (1, "#0A0804", 1)])); ctx.paint()
    u = smooth(seg(T, ts(114), te(114)))
    ctx.move_to(160, 540); ctx.line_to(1760, 540); stroke(ctx, "#E8D2A0", 5)
    for k, (yr, lab_) in enumerate(((0, "TODAY"), (50, "50 MYA: FIRST WHALES"), (100, "100 MYA"))):
        x = 1760 - 1600 * yr / 100
        ell(ctx, x, 540, 12, 12); fill(ctx, "#E8D2A0")
        text(ctx, lab_, x, 600, 28, "#E8D2A0", "cond", bold=True, align="center", a=smooth(seg(u, k * .25, k * .25 + .3)))
    mx = 1760 - 1600 * u; poly(ctx, [(mx, 510), (mx - 14, 480), (mx + 14, 480)]); fill(ctx, "#FFC24A")
    label(ctx, "A VERY LONG TIME", 960, 150, on(T, wd("long time", 114)), 42)

@pshot(115)
def s115(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#4A3A28", 1), (1, "#120E08", 1)])); ctx.paint()
    rrect(ctx, 160, 520, 820, 380, 20); ctx.set_source(lin(0, 520, 0, 900, [(0, "#B8A47E", 1), (1, "#6E5E44", 1)])); ctx.fill()   # rock slab
    ctx.save(); ctx.translate(560, 720); ctx.rotate(-.1); rrect(ctx, -300, -40, 600, 80, 40); fs(ctx, "#DCCBA4", "#5A4A30", 4); ctx.restore()  # fossil bone
    ub = on(T, wd("boreholes", 115), .6)
    for k in range(12):
        x = 300 + 520 * hash1(k, 61); y = 700 + 40 * (hash1(k, 62) - .5) - (x - 560) * .1; r = 7 * smooth(seg(ub, k / 14, k / 14 + .3))
        ell(ctx, x, y, r, r); fill(ctx, "#2A1E10")
    label(ctx, "OSEDAX BOREHOLES IN FOSSIL BONE", 570, 470, ub, 30)
    up = on(T, wd("plesiosaurs", 115), .5); plesiosaur(ctx, 1420, 430, .55, T, a=smooth(up))
    label(ctx, "PLESIOSAURS", 1420, 300, up, 32)
    ut = on(T, wd("sea turtles", 115), .5)
    if ut > 0:
        a = smooth(ut); ctx.save(); ctx.translate(1420, 760)
        ell(ctx, 0, 0, 120, 70); fs(ctx, "#6A7A4A", "#2A3018", 4, a)
        for k in range(6): ell(ctx, -60 + (k % 3) * 60, -20 + (k // 3) * 40, 22, 16); stroke(ctx, "#3A4428", 3, a)
        ell(ctx, 150, -10, 34, 26); fs(ctx, "#8A9A60", "#2A3018", 3, a)
        for sd in (-1, 1): ctx.move_to(60, sd * 50); ctx.line_to(110, sd * 110); stroke(ctx, "#8A9A60", 18, a)
        ctx.restore()
        label(ctx, "SEA TURTLES", 1420, 900 - 20, ut, 32)
    label(ctx, "~100 MILLION YEARS OLD", 960, 150, on(T, wd("million years", 115)), 42, "#FFC24A")

@pshot(116)
def s116(ctx, t, T):
    seafloor(ctx, T, FLOOR, light=(960, 640, 800))
    tb = wd("big bodies", 116)
    y = kf(T, [(ts(116), 300), (tb, 300), (tb + 2.5, 700, "in")])
    plesiosaur(ctx, 960, y, .9, T, dead=True)
    eyes(ctx, T, wd("waiting", 116) - .3, n=10, seed=7)
    label(ctx, "BEFORE ANY WHALES EXISTED", 960, 150, on(T, wd("long before", 116)), 40)

# 117 an uncomfortable question
@pshot(117, "dip", .3)
def s117(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#2A1414", 1), (1, "#050202", 1)])); ctx.paint()
    label(ctx, "AN UNCOMFORTABLE QUESTION", 960, 540, on(T, wd("uncomfortable", 117)), 52, "#FF6A5A")

# 118 what happens to them when the whales disappear?
@pshot(118)
def s118(ctx, t, T):
    td = wd("disappear", 118)
    fade = 1 - smooth(seg(T, td, td + 1.2))
    seafloor(ctx, T, FLOOR, light=(960, 640, 900))
    ctx.save(); ctx.push_group(); skeleton(ctx, 960, FLOOR - 175 * .55, .55, T, osedax=.5, mats=1, reef=1); ctx.pop_group_to_source(); ctx.paint_with_alpha(max(.08, fade)); ctx.restore()
    label(ctx, "100 SPECIES · ONE HOME", 960, 150, on(T, wd("hundred species", 118)), 40)
    if fade < 1: text(ctx, "?", 960, 520, 200, "#FF6A5A", "display", align="center", a=1 - fade)

# 119 because for a while, they did (whaling)
@pshot(119)
def s119(ctx, t, T):
    seascape(ctx, T, 560, "dusk", sepia=.5)
    whaleboat(ctx, 760, 560, T, 1.3, crew=4, harpoon=smooth(seg(T, wd("they did", 119), wd("they did", 119) + .5)))
    surface_whale(ctx, T, 1400, 560, .35, flip=True, wet=.6, amp=.05)
    label(ctx, "THEY DID", 960, 150, on(T, wd("they did", 119)), 46, "#FF6A5A")

# 120 Manim insert: commercial whaling cut great whales by 2/3 to 90%
@pshot(120, "dip", .3)
def s120(ctx, t, T): insert(ctx, "WhalingCut", T, ts(120))

# 121 fewer living whales means fewer dying ones
@pshot(121)
def s121(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    u = smooth(seg(T, ts(121), wd("dying", 121) + .6))
    for k in range(10):
        a = 1 if k < 10 - 7 * u else .15
        x = 240 + (k % 5) * 360; y = 380 + (k // 5) * 300
        sinking_whale(ctx, T, x, y, .14, 0) if a == 1 else None
        if a < 1: ctx.save(); ctx.push_group(); sinking_whale(ctx, T, x, y, .14, 0); ctx.pop_group_to_source(); ctx.paint_with_alpha(.12); ctx.restore()
    label(ctx, "FEWER LIVING WHALES", 560, 150, on(T, wd("fewer living", 121)), 36)
    label(ctx, "= FEWER DYING ONES", 1360, 150, on(T, wd("dying", 121)), 36, "#FF6A5A")

# 122 fewer bodies reaching the sea floor
@pshot(122)
def s122(ctx, t, T):
    seafloor(ctx, T, 760)
    for k, x in enumerate((360, 1500)):
        ctx.save(); ctx.translate(x, 700); ctx.scale(.22, .22); skeleton_raw(ctx, 0, 0, 1, T, mats=1, reef=1); ctx.restore()
    for k in range(5):
        x = 200 + k * 380; ctx.move_to(x - 30, 720); ctx.line_to(x + 30, 780); ctx.move_to(x + 30, 720); ctx.line_to(x - 30, 780)
        stroke(ctx, "#FF4A3A", 6, .6 * smooth(on(T, wd("sea floor", 122) + k * .1, .3)))
    label(ctx, "FEWER BODIES ON THE FLOOR", 960, 150, on(T, wd("fewer bodies", 122)), 40)

# 123 scientists modelled what that did to the deep
@pshot(123)
def s123(ctx, t, T):
    def scr(c):
        c.set_source_rgb(.04, .086, .125); c.paint()
        u = smooth(seg(T, wd("modeled", 123), wd("modeled", 123) + 1.4))
        c.move_to(160, 900); c.line_to(1760, 900); c.move_to(160, 900); c.line_to(160, 160); stroke(c, "#9FB4C2", 8)
        pts = [(160 + 1600 * k / 40, 260 + 560 * (k / 40) ** .6) for k in range(int(41 * u))]
        if len(pts) > 1: poly(c, pts, False); stroke(c, "#FF6A5A", 14)
        text(c, "WHALE-FALL HABITAT", 200, 220, 60, "#FFFFFF", "cond", bold=True)
        aa = smooth(seg(T, wd("modeled", 123) + 1.4, wd("modeled", 123) + 1.8))
        if u >= 1 and aa > 0:
            c.push_group()
            c.move_to(1640, 560); c.line_to(1640, 740); stroke(c, "#FF6A5A", 16)
            c.move_to(1590, 690); c.line_to(1640, 750); c.line_to(1690, 690); stroke(c, "#FF6A5A", 16)
            c.pop_group_to_source(); c.paint_with_alpha(aa)
    desk_room(ctx, T, scr, [("sci_a", 380, "think", dict(r="chin"), (1, -.2), False), ("sci_c", 1560, "worried", dict(r="chest"), (-1, -.2), False)])
    label(ctx, "THE MODEL", 960, 720, on(T, wd("modeled", 123)), 40)

# 124 some species have probably already gone extinct
@pshot(124)
def s124(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    osedax(ctx, 420, 700, 1.4, T, 1, 0, .8, 3); crab(ctx, 960, 680, 2.2, T, .8)
    shellfish(ctx, 1480, 700, 1.4, T, .8)
    te_ = wd("extinct", 124)
    for k, x in enumerate((420, 960, 1480)): wt.stamp(ctx, x, 520, "EXTINCT?", T, te_ + k * .25, size=60)
    label(ctx, "PROBABLY ALREADY GONE", 960, 150, on(T, wd("probably", 124)), 42, "#FF6A5A")

# 125 especially the North Atlantic, hunted out first
@pshot(125)
def s125(ctx, t, T):
    P = real_map(ctx, T, NATL, labels=[("NORTH ATLANTIC", -38, 45)])
    u = on(T, wd("north atlantic", 125), .8)
    x0, y0 = P.xy(-60, 62); x1, y1 = P.xy(-10, 30)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); fill(ctx, "#FF4A3A", .25 * smooth(u)); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); stroke(ctx, "#FF4A3A", 4, smooth(u))
    label(ctx, "HUNTED OUT FIRST", 960, 150, on(T, wd("hunted out first", 125)), 42, "#FF6A5A")

# 126 we'll never know what they were
@pshot(126)
def s126(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#16283A", 1), (1, "#02060A", 1)])); ctx.paint()
    for k in range(5):
        x = 300 + k * 330; a = .5 * (1 - smooth(seg(T, wd("never know", 126) + k * .2, wd("never know", 126) + k * .2 + 1.2)))
        ctx.save(); ctx.push_group(); [osedax, crab, grenadier, octopus, eelpout][k](ctx, x, 600, (1.0, 1.4, .6, .5, .6)[k], T); ctx.pop_group_to_source(); ctx.paint_with_alpha(max(.03, a)); ctx.restore()
        text(ctx, "?", x, 380, 80, "#FFC24A", "display", align="center", a=1 - 2 * a)
    label(ctx, "WE'LL NEVER KNOW", 960, 150, on(T, wd("never know", 126)), 44)

# 127 the deep sea is so unexplored
@pshot(127)
def s127(ctx, t, T):
    ctx.set_source_rgb(.01, .02, .03); ctx.paint()
    X.snow(ctx, T, 60, seed=19, layer_z=.4, a=.3, fall=-6)
    lx = kf(T, [(ts(127), 500), (te(127), 1400)])
    lit(ctx, lx, 640, 180, .8)
    rov(ctx, lx - 140, 520, .35, T, 1)
    label(ctx, "SO UNEXPLORED", 960, 150, on(T, wd("unexplored", 127)), 44)
    label(ctx, "GONE BEFORE ANYONE SAW ONE", 960, 860 - 40, on(T, wd("disappeared", 127)), 36, "#FF6A5A")

# 128-130 remember how we found Osedax: by accident
@pshot(128, "dip", .3)
def s128(ctx, t, T):
    seafloor(ctx, T, FLOOR); skeleton(ctx, 1000, FLOOR - 175 * .85, .85, T, osedax=.35)
    lit(ctx, 900, 660, 760, .7); dark(ctx, 900, 620, 620, .93); rov(ctx, 260, 170, .55, T, 1)
    grade(ctx, "#B08850", .35)
    label(ctx, "REMEMBER?", 960, 150, on(T, wd("remember", 128)), 44)

@pshot(129)
def s129(ctx, t, T):
    column(ctx, T, 2800); rov(ctx, 760, 520, .95, T, 1)
    grade(ctx, "#B08850", .35)
    label(ctx, "LOOKING FOR CLAMS · 2002", 960, 150, on(T, wd("looking for clams", 129)), 40)

@pshot(130)
def s130(ctx, t, T):
    column(ctx, T, 2800); rov(ctx, 760, 520, .95, T, 1); grade(ctx, "#B08850", .35)
    wt.stamp(ctx, 1300, 420, "BY ACCIDENT", T, wd("accident", 130), size=90)

# 131 how many more did we miss?
@pshot(131)
def s131(ctx, t, T):
    P = real_map(ctx, T, WORLD)
    tm = wd("miss", 131)
    for k in range(40):
        x = 100 + 1720 * hash1(k, 91); y = 160 + 760 * hash1(k, 92)
        u = on(T, tm - 1 + k * .04, .3)
        text(ctx, "?", x, y, 40, "#FFC24A", "display", align="center", a=.8 * smooth(u))
    label(ctx, "HOW MANY MORE DID WE MISS?", 960, 150, on(T, wd("how many more", 131)), 42)

# 132 some whale populations are slowly coming back
@pshot(132, "dip", .4)
def s132(ctx, t, T):
    seascape(ctx, T, 560, "dawn")
    u = smooth(seg(T, wd("coming back", 132) - .5, te(132)))
    for k in range(3):
        if u > k * .3: surface_whale(ctx, T + k, 500 + k * 460, 560 + 10 * k, .25 + .03 * k, flip=k % 2 == 0, blow_t=wd("coming back", 132) + k * .5, wet=1, amp=.05)
    label(ctx, "SLOWLY COMING BACK", 960, 150, on(T, wd("coming back", 132)), 44, "#6CCB5F")

# 133 every whale that dies at sea sets off all three shifts again
@pshot(133)
def s133(ctx, t, T):
    td = wd("dies at sea", 133)
    column(ctx, T, kf(T, [(ts(133), 200), (te(133), 2000)]))
    y = kf(T, [(ts(133), 300), (td, 360), (te(133), 560, "in")])
    sinking_whale(ctx, T, 960, y, .4, .1)
    t3 = wd("three shifts", 133)
    shift_chips(ctx, T, [t3, t3 + .3, t3 + .6], y=880)

# 134-136 recap: scavengers, bone eaters, night shift
@pshot(134)
def s134(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.6); hag_t = ts(134) - 1
    for k in range(14): hagfish(ctx, 500 + 90 * k, 560 + 40 * math.sin(k), .5, T, .3 * math.sin(T + k), seed=k)
    sleeper_shark(ctx, 1450, 330, .7, T, True)
    shift_chips(ctx, T, [ts(134) - 2] * 3, y=170, active=0)

@pshot(135)
def s135(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 700, 360)
    for k in range(5): osedax(ctx, 300 + k * 330, 706, 1.6, T, 1, 1, 1, k)
    shift_chips(ctx, T, [ts(135) - 2] * 3, y=170, active=1)

@pshot(136)
def s136(ctx, t, T):
    reef_scene(ctx, T, 1, 1)
    shift_chips(ctx, T, [ts(136) - 2] * 3, y=170, active=2)
    label(ctx, "50 YEARS OF IT", 960, 330, on(T, wd("fifty years", 136)), 40, "#7FE3FF")

# 137 so that's what eats a dead whale
@pshot(137)
def s137(ctx, t, T):
    floor_scene(ctx, T, osedax=.6, mats=.6, reef=.5); dark(ctx, 960, 620, 900, .6)
    label(ctx, "WHAT EATS A DEAD WHALE?", 960, 150, on(T, ts(137) + .1), 46, "#FFC24A")

# 138 almost everything, for longer than you'd ever guess
@pshot(138)
def s138(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.8)
    ta = wd("almost everything", 138)
    cast = [(lambda c, a: hagfish(c, 520, 520, .7, T, .2, a=a)), (lambda c, a: octopus(c, 900, 480, .5, T, a)),
            (lambda c, a: eelpout(c, 1300, 520, .7, T, True, a)), (lambda c, a: crab(c, 700, 860, 1.0, T, a)),
            (lambda c, a: grenadier(c, 1500, 300, .7, T, True, a)), (lambda c, a: sleeper_shark(c, 500, 280, .5, T, a=a)),
            (lambda c, a: crab(c, 1300, 870, .9, T, a, 3))]
    for k, f in enumerate(cast): f(ctx, smooth(on(T, ta + k * .15, .3)))
    label(ctx, "ALMOST EVERYTHING", 960, 150, on(T, ta), 46)
    label(ctx, "FOR LONGER THAN YOU'D GUESS", 960, 240, on(T, wd("longer", 138)), 32)

# 139 and the very last thing to touch it has no mouth at all
@pshot(139)
def s139(ctx, t, T):
    macro_bg(ctx, T); bone_cut(ctx, T, 820, 260)
    osedax(ctx, 960, 826, 3.6, T, 1, 0, 1, 1)
    label(ctx, "NO MOUTH AT ALL", 960, 150, on(T, wd("no mouth", 139)), 48, "#FF6A5A")

# 140 which shift would you watch? tell me in the comments
@pshot(140, "dip", .4)
def s140(ctx, t, T):
    floor_scene(ctx, T, osedax=.5, mats=.8, reef=.8); dark(ctx, 960, 620, 900, .55)
    # deep-sea camera on a tripod, left on the whale fall
    ctx.move_to(300, FLOOR + 50); ctx.line_to(340, FLOOR - 140); ctx.line_to(380, FLOOR + 50); stroke(ctx, "#9AA4AC", 6)
    rrect(ctx, 290, FLOOR - 200, 120, 76, 10); fs(ctx, "#2A3238", "#111", 3); ell(ctx, 410, FLOOR - 162, 18, 18); fs(ctx, "#1A2228", "#9AA4AC", 4)
    ell(ctx, 312, FLOOR - 184, 7, 7); fill(ctx, "#FF3A2A", .5 + .5 * math.sin(T * 5))
    label(ctx, "ONE CAMERA · 50 YEARS", 960, 150, on(T, wd("one camera", 140)), 40)
    tw = wd("which shift", 140)
    shift_chips(ctx, T, [tw, tw + .25, tw + .5], y=300)
    label(ctx, "WHICH SHIFT WOULD YOU WATCH?  COMMENT 1, 2 OR 3", 960, 470, on(T, wd("comments", 140)), 34, "#FFC24A")

# ---------------- sound for act 4
film.bed("underwater", ts(95), ts(117), .45).bed("hopeful", ts(103), ts(114), .22)
film.bed("drone", ts(114), ts(117), .3).bed("sad", ts(117), ts(132), .3).bed("tense", ts(119), ts(127), .2)
film.bed("surface", ts(132), ts(133), .5).bed("hopeful", ts(132), END, .3).bed("underwater", ts(133), END, .4)
film.cue(ts(95), "boom", weight=1.4, gain=.7).cue(ts(95) + .05, "whoosh", gain=.4)
film.cue(wd("gas", 97), "bubbles", gain=.5).cue(wd("hydrogen sulfide", 98), "data", dur=.8, gain=.3)
film.cue(wd("poison", 100), "glitch", gain=.4)
for i, p in ((104, "white mats"), (105, "clams"), (106, "mussels"), (107, "snails")): film.cue(wd(p, i), "pop", gain=.4)
film.cue(wd("fifty years", 109), "data", dur=1.2, gain=.3)
film.cue(wd("five hundred", 111), "data", dur=1.5, gain=.3)
film.cue(wd("boreholes", 115), "tick", gain=.45)
film.cue(wd("uncomfortable", 117), "boom", weight=1.3, gain=.6)
film.cue(wd("they did", 119), "sfx", file="impactmetal-heavy-000", gain=.6)
film.cue(ts(120), "whoosh", gain=.35)
film.cue(wd("extinct", 124), "sfx", file="impactwood-heavy-001", gain=.6)
film.cue(wd("accident", 130), "sfx", file="impactwood-heavy-002", gain=.6)
film.cue(wd("coming back", 132), "riser", dur=1.5, gain=.35)
film.cue(wd("three shifts", 133), "pop", gain=.4).cue(wd("three shifts", 133) + .3, "pop", gain=.4).cue(wd("three shifts", 133) + .6, "pop", gain=.4)
film.cue(wd("no mouth", 139), "boom", weight=1.2, gain=.55)
film.cue(wd("which shift", 140), "pop", gain=.4)
