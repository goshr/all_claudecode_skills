"""Shots 94-115: pressure, and how engineers beat it."""
from kit2 import *
from act06 import deep, gauge

def wd(p, i): return w(p, ts(i) - .3)

@pshot(94, "cut")
def s94(ctx, t, T):
    deep(ctx, T, 6500, rays=False)
    u = smooth(seg(T, wd("slams shut", 94) - .3, wd("slams shut", 94) + .1))
    for sgn in (-1, 1):
        x = 960 + sgn * lerp(1100, 0, u)
        ctx.rectangle(x - (960 if sgn < 0 else 0), 0, 960, H); ctx.set_source(lin(x - 400 * sgn, 0, x, 0, [(0, "#05101A", 1), (1, "#1A3A50", 1)])); ctx.fill()
        ctx.move_to(x, 0); ctx.line_to(x, H); stroke(ctx, "#7FE3FF", 4, .6)
    label(ctx, "THE FIRST BARRIER", 960, 160, seg(T, ts(94) + .2, ts(94) + .8), 36)

c95 = Cam([(0, 960, 540, 1.0, 0)], hand=2); c95.shake(.05, 24, .8)
@pshot(95, "cut")
def s95(ctx, t, T):
    c95.apply(ctx, t - (ts(95) - ts(95)))
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#3A0E0A", 1), (1, "#0A0202", 1)])); ctx.paint()
    k = max(.05, back_out(min(1, seg(T, ts(95), ts(95) + .3)) ))
    ctx.save(); ctx.translate(960, 540); ctx.scale(k, k); text(ctx, "PRESSURE", 0, 70, 220, "#FFFFFF", "display", align="center"); ctx.restore()
    reset(ctx)

GY = 900
@pshot(96, "fade", .3)
def s96(ctx, t, T):
    st.street(ctx, T, "day", ground=GY - 80)
    k = smooth(seg(T, wd("column of air", 96) - .2, wd("column of air", 96) + 1.0))
    ctx.rectangle(860, 0, 200, (GY - 300) * k); fill(ctx, "#BFE3FF", .35)
    for i in range(6): arrow(ctx, [(900 + i * 25, 40), (900 + i * 25, 40 + (GY - 360) * k)], "#FFFFFF", 6, k, seed=i)
    up = smooth(seg(T, wd("column of air", 96), wd("column of air", 96) + .6))
    st.person(ctx, 960, GY, 1.1, T, "hero", 1, "think" if up > .5 else "neutral", dict(r="chin") if up > .5 else None, look=(.3, -.2 - .8 * up), rim="#FFD49A")
    bignum(ctx, "14.7 PSI", 1460, 480, seg(T, wd("fourteen point seven", 96) - .2, wd("fourteen point seven", 96) + .4), 100, sub="AIR PRESSURE AT SEA LEVEL")

@pshot(97, "cut")
def s97(ctx, t, T):
    st.street(ctx, T, "day", ground=GY - 80, cam_x=(T - ts(97)) * 60)
    wk = st.walk(T, ts(97) + .2, te(97), 600, 1300, 6)
    st.person(ctx, wk["x"], GY, 1.1, T, "hero", 1, "happy", dict(r="pocket"), walk=wk if wk["moving"] else None, rim="#FFD49A")
    label(ctx, "YOU DON'T NOTICE IT", 960, 160, seg(T, ts(97) + .2, ts(97) + .7), 34)

@pshot(98, "cut")
def s98(ctx, t, T):
    deep(ctx, T, 60, rays=True)
    n = int(clamp(seg(T, wd("every ten meters", 98), te(98) - .3)) * 6)
    for k in range(n + 1):
        y = 180 + k * 120
        rrect(ctx, 760, y, 400, 90, 10); fs(ctx, "#5A6670", "#1A2028", 4)
        text(ctx, f"{(k + 1) * 10} m  =  +1 ATM", 960, y + 58, 34, "#FFFFFF", "cond", bold=True, align="center")
    label(ctx, "EVERY 10 m = ONE MORE ATMOSPHERE", 960, 120, seg(T, wd("every ten meters", 98), wd("every ten meters", 98) + .5), 32)

