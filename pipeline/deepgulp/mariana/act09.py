"""Shots 116-136: blind and alone; then 'nothing could live there'."""
from kit2 import *
from act06 import deep, gauge
from act04 import boat

def wd(p, i): return w(p, ts(i) - .3)

@pshot(116, "fade", .4)
def s116(ctx, t, T):
    deep(ctx, T, 9000, rays=False)
    modern_sphere_sub(ctx, 960, 520, 1.0, T, lights=.8)
    tick(ctx, 1400, 380, 120, "#6CCB5F", smooth(seg(T, wd("solve the pressure", 116), wd("solve the pressure", 116) + .4)))

@pshot(117, "cut")
def s117(ctx, t, T):
    deep(ctx, T, 9000, rays=False)
    modern_sphere_sub(ctx, 960, 520, 1.0, T)
    u = smooth(seg(T, wd("second trap", 117) - .3, wd("second trap", 117) + .2))
    ctx.rectangle(0, 0, W, H); ctx.set_source(rad(960, 540, lerp(1200, 260, u), lerp(1300, 600, u), [(0, "#000", 0), (1, "#000", .95)])); ctx.fill()
    label(ctx, "TRAP #2", 960, 160, seg(T, wd("second trap", 117), wd("second trap", 117) + .4), 40, "#FF8A7A")

@pshot(118, "cut")
def s118(ctx, t, T):
    ctx.set_source(rad(960, 540, 60, 1100, [(0, "#3A4450", 1), (1, "#0E1216", 1)])); ctx.paint()
    for r_, c_ in ((220, "#1A1E22"), (180, "#7A848C"), (150, "#2A3038")): ell(ctx, 1380, 420, r_, r_); fill(ctx, c_)
    ell(ctx, 1380, 420, 130, 130); fill(ctx, "#010407")
    seat(ctx, 960, 980 - 84 * 1.4, 300)
    sq = smooth(seg(T, wd("practically blind", 118) - .3, wd("practically blind", 118) + .4))
    st.person(ctx, 900, 980, 1.4, T, "pilot", 1, "worried" if sq < .5 else "tired", dict(r=(90, -60)) if sq > .5 else None, look=(1, -.3), lean=10 + 14 * sq, sit=True, rim="#5A7A9A")
    label(ctx, "PRACTICALLY BLIND", 960, 140, seg(T, wd("practically blind", 118) - .1, wd("practically blind", 118) + .4), 36)

@pshot(119, "cut")
def s119(ctx, t, T):
    seascape(ctx, T, 420)
    for k, (kind, p) in enumerate((("radio", "Radio waves"), ("gps", "G P S"), ("wifi", "Wi-Fi"))):
        t0 = wd(p, 119); x = 560 + k * 400
        y = lerp(160, 470, smooth(seg(T, t0 - .2, t0 + .5)))
        fz = seg(T, t0 + .5, t0 + 1.3)
        icon(ctx, kind, x, y, 1.3, T, a=(1 - fz) * smooth(seg(T, t0 - .3, t0)))
        if 0 < fz < 1:
            for i in range(8): a = i / 8 * TAU; ell(ctx, x + 60 * fz * math.cos(a), 470 + 30 * fz * math.sin(a), 4, 4); fill(ctx, "#FFFFFF", 1 - fz)
    label(ctx, "SIGNALS DIE IN SEAWATER", 960, 900, seg(T, wd("die almost the instant", 119) - .2, wd("die almost the instant", 119) + .4), 34, "#FF8A7A")

@pshot(120, "cut")
def s120(ctx, t, T):
    seascape(ctx, T, 420)
    boat(ctx, 400, 420, T, 1.2)
    for k in range(4):
        r = 60 + ((T * 120 + k * 60) % 240); ctx.new_path(); ctx.arc(420, 300, r, -1.2, .2); stroke(ctx, "#7FE3FF", 4, .6 * (1 - r / 300))
    ctx.rectangle(0, 420, W, H - 420); fill(ctx, "#02101C", .4)
    dx = 1300 + 30 * math.sin(T * .7); dy = 760 + 30 * math.sin(T * .9)
    ctx.save(); ctx.translate(dx, dy); ctx.rotate(.4 * math.sin(T * .5)); rrect(ctx, -90, -40, 180, 80, 18); fs(ctx, "#E8E2D6", "#2A2A2A", 4); ell(ctx, 60, 0, 14, 14); fill(ctx, "#203040"); ctx.restore()
    xmark(ctx, 900, 430, 50, seg(T, wd("untethered drone", 120), wd("untethered drone", 120) + .5))
    label(ctx, "UNTETHERED DRONE: LOST", 1300, 620, seg(T, wd("radio signals", 120) - .2, wd("radio signals", 120) + .4), 28)

