"""Shots 177-208: the humans return, the plastic bag, the ending."""
from kit2 import *
from act06 import deep, gauge, depth_strip
from act04 import boat

def wd(p, i): return w(p, ts(i) - .3)

@pshot(177, "fade", .5)
def s177(ctx, t, T):
    seascape(ctx, T, 560, "dawn")
    lift = smooth(seg(T, ts(177), te(177)))
    trieste(ctx, 1100, lerp(760, 600, lift), .5, T, lamps=.2)
    ctx.rectangle(0, 600, W, H - 600); fill(ctx, "#1C5F86", .45)
    boat(ctx, 560, 600, T, 1.6)
    st.person(ctx, 480, 520, .45, T, "walsh", 1, "happy", dict(r="wave"), shadow=False)
    P = st.person(ctx, 600, 520, .45, T, "piccard", 1, "happy", dict(r="up"), shadow=False); glasses(ctx, P, .45)
    label(ctx, "BACK TO THE SURFACE  ·  1960", 960, 140, seg(T, ts(177) + .4, ts(177) + 1.0), 32)

@pshot(178, "cut")
def s178(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1100, [(0, "#2A3A4A", 1), (1, "#0A1018", 1)])); ctx.paint()
    u = seg(T, wd("fifty-two years", 178) - 2.0, wd("fifty-two years", 178) + .4)
    yr = 1960 + int(52 * smooth(u)); calendar(ctx, 960, 520, yr, (T * 6) % 1 if 0 < u < 1 else 0)
    label(ctx, "NOBODY RETURNED FOR 52 YEARS", 960, 860, seg(T, wd("fifty-two years", 178) - .2, wd("fifty-two years", 178) + .4), 36)

def timeline(ctx, T, k, marks):
    ctx.set_source(rad(960, 540, 100, 1100, [(0, "#16202C", 1), (1, "#06090E", 1)])); ctx.paint()
    ctx.move_to(200, 540); ctx.line_to(200 + 1520 * k, 540); stroke(ctx, "#E6F6FF", 6)
    text(ctx, "1960", 200, 600, 34, "#FFFFFF", "mono", align="center"); text(ctx, "2012", 1720, 600, 34, "#FFFFFF", "mono", align="center", a=k)
    for name, frac, a in marks:
        x = 200 + 1520 * frac; ell(ctx, x, 540, 12, 12); fill(ctx, wt.AMBER, a)
        text(ctx, name, x, 480, 26, wt.AMBER, "cond", bold=True, align="center", a=a)

@pshot(179, "cut")
def s179(ctx, t, T): timeline(ctx, T, smooth(seg(T, ts(179), te(179))), [])
@pshot(180, "cut")
def s180(ctx, t, T): timeline(ctx, T, 1, [("HALF A CENTURY", .5, smooth(seg(T, ts(180), ts(180) + .5)))])

@pshot(181, "cut")
def s181(ctx, t, T):
    moon_scene(ctx, T)
    for k, x in enumerate((700, 1120)):
        st.person(ctx, x, 860, 1.0, T, "astro", 1 if k == 0 else -1, "happy", dict(r="up") if k == 0 else dict(r="wave"), rim="#FFFFFF")
    ctx.move_to(800, 860); ctx.line_to(800, 600); stroke(ctx, "#C9C2B6", 5); rrect(ctx, 800, 600, 120, 70, 2); fill(ctx, "#E8E2D6")
    for i in range(8): ell(ctx, 400 + i * 40, 900 + (i % 2) * 14, 10, 5); fill(ctx, "#6A6862")
    label(ctx, "12 ASTRONAUTS ON THE MOON", 960, 140, seg(T, wd("Twelve astronauts", 181) - .1, wd("Twelve astronauts", 181) + .4), 34)

@pshot(182, "cut")
def s182(ctx, t, T):
    stars(ctx, T, seed=141); globe(ctx, T, 960, 1300, 900)
    sx = kf(T, [(ts(182), 300), (te(182), 1600)])
    ctx.save(); ctx.translate(sx, 300); ctx.rotate(.1)
    ctx.rectangle(-30, -20, 60, 40); fill(ctx, "#E8E2D6")
    for s_ in (-1, 1): ctx.rectangle(s_ * 40 - (100 if s_ < 0 else 0), -30, 100, 60); fill(ctx, "#2B4A8A")
    ctx.restore()
    label(ctx, "SPACE STATIONS IN ORBIT", 960, 140, seg(T, ts(182) + .2, ts(182) + .7), 34)

