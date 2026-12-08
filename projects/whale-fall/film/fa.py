"""Shots 1-31: cold open, the discovery, the promise, the fall, the hungriest place, three shifts."""
from fx import *

# 1 sharks circle a sinking whale
@pshot(1, "fade", .8)
def s1(ctx, t, T):
    column(ctx, T, 260)
    sinking_whale(ctx, T, 960, 520 + 12 * t, .55, -.08)
    for k in range(3):
        ang = T * .6 + k * TAU / 3
        x = 960 + 760 * math.cos(ang); y = 520 + 260 * math.sin(ang)
        wt.creature(ctx, "shark", x, y, .55, T + k, flip=math.sin(ang) > 0, speed=4)
    scuba(ctx, 300, 880 + 8 * math.sin(T * 1.4), .36, T, look=.6, expr="scared" if T > wd("sharks", 1) else "calm", beam=.6)
    label(ctx, "SHARKS?", 960, 150, on(T, wd("sharks", 1)), 40)

# 2 down three kilometres
@pshot(2)
def s2(ctx, t, T):
    d = kf(T, [(ts(2), 400), (wd("three kilometers", 2), 1500), (te(2), 3000, "out")])
    column(ctx, T, d)
    sinking_whale(ctx, T, 960, 560, .45, -.12 + .03 * math.sin(T))
    for k in range(40):   # streaks: the camera falling with it
        x = hash1(k, 4) * W; y = (hash1(k, 5) * H - T * 900) % H
        ctx.move_to(x, y); ctx.line_to(x, y + 40); stroke(ctx, "#BFE3EE", 2, .25)
    gauge(ctx, d)
    label(ctx, "3 KM DOWN", 960, 150, on(T, wd("three kilometers", 2)), 44)

