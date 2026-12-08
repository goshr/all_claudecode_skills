"""Whale-fall world: carcass, skeleton, scavengers, bone worms, ROV, ships, reef. Drawn by code (pycairo)."""
from wlib import *
from techcm.water import creature, SPEC, bubbles

# ---------------- cast for this film
st.CHARS["pilot"] = dict(head="#E2BE98", top="#2E5E8C", legs="#22283A", hair="short", haircol="#2A1E14", eye="#1A1622")
st.CHARS["sci_a"] = dict(head="#F3DEC2", top="#3FA7A0", legs="#2B2D42", hair="long", haircol="#7A4A22", eye="#1A1622")
st.CHARS["sci_b"] = dict(head="#C98E62", top="#E0A938", legs="#2B2D42", hair="short", haircol="#111111", eye="#1A1622")
st.CHARS["sci_c"] = dict(head="#EFD2B4", top="#8D6A9F", legs="#3A3550", hair="bun", haircol="#3A2418", eye="#1A1622")
st.CHARS["swede"] = dict(head="#F6E2C6", top="#D9483B", legs="#22223B", hair="cap", haircol="#22303F", eye="#1A1622")
st.CHARS["swede2"] = dict(head="#EAD3BC", top="#F2C14E", legs="#2B2D42", hair="short", haircol="#C9A46A", eye="#1A1622")

BONE = ("#EDE3CC", "#BFAF8C", "#7E6E52")
FLESH = ("#8C5A57", "#5E3A3A")

# sleeper shark: thick, grey-brown, tiny dorsal fins, slow
SPEC["sleeper"] = dict(SPEC["shark"]) if "shark" in SPEC else dict(SPEC["seal"])
SPEC["sleeper"].update(col=("#4A4540", "#6E6860"), dorsal=[(-.02, .05, .07), (-.24, .04, .06)], amp=.05, phase=4.0, L=620)

def seafloor(ctx, T, y=780, cam_x=0.0, light=None, snow=True):
    """Deep, dark mud floor. light=(x, y, r) adds a lamp pool."""
    floor(ctx, T, y, "grey", cam_x, 1.0, snow)
    ctx.rectangle(0, 0, W, H); ctx.set_source(lin(0, 0, 0, H, [(0, "#000000", .25), (1, "#000000", .05)])); ctx.fill()
    if light: lit(ctx, *light)

# ---------------- whale skeleton (baleen whale, side view). x,y = centre of spine, s = scale (1 ~ 1500 px long)
def _bone(ctx, pts, wdt, a=1.0, fuzz=0.0, seed=0, T=0.0):
    poly(ctx, pts, False); stroke(ctx, BONE[2], wdt + 4, a); poly(ctx, pts, False); stroke(ctx, BONE[0], wdt, a)
    poly(ctx, pts, False); stroke(ctx, "#FFFFFF", max(1, wdt * .25), .35 * a)
    if fuzz > 0: _fuzz_line(ctx, pts, fuzz, seed, T, a)

def _fuzz_line(ctx, pts, u, seed, T, a=1.0):
    """Red Osedax plumes along a bone."""
    n = int(len(pts) * 3 * u)
    for k in range(n):
        p = at(pts, hash1(k, seed))[0]
        h = 6 + 10 * hash1(k, seed + 1); sw = 3 * math.sin(T * 2 + k)
        ctx.move_to(p[0], p[1]); ctx.line_to(p[0] + sw, p[1] - h); stroke(ctx, "#D23A3A", 2.2, .9 * a)
        ell(ctx, p[0] + sw, p[1] - h, 2.6, 2.6); fill(ctx, "#FF6A5A", .9 * a)