@pshot(183, "cut")
def s183(ctx, t, T):
    floor(ctx, T, 760, "ivory"); lit(ctx, 960, 760, 600, .5)
    for k, (ch, x) in enumerate((("walsh", 860), ("piccard", 1060))):
        P = st.person(ctx, x, 800, .9, T, ch, 1 if k == 0 else -1, "neutral", a=.5 + .5 * smooth(seg(T, ts(183) + k * .3, ts(183) + .6 + k * .3)))
        if ch == "piccard": glasses(ctx, P, .9, -1)
    bignum(ctx, "ONLY 2 PEOPLE", 960, 300, seg(T, wd("only two people", 183) - .2, wd("only two people", 183) + .4), 90, sub="HAD EVER TOUCHED THE DEEPEST FLOOR")

@pshot(184, "fade", .4)
def s184(ctx, t, T):
    seascape(ctx, T, 600, "day")
    dsc_sub(ctx, 1260, 520, .9, T, lights=.3)
    boat(ctx, 860, 640, T, 1.5)
    t_in = wd("squeezed alone", 184)
    wk = st.walk(T, t_in - 1.0, t_in + .6, 820, 1080, 4)
    gone = smooth(seg(T, t_in + .6, t_in + 1.2))
    st.person(ctx, wk["x"], 596 + 6 * math.sin(T * 1.4), .8, T, "cameron", 1, "happy" if T > t_in - 1.2 else "think", dict(r="wave") if T < t_in - 1.2 else None,
              walk=wk if wk["moving"] else None, look=(1, -.2), rim="#FFFFFF", a=1 - gone)
    label(ctx, "MARCH 26, 2012", 600, 160, seg(T, wd("March twenty-sixth", 184) - .1, wd("March twenty-sixth", 184) + .4), 40)
    label(ctx, "JAMES CAMERON", 900, 230, seg(T, wd("James Cameron", 184) - .1, wd("James Cameron", 184) + .4), 30, sub="FILMMAKER & EXPLORER")
    label(ctx, "DEEPSEA CHALLENGER", 1200, 940, seg(T, wd("Deepsea Challenger", 184) - .1, wd("Deepsea Challenger", 184) + .4), 30, "#7ACB4A")

@pshot(185, "cut")
def s185(ctx, t, T):
    u = seg(T, ts(185), te(185)); d = 10908 * smooth(u)
    deep(ctx, T, max(5, d), rays=d < 800)
    dsc_sub(ctx, 960, 520, .8, T, lights=1)
    for i in range(10):
        y = (T * 1200 + i * 140) % (H + 200) - 100; ctx.move_to(800 + i * 30, y); ctx.line_to(800 + i * 30, y + 60); stroke(ctx, "#E6F6FF", 2, .3)
    gauge(ctx, d); depth_strip(ctx, d)
    label(ctx, "FIRST SOLO DIVE", 960, 140, seg(T, wd("first person to make the trip solo", 185) - .1, wd("first person to make the trip solo", 185) + .4), 36, "#7ACB4A")

@pshot(186, "cut")
def s186(ctx, t, T):
    floor(ctx, T, 760, "lunar", cam_x=(T - ts(186)) * 80)
    dsc_sub(ctx, 960, 480 + 10 * math.sin(T), .55, T, rot=1.45)
    lit(ctx, 1200, 800, 500, .6)
    a1 = seg(T, wd("twenty minutes", 186) - .2, wd("twenty minutes", 186) + .4); a2 = seg(T, wd("three full hours", 186) - .2, wd("three full hours", 186) + .4)
    label(ctx, "1960: 20 MINUTES", 520, 160, a1, 36, "#FFFFFF")
    label(ctx, "2012: 3 HOURS", 1400, 160, a2, 36, "#7ACB4A")
    if T > wd("three-D footage", 186) - .2:
        k = seg(T, wd("three-D footage", 186) - .2, wd("three-D footage", 186) + .4)
        label(ctx, "3D CAMERAS ROLLING", 960, 300, k, 28, "#FF5A4A")
        ell(ctx, 1080, 470, 6, 6); fill(ctx, "#FF2A2A", .5 + .5 * math.sin(T * 6))