# 3 has no mouth
@pshot(3)
def s3(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#16283A", 1), (1, "#02060A", 1)])); ctx.paint()
    osedax(ctx, 640, 760, 2.4, T, 1, 0, .85, 4)
    mouth_icon(ctx, 1300, 520, 1.6, on(T, wd("mouth", 3), .3))
    xmark(ctx, 1300, 520, 140, seg(T, wd("mouth", 3) + .15, wd("mouth", 3) + .6))
    label(ctx, "NO MOUTH", 1300, 800, on(T, wd("no mouth", 3)), 52, "#FF6A5A")

# 4 until 2002 nobody had seen one
@pshot(4)
def s4(ctx, t, T):
    ctx.set_source(rad(960, 540, 50, 1100, [(0, "#16283A", 1), (1, "#02060A", 1)])); ctx.paint()
    u = on(T, wd("until", 4), .5)
    if u > 0:
        ctx.save(); ctx.translate(960, 520); k = max(.05, back_out(min(1, u))); ctx.scale(k, k); calendar(ctx, 0, 0, 2002); ctx.restore()
    label(ctx, "NOBODY HAD EVER SEEN ONE", 960, 880, on(T, wd("nobody", 4)), 42)

# 5 a robot sub looking for clams, Monterey Canyon
MONT = (-126.5, 33.0, -116.5, 40.0)
@pshot(5)
def s5(ctx, t, T):
    d = kf(T, [(ts(5), 1400), (te(5), 2800)])
    column(ctx, T, d)
    rov(ctx, 760, 360 + 18 * t, .95, T, 1)
    X.beam(ctx, 760 + 160, 420 + 18 * t, 70, 22, 900, c="#FFF2CF", a=.18, t=T, seed=3)
    um = on(T, wd("monterey canyon", 5), .5)
    if um > 0:
        frame_in(ctx, 1260, 120, 560 * smooth(um), 315 * smooth(um), mini_world(MONT, [(-122.0, 36.75, um)], T, [("CALIFORNIA", -119.5, 37.6)]))
        label(ctx, "MONTEREY CANYON", 1540, 500, um, 32)
    label(ctx, "FEBRUARY 2002", 380, 150, on(T, wd("february", 5)), 38)
    if T > wd("clams", 5):
        a = smooth(on(T, wd("clams", 5)))
        ctx.save(); ctx.translate(380, 300); ctx.scale(max(.01, a), max(.01, a))
        ctx.move_to(-44, 10); ctx.curve_to(-40, -40, 40, -40, 44, 10); ctx.close_path(); fs(ctx, "#EDE4CE", "#8A7E66", 3)
        for k in range(5): ctx.move_to(0, 12); ctx.line_to(-36 + k * 18, -18 + 8 * abs(k - 2)); stroke(ctx, "#B8AC90", 2)
        ctx.move_to(-44, 10); ctx.curve_to(-30, 26, 30, 26, 44, 10); fs(ctx, "#D8CEB4", "#8A7E66", 3); ctx.restore()
        label(ctx, "LOOKING FOR CLAMS", 380, 380, on(T, wd("clams", 5)), 30)

# 6 the lights land on a gray whale skeleton
@pshot(6)
def s6(ctx, t, T):
    t_land = wd("landed", 6)
    lx = kf(T, [(ts(6), 260), (t_land, 900, "io"), (te(6), 980)])
    seafloor(ctx, T, FLOOR, snow=True)
    skeleton(ctx, 1000, FLOOR - 175 * .85, .85, T, osedax=.35)
    lit(ctx, lx, 660, 760, .7)
    dark(ctx, lx, 620, 620, .93)
    rov(ctx, 330, 230, .55, T, 1, tether=True)
    label(ctx, "GRAY WHALE SKELETON", 1000, 150, on(T, wd("gray whale", 6)), 40)

# 7 the bones looked furry (pale, low light)
def bone_macro(ctx, T, grow=.5, n=9, s=1.0, red=1.0, fast=1.0):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#1E3A4E", 1), (1, "#02080E", 1)])); ctx.paint()
    # a rib seen up close: rounded top, darker underside, pores
    ctx.move_to(-40, 700); ctx.curve_to(400, 630, 1500, 630, 1960, 700); ctx.line_to(1960, 1100); ctx.line_to(-40, 1100); ctx.close_path()
    ctx.set_source(lin(0, 640, 0, 1080, [(0, "#E9DFC6", 1), (.35, "#C9B994", 1), (1, "#6E5E44", 1)])); ctx.fill()
    for k in range(120):
        px = 1960 * hash1(k, 71); py = 700 + 360 * hash1(k, 72) ** 1.5; r = 3 + 10 * hash1(k, 73)
        ell(ctx, px, py, r, r * .6); fill(ctx, "#8A7856", .45)
    for k in range(n):
        x = 120 + k * (1680 / max(1, n - 1)) + 30 * hash1(k, 2)
        osedax(ctx, x, 662 - 20 * math.sin(x / 1960 * math.pi) + 6 * hash1(k, 3), s * (.8 + .4 * hash1(k, 4)), T * fast, grow, 0, 1, k)
    if red < 1:
        ctx.set_source_rgba(.75, .75, .72, 1 - red); ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
    lit(ctx, 960, 620, 900, .45)

@pshot(7)
def s7(ctx, t, T):
    bone_macro(ctx, T, .45, 11, .9, red=0.0)
    dark(ctx, 960, 600, 900, .7)
    label(ctx, "FURRY?", 960, 150, on(T, wd("furry", 7)), 44)

# 8 Red.
@pshot(8, "white", .15)
def s8(ctx, t, T):
    r = smooth(on(T, wd("red", 8), .35))
    bone_macro(ctx, T, .5, 11, .95, red=r)
    text(ctx, "RED", 960, 300, 150, "#FF4A3A", "display", align="center", a=r, shadow=("#000000", 0, 5, .6))

# 9 and the fur was moving
@pshot(9)
def s9(ctx, t, T):
    bone_macro(ctx, T, .75 + .1 * math.sin(T * 2), 7, 1.5, fast=2.2)
    label(ctx, "IT'S MOVING", 960, 150, on(T, wd("moving", 9)), 44)

# 10 title card (HyperFrames insert)
@pshot(10, "dip", .3)
def s10(ctx, t, T): insert(ctx, "TitleCard", T, ts(10))

# 11-14 the four promises
PROM = [(11, "EATS SOLID BONE. NO MOUTH.", "solid bone"), (12, "ITS MALES LIVE INSIDE THE FEMALE", "males"),
        (13, "SWEDEN SANK A WHALE ON PURPOSE", "sinking"), (14, "SOME MAY HAVE VANISHED UNSEEN", "vanished")]
def promise(ctx, T, i, draw):
    hud(ctx, T, None)
    for k, (j, _, _) in enumerate(PROM):     # progress chips 1..4
        x = 660 + k * 200; c = "#FFC24A" if j <= i else "#3A4A5A"
        ell(ctx, x, 120, 34, 34); fill(ctx, c, .95); text(ctx, str(k + 1), x, 136, 40, "#05101A" if j <= i else "#9FB4C2", "display", align="center")
        if j < i: tick(ctx, x + 40, 90, 30)
    j, txt, word = PROM[i - 11]
    draw(ctx)
    label(ctx, txt, 960, 900, on(T, wd(word, i)), 48)

@pshot(11, "push", .3)
def s11(ctx, t, T):
    def d(c):
        bone_block(c, 420, 560, 700, 260, T, 9); osedax(c, 760, 570, 2.0, T, 1, smooth(on(T, wd("eats", 11), 1.2)), 1, 1)
        mouth_icon(c, 1400, 470, 1.3); xmark(c, 1400, 470, 120, seg(T, wd("without a mouth", 11), wd("without a mouth", 11) + .5))
    promise(ctx, T, 11, d)

@pshot(12, "push", .3)
def s12(ctx, t, T):
    def d(c):
        osedax(c, 760, 760, 2.6, T, 1, 0, 1, 2, males=smooth(on(T, wd("inside", 12), .8)))
        magnifier(c, 1300, 460, 210, on(T, wd("males", 12), .5), lambda q: [ell(q, 1240 + 50 * k % 150, 400 + 40 * k % 120, 14, 8) or fill(q, "#B07AE0") for k in range(7)])
    promise(ctx, T, 12, d)

@pshot(13, "push", .3)
def s13(ctx, t, T):
    def d(c):
        sea = 430; c.rectangle(0, sea, W, 760 - sea); c.set_source(lin(0, sea, 0, 760, [(0, "#2E86B3", .9), (1, "#06223A", .9)])); c.fill()
        small_boat(c, 760, sea, .9, T)
        y = kf(T, [(wd("sinking", 13), sea + 60), (te(13), 690, "in")])
        sinking_whale(c, T, 1150, y, .22, .2)
        c.move_to(860, sea - 10); c.line_to(1000, y - 20); stroke(c, "#E8D9A0", 3, .8 * (1 - on(T, wd("sinking", 13), .6)))
    promise(ctx, T, 13, d)

@pshot(14, "push", .3)
def s14(ctx, t, T):
    def d(c):
        fade = 1 - smooth(seg(T, wd("vanished", 14), wd("vanished", 14) + 2.0))
        crab(c, 520, 640, 2.2, T, fade); osedax(c, 960, 660, 1.4, T, 1, 0, fade, 7)
        shellfish(c, 1400, 640, 1.4, T, fade)
        grenadier(c, 1400, 420, .8, T, a=fade)
        if fade < .35: text(c, "?", 960, 520, 220, "#FFC24A", "display", align="center", a=1 - fade / .35)
    promise(ctx, T, 14, d)

# 15 follow one whale all the way down (dead whale at the surface)
@pshot(15, "dip", .3)
def s15(ctx, t, T):
    sea = kf(T, [(ts(15), 520), (te(15), 330, "io")])
    split(ctx, T, sea, deep=.8)
    sinking_whale(ctx, T, 960, sea + 70, .55, .0)
    waterline(ctx, T, sea, .3)
    scuba(ctx, 360 + 40 * t, sea + 250 + 20 * math.sin(T), .4, T, ang=.12, look=.8, beam=.5)
    for k in range(3): ell(ctx, 700 + k * 260 + 30 * math.sin(T + k), sea - 160 - 30 * k, 18, 5); fill(ctx, "#2A2A2A", .7)   # gulls far off
    label(ctx, "FOLLOW ONE WHALE DOWN", 960, 940 - 40, on(T, wd("follow one whale", 15)), 40)

# 16 not a beach, the open sea
@pshot(16)
def s16(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, 620, [(0, "#7EC4E0", 1), (1, "#E8F6FA", 1)])); ctx.rectangle(0, 0, 960, H); ctx.fill()
    ctx.move_to(0, 620); ctx.curve_to(300, 600, 600, 640, 960, 610); ctx.line_to(960, H); ctx.line_to(0, H); ctx.close_path(); fill(ctx, "#E8D2A0")
    sinking_whale(ctx, T, 480, 640, .3, .02)
    xmark(ctx, 480, 420, 120, seg(T, wd("beach", 16), wd("beach", 16) + .5))
    ctx.save(); ctx.rectangle(960, 0, 960, H); ctx.clip(); seascape(ctx, T, 420, "day"); ctx.restore()
    ctx.move_to(960, 0); ctx.line_to(960, H); stroke(ctx, "#FFFFFF", 8)
    tick(ctx, 1440, 300, 150, a=smooth(on(T, wd("beach", 16) + .4)))
    label(ctx, "BEACH", 480, 150, on(T, wd("wash up", 16)), 38); label(ctx, "OPEN SEA", 1440, 150, on(T, wd("beach", 16) + .4), 38)

