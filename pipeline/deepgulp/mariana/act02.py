"""Shots 25-49: the trap, teaser, rewind, HMS Challenger 1875."""
from kit2 import *

def wd(p, i): return w(p, ts(i) - .3)

@pshot(25)
def s25(ctx, t, T):
    u = seg(T, ts(25), te(25))
    X.abyss_bg(ctx, T, depth=.55 + .4 * u, seed=71, tint=ABYSS)
    X.snow(ctx, T, 140, seed=72, layer_z=.8, a=.5 * (1 - .5 * u), fall=-30)
    for i, (x, y) in enumerate(((560, 380), (1360, 600))):
        X.beam(ctx, x, y, 90, 14, 900 * (1 - .6 * u), a=.5 * (1 - .5 * u), t=T, seed=i)
    label(ctx, "THE DEEPER YOU GO...", 960, 160, seg(T, ts(25) + .4, ts(25) + 1.0), 34)

@pshot(26)
def s26(ctx, t, T):
    u = smooth(seg(T, wd("trap", 26) - .2, wd("trap", 26) + .6))
    X.abyss_bg(ctx, T, depth=.9, seed=73, tint=ABYSS)
    gap = lerp(520, 120, u)
    for sgn in (-1, 1):                                    # trench walls closing like jaws
        xs = 960 + sgn * gap
        pts = [(xs, -50), (xs + sgn * 40, 200), (xs - sgn * 10, 420), (xs + sgn * 60, 640), (xs, 900), (xs + sgn * 30, 1130), (sgn * 2200 + 960, 1130), (sgn * 2200 + 960, -50)]
        poly(ctx, pts); ctx.set_source(lin(xs, 0, xs + sgn * 500, 0, [(0, "#2A3A48", 1), (1, "#05101A", 1)])); ctx.fill()
        poly(ctx, pts[:6], False); stroke(ctx, "#5A8AA8", 3, .6)
    py = kf(T, [(ts(26), 100), (te(26), 700, "in")])
    if u < .95: dsc_sub(ctx, 960, py, .25, T, lights=1, rot=0)
    flash(ctx, .4 * pulse(T, wd("break", 26), .02, .3))
    label(ctx, "A TRAP", 960, 160, seg(T, wd("trap", 26), wd("trap", 26) + .4), 40, "#FF8A7A")

@pshot(27)
def s27(ctx, t, T):
    ctx.set_source_rgb(.01, .03, .05); ctx.paint()
    beats = [wd("strange things", 27), wd("one disturbing object", 27), wd("you have to see", 27)]
    titles = ["STRANGE LIFE", "A DISTURBING OBJECT", "HOW WE FOUND IT"]
    for k in range(3):
        x0 = 90 + k * 600; a = smooth(seg(T, beats[k] - .2, beats[k] + .4))
        if a <= 0: continue
        rrect(ctx, x0, 220, 540, 560, 16); fill(ctx, "#0A2236", a)
        ctx.save(); rrect(ctx, x0, 220, 540, 560, 16); ctx.clip(); ctx.translate(x0 + 270, 500)
        if k == 0: angler(ctx, 0, 0, 1.1, T)
        elif k == 1:
            lit(ctx, 0, 120, 380, .5 * a); ell(ctx, 0, 140, 90, 26); fill(ctx, "#DDE2E0", .5 * a); text(ctx, "?", 0, 60, 120, "#FFFFFF", "display", align="center", a=a)
        else:
            seascape(ctx, T, 0); challenger(ctx, 0, 60, .5, T)
        ctx.restore()
        rrect(ctx, x0, 220, 540, 560, 16); stroke(ctx, "#7FE3FF", 3, a)
        text(ctx, titles[k], x0 + 270, 840, 34, "#FFFFFF", "cond", bold=True, align="center", track=.12, a=a)

