"""Leopard seal, Antarctic scenery, station, boat and held props for the leopard-seal Short (all drawn in code)."""
from props import *

# ---------------------------------------------------------------- the leopard seal
# Real-proportion side view (nose to +x): long serpentine body, broad flat reptilian head with a clear neck,
# very long fore-flippers set far forward, dark grey back, silver throat and belly with dark leopard spots.
SEAL_TOP = [(-400, -4), (-330, -26), (-220, -56), (-90, -74), (40, -76), (140, -60), (196, -44), (228, -52),
            (282, -60), (340, -50), (392, -30), (420, -12)]
SEAL_BOT = [(422, 4), (400, 18), (352, 28), (290, 34), (232, 36), (184, 44), (120, 64), (10, 78), (-120, 72),
            (-250, 50), (-350, 22), (-400, 6)]

def leopard_seal(ctx, x, y, s=1.0, rot=0.0, jaw=0.0, phase=0.0, wave=1.0, flip=False, sil=None, glint=1.0, seed=101, rest=False):
    """Side view, nose to +x (tip at local x=422). jaw 0 closed .. 1 wide open. sil=(r,g,b,a) draws a dark silhouette."""
    def wv(p):
        px, py = p
        k = max(0.0, (330 - px) / 760) ** 1.6
        return (px, py + 24 * wave * math.sin(px * .010 + phase) * k)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.scale(-s if flip else s, s)
    tail = wv((-400, 0)); wag = 20 * math.sin(phase) * wave
    hinge = (300, 6); ja = jaw * .55          # gape runs back to just behind the eye; slender lower jaw drops
    def jw(p):
        dx, dy = p[0] - hinge[0], p[1] - hinge[1]
        return (hinge[0] + dx * math.cos(ja) - dy * math.sin(ja), hinge[1] + dx * math.sin(ja) + dy * math.cos(ja))
    flips = []
    for sgn in (-1, 1):        # hind flippers: two broad webbed fans
        flips.append(catmull([(tail[0] + 14, tail[1] + sgn * 4), (tail[0] - 50, tail[1] + sgn * 20 + wag), (tail[0] - 120, tail[1] + sgn * 58 + wag),
                              (tail[0] - 132, tail[1] + sgn * 30 + wag), (tail[0] - 118, tail[1] + sgn * 6 + wag), (tail[0] - 40, tail[1])], closed=True, n=3))
    fa = .45 * math.sin(phase) * wave           # long fore-flipper, far forward, swept back
    fore = catmull([wv((190, 44)), wv((150, 56)), (90 - 40 * fa, 140 + 30 * fa), (10 - 60 * fa, 182 + 20 * fa),
                    (-8 - 60 * fa, 170 + 20 * fa), (60 - 30 * fa, 112 + 24 * fa), wv((130, 40))], closed=True, n=3)
    if rest:      # hauled out: fore-flipper folded flat against the flank
        fore = catmull([wv((190, 40)), wv((150, 54)), (60, 74), (-50, 80), (-62, 70), (40, 56), wv((130, 36))], closed=True, n=3)
    body = catmull([wv(p) for p in SEAL_TOP + SEAL_BOT], closed=True, n=5)
    low = catmull([jw((422, 8)), jw((404, 24)), jw((350, 34)), (292, 36), (282, 24), hinge, jw((360, 10)), jw((410, 6))], closed=True, n=4)
    mouth = [(418, 4), (380, 10), (330, 10), hinge, jw((330, 12)), jw((380, 12)), jw((418, 8))]
    if sil:
        ctx.set_source_rgba(*sil)
        for f in flips: path(ctx, f); ctx.fill()
        path(ctx, body); ctx.fill(); path(ctx, fore); ctx.fill()
        if jaw > .02: path(ctx, catmull(mouth, closed=True, n=3)); ctx.fill(); path(ctx, low); ctx.fill()
        if glint > 0:
            e = wv((330, -30)); ctx.arc(e[0], e[1], 6, 0, 6.29); ctx.set_source_rgba(.9, .95, 1, .85 * glint); ctx.fill()
        ctx.restore(); return
    for i, f in enumerate(flips):
        paint(ctx, f, hexc('#3E464F'), seed=seed + i, tex=.1); outline(ctx, f, 5, seed + i)
        for k in range(3): ink(ctx, [f[2], f[len(f) // 2 + k - 1]], 2, seed=seed + k, a=.35, taper=.3)
    # countershaded body: dark slate back -> silver belly
    paint(ctx, body, hexc('#4C5560'), seed=seed, tex=.14, shade=(-40, -70, 420, .30), light=(180, -60, 260, .22))
    ctx.save(); path(ctx, body); ctx.clip()
    for k, (yy, col, a) in enumerate(((10, '#8E99A4', .9), (26, '#B9C2CA', .95), (40, '#D3D9DE', .95))):
        band = catmull([wv((-440, yy)), wv((-150, yy + 12)), wv((120, yy + 8)), (280, yy - 2), (460, yy - 6), (460, 140), (-440, 140)], closed=True, n=4)
        paint(ctx, band, hexc(col, a), seed=seed + 10 + k, tex=.06)
    r = random.Random(seed)
    for i in range(70):        # leopard spots: dense and dark on the pale throat/belly, faint on the back
        px = r.uniform(-360, 300); py = r.uniform(-60, 70)
        q = wv((px, py)); pale = py > 8
        path(ctx, blob(q[0], q[1], r.uniform(4, 11), r.uniform(3, 8), seed=i, wob=.3, tilt=r.uniform(0, 3)))
        ctx.set_source_rgba(.17, .19, .23, .75 if pale else .28); ctx.fill()
    # head modelling: flat crown highlight, jaw-line shadow
    path(ctx, blob(318, -40, 70, 14, seed=seed + 3, wob=.1)); ctx.set_source_rgba(1, 1, 1, .10); ctx.fill()
    ctx.restore()
    outline(ctx, body, 7, seed)
    if jaw > .02:     # pink gums and palate, darker throat, tongue on the jaw floor
        mp = catmull(mouth, closed=True, n=4)
        path(ctx, mp); ctx.set_source_rgb(*hexc('#C9737C')[:3]); ctx.fill()
        ctx.save(); path(ctx, mp); ctx.clip()
        g = cairo.RadialGradient(hinge[0], hinge[1], 4, hinge[0], hinge[1], 90)
        g.add_color_stop_rgba(0, .28, .06, .09, 1); g.add_color_stop_rgba(1, .28, .06, .09, 0); ctx.set_source(g); ctx.paint()
        tg = catmull([jw((318, 18)), jw((372, 14)), jw((392, 10)), jw((360, 4)), jw((310, 8))], closed=True, n=3)
        path(ctx, tg); ctx.set_source_rgb(*hexc('#B05A66')[:3]); ctx.fill(); ctx.restore()
    def tooth(px, py, ln, d, tri=False, wd=7):
        if tri:          # leopard-seal cheek tooth: three cusps
            pts = [(px - wd * 1.4, py), (px - wd, py + d * ln * .55), (px - wd * .5, py + d * ln * .25), (px, py + d * ln),
                   (px + wd * .5, py + d * ln * .25), (px + wd, py + d * ln * .55), (px + wd * 1.4, py)]
        else:
            pts = [(px - wd, py), (px - wd * .2, py + d * ln), (px + wd * .5, py)]
        path(ctx, catmull(pts, closed=True, n=2)); ctx.set_source_rgb(.96, .94, .88); ctx.fill_preserve()
        ctx.set_source_rgba(.25, .2, .2, .6); ctx.set_line_width(1.6); ctx.stroke()
    if jaw > .02:
        tooth(404, 6, 26, 1, wd=6); tooth(386, 8, 16, 1, wd=5)                                    # upper canine + incisor
        for k, px in enumerate((356, 334, 312)): tooth(px, 10, 13, 1, tri=True, wd=6)            # upper cheek teeth
        paint(ctx, low, hexc('#B3BCC5'), seed=seed + 2, tex=.08, shade=(340, 40, 120, .2))
        ctx.save(); path(ctx, low); ctx.clip()
        ink(ctx, [jw((420, 10)), jw((360, 14)), hinge], 9, seed=seed + 4, col=hexc('#6E7884')[:3], taper=.2)
        for i in range(6):
            q = jw((330 + i * 14, 26 + (i % 2) * 4)); path(ctx, blob(q[0], q[1], 4, 3, seed=i)); ctx.set_source_rgba(.17, .19, .23, .7); ctx.fill()
        ctx.restore(); outline(ctx, low, 5, seed + 2)
        p = jw((400, 10)); tooth(p[0], p[1], 22, -1, wd=6)                                        # lower canine
        for px in (366, 342, 318):
            p = jw((px, 12)); tooth(p[0], p[1], 12, -1, tri=True, wd=6)
        ink(ctx, [(418, 4), (380, 10), (330, 10), (hinge[0], hinge[1])], 4, seed=seed + 3, taper=.3)   # upper lip line
    else:      # the long upturned mouth line that makes leopard seals look like they're grinning
        ink(ctx, [(416, 6), (380, 14), (330, 18), (282, 14), (256, 2)], 5, seed=seed + 3, taper=.3)
    ink(ctx, [wv((190, -40)), wv((210, 0)), wv((204, 30))], 3, seed=seed + 9, a=.35, taper=.4)   # neck fold
    paint(ctx, fore, hexc('#434B55'), seed=seed + 4, tex=.1, light=(40, 100, 80, .15)); outline(ctx, fore, 5, seed + 4)
    if not rest:
        for k in range(4): ink(ctx, [(30 - 30 * k, 120 + 20 * k), (-20 - 30 * k + 10, 150 + 18 * k)], 2, seed=seed + 20 + k, a=.3)
    e = wv((332, -30))           # small dark eye, heavy brow ridge
    path(ctx, blob(e[0], e[1], 11, 9, seed=seed + 5)); ctx.set_source_rgb(.04, .04, .05); ctx.fill()
    ctx.arc(e[0] + 3, e[1] - 3, 3.2, 0, 6.29); ctx.set_source_rgba(1, 1, 1, .9 * glint); ctx.fill()
    ink(ctx, [(e[0] - 22, e[1] - 14), (e[0] + 16, e[1] - 20)], 4, seed=seed + 6, taper=.4, a=.8)
    n = (404, -22); path(ctx, blob(n[0], n[1], 7, 3, seed=seed + 7, tilt=.4)); ctx.set_source_rgb(*INK); ctx.fill()   # nostril on top
    for k in range(4): ink(ctx, [(386, -2 + k * 5), (440, -12 + k * 9)], 1.6, seed=seed + 8 + k, col=(.9, .92, .95), a=.7, taper=.5)
    ctx.restore()

# ---------------------------------------------------------------- Antarctica
def polar_sky(ctx, x, y, w, h, top=(.62, .80, .93, 1), bot=(.93, .96, .98, 1), seed=5):
    vgrad(ctx, x, y, w, h, [(0, top), (1, bot)])
    texture_layer(ctx, x, y, w, h, seed, .12, 90)

def mountains(ctx, W, base, seed=7, height=420, col='#F4F7FA', shade='#A9C3D8', n=6):
    r = random.Random(seed)
    xs = sorted([r.uniform(-100, W + 100) for _ in range(n)])
    for i, mx in enumerate(xs):
        hh = r.uniform(.5, 1) * height; ww = r.uniform(280, 520)
        pk = [(mx - ww, base), (mx - ww * .3, base - hh * .55), (mx, base - hh), (mx + ww * .35, base - hh * .5), (mx + ww, base)]
        pts = catmull(pk, closed=True, n=3)
        paint(ctx, pts, hexc(col), seed=seed + i, tex=.06)
        sh = catmull([(mx, base - hh), (mx + ww * .35, base - hh * .5), (mx + ww, base), (mx + ww * .1, base)], closed=True, n=3)
        paint(ctx, sh, hexc(shade, .8), seed=seed + i, tex=.05)
        outline(ctx, pts, 5, seed + i, a=.7)

def ice_block(ctx, x, y, w, h, seed=11, face=120, top='#F6FAFC', side='#8DB8D2'):
    """Ice floe / shelf: flat top surface at y, a blue front face below it."""
    r = random.Random(seed)
    topp = [(x, y + r.uniform(-6, 6)), (x + w * .3, y - 10 + r.uniform(-6, 6)), (x + w * .7, y + r.uniform(-6, 6)), (x + w, y - 4)]
    fr = catmull(topp + [(x + w - 14, y + face), (x + w * .5, y + face + 10), (x + 10, y + face - 6)], closed=True, n=4)
    g = cairo.LinearGradient(0, y, 0, y + face)
    g.add_color_stop_rgba(0, *hexc(side)[:3], 1); g.add_color_stop_rgba(1, .35, .58, .74, 1)
    ctx.save(); path(ctx, fr); ctx.set_source(g); ctx.fill(); ctx.restore()
    tp = catmull(topp + [(x + w - 8, y + 26), (x + w * .5, y + 30), (x + 8, y + 24)], closed=True, n=4)
    paint(ctx, tp, hexc(top), seed=seed, tex=.05, shade=(x + w * .6, y + 30, w * .5, .15))
    outline(ctx, fr, 6, seed)
    for i in range(3):
        cx = x + r.uniform(.15, .85) * w
        ink(ctx, [(cx, y + 34), (cx + r.uniform(-14, 14), y + face * .6)], 3, seed=seed + i, col=(1, 1, 1), a=.6)

def snow_ground(ctx, x, y, w, h, seed=13):
    pts = catmull([(x, y + 10), (x + w * .3, y - 8), (x + w * .6, y + 6), (x + w, y - 4), (x + w, y + h), (x, y + h)], closed=True, n=4)
    paint(ctx, pts, hexc('#F3F7FA'), seed=seed, tex=.06, shade=(x + w / 2, y + h, w * .6, .18)); outline(ctx, pts, 5, seed, a=.6)

def hut(ctx, x, y, w, h, col, seed, roof='#5B6670', windows=3):
    b = wob_rect(x, y - h, w, h, seed, 2); paint(ctx, b, hexc(col), seed=seed, tex=.1, shade=(x + w, y, w * .6, .25)); outline(ctx, b, 6, seed)
    rf = wob_rect(x - 10, y - h - 22, w + 20, 24, seed + 1, 2); paint(ctx, rf, hexc(roof), seed=seed + 1, tex=.1); outline(ctx, rf, 5, seed + 1)
    for k in range(windows):
        wx = x + w * (k + .5) / windows - 22
        wn = wob_rect(wx, y - h * .7, 44, 36, seed + 5 + k, 1.5); paint(ctx, wn, hexc('#FCE7A8'), seed=k, tex=0); outline(ctx, wn, 4, seed + k)

def station(ctx, x, y, s=1.0, seed=31):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ink(ctx, [(380, 0), (384, -420)], 8, seed=seed, taper=0)                     # radio mast
    for k in range(5): ink(ctx, [(370, -80 * k - 40), (394, -80 * k - 60)], 4, seed=seed + k, a=.7)
    hut(ctx, -40, 0, 320, 180, '#2F6FA8', seed)
    hut(ctx, 300, 0, 220, 140, '#D9772F', seed + 10, windows=2)
    hut(ctx, 540, 0, 260, 200, '#B8443A', seed + 20)
    ctx.restore()

def rib(ctx, x, y, s=1.0, rot=0.0, seed=41, wake=0.0, t=0.0):
    """Orange rigid inflatable boat, side view, waterline at (x, y), bow to the right."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    if wake > 0:
        for k in range(5):
            ink(ctx, [(-260 - k * 70, 8 + k * 4), (-300 - k * 70, -10 - k * 6 + math.sin(t * 9 + k) * 6)], 7, seed=k, col=(1, 1, 1), a=.7 * wake)
    hull = catmull([(-230, -10), (220, -14), (300, -60), (290, 10), (200, 40), (-220, 36)], closed=True, n=4)
    paint(ctx, hull, hexc('#4A525A'), seed=seed, tex=.1); outline(ctx, hull, 6, seed)
    tube = catmull([(-250, -64), (230, -70), (310, -96), (318, -54), (240, -20), (-250, -18), (-276, -40)], closed=True, n=4)
    paint(ctx, tube, hexc('#E8742A'), seed=seed + 1, tex=.12, light=(-40, -70, 260, .25), shade=(0, -10, 300, .3)); outline(ctx, tube, 6, seed + 1)
    eng = wob_rect(-300, -120, 60, 110, seed + 2, 2); paint(ctx, eng, hexc('#2B2E33'), seed=seed + 2, tex=.1); outline(ctx, eng, 5, seed + 2)
    ctx.restore()

def ripples(ctx, x, y, t0, t, n=3, a=.8, sx=1.0):
    if t < t0: return
    for k in range(n):
        age = t - t0 - k * .25
        if age < 0: continue
        r = 40 + age * 260
        ctx.save(); ctx.translate(x, y); ctx.scale(sx, .28)
        ctx.arc(0, 0, r, 0, 6.29); ctx.restore()
        ctx.set_source_rgba(1, 1, 1, max(0, a - age * .45)); ctx.set_line_width(6); ctx.stroke()

def splash(ctx, x, y, t0, t, s=1.0):
    age = t - t0
    if age < 0 or age > .9: return
    r = random.Random(3)
    for k in range(14):
        a = -math.pi * (k + .5) / 14; sp = r.uniform(200, 420) * s
        px = x + math.cos(a) * sp * age; py = y + math.sin(a) * sp * age + 500 * age * age
        path(ctx, blob(px, py, 14 * s, 10 * s, seed=k)); ctx.set_source_rgba(.92, .98, 1, 1 - age / .9); ctx.fill()

def sepia(ctx, x, y, w, h, a=.28):
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.set_source_rgba(.55, .38, .18, a); ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.fill(); ctx.restore()

def rifle(aim=0.0, flash=0.0):
    """Held prop: rifle from the wrist, pointing along aim (radians, 0 = right)."""
    def fn(c, x, y, s):
        c.save(); c.translate(x, y); c.rotate(aim); c.scale(s, s)
        stock = catmull([(-110, -6), (-30, -10), (-20, 14), (-120, 30)], closed=True, n=3)
        paint(c, stock, hexc('#7A4A28'), seed=5, tex=.15); outline(c, stock, 4, 5)
        ink(c, [(-30, -4), (230, -10)], 12, seed=6, taper=0)
        if flash > 0:
            path(c, catmull([(236, -10), (290, -44), (272, -12), (330, -10), (272, -2), (290, 26)], closed=True, n=2))
            c.set_source_rgba(1, .85, .3, flash); c.fill()
        c.restore()
    return fn

def snorkel_float(ctx, x, y, s=1.0, rot=0.0):
    """A lost snorkel mask floating on the surface (no person)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    g = catmull([(-60, -26), (60, -30), (64, 10), (10, 20), (-10, 20), (-64, 12)], closed=True, n=4)
    path(ctx, g); ctx.set_source_rgba(.7, .9, 1, .35); ctx.fill()
    ink(ctx, g, 10, seed=7, col=hexc('#E2708A')[:3], closed=True, taper=0)
    ctx.restore()

def dates_card(ctx, x, y, w, h, year, status, ok, u=1.0, seed=1):
    if u <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(.85 + .15 * u, .85 + .15 * u)
    ctx.push_group()
    pts = wob_rect(-w / 2, -h / 2, w, h, seed, 3)
    paint(ctx, pts, (.97, .94, .86, 1), seed=seed, tex=.1, shade=(0, h / 2, w * .6, .25)); outline(ctx, pts, 7, seed)
    text(ctx, year, 0, -h * .12, 92, fill=INK)
    text(ctx, status, 0, h * .30, 50, fill=(.18, .55, .30) if ok else (.80, .16, .16))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(min(1, u)); ctx.restore()