@pshot(99, "cut")
def s99(ctx, t, T):
    floor(ctx, T, 820, "ivory")
    k = smooth(seg(T, wd("every direction", 99) - .3, wd("every direction", 99) + .6))
    for i in range(18):
        a = i / 18 * TAU; r0 = 700 - 120 * math.sin(T * 2 + i * .5)
        arrow(ctx, [(960 + r0 * math.cos(a), 520 + r0 * math.sin(a)), (960 + 130 * math.cos(a), 520 + 130 * math.sin(a))], "#7FE3FF", 9, k, seed=i)
    ell(ctx, 960, 520, 40, 40); fill(ctx, "#FF5A4A", k)
    label(ctx, "~11 KM OF SEAWATER ABOVE", 960, 140, seg(T, wd("eleven kilometers", 99) - .2, wd("eleven kilometers", 99) + .4), 34)

def pressure_card(ctx, T, i, val, sub):
    hud(ctx, T, "AT THE BOTTOM OF CHALLENGER DEEP", None, 1)
    bignum(ctx, val, 960, 560, seg(T, ts(i), ts(i) + .5), 170, sub=sub, plate=False)

@pshot(100, "cut")
def s100(ctx, t, T): pressure_card(ctx, T, 100, count(0, 111, smooth(seg(T, ts(100), te(100) - .2)), "{:.0f}") + " MPa", "MEGAPASCALS")
@pshot(101, "cut")
def s101(ctx, t, T): pressure_card(ctx, T, 101, count(0, 16100, smooth(seg(T, ts(101), te(101) - .2)), "{:,.0f}") + " PSI", "POUNDS PER SQUARE INCH")

@pshot(102, "cut")
def s102(ctx, t, T):
    hud(ctx, T, "VS. SEA LEVEL", None, 1)
    k = smooth(seg(T, ts(102) + .2, te(102) - .3))
    rrect(ctx, 300, 700, 30, 30, 4); fill(ctx, "#7FE3FF"); text(ctx, "SEA LEVEL ×1", 315, 780, 24, "#7FE3FF", "cond", bold=True, align="center")
    rrect(ctx, 500, 730 - 560 * k, 1200, 560 * k, 8); fill(ctx, "#FF8A7A", .85)
    text(ctx, "× " + count(1, 1100, k, "{:,.0f}"), 1100, 700 - 560 * k + 120, 110, "#FFFFFF", "display", align="center", a=smooth(seg(k, .1, .4)))

@pshot(103, "cut")
def s103(ctx, t, T):
    ctx.set_source(rad(960, 600, 100, 1200, [(0, "#3A4A5A", 1), (1, "#101820", 1)])); ctx.paint()
    rrect(ctx, 860, 760, 200, 150, 6); fs(ctx, "#F4F1E8", "#8A7A5A", 4)
    for k in range(10): ell(ctx, 860 + k * 20, 760, 6, 6); ell(ctx, 860 + k * 20, 910, 6, 6)
    fill(ctx, "#3A4A5A")
    rrect(ctx, 885, 785, 150, 100, 4); fill(ctx, "#C0392B", .7)
    lw = smooth(seg(T, wd("eight tons", 103) - .3, wd("postage stamp", 103) + .2))
    by = lerp(-500, 340, lw)
    rrect(ctx, 610, by, 700, 420, 12); ctx.set_source(lin(0, by, 0, by + 420, [(0, "#8A949C", 1), (1, "#3A4248", 1)])); ctx.fill()
    text(ctx, "8 TONS", 960, by + 250, 120, "#FFFFFF", "display", align="center")
    label(ctx, "ON A SINGLE POSTAGE STAMP", 960, 120, seg(T, wd("postage stamp", 103) - .2, wd("postage stamp", 103) + .3), 34)

