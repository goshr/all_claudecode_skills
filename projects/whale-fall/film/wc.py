"""Shots 78-124: the Essex, the question, the real danger, the ending."""
from wlib import *
from realism.whale import squid_real
from wa import tricks, hull_inside

def wd(p, i): return w(p, ts(i) - .3)

# ---- ACT 7: the Essex
@pshot(78, "fade", .4)
def s78(ctx, t, T):
    u = seg(T, ts(78), te(78))
    seascape(ctx, T, 560, "dusk", sepia=smooth(u)); challenger(ctx, 960, 640, .8, T)
    for i in range(6): y = (hash1(i, 3) * H + T * 2400) % H; ctx.rectangle(0, y, W, 4); fill(ctx, "#FFFFFF", .25 * (1 - u))
    text(ctx, "<<  1820", 120, 140, 44, "#FFFFFF", "mono", a=.8 * (1 - smooth(seg(u, .7, 1))))

@pshot(79, "white", .3)
def s79(ctx, t, T):
    seascape(ctx, T, 640, "dawn", sepia=.6)
    u = seg(T, wd("twentieth of November", 79) - .1, wd("eighteen twenty", 79) + .6)
    s_ = "NOVEMBER 20, 1820"; text(ctx, s_[:int(len(s_) * smooth(u) + .999)], 960, 430, 120, "#FFF8E8", "display", align="center", shadow=("#000000", 0, 4, .5))
    text(ctx, "THE PACIFIC OCEAN", 960, 500, 34, "#3A2A18", "cond", bold=True, align="center", track=.2, a=smooth(seg(T, wd("Same ocean", 79), wd("Same ocean", 79) + .5)))

@pshot(80)
def s80(ctx, t, T):
    cx = (T - ts(80)) * 30; seascape(ctx, T, 600, "day", cam_x=cx, sepia=.25)
    challenger(ctx, kf(T, [(ts(80), 600), (te(80), 1100)]), 690, 1.1, T)
    label(ctx, "THE WHALESHIP ESSEX", 960, 150, seg(T, wd("Essex", 80), wd("Essex", 80) + .4), 40, sub="OUT OF NANTUCKET")

@pshot(81)
def s81(ctx, t, T):
    seascape(ctx, T, 520, "day", sepia=.25)
    challenger(ctx, 1600, 600, .4, T)
    for k in range(3): whaleboat(ctx, 380 + k * 420, 700 + k * 40, T + k, .9, harpoon=smooth(seg(T, wd("harpoons", 81) - .3, wd("harpoons", 81) + .5)) if k == 1 else 0)
    surface_whale(ctx, T, 1750, 560, .25, flip=True)

@pshot(82)
def s82(ctx, t, T):
    split(ctx, T, 420)
    turn = smooth(seg(T, wd("It turns", 82) - .2, wd("lines up with the ship", 82) + .5))
    sx = kf(T, [(wd("swims straight at it", 82), 1500), (te(82), 1100, "in")])
    sperm_whale(ctx, sx, 640, .55, T, flip=turn < .5, amp=.4)
    ctx.save(); ctx.translate(0, 0); challenger(ctx, 400, 460, .55, T); ctx.restore()
    waterline(ctx, T, 420, .15)
    label(ctx, "A LARGE MALE", 1400, 300, seg(T, wd("a large male", 82), wd("a large male", 82) + .4), 32)
    label(ctx, "IT STOPS RUNNING", 1400, 360, seg(T, wd("stops running", 82), wd("stops running", 82) + .4), 28, "#FF8A7A")

c83 = Cam([(0, 960, 540, 1.0, 0)], hand=3)
@pshot(83)
def s83(ctx, t, T):
    hit = wd("head first", 83)
    c83.shakes = []; c83.shake(hit - ts(83), 34, 1.0); c83.apply(ctx, t)
    split(ctx, T, 400)
    sx = kf(T, [(ts(83), 1500), (hit, 820, "in"), (hit + 1.2, 900, "out")])
    sperm_whale(ctx, sx, 560, .6, T, flip=True, amp=.5)
    challenger(ctx, 520, 440, .6, T)
    waterline(ctx, T, 400, .15)
    flash(ctx, .5 * pulse(T, hit, .01, .3))
    ctx.identity_matrix(); reset(ctx)
    label(ctx, "HEAD FIRST", 960, 160, seg(T, hit, hit + .3), 44, "#FF5A4A")