@pshot(121, "cut")
def s121(ctx, t, T):
    ctx.set_source(rad(960, 540, 60, 1100, [(0, "#3A4450", 1), (1, "#0E1216", 1)])); ctx.paint()
    seat(ctx, 820, 980 - 84 * 1.5, 320)
    shk = 8 * math.sin(T * 18) * pulse(T, wd("satellite link", 121) - .2, .05, .8)
    P = st.person(ctx, 760, 980, 1.5, T, "pilot", 1, "angry" if T > wd("satellite link", 121) else "worried", dict(r=(80 + shk, -40)), look=(1, .4), sit=True, rim="#5A7A9A",
                  hold=lambda c, x, y: st.phone(c, x, y, on=True))
    tap = pulse(T, wd("satellite link", 121) - .3, .02, .3)
    rrect(ctx, 1240, 360, 420, 200, 16); fill(ctx, "#05101A", .7)
    text(ctx, "NO SIGNAL", 1450, 480, 64, "#FF5A4A", "display", align="center", a=.6 + .4 * math.sin(T * 6))

@pshot(122, "cut")
def s122(ctx, t, T):
    ctx.set_source_rgb(0, .005, .012); ctx.paint()
    lights = modern_sphere_sub(ctx, 560, 440, .9, T)
    k = smooth(seg(T, wd("blindingly bright", 122) - .2, wd("blindingly bright", 122) + .4))
    reach = lerp(1300, 380, smooth(seg(T, wd("only cut a few meters", 122) - .3, wd("swallows the beam whole", 122) + .6)))
    for lx, ly in lights: X.beam(ctx, lx, ly, 15, 18, reach, a=.8 * k, t=T)
    X.snow(ctx, T, 140, seed=131, layer_z=1, a=.5, fall=-10, light=(lights[1][0], lights[1][1], 1, .2, 22, reach))
    label(ctx, "A FEW METERS OF LIGHT", 1300, 820, seg(T, wd("few meters", 122) - .2, wd("few meters", 122) + .4), 32)

@pshot(123, "cut")
def s123(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#050A1A", 1), (1, "#0E1230", 1)])); ctx.paint()
    stars_a = 1
    for i in range(120): ell(ctx, hash1(i, 3) * W, hash1(i, 4) * 400, 1.2, 1.2); fill(ctx, "#FFFFFF", .5)
    ctx.move_to(0, 520); ctx.line_to(400, 560); ctx.line_to(640, 900); ctx.line_to(1200, 900); ctx.line_to(1400, 560); ctx.line_to(W, 520); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); fill(ctx, "#0A0A12")
    hx, hy = 900 + 20 * math.sin(T * .5), 300 + 10 * math.sin(T * .8)
    rrect(ctx, hx - 90, hy - 40, 180, 80, 30); fs(ctx, "#2A2A33", "#000", 3)
    ctx.move_to(hx - 160, hy - 60); ctx.line_to(hx + 160 * math.cos(T * 20), hy - 60); stroke(ctx, "#5A5A66", 5)
    ctx.move_to(hx + 80, hy); ctx.line_to(hx + 200, hy - 10); stroke(ctx, "#2A2A33", 8)
    k = smooth(seg(T, wd("single pocket flashlight", 123) - .3, wd("single pocket flashlight", 123) + .3))
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.move_to(hx + 20, hy + 30); ctx.line_to(820, 900); ctx.line_to(900, 900); ctx.close_path(); ctx.set_source(lin(0, hy, 0, 900, [(0, "#FFF2CF", .45 * k), (1, "#FFF2CF", .1 * k)])); ctx.fill(); ctx.restore()
    ell(ctx, 860, 900, 50, 12); fill(ctx, "#FFF2CF", .35 * k)
    label(ctx, "THE GRAND CANYON AT MIDNIGHT", 960, 120, seg(T, wd("Grand Canyon", 123) - .1, wd("Grand Canyon", 123) + .4), 34)

