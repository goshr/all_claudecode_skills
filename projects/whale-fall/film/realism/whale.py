"""Detailed 2D sperm whale (Physeter macrocephalus) and related props.
Side view, nose to +x. Unit body length L=1000 at scale 1 (so scale=.4 -> 400 px).
Anatomy: block head ~1/3 of length, narrow underslung lower jaw with conical teeth, blowhole at front-left,
wrinkled prune-like skin behind the head, low dorsal hump + 'knuckles' toward the tail, broad triangular flukes,
small paddle flippers, squid-sucker scars."""
import math
from .tex import cairo, rgb, rad, lin, ell, clamp, smooth, hash1, noise1, lerp
from techcm.core import spline_pts, poly, fill, stroke, fs, mix

SKIN = ("#4A4E57", "#2E323A", "#6E727A")      # mid, shadow, light
INK = "#14161B"

def _profile(t, amp, phase):
    """Body outline (top, bottom) as functions of xn in [-0.5, 0.5]; wave travels tailward."""
    def wv(xn):
        d = .5 - xn
        return amp * 1000 * .05 * d ** 1.8 * math.sin(t * 1.6 - d * phase)
    # top: flat-topped square head, slight dip behind it, low hump, knuckles, peduncle
    top = [(.5, -.020), (.49, -.075), (.46, -.090), (.30, -.096), (.16, -.090), (.10, -.080), (.02, -.086),
           (-.06, -.096), (-.12, -.088), (-.20, -.074), (-.30, -.052), (-.40, -.030), (-.47, -.016), (-.5, -.012)]
    bot = [(.5, .010), (.49, .035), (.45, .062), (.36, .075), (.25, .086), (.10, .094), (-.05, .085),
           (-.20, .064), (-.32, .042), (-.42, .022), (-.48, .013), (-.5, .010)]
    return top, bot, wv