@pshot(187, "fade", .4)
def s187(ctx, t, T):
    floor(ctx, T, 760, "grey");
    land = smooth(seg(T, ts(187), ts(187) + 4))
    lights = modern_sphere_sub(ctx, 960, lerp(200, 560, land), .9, T)
    label(ctx, "2019  ·  VICTOR VESCOVO", 960, 140, seg(T, wd("Victor Vescovo", 187) - .1, wd("Victor Vescovo", 187) + .4), 34, sub="AMERICAN EXPLORER")
    bignum(ctx, "10,927 m", 1500, 420, seg(T, wd("ten thousand nine hundred and twenty-seven", 187) - .2, wd("ten thousand nine hundred and twenty-seven", 187) + .4), 80, sub="REUSABLE TITANIUM SUB")
    label(ctx, "4-HOUR SURVEY", 420, 420, seg(T, wd("four-hour survey", 187) - .1, wd("four-hour survey", 187) + .4), 32)

@pshot(188, "cut")
def s188(ctx, t, T):
    floor(ctx, T, 760, "grey"); lit(ctx, 960, 760, 700, .6)
    cucumber(ctx, 600, 680, 1.0, T); snailfish(ctx, 1300, 500, .7, T)
    for i in range(5): amphipod(ctx, 900 + i * 60, 780, .4, T)
    ctx.save(); ctx.translate(1600, 700); ctx.rotate(-.3); ell(ctx, 0, 0, 40, 60); fill(ctx, "#F2E6D0", .7); ctx.restore()
    label(ctx, "NEW SPECIES DOCUMENTED", 960, 160, seg(T, wd("brand-new deep-sea species", 188) - .1, wd("brand-new deep-sea species", 188) + .4), 34, "#9AF7FF")

BAG = (1180, 790)
def bag(ctx, x, y, T, a=1.0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, spline_pts([(-90, 20), (-110, -40), (-60, -90), (-20, -60), (20, -100), (80, -70), (110, -10), (70, 30)], 6, True))
    ctx.set_source(lin(-100, -100, 100, 30, [(0, "#F4F6F6", .75 * a), (1, "#C9D0D2", .6 * a)])); ctx.fill_preserve(); stroke(ctx, "#E6ECEE", 2, a)
    ctx.move_to(-60, -90); ctx.curve_to(-70, -130, -30, -130, -20, -60); stroke(ctx, "#E6ECEE", 4, .7 * a)
    ctx.move_to(-40, -30); ctx.curve_to(0, -10, 30, -40, 60, -20); stroke(ctx, "#FFFFFF", 2, .4 * a)
    ctx.restore()

def wrappers(ctx, a=1.0):
    for k, (x, y, c, r) in enumerate(((1380, 820, "#E8402A", .3), (1460, 800, "#2A7AE8", -.4))):
        ctx.save(); ctx.translate(x, y); ctx.rotate(r); poly(ctx, [(-40, -12), (40, -12), (52, 0), (40, 12), (-40, 12), (-52, 0)]); fill(ctx, c, a); ctx.restore()

def sweep_scene(ctx, T, sweep_x, reveal=0.0, bag_a=1.0):
    floor(ctx, T, 700, "grey", snow=True)
    ctx.set_source_rgba(0, 0, .01, .55); ctx.paint()
    lit(ctx, sweep_x, 800, 420, .75)
    near = clamp(1 - abs(sweep_x - BAG[0]) / 500)
    bag(ctx, *BAG, T, a=bag_a * max(near, reveal))
    wrappers(ctx, a=max(near, reveal) * bag_a * smooth(reveal))

@pshot(189, "cut")
def s189(ctx, t, T):
    sx = kf(T, [(ts(189), 200), (te(189), 900, "io")]); sweep_scene(ctx, T, sx, bag_a=0)

@pshot(190, "cut")
def s190(ctx, t, T):
    sx = kf(T, [(ts(190), 900), (te(190), BAG[0], "out")]); sweep_scene(ctx, T, sx, bag_a=.6 * smooth(seg(T, wd("something pale", 190) - .3, wd("something pale", 190) + .4)))
    ctx.set_source(rad(*BAG, 200, 900, [(0, "#000", 0), (1, "#000", .3)])); ctx.paint()