def jet(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, spline_pts([(-260, 0), (-200, -30), (240, -30), (280, 0), (240, 26), (-200, 26)], 5, True)); fs(ctx, "#F4F4F0", "#2A2A2A", 3)
    poly(ctx, [(-20, 0), (60, 0), (-60, 120), (-120, 120)]); fs(ctx, "#C9D2DA", "#2A2A2A", 3)
    poly(ctx, [(-200, -20), (-250, -100), (-215, -100), (-170, -20)]); fs(ctx, "#2B4A8A", "#2A2A2A", 3)
    for k in range(10): ell(ctx, -150 + k * 34, -8, 6, 6); fill(ctx, "#203040")
    ctx.restore()

@pshot(104, "cut")
def s104(ctx, t, T):
    ctx.set_source(lin(0, 0, 0, H, [(0, "#2A2350", 1), (1, "#E79A8A", 1)])); ctx.paint()
    n = int(1 + clamp(seg(T, wd("fifty commercial jumbo jets", 104) - .2, te(104) - .4)) * 7)
    for k in range(n): jet(ctx, 960 + 20 * math.sin(k), 700 - k * 75, .55)
    st.person(ctx, 960, 980, .9, T, "hero", 1, "shock", dict(r="up", l="up"), crouch=.6, look=(0, -1))
    label(ctx, "50 JUMBO JETS  ON ONE BODY", 960, 120, seg(T, wd("fifty commercial jumbo jets", 104), wd("fifty commercial jumbo jets", 104) + .4), 34, "#FFFFFF")

@pshot(105, "cut")
def s105(ctx, t, T):
    hud(ctx, T, "SEAWATER GETS SQUEEZED", "AT 11 KM IT IS ~5% DENSER", 1)
    k = smooth(seg(T, wd("squeezes denser", 105) - .4, wd("squeezes denser", 105) + .8))
    for i in range(48):
        gx, gy = i % 8, i // 8
        sp = lerp(80, 60, k); x = 960 + (gx - 3.5) * sp; y = 560 + (gy - 2.5) * sp
        x += 4 * math.sin(T * 3 + i); y += 4 * math.cos(T * 2.7 + i)
        ell(ctx, x, y, 14, 14); fill(ctx, "#FF6A5A"); ell(ctx, x - 12, y - 10, 7, 7); fill(ctx, "#E6F6FF"); ell(ctx, x + 12, y - 10, 7, 7); fill(ctx, "#E6F6FF")

@pshot(106, "cut")
def s106(ctx, t, T):
    deep(ctx, T, 8000, rays=False)
    k = seg(T, wd("implodes violently", 106) - .1, wd("implodes violently", 106) + .1)
    r = 150 * (1 - smooth(k))
    if r > 3:
        ell(ctx, 960, 540, r, r); ctx.set_source(rad(920, 500, 5, r, [(0, "#FFFFFF", .8), (1, "#7FE3FF", .25)])); ctx.fill(); stroke(ctx, "#E6F6FF", 3)
    flash(ctx, .7 * pulse(T, wd("implodes violently", 106) + .1, .01, .25))
    if k >= 1: wt.bubbles(ctx, 960, 540, T, wd("implodes violently", 106) + .1, 24, 9, rise=300, spread=200)
    label(ctx, "TRAPPED AIR IMPLODES", 960, 160, seg(T, ts(106) + .1, ts(106) + .5), 36)

@pshot(107, "cut")
def s107(ctx, t, T):
    deep(ctx, T, 150, rays=True)
    nuke_sub(ctx, kf(T, [(ts(107), 400), (te(107), 1300)]), 420, .9, T=T)
    k = smooth(seg(T, wd("top few hundred meters", 107) - .3, wd("top few hundred meters", 107) + .4))
    dashes(ctx, [(0, 700), (W, 700)], "#FF8A7A", 4, k)
    label(ctx, "MILITARY SUB LIMIT  ~ FEW HUNDRED m", 960, 760, k, 30, "#FF8A7A")
    label(ctx, "NUCLEAR SUBMARINE", 960, 160, seg(T, wd("nuclear submarine", 107) - .2, wd("nuclear submarine", 107) + .4), 34)