c84 = Cam([(0, 960, 600, 1.05, 0)], hand=4)
@pshot(84)
def s84(ctx, t, T):
    c84.shakes = []; c84.shake(.1, 30, 1.6); c84.apply(ctx, t)
    deck(ctx, T)
    fall = smooth(seg(T, wd("thrown off their feet", 84) - .3, wd("thrown off their feet", 84) + .5))
    for i, (x, ch) in enumerate(((560, "sailorA"), (820, "sailorB"), (1120, "mate"), (1360, "capt"))):
        st.person(ctx, x + 40 * fall * (1 if i % 2 else -1), 960, 1.1, T, ch, 1 if i < 2 else -1, "shock", dict(r="up", l="up") if fall > .3 else None, lean=-30 * fall, crouch=.8 * fall)
    ctx.identity_matrix(); reset(ctx)

@pshot(85)
def s85(ctx, t, T):
    hit = wd("hits it again", 85)
    split(ctx, T, 400)
    sx = kf(T, [(ts(85), 700), (wd("turns", 85), 1500, "io"), (hit, 820, "in"), (te(85), 900)])
    flip = not (wd("turns", 85) - .5 < T < hit) if T > wd("passes under", 85) else True
    sperm_whale(ctx, sx, 600 if T < wd("turns", 85) else 560, .6, T, flip=flip, amp=.5)
    challenger(ctx, 520, 440, .6, T)
    waterline(ctx, T, 400, .15)
    flash(ctx, .5 * pulse(T, hit, .01, .3))
    label(ctx, "FASTER", 1400, 300, seg(T, wd("faster", 85), wd("faster", 85) + .4), 36, "#FF8A7A")

@pshot(86)
def s86(ctx, t, T):
    seascape(ctx, T, 560, "dusk", sepia=.2)
    k = smooth(seg(T, ts(86), te(86)))
    ctx.save(); ctx.translate(960, 660 + 160 * k); ctx.rotate(-.35 * k); challenger(ctx, 0, 0, .9, T); ctx.restore()
    ctx.rectangle(0, 600, W, H - 600); ctx.set_source(lin(0, 600, 0, H, [(0, "#3E8FB8", .75), (1, "#0D3350", .95)])); ctx.fill()
    label(ctx, "1,000+ MILES FROM LAND", 960, 160, seg(T, wd("thousand miles from land", 86), wd("thousand miles from land", 86) + .4), 34)

@pshot(87)
def s87(ctx, t, T):
    seascape(ctx, T, 520, "dusk", sepia=.3)
    for k in range(3): whaleboat(ctx, 450 + k * 520, 680 + 30 * k, T + k, .8, crew=3)
    u = seg(T, wd("only eight", 87) - .3, wd("only eight", 87) + .6)
    bignum(ctx, "20" if u <= 0 else count(20, 8, smooth(u), "{:.0f}"), 960, 300, seg(T, wd("Twenty men", 87), wd("Twenty men", 87) + .3), 120, sub="MEN ESCAPED" if u <= 0 else "SURVIVED")

@pshot(88)
def s88(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1100, [(0, "#5A4030", 1), (1, "#1A100A", 1)])); ctx.paint()
    o = smooth(seg(T, ts(88) + .3, ts(88) + 1.5))
    rrect(ctx, 660, 220, 600, 700, 10); fs(ctx, "#3A1A10", "#1A0A04", 6)
    text(ctx, "MOBY-DICK", 960, 480, 90, "#E8C878", "serif", align="center", a=o)
    text(ctx, "OR, THE WHALE", 960, 560, 36, "#E8C878", "sc", align="center", a=o)
    sperm_whale(ctx, 960, 740, .22, T, a=.7 * o)