def sperm_whale(ctx, x, y, s=.4, t=0.0, angle=0.0, flip=False, jaw=0.0, amp=1.0, a=1.0, scars=True, phase=4.2, sil=False, wet=0.0):
    """Draw a sperm whale. jaw 0..1 opens the lower jaw. amp=0 for a still/sleeping whale.
    Returns dict of points in device space: blowhole, eye, head_front, tail, jaw_tip."""
    L = 1000.0
    top, bot, wv = _profile(t, amp, phase)
    def ip(prof, xn):
        for i in range(len(prof) - 1):
            p0, p1 = prof[i], prof[i + 1]
            if p0[0] >= xn >= p1[0]: return lerp(p0[1], p1[1], (p0[0] - xn) / ((p0[0] - p1[0]) or 1e-9))
        return prof[-1][1]
    def P(xn, yf):
        return xn * L, lerp(ip(top, xn), ip(bot, xn), yf) * L + wv(xn)
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(angle)); ctx.scale(-s if flip else s, s)
    dark, shadow, light = ("#0B1016", "#0B1016", "#0B1016") if sil else SKIN
    # ---- flukes (behind body)
    tx, ty = P(-.5, .5); sl = math.atan2(wv(-.45) - wv(-.5), 50)
    ctx.save(); ctx.translate(tx + 8, ty); ctx.rotate(sl * 1.6)
    F = 150
    fl = spline_pts([(10, -8), (-F * .30, -F * .25), (-F * .62, -F * .68), (-F * .70, -F * .60), (-F * .55, -F * .10), (-F * .66, 0),
                     (-F * .55, F * .10), (-F * .70, F * .60), (-F * .62, F * .68), (-F * .30, F * .25), (10, 8)], 5, True)
    poly(ctx, fl); ctx.set_source(lin(0, -F * .7, 0, F * .7, [(0, light, a), (.5, dark, a), (1, shadow, a)])); ctx.fill_preserve(); stroke(ctx, INK, 3, a)
    ctx.restore()
    # ---- far flipper
    fx, fy = P(.20, .86)
    ctx.save(); ctx.translate(fx, fy); ctx.rotate(math.radians(30 + 10 * math.sin(t * .8)))
    poly(ctx, spline_pts([(0, 0), (-12, 38), (-48, 60), (-60, 52), (-34, 22), (-14, -4)], 4, True)); fill(ctx, shadow, a); ctx.restore()
    # ---- body
    tp = [P(xn, 0) for xn, _ in top]; bp = [P(xn, 1) for xn, _ in bot]
    body = spline_pts(tp + bp[::-1][1:-1], 5, True)
    poly(ctx, body)
    ctx.set_source(lin(0, -100, 0, 95, [(0, light, a), (.35, dark, a), (.85, shadow, a), (1, "#1A1D22", a)])); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    if not sil:
        # rim/top light along the back
        ctx.set_source(lin(0, -100, 0, -40, [(0, "#FFFFFF", .22 * a), (1, "#FFFFFF", 0)])); ctx.paint()
        # wrinkled skin behind the head (prune-like), denser toward the body
        for k in range(46):
            xn = .12 - k * .0115; yf = .15 + .7 * hash1(k, 3)
            x0, y0 = P(xn, yf); ln = 26 + 30 * hash1(k, 4)
            ctx.move_to(x0, y0 - ln / 2); ctx.curve_to(x0 + 6, y0 - ln / 4, x0 - 6, y0 + ln / 4, x0, y0 + ln / 2)
        stroke(ctx, "#20242B", 2.0, .32 * a)
        for k in range(30):
            xn = .10 - k * .016; yf = .1 + .8 * hash1(k, 7)
            x0, y0 = P(xn, yf); ctx.move_to(x0 + 2, y0 - 14); ctx.curve_to(x0 + 8, y0, x0 - 4, y0 + 6, x0 + 2, y0 + 16)
        stroke(ctx, "#7C808A", 1.4, .25 * a)
        # head: smoother, paler block with a faint seam where spermaceti 'case' meets 'junk'
        hx0, _ = P(.16, 0)
        ctx.set_source(lin(hx0, 0, 500, 0, [(0, "#FFFFFF", 0), (1, "#FFFFFF", .10 * a)])); ctx.rectangle(hx0, -200, 520, 400); ctx.fill()
        sx0, sy0 = P(.48, .45); sx1, sy1 = P(.20, .40)
        ctx.move_to(sx0, sy0); ctx.curve_to(sx0 - 80, sy0 + 6, sx1 + 60, sy1 - 4, sx1, sy1); stroke(ctx, "#20242B", 2, .35 * a)
        # squid sucker scars
        if scars:
            for k in range(15):
                cx_, cy_ = P(.47 - .3 * hash1(k, 11), .18 + .55 * hash1(k, 12))
                r = 4 + 9 * hash1(k, 13)
                ell(ctx, cx_, cy_, r, r); stroke(ctx, "#C9CDD3", 1.4, .32 * a)
        # wet sheen
        if wet > 0:
            ctx.set_source(lin(0, -100, 0, 0, [(0, "#E8F6FF", .35 * wet * a), (1, "#E8F6FF", 0)])); ctx.paint()
    ctx.restore()
    poly(ctx, body); stroke(ctx, INK, 3.2, a)
    # ---- dorsal hump + knuckles
    hx, hy = P(-.10, 0)
    poly(ctx, spline_pts([(hx + 60, hy + 6), (hx + 18, hy - 22), (hx - 34, hy - 18), (hx - 60, hy + 6)], 4, False)); fill(ctx, dark, a)
    ctx.move_to(hx + 60, hy + 6); ctx.curve_to(hx + 18, hy - 24, hx - 34, hy - 20, hx - 60, hy + 6); stroke(ctx, INK, 3, a)
    for k in range(5):
        kx, ky = P(-.22 - k * .045, 0); ctx.move_to(kx + 10, ky + 3); ctx.quad_curve_to(kx, ky - 9, kx - 10, ky + 3) if hasattr(ctx, "quad_curve_to") else ctx.curve_to(kx + 4, ky - 9, kx - 4, ky - 9, kx - 10, ky + 3)
        stroke(ctx, INK, 2.6, a)
    if not sil:
        # ---- lower jaw (narrow, underslung) with teeth
        jx0, jy0 = P(.20, .95); jx1, jy1 = P(.46, .93)
        ja = math.radians(28 * jaw)
        ctx.save(); ctx.translate(jx0, jy0); ctx.rotate(ja)
        lj = math.hypot(jx1 - jx0, jy1 - jy0)
        if jaw > .03:
            ctx.save(); ctx.rotate(-ja); poly(ctx, [(0, 0), (lj, (jy1 - jy0)), (lj * math.cos(ja), lj * math.sin(ja))]); fill(ctx, "#5A1E22", a); ctx.restore()
        poly(ctx, spline_pts([(0, -4), (lj, -10), (lj + 6, 2), (lj * .6, 12), (0, 14)], 4, True)); fs(ctx, "#D9D4C8", INK, 2.4, a)
        for k in range(10):
            px_ = 30 + k * (lj - 40) / 9
            poly(ctx, [(px_ - 5, -6), (px_, -6 - 12 * clamp(jaw * 3)), (px_ + 5, -6)]); fill(ctx, "#F4EFE2", a)
        ctx.restore()
        # ---- mouth line on the head
        ctx.move_to(jx0, jy0 - 2); ctx.line_to(jx1, jy1 - 6); stroke(ctx, INK, 2.2, .8 * a)
        # ---- eye (small, near the jaw corner) + wrinkle ring
        ex, ey = P(.17, .78)
        ell(ctx, ex, ey, 9, 6); fill(ctx, "#0A0B0D", a); ell(ctx, ex - 2, ey - 2, 2.5, 2); fill(ctx, "#FFFFFF", .85 * a)
        ctx.new_path(); ctx.arc(ex, ey, 15, 3.6, 5.8); stroke(ctx, "#20242B", 2, .6 * a)
        # ---- blowhole (S-shaped, front left of the head)
        bx, by = P(.47, 0)
        ctx.move_to(bx - 22, by + 3); ctx.curve_to(bx - 14, by - 3, bx - 8, by + 7, bx, by + 2); stroke(ctx, INK, 2.4, a)
        # ---- near flipper
        fx, fy = P(.22, .84)
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(math.radians(26 + 12 * math.sin(t * .8 + 1)))
        poly(ctx, spline_pts([(0, 0), (-10, 40), (-50, 66), (-66, 56), (-36, 22), (-14, -4)], 4, True))
        ctx.set_source(lin(0, 0, 0, 66, [(0, dark, a), (1, shadow, a)])); ctx.fill_preserve(); stroke(ctx, INK, 2.6, a); ctx.restore()
    dev = lambda p: ctx.user_to_device(*p)
    out = dict(blowhole=dev(P(.47, 0)), eye=dev(P(.17, .78)), head_front=dev(P(.5, .4)), tail=dev(P(-.5, .5)), jaw_tip=dev(P(.46, .93)))
    ctx.restore()
    return out


