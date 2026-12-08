"""Shots 32-54: shift one - the Nautilus live stream and the scavengers."""
from fx import *

def card_bg(ctx, T, c):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, mix("#0E3550", c, .25), 1), (1, "#020A12", 1)])); ctx.paint()
    X.snow(ctx, T, 80, seed=9, layer_z=.6, a=.35, fall=-12)

# 32 SHIFT ONE card
@pshot(32, "dip", .3)
def s32(ctx, t, T):
    card_bg(ctx, T, "#E8735A")
    card3(ctx, T, ts(32) + .05, 1, "THE SCAVENGERS", "IT STARTS FAST", "#E8735A")

# 33 Nautilus live-streams a dive near the Davidson Seamount
DAV = (-126.0, 33.5, -118.0, 39.0)
@pshot(33)
def s33(ctx, t, T):
    sea = 380; split(ctx, T, sea, deep=1.0)
    ctx.move_to(0, H)   # the seamount rising from the deep
    for x in range(0, W + 40, 40): ctx.line_to(x, 1080 - 520 * math.exp(-((x - 1250) / 420) ** 2) - 30 * math.sin(x * .02))
    ctx.line_to(W, H); ctx.close_path(); ctx.set_source(lin(0, 560, 0, H, [(0, "#2A3A44", 1), (1, "#0A1218", 1)])); ctx.fill()
    research_ship(ctx, 640, sea, .9, T)
    ctx.move_to(600, sea + 20); ctx.curve_to(640, 600, 760, 760, 820, 900); stroke(ctx, "#E8D9A0", 3, .7)
    rov(ctx, 840, 930, .3, T, 1, tether=False)
    if T > wd("live streaming", 33): live_badge(ctx, 80, 60, T)
    label(ctx, "OCTOBER 2019", 640, 140, on(T, wd("october", 33)), 36)
    label(ctx, "DAVIDSON SEAMOUNT", 1250, 640, on(T, wd("davidson seamount", 33)), 36)
    um = on(T, wd("off california", 33), .5)
    if um > 0: frame_in(ctx, 1380, 60, 480 * smooth(um), 270 * smooth(um), mini_world(DAV, [(-122.7, 35.7, um)], T, [("CALIFORNIA", -120.2, 37.4)]))

# 34 last dive of the season (control room)
def stream_view(c, T, flesh=1.0, pale=1.0, bites=0.0, extra=None):
    seafloor(c, T, FLOOR, light=(960, 640, 820)); carcass(c, WX - 50, WY, .5, T, flesh, bites)
    if extra: extra(c)
    dark(c, 960, 640, 700, .85)

@pshot(34)
def s34(ctx, t, T):
    def scr(c): column(c, T, 3000); rov(c, 960, 500, .8, T, 1, tether=True)
    tl = wd("last dive", 34)
    desk_room(ctx, T, scr, [("sci_a", 380, "neutral", dict(r="chin"), (1, -.2), False),
                            ("sci_b", 1540, "think", dict(r="chest"), (-1, -.2), T > tl and T < tl + 1.2),
                            ("pilot", 1760, "neutral", None, (-1, -.2), False)])
    live_badge(ctx, 600, 190, T)
    label(ctx, "LAST DIVE OF THE SEASON", 960, 720, on(T, tl), 40, "#FFC24A")

# 35 3,200 m down, something pale on the floor
@pshot(35)
def s35(ctx, t, T):
    d = kf(T, [(ts(35), 2600), (wd("meters down", 35) + .4, 3238, "out")])
    tp = wd("something pale", 35)
    lx = kf(T, [(ts(35), 300), (tp, 900, "io"), (te(35), 1000)])
    seafloor(ctx, T, FLOOR, snow=True)
    carcass(ctx, WX, WY, .5, T, 1, 0)
    lit(ctx, lx, 660, 700, .6); dark(ctx, lx, 620, 560, .95)
    rov(ctx, 1620, 230, .55, T, 1, flip=True)
    depth_gauge(ctx, 110, 130, d, "MIDNIGHT ZONE")
    label(ctx, "SOMETHING PALE", 960, 150, on(T, tp), 40)

# 36 a dead baleen whale about 5 m long
@pshot(36)
def s36(ctx, t, T):
    seafloor(ctx, T, FLOOR, light=(960, 660, 900)); carcass(ctx, 1010, 702, .5, T, 1, 0)
    wt.dim_bar(ctx, 1010 - 560, 1010 + 470, 900, "~5 METERS", on(T, wd("five meters", 36), .6), size=36)
    label(ctx, "DEAD BALEEN WHALE", 960, 150, on(T, wd("baleen whale", 36)), 40)
    dark(ctx, 960, 640, 1000, .5)
    photo_pop(ctx, T, wd("baleen whale", 36) + .2, 2.8, "davidson", 1500, 310, 500)