@pshot(124, "cut")
def s124(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#BFE3EE", 1), (.18, "#BFE3EE", 1), (.18, "#3FA2CF", 1), (1, "#03101C", 1)])); ctx.paint()
    boat(ctx, 960, 190, T, 1.0)
    k = smooth(seg(T, wd("bounce sonar beams", 124) - .2, wd("trench's outline", 124) + .5))
    for i in range(3):
        r = ((T - ts(124)) * 500 + i * 250) % 900
        ctx.new_path(); ctx.arc(960, 210, r, .5, 2.64); stroke(ctx, "#7FE3FF", 3, .6 * (1 - r / 900) * k)
    pts = [(0, 760), (500, 780), (760, 980), (1160, 980), (1420, 780), (W, 760)]
    p = part(pts, k)
    if k > 0 and len(p) > 1: ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#FFD45A", 5)

@pshot(125, "cut")
def s125(ctx, t, T):
    pacific_map(ctx, T, 1.3, 1100, 420, 1, 0)
    k = smooth(seg(T, ts(125), te(125)))
    for i in range(10):
        ctx.new_path(); ctx.arc(700 * 1.3 + 1100 - 960 * 1.3, 330 * 1.3 + 420 - 540 * 1.3, (520 - 60 + i * 12) * 1.3, -.15, -.15 + 1.55 * k)
        stroke(ctx, mix("#FFD45A", "#7A1E8A", i / 9), 6, .5)
    label(ctx, "THE OUTLINE: YES", 960, 140, seg(T, ts(125) + .2, ts(125) + .6), 34, "#6CCB5F")

@pshot(126, "cut")
def s126(ctx, t, T):
    floor(ctx, T, 520, "grey", snow=False)
    for i in range(6): ell(ctx, 300 + i * 260, 640 + 40 * math.sin(i), 40, 20); fill(ctx, "#3A3A36")
    k = smooth(seg(T, wd("blurs out", 126) - .2, wd("blurs out", 126) + .6))
    blk = int(lerp(1, 80, k))
    if blk > 1:
        for x in range(0, W, blk):
            for y in range(480, H, blk):
                ctx.rectangle(x, y, blk, blk); fill(ctx, mix("#7A7A76", "#5A5A56", hash1(x // blk + y // blk * 31, 5)), k)
    fx = smooth(seg(T, wd("football field", 126) - .3, wd("football field", 126) + .3))
    rrect(ctx, 1200, 200, 400 * fx, 220 * fx, 6); fs(ctx, "#3F8F3F", "#FFFFFF", 4); ctx.move_to(1200 + 200 * fx, 200); ctx.line_to(1200 + 200 * fx, 200 + 220 * fx); stroke(ctx, "#FFFFFF", 3, fx)
    label(ctx, "ANYTHING SMALLER THAN A FOOTBALL FIELD = BLUR", 960, 140, fx, 28)

@pshot(127, "cut")
def s127(ctx, t, T):
    floor(ctx, T, 620, "grey")
    items = [("vents", 420), ("crevices", 800), ("shipwrecks", 1180), ("creatures", 1560)]
    for name, x in items:
        a = smooth(seg(T, wd(name, 127) - .2, wd(name, 127) + .3))
        if name == "vents":
            poly(ctx, [(x - 40, 700), (x - 20, 560), (x + 20, 560), (x + 40, 700)]); fill(ctx, "#3A3430", a)
            for k in range(5): ph = (T * .6 + k / 5) % 1; ell(ctx, x + 20 * math.sin(k + T), 540 - 200 * ph, 20 + 30 * ph, 16 + 20 * ph); fill(ctx, "#2A2A2A", .5 * a * (1 - ph))
        elif name == "crevices": ctx.move_to(x - 100, 680); ctx.line_to(x - 20, 720); ctx.line_to(x + 10, 690); ctx.line_to(x + 100, 740); stroke(ctx, "#1A1A18", 10, a)
        elif name == "shipwrecks":
            ctx.save(); ctx.translate(x, 670); ctx.rotate(.3); rrect(ctx, -120, -30, 240, 60, 20); fill(ctx, "#4A3A2A", a); ctx.restore()
        else: amphipod(ctx, x, 680, .8, T, a=a)
        ell(ctx, x, 690, 150, 150); ctx.set_source(rad(x, 690, 20, 150, [(0, "#000", .0), (1, "#000", 0)])); ctx.fill()
        text(ctx, name.upper(), x, 840, 28, "#FFFFFF", "cond", bold=True, align="center", a=a)
    label(ctx, "WHAT SONAR CAN'T SHOW", 960, 140, seg(T, ts(127) + .2, ts(127) + .6), 34)

@pshot(128, "cut")
def s128(ctx, t, T):
    deep(ctx, T, 7000, rays=False)
    ctx.move_to(960, 0); ctx.line_to(960, H); stroke(ctx, "#E6F6FF", 2, .3)
    a1 = smooth(seg(T, wd("drop a human down", 128) - .2, wd("drop a human down", 128) + .6))
    modern_sphere_sub(ctx, 480, lerp(-200, 520, a1), .7, T)
    label(ctx, "HUMAN IN A METAL BALL", 480, 900, a1, 28)
    a2 = smooth(seg(T, wd("lower a robot", 128) - .2, wd("lower a robot", 128) + .6))
    snap = seg(T, wd("snag or snap", 128), wd("snag or snap", 128) + .4)
    ry = lerp(-200, 560, a2) + 400 * ease_in(snap)
    cab = [(1440, 0), (1440 + 40 * math.sin(T), ry * .5), (1440, ry)] if snap <= 0 else [(1440, 0), (1460, 300)]
    ctx.move_to(*cab[0]); [ctx.line_to(*p) for p in cab[1:]]; stroke(ctx, "#FFD45A", 3)
    rrect(ctx, 1360, ry, 160, 100, 12); fs(ctx, "#E8803A", "#2A2A2A", 4)
    label(ctx, "ROBOT ON A 7-MILE CABLE", 1440, 900, a2, 28)
    if snap > 0: label(ctx, "SNAP", 1440, 380, snap, 36, "#FF5A4A")

@pshot(129, "cut")
def s129(ctx, t, T):
    ctx.set_source(rad(960, 540, 100, 1100, [(0, "#0E3550", 1), (1, "#020A12", 1)])); ctx.paint()
    icon(ctx, "clock", 960, 520, 4.0, (T - ts(129)) * 6)

@pshot(130, "cut")
def s130(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#3FA2CF", 1), (.3, "#0B3550", 1), (1, "#010509", 1)])); ctx.paint()
    u = seg(T, ts(130), te(130)); ph = (u * 2) % 1; down = u < .5
    y = lerp(120, 900, smooth(ph)) if down else lerp(900, 120, smooth(ph))
    modern_sphere_sub(ctx, 760, y, .35, T)
    bignum(ctx, "5–10 HOURS", 1400, 520, seg(T, wd("between five and ten hours", 130) - .2, wd("between five and ten hours", 130) + .4), 96, sub="JUST GOING DOWN AND UP")

@pshot(131, "cut")
def s131(ctx, t, T):
    pacific_map(ctx, T, 1.0, 960, 540, 1, 0)
    k = smooth(seg(T, wd("three or four cramped", 131) - .3, wd("three or four cramped", 131) + .4))
    p = (784, 842); ell(ctx, *p, 6, 6); fill(ctx, "#FFFFFF", k); glow(ctx, *p, 30, "#FFFFFF", .5 * k)
    label(ctx, "3–4 HOURS ON THE FLOOR", 1300, 760, k, 32)
    label(ctx, "OF A 2,500 KM TRENCH", 1300, 840, seg(T, wd("two thousand five hundred kilometers", 131) - .2, wd("two thousand five hundred kilometers", 131) + .4), 28, wt.AMBER)

@pshot(132, "cut")
def s132(ctx, t, T):
    hud(ctx, T, "HOW MUCH OF THE DEEP SEAFLOOR HAVE WE SEEN?", None, 1)
    k = smooth(seg(T, wd("tiny sliver", 132) - .3, wd("tiny sliver", 132) + .5))
    for i in range(20):
        for j in range(10):
            rrect(ctx, 460 + i * 50, 260 + j * 50, 44, 44, 4); fill(ctx, "#FFD45A" if (i == 0 and j == 0) and k > .5 else "#1C4A66", .9)
    bignum(ctx, "< 1%", 960, 900, k, 90, "#FFD45A", plate=False)

@pshot(133, "fade", .3)
def s133(ctx, t, T):
    ctx.set_source_rgb(.01, .02, .03); ctx.paint()
    text(ctx, "PAUSE.", 960, 560, 120, "#FFFFFF", "display", align="center", a=smooth(seg(T, ts(133) + .2, ts(133) + .7)))

@pshot(134, "cut")
def s134(ctx, t, T):
    floor(ctx, T, 760, "ivory")
    for k, (txt, p, c) in enumerate((("16,000 PSI", "sixteen thousand pounds", "#FF8A7A"), ("1–4 °C", "between one and four degrees", "#7FE3FF"), ("ZERO SUNLIGHT", "zero sunlight", "#FFD45A"))):
        label(ctx, txt, 420 + k * 540, 360, seg(T, wd(p, 134) - .1, wd(p, 134) + .4), 46, c)
    label(ctx, "NOTHING COMPLEX ALIVE...?", 960, 560, seg(T, wd("nothing complex", 134) - .2, wd("nothing complex", 134) + .4), 44)

@pshot(135, "cut")
def s135(ctx, t, T):
    lab(ctx, T)
    rrect(ctx, 760, 250, 400, 300, 8); fs(ctx, "#E8D9B0", "#1A1622", 4)
    ctx.save(); rrect(ctx, 770, 260, 380, 280, 6); ctx.clip(); pacific_map(ctx, T, .35, 960, 400, 1, 0, parchment=True); ctx.restore()
    st.person(ctx, 620, 900, 1.2, T, "biologist", 1, "smirk", dict(r="point"), look=(1, -.3 + nod(T, [wd("were certain", 135) + .1])), talk=talking(T, [(wd("were certain", 135) - .2, wd("dead zones", 135))]), rim="#9FE3FF")
    wt.stamp(ctx, 960, 400, "LIFELESS", T, wd("lifeless dead zones", 135) - .1, size=60)

@pshot(136, "cut")
def s136(ctx, t, T):
    lab(ctx, T)
    rrect(ctx, 760, 250, 400, 300, 8); fs(ctx, "#E8D9B0", "#1A1622", 4)
    ctx.save(); rrect(ctx, 770, 260, 380, 280, 6); ctx.clip(); pacific_map(ctx, T, .35, 960, 400, 1, 0, parchment=True); ctx.restore()
    fall_ = seg(T, ts(136) + .3, ts(136) + 1.2)
    ctx.save(); ctx.translate(0, 600 * ease_in(fall_)); ctx.rotate(.2 * fall_); wt.stamp(ctx, 960, 400, "LIFELESS", T, -10, size=60, a=1 - fall_); ctx.restore()
    st.person(ctx, 620, 900, 1.2, T, "biologist", 1, "shock", dict(r="head"), look=(1, -.3), rim="#9FE3FF")
    label(ctx, "WRONG.", 960, 700, seg(T, wd("more wrong", 136) - .1, wd("more wrong", 136) + .3), 60, "#FF5A4A")

film.bed("underwater", ts(116), ts(118), .5).bed("tense", ts(116), ts(133), .35)
film.bed("room", ts(118), ts(119), .5).bed("surface", ts(119), ts(121), .5).bed("room", ts(121), ts(122), .5)
film.bed("night", ts(123), ts(124), .5).bed("underwater", ts(124), ts(133), .4)
film.bed("room", ts(135), ts(137), .5)
film.cue(wd("second trap", 117), "boom", weight=1.2, gain=.6)
for p in ("Radio waves", "G P S", "Wi-Fi"): film.cue(wd(p, 119) + .5, "glitch", gain=.35)
film.cue(wd("satellite link", 121) - .3, "blip", gain=.5).cue(wd("satellite link", 121), "blip", gain=.5)
film.cue(wd("swallows the beam whole", 122), "whoosh", dur=1.0, gain=.3)
film.cue(wd("bounce sonar beams", 124), "sonar", gain=.6)
film.cue(wd("blurs out", 126), "glitch", gain=.4)
film.cue(wd("snag or snap", 128), "sfx", file="impactmetal-medium-001", gain=.6)
for k in range(8): film.cue(ts(129) + k * .5, "tick", gain=.4)
film.cue(wd("tiny sliver", 132), "data", dur=.8, gain=.35)
film.cue(ts(133) + .1, "heartbeat", gain=.5)
film.cue(wd("lifeless dead zones", 135) - .1, "stamp", gain=.7)
film.cue(ts(136) + .3, "scratch", dur=.5, gain=.4).cue(wd("more wrong", 136), "impact", weight=1.0, gain=.6)