@pshot(108, "cut")
def s108(ctx, t, T):
    u = seg(T, ts(108), te(108)); deep(ctx, T, lerp(300, 3000, u), rays=False)
    cr = smooth(seg(T, wd("fold inward", 108) - .3, wd("soda can", 108) + .4))
    nuke_sub(ctx, 960, 480 + 60 * u, 1.0, cr, T)
    ctx.set_source(rad(960, 500, 300, 1200, [(0, "#000", 0), (1, "#000", .4)])); ctx.paint()
    if cr > .5:
        ctx.save(); ctx.translate(1600, 300); rrect(ctx, -50, -90, 100, 180, 20); fs(ctx, "#C0392B", "#2A2A2A", 3)
        ctx.move_to(-50, 0); ctx.line_to(-20, -10); ctx.line_to(0, 10); ctx.line_to(20, -10); ctx.line_to(50, 0); stroke(ctx, "#2A2A2A", 4); ctx.restore()
        label(ctx, "LIKE A SODA CAN", 1600, 470, seg(cr, .5, 1), 28)
    label(ctx, "THOUSANDS OF METERS ABOVE THE TRENCH WALLS", 960, 140, seg(T, wd("thousands of meters", 108) - .2, wd("thousands of meters", 108) + .4), 28, "#FF8A7A")

@pshot(109, "fade", .4)
def s109(ctx, t, T):
    st.office(ctx, T, True)
    rrect(ctx, 1000, 250, 640, 400, 10); fs(ctx, "#F4F1E8", "#1A1622", 6)
    ctx.save(); ctx.translate(1320, 450); nuke_sub(ctx, 0, 0, .4, smooth(seg(T, wd("scrap metal", 109) - .3, wd("scrap metal", 109) + .4)), T); ctx.restore()
    st.person(ctx, 720, 900, 1.2, T, "engineer", 1, "worried" if T < wd("scrap metal", 109) else "angry", dict(r="point"), look=(1, -.3),
              talk=talking(T, [(ts(109) + .3, te(109) - .3)]), rim="#9FE3FF")

@pshot(110, "cut")
def s110(ctx, t, T):
    st.office(ctx, T, True)
    th = seg(T, wd("throw out", 110) - .1, wd("throw out", 110) + .9)
    rrect(ctx, 1320, 780, 160, 120, 10); fs(ctx, "#3A3A44", "#1A1622", 5)
    x = lerp(860, 1400, smooth(th)); y = lerp(560, 800, th * th) - 200 * there_and_back(th)
    ctx.save(); ctx.translate(x, y); ctx.rotate(th * 3); nuke_sub(ctx, 0, 0, .25); ctx.restore()
    st.person(ctx, 720, 900, 1.2, T, "engineer", 1, "smirk" if th >= 1 else "angry", dict(r=(110, -80) if th < .3 else (100, -140)), look=(1, -.1), rim="#9FE3FF")
    label(ctx, "THROW OUT THE SUBMARINE SHAPE", 960, 140, seg(T, wd("normal submarine", 110) - .3, wd("normal submarine", 110) + .3), 32)

@pshot(111, "cut")
def s111(ctx, t, T):
    hud(ctx, T, "A LONG CYLINDER AT 11 KM", None, 1)
    k = smooth(seg(T, wd("long cylinder", 111), te(111)))
    pinch = 90 * k
    ctx.move_to(460, 440); ctx.curve_to(760, 440 + pinch, 1160, 440 + pinch, 1460, 440); ctx.line_to(1460, 640); ctx.curve_to(1160, 640 - pinch, 760, 640 - pinch, 460, 640); ctx.close_path()
    fs(ctx, "#0E3A52", "#7FE3FF", 4)
    for i in range(6):
        x = 560 + i * 160; arrow(ctx, [(x, 260), (x, 400 + pinch * .6)], "#FF8A7A", 9, 1, seed=i); arrow(ctx, [(x, 820), (x, 680 - pinch * .6)], "#FF8A7A", 9, 1, seed=i + 9)
    if k > .6: wt.stamp(ctx, 960, 900, "BUCKLES", T, wd("long cylinder", 111) + 1.6, size=70)