# 37 the scientists on the stream completely lost it
@pshot(37)
def s37(ctx, t, T):
    tl = wd("lost it", 37)
    hype = T > tl - .2
    def scr(c): stream_view(c, T)
    desk_room(ctx, T, scr, [("sci_a", 380, "laugh" if hype else "shock", dict(r="up", l="up") if hype else dict(r="cover"), (1, -.3), hype),
                            ("sci_b", 1540, "shock", dict(r="head", l="head") if hype else dict(r="chest"), (-1, -.3), hype),
                            ("sci_c", 1760, "laugh" if hype else "neutral", dict(r="point"), (-1, -.3), hype)])
    live_badge(ctx, 600, 190, T)
    for k in range(4):   # reaction bursts
        u = seg(T, tl + k * .25, tl + k * .25 + .8)
        if 0 < u < 1: text(ctx, "!", 300 + k * 450, 300 - 60 * u, 90, "#FFC24A", "display", align="center", a=1 - u)

# 38 octopuses crawling over the ribs
@pshot(38)
def s38(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.15)
    for k, (x0, y0) in enumerate(((760, 470), (1100, 500), (1420, 560))):
        u = seg(T, wd("octopuses", 38) + k * .25, wd("octopuses", 38) + k * .25 + 1.5)
        octopus(ctx, x0 - 200 * (1 - smooth(u)), y0 + 6 * math.sin(T * 2 + k), .65, T, smooth(u), k)
    label(ctx, "OCTOPUSES", 960, 150, on(T, wd("octopuses", 38)), 42)
    photo_pop(ctx, T, wd("octopuses", 38) + .4, 2.45, "octopuses", 1440, 290, 500)

# 39 eelpouts pulling at the flesh
@pshot(39)
def s39(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.25 + .1 * seg(T, ts(39), te(39)))
    te_ = wd("eelpouts", 39)
    for k in range(5):
        x = 500 + k * 230; y = 560 + 50 * (k % 2)
        tug = 14 * math.sin(T * 7 + k * 1.3) * (T > wd("pulling", 39))
        eelpout(ctx, x - tug, y + 120 * (k % 2) - 60, .75, T, flip=k % 2 == 1, a=smooth(seg(T, te_ + k * .15, te_ + k * .15 + .5)), seed=k)
    label(ctx, "EELPOUTS", 960, 150, on(T, te_), 42, sub="LONG PALE FISH")