def skeleton(ctx, x, y, s=1.0, T=0.0, a=1.0, osedax=0.0, mats=0.0, reef=0.0, fat=0.0, scatter=0.0, g=205):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if fat > 0: glow(ctx, 0, 0, 700, "#FFD27A", .28 * fat)
    if mats > 0:   # white bacterial mats spreading on the mud around the bones
        for k in range(14):
            mx = -760 + k * 115 + 30 * hash1(k, 5); r = (60 + 70 * hash1(k, 6)) * mats
            ell(ctx, mx, g - 6 + 10 * hash1(k, 7), r, r * .22); fill(ctx, "#F4F6F0", .55 * a * mats)
    # skull (side view): raised braincase / occipital shield at the back, sloping into one long tapering rostrum
    sk = [(300, 40), (286, -20), (318, -92), (400, -118), (470, -98), (540, -76), (700, -66), (860, -50), (925, -38), (870, -24), (700, -8), (540, 6), (470, 28), (390, 52), (330, 56)]
    poly(ctx, spline_pts(sk, 5, True)); fs(ctx, BONE[0], BONE[2], 4, a)
    ctx.move_to(330, -88); ctx.curve_to(380, -60, 420, -20, 410, 30); stroke(ctx, BONE[1], 3, a)        # occipital ridge
    ctx.move_to(540, -56); ctx.curve_to(660, -50, 780, -42, 900, -36); stroke(ctx, BONE[1], 3, a)       # rostrum mid-line
    ell(ctx, 548, -72, 16, 7); fill(ctx, "#3A3226", .7 * a)                                              # blowhole (nasal) opening
    ell(ctx, 470, 2, 20, 13); fill(ctx, "#3A3226", .8 * a)                                               # eye orbit
    # lower jaws (two long bowed bones), slightly displaced
    for k, dy in ((0, 22), (1, 32)):   # lower jaws: hugging the rostrum, tips meeting its tip
        _bone(ctx, spline_pts([(380, dy), (560, dy + 10), (760, dy - 6), (905, -26 + k * 6)], 6), 16 - k * 3, a, osedax * .7, 11 + k, T)
    # spine: vertebrae shrinking to the tail
    vx = []
    for i in range(34):
        u = i / 33; vxp = 300 - i * 34 - 6 * scatter * hash1(i, 9); vyp = 8 * math.sin(u * 2) + 30 * scatter * (hash1(i, 8) - .5)
        r = 30 * (1 - .55 * u); vx.append((vxp, vyp, r))
    for i, (vxp, vyp, r) in enumerate(vx):
        rrect(ctx, vxp - r * .55, vyp - r, r * 1.1, r * 2, r * .35); fs(ctx, BONE[0], BONE[2], 3, a)
        if i < 26:
            ctx.move_to(vxp, vyp - r); ctx.line_to(vxp - 6, vyp - r - r * 1.2); stroke(ctx, BONE[1], max(3, r * .3), a)   # spinous process
        if osedax > 0 and hash1(i, 3) < osedax * 1.2: _fuzz_line(ctx, [(vxp - r * .5, vyp - r), (vxp + r * .5, vyp - r)], 1, i, T, a)
    # ribs: arcs hanging down from the front half of the spine
    for i in range(14):
        vxp, vyp, r = vx[i + 1]
        drop = 220 - i * 9; spread = 40 + i * 2
        pts = spline_pts([(vxp, vyp + r * .5), (vxp + spread * .4, vyp + drop * .45), (vxp + spread * .2, vyp + drop * .85), (vxp - spread * .4, vyp + drop)], 6)
        if scatter > 0: pts = [(px + 40 * scatter * (hash1(i, 21) - .5), py + 10 * scatter) for px, py in pts]
        _bone(ctx, pts, 9, a, osedax * .8, 30 + i, T)
    # flipper bones (pectoral)
    fx, fy = vx[3][0], 120
    for k in range(4): _bone(ctx, [(fx, fy), (fx + 40 + k * 8, fy + 60 + k * 10)], 7, a, osedax * .5, 60 + k, T)
    _bone(ctx, [(fx + 40, fy - 70), (fx, fy)], 12, a, 0, 70, T)
    if reef > 0: _reef(ctx, T, reef, a, g)
    ctx.restore()

def _reef(ctx, T, u, a=1.0, g=205):
    """Clams, mussels and snails gathered on and around the bones."""
    for k in range(int(70 * u)):
        px = -800 + 1650 * hash1(k, 41); py = g - 12 * hash1(k, 42) - (g - 40 if hash1(k, 43) < .25 else 0)
        kind = k % 3
        if kind == 0:   # clam: pale shell with growth lines
            ell(ctx, px, py, 16, 10); fs(ctx, "#E8E0CC", "#8A7E66", 2, a)
            ctx.move_to(px - 12, py); ctx.line_to(px + 12, py); stroke(ctx, "#8A7E66", 1.5, a)
        elif kind == 1:   # mussel: dark blue-black, elongated
            ctx.save(); ctx.translate(px, py); ctx.rotate(hash1(k, 44) * 2 - 1)
            ell(ctx, 0, 0, 18, 7); fs(ctx, "#2A3550", "#10141F", 2, a); ell(ctx, -4, -2, 8, 2); fill(ctx, "#7A8AB0", .5 * a); ctx.restore()
        else:   # snail: spiral shell
            ell(ctx, px, py, 9, 8); fs(ctx, "#C9A46A", "#6A5030", 2, a)
            ctx.new_path(); ctx.arc(px, py, 4, 0, 4.5); stroke(ctx, "#6A5030", 1.5, a)