@pshot(89)
def s89(ctx, t, T):
    deep(ctx, T, 150, rays=True)
    hit = wd("ram each other", 89)
    x1 = kf(T, [(ts(89), 500), (hit, 820, "in"), (hit + .6, 760, "out")]); x2 = kf(T, [(ts(89), 1420), (hit, 1100, "in"), (hit + .6, 1160, "out")])
    sperm_whale(ctx, x1, 540, .4, T); sperm_whale(ctx, x2, 540, .4, T, flip=True)
    flash(ctx, .3 * pulse(T, hit, .01, .25))
    label(ctx, "MALES MAY RAM EACH OTHER", 960, 160, seg(T, hit, hit + .4), 34)
    label(ctx, "BUILT TO TAKE A HIT?", 960, 900, seg(T, wd("take a hit", 89), wd("take a hit", 89) + .4), 30, wt.AMBER)

@pshot(90)
def s90(ctx, t, T):
    hud(ctx, T, "SOUNDED LIKE A RIVAL?", None, 1)
    challenger(ctx, 520, 600, .45, T); sperm_whale(ctx, 1400, 560, .35, T, flip=True)
    for k in range(4):
        r = ((T * .9 + k / 4) % 1) * 600; ctx.new_path(); ctx.arc(700, 600, r, -.5, .5); stroke(ctx, "#F5C242", 4, .7 * (1 - r / 600))

@pshot(91)
def s91(ctx, t, T):
    seascape(ctx, T, 560, "day", sepia=.25)
    surface_whale(ctx, T, 1100, 560, .55, flip=True)
    whaleboat(ctx, 420, 640, T, .8, harpoon=1)
    ctx.move_to(560, 560); ctx.curve_to(760, 520, 900, 560, 1030, 560); stroke(ctx, "#C9A777", 3)
    label(ctx, "IT WAS BEING HUNTED", 960, 160, seg(T, wd("being hunted", 91), wd("being hunted", 91) + .4), 40, "#FF8A7A")

# ---- ACT 8: the question
@pshot(92, "fade", .4)
def s92(ctx, t, T): card(ctx, T, ts(92) + .4, "A QUESTION", "FOR YOU", "#FFFFFF")

@pshot(93)
def s93(ctx, t, T):
    seascape(ctx, T, 560, "day")
    surface_whale(ctx, T, 1250, 560, .45, flip=True, wet=1)
    hero_boat(ctx, 560, 600, T, .9, "shock", look=(1, 0))
    hp = wpt(1250, 560 + 62 * .45, .45, .5, .4, True)
    sonar(ctx, hp[0], hp[1], T, ts(93) + 2, ang=180, spread=25, rmax=600, c="#FFFFFF", a=.6)
    wt.dim_bar(ctx, 680, hp[0] - 20, 760, "20 m", smooth(seg(T, wd("twenty meters away", 93), wd("twenty meters away", 93) + .6)))

@pshot(94)
def s94(ctx, t, T):
    hull_inside(ctx, T, mood="think", hand=dict(r="chin"))
    label(ctx, "WHAT DO YOU DO?", 960, 180, seg(T, ts(94), ts(94) + .4), 52)

OPTS = (("A", "START THE ENGINE, GET CLOSER"), ("B", "ENGINE OFF, STAY STILL"), ("C", "FLOOR IT, GET AWAY"))
def options(ctx, T, upto, highlight=None):
    hud(ctx, T, "WHAT DO YOU DO?", None, 1)
    for i in range(upto):
        L, txt = OPTS[i]; y = 330 + i * 190
        col = "#6CCB5F" if highlight == i else ("#FF8A7A" if highlight is not None else "#FFFFFF")
        rrect(ctx, 360, y - 70, 1200, 130, 16); fill(ctx, "#05101A", .7); rrect(ctx, 360, y - 70, 1200, 130, 16); stroke(ctx, col, 4)
        text(ctx, L, 440, y + 22, 80, col, "display", align="center"); text(ctx, txt, 540, y + 16, 46, "#FFFFFF", "cond", bold=True)

@pshot(95)
def s95(ctx, t, T): options(ctx, T, 1)
@pshot(96)
def s96(ctx, t, T): options(ctx, T, 2)
@pshot(97)
def s97(ctx, t, T): options(ctx, T, 3)
@pshot(98)
def s98(ctx, t, T):
    options(ctx, T, 3)
    n = 3 - int(clamp((T - ts(98)) / (te(98) - ts(98))) * 3)
    text(ctx, str(max(1, n)), 1700, 200, 120, wt.AMBER, "display", align="center")