@pshot(191, "cut")
def s191(ctx, t, T):
    ctx.set_source_rgb(.01, .02, .03); ctx.paint()
    wt.creature(ctx, "shark", 960, 540, 1.6, T, mode="sil", a=.5)
    xmark(ctx, 960, 540, 200, seg(T, ts(191) + .4, ts(191) + .9))
    label(ctx, "NOT A MONSTER", 960, 860, seg(T, ts(191) + .2, ts(191) + .6), 36)

@pshot(192, "cut")
def s192(ctx, t, T):
    ctx.set_source_rgb(.01, .02, .03); ctx.paint()
    ctx.save(); ctx.translate(960, 560); ctx.rotate(.25); rrect(ctx, -300, -60, 600, 120, 40); fill(ctx, "#3A2E24", .7); ctx.rectangle(-60, -140, 40, 80); fill(ctx, "#3A2E24", .7); ctx.restore()
    xmark(ctx, 960, 540, 200, seg(T, ts(192) + .3, ts(192) + .8))
    label(ctx, "NOT A SHIPWRECK", 960, 860, seg(T, ts(192) + .2, ts(192) + .6), 36)

c193 = Cam([(0, BAG[0], BAG[1] - 80, 1.4, 0), (2, BAG[0], BAG[1] - 60, 1.7, 0, "io")], hand=1, bounds=None)
@pshot(193, "cut")
def s193(ctx, t, T):
    c193.apply(ctx, t); sweep_scene(ctx, T, BAG[0], reveal=0, bag_a=1); reset(ctx)
    label(ctx, "A PLASTIC BAG", 960, 160, seg(T, wd("plastic bag", 193) - .1, wd("plastic bag", 193) + .3), 48)

@pshot(194, "cut")
def s194(ctx, t, T):
    c = Cam([(0, 1300, 740, 1.4, 0), (2, 1320, 740, 1.5, 0)], hand=1, bounds=None); c.apply(ctx, T - ts(194))
    sweep_scene(ctx, T, 1300, reveal=1, bag_a=1); reset(ctx)
    label(ctx, "...AND CANDY WRAPPERS", 960, 160, seg(T, wd("candy wrappers", 194) - .1, wd("candy wrappers", 194) + .3), 40)

@pshot(195, "cut")
def s195(ctx, t, T):
    sweep_scene(ctx, T, BAG[0], reveal=1, bag_a=1)
    label(ctx, "~10,900 m DOWN", 960, 160, seg(T, ts(195) + .5, ts(195) + 1.0), 32)

@pshot(196, "fade", .5)
def s196(ctx, t, T):
    deep(ctx, T, 10900, rays=False)
    for k, (txt, p, c) in enumerate((("HOSTILE", "so hostile", "#FF8A7A"), ("PITCH-BLACK", "pitch-black", "#9AA4AA"), ("EXPENSIVE", "so expensive", wt.AMBER))):
        label(ctx, txt, 480 + k * 480, 420, seg(T, wd(p, 196) - .1, wd(p, 196) + .3), 46, c)
    label(ctx, "VISITS: A FEW HOURS AT A TIME", 960, 700, seg(T, wd("few hours at a time", 196) - .2, wd("few hours at a time", 196) + .4), 34)

@pshot(197, "cut")
def s197(ctx, t, T):
    seascape(ctx, T, 1000, "dawn")
    everest(ctx, 960, 1000, 1.4)
    n = 14
    for i in range(n):
        x = 640 + i * 30; y = 1000 - 470 * 1.4 + 40 + abs(i - 9) * 30
        st.person(ctx, x, min(1000, y + 60), .22, T, ("hero", "friend", "woman", "kid")[i % 4], 1, "happy", shadow=False)
    label(ctx, "MORE PEOPLE CLIMB EVEREST IN ONE MORNING", 960, 140, seg(T, wd("climb Mount Everest", 197) - .2, wd("climb Mount Everest", 197) + .4), 32)
    label(ctx, "THAN HAVE EVER SEEN THAT SEAFLOOR", 960, 220, seg(T, wd("climb Mount Everest", 197) + .4, wd("climb Mount Everest", 197) + 1.0), 32, "#FF8A7A")

@pshot(198, "cut")
def s198(ctx, t, T):
    sweep_scene(ctx, T, BAG[0], reveal=1, bag_a=1)
    label(ctx, "IT BEAT US TO THE BOTTOM", 960, 160, seg(T, wd("beat us to the bottom", 198) - .1, wd("beat us to the bottom", 198) + .4), 42, "#FF8A7A")

