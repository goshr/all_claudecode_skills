"""Shots 50-65: the trench on the map, Everest comparison, subduction."""
from kit2 import *

def wd(p, i): return w(p, ts(i) - .3)

@pshot(50, "fade", .4)
def s50(ctx, t, T):
    z = kf(T, [(ts(50), 1.0), (te(50), 1.15, "io")])
    u = smooth(seg(T, wd("crescent-shaped scar", 50) - .3, wd("crescent-shaped scar", 50) + 2.0))
    arc = pacific_map(ctx, T, z, 960, 540, u, 1)
    if T > wd("two thousand five hundred and fifty", 50) - .2:
        label(ctx, "2,550 KM LONG", 1500, 300, seg(T, wd("two thousand five hundred and fifty", 50) - .2, wd("two thousand five hundred and fifty", 50) + .4), 40, wt.AMBER, sub="~1,580 MILES")
    if T > wd("sixty-nine", 50) - .2:
        k = seg(T, wd("sixty-nine", 50) - .2, wd("sixty-nine", 50) + .4)
        p = arc[15]; ctx.move_to(p[0] - 40, p[1] - 40); ctx.line_to(p[0] + 40, p[1] + 40); stroke(ctx, "#FFFFFF", 4, smooth(k))
        label(ctx, "~69 KM WIDE", p[0] + 220, p[1] + 20, k, 32)
    label(ctx, "MARIANA TRENCH", 960, 120, seg(T, ts(50) + .3, ts(50) + .9), 40)

@pshot(51)
def s51(ctx, t, T):
    z = kf(T, [(ts(51), 1.15), (ts(51) + 1.6, 2.4, "io")])
    cx = kf(T, [(ts(51), 960), (ts(51) + 1.6, 960 + (960 - 784) * 1.4, "io")]); cy = kf(T, [(ts(51), 540), (ts(51) + 1.6, 540 - (842 - 540) * 1.4, "io")])
    pacific_map(ctx, T, z, cx, cy, 1, 1)
    px, py = cx + (784 - 960) * z, cy + (842 - 540) * z
    for k in range(3):
        r = ((T * 60 + k * 40) % 120); ctx.new_path(); ctx.arc(px, py, r, 0, TAU); stroke(ctx, "#FF5A4A", 4, 1 - r / 120)
    ell(ctx, px, py, 12, 12); fill(ctx, "#FF5A4A")
    label(ctx, "CHALLENGER DEEP", px, py - 60, seg(T, wd("Challenger Deep", 51), wd("Challenger Deep", 51) + .4), 34)
    u = seg(T, wd("ten thousand nine hundred and thirty-five", 51) - .2, te(51) - .3)
    bignum(ctx, count(0, 10935, smooth(u), "{:,.0f}") + " m", 1450, 760, seg(u, 0, .2), 96, sub="BELOW SEA LEVEL")

@pshot(52)
def s52(ctx, t, T):
    pacific_map(ctx, T, 2.4, 960 + (960 - 784) * 1.4, 540 - (842 - 540) * 1.4, 1, 1)
    ctx.set_source_rgba(0, 0, 0, .35); ctx.paint()
    u = seg(T, ts(52) + .4, te(52) - .5)
    bignum(ctx, count(0, 35876, smooth(u), "{:,.0f}") + " FT", 960, 560, 1, 140, sub="~6.8 MILES")

def ruler_column(ctx, T, frac, items):
    """Vertical scale: 0..7 miles with familiar landmarks drawn to the same scale."""
    ctx.set_source(lin(0, 0, 0, H, [(0, "#3FA2CF", 1), (.25, "#0B3550", 1), (1, "#020A12", 1)])); ctx.paint()
    top, bot = 80, 960
    ctx.move_to(260, top); ctx.line_to(260, lerp(top, bot, frac)); stroke(ctx, wt.AMBER, 8)
    for k in range(8):
        y = lerp(top, bot, k / 7)
        if y <= lerp(top, bot, frac) + 1:
            ctx.move_to(240, y); ctx.line_to(280, y); stroke(ctx, wt.AMBER, 4); text(ctx, f"{k} MI", 300, y + 10, 28, wt.AMBER, "mono")
    for name, miles, x in items:                          # landmark heights (miles) as bars from the top
        h = (bot - top) * miles / 7
        rrect(ctx, x - 40, top, 80, h, 6); fill(ctx, "#E6F6FF", .25); rrect(ctx, x - 40, top, 80, h, 6); stroke(ctx, "#E6F6FF", 2, .7)
        text(ctx, name, x, top + h + 34, 22, "#E6F6FF", "cond", bold=True, align="center")