# 17 they die at sea and a lot of them sink
@pshot(17)
def s17(ctx, t, T):
    sea = 260; split(ctx, T, sea, deep=1.0)
    ts_ = wd("sink", 17)
    y = kf(T, [(ts(17), sea + 80), (ts_, sea + 160), (te(17), 720, "in")])
    sinking_whale(ctx, T, 960, y, .5, kf(T, [(ts(17), 0), (te(17), .25)]))
    waterline(ctx, T, sea, .2)
    if T > ts_: wt.bubbles(ctx, 960, y - 60, T, ts_, 14, 3, 300, 160)
    lim = 640; scuba_limit(ctx, lim, smooth(seg(T, ts_ + .4, ts_ + 1.2)))
    dy = min(y + 40, lim - 60)
    scuba(ctx, 420, dy + 6 * math.sin(T * 1.3), .4, T, ang=.35 if dy < lim - 61 else 0, look=.7, expr="wow" if dy >= lim - 61 else "calm", beam=.5, kick=1 if dy < lim - 61 else .4)
    label(ctx, "SINK", 1560, 160 + 220, on(T, ts_), 46)

# 18 lands in one of the hungriest places on earth
@pshot(18)
def s18(ctx, t, T):
    th = wd("hits the bottom", 18)
    y = kf(T, [(ts(18), 200), (th + .3, WY, "in")])
    seafloor(ctx, T, FLOOR, light=(960, 640, 900))
    sinking_whale(ctx, T, WX, y, WS, kf(T, [(ts(18), .15), (th + .3, 0, "in")]))
    u = seg(T, th + .3, th + 2.5)
    if u > 0:
        for k in range(16):   # sediment cloud
            sd = (k % 2) * 2 - 1; r = 60 + 220 * u * hash1(k, 3)
            ell(ctx, 960 + sd * (300 + 700 * u * hash1(k, 4)), FLOOR - 30 - 120 * u * hash1(k, 5), r, r * .5); fill(ctx, "#8A8A80", .35 * (1 - u))
    sy = kf(T, [(ts(18), 300), (th + .3, 470, "out")])
    minisub(ctx, 280, sy, .4, T, look=.8, expr="wow" if T > th + .3 else "calm", lights=1, a=smooth(seg(T, ts(18), ts(18) + .8)))
    label(ctx, "ONE OF THE HUNGRIEST PLACES ON EARTH", 960, 150, on(T, wd("hungriest", 18)), 40)