@pshot(28, "fade", .4)
def s28(ctx, t, T):
    u = seg(T, ts(28), te(28))
    seascape(ctx, T, 560, sepia=smooth(u))
    challenger(ctx, 960, 640, .9, T)
    for i in range(6):                                    # rewind streaks
        y = (hash1(i, 3) * H + T * 2400) % H; ctx.rectangle(0, y, W, 3 + 6 * hash1(i, 4)); fill(ctx, "#FFFFFF", .25 * (1 - u))
    ctx.set_source_rgba(0, 0, 0, .55 * (1 - smooth(u))); ctx.paint()
    text(ctx, "<<  REWIND", 120, 140, 44, "#FFFFFF", "mono", a=.8 * (1 - smooth(seg(u, .7, 1))) * (.6 + .4 * math.sin(T * 10)))

@pshot(29, "white", .3)
def s29(ctx, t, T):
    seascape(ctx, T, 620, "dawn", sepia=.6)
    u = seg(T, ts(29), ts(29) + 1.2); s = "MARCH 23, 1875"; n = int(len(s) * smooth(u) + .999)
    text(ctx, s[:n], 960, 430, 130, "#FFF8E8", "display", align="center", shadow=("#000000", 0, 4, .5))
    text(ctx, "WESTERN PACIFIC OCEAN", 960, 500, 34, "#3A2A18", "cond", bold=True, align="center", track=.2, a=smooth(seg(T, ts(29) + 1, ts(29) + 1.8)))

c30 = Cam([(0, 960, 540, 1.0, 0)], hand=3)
@pshot(30)
def s30(ctx, t, T):
    cx = (T - ts(30)) * 30
    seascape(ctx, T, 600, cam_x=cx)
    for i, x in enumerate((1500, 1700, 1820)):
        ell(ctx, x - cx * .3, 600, 110 - i * 20, 26); fill(ctx, "#4A6A5A", .7)
    challenger(ctx, kf(T, [(ts(30), 500), (te(30), 1100)]), 690, 1.15, T)
    for i in range(12):
        ph = (T * .5 + i / 12) % 1; ell(ctx, 300 + i * 120 - cx * 2 % 120, 760 + 30 * ph, 30 + 20 * ph, 4); fill(ctx, "#FFFFFF", .3 * (1 - ph))
    label(ctx, "HMS CHALLENGER", 960, 140, seg(T, wd("H M S Challenger", 30), wd("H M S Challenger", 30) + .5), 40, sub="BRITISH RESEARCH SHIP  ·  1875")

@pshot(31, "fade", .4)
def s31(ctx, t, T):
    arc = pacific_map(ctx, T, 1.0, 960, 540, 0, 1, parchment=True)
    u = smooth(seg(T, ts(31), te(31) - .5))
    track = [(1700, 200), (1400, 360), (1100, 560), (900, 720)]
    dashes(ctx, track, "#5A2A18", 4, u)
    p, hd = at(track, u)
    ctx.save(); ctx.translate(*p); ell(ctx, 0, 0, 16, 10); fill(ctx, "#3A2618"); ctx.restore()
    pin = seg(T, wd("southwest", 31) - .1, wd("southwest", 31) + .4)
    if pin > 0:
        py = 800 - 60 * (1 - back_out(min(1, pin))); ell(ctx, 830, py, 16, 16); fill(ctx, "#C0392B"); glow(ctx, 830, py, 50, "#C0392B", .4)
        label(ctx, "SW OF THE MARIANA ISLANDS", 830, 900, pin, 30, "#FFFFFF")
    text(ctx, "MARIANA ISLANDS", 1080, 330, 30, "#3A2A18", "sc", align="center", a=.9)

def strike(ctx, T, i, kind, label_):
    hud(ctx, T, None, None, 1)
    a = smooth(seg(T, ts(i), ts(i) + .3))
    icon(ctx, kind, 960, 500, 2.2, T, a=a)
    xmark(ctx, 960, 500, 170, seg(T, ts(i) + .35, ts(i) + .75))
    text(ctx, label_, 960, 800, 44, "#FFFFFF", "cond", bold=True, align="center", track=.2, a=a)

@pshot(32)
def s32(ctx, t, T): strike(ctx, T, 32, "sonar", "NO SONAR")

@pshot(33)
def s33(ctx, t, T): strike(ctx, T, 33, "satellite", "NO SATELLITES")