@pshot(53)
def s53(ctx, t, T):
    u = smooth(seg(T, ts(53), te(53) - .4))
    ruler_column(ctx, T, u, [("BURJ KHALIFA  0.5 MI", .51, 760), ("CRUISING JET  6.6 MI", 6.6 * u, 1160), ("EVEREST  5.5 MI", 5.5 * u, 1560)])
    label(ctx, "~7 VERTICAL MILES OF WATER", 1160, 140, seg(T, wd("seven vertical miles", 53) - .2, wd("seven vertical miles", 53) + .4), 36, wt.AMBER)

@pshot(54, "cut")
def s54(ctx, t, T):
    cut = seg(T, wd("slice Mount Everest", 54) + .2, wd("Himalayas", 54) + .3)
    flip = smooth(seg(T, wd("upside down", 54) - .4, wd("upside down", 54) + .5))
    drop = smooth(seg(T, wd("into Challenger Deep", 54) - .2, wd("snowy peak", 54)))
    camy = lerp(0, 900, drop)
    seascape(ctx, T, 1000 - camy, "dawn")
    for i, (x, s) in enumerate(((320, .7), (1600, .8), (620, .5), (1350, .55))):          # Himalaya range
        everest(ctx, x, 1000 - camy, s, a=.75)
    if cut > 0: ctx.move_to(560, 1000 - camy); ctx.line_to(560 + 820 * cut, 1000 - camy); stroke(ctx, "#FFFFFF", 4, 1 - drop)
    ex = 960; ey = lerp(1000, 1450, drop) - camy - 470 * flip * .0
    ctx.save(); ctx.translate(ex, ey - 200 * smooth(seg(cut, .5, 1)) * (1 - drop)); ctx.rotate(math.pi * flip); everest(ctx, 0, 0, 1.0); ctx.restore()
    label(ctx, "MOUNT EVEREST  ·  8,849 m", 960, 140, seg(T, wd("Mount Everest", 54), wd("Mount Everest", 54) + .5), 34)