@pshot(99)
def s99(ctx, t, T):
    options(ctx, T, 3, highlight=1)
    tick(ctx, 1500, 500, 90, "#6CCB5F", smooth(seg(T, ts(99), ts(99) + .4)))
    rules = ("SLOW DOWN", "KEEP YOUR DISTANCE", "NEVER DRIVE INTO A GROUP", "NEVER CUT OFF ITS PATH")
    for k, (p, r) in enumerate(zip(("slow right down", "keep their distance", "never drive into a group", "never cut off"), rules)):
        u = seg(T, wd(p, 99) - .1, wd(p, 99) + .3)
        if u > 0: text(ctx, "· " + r, 1640, 760 + k * 50, 30, "#9AF7FF", "cond", bold=True, align="right", a=smooth(u))

@pshot(100)
def s100(ctx, t, T):
    seascape(ctx, T, 520, "day")
    bx = kf(T, [(ts(100), 300), (te(100), 1000, "in")])
    for i in range(8): ph = (T * 2 + i / 8) % 1; ell(ctx, bx - 160 - 200 * ph, 560 + 6 * i, 30 * ph + 10, 6); fill(ctx, "#FFFFFF", .5 * (1 - ph))
    boat(ctx, bx, 560, T, .7)
    sp = smooth(seg(T, ts(100) + 1.5, te(100)))
    for i, (x, dx) in enumerate(((1250, -1), (1500, 1), (1380, 0))): surface_whale(ctx, T, x + dx * 260 * sp, 560, .3 if i < 2 else .15, flip=dx < 0)
    label(ctx, "A: FAMILIES GET SEPARATED", 960, 160, seg(T, ts(100) + .2, ts(100) + .6), 34, "#FF8A7A")

@pshot(101)
def s101(ctx, t, T):
    seascape(ctx, T, 520, "day")
    boat(ctx, kf(T, [(ts(101), 900), (te(101), 300, "in")]), 560, T, .7)
    sonar(ctx, 900, 580, T, wd("roar of engine", 101), ang=0, spread=180, n=5, period=.4, rmax=900, c="#FF8A7A", a=.5)
    d = seg(T, wd("break off and dive", 101) - .3, wd("break off and dive", 101) + 1.5)
    if d < .3: surface_whale(ctx, T, 1400, 560, .35, flip=True)
    fluke_up(ctx, 1400, 560, .8, d, T)
    label(ctx, "C: THE NOISE MAKES THEM DIVE", 960, 160, seg(T, ts(101) + .2, ts(101) + .6), 34, "#FF8A7A")

c102 = Cam([(0, 960, 540, 1.0, 0), (7, 1050, 520, 1.25, 0, "io")], hand=2)
@pshot(102)
def s102(ctx, t, T):
    c102.apply(ctx, t, .5); seascape(ctx, T, 560, "day"); ctx.identity_matrix(); reset(ctx)
    c102.apply(ctx, t)
    surface_whale(ctx, T, 1300, 560, .7, flip=True, wet=1, amp=0)
    hero_boat(ctx, 620, 600, T, 1.0, "happy", look=(1, .1))
    ctx.identity_matrix(); reset(ctx)
    label(ctx, "SHE CAME TO LOOK AT YOU", 960, 160, seg(T, wd("came to look at you", 102), wd("came to look at you", 102) + .4), 34)

# ---- ACT 9: the real danger
@pshot(103, "fade", .4)
def s103(ctx, t, T):
    deep(ctx, T, 1500, rays=False, glints=.5)
    sperm_whale(ctx, kf(T, [(ts(103), 1800), (te(103), 900)]), 560, .55, T, flip=True)
    for k, p in enumerate(("two kilometers", "colossal squid", "killer whales")):
        label(ctx, ("2 KM DIVES", "COLOSSAL SQUID", "KILLER WHALES")[k], 480 + k * 480, 200, seg(T, wd(p, 103), wd(p, 103) + .3), 30, wt.AMBER)

@pshot(104)
def s104(ctx, t, T):
    deep(ctx, T, 1200, rays=False)
    sperm_whale(ctx, 960, 560, .6, T, amp=.5)
    label(ctx, "SAFEST DOWN HERE", 960, 160, seg(T, ts(104) + .2, ts(104) + .6), 40, "#9AF7FF")