# 19-21 the deep floor: no sunlight, nothing grows
def empty_floor(ctx, T):
    seafloor(ctx, T, 760, light=None)
    cucumber(ctx, 1450, 790, .8, T)
    minisub(ctx, 270, 460, .4, T, look=.6, lights=1, beam_len=700)

@pshot(19)
def s19(ctx, t, T):
    empty_floor(ctx, T)
    label(ctx, "THE DEEP SEA FLOOR", 960, 150, on(T, wd("deep sea floor", 19)), 42)
    depth_gauge(ctx, 110, 130, 3000, "MIDNIGHT ZONE", smooth(on(T, ts(19) + .3)))

@pshot(20)
def s20(ctx, t, T):
    empty_floor(ctx, T)
    icon(ctx, "sun", 960, 400, 2.2, T, "#FFD45A", smooth(on(T, wd("sunlight", 20))))
    xmark(ctx, 960, 400, 150, seg(T, wd("ever", 20), wd("ever", 20) + .5))
    label(ctx, "NO SUNLIGHT. EVER.", 960, 150, on(T, wd("sunlight", 20)), 42)

@pshot(21)
def s21(ctx, t, T):
    empty_floor(ctx, T)
    icon(ctx, "plant", 960, 420, 2.2, T, "#6CCB5F", smooth(on(T, wd("nothing", 21))))
    xmark(ctx, 960, 420, 150, seg(T, wd("grows", 21), wd("grows", 21) + .5))
    label(ctx, "NOTHING GROWS", 960, 150, on(T, wd("nothing grows", 21)), 42)