@pshot(55, "cut")
def s55(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#BFE3EE", 1), (.08, "#BFE3EE", 1), (.08, "#3FA2CF", 1), (.35, "#0B3550", 1), (1, "#020A12", 1)])); ctx.paint()
    sea_y, floor_y = 86, 1000
    ctx.move_to(0, H); ctx.line_to(0, 300); ctx.line_to(620, 340); ctx.line_to(680, floor_y); ctx.line_to(1240, floor_y); ctx.line_to(1300, 340); ctx.line_to(W, 300); ctx.line_to(W, H); ctx.close_path()
    ctx.set_source(lin(0, 300, 0, H, [(0, "#5A5040", 1), (1, "#2A241C", 1)])); ctx.fill()
    s = (floor_y - sea_y) * 8849 / 10935 / 470
    ctx.save(); ctx.translate(960, floor_y); ctx.scale(.62, 1); everest(ctx, 0, 0, s); ctx.restore()
    peak = floor_y - 470 * s * .9 * (-1) * -1
    pk = floor_y - (floor_y - sea_y) * 8849 / 10935
    u = smooth(seg(T, wd("two kilometers", 55) - .3, wd("two kilometers", 55) + .5))
    if u > 0:
        ctx.move_to(1300, sea_y); ctx.line_to(1300, lerp(sea_y, pk, u)); stroke(ctx, wt.AMBER, 6)
        ctx.move_to(1270, sea_y); ctx.line_to(1330, sea_y); ctx.move_to(1270, pk); ctx.line_to(1330, pk); stroke(ctx, wt.AMBER, 4, u)
        label(ctx, "2+ KM OF WATER STILL ABOVE THE PEAK", 1610, (sea_y + pk) / 2 + 10, u, 26, wt.AMBER)
    label(ctx, "EVEREST (TO SCALE)", 960, pk + 120, u, 24)

@pshot(56)
def s56(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#0E3550", 1), (1, "#020A12", 1)])); ctx.paint()
    u = seg(T, wd("how on Earth", 56) - .2, wd("how on Earth", 56) + .5)
    k = max(.05, back_out(min(1, u)))
    ctx.save(); ctx.translate(960, 500); ctx.scale(k, k); text(ctx, "?", 0, 120, 340, "#E6F6FF", "display", align="center", a=smooth(u)); ctx.restore()
    label(ctx, "HOW WAS IT CARVED?", 960, 860, seg(T, wd("carved", 56) - .2, wd("carved", 56) + .3), 34)

@pshot(57)
def s57(ctx, t, T):
    hud(ctx, T, None)
    icon(ctx, "water", 960, 480, 3, T)
    xmark(ctx, 960, 480, 200, seg(T, ts(57) + .3, ts(57) + .8))
    text(ctx, "NOT EROSION", 960, 800, 44, "#FFFFFF", "cond", bold=True, align="center", track=.2, a=smooth(seg(T, ts(57) + .3, ts(57) + .8)))

@pshot(58, "cut")
def s58(ctx, t, T):
    u = seg(T, ts(58), te(58))
    subduction(ctx, T, u, show_labels=0)
    cam_shake = 6 * pulse(T, wd("wreck", 58), .02, .6)
    label(ctx, "A SLOW-MOTION PLANETARY WRECK", 960, 160, seg(T, wd("wreck", 58) - .3, wd("wreck", 58) + .3), 36, "#FFE2B0")

@pshot(59, "fade", .4)
def s59(ctx, t, T):
    subduction(ctx, T, 1, show_labels=0)
    g = .5 + .5 * math.sin(T * 3)
    poly(ctx, [(0, 360), (900, 360), (980, 520), (0, 520)]); fill(ctx, "#7FE3FF", .15 + .15 * g)
    bignum(ctx, "180 MILLION", 960, 260, seg(T, wd("one hundred and eighty million", 59) - .2, wd("one hundred and eighty million", 59) + .4), 100, sub="YEARS OLD  ·  SOME OF THE OLDEST OCEAN CRUST")

@pshot(60, "cut")
def s60(ctx, t, T):
    subduction(ctx, T, 1, show_labels=0)
    for k, p in enumerate(("cooled", "thickened", "brutally heavy")):
        u = seg(T, wd(p, 60) - .1, wd(p, 60) + .4)
        if u > 0: label(ctx, p.upper(), 300 + k * 300, 250, u, 34, ("#7FE3FF", "#E6F6FF", "#FF8A7A")[k])
    hv = smooth(seg(T, wd("brutally heavy", 60) - .2, wd("brutally heavy", 60) + .8))
    for i in range(6):
        x = 120 + i * 140; arrow(ctx, [(x, 290), (x, 290 + 80 * hv)], "#FF8A7A", 10, hv, seed=i)

c61 = Cam([(0, 960, 540, 1.0, 0), (13, 1100, 600, 1.25, 0, "io")], hand=2)
@pshot(61, "cut")
def s61(ctx, t, T):
    c61.apply(ctx, t)
    u = seg(T, ts(61), te(61))
    subduction(ctx, T, .5 + .5 * u, show_labels=smooth(seg(T, wd("Pacific Plate", 61) - .2, wd("Pacific Plate", 61) + .4)))
    arrow(ctx, [(400, 495), (900, 495)], "#FFFFFF", 14, smooth(seg(T, wd("grinding", 61) - .2, wd("grinding", 61) + .6)))
    arrow(ctx, [(1080, 520), (1220, 760)], "#FFB060", 14, smooth(seg(T, wd("bending straight down", 61) - .2, wd("bending straight down", 61) + .6)))
    reset(ctx)
    label(ctx, "50 MILLION YEARS OF GRINDING", 960, 130, seg(T, ts(61) + .2, ts(61) + .8), 32)

@pshot(62, "cut")
def s62(ctx, t, T):
    subduction(ctx, T, 1, 1)
    k = smooth(seg(T, wd("V-shaped crease", 62) - .3, wd("V-shaped crease", 62) + .4))
    ctx.move_to(940, 360); ctx.line_to(1040, 470 + 40 * k); ctx.line_to(1130, 360); stroke(ctx, "#FF5A4A", 6, k)
    label(ctx, "V-SHAPED CREASE", 1040, 260, k, 34, "#FF8A7A")

@pshot(63, "cut")
def s63(ctx, t, T):
    stars(ctx, T, seed=91)
    globe(ctx, T, 960, 540, 380, ring=smooth(seg(T, wd("volcanoes", 63) - .3, wd("tsunamis", 63) + .3)), quake=seg(T, wd("earthquakes", 63), wd("earthquakes", 63) + 2))
    label(ctx, "SUBDUCTION", 960, 120, seg(T, wd("subduction", 63) - .1, wd("subduction", 63) + .4), 44, "#FFB060", sub="THE ENGINE OF THE RING OF FIRE")
    for k, p in enumerate(("volcanoes", "earthquakes", "tsunamis")):
        label(ctx, p.upper(), 1560, 380 + k * 120, seg(T, wd(p, 63) - .1, wd(p, 63) + .3), 32, ("#FF6A2A", "#FFE2B0", "#7FE3FF")[k])

def boat(ctx, x, y, T, s=1.0):
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.4)); ctx.rotate(.03 * math.sin(T * 1.1)); ctx.scale(s, s)
    ctx.move_to(-160, -30); ctx.line_to(170, -30); ctx.line_to(130, 30); ctx.line_to(-130, 30); ctx.close_path(); fs(ctx, "#E8E2D6", "#1A1622", 4)
    ctx.rectangle(-160, -30, 330, 12); fill(ctx, "#C0392B")
    rrect(ctx, -40, -90, 100, 60, 8); fs(ctx, "#F4F1E8", "#1A1622", 4)
    ctx.restore()