# ---------------- the whale body lying on the floor; flesh 1 = whole, 0 = bones only
def carcass(ctx, x, y, s=1.0, T=0.0, flesh=1.0, bites=0.0, osedax=0.0):
    (skeleton.raw if hasattr(skeleton, 'raw') else skeleton)(ctx, x, y, s, T, osedax=osedax)
    if flesh <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # gray whale, side view, head right: arched narrow head, dorsal hump + knuckles (no shark fin), flukes edge-on
    top = [(960, 0), (930, -40), (860, -88), (740, -128), (600, -158), (400, -178), (150, -184), (-150, -176), (-300, -168),
           (-450, -140), (-600, -104), (-760, -60), (-880, -24), (-930, -12)]
    bot = [(-930, 16), (-860, 32), (-720, 70), (-450, 150), (-100, 216), (250, 226), (560, 176), (780, 110), (900, 56), (950, 22)]
    pts = spline_pts(top + bot, 6, True)
    ctx.push_group()
    # flukes first (behind the tail stock): far lobe darker and raised, near lobe wider and lower: a horizontal tail seen side-on
    poly(ctx, spline_pts([(-900, -10), (-1000, -34), (-1110, -60), (-1190, -64), (-1160, -38), (-1090, -14), (-980, -2)], 5, True)); fill(ctx, "#3C454E")
    poly(ctx, spline_pts([(-900, 0), (-1000, 6), (-1110, 22), (-1205, 44), (-1222, 30), (-1180, 12), (-1120, -4), (-1040, -10), (-950, -10)], 5, True)); fill(ctx, "#56606A")
    for k in range(5): ell(ctx, -1205 + k * 20, 38 - k * 5, 4, 3); fill(ctx, "#2E353C", .5)       # ragged trailing edge
    poly(ctx, pts); ctx.set_source(lin(0, -190, 0, 230, [(0, "#4E5963", 1), (.45, "#66717B", 1), (.62, "#8E959A", 1), (1, "#A7A4A0", 1)])); ctx.fill()
    # dorsal hump then the row of 'knuckles' along the tail stock
    poly(ctx, spline_pts([(-240, -170), (-300, -196), (-360, -180), (-400, -150)], 4, True)); fill(ctx, "#4E5963")
    for k in range(7):
        kx = -440 - k * 62; ky = -140 + k * 13
        ell(ctx, kx, ky - 4, 16 - k, 10 - k * .8); fill(ctx, "#4A545E")
    # mottled skin + barnacle and whale-lice patches (gray whale signature)
    rr = rng(41)
    for k in range(70):
        mx, my = rr.uniform(-820, 900), rr.uniform(-170, 160)
        ell(ctx, mx, my, rr.uniform(6, 18), rr.uniform(4, 11)); fill(ctx, "#C9CCCC", rr.uniform(.15, .35))
    for cx, cy, n in ((820, -70, 9), (700, -118, 8), (560, -140, 7), (300, -160, 6), (-60, -150, 5), (640, 60, 5)):
        for k in range(n):
            bx, by = cx + rr.uniform(-40, 40), cy + rr.uniform(-18, 18); r = rr.uniform(5, 11)
            ell(ctx, bx, by, r, r * .8); fs(ctx, "#E8E2D4", "#8C8576", 1.5)
            ell(ctx, bx + 8, by + 5, r * .5, r * .4); fill(ctx, "#D9925C", .8)
    # mouth line (arched), eye just behind its corner, 3 short throat creases, blowhole
    ctx.move_to(955, 6); ctx.curve_to(900, 30, 820, 40, 730, 28); stroke(ctx, "#2A3036", 4, .85)
    ell(ctx, 700, 6, 10, 8); fill(ctx, "#121416"); ell(ctx, 703, 3, 3, 3); fill(ctx, "#FFFFFF", .7)
    for k in range(3): ctx.move_to(890 - k * 10, 52 + k * 14); ctx.curve_to(840 - k * 10, 70 + k * 14, 780 - k * 10, 76 + k * 14, 740 - k * 10, 70 + k * 14); stroke(ctx, "#5F666C", 2.5, .6)
    ctx.move_to(610, -158); ctx.curve_to(625, -168, 650, -168, 662, -156); stroke(ctx, "#2E363E", 4, .8)
    # paddle-shaped pectoral flipper
    poly(ctx, spline_pts([(540, 120), (520, 190), (460, 262), (410, 280), (430, 230), (480, 160), (500, 110)], 5, True)); fill(ctx, "#4F5A64")
    # bite wounds / torn flesh grow as the scavengers work
    rr = rng(17)
    ctx.save(); poly(ctx, pts); ctx.clip()               # wounds stay on the body
    for k in range(int(14 * bites)):
        bx, by = rr.uniform(-780, 760), rr.uniform(-120, 170); L_ = rr.uniform(30, 70) * (.7 + .5 * bites); Hh = L_ * rr.uniform(.35, .55)
        rot = rr.uniform(-.5, .5); ca, sa = math.cos(rot), math.sin(rot)
        def ring(f, jit):
            pts = []
            for j in range(16):
                an = j * TAU / 16; rj = 1 + jit * (hash1(k * 31 + j, 7) - .5)
                px, py = L_ * f * rj * math.cos(an), Hh * f * rj * math.sin(an)
                pts.append((bx + px * ca - py * sa, by + px * sa + py * ca))
            return pts
        poly(ctx, ring(1.0, .22)); fill(ctx, "#C9B9AE", .55)          # torn blubber edge
        poly(ctx, ring(.82, .25)); fill(ctx, "#8E4A4C", .9)                 # raw meat
        poly(ctx, ring(.5, .3)); fill(ctx, "#4E1E26", .85)                 # deep cavity
        for j in range(4):                                             # muscle fibres
            f = -.5 + j * .33; ctx.move_to(bx + (f * L_ * .6) * ca - (-Hh * .5) * sa, by + (f * L_ * .6) * sa + (-Hh * .5) * ca)
            ctx.line_to(bx + (f * L_ * .5) * ca - (Hh * .5) * sa, by + (f * L_ * .5) * sa + (Hh * .5) * ca); stroke(ctx, "#A8686A", 1.5, .35)
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(smooth(flesh))
    poly(ctx, pts); stroke(ctx, "#1A1E22", 3, .6 * flesh)
    ctx.restore()