@pshot(105)
def s105(ctx, t, T):
    u = smooth(seg(T, ts(105), ts(105) + 3))
    split(ctx, T, lerp(-200, 420, u))
    sperm_whale(ctx, 960, lerp(400, 640, u), .5, T, amp=.3)
    if u > .5: boat(ctx, 400, 420, T, .6); cargo_ship(ctx, 1500, 420, .25, T)
    waterline(ctx, T, lerp(-200, 420, u), .1)
    label(ctx, "THE REAL DANGER: THE SURFACE", 960, 160, seg(T, wd("right here", 105), wd("right here", 105) + .4), 34, "#FF8A7A")

def sleepers(ctx, T, wake=0.0, sea_y=300):
    split(ctx, T, sea_y)
    for i, x in enumerate((520, 820, 1160, 1450)):
        dx = 900 * ease_in(clamp(wake - i * .05))
        sperm_whale(ctx, x + dx, sea_y + 330 + 20 * (i % 2), .5, T, angle=-90 + 40 * clamp(wake * 2), amp=.0 if wake <= 0 else .6)
    waterline(ctx, T, sea_y, .1)

@pshot(106)
def s106(ctx, t, T):
    sleepers(ctx, T)
    boat(ctx, kf(T, [(ts(106), 200), (te(106), 700)]), 300, T, .6)
    label(ctx, "2008", 960, 120, seg(T, wd("two thousand and eight", 106), wd("two thousand and eight", 106) + .4), 50)
    label(ctx, "HANGING STRAIGHT UP AND DOWN", 960, 1000 - 60, seg(T, wd("straight up and down", 106), wd("straight up and down", 106) + .4), 30)

c107 = Cam([(0, 820, 600, 1.6, 0)], hand=1)
@pshot(107)
def s107(ctx, t, T):
    c107.apply(ctx, t); sleepers(ctx, T); ctx.identity_matrix(); reset(ctx)
    label(ctx, "ASLEEP", 960, 160, seg(T, ts(107) + .1, ts(107) + .5), 48, "#9AF7FF")

@pshot(108)
def s108(ctx, t, T):
    wk = seg(T, wd("woke at once", 108) - .2, te(108))
    sleepers(ctx, T, wake=wk)
    bx = kf(T, [(ts(108), 700), (wd("bumped", 108), 800)]); boat(ctx, bx, 300, T, .6)
    flash(ctx, .2 * pulse(T, wd("bumped", 108), .01, .2))

@pshot(109)
def s109(ctx, t, T):
    split(ctx, T, 360)
    sperm_whale(ctx, 1000, 700, .5, T, angle=-90, amp=0)
    cargo_ship(ctx, kf(T, [(ts(109), -500), (te(109), 700, "in")]), 360, .55, T)
    waterline(ctx, T, 360, .1)
    label(ctx, "A CARGO SHIP AT FULL SPEED", 960, 120, seg(T, wd("cargo ship", 109), wd("cargo ship", 109) + .4), 34, "#FF8A7A")

@pshot(110)
def s110(ctx, t, T):
    hud(ctx, T, "WHAT KILLS SPERM WHALES TODAY", None, 1)
    for k, (p, txt, x) in enumerate((("Ships", "SHIPS", 480), ("fishing gear", "FISHING GEAR", 960), ("plastic", "PLASTIC", 1440))):
        u = seg(T, wd(p, 110) - .1, wd(p, 110) + .4)
        if u <= 0: continue
        ctx.save(); ctx.translate(x, 500)
        if k == 0: cargo_ship(ctx, 0, 40, .16, T)
        elif k == 1:
            for i in range(9): ctx.move_to(-120 + i * 30, -100); ctx.line_to(-120 + i * 30, 100); ctx.move_to(-120, -100 + i * 25); ctx.line_to(120, -100 + i * 25)
            stroke(ctx, "#C9D2DA", 2, smooth(u))
        else:
            poly(ctx, spline_pts([(-80, 40), (-90, -30), (-40, -80), (0, -50), (40, -90), (90, -30), (70, 40)], 5, True)); fs(ctx, "#E6ECEE", "#FFFFFF", 3, .7 * smooth(u))
        ctx.restore()
        text(ctx, txt, x, 720, 40, "#FF8A7A", "cond", bold=True, align="center", a=smooth(u))