@pshot(112, "cut")
def s112(ctx, t, T):
    hud(ctx, T, "THE SPHERE", "FORCE SPREAD EVENLY", 1)
    ctx.new_path(); ctx.arc(960, 540, 230, 0, TAU); fs(ctx, "#0E3A52", "#7FE3FF", 5)
    k = smooth(seg(T, wd("spreads external force", 112) - .3, wd("spreads external force", 112) + .8))
    for i in range(24):
        a = i / 24 * TAU; arrow(ctx, [(960 + 380 * math.cos(a), 540 + 380 * math.sin(a)), (960 + 250 * math.cos(a), 540 + 250 * math.sin(a))], "#FF8A7A", 7, k, seed=i)
    label(ctx, "NEAR-PERFECT SPHERE", 960, 870, seg(T, wd("near-perfect sphere", 112) - .2, wd("near-perfect sphere", 112) + .4), 34, "#7FE3FF")

@pshot(113, "cut")
def s113(ctx, t, T):
    hud(ctx, T, "ONE TINY FLAW", None, 1)
    z = kf(T, [(ts(113), 1.0), (wd("tiny flaw inside a weld", 113) + .5, 3.0, "io")])
    ctx.save(); ctx.translate(960, 540); ctx.scale(z, z); ctx.translate(-1060, -540)
    ctx.new_path(); ctx.arc(960, 540, 230, 0, TAU); fs(ctx, "#0E3A52", "#7FE3FF", 5 / z)
    ctx.move_to(1150, 480); ctx.line_to(1185, 500); stroke(ctx, "#FF5A4A", 3 / z)
    ctx.restore()
    p = .5 + .5 * math.sin(T * 8)
    if z > 2: glow(ctx, 960 + (1167 - 1060) * z, 540 + (490 - 540) * z, 60, "#FF5A4A", .6 * p)
    pk = seg(T, wd("punch through instantly", 113) - .2, wd("punch through instantly", 113) + .3)
    if pk > 0:
        fx, fy = 960 + (1167 - 1060) * z, 540 + (490 - 540) * z
        arrow(ctx, [(fx + 400, fy - 200), (fx + 20, fy - 10)], "#FF5A4A", 16, smooth(pk)); flash(ctx, .4 * pulse(T, wd("punch through instantly", 113) + .1, .01, .2), "#FF5A4A")
    for k2, p2 in enumerate(("microscopic dent", "tiny flaw inside a weld", "hairline imperfection")):
        label(ctx, p2.upper(), 360, 300 + k2 * 90, seg(T, wd(p2, 113) - .1, wd(p2, 113) + .3), 26, "#FFE2B0", align="left")

@pshot(114, "cut")
def s114(ctx, t, T):
    hud(ctx, T, "TRIESTE  ·  1960", "CROSS SECTION", 1)
    trieste(ctx, 960, 380, 1.2, T * .2, lamps=.4, sway=.1)
    pts = [("CAST-STEEL CREW SPHERE", "walls 12+ cm thick", (900, 700), (420, 860), wd("cast-steel ball", 114)),
           ("FLOAT FULL OF GASOLINE", "doesn't compress like air", (700, 380), (360, 200), wd("filled with gasoline", 114))]
    for name, sub, p, q, t0 in pts:
        wt.callout(ctx, p, q, name, sub, seg(T, t0 - .2, t0 + .8), "#FFFFFF", 30)
    if T > wd("twelve centimeters", 114) - .2:
        bignum(ctx, "12+ cm", 1500, 820, seg(T, wd("twelve centimeters", 114) - .2, wd("twelve centimeters", 114) + .3), 80, sub="STEEL WALL")