@pshot(199, "white", .3)
def s199(ctx, t, T):
    u = seg(T, ts(199), te(199))
    sub_scene(ctx, T, Cam([(0, 960, 540, 1.0, 0)]), 960, 420, .6)
    for i in range(6):
        y = (hash1(i, 3) * H + T * 2400) % H; ctx.rectangle(0, y, W, 4); fill(ctx, "#FFFFFF", .25 * (1 - u))
    label(ctx, "JANUARY 23, 1960", 960, 160, seg(T, wd("January twenty-third", 199) - .1, wd("January twenty-third", 199) + .4), 40)

c200 = Cam([(0, 960, 540, 1.0, 0)], hand=2)
@pshot(200, "cut")
def s200(ctx, t, T):
    land_t = wd("finally settled", 200)
    if T < wd("Don Walsh", 200) - .4:
        floor(ctx, T, 820, "ivory")
        y = kf(T, [(ts(200), 200), (land_t + .6, 560, "out")])
        info = trieste(ctx, 960, y, .7, T, crack=1)
        for i, (lx, ly) in enumerate(info["lamps"]): X.beam(ctx, lx, ly, 95 + 18 * (1 if i else -1), 16, 500, a=.5, t=T, seed=i)
        cl = seg(T, land_t + .4, land_t + 3)
        if cl > 0:
            for i in range(10): ph = cl; ell(ctx, 960 + (i - 5) * 60 * (1 + ph), 820 - 40 * ph, 60 + 80 * ph, 30 + 30 * ph); fill(ctx, "#E8E0CC", .35 * (1 - ph))
        label(ctx, "CABIN AIR: 7 °C", 1500, 300, seg(T, wd("seven degrees", 200) - .2, wd("seven degrees", 200) + .4), 32, "#DFF3FF")
    else:
        cel = pulse(T, wd("Don Walsh", 200) + .2, .15, 1.6)
        cabin(ctx, t, T, walsh=dict(mood="happy", look=(1, .3), hands=dict(r="up") if cel > .3 else None), piccard=dict(mood="laugh", face=-1 if cel > .3 else 1, look=(1, .3)), cam=c200)
        label(ctx, "THE SOFT IVORY MUD OF CHALLENGER DEEP", 960, 140, seg(T, wd("soft ivory mud", 200) - .2, wd("soft ivory mud", 200) + .4), 32)