def pin_map(ctx, T, box, lon, lat, place, kg, u, country, labels):
    P = real_map(ctx, T, box, highlight=(country,), labels=labels, zoom=1 + .25 * smooth(u))
    x, y = map_pin(ctx, P, lon, lat, T, u)
    label(ctx, place, x, y - 90, u, 34)
    bignum(ctx, kg, 1500, 520, seg(u, .3, .8), 100, "#FF8A7A", sub="OF PLASTIC & DEBRIS IN ITS STOMACH")

@pshot(111)
def s111(ctx, t, T): pin_map(ctx, T, (-11, 34, 6, 45), -0.7, 37.6, "SPAIN - 2018", "~29 kg", seg(T, wd("Spain", 111) - .2, wd("twenty nine kilograms", 111) + .5), "Spain", (("SPAIN", -3.7, 40.2), ("MEDITERRANEAN", 3, 38.2)))
@pshot(112)
def s112(ctx, t, T): pin_map(ctx, T, (-12, 53, 3, 61), -6.95, 57.87, "SCOTLAND - 2019", "~100 kg", seg(T, wd("Scotland", 112) - .2, wd("hundred kilograms", 112) + .5), "United Kingdom", (("SCOTLAND", -4.2, 56.8), ("ATLANTIC", -10, 58)))

@pshot(113)
def s113(ctx, t, T):
    ctx.set_source_rgb(.0, .01, .02); ctx.paint(); lit(ctx, 960, 540, 500, .35)
    y = 520 + 30 * math.sin(T * .7)
    ctx.save(); ctx.translate(700, y); poly(ctx, spline_pts([(-80, 40), (-90, -30), (-40, -80), (0, -50), (40, -90), (90, -30), (70, 40), (0, 120 + 20 * math.sin(T * 2))], 5, True)); fs(ctx, "#E6ECEE", "#FFFFFF", 2, .45); ctx.restore()
    squid_real(ctx, 1250, 540, .45, T, flip=True, hue="#E8D8D0", a=.6)
    label(ctx, "BAG", 700, 760, 1, 30); label(ctx, "SQUID", 1250, 760, 1, 30)
    label(ctx, "IN THE DARK, THEY LOOK ALIKE", 960, 160, seg(T, wd("look a lot like a squid", 113) - .4, wd("look a lot like a squid", 113)), 34)

@pshot(114)
def s114(ctx, t, T):
    seascape(ctx, T, 560, "dusk", sepia=.4); challenger(ctx, 600, 640, .6, T)
    surface_whale(ctx, T, 1400, 600, .4, flip=True); whaleboat(ctx, 1050, 660, T, .7, harpoon=1)
    label(ctx, "THE OIL WAS WORTH A FORTUNE", 960, 160, seg(T, wd("so valuable", 114), wd("so valuable", 114) + .4), 34)

@pshot(115)
def s115(ctx, t, T):
    seascape(ctx, T, 560, "dusk")
    cargo_ship(ctx, 960, 620, .7, T)
    ctx.set_source_rgba(.5, .1, .05, .18); ctx.paint()
    bignum(ctx, "HUNDREDS OF THOUSANDS", 960, 260, seg(T, wd("hundreds of thousands", 115) - .2, wd("hundreds of thousands", 115) + .3), 72, "#FF8A7A", sub="KILLED IN THE 20TH CENTURY")

@pshot(116)
def s116(ctx, t, T):
    P = real_map(ctx, T, (-180, -60, 180, 75))
    wt.stamp(ctx, 960, 300, "BANNED", T, wd("banned", 116), size=90)
    n = int(clamp(seg(T, wd("still out there", 116), te(116))) * 40)
    oceans = ((-150, 20), (-130, -20), (-40, 25), (-30, -20), (70, -20), (160, 30), (150, -30), (-90, 0), (60, 10), (0, -40))
    for i in range(n):
        lon, lat = oceans[i % len(oceans)]; x, y = P.xy(lon + (hash1(i, 3) - .5) * 30, lat + (hash1(i, 4) - .5) * 20)
        ell(ctx, x, y, 6, 6); fill(ctx, "#9AF7FF", .9); glow(ctx, x, y, 18, "#9AF7FF", .3)
    label(ctx, "STILL RECOVERING", 960, 1000 - 60, seg(T, wd("still recovering", 116), wd("still recovering", 116) + .4), 32, wt.AMBER)