@pshot(115, "cut")
def s115(ctx, t, T):
    st.room(ctx, T, True, "#3A4450", 860, window=False)
    ctx.new_path(); ctx.arc(960, 560, 200, 0, TAU); ctx.set_source(rad(900, 500, 10, 210, [(0, "#E6EAEE", 1), (1, "#7A848C", 1)])); ctx.fill()
    for k in range(6):
        ph = (T * 2 + k / 6) % 1; a = -.6 + ph * .8
        ctx.move_to(1150, 450); ctx.line_to(1150 + 140 * math.cos(a) * ph, 450 + 140 * math.sin(a) * ph); stroke(ctx, "#FFD45A", 3, 1 - ph)
    rrect(ctx, 1150, 380, 220, 60, 8); fs(ctx, "#2A3644", "#0E141A", 3)
    st.person(ctx, 1450, 900, 1.15, T, "pilot", -1, "think", dict(r=(80, -60)), look=(-1, 0), rim="#9FE3FF", rim_side=-1)
    if T > wd("luxury watch", 115) - .4:
        k = smooth(seg(T, wd("luxury watch", 115) - .4, wd("luxury watch", 115) + .3))
        ell(ctx, 460, 420, 150 * k, 150 * k); fs(ctx, "#F4F1E8", "#C9A777", 10)
        for g in range(12): a = g / 12 * TAU; ctx.move_to(460 + 120 * k * math.cos(a), 420 + 120 * k * math.sin(a)); ctx.line_to(460 + 135 * k * math.cos(a), 420 + 135 * k * math.sin(a))
        stroke(ctx, "#2A2A2A", 3); ctx.move_to(460, 420); ctx.line_to(460 + 90 * k * math.cos(T), 420 + 90 * k * math.sin(T)); stroke(ctx, "#2A2A2A", 4)
        label(ctx, "TIGHTER THAN A LUXURY WATCH", 460, 640, k, 26)
    label(ctx, "FORGED TITANIUM SPHERE", 960, 140, seg(T, wd("titanium spheres", 115) - .2, wd("titanium spheres", 115) + .4), 34)

# ---- sound
film.bed("underwater", ts(94), ts(96), .5).bed("tense", ts(94), ts(109), .35)
film.bed("street", ts(96), ts(98), .6).bed("underwater", ts(98), ts(100), .5)
film.bed("underwater", ts(105), ts(109), .5).bed("room", ts(109), ts(111), .6).bed("room", ts(115), ts(116), .5)
film.cue(wd("slams shut", 94), "impact", weight=1.6, gain=.8)
film.cue(ts(95), "boom", weight=1.8, gain=.9)
film.cue(wd("fourteen point seven", 96), "data", dur=.8, gain=.35)
for k in range(7): film.cue(wd("every ten meters", 98) + k * .5, "sfx", file="impactmetal-light-00%d" % (k % 5), gain=.4)
film.cue(wd("every direction", 99), "riser", dur=1.4, gain=.35)
film.cue(ts(100), "data", dur=1.2, gain=.4).cue(ts(101), "data", dur=1.2, gain=.4).cue(ts(102) + .2, "riser", dur=2.0, gain=.35)
film.cue(wd("postage stamp", 103), "impact", weight=1.4, gain=.7)
film.cue(wd("fifty commercial jumbo jets", 104), "whoosh", dur=1.2, gain=.4)
film.cue(wd("implodes violently", 106) + .08, "boom", weight=1.6, gain=.8)
film.cue(wd("fold inward", 108), "sfx", file="impactmetal-heavy-004", gain=.8).cue(wd("soda can", 108), "sfx", file="impactmetal-heavy-001", gain=.6)
film.cue(wd("throw out", 110) + .8, "sfx", file="impactmetal-medium-002", gain=.6)
film.cue(wd("long cylinder", 111) + 1.6, "stamp", gain=.6)
film.cue(wd("punch through instantly", 113), "impact", weight=1.3, gain=.7)
film.cue(wd("titanium spheres", 115), "sfx", file="metalclick", gain=.5)