# ---------------- scavengers
def hagfish(ctx, x, y, s=1.0, T=0.0, ang=0.0, a=1.0, seed=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    pts = []
    for k in range(16):
        u = k / 15; px = 80 - u * 200; py = 10 * math.sin(T * 5 + seed - u * 7) * u
        pts.append((px, py))
    hw = lambda k: 16 * (1 - .35 * (k / 15)) if k > 0 else 12
    up = [(px, py - hw(k)) for k, (px, py) in enumerate(pts)]
    dn = [(px, py + hw(k)) for k, (px, py) in enumerate(pts)]
    up[-1] = (up[-1][0] - 10, up[-1][1] - 6); dn[-1] = (dn[-1][0] - 10, dn[-1][1] + 6)   # paddle tail fold
    poly(ctx, spline_pts(up + dn[::-1], 4, True)); ctx.set_source(lin(0, -16, 0, 16, [(0, "#8E6E76", a), (.6, "#B9969A", a), (1, "#E3C9C2", a)])); ctx.fill_preserve(); stroke(ctx, "#4A3036", 2, a)
    for k in range(2, 14):   # row of slime pores along the flank
        px, py = pts[k]; ell(ctx, px, py + 6, 1.8, 1.8); fill(ctx, "#F4E6E0", .8 * a)
    ell(ctx, 62, -4, 4, 3); fill(ctx, "#6A4A50", .7 * a)   # buried eye spot
    for k in range(4): ctx.move_to(80, -6 + k * 4); ctx.line_to(96, -12 + k * 8); stroke(ctx, "#E3C9C2", 2.2, a)   # barbels
    ctx.restore()

def slime(ctx, x, y, T, t0, a=.5, seed=0):
    if T < t0: return
    u = min(1, (T - t0) / 3)
    for k in range(6):
        r = 30 + 60 * u * hash1(k, seed); ell(ctx, x + 50 * (hash1(k, seed + 1) - .5) * u, y - 30 * u * hash1(k, seed + 2), r, r * .7)
        fill(ctx, "#DDEFE6", a * .25 * (1 - .5 * u))

def octopus(ctx, x, y, s=1.0, T=0.0, a=1.0, seed=0, col=("#E9C2B4", "#B07A6E")):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k in range(8):
        ang = math.pi * (.15 + .7 * k / 7)
        pts = []
        for j in range(12):
            u = j / 11; rr = 30 + 140 * u
            aa = ang + .5 * math.sin(T * 1.6 + k + u * 3 + seed) * u
            pts.append((rr * math.cos(aa) * 1.2, rr * math.sin(aa) * .55 + 10))
        poly(ctx, pts, False); stroke(ctx, col[1], 13 - 10 * 0, a); poly(ctx, pts, False); stroke(ctx, col[0], 8, a)
    ctx.move_to(-48, 10); ctx.curve_to(-60, -80, -10, -120, 20, -110); ctx.curve_to(60, -95, 60, -30, 46, 10); ctx.close_path()
    ctx.set_source(lin(0, -120, 0, 10, [(0, col[0], a), (1, col[1], a)])); ctx.fill_preserve(); stroke(ctx, "#6E4038", 2, a)
    ell(ctx, -20, -8, 10, 8); fill(ctx, "#F4E8D8", a); ell(ctx, -20, -8, 5, 6); fill(ctx, "#111", a)
    ell(ctx, 22, -8, 10, 8); fill(ctx, "#F4E8D8", a); ell(ctx, 22, -8, 5, 6); fill(ctx, "#111", a)
    ctx.restore()

def eelpout(ctx, x, y, s=1.0, T=0.0, flip=False, a=1.0, seed=0):
    """Eelpout: long eel-like body, rounded head with thick lips, one fin running from back to tail tip."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    sw = lambda px: 9 * math.sin(T * 4 + seed - (100 - px) / 50) * max(0, (100 - px) / 400)
    top = [(104, 2), (98, -16), (80, -26), (40, -28), (-60, -24), (-160, -16), (-260, -7), (-300, 0)]
    bot = [(-300, 2), (-260, 8), (-160, 16), (-60, 22), (40, 26), (80, 22), (98, 14)]
    pts = [(px, py + sw(px)) for px, py in top + bot]
    fin = [(px, py - 9 * (1 - k / 7)) for k, (px, py) in enumerate(pts[3:8])]
    poly(ctx, spline_pts(pts[3:8] + fin[::-1], 4, True)); fill(ctx, "#A8928A", .8 * a)
    poly(ctx, spline_pts(pts, 5, True)); ctx.set_source(lin(0, -28, 0, 26, [(0, "#B8A396", a), (1, "#F2E6DC", a)])); ctx.fill_preserve(); stroke(ctx, "#6A5850", 1.6, a)
    ctx.move_to(40, 4); ctx.curve_to(20, 20, 6, 30, -4, 30); ctx.curve_to(4, 16, 20, 8, 40, 4); fill(ctx, "#C9B6A8", a)   # pectoral
    ell(ctx, 78, -8, 5.5, 5.5); fill(ctx, "#1A1A1A", a); ell(ctx, 79.5, -9.5, 1.6, 1.6); fill(ctx, "#FFFFFF", a)
    ctx.move_to(103, 8); ctx.line_to(80, 12); stroke(ctx, "#6A5850", 2.4, a)
    ctx.restore()

def grenadier(ctx, x, y, s=1.0, T=0.0, flip=False, a=1.0, seed=0):
    """Grenadier (rattail): big head and eye, overhanging snout, chin barbel, body tapering to a long thin tail."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    sw = lambda px: 7 * math.sin(T * 3 + seed - (120 - px) / 70) * max(0, (120 - px) / 420) ** 1.3
    top = [(130, -6), (118, -34), (80, -54), (30, -58), (-40, -44), (-120, -24), (-200, -10), (-300, -3)]
    bot = [(-300, 3), (-200, 8), (-120, 18), (-40, 34), (30, 44), (80, 40), (112, 22), (124, 8)]
    pts = [(px, py + sw(px)) for px, py in top + bot]
    poly(ctx, spline_pts(pts, 5, True)); ctx.set_source(lin(0, -58, 0, 44, [(0, "#6E7A84", a), (.55, "#A9B3BA", a), (1, "#D6DCE0", a)])); ctx.fill_preserve(); stroke(ctx, "#2E363C", 2, a)
    poly(ctx, [(10, -56), (-6, -104), (-22, -100), (-34, -48)]); fs(ctx, "#5E6A72", "#2E363C", 2, a)            # tall first dorsal
    poly(ctx, [(px, py - 2) for px, py in pts[4:8]], False); stroke(ctx, "#5E6A72", 4, .8 * a)                  # low second dorsal
    poly(ctx, [(px, py + 2) for px, py in pts[8:12]], False); stroke(ctx, "#8A949C", 4, .8 * a)                 # long anal fin
    ctx.move_to(40, 6); ctx.curve_to(10, 30, -20, 40, -40, 36); ctx.curve_to(-10, 20, 10, 10, 40, 6); fill(ctx, "#7E8A94", a)   # pectoral
    ctx.move_to(56, -40); ctx.curve_to(70, -10, 70, 20, 56, 40); stroke(ctx, "#4A545C", 2, .7 * a)              # gill cover
    ell(ctx, 92, -22, 19, 18); fill(ctx, "#B8C4CC", a); ell(ctx, 93, -22, 15, 14); fill(ctx, "#0C1014", a); ell(ctx, 98, -27, 4, 3); fill(ctx, "#DDEEFF", .8 * a)
    ctx.move_to(118, 18); ctx.line_to(92, 26); stroke(ctx, "#2E363C", 2.5, a)                                     # mouth under the snout
    ctx.move_to(100, 30); ctx.line_to(98, 46); stroke(ctx, "#C9D0D4", 2, a)                                       # chin barbel
    ctx.restore()

def crab(ctx, x, y, s=1.0, T=0.0, a=1.0, seed=0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for sd in (-1, 1):
        for k in range(4):
            lx = sd * (14 + k * 8); ph = math.sin(T * 6 + k + seed) * 4
            ctx.move_to(lx, 0); ctx.line_to(lx + sd * 22, -10 + ph); ctx.line_to(lx + sd * 30, 14); stroke(ctx, "#B8483A", 4, a)
        ctx.move_to(sd * 20, -12); ctx.line_to(sd * 40, -34); stroke(ctx, "#B8483A", 6, a); ell(ctx, sd * 44, -38, 9, 7); fill(ctx, "#D25A48", a)
    ell(ctx, 0, -6, 28, 18); fs(ctx, "#D25A48", "#6A2218", 2, a)
    ctx.restore()

def sleeper_shark(ctx, x, y, s=1.0, T=0.0, flip=False, jaw=0.0, a=1.0):
    """Pacific sleeper shark: thick cylinder body, short rounded snout, two small dorsal fins set far back,
    no anal fin, low asymmetric tail, small eye, dark grey-brown."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    sw = lambda u: 14 * math.sin(T * 1.6 - u * 3.2) * u ** 1.6
    top = [(300, 10), (290, -30), (250, -58), (150, -72), (0, -74), (-150, -60), (-260, -36), (-330, -18)]
    bot = [(-330, 10), (-260, 26), (-150, 50), (0, 66), (150, 64), (250, 48), (292, 30)]
    pts = [(px, py + sw((300 - px) / 630)) for px, py in top + bot]
    # tail: low, upper lobe only slightly longer
    tx, ty = -330, sw(1)
    poly(ctx, spline_pts([(tx + 10, ty - 16), (tx - 70, ty - 64), (tx - 96, ty - 58), (tx - 60, ty + 4), (tx - 80, ty + 44), (tx - 52, ty + 40), (tx + 10, ty + 14)], 5, True))
    fs(ctx, "#3E3A35", "#141210", 2.5, a)
    for fx, fh in ((-70, 34), (-190, 28)):           # small dorsals, far back
        by = -70 + 12 * (fx < -100) + sw((300 - fx) / 630)
        poly(ctx, [(fx + 30, by + 6), (fx - 4, by - fh), (fx - 24, by - fh + 6), (fx - 30, by + 6)]); fs(ctx, "#3E3A35", "#141210", 2, a)
    poly(ctx, spline_pts(pts, 5, True))
    ctx.set_source(lin(0, -74, 0, 66, [(0, "#3A3631", a), (.6, "#57504A", a), (1, "#7A7068", a)])); ctx.fill_preserve(); stroke(ctx, "#141210", 2.5, a)
    for k in range(5):                                  # gill slits
        gx = 190 - k * 14; ctx.move_to(gx, -20); ctx.line_to(gx - 4, 20); stroke(ctx, "#1E1B18", 2, a)
    ctx.move_to(150, 40); ctx.curve_to(120, 90, 90, 110, 60, 112); ctx.curve_to(80, 80, 100, 56, 110, 44); ctx.close_path(); fs(ctx, "#3E3A35", "#141210", 2, a)
    ell(ctx, 250, -18, 6, 5); fill(ctx, "#0A0A0A", a); ell(ctx, 248, -20, 2, 2); fill(ctx, "#9ACCD8", a)
    mo = 6 + 26 * jaw
    ctx.move_to(290, 30); ctx.curve_to(270, 34 + mo * .6, 240, 36 + mo, 214, 40); stroke(ctx, "#141210", 3, a)
    if jaw > .1:
        for k in range(6): ctx.move_to(285 - k * 11, 28); ctx.line_to(281 - k * 11, 28 + mo * .5); stroke(ctx, "#EDE6D6", 2, a)
    ctx.restore()

# ---------------- bone-eating worm (Osedax) close-up in a bone cross-section
def bone_block(ctx, x, y, w_, h_, T, seed=3):
    rrect(ctx, x, y, w_, h_, 26); ctx.set_source(lin(0, y, 0, y + h_, [(0, "#F2EAD6", 1), (1, "#CDBE9C", 1)])); ctx.fill_preserve(); stroke(ctx, "#7E6E52", 4)
    ctx.save(); rrect(ctx, x, y, w_, h_, 26); ctx.clip()
    for k in range(160):   # spongy bone pores
        px = x + w_ * hash1(k, seed); py = y + 30 + (h_ - 30) * hash1(k, seed + 1); r = 4 + 12 * hash1(k, seed + 2)
        ell(ctx, px, py, r, r * .7); fill(ctx, "#B9A57E", .5)
    ctx.restore()

def osedax(ctx, x, y, s=1.0, T=0.0, grow=1.0, roots=1.0, a=1.0, seed=0, acid=0.0, bacteria=0.0, males=0.0):
    """One female worm: red feathery plumes above the bone surface (y), green root tree inside."""
    if y > 0: s = min(s, max(.2, (y - 150) / 205))      # keep the whole plume inside the frame
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # roots (green, branching into the bone)
    if roots > 0:
        rr = rng(seed + 5)
        for b in range(7):
            ang = math.pi / 2 + rr.uniform(-.9, .9); L = rr.uniform(70, 150) * roots
            ex, ey = L * math.cos(ang), L * math.sin(ang)
            ctx.move_to(0, 0); ctx.curve_to(ex * .3, ey * .5, ex * .7, ey * .7, ex, ey); stroke(ctx, "#3E8E4A", 9, a);
            ctx.move_to(0, 0); ctx.curve_to(ex * .3, ey * .5, ex * .7, ey * .7, ex, ey); stroke(ctx, "#7FC27A", 4, a)
            ell(ctx, ex, ey, 12 * roots, 10 * roots); fill(ctx, "#5FA85E", a)
            if bacteria > 0:
                for k in range(8): ell(ctx, ex + 10 * math.cos(k + T), ey + 8 * math.sin(k * 1.7 + T), 2.6, 1.6); fill(ctx, "#FFE27A", bacteria * a)
            if acid > 0:
                for k in range(6):
                    ph = (T * .6 + k / 6) % 1; ell(ctx, ex + 30 * math.cos(k * 1.1) * ph, ey + 30 * math.sin(k * 1.1) * ph, 3, 3); fill(ctx, "#C8F26A", acid * (1 - ph) * a)
    # trunk + plumes
    hgt = 120 * grow
    rrect(ctx, -9, -hgt, 18, hgt, 8); fs(ctx, "#E8C8A0", "#8A6040", 2, a)
    if males > 0:   # tiny males inside the transparent tube
        for k in range(int(12 * males)):
            ell(ctx, -4 + 8 * hash1(k, 3), -hgt * hash1(k, 4), 2.2, 1.4); fill(ctx, "#5A2A80", a)
    for k in range(4):
        aa = -math.pi / 2 + (k - 1.5) * .35 + .12 * math.sin(T * 1.8 + k + seed)
        L = 80 * grow
        tx, ty = L * math.cos(aa), -hgt + L * math.sin(aa)
        ctx.move_to(0, -hgt); ctx.line_to(tx, ty); stroke(ctx, "#C42E2E", 7, a)
        for j in range(8):
            u = (j + 1) / 9; px, py = tx * u, -hgt + (ty + hgt) * u
            for sd in (-1, 1):
                ctx.move_to(px, py); ctx.line_to(px + sd * 16 * math.cos(aa + 1.4), py + sd * 16 * math.sin(aa + 1.4)); stroke(ctx, "#FF5A4A", 2.5, .9 * a)
    ctx.restore()

def magnifier(ctx, x, y, r, u, draw_inside):
    if u <= 0: return
    a = smooth(u)
    ctx.save(); ell(ctx, x, y, r * a, r * a); ctx.clip()
    ctx.set_source(rad(x, y, 0, r, [(0, "#20384A", 1), (1, "#0A1A26", 1)])); ctx.paint(); draw_inside(ctx); ctx.restore()
    ell(ctx, x, y, r * a, r * a); stroke(ctx, "#E6F6FF", 10, a)
    ctx.move_to(x + r * .7 * a, y + r * .7 * a); ctx.line_to(x + r * 1.1 * a, y + r * 1.1 * a); stroke(ctx, "#E6F6FF", 22, a)

# ---------------- machines and ships
def rov(ctx, x, y, s=1.0, T=0.0, lights=1.0, flip=False, tether=True, beam_ang=None):
    """Work-class robot sub: yellow float block on an open frame, thrusters, camera and lamps."""
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * .9)); ctx.scale(-s if flip else s, s)
    if tether: ctx.move_to(-40, -110); ctx.curve_to(-60, -400, 40, -700, 0, -1400); stroke(ctx, "#E8D9A0", 5, .9)
    rrect(ctx, -160, -110, 320, 70, 12); ctx.set_source(lin(0, -110, 0, -40, [(0, "#FFD54A", 1), (1, "#D8A21E", 1)])); ctx.fill_preserve(); stroke(ctx, "#3A2A10", 3)
    text(ctx, "ROV", -120, -60, 30, "#3A2A10", "cond", bold=True)
    ctx.rectangle(-150, -40, 300, 110); stroke(ctx, "#9AA4AC", 8)
    for k in range(3): ctx.move_to(-150 + k * 150, -40); ctx.line_to(-150 + k * 150, 70); stroke(ctx, "#9AA4AC", 6)
    rrect(ctx, -60, -20, 120, 60, 10); fs(ctx, "#3A4650", "#1A2228", 3)
    for tx in (-175, 175):
        ell(ctx, tx, 10, 22, 34); fs(ctx, "#2A3238", "#111", 3)
        ctx.move_to(tx, -20); ctx.line_to(tx + 8 * math.sin(T * 20), 40); stroke(ctx, "#6E7A82", 2)
    ctx.move_to(130, 50); ctx.line_to(210, 90); ctx.line_to(250, 70); stroke(ctx, "#B0BAC2", 9)        # manipulator arm
    ctx.move_to(250, 70); ctx.line_to(268, 60); ctx.move_to(250, 70); ctx.line_to(268, 84); stroke(ctx, "#B0BAC2", 5)
    ell(ctx, 165, -10, 20, 20); fs(ctx, "#1A2228", "#9AA4AC", 4); ell(ctx, 165, -10, 9, 9); fill(ctx, "#4ACBFF")   # camera
    for lx in (120, 150):
        ell(ctx, lx, 60, 10, 10); fill(ctx, "#FFF6DA", lights); glow(ctx, lx, 60, 50, "#FFF2CF", .8 * lights)
    ctx.restore()

def research_ship(ctx, x, sea_y, s=1.0, T=0.0, flip=False, name="NAUTILUS"):
    ctx.save(); ctx.translate(x, sea_y + 4 * math.sin(T * 1.1)); ctx.rotate(.01 * math.sin(T * .9)); ctx.scale(-s if flip else s, s)
    ctx.move_to(-330, -50); ctx.line_to(300, -50); ctx.line_to(360, -80); ctx.line_to(330, 20); ctx.curve_to(150, 40, -200, 40, -320, 20); ctx.close_path()
    ctx.set_source(lin(0, -80, 0, 30, [(0, "#F4F6F8", 1), (1, "#C8CED4", 1)])); ctx.fill_preserve(); stroke(ctx, "#2A3238", 3)
    ctx.rectangle(-330, -6, 690, 12); fill(ctx, "#1E4E8C")
    rrect(ctx, 20, -150, 220, 100, 6); fs(ctx, "#F4F6F8", "#2A3238", 3)
    for k in range(6): ctx.rectangle(36 + k * 34, -130, 22, 18); fill(ctx, "#2A4A6A")
    rrect(ctx, 80, -210, 110, 60, 6); fs(ctx, "#F4F6F8", "#2A3238", 3); ctx.move_to(135, -210); ctx.line_to(135, -280); stroke(ctx, "#2A3238", 4)
    ctx.move_to(-300, -50); ctx.line_to(-280, -220); ctx.line_to(-200, -220); ctx.line_to(-180, -50); stroke(ctx, "#E8742A", 10)   # A-frame crane
    text(ctx, name, -60, -18, 26, "#1E4E8C", "cond", bold=True, align="center", track=.15)
    ctx.restore()

def small_boat(ctx, x, sea_y, s=1.0, T=0.0, flip=False, crew=("swede", "swede2")):
    ctx.save(); ctx.translate(x, sea_y + 5 * math.sin(T * 1.5)); ctx.scale(-s if flip else s, s)
    for i, c in enumerate(crew): st.person(ctx, -80 + i * 110, -20, .42, T, c, 1, "neutral", None, look=(1, .2), sit=True, shadow=False)
    ctx.move_to(-200, -40); ctx.line_to(210, -40); ctx.line_to(170, 30); ctx.line_to(-170, 30); ctx.close_path()
    ctx.set_source(lin(0, -40, 0, 30, [(0, "#E8E4DA", 1), (1, "#8A8478", 1)])); ctx.fill_preserve(); stroke(ctx, "#2A2620", 3)
    ctx.rectangle(-200, -40, 410, 10); fill(ctx, "#D9483B")
    rrect(ctx, 60, -110, 90, 70, 6); fs(ctx, "#F4F2EA", "#2A2620", 3); ctx.rectangle(75, -98, 60, 26); fill(ctx, "#3A5A7A")
    ctx.restore()

def plesiosaur(ctx, x, y, s=1.0, T=0.0, flip=False, a=1.0, dead=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    if dead: ctx.rotate(.22)
    sw = 0 if dead else 1
    for k, (fx, fy) in enumerate(((120, 40), (-120, 40))):
        ang = .5 + .5 * math.sin(T * 2 + k * 1.4) * sw
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(ang)
        poly(ctx, spline_pts([(0, -10), (90, 20), (170, 50), (90, 34), (0, 12)], 5, True)); fs(ctx, "#4E5A48", "#1E2418", 2, a); ctx.restore()
    poly(ctx, spline_pts([(200, -20), (100, -70), (-120, -60), (-260, -10), (-120, 60), (100, 60)], 6, True))
    ctx.set_source(lin(0, -70, 0, 60, [(0, "#5E6A56", a), (1, "#C9C4A0", a)])); ctx.fill_preserve(); stroke(ctx, "#1E2418", 2.5, a)
    nk = [(180, -30), (300, -90 + 10 * math.sin(T) * sw), (420, -140), (520, -150)]
    poly(ctx, spline_pts(nk, 6), False); stroke(ctx, "#1E2418", 34, a); poly(ctx, spline_pts(nk, 6), False); stroke(ctx, "#5E6A56", 28, a)
    ell(ctx, 545, -152, 34, 18); fs(ctx, "#5E6A56", "#1E2418", 2.5, a); ell(ctx, 552, -158, 4, 4); fill(ctx, "#111", a)
    ctx.restore()

def card3(ctx, T, t0, n, title, sub=None, c="#FFC24A"):
    """Shift card: big number + title, used for the three-shifts countdown."""
    u = seg(T, t0, t0 + .6)
    if u <= 0: return
    a = smooth(u); y = 470 + 40 * (1 - back_out(u))
    text(ctx, f"SHIFT {n}", 960, y - 110, 60, c, "cond", bold=True, align="center", track=.3, a=a)
    text(ctx, title, 960, y + 20, 130, "#FFFFFF", "display", align="center", a=a)
    if sub: text(ctx, sub, 960, y + 100, 36, "#BFE3EE", "cond", bold=True, align="center", track=.12, a=smooth(seg(T, t0 + .4, t0 + 1)))

# ---------------- realism pass: skin texture, key light from above, belly shadow, rim light (applied to every creature)
import numpy as _np
from realism.tex import fbm2 as _fbm2, to_surface as _to_surface
_NOISE = {}
def _noise(seed):
    if seed not in _NOISE:
        n = _fbm2(512, 288, seed, 5, base=48); m = _fbm2(512, 288, seed + 7, 3, base=10)
        rng_ = _np.random.default_rng(seed); sp = (rng_.random((288, 512)) > .985) * .35
        v = _np.clip(.5 + (n - n.mean()) * 1.1 + (m - m.mean()) * .35 + sp, 0, 1).astype(_np.float32)
        rgba = _np.stack([v, v, v, _np.ones_like(v)], -1)
        _NOISE[seed] = _to_surface(rgba)
    return _NOISE[seed]

def realify(ctx, draw, tex=.45, shade=.55, rim=.5, seed=3, rim_c=(.85, .95, 1.0)):
    rs = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
    c2 = cairo.Context(rs); c2.set_matrix(ctx.get_matrix())
    out = draw(c2)
    x0, y0, wd_, ht = rs.ink_extents()
    if wd_ <= 0 or ht <= 0: return out
    ctx.save(); ctx.identity_matrix()
    ctx.set_source_surface(rs, 0, 0); ctx.paint()
    k = max(1.0, ctx.get_matrix()[0] if False else 1.0)
    # skin texture (overlay), stretched over the creature's box
    ns = _noise(seed); sc = max(1.0, min(wd_ / 512, ht / 288) * .5)
    ctx.push_group(); pat = cairo.SurfacePattern(ns); m = cairo.Matrix(); m.scale(1 / sc, 1 / sc); m.translate(-x0, -y0)
    pat.set_matrix(m); pat.set_extend(cairo.EXTEND_REFLECT); ctx.set_source(pat); ctx.mask_surface(rs, 0, 0)
    ctx.pop_group_to_source(); ctx.set_operator(cairo.OPERATOR_OVERLAY); ctx.paint_with_alpha(tex); ctx.set_operator(cairo.OPERATOR_OVER)
    # key light from above, falling to a darker belly
    ctx.push_group(); g = cairo.LinearGradient(0, y0, 0, y0 + ht)
    g.add_color_stop_rgba(0, 1, 1, 1, .35); g.add_color_stop_rgba(.4, 1, 1, 1, 0); g.add_color_stop_rgba(.75, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .55)
    ctx.set_source(g); ctx.mask_surface(rs, 0, 0); ctx.pop_group_to_source(); ctx.paint_with_alpha(shade)
    # thin rim light on the upper edges
    off = max(3, ht * .012)
    ctx.push_group(); ctx.set_source_rgba(*rim_c, 1); ctx.mask_surface(rs, 0, 0)
    ctx.set_operator(cairo.OPERATOR_DEST_OUT); ctx.mask_surface(rs, 0, off); ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(rim)
    ctx.restore()
    return out

def _real(fn, **kw):
    def wrapped(ctx, *a, **k):
        if k.get("a", 1.0) <= 0: return None
        return realify(ctx, lambda c: fn(c, *a, **k), **kw)
    wrapped.__name__ = fn.__name__; wrapped.raw = fn
    return wrapped

_skeleton_raw = skeleton
carcass = _real(carcass, tex=.3, shade=.6, rim=.45, seed=5)
skeleton = _real(skeleton, tex=.35, shade=.45, rim=.35, seed=8)
hagfish = _real(hagfish, tex=.25, seed=11); octopus = _real(octopus, tex=.25, seed=12); eelpout = _real(eelpout, tex=.25, seed=13)
grenadier = _real(grenadier, tex=.28, seed=14); crab = _real(crab, tex=.25, seed=15); sleeper_shark = _real(sleeper_shark, tex=.35, shade=.6, seed=16)
plesiosaur = _real(plesiosaur, tex=.3, seed=17); rov = _real(rov, tex=.25, shade=.4, rim=.3, seed=18)
wt.creature = _real(wt.creature, tex=.28, shade=.55, seed=19)