# 22 marine snow
@pshot(22)
def s22(ctx, t, T):
    seafloor(ctx, T, 860, snow=False)
    X.snow(ctx, T, 320, seed=5, layer_z=.8, a=.7, fall=-40)
    def flake(c):
        for k in range(5):
            x = 1360 + 80 * math.cos(k * 1.3 + T * .3); y = 420 + 60 * math.sin(k * 2.1 + T * .4)
            poly(c, [(x + 22 * math.cos(j * 1.2 + k), y + 16 * math.sin(j * 1.7 + k)) for j in range(6)]); fs(c, "#E6E0D0", "#8A8270", 2, .9)
    magnifier(ctx, 1360, 420, 200, on(T, wd("little flakes", 22), .5), flake)
    label(ctx, "MARINE SNOW", 960, 150, on(T, wd("marine snow", 22)), 44)
    label(ctx, "DEAD STUFF FROM MILES ABOVE", 1360, 720, on(T, wd("dead stuff", 22)), 30)

# 23 slow, poor, never enough
@pshot(23)
def s23(ctx, t, T):
    empty_floor(ctx, T)
    for k, (wrd, s) in enumerate((("slow", "SLOW"), ("poor", "POOR"), ("never enough", "NEVER ENOUGH"))):
        label(ctx, s, 520 + k * 440, 380, on(T, wd(wrd, 23)), 52, "#FFC24A" if k == 2 else "#FFFFFF")

# 24 animals can wait weeks for a meal
@pshot(24)
def s24(ctx, t, T):
    empty_floor(ctx, T)
    grenadier(ctx, 700, 560, .9, T, a=.9)
    u = on(T, wd("weeks", 24), .4)
    icon(ctx, "clock", 1250, 400, 1.8, T * 6 * smooth(u), "#E6F6FF", smooth(u))
    thought(ctx, 820, 330, on(T, wd("wait", 24)), "...")
    label(ctx, "WEEKS FOR ONE MEAL", 1250, 620, u, 36)

# 25 now drop a forty ton whale into that
@pshot(25)
def s25(ctx, t, T):
    td = wd("drop", 25)
    y = kf(T, [(ts(25), 300), (td, 300), (wd("into that", 25) + .2, WY, "in")])
    seafloor(ctx, T, FLOOR, light=(960, 640, 900))
    if T > td - .3: sinking_whale(ctx, T, WX, y, WS, 0)
    minisub(ctx, 260, 300, .38, T, look=.8, expr="wow" if T > wd("into that", 25) else "calm", beam_len=600)
    bignum(ctx, "40 TONNES", 960, 260, on(T, wd("forty ton", 25), .5), 100)

# 26 two tonnes of carbon
@pshot(26)
def s26(ctx, t, T):
    floor_scene(ctx, T, flesh=1)
    glow(ctx, WX, WY, 700, "#FFD27A", .25 * smooth(on(T, wd("carbon", 26), 1)))
    bignum(ctx, "2 TONNES", 960, 260, on(T, wd("two tonnes", 26), .5), 100, sub="OF CARBON")

# 27 Manim insert: 2,000 years of food
@pshot(27, "dip", .3)
def s27(ctx, t, T): insert(ctx, "TwoThousandYears", T, ts(27))