# the sounding: rope over the rail
SA_X, SB_X = 760, 1180
@pshot(34, "fade", .4)
def s34(ctx, t, T):
    deck(ctx, T)
    tie = seg(T, wd("tied a heavy lead weight", 34), wd("thick hemp rope", 34) + .4)
    drop = seg(T, wd("dropped it over the rail", 34), wd("dropped it over the rail", 34) + 1.2)
    coil(ctx, 520, 880)
    wx = lerp(SA_X + 120, 1000, smooth(drop)); wy = lerp(720, 1200, ease_in(drop))
    rope_line(ctx, [(520, 860), (640, 760), (wx, wy - 30)])
    rrect(ctx, wx - 18, wy - 30, 36, 50, 8); fs(ctx, "#5A5E66", "#1A1C20", 3)
    st.person(ctx, SA_X, 940, 1.2, T, "sailorA", 1, "think" if tie < 1 else "neutral", dict(r=(wx - SA_X - 50, -80) if drop == 0 else "down"), look=(1, .6), rim="#FFE2B0")
    st.person(ctx, SB_X + 300, 940, 1.15, T, "sailorB", -1, "tired", dict(r="hip"), look=(-1, .2), rim="#FFE2B0", rim_side=-1)
    label(ctx, "LEAD WEIGHT + HEMP ROPE", 960, 150, seg(T, wd("lead weight", 34), wd("lead weight", 34) + .5), 32)
    if T > wd("go slack", 34) - .2: label(ctx, "WAIT FOR THE LINE TO GO SLACK", 960, 230, seg(T, wd("go slack", 34) - .2, wd("go slack", 34) + .3), 28, "#FFE2B0")

def water_fall(ctx, T, depth_frac, seabed=None, counter=None, u=1.0):
    """Underwater view following the lead weight down. depth_frac 0 bright .. 1 black."""
    top = mix("#3FA2CF", "#02101C", depth_frac); bot = mix("#1C6F9C", "#000308", depth_frac)
    ctx.set_source(lin(0, 0, 0, H, [(0, top, 1), (1, bot, 1)])); ctx.paint()
    X.snow(ctx, T, 120, seed=81, layer_z=.9, a=.5, fall=200)
    rope_line(ctx, [(960, -20), (960, 520)], 1, 5)
    rrect(ctx, 942, 520, 36, 54, 8); fs(ctx, "#6A6E76", "#1A1C20", 3)
    for i in range(5):
        y = (T * 600 + i * 220) % (H + 200) - 100; ctx.move_to(990, y); ctx.line_to(1010, y); stroke(ctx, "#E6F6FF", 3, .5)
    if seabed is not None:
        y = lerp(H + 100, 620, seabed)
        ctx.move_to(0, H); ctx.line_to(0, y + 30); ctx.curve_to(600, y - 20, 1300, y + 40, W, y); ctx.line_to(W, H); ctx.close_path(); fill(ctx, "#C9B27A")
    if counter: bignum(ctx, counter, 1500, 520, u, 110, sub="FATHOMS")

@pshot(35, "cut")
def s35(ctx, t, T):
    land = seg(T, wd("stopped", 35), wd("stopped", 35) + .6)
    water_fall(ctx, T, .25, seabed=smooth(seg(T, ts(35), wd("stopped", 35))))
    if land > 0: text(ctx, "USUALLY: A COUPLE OF MILES", 960, 200, 36, "#FFFFFF", "cond", bold=True, align="center", track=.12, a=smooth(land))