# ---- ACT 10: the ending
@pshot(117)
def s117(ctx, t, T):
    deep(ctx, T, 900, rays=False)
    sperm_whale(ctx, 700, 560, .55, T)
    hp = wpt(700, 560, .55, .5, .4); sonar(ctx, hp[0], hp[1], T, ts(117), ang=0, spread=30, rmax=900)
    for k, p in enumerate(("sees with sound", "hunts with sound", "talks to its family")):
        label(ctx, ("SEES", "HUNTS", "TALKS")[k] + " WITH SOUND", 1450, 300 + k * 90, seg(T, wd(p, 117), wd(p, 117) + .3), 30, "#9AF7FF")

@pshot(118)
def s118(ctx, t, T):
    split(ctx, T, 300)
    cargo_ship(ctx, 600, 300, .35, T); boat(ctx, 1500, 300, T, .5)
    sperm_whale(ctx, 1000, 760, .5, T)
    hp = wpt(1000, 760, .5, .5, .4); sonar(ctx, hp[0], hp[1], T, 0, ang=0, spread=30, rmax=300, a=.5)
    for i, (x, y, c, p) in enumerate(((600, 330, "#FF8A7A", "Engines"), (1500, 320, "#FFD45A", "sonar"), (300, 1000, "#FF5A4A", "seismic blasts"))):
        if T > wd(p, 118) - .2:
            for k in range(4): r = ((T * 1.2 + k / 4) % 1) * 700; ctx.new_path(); ctx.arc(x, y, r, 0, TAU); stroke(ctx, c, 4, .5 * (1 - r / 700))
    waterline(ctx, T, 300, .05)
    label(ctx, "A SEA THAT KEEPS GETTING LOUDER", 960, 120, seg(T, wd("keeps getting louder", 118), wd("keeps getting louder", 118) + .4), 32, "#FF8A7A")

@pshot(119)
def s119(ctx, t, T): tricks(ctx, T, 3, cross=3 if T > wd("never needed any of them", 119) else 0)

@pshot(120)
def s120(ctx, t, T):
    hud(ctx, T, "WHAT IT HAD INSTEAD", None, 1)
    for k, (p, txt) in enumerate((("the deep", "THE DEEP"), ("its voice", "ITS VOICE"), ("its family", "ITS FAMILY"))):
        u = seg(T, wd(p, 120) - .1, wd(p, 120) + .3)
        x = 480 + k * 480
        if u > 0:
            ell(ctx, x, 480, 120, 120); stroke(ctx, wt.AMBER, 5, smooth(u))
            if k == 0: arrow(ctx, [(x, 400), (x, 560)], wt.AMBER, 14, smooth(u))
            elif k == 1: sonar(ctx, x - 40, 480, T, 0, ang=0, spread=40, rmax=120, c=wt.AMBER)
            else: [whale_top(ctx, x + 50 * math.cos(j * 2.1), 480 + 50 * math.sin(j * 2.1), .12, math.degrees(j * 2.1) + 180, T) for j in range(3)]
            text(ctx, txt, x, 680, 40, "#FFFFFF", "cond", bold=True, align="center", a=smooth(u))

@pshot(121)
def s121(ctx, t, T):
    u = seg(T, ts(121), te(121)); deep(ctx, T, lerp(400, 1600, u), rays=u < .4)
    sperm_whale(ctx, 960, lerp(400, 700, u), .6, T, angle=55, amp=.6)
    label(ctx, "NOTHING DOWN THERE WANTS TO FIGHT IT", 960, 160, seg(T, ts(121) + .2, ts(121) + .7), 34)

@pshot(122)
def s122(ctx, t, T):
    deep(ctx, T, 60, rays=True)
    ctx.save(); ctx.translate(960, 220); poly(ctx, spline_pts([(-360, -30), (360, -30), (320, 40), (-320, 40)], 4, True)); fill(ctx, "#0A1A24", .85); ctx.restore()
    for k in range(3): ell(ctx, 960, 260, 60 + k * 50 + 30 * math.sin(T * 3), 18 + k * 12); stroke(ctx, "#FFE2B0", 3, .5 * (1 - k / 3))
    label(ctx, "UP HERE. WHERE WE ARE.", 960, 900, seg(T, wd("Up here", 122), wd("Up here", 122) + .4), 40, "#FF8A7A")