# 40 anyone online could watch it live
@pshot(40)
def s40(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#1A2230", 1), (1, "#0A0E14", 1)])); ctx.paint()
    rrect(ctx, 240, 120, 1440, 820, 26); fill(ctx, "#0E1218")
    frame_in(ctx, 280, 160, 1360, 765, lambda c: stream_view(c, T, bites=.35, extra=lambda q: [eelpout(q, 700 + k * 260, 560, .6, T, k % 2 == 1, seed=k) for k in range(3)]), "#2A3440", 10)
    live_badge(ctx, 310, 190, T)
    ua = on(T, wd("anyone online", 40), .5)
    if ua > 0:
        n = int(kf(T, [(wd("anyone online", 40), 1200), (te(40), 28000, "out")]))
        rrect(ctx, 1380, 190, 230, 46, 8); fill(ctx, "#000000", .6 * smooth(ua))
        text(ctx, f"{n:,} watching", 1395, 222, 26, "#FFFFFF", "cond", bold=True, a=smooth(ua))
        for k in range(5):   # chat bubbles rising
            ph = (T * .5 + k / 5) % 1
            fa_ = min(1, 3 * (1 - ph)) * smooth(ua)
            rrect(ctx, 1420, 860 - 520 * ph, 200, 44, 22); fill(ctx, "#FFFFFF", .95 * fa_)
            text(ctx, ("WOW", "!!!", "OCTOPUS!", "LIVE??", "WHALE!")[k], 1520, 891 - 520 * ph, 28, "#1A1622", "cond", bold=True, align="center", a=fa_)
    label(ctx, "TAKEN APART, LIVE", 960, 1000 - 70, on(T, wd("taken apart", 40)), 36)

# 41 this shift belongs to anything that can swim or crawl
@pshot(41)
def s41(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.35)
    tsw, tcr = wd("swim", 41), wd("crawl", 41)
    for k in range(6):
        u = seg(T, tsw + k * .15, tsw + 2.5)
        x = kf(u, [(0, 250 if k % 2 == 0 else 1670), (1, 400 + k * 220, "out")])
        grenadier(ctx, x, 260 + 60 * k % 240, .55, T + k, flip=k % 2 == 1, a=smooth(clamp(u * 3)))
    for k in range(5):
        u = seg(T, tcr + k * .15, tcr + 2.5)
        x = kf(u, [(0, 140 if k % 2 == 0 else 1780), (1, 300 + k * 330, "out")])
        crab(ctx, x, 860 + 20 * (k % 2), .8, T, smooth(clamp(u * 3)), k)
    label(ctx, "SWIM", 520, 150, on(T, tsw), 40); label(ctx, "CRAWL", 1400, 150, on(T, tcr), 40)

# 42 hagfish by the hundreds
def hag_swarm(ctx, T, n, t0, spread=1.0, into=0.0):
    for k in range(n):
        u = seg(T, t0 + (k % 30) * .05, t0 + (k % 30) * .05 + 1.5)
        if u <= 0: continue
        tx = 400 + 1250 * hash1(k, 11); ty = 520 + 230 * hash1(k, 12)
        sx = min(1800, max(120, tx + (hash1(k, 13) - .5) * 1600 * (1 - smooth(u)))); sy = max(220, ty - 500 * (1 - smooth(u)))
        ang = math.atan2(ty - sy, tx - sx) if u < 1 else .3 * math.sin(T + k)
        hagfish(ctx, sx, sy, .55 * spread, T, ang, a=smooth(clamp(u * 3)) * (1 - into * hash1(k, 14)), seed=k)

@pshot(42)
def s42(ctx, t, T):
    floor_scene(ctx, T, flesh=1, bites=.45)
    th = wd("hagfish", 42)
    hag_swarm(ctx, T, 70, th)
    minisub(ctx, 260, 280, .36, T, look=.8, expr="scared" if T > th + 1 else "wow", beam_len=500)
    bignum(ctx, "HUNDREDS", 960, 230, on(T, wd("hundreds", 42), .5), 90)
    label(ctx, "HAGFISH", 960, 860, on(T, th), 40)

# 43 they burrow into the body, leaving clouds of slime
@pshot(43)
def s43(ctx, t, T):
    seafloor(ctx, T, FLOOR, light=(960, 600, 900))
    ctx.save()
    carcass(ctx, WX, WY, WS, T, 1, .6)
    tb = wd("burrow", 43)
    for k in range(7):   # hagfish pushing head-first into the flesh
        x = 650 + k * 110; y = 520 + 60 * (k % 3)
        push = smooth(seg(T, tb + k * .2, tb + k * .2 + 2.0))
        hagfish(ctx, x - 60 * push, y + 10 * math.sin(T * 3 + k), .6, T, .5 + .2 * (k % 2), a=1 - .7 * push, seed=k)
        ell(ctx, x + 20, y, 14, 8); fill(ctx, FLESH[1], push)
    ctx.restore()
    for k in range(4): slime(ctx, 500 + k * 300, 560, T, wd("slime", 43) + k * .2, .9, k)
    label(ctx, "BURROW", 960, 150, on(T, tb), 42)
    label(ctx, "CLOUDS OF SLIME", 960, 880, on(T, wd("slime", 43)), 36)

# 44 crabs pick at the edges
@pshot(44)
def s44(ctx, t, T):
    seafloor(ctx, T, FLOOR, light=(960, 700, 900))
    ctx.save()
    carcass(ctx, WX, WY, WS, T, .95, .7)
    for k in range(6):
        x = 520 + k * 190; pick = 8 * math.sin(T * 6 + k)
        crab(ctx, x, 800 + 10 * (k % 2), .8, T, smooth(seg(T, wd("crabs", 44) + k * .1, wd("crabs", 44) + k * .1 + .4)), k)
        ctx.move_to(x + 30, 765); ctx.line_to(x + 40 + pick, 740); stroke(ctx, "#D25A48", 5, .8)
    ctx.restore()
    label(ctx, "CRABS", 960, 150, on(T, wd("crabs", 44)), 42)

# 45 grenadier fish circle in
@pshot(45)
def s45(ctx, t, T):
    floor_scene(ctx, T, flesh=.9, bites=.75)
    for k in range(5):
        ang = T * .9 + k * TAU / 5
        x = 1000 + 700 * math.cos(ang); y = 380 + 150 * math.sin(ang)
        grenadier(ctx, x, y, .7, T + k, flip=math.sin(ang) > 0, seed=k)
    label(ctx, "GRENADIERS", 960, 150, on(T, wd("grenadier", 45)), 42)

# 46 something much bigger shows up
@pshot(46)
def s46(ctx, t, T):
    floor_scene(ctx, T, flesh=.9, bites=.75)
    x = kf(T, [(ts(46), 1500), (te(46), 700)])
    sa = .35 * smooth(seg(T, ts(46), ts(46) + 1.2))
    ctx.save(); ctx.push_group(); sleeper_shark(ctx, x, 330, 1.2, T, True); ctx.pop_group_to_source(); ctx.paint_with_alpha(sa); ctx.restore()
    dark(ctx, 960, 640, 760, .85)
    minisub(ctx, kf(T, [(ts(46), 300), (te(46), 240, "io")]), 300, .38, T, flip=False, look=1, expr="scared", lights=.7 + .3 * (math.sin(T * 17) > -.6), beam_len=600)
    label(ctx, "SOMETHING MUCH BIGGER", 960, 150, on(T, wd("much bigger", 46)), 40)

# 47 sleeper sharks rip whole chunks out of the body
@pshot(47)
def s47(ctx, t, T):
    floor_scene(ctx, T, flesh=.9, bites=.75 + .2 * seg(T, wd("rip", 47), te(47)))
    tr = wd("rip", 47)
    x = kf(T, [(ts(47), 1560), (wd("sleeper sharks", 47) + .5, 1500, "out"), (tr, 1350, "io"), (tr + .6, 1290, "in"), (te(47), 1450, "io")])
    sleeper_shark(ctx, x, 470 + 10 * math.sin(T * 1.2), .8, T, True, jaw=there_and_back(seg(T, tr - .3, tr + .7)), a=smooth(seg(T, ts(47), ts(47) + .8)))
    if tr < T < tr + 1.5:
        for k in range(8): ell(ctx, 1000 + 40 * math.cos(k) * (T - tr) * 3, 500 + 40 * math.sin(k * 1.7) * (T - tr) * 3, 6, 4); fill(ctx, FLESH[0], 1 - (T - tr) / 1.5)
    # deep-sea camera rig on the mud
    ctx.move_to(1700, FLOOR + 140); ctx.line_to(1740, FLOOR - 20); ctx.line_to(1780, FLOOR + 140); stroke(ctx, "#9AA4AC", 6)
    rrect(ctx, 1690, FLOOR - 80, 110, 70, 10); fs(ctx, "#2A3238", "#111", 3); ell(ctx, 1690, FLOOR - 45, 16, 16); fs(ctx, "#1A2228", "#9AA4AC", 4)
    ell(ctx, 1780, FLOOR - 65, 7, 7); fill(ctx, "#FF3A2A", .5 + .5 * math.sin(T * 5))
    label(ctx, "SLEEPER SHARK", 960, 150, on(T, wd("sleeper sharks", 47)), 42, sub="SLOW  ·  DEEP WATER  ·  UP TO 7 M")

# 48 tens of kilograms of meat a day
@pshot(48)
def s48(ctx, t, T):
    u = seg(T, ts(48), te(48))
    floor_scene(ctx, T, flesh=.85 - .2 * u, bites=1)
    hag_swarm(ctx, T, 30, ts(48) - 2)
    wt.counter(ctx, 1260, 120, 560, 200, "MEAT EATEN PER DAY", 0, 40, smooth(seg(T, wd("tens of kilograms", 48), te(48))), "{:,.0f}", unit="KG")
    label(ctx, "TENS OF KILOGRAMS A DAY", 600, 200, on(T, wd("tens of kilograms", 48)), 36)

# 49 months, maybe two years, then the meat is gone
@pshot(49)
def s49(ctx, t, T):
    u = smooth(seg(T, ts(49), wd("meat is gone", 49) + .6))
    floor_scene(ctx, T, flesh=.65 * (1 - u), bites=1, x=WX)
    if u > .98: floor_scene(ctx, T, flesh=0)
    months = int(1 + 23 * u)
    rrect(ctx, 1500, 90, 320, 120, 14); fill(ctx, "#05101A", .7)
    text(ctx, f"MONTH {months}", 1660, 170, 54, "#FFC24A", "display", align="center")
    label(ctx, "A FEW MONTHS", 520, 160, on(T, wd("few months", 49)), 34)
    label(ctx, "UP TO 2 YEARS FOR THE BIGGEST", 520, 240, on(T, wd("two years", 49)), 30)

# 50 all that's left is bone
@pshot(50)
def s50(ctx, t, T):
    floor_scene(ctx, T, flesh=0)
    label(ctx, "ALL THAT'S LEFT IS BONE", 960, 150, on(T, wd("bone", 50)), 42)

# 51 which sounds like the end
@pshot(51)
def s51(ctx, t, T):
    floor_scene(ctx, T, flesh=0); dark(ctx, 960, 620, 800, .75)
    u = seg(T, wd("the end", 51), wd("the end", 51) + .6)
    text(ctx, typed("THE END?", u), 960, 260, 110, "#FFFFFF", "display", align="center", a=1 if u > 0 else 0, shadow=("#000000", 0, 5, .6))

# 52 barely a third of the way through
@pshot(52)
def s52(ctx, t, T):
    floor_scene(ctx, T, flesh=0); dark(ctx, 960, 620, 800, .75)
    u = on(T, wd("third", 52), .7)
    x0, y0, w_ = 460, 220, 1000
    for k in range(3):
        rrect(ctx, x0 + k * (w_ / 3 + 6), y0, w_ / 3 - 6, 50, 10); fill(ctx, "#05101A", .8)
        rrect(ctx, x0 + k * (w_ / 3 + 6), y0, w_ / 3 - 6, 50, 10); stroke(ctx, SHIFTS[k][2], 3)
    rrect(ctx, x0, y0, (w_ / 3 - 6) * smooth(u), 50, 10); fill(ctx, SHIFTS[0][2])
    label(ctx, "ONLY 1/3 DONE", 960, 380, u, 40)

# 53 the bones are packed with something the sharks can't reach
@pshot(53)
def s53(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    bone_block(ctx, 260, 360, 1400, 420, T, 9)
    u = smooth(on(T, wd("packed", 53), 1.2))
    for k in range(40):   # fat droplets inside the bone
        x = 300 + 1320 * hash1(k, 81); y = 420 + 320 * hash1(k, 82); r = (8 + 16 * hash1(k, 83)) * u
        ell(ctx, x, y, r, r); fill(ctx, "#FFD27A", .85); glow(ctx, x, y, r * 2, "#FFD27A", .25 * u)
    sleeper_shark(ctx, 1550, 220, .5, T, True, jaw=.6)
    xmark(ctx, 1550, 230, 80, seg(T, wd("cant get to", 53), wd("cant get to", 53) + .5))
    label(ctx, "PACKED INSIDE THE BONES", 960, 900 - 20, on(T, wd("packed", 53)), 38)

# 54 Fat.
@pshot(54)
def s54(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#3A2A10", 1), (1, "#03080C", 1)])); ctx.paint()
    u = on(T, wd("fat", 54), .3)
    glow(ctx, 960, 520, 500, "#FFD27A", .5 * smooth(u))
    ctx.save(); ctx.translate(960, 560); k = max(.05, back_out(min(1, u))); ctx.scale(k, k)
    text(ctx, "FAT", 0, 60, 240, "#FFC24A", "display", align="center", a=smooth(u)); ctx.restore()

# ---------------- sound for act 2
film.bed("underwater", ts(32), ts(55), .5).bed("tense", ts(41), ts(50), .25).bed("room", ts(34), ts(35), .4).bed("room", ts(37), ts(38), .4)
film.cue(ts(32), "boom", weight=1.4, gain=.7).cue(ts(32) + .05, "whoosh", gain=.4)
film.cue(wd("live streaming", 33), "data", dur=.8, gain=.3)
film.cue(ts(35) + .2, "sonar", gain=.45).cue(wd("something pale", 35), "riser", dur=1.0, gain=.35)
film.cue(wd("lost it", 37), "pop", gain=.5)
film.cue(wd("octopuses", 38), "bubbles", gain=.35)
film.cue(wd("hagfish", 42), "bubbles", gain=.4).cue(wd("hundreds", 42), "boom", weight=.9, gain=.4)
film.cue(wd("slime", 43), "bubbles", gain=.45)
film.cue(wd("much bigger", 46), "heartbeat", gain=.55)
film.cue(wd("rip", 47), "sfx", file="impactpunch-heavy-000", gain=.8).cue(wd("rip", 47), "boom", weight=1.1, gain=.5)
film.cue(wd("tens of kilograms", 48), "data", dur=1.2, gain=.3)
film.cue(wd("meat is gone", 49), "whoosh", gain=.35)
film.cue(wd("the end", 51), "tick", gain=.5)
film.cue(wd("third", 52), "pop", gain=.4)
film.cue(wd("fat", 54), "boom", weight=1.4, gain=.7)