@pshot(36, "cut")
def s36(ctx, t, T):
    deck(ctx, T)
    coil(ctx, 520, 880, 60 - 30 * seg(T, ts(36), te(36)))
    rope_line(ctx, [(520, 860), (900, 650), (1040, 760)])
    for i in range(6):
        y = 650 + ((T * 900 + i * 40) % 240); ctx.move_to(1000, y); ctx.line_to(1010, y + 10); stroke(ctx, "#8A6A40", 3)
    surprised = T > wd("didn't stop", 36)
    st.person(ctx, SA_X, 940, 1.2, T, "sailorA", 1, "shock" if surprised else "neutral", dict(r=(60, -40)), look=(1, .5) if not surprised else (-1, -.1), rim="#FFE2B0")
    st.person(ctx, SB_X + 300, 940, 1.15, T, "sailorB", -1, "shock" if surprised else "tired", dict(r="point") if surprised else dict(r="hip"), look=(1, .3) if surprised else (1, -.1), talk=talking(T, [(w("didn't stop", ts(36)) + .2, w("didn't stop", ts(36)) + 1.2)]), rim="#FFE2B0", rim_side=-1)
    label(ctx, "IT DIDN'T STOP", 960, 160, seg(T, wd("didn't stop", 36), wd("didn't stop", 36) + .4), 40, "#FF8A7A")

@pshot(37, "cut")
def s37(ctx, t, T): water_fall(ctx, T, .45, counter="1,000", u=seg(T, ts(37), ts(37) + .3))
@pshot(38, "cut")
def s38(ctx, t, T): water_fall(ctx, T, .65, counter="2,000", u=seg(T, ts(38), ts(38) + .3))
@pshot(39, "cut")
def s39(ctx, t, T): water_fall(ctx, T, .85, counter="3,000", u=seg(T, ts(39), ts(39) + .3))

c40 = Cam([(0, 960, 600, 1.0, 0), (9, 1000, 620, 1.12, 0, "io")], hand=3)
@pshot(40, "cut")
def s40(ctx, t, T):
    c40.apply(ctx, t); deck(ctx, T)
    rope_line(ctx, [(300, 870), (900, 640), (1040, 760)])
    for i in range(6):
        y = 650 + ((T * 700 + i * 40) % 240); ctx.move_to(1000, y); ctx.line_to(1010, y + 10); stroke(ctx, "#8A6A40", 3)
    st.person(ctx, 420, 960, 1.1, T, "captain", 1, "think", dict(r="chin"), look=(1, .3 + nod(T, [ts(40) + 2.5, ts(40) + 5.5])), rim="#FFE2B0")
    st.person(ctx, 640, 960, 1.15, T, "scientist", 1, "shock", dict(r="chin"), look=(1, .5), rim="#FFE2B0")
    st.person(ctx, 1260, 960, 1.15, T, "sailorA", -1, "shock", dict(r="point"), look=(-1, .6), talk=talking(T, [(ts(40) + 1.0, ts(40) + 2.4)]), rim="#FFE2B0", rim_side=-1)
    st.person(ctx, 1480, 960, 1.1, T, "sailorB", -1, "worried", dict(r="head"), look=(-1, .5), rim="#FFE2B0", rim_side=-1)
    reset(ctx)
    label(ctx, "4+ MILES OF ROPE", 960, 140, seg(T, wd("four miles", 40), wd("four miles", 40) + .4), 36, wt.AMBER)

@pshot(41, "cut")
def s41(ctx, t, T):
    deck(ctx, T)
    pull = math.sin((T - ts(41)) * 5)
    rope_line(ctx, [(200, 840), (700, 700 + 10 * pull), (1040, 760)])
    for k, (x, ch, f) in enumerate(((600, "sailorA", 1), (800, "sailorB", 1), (420, "captain", 1))):
        st.person(ctx, x, 950, 1.1, T, ch, f, "tired" if k < 2 else "think", dict(r=(70, -20 + 15 * math.sin((T - ts(41)) * 5 + k))), lean=-8, rim="#FFE2B0")
    label(ctx, "TENSION EASED", 960, 150, seg(T, ts(41) + .3, ts(41) + .9), 32)