def blow(ctx, x, y, t, t0, s=1.0, a=1.0):
    """Sperm whale blow: a single bushy spout angled forward-left (~45 deg)."""
    u = t - t0
    if u < 0 or u > 5.0: return
    k = smooth(clamp(u / .5)); fade = 1 - smooth(clamp((u - 2.0) / 3.0))
    for i in range(26):
        h = hash1(i, 3); d = (k * (.4 + .6 * h)) * 220 * s
        px = x - d * .7 - 20 * s * math.sin(i); py = y - d * .75 - 10 * s * h
        r = (10 + 26 * h) * s * (.6 + .8 * k)
        ctx.set_source(rad(px, py, 0, r, [(0, "#F2F6F8", .55 * fade * a), (1, "#F2F6F8", 0)])); ell(ctx, px, py, r, r); ctx.fill()


def fluke_up(ctx, x, sea_y, s, u, t=0.0):
    """Tail rising out of the water for a dive. u 0..1 (rise, hold, slide down)."""
    h = (math.sin(clamp(u) * math.pi)) * 260 * s
    if h <= 1: return
    ctx.save(); ctx.translate(x, sea_y); ctx.rotate(math.radians(-6 + 10 * u))
    stem = [(-22 * s, 2), (-16 * s, -h * .55), (16 * s, -h * .55), (22 * s, 2)]
    poly(ctx, stem); fs(ctx, SKIN[0], INK, 3)
    F = 150 * s
    ctx.translate(0, -h * .55)
    fl = spline_pts([(0, 0), (-F * .3, -F * .1), (-F * .85, -F * .55), (-F * .78, -F * .62), (-F * .2, -F * .45), (0, -F * .25),
                     (F * .2, -F * .45), (F * .78, -F * .62), (F * .85, -F * .55), (F * .3, -F * .1)], 5, True)
    poly(ctx, fl); ctx.set_source(lin(0, -F * .6, 0, 0, [(0, SKIN[2], 1), (1, SKIN[1], 1)])); ctx.fill_preserve(); stroke(ctx, INK, 3)
    for i in range(14):                                    # water streaming off the flukes
        ph = (t * 1.6 + hash1(i, 5)) % 1
        px = -F * .8 + F * 1.6 * hash1(i, 6); py = -F * .55 + ph * h * .9
        ctx.move_to(px, py); ctx.line_to(px, py + 14 * s); stroke(ctx, "#DDF3FF", 2, .7 * (1 - ph))
    ctx.restore()
    for k in range(3):                                     # ring of foam where the tail leaves the sea
        rr = (30 + k * 26) * s * (1 + u); ell(ctx, x, sea_y + 4, rr, rr * .18); stroke(ctx, "#EAF6FB", 2.5, .45 * (1 - k / 3))


