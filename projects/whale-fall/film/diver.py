"""The viewer's stand-in ("you"): a stick diver drawn in the stickman repo's B5 figure family
(directing-stickman-videos/scripts/b5-art-kit.cjs: head r60 with 11px ink ring, 18px ink body/limbs,
arm 86/84, leg 80/80, dot eyes, curve mouth), fully kitted for a real dive:
black wetsuit + hood, low-volume mask with strap, regulator second stage in the mouth and its hose to the
first stage on the tank valve, yellow aluminium tank with cam band, BCD vest with low-pressure inflator hose,
gauge console on its HP hose, weight belt with lead blocks, dive computer on the wrist, hand-held torch,
split fins, and exhale bubbles every breath (~4 s cycle).
Below recreational depth (40 m) the same character rides in a two-seat acrylic-sphere submersible
(scuba cannot reach 3 km), wearing a headset and holding the joystick.
"""
import math
from kit import *

INK = "#1E1C1A"; WHITE = "#FBFAF8"; NEO = "#20262C"; TANK = "#F2C230"; TANK_D = "#A9801A"; STEEL = "#C8CED4"


def _seg(ctx, pts, w, c=INK, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    stroke(ctx, c, w, a)


def _fk(p, A, B, a, b):
    a, b = math.radians(a), math.radians(b)
    m = (p[0] + math.cos(a) * A, p[1] + math.sin(a) * A)
    return [p, m, (m[0] + math.cos(b) * B, m[1] + math.sin(b) * B)]


def _head(ctx, cx, cy, look=0.0, expr="calm", a=1.0, hood=True, mask=True, reg=True, T=0.0):
    g = max(-1, min(1, look)) * 10
    if hood:   # neoprene hood behind the face: a slightly larger dark disc, face opening stays white
        ell(ctx, cx - 6, cy - 2, 68, 68); fill(ctx, NEO, a)
    ell(ctx, cx, cy, 60, 60); fs(ctx, WHITE, INK, 11, a)
    if hood:   # hood seal framing the face
        ctx.new_path(); ctx.arc(cx, cy, 60, math.radians(120), math.radians(300)); stroke(ctx, NEO, 16, a)
    # eyes (behind the mask glass)
    sc = 1.35 if expr in ("scared", "wow") else 1.0
    for dx in (-22, 22): ell(ctx, cx + dx + g, cy - 8, 7 * sc, 7 * sc); fill(ctx, INK, a)
    if expr == "scared":
        for dx in (-22, 22): ctx.move_to(cx + dx - 12, cy - 30 - (dx > 0) * 0); ctx.line_to(cx + dx + 10, cy - 26 + (dx > 0) * -6); stroke(ctx, INK, 5, a)
    if mask:   # low-volume mask: black silicone skirt, glass, highlight, strap round the hood
        ctx.move_to(cx + 52, cy - 14); ctx.curve_to(cx + 70, cy - 22, cx + 70, cy + 4, cx + 56, cy + 8); stroke(ctx, NEO, 9, a)
        rrect(ctx, cx - 48, cy - 34, 96, 50, 18); fill(ctx, "#9FE3FF", .28 * a)
        rrect(ctx, cx - 48, cy - 34, 96, 50, 18); stroke(ctx, INK, 7, a)
        ctx.move_to(cx, cy - 33); ctx.line_to(cx, cy - 12); stroke(ctx, INK, 6, a)          # frame bridge
        ctx.move_to(cx - 36, cy - 26); ctx.line_to(cx - 22, cy - 26); stroke(ctx, WHITE, 4, .8 * a)   # glass glint
        ctx.move_to(cx - 48, cy - 10); ctx.curve_to(cx - 64, cy - 14, cx - 66, cy - 34, cx - 60, cy - 44); stroke(ctx, NEO, 8, a)
    if reg:    # regulator second stage in the mouth, purge cover, exhaust tee
        rrect(ctx, cx - 18, cy + 18, 36, 26, 9); fs(ctx, "#2E3338", INK, 5, a)
        ell(ctx, cx, cy + 31, 8, 8); fill(ctx, "#7D8790", a)
        ctx.move_to(cx - 24, cy + 46); ctx.line_to(cx + 24, cy + 46); stroke(ctx, "#2E3338", 8, a)
    elif expr in ("scared", "wow"):
        ell(ctx, cx, cy + 28, 10, 13); fs(ctx, WHITE, INK, 5, a)
    else:
        ctx.move_to(cx - 21, cy + 20); ctx.curve_to(cx - 7, cy + 36, cx + 7, cy + 36, cx + 21, cy + 20); stroke(ctx, INK, 7, a)


def bubbles(ctx, x, y, T, s=1.0, a=1.0, seed=0):
    """Exhale bubbles: a burst every 4 s breath, rising and wobbling."""
    for b in range(3):
        ph = ((T + seed * .37) - b * 4.0) % 12.0
        if ph > 4.5: continue
        for k in range(6):
            u = ph - k * .06
            if u < 0: continue
            r = (5 + 7 * hash1(k, seed + b)) * s
            bx = x + (14 * math.sin(u * 4 + k) + 10 * (hash1(k, 3) - .5)) * s; by = y - (70 * u + 18 * k) * s
            if by < 40: continue
            ell(ctx, bx, by, r, r); stroke(ctx, "#E8FBFF", 2.2, .75 * a * (1 - u / 4.5))


def scuba(ctx, x, y, s=0.5, T=0.0, flip=False, ang=0.0, kick=1.0, look=0.0, expr="calm", torch=True,
          point=False, a=1.0, beam=1.0, seed=0):
    """Horizontal swimming diver, head toward +x (flip=True faces left). (x, y) = hip."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.rotate(ang)
    k1 = 16 * kick * math.sin(T * 5.2 + seed); k2 = -k1
    hip, sh = (0, 0), (115, 0)
    # torch beam first (behind everything), additive cone
    arm_t = _fk(sh, 86, 84, 62 if not point else 48, 8 if not point else -10)
    hand = arm_t[2]
    if torch and beam > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        g = lin(hand[0], 0, hand[0] + 520, 0, [(0, "#FFF6D8", .32 * beam * a), (1, "#FFF6D8", 0)])
        ctx.move_to(hand[0] + 40, hand[1] - 8); ctx.line_to(hand[0] + 520, hand[1] - 90); ctx.line_to(hand[0] + 520, hand[1] + 120); ctx.line_to(hand[0] + 40, hand[1] + 10); ctx.close_path()
        ctx.set_source(g); ctx.fill(); ctx.restore()
    # legs with flutter kick + split fins
    for kk, sg in ((k1, 1), (k2, -1)):
        leg = _fk(hip, 80, 80, 180 + kk * .6 + 4 * sg, 180 + kk * 1.2 + 6 * sg)
        _seg(ctx, leg, 18, INK, a)
        fx, fy = leg[2]; fa = math.radians(180 + kk * 1.9 + 6 * sg)
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(fa)
        ctx.move_to(-4, -12); ctx.curve_to(40, -26, 80, -24, 104, -18); ctx.line_to(96, -2); ctx.line_to(104, 14)
        ctx.curve_to(80, 22, 40, 22, -4, 12); ctx.close_path(); fs(ctx, "#1E7C8C" if sg > 0 else "#1A6C7A", INK, 5, a)
        ctx.move_to(10, 0); ctx.line_to(92, -1); stroke(ctx, INK, 3, .6 * a)
        ctx.restore()
    # torso (wetsuit) + BCD vest + weight belt
    _seg(ctx, [hip, (130, 0)], 18, INK, a)
    rrect(ctx, 22, -26, 104, 52, 14); fs(ctx, "#2B3640", INK, 6, a)
    ctx.move_to(40, -26); ctx.line_to(40, 26); stroke(ctx, "#4A5966", 4, a)
    rrect(ctx, -4, -16, 18, 32, 4); fill(ctx, "#111417", a)
    for k in range(2): rrect(ctx, -2, 18 + k * 0, 14, 14, 3); fill(ctx, "#6D757C", a)
    # tank on the back (up), cam band, valve, first stage
    rrect(ctx, -6, -74, 128, 42, 20); ctx.set_source(lin(0, -74, 0, -32, [(0, "#FFE07A", a), (.5, TANK, a), (1, TANK_D, a)])); ctx.fill_preserve(); stroke(ctx, INK, 6, a)
    rrect(ctx, 56, -78, 14, 50, 3); fill(ctx, "#2E3338", a)
    rrect(ctx, 120, -64, 22, 22, 5); fs(ctx, STEEL, INK, 4, a)
    ell(ctx, 146, -53, 9, 9); fs(ctx, STEEL, INK, 4, a)
    # hoses: regulator hose over the shoulder to the mouth, inflator hose, HP hose to console
    hx, hy = 222, -30
    ctx.move_to(150, -56); ctx.curve_to(170, -100, hx - 60, -110, hx - 30, hy + 44); stroke(ctx, "#2E3338", 7, a)
    _seg(ctx, [(125, 0), (hx - 40, hy + 22)], 18, INK, a)   # neck
    ctx.move_to(128, -40); ctx.curve_to(150, -10, 140, 20, 120, 28); stroke(ctx, "#2E3338", 6, a)
    ctx.move_to(-2, -56); ctx.curve_to(-40, -20, -30, 30, 10, 40); stroke(ctx, "#2E3338", 6, a)
    ell(ctx, 16, 44, 14, 14); fs(ctx, WHITE, INK, 4, a); ctx.move_to(16, 44); ctx.line_to(22, 36); stroke(ctx, "#D7372C", 3, a)
    # back arm (along the body) with dive computer
    arm_b = _fk(sh, 86, 84, 160 if not point else 200, 175 if not point else 205)
    _seg(ctx, arm_b, 18, INK, a)
    wx, wy = arm_b[1][0] * .35 + arm_b[2][0] * .65, arm_b[1][1] * .35 + arm_b[2][1] * .65
    rrect(ctx, wx - 13, wy - 10, 26, 20, 5); fs(ctx, "#111", "#7FE7FF", 3, a)
    # front arm with torch (or pointing), then the head on top
    _seg(ctx, arm_t, 18, INK, a)
    if torch:
        ctx.save(); ctx.translate(*hand); rrect(ctx, -6, -12, 48, 24, 8); fs(ctx, "#3A4148", INK, 5, a)
        rrect(ctx, 38, -15, 10, 30, 4); fs(ctx, "#FFF3C4", INK, 4, a); ctx.restore()
    ell(ctx, hand[0], hand[1], 11, 11); fill(ctx, INK, a)
    _head(ctx, hx, hy, look, expr, a, T=T)
    ctx.restore()
    # exhaust bubbles rise in screen space from the regulator
    m = 1 if not flip else -1
    ca, sa = math.cos(ang), math.sin(ang)
    rx, ry = 222 * s, 16 * s
    bubbles(ctx, x + m * (rx * ca - ry * sa), y + (rx * sa + ry * ca), T, s * 1.4, a, seed)


def minisub(ctx, x, y, s=0.5, T=0.0, flip=False, lights=1.0, look=0.0, expr="calm", a=1.0, arm=0.0, beam_len=900):
    """Two-seat acrylic-sphere submersible with the same stick character as pilot. (x, y) = sphere centre."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    bob = 6 * math.sin(T * 1.3)
    ctx.translate(0, bob)
    if lights > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        for ly in (-20, 70):
            g = lin(170, 0, 170 + beam_len, 0, [(0, "#FFF4D6", .26 * lights * a), (1, "#FFF4D6", 0)])
            ctx.move_to(185, ly - 10); ctx.line_to(170 + beam_len, ly - 70 + ly * .8); ctx.line_to(170 + beam_len, ly + 150 + ly * .8); ctx.line_to(185, ly + 10); ctx.close_path()
            ctx.set_source(g); ctx.fill()
        ctx.restore()
    # manipulator arm
    ctx.save(); ctx.translate(150, 110); ctx.rotate(-.5 + .7 * arm)
    _seg(ctx, [(0, 0), (90, 0)], 14, "#7D8790", a); ctx.translate(90, 0); ctx.rotate(.6 - .5 * arm)
    _seg(ctx, [(0, 0), (70, 0)], 12, "#7D8790", a); _seg(ctx, [(70, 0), (92, -14)], 8, INK, a); _seg(ctx, [(70, 0), (92, 14)], 8, INK, a)
    ctx.restore()
    # pilot inside the sphere: seated stick figure with headset, hand on joystick
    _seg(ctx, [(-20, 50), (-20, -55)], 18, INK, a)                                  # torso (seated)
    _seg(ctx, _fk((-20, 50), 80, 70, 0, 80), 18, INK, a)                            # thigh + shin
    _seg(ctx, _fk((-20, -40), 70, 60, 20, 70), 18, INK, a)                          # arm to joystick
    rrect(ctx, 50, 50, 14, 30, 4); fill(ctx, "#2E3338", a)
    _head(ctx, -20, -115, look, expr, a, hood=False, mask=False, reg=False)
    ctx.new_path(); ctx.arc(-20, -115, 72, math.radians(200), math.radians(340)); stroke(ctx, "#2E3338", 9, a)   # headset band
    for ex in (-90, 50): rrect(ctx, ex - 4, -132, 16, 34, 6); fill(ctx, "#2E3338", a)
    ctx.move_to(56, -112); ctx.curve_to(60, -80, 40, -78, 22, -86); stroke(ctx, "#2E3338", 5, a)               # boom mic
    # chassis: yellow frame, skids, ballast tanks, thrusters
    rrect(ctx, -190, 60, 380, 70, 26); ctx.set_source(lin(0, 60, 0, 130, [(0, "#FFD24A", a), (1, "#C99412", a)])); ctx.fill_preserve(); stroke(ctx, INK, 7, a)
    for sx_ in (-150, 120):
        ctx.move_to(sx_, 130); ctx.line_to(sx_ + 10, 165); stroke(ctx, INK, 8, a)
    ctx.move_to(-190, 168); ctx.line_to(200, 168); stroke(ctx, "#3A4148", 10, a)
    for tx in (-215, 205):
        rrect(ctx, tx - 26, -40, 52, 60, 14); fs(ctx, "#3A4148", INK, 6, a)
        ctx.new_path(); ctx.arc(tx, -10, 18, 0, TAU); stroke(ctx, "#7D8790", 4, a)
        for k in range(3):
            an = T * 12 + k * TAU / 3; ctx.move_to(tx, -10); ctx.line_to(tx + 15 * math.cos(an), -10 + 15 * math.sin(an)); stroke(ctx, "#C8CED4", 3, a)
    for lx, ly in ((170, -20), (170, 70)):
        rrect(ctx, lx - 22, ly - 14, 34, 28, 8); fs(ctx, "#2E3338", INK, 5, a); ell(ctx, lx + 10, ly, 9, 11); fill(ctx, "#FFF6D0", (.4 + .6 * lights) * a)
    # acrylic sphere (front) with rim and glints
    ell(ctx, 0, -30, 165, 165); ctx.set_source(rad(-40, -80, 10, 230, [(0, "#DDF6FF", .10 * a), (1, "#8FD8F0", .28 * a)])); ctx.fill()
    ell(ctx, 0, -30, 165, 165); stroke(ctx, "#E8F7FF", 6, .8 * a)
    ctx.new_path(); ctx.arc(0, -30, 140, math.radians(200), math.radians(250)); stroke(ctx, WHITE, 8, .7 * a)
    rrect(ctx, -175, 50, 350, 22, 8); fs(ctx, "#3A4148", INK, 5, a)                 # hatch ring
    ctx.restore()