# 28 two thousand years of dinner, all at once
@pshot(28)
def s28(ctx, t, T):
    floor_scene(ctx, T, flesh=1)
    glow(ctx, WX, WY, 760, "#FFD27A", .3 + .1 * math.sin(T * 3))
    minisub(ctx, 260, 280, .36, T, look=.8, expr="wow", beam_len=600)
    label(ctx, "ALL AT ONCE", 960, 160, on(T, wd("all at once", 28)), 50, "#FFC24A")

# 29 it doesn't go unnoticed (eyes in the dark, scent trail)
@pshot(29)
def s29(ctx, t, T):
    floor_scene(ctx, T, flesh=1, light=(960, 640, 700))
    for k in range(10):   # scent trail drifting away from the head
        ph = (T * .15 + k / 10) % 1; ell(ctx, 1600 + 500 * ph, 560 - 200 * ph, 30 + 90 * ph, 14 + 30 * ph); fill(ctx, "#BFE3EE", .07 * (1 - ph))
    dark(ctx, 960, 620, 760, .85)
    eyes(ctx, T, wd("unnoticed", 29) - .4)
    minisub(ctx, 260, 280, .36, T, look=1, expr="scared", lights=.6, beam_len=500)

# 30 eaten in three shifts
@pshot(30)
def s30(ctx, t, T):
    floor_scene(ctx, T, flesh=1); dark(ctx, 960, 620, 900, .6)
    t3 = wd("three shifts", 30)
    shift_chips(ctx, T, [t3, t3 + .35, t3 + .7], y=300)

# 31 every shift is stranger
@pshot(31)
def s31(ctx, t, T):
    floor_scene(ctx, T, flesh=1); dark(ctx, 960, 620, 900, .6)
    shift_chips(ctx, T, [ts(31) - 2, ts(31) - 2, ts(31) - 2], y=300)
    for k in range(2):
        u = on(T, wd("stranger", 31) + k * .3, .3)
        ctx.move_to(660 + k * 540, 300 - 15); ctx.line_to(660 + k * 540 + 60 * smooth(u), 285); stroke(ctx, "#FFC24A", 6, smooth(u))
    label(ctx, "STRANGER EVERY TIME", 960, 560, on(T, wd("stranger", 31)), 44, "#FFC24A")

# ---------------- sound for act 1
film.bed("underwater", 0, ts(10), .6).bed("tense", 0, ts(10), .25)
film.bed("drone", ts(5), ts(10), .35)
film.bed("underwater", ts(15), ts(32), .55).bed("epic", ts(25), ts(32), .2)
film.cue(ts(1) + .5, "whoosh", dur=1.4, lo=60, hi=900, gain=.5)
film.cue(ts(2), "whoosh", dur=1.8, lo=60, hi=700, gain=.6)
film.cue(wd("mouth", 3), "boom", weight=1.2, gain=.6)
film.cue(wd("until", 4), "tick", gain=.6)
film.cue(ts(5) + .2, "sonar", gain=.45)
film.cue(wd("landed", 6), "riser", dur=1.0, gain=.35)
film.cue(wd("red", 8), "pop", gain=.6)
film.cue(wd("moving", 9), "bubbles", gain=.4)
film.cue(ts(10), "boom", weight=1.5, gain=.8)
for i in (11, 12, 13, 14): film.cue(ts(i), "pop", gain=.45)
film.cue(wd("sink", 17), "bubbles", gain=.5)
film.cue(wd("hits the bottom", 18) + .3, "sfx", file="impactsoft-heavy-000", gain=.8)
film.cue(wd("ever", 20), "glitch", gain=.3).cue(wd("grows", 21), "glitch", gain=.3)
film.cue(wd("into that", 25) + .2, "sfx", file="impactsoft-heavy-001", gain=.9).cue(wd("into that", 25) + .2, "boom", weight=1.4, gain=.6)
film.cue(wd("two tonnes", 26), "data", dur=1.0, gain=.35)
film.cue(ts(27), "whoosh", gain=.35)
film.cue(wd("unnoticed", 29) - .4, "heartbeat", gain=.5)
film.cue(wd("three shifts", 30), "pop", gain=.45).cue(wd("three shifts", 30) + .35, "pop", gain=.45).cue(wd("three shifts", 30) + .7, "pop", gain=.45)
film.cue(wd("stranger", 31), "riser", dur=1.2, gain=.4)