def beak(ctx, x, y, s=1.0, rot=0.0, a=1.0):
    """Squid beak (parrot-like)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    poly(ctx, spline_pts([(0, -40), (30, -30), (44, 4), (30, 30), (12, 18), (22, 0), (8, -18)], 4, True)); fs(ctx, "#2A1A12", "#0A0604", 3, a)
    poly(ctx, spline_pts([(0, -40), (-26, -20), (-30, 18), (-6, 30), (12, 18), (8, -18)], 4, True)); fs(ctx, "#4A3020", "#0A0604", 3, a)
    ctx.move_to(30, -28); ctx.curve_to(40, -10, 40, 4, 30, 14); stroke(ctx, "#8A6A4A", 2, .6 * a)
    ctx.restore()


def ambergris(ctx, x, y, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, spline_pts([(-70, 10), (-60, -30), (-10, -48), (50, -36), (76, 0), (52, 30), (-20, 36)], 6, True))
    ctx.set_source(rad(-10, -20, 5, 90, [(0, "#C9C1AE", a), (1, "#6E6656", a)])); ctx.fill_preserve(); stroke(ctx, "#3A3428", 3, a)
    for i in range(18): ell(ctx, -50 + 100 * hash1(i, 2), -30 + 55 * hash1(i, 3), 3 + 4 * hash1(i, 4), 2 + 3 * hash1(i, 5)); fill(ctx, "#4A4436", .5 * a)
    ctx.restore()


def cargo_ship(ctx, x, sea_y, s=1.0, t=0.0, flip=False):
    """Large container ship, side view, waterline at sea_y."""
    ctx.save(); ctx.translate(x, sea_y + 3 * math.sin(t * .6)); ctx.scale(-s if flip else s, s)
    poly(ctx, [(-520, -60), (520, -60), (600, -110), (600, -60), (560, 30), (-500, 30), (-540, -20)]); fs(ctx, "#2B3A4A", "#0E141A", 4)
    ctx.rectangle(-520, 10, 1080, 20); fill(ctx, "#8A2A20")
    cols = ("#C0392B", "#2B6CB0", "#D69E2E", "#2F855A", "#E8E2D6", "#805AD5")
    for c in range(14):
        for r in range(3):
            ctx.rectangle(-440 + c * 62, -60 - (r + 1) * 34, 58, 30); fs(ctx, cols[(c * 3 + r) % 6], "#1A1D22", 2)
    poly(ctx, [(-520, -60), (-430, -60), (-430, -220), (-500, -220)]); fs(ctx, "#E8E2D6", "#1A1D22", 3)
    for i in range(4): ctx.rectangle(-490, -205 + i * 30, 50, 12); fill(ctx, "#203040")
    ctx.restore()


def wpt(x, y, s, xn, yf, flip=False):
    """Screen point on a still sperm whale drawn with sperm_whale(x, y, s, amp=0) (no wave)."""
    top, bot, _ = _profile(0, 0, 4.2)
    def ip(prof, q):
        for i in range(len(prof) - 1):
            p0, p1 = prof[i], prof[i + 1]
            if p0[0] >= q >= p1[0]: return lerp(p0[1], p1[1], (p0[0] - q) / ((p0[0] - p1[0]) or 1e-9))
        return prof[-1][1]
    px = xn * 1000 * s; py = lerp(ip(top, xn), ip(bot, xn), yf) * 1000 * s
    return (x - px if flip else x + px), y + py


def whale_top(ctx, x, y, s, ang, t, col="#4A4E57", a=1.0, orca=False):
    """Top-down whale shape (heading = ang degrees, 0 = +x). Length ~ 600*s."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(ang)); ctx.scale(s, s)
    w = 10 * math.sin(t * 2.2)
    if orca:
        pts = [(300, 0), (260, -38), (120, -55), (-60, -45), (-200, -22), (-260, -8 + w * .3), (-260, 8 + w * .3), (-200, 22), (-60, 45), (120, 55), (260, 38)]
    else:
        pts = [(300, -34), (300, 34), (150, 52), (0, 56), (-140, 38), (-240, 14 + w * .3), (-260, 6 + w * .4), (-260, -6 + w * .4), (-240, -14 + w * .3), (-140, -38), (0, -56), (150, -52)]
    poly(ctx, spline_pts(pts, 5, True)); ctx.set_source(lin(0, -56, 0, 56, [(0, "#1A1D22" if not orca else "#0E1114", a), (.5, col, a), (1, "#1A1D22" if not orca else "#0E1114", a)])); ctx.fill_preserve(); stroke(ctx, INK, 3, a)
    if orca:
        ell(ctx, 180, -30, 30, 10); fill(ctx, "#EEF2F3", a); ell(ctx, 180, 30, 30, 10); fill(ctx, "#EEF2F3", a)
    ctx.save(); ctx.translate(-260, w * .5)
    poly(ctx, spline_pts([(10, 0), (-40, -70), (-70, -78), (-50, -10), (-70, 0), (-50, 10), (-70, 78), (-40, 70)], 4, True)); fs(ctx, col if not orca else "#14181C", INK, 3, a)
    ctx.restore()
    for sg in (-1, 1):                                    # flippers
        poly(ctx, spline_pts([(120, sg * 50), (90, sg * 100), (60, sg * 96), (80, sg * 50)], 4, True)); fs(ctx, col, INK, 2.5, a)
    if not orca: ctx.move_to(285, -30); ctx.curve_to(290, -24, 282, -18, 288, -12); stroke(ctx, INK, 2.5, a)   # blowhole, front-left
    ctx.restore()