def logbook(ctx, T, lines, u_list, circle_u=0.0):
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#5A4030", 1), (1, "#1A100A", 1)])); ctx.paint()
    rrect(ctx, 360, 120, 1200, 780, 12); ctx.set_source(lin(0, 120, 0, 900, [(0, "#F2E6C8", 1), (1, "#E2D2AA", 1)])); ctx.fill()
    ctx.move_to(960, 120); ctx.line_to(960, 900); stroke(ctx, "#B8A47A", 3)
    for k in range(14): ctx.move_to(420, 200 + k * 50); ctx.line_to(1500, 200 + k * 50); stroke(ctx, "#C8B88A", 1.2, .6)
    text(ctx, "H.M.S. CHALLENGER  —  SOUNDINGS", 660, 180, 30, "#3A2A18", "sc", align="center")
    for k, (s, u) in enumerate(zip(lines, u_list)):
        if u > 0: text(ctx, typed(s, u), 1010, 330 + k * 150, 64, "#2A1A10", "hand")
    if circle_u > 0: hand_circle(ctx, 1220, 440, 300, 130, "#B03A2E", 6, circle_u)

@pshot(42, "cut")
def s42(ctx, t, T):
    logbook(ctx, T, ["4,475 fathoms"], [seg(T, ts(42), ts(42) + 1.6)])
    st.person(ctx, 220, 960, 1.2, T, "scientist", 1, "shock", dict(r="cover"), look=(1, -.2 + .3 * math.sin(T * 1.5)))

@pshot(43, "cut")
def s43(ctx, t, T):
    seascape(ctx, T, 160)
    challenger(ctx, 600, 240, .35, T)
    u = smooth(seg(T, ts(43), te(43) - .3))
    y1 = lerp(250, 980, u); ctx.move_to(660, 250); ctx.line_to(660, y1); stroke(ctx, "#C9A777", 4)
    wt.dim_bar(ctx, 250, 250 + 1e-3, 250, "", 0)
    ctx.move_to(900, 250); ctx.line_to(900, y1); stroke(ctx, wt.AMBER, 6)
    for k in range(9): yy = 250 + k * 90; ctx.move_to(890, yy); ctx.line_to(910, yy); stroke(ctx, wt.AMBER, 3, .7 if yy < y1 else 0)
    bignum(ctx, count(0, 8180, u, "{:,.0f}") + " m", 1350, 600, seg(T, ts(43), ts(43) + .4), 110, sub="STRAIGHT DOWN  (~26,800 FT)")

@pshot(44, "cut")
def s44(ctx, t, T):
    st.room(ctx, T, True, "#4A3A2A", 860)
    glow(ctx, 960, 300, 300, "#FFC27A", .35)
    st.table(ctx, 960, 900, 600, 170)
    st.person(ctx, 680, 900, 1.15, T, "scientist", 1, "think" if T < wd("gauge had failed", 44) else "worried", dict(r="front") if talking(T, [(wd("drifted sideways", 44) - .4, wd("current", 44) + .4)]) else dict(r="chin"), look=(1, .2),
              talk=talking(T, [(wd("drifted sideways", 44) - .4, wd("current", 44) + .4)]), sit=True, rim="#FFC27A")
    st.person(ctx, 1250, 900, 1.15, T, "captain", -1, "angry", dict(r="point") if talking(T, [(wd("gauge had failed", 44) - .4, te(44))]) else dict(r="table"), look=(-1, .1),
              talk=talking(T, [(wd("gauge had failed", 44) - .4, te(44))]), sit=True, rim="#FFC27A", rim_side=-1)
    b = seg(T, wd("drifted sideways", 44) - .2, wd("drifted sideways", 44) + .4)
    cbubble(ctx, 760, 380, 380, 230, b, lambda c: [arrow(c, [(-120, 0), (120, -10)], "#3FA7A0", 10, 1), text(c, "CURRENT?", 0, 60, 34, "#1A1622", "cond", bold=True, align="center")])
    g = seg(T, wd("gauge had failed", 44) - .2, wd("gauge had failed", 44) + .4)
    cbubble(ctx, 1240, 360, 320, 220, g, lambda c: [icon(c, "clock", 0, -10, .8, T, c="#1A1622"), text(c, "BROKEN?", 0, 80, 32, "#1A1622", "cond", bold=True, align="center")], tail=(30, 70))