@pshot(123)
def s123(ctx, t, T):
    try: ks = [WT.word("tock", ts(123) - .5, n) for n in (0, 1, 2)]
    except Exception: ks = []
    hull_inside(ctx, T, knocks=ks, mood="happy", hand=dict(r=(110, 40)))
    rrect(ctx, 1300, 760, 140, 120, 10); fs(ctx, "#3A3A44", "#1A1622", 4)
    off = T > wd("turn the engine off", 123)
    ell(ctx, 1370, 780, 16, 16); fill(ctx, "#C0392B" if off else "#6CCB5F")
    label(ctx, "ENGINE OFF", 1370, 700, seg(T, wd("turn the engine off", 123), wd("turn the engine off", 123) + .4), 30)

c124 = Cam([(0, 1100, 560, 1.4, 0), (3, 1200, 540, 1.7, 0, "io")], hand=1)
@pshot(124)
def s124(ctx, t, T):
    c124.apply(ctx, t)
    seascape(ctx, T, 560, "dusk")
    surface_whale(ctx, T, 1450, 560, .8, flip=True, wet=1, amp=0)
    hero_boat(ctx, 880, 600, T, 1.0, "happy", look=(1, .2))
    ctx.identity_matrix(); reset(ctx)
    ctx.set_source_rgba(0, 0, 0, smooth(seg(T, te(124) - 1.6, te(124)))); ctx.paint()

film.bed("wind", ts(79), ts(92), .4).bed("surface", ts(80), ts(92), .5).bed("tense", ts(82), ts(88), .35)
film.bed("room", ts(92), ts(100), .3).bed("surface", ts(100), ts(103), .5)
film.bed("underwater", ts(103), ts(110), .5).bed("sad", ts(110), ts(117), .35).bed("underwater", ts(117), END, .5).bed("warm", ts(119), END, .3)
film.cue(ts(78), "glitch", gain=.3).cue(ts(78) + .1, "whoosh", dur=1.2, gain=.35)
film.cue(wd("twentieth of November", 79), "scratch", dur=1.0, gain=.4)
film.cue(wd("harpoons", 81), "swish", gain=.4)
film.cue(wd("swims straight at it", 82), "whoosh", dur=1.5, gain=.4)
film.cue(wd("head first", 83) - .03, "sfx", file="impactplank-medium-004", gain=.9).cue(wd("head first", 83), "boom", weight=1.6, gain=.7)
film.cue(ts(84) + .1, "sfx", file="creak3", gain=.6)
film.cue(wd("hits it again", 85) - .03, "sfx", file="impactplank-medium-003", gain=.9).cue(wd("hits it again", 85), "boom", weight=1.5, gain=.7)
film.cue(ts(86) + .5, "sfx", file="creak1", gain=.5).cue(ts(86) + 1.5, "bubbles", gain=.5)
film.cue(wd("only eight", 87), "boom", weight=.8, gain=.4)
film.cue(wd("ram each other", 89), "impact", weight=1.2, gain=.6)
for i in (95, 96, 97): film.cue(ts(i), "pop", gain=.45)
for k in range(3): film.cue(ts(98) + k * (te(98) - ts(98)) / 3, "tick", gain=.5)
film.cue(ts(99) + .1, "ding", gain=.5)
film.cue(wd("roar of engine", 101), "whoosh", dur=1.5, lo=40, hi=300, gain=.5)
film.cue(wd("bumped", 108) - .02, "sfx", file="impactplank-medium-001", gain=.6).cue(wd("woke at once", 108), "whoosh", dur=1.0, gain=.4)
film.cue(ts(109), "whoosh", dur=3.0, lo=40, hi=200, gain=.4)
film.cue(wd("banned", 116), "stamp", gain=.5)
for p in ("Engines", "sonar", "seismic blasts"): film.cue(wd(p, 118), "boom", weight=.6, gain=.25)
for n in (0, 1, 2):
    try: film.cue(WT.word("tock", ts(123) - .5, n) - .02, "sfx", file="impactplank-medium-000", gain=.6)
    except Exception: pass