@pshot(201, "cut")
def s201(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#BFE3EE", 1), (.12, "#BFE3EE", 1), (.12, "#3FA2CF", 1), (.5, "#0B3550", 1), (1, "#01060C", 1)])); ctx.paint()
    boat(ctx, 1400, 130, T, 1.0)
    label(ctx, "USS WANDANK", 1400, 60 + 120, seg(T, wd("Wandank", 201) - .1, wd("Wandank", 201) + .4), 26)
    trieste(ctx, 520, 900, .35, T)
    talk = seg(T, wd("sent their voices", 201) - .2, te(201))
    for k in range(4):
        r = ((T - ts(201)) * 120 + k * 120) % 900
        if talk > 0: ctx.new_path(); ctx.arc(520, 920, r, -2.0, -.4); stroke(ctx, "#FFD45A", 4, .7 * (1 - r / 900))
    ctx.save(); rrect(ctx, 80, 120, 520, 360, 16); ctx.clip()
    ctx.translate(80, 120); ctx.scale(.27, .33); cabin(ctx, 0, T, walsh=dict(mood="neutral", look=(1, 0), hands=dict(r="call"), talk=talking(T, [(wd("sent their voices", 201), te(201))])), piccard=dict(mood="think", look=(-1, 0), face=-1))
    ctx.restore(); rrect(ctx, 80, 120, 520, 360, 16); stroke(ctx, "#FFFFFF", 3)
    label(ctx, "ACOUSTIC HYDROPHONE", 340, 530, seg(T, wd("acoustic hydrophone", 201) - .1, wd("acoustic hydrophone", 201) + .4), 26)

@pshot(202, "cut")
def s202(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#3FA2CF", 1), (.4, "#0B3550", 1), (1, "#01060C", 1)])); ctx.paint()
    up0, dn0 = wd("every single word", 202), wd("seven more seconds", 202)
    yu = kf(T, [(up0, 940), (up0 + 7, 120)])
    if up0 <= T <= up0 + 7: ctx.new_path(); ctx.arc(960, yu, 60, 0, TAU); stroke(ctx, "#FFD45A", 6)
    yd = kf(T, [(dn0, 120), (dn0 + 7, 940)])
    if dn0 <= T <= dn0 + 7: ctx.new_path(); ctx.arc(960, yd, 60, 0, TAU); stroke(ctx, "#7FE3FF", 6)
    sec = 0
    if T >= up0: sec = min(7, T - up0) + (min(7, T - dn0) if T >= dn0 else 0)
    bignum(ctx, f"{sec:4.1f} s", 1480, 560, seg(T, up0, up0 + .3), 100, sub="5x FASTER THAN IN AIR - STILL SLOW")
    label(ctx, "SURFACE", 960, 80 + 40, 1, 26); label(ctx, "TRIESTE", 960, 1000 - 60, 1, 26)

@pshot(203, "cut")
def s203(ctx, t, T):
    c = Cam([(0, 960, 600, 1.15, 0), (6, 980, 600, 1.25, 0, "io")], hand=2)
    half = (ts(203) + te(203)) / 2
    cabin(ctx, t, T, walsh=dict(mood="tired", look=(1, -.6), hands=dict(r="call")), piccard=dict(mood="think", face=1 if T < half else -1, look=(1, -.5)), cam=c)
    for k, x in enumerate((800, 1130)):
        ph = (T * .5 + k * .5) % 1; ell(ctx, x + 60 * ph, 560 - 40 * ph, 20 + 40 * ph, 14 + 20 * ph); fill(ctx, "#FFFFFF", .25 * (1 - ph))
    bignum(ctx, "14 s", 1560, 300, seg(T, ts(203) + .1, ts(203) + .5), 90, "#FFFFFF", sub="OF SILENCE")

@pshot(204, "cut")
def s204(ctx, t, T):
    floor(ctx, T, 700, "ivory"); lit(ctx, 960, 760, 900, .6)
    ctx.save(); ctx.rectangle(0, 0, W, H); ctx.new_sub_path(); ctx.arc(960, 540, 430, 0, TAU); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); fill(ctx, "#14120E"); ctx.restore()
    ctx.new_path(); ctx.arc(960, 540, 430, 0, TAU); stroke(ctx, "#5A5246", 30)
    label(ctx, "THE LAST UNTOUCHED PLACE?", 960, 160, seg(T, wd("last truly untouched place", 204) - .1, wd("last truly untouched place", 204) + .4), 36)

@pshot(205, "fade", .5)
def s205(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#0A2E48", 1), (1, "#01060C", 1)])); ctx.paint()
    ctx.move_to(0, H); ctx.line_to(0, 500); ctx.line_to(560, 560); ctx.line_to(820, 980); ctx.line_to(1100, 980); ctx.line_to(1360, 560); ctx.line_to(W, 500); ctx.line_to(W, H); ctx.close_path(); fill(ctx, "#02080E")
    text(ctx, "THE MARIANA TRENCH", 960, 380, 90, "#E6F6FF", "display", align="center", a=smooth(seg(T, ts(205) + .5, ts(205) + 1.5)))
    label(ctx, "STILL KEEPING ITS SECRETS", 960, 460, seg(T, wd("give up its secrets", 205) - .1, wd("give up its secrets", 205) + .4), 30)

@pshot(206, "cut")
def s206(ctx, t, T):
    deep(ctx, T, 10000, rays=False)
    k1 = smooth(seg(T, wd("sixteen thousand pounds", 206) - .2, wd("sixteen thousand pounds", 206) + .4))
    for i in range(12):
        a = i / 12 * TAU; arrow(ctx, [(560 + 300 * math.cos(a), 540 + 300 * math.sin(a)), (560 + 90 * math.cos(a), 540 + 90 * math.sin(a))], "#FF8A7A", 7, k1, seed=i)
    k2 = seg(T, wd("swallow our lights", 206) - .3, wd("swallow our lights", 206) + 1.0)
    X.beam(ctx, 1200, 400, 30, 16, lerp(700, 120, smooth(k2)), a=.7 * smooth(seg(k2, 0, .2)), t=T)

@pshot(207, "cut")
def s207(ctx, t, T):
    floor(ctx, T, 700, "ivory"); lit(ctx, 960, 760, 800, .55)
    m = smooth(seg(T, wd("holding up a mirror", 207) - .4, wd("holding up a mirror", 207) + .8))
    bag(ctx, 960, 740, T, s=1.3)
    ctx.save(); ctx.rectangle(0, 760, W, H - 760); ctx.clip(); ctx.translate(0, 1520); ctx.scale(1, -1)
    bag(ctx, 960, 740, T, a=.35 * m, s=1.3)
    st.person(ctx, 960, 1520 - 620, 1.1, T, "hero", 1, "sad", a=.4 * m, shadow=False)
    ctx.restore()
    ctx.rectangle(0, 760, W, 4); fill(ctx, "#FFFFFF", .3 * m)
    label(ctx, "A MIRROR", 960, 160, seg(T, wd("mirror", 207) - .1, wd("mirror", 207) + .4), 44)

@pshot(208, "cut")
def s208(ctx, t, T):
    floor(ctx, T, 700, "ivory"); lit(ctx, 960, 760, 700, .5)
    bag(ctx, 1060, 780, T, s=1.2)
    k = smooth(seg(T, wd("our shadow", 208) - .5, wd("deepest floor", 208) + .2))
    ctx.save(); ctx.translate(lerp(-300, 760, k), 760)
    poly(ctx, spline_pts([(-400, -40), (0, -60), (80, -90), (140, -70), (160, -30), (120, 0), (-400, 40)], 5, True)); fill(ctx, "#000000", .55)
    for f in range(4): ctx.move_to(100 + f * 14, -70 + f * 18); ctx.line_to(200 + f * 10, -60 + f * 20); stroke(ctx, "#000000", 18, .55)
    ctx.restore()
    label(ctx, "WE'VE EXPLORED ~1%", 960, 200, seg(T, wd("one percent", 208) - .1, wd("one percent", 208) + .4), 40)
    ctx.set_source_rgba(0, 0, 0, smooth(seg(T, te(208) - 2.2, te(208) - .3))); ctx.paint()

film.bed("surface", ts(177), ts(178), .6).bed("room", ts(178), ts(181), .4).bed("air", ts(181), ts(183), .5)
film.bed("underwater", ts(183), ts(184), .5).bed("surface", ts(184), ts(185), .5).bed("underwater", ts(185), ts(199), .55)
film.bed("tense", ts(189), ts(193), .45).bed("sad", ts(193), ts(199), .45)
film.bed("underwater", ts(199), END, .55).bed("sad", ts(203), END, .4)
film.cue(ts(177) + .4, "splash", gain=.4)
film.cue(wd("fifty-two years", 178) - 2.0, "keys", n=12, rate=6, gain=.3)
film.cue(wd("Twelve astronauts", 181), "blip", gain=.4)
film.cue(wd("only two people", 183), "boom", weight=1.0, gain=.5)
film.cue(wd("James Cameron", 184), "sfx", file="metallatch", gain=.5)
film.cue(ts(185), "whoosh", dur=2.0, gain=.4)
film.cue(ts(187) + 4, "sfx", file="impactplate-medium-001", gain=.4)
film.cue(wd("brand-new deep-sea species", 188), "ding", gain=.35)
film.cue(wd("something pale", 190) - .3, "riser", dur=1.5, gain=.4)
film.cue(ts(191) + .4, "glitch", gain=.35).cue(ts(192) + .3, "glitch", gain=.35)
film.cue(wd("plastic bag", 193) - .05, "boom", weight=1.6, gain=.8)
film.cue(wd("beat us to the bottom", 198), "impact", weight=1.0, gain=.5)
film.cue(ts(199), "glitch", gain=.4).cue(ts(199) + .1, "whoosh", dur=1.2, gain=.4)
film.cue(wd("finally settled", 200) + .5, "sfx", file="impactplate-medium-003", gain=.5)
film.cue(wd("sent their voices", 201), "sonar", gain=.5)
film.cue(wd("every single word", 202), "sonar", gain=.4).cue(wd("seven more seconds", 202), "sonar", gain=.4)
film.cue(wd("holding up a mirror", 207), "bell", gain=.35)
film.cue(wd("deepest floor", 208), "boom", weight=1.4, gain=.6)