@pshot(45, "cut")
def s45(ctx, t, T):
    deck(ctx, T)
    ph = (T - ts(45)) * 1.4
    rope_line(ctx, [(200, 840), (700, 700 + 14 * math.sin(ph * 4)), (1040, 760)])
    for k, (x, ch) in enumerate(((600, "sailorA"), (800, "sailorB"))):
        st.person(ctx, x, 950, 1.1, T, ch, 1, "tired", dict(r=(70, -20 + 20 * math.sin(ph * 4 + k))), lean=-8, rim="#FFE2B0")
    chk = seg(T, wd("checked every mark", 45) - .2, wd("checked every mark", 45) + 1.0)
    st.person(ctx, 1300, 950, 1.1, T, "scientist", -1, "think", dict(r=(50, -10)), look=(-1, .5), rim="#FFE2B0", rim_side=-1)
    for k in range(5):
        if chk * 5 > k: tick(ctx, 1180 + k * 50, 590, 34, "#3FA7A0")
    label(ctx, "HAUL IT BACK · CHECK · DROP AGAIN", 960, 150, seg(T, ts(45) + .2, ts(45) + .8), 30)
    if T > wd("all over again", 45): flash(ctx, .15 * pulse(T, wd("all over again", 45), .02, .3))

@pshot(46, "cut")
def s46(ctx, t, T):
    logbook(ctx, T, ["4,475 fathoms", "4,475 fathoms"], [1, seg(T, ts(46) + .2, ts(46) + 1.4)], seg(T, wd("same number", 46) - .1, wd("same number", 46) + .7))
    st.person(ctx, 220, 960, 1.2, T, "scientist", 1, "shock" if T > wd("same number", 46) else "think", dict(r="head") if T > wd("same number", 46) else dict(r="chin"), look=(1, -.2))

@pshot(47, "fade", .4)
def s47(ctx, t, T):
    st.room(ctx, T, True, "#5A4A36", 860)
    glow(ctx, 1300, 300, 360, "#FFC27A", .4)
    ctx.save(); ctx.translate(1080, 560); ctx.rotate(-.05)
    rrect(ctx, -330, -200, 660, 400, 8); fill(ctx, "#E8D9B0"); ctx.restore()
    ctx.save(); rrect(ctx, 760, 370, 640, 380, 8); ctx.clip(); pacific_map(ctx, T, .6, 1080, 520, 1, 0, parchment=True); ctx.restore()
    st.table(ctx, 1080, 900, 820, 140)
    write = seg(T, wd("printed that spot", 47) - .2, wd("labeled it the Challenger Deep", 47) + 1.4)
    pin = (1080 + (784 - 960) * .6, 520 + (842 - 540) * .6)
    if write > .3: ell(ctx, *pin, 10, 10); fill(ctx, "#8A2A1A")
    text(ctx, typed("Challenger Deep", seg(write, .4, 1)), pin[0] + 20, pin[1] + 40, 34, "#3A1A10", "hand")
    pen = (pin[0] + 20 + 260 * seg(write, .4, 1), pin[1] + 30 + 6 * math.sin(T * 14) * (0 < write < 1))
    st.person(ctx, 640, 900, 1.25, T, "petermann", 1, "smirk" if write > .8 else "think", dict(r=((pen[0] - 640) / 1.25 - 8, (pen[1] - 900) / 1.25 + 230)), look=(1, .6), rim="#FFC27A")
    label(ctx, "AUGUST PETERMANN", 640, 220, seg(T, wd("Augustus Petermann", 47), wd("Augustus Petermann", 47) + .5), 32, sub="GERMAN CARTOGRAPHER · 1877")