@pshot(64, "cut")
def s64(ctx, t, T):
    reveal = smooth(seg(T, wd("deep water", 64) - .3, wd("deep water", 64) + 1.0))
    seascape(ctx, T, 420, "dusk")
    ctx.rectangle(0, 470, W, H - 470); ctx.set_source(lin(0, 470, 0, H, [(0, "#1C5F86", reveal), (1, "#020A12", reveal)])); ctx.fill()
    if reveal > 0:
        ctx.save(); ctx.rectangle(0, 470, W, H - 470); ctx.clip(); ctx.translate(0, 560); ctx.scale(1, .5); subduction(ctx, T, 1, 0); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, .3 * (1 - reveal)); ctx.paint()
    boat(ctx, 960, 430, T)
    diver_p(ctx, 900, 402 + 6 * math.sin(T * 1.4), .5, T, "diver", 1, "happy", look=(0, .5), shadow=False)

c65 = Cam([(0, 1040, 520, 1.3, 0), (6, 1040, 560, 1.8, 0, "io")], hand=2)
@pshot(65, "cut")
def s65(ctx, t, T):
    c65.apply(ctx, t)
    subduction(ctx, T, 1 + .2 * seg(T, ts(65), te(65)), 0, glow_v=.4)
    k = smooth(seg(T, wd("folding inward", 65) - .2, wd("swallowing itself", 65) + .6))
    for i in range(4):
        y = 430 + i * 40 + 120 * k; ctx.move_to(1000 + i * 30, y); ctx.line_to(1150 + i * 30, y + 160); stroke(ctx, "#FFB060", 4, .6 * k)
    reset(ctx)
    label(ctx, "THE SEAM", 960, 140, seg(T, wd("exact seam", 65) - .2, wd("exact seam", 65) + .4), 38, "#FFB060")

# ---- sound
film.bed("underwater", ts(50), ts(54), .45).bed("tense", ts(50), ts(66), .3)
film.bed("wind", ts(54), ts(55), .5).bed("underwater", ts(55), ts(57), .5)
film.bed("drone", ts(58), ts(66), .45)
film.bed("surface", ts(64), ts(65), .6)
film.cue(wd("crescent-shaped scar", 50), "data", dur=2.0, gain=.35)
film.cue(wd("Challenger Deep", 51), "sonar", gain=.5).cue(wd("ten thousand nine hundred and thirty-five", 51), "data", dur=1.5, gain=.35)
film.cue(ts(52) + .4, "tick", gain=.5)
film.cue(wd("slice Mount Everest", 54) + .2, "swish", gain=.5).cue(wd("upside down", 54) - .3, "whoosh", dur=1.0, gain=.5).cue(wd("snowy peak", 54) - .1, "splash", gain=.7)
film.cue(wd("two kilometers", 55) - .2, "riser", dur=1.2, gain=.3)
film.cue(wd("how on Earth", 56), "pop", gain=.4)
film.cue(ts(57) + .4, "glitch", gain=.4)
film.cue(wd("wreck", 58), "boom", weight=1.6, gain=.8)
film.cue(wd("one hundred and eighty million", 59), "data", dur=1.0, gain=.35)
film.cue(wd("brutally heavy", 60), "impact", weight=1.2, gain=.5)
film.cue(wd("grinding", 61), "sfx", file="creak2", gain=.6).cue(wd("bending straight down", 61), "boom", weight=1.0, gain=.5)
film.cue(wd("V-shaped crease", 62), "impact", weight=1.0, gain=.5)
film.cue(wd("volcanoes", 63), "boom", weight=1.2, gain=.5).cue(wd("earthquakes", 63), "thunder", gain=.35).cue(wd("tsunamis", 63), "whoosh", gain=.35)
film.cue(wd("swallowing itself", 65), "sfx", file="creak3", gain=.6)