def squid_real(ctx, x, y, s=1.0, t=0.0, flip=False, a=1.0, hue="#C8584A", glow_eye=0.0):
    """Realistic squid, side view, head/arms toward +x. Mantle ~ 400*s long.
    Translucent mantle with chromatophore spots, terminal fins, big eye, 8 arms + 2 long feeding tentacles with clubs."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    pul = 1 + .05 * math.sin(t * 2.4)
    # long tentacles (behind)
    for k in (-1, 1):
        ctx.move_to(60, k * 6)
        pts = []
        for i in range(1, 30):
            u = i / 29; px = 60 + u * 520; py = k * (10 + 26 * u) + 30 * math.sin(t * 1.6 - u * 5 + k) * u
            pts.append((px, py)); ctx.line_to(px, py)
        stroke(ctx, hue, 7, .85 * a)
        cx_, cy_ = pts[-1]
        ell(ctx, cx_ + 20, cy_, 34, 12); fill(ctx, hue, .9 * a)
        for j in range(6): ell(ctx, cx_ + 2 + j * 7, cy_ + 6, 3, 3); fill(ctx, "#F2D2C8", .8 * a)
    # 8 arms
    for i in range(8):
        k = (i - 3.5) / 3.5
        ctx.move_to(70, k * 22)
        for j in range(1, 16):
            u = j / 15; ctx.line_to(70 + u * 210, k * (22 + 40 * u) + 16 * math.sin(t * 2 - u * 4 + i) * u)
        stroke(ctx, mix(hue, "#2A0A08", .15 + .1 * (i % 2)), 12 * (1 - .4 * abs(k)), a)
    # mantle (translucent)
    m = spline_pts([(80, -40), (0, -46 * pul), (-180, -40 * pul), (-330, -22), (-400, 0), (-330, 22), (-180, 40 * pul), (0, 46 * pul), (80, 40)], 6, True)
    # fins at the tip
    poly(ctx, spline_pts([(-300, 0), (-360, -62), (-420, -40), (-410, 0), (-420, 40), (-360, 62)], 4, True))
    ctx.set_source(lin(0, -60, 0, 60, [(0, hue, .75 * a), (1, mix(hue, "#000", .4), .75 * a)])); ctx.fill_preserve(); stroke(ctx, "#2A0A08", 2.5, a)
    poly(ctx, m); ctx.set_source(lin(0, -46, 0, 46, [(0, mix(hue, "#FFFFFF", .25), .9 * a), (.5, hue, .85 * a), (1, mix(hue, "#000", .45), .9 * a)])); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for i in range(70):                                   # chromatophores
        px = -380 + 450 * hash1(i, 3); py = -40 + 80 * hash1(i, 4); r = 2 + 4 * hash1(i, 5) * (.6 + .4 * math.sin(t * 3 + i))
        ell(ctx, px, py, r, r); fill(ctx, "#5A0E08", .55 * a)
    ctx.set_source(lin(0, -46, 0, 0, [(0, "#FFFFFF", .28 * a), (1, "#FFFFFF", 0)])); ctx.paint()
    ctx.restore(); poly(ctx, m); stroke(ctx, "#2A0A08", 2.5, a)
    # head + eye
    ell(ctx, 82, 0, 44, 40); fs(ctx, mix(hue, "#000", .15), "#2A0A08", 2.5, a)
    ell(ctx, 82, -4, 24, 22); fill(ctx, "#0A0A10", a)
    if glow_eye: ell(ctx, 82, -4, 24, 22); fill(ctx, "#9AF7FF", glow_eye * a)
    ell(ctx, 76, -10, 6, 6); fill(ctx, "#FFFFFF", .8 * a)
    ctx.restore()