def slope_section(ctx, T, cam_y, rope_end=2300):
    """Cross-section world: surface 0, slope with rope end, trench floor far below (world y)."""
    top = H / 2 - cam_y
    ctx.set_source(lin(0, top, 0, top + 6000, [(0, "#3FA2CF", 1), (.2, "#145A80", 1), (.6, "#0A2E48", 1), (1, "#041826", 1)])); ctx.paint()
    ctx.rectangle(0, top - 1000, W, 1000); fill(ctx, "#BFE3EE")
    challenger(ctx, 700, top, .25, T)
    rope_line(ctx, [(720, top), (760, top + rope_end)], 1, 3)
    ctx.move_to(0, top + 2200); ctx.curve_to(500, top + 2300, 900, top + 2280, 1100, top + 2600); ctx.curve_to(1250, top + 3600, 1300, top + 4800, 1420, top + 5600)
    ctx.line_to(1700, top + 5600); ctx.curve_to(1800, top + 4000, 1850, top + 3000, W, top + 2500); ctx.line_to(W, top + 9000); ctx.line_to(0, top + 9000); ctx.close_path()
    ctx.set_source(lin(0, top + 2200, 0, top + 5600, [(0, "#7A6E58", 1), (1, "#3A342A", 1)])); ctx.fill_preserve(); stroke(ctx, "#B8AA88", 3, .7)
    for k in range(12):                                   # depth ruler
        yy = top + k * 500; ctx.move_to(60, yy); ctx.line_to(100, yy); stroke(ctx, "#E6F6FF", 3, .7)
        text(ctx, f"{k * 1000:,} m", 110, yy + 8, 22, "#E6F6FF", "mono", a=.8)
    ell(ctx, 760, top + rope_end, 12, 12); fill(ctx, "#FF5A4A")
    return top

@pshot(48, "cut")
def s48(ctx, t, T):
    cy = kf(T, [(ts(48), 2200), (te(48), 4200, "io")])
    top = slope_section(ctx, T, cy)
    label(ctx, "THE ROPE STOPPED HERE", 760, top + 2300 - 40, seg(T, wd("lowest floor", 48) - .5, wd("lowest floor", 48)), 28, "#FF8A7A")

@pshot(49, "cut")
def s49(ctx, t, T):
    cy = kf(T, [(ts(49), 4200), (te(49), 5300, "io")])
    top = slope_section(ctx, T, cy)
    label(ctx, "MUCH, MUCH DEEPER", 1560, 300, seg(T, wd("much, much", 49), wd("much, much", 49) + .5), 44, wt.AMBER)

# ---- sound
film.bed("drone", ts(25), ts(28), .4).bed("underwater", ts(25), ts(28), .6)
film.bed("wind", ts(29), ts(48), .45)
film.bed("room", ts(44), ts(45), .5).bed("room", ts(47), ts(48), .5)
film.bed("underwater", ts(48), te(49), .6)
film.cue(wd("trap", 26), "impact", weight=1.3, gain=.7).cue(wd("break", 26), "sfx", file="impactmetal-heavy-003", gain=.6)
for k, p in enumerate(("strange things", "one disturbing object", "you have to see")): film.cue(wd(p, 27) - .15, "whoosh", gain=.35)
film.cue(ts(28), "glitch", gain=.4).cue(ts(28) + .1, "whoosh", dur=1.4, gain=.4)
film.cue(ts(29) + .1, "scratch", dur=1.0, gain=.4)
film.cue(wd("H M S Challenger", 30), "bell", gain=.4)
film.cue(wd("southwest", 31) + .2, "stamp", gain=.4)
film.cue(ts(32) + .4, "glitch", gain=.4).cue(ts(33) + .4, "glitch", gain=.4)
film.cue(wd("dropped it over the rail", 34) + .9, "splash", gain=.6)
film.cue(wd("stopped", 35) + .5, "sfx", file="impactplate-light-000", gain=.4)
film.cue(wd("didn't stop", 36), "riser", dur=2.0, gain=.35)
for i in (37, 38, 39): film.cue(ts(i), "tick", gain=.6).cue(ts(i) + .05, "whoosh", gain=.25)
film.cue(ts(42) + .1, "scratch", dur=1.4, gain=.5).cue(ts(46) + .2, "scratch", dur=1.2, gain=.5).cue(wd("same number", 46), "stamp", gain=.6)
film.cue(ts(43), "whoosh", dur=1.5, gain=.3)
film.cue(wd("printed that spot", 47), "scratch", dur=2.0, gain=.45)
film.cue(ts(48), "whoosh", dur=1.5, gain=.3).cue(wd("much, much", 49), "boom", weight=1.4, gain=.7)
