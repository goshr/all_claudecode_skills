"""Painted B6 props and environments for the Okene Short (all drawn in code)."""
import math, random
from cast import *

FONT = "Archivo Black"

def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

def wob_rect(x, y, w, h, seed=0, j=3):
    r = random.Random(seed)
    return [(x + r.uniform(-j, j), y + r.uniform(-j, j)), (x + w + r.uniform(-j, j), y + r.uniform(-j, j)),
            (x + w + r.uniform(-j, j), y + h + r.uniform(-j, j)), (x + r.uniform(-j, j), y + h + r.uniform(-j, j))]

def vgrad(ctx, x, y, w, h, stops):
    g = cairo.LinearGradient(0, y, 0, y + h)
    for o, c in stops: g.add_color_stop_rgba(o, *c)
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill(); ctx.restore()

def texture_layer(ctx, x, y, w, h, seed=1, a=.18, scale=60):
    surf, _ = noise_surface(700, 1100, seed, scale)
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); ctx.translate(x, y)
    ctx.scale(w / 700, h / 1100); ctx.set_source_surface(surf, 0, 0)
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); ctx.paint_with_alpha(a); ctx.restore()

def text(ctx, s, x, y, size, fill=(1, 1, 1), stroke=(.09, .07, .1), sw=0, anchor="c", rot=0, a=1):
    ctx.save(); ctx.select_font_face(FONT); ctx.set_font_size(size)
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    ctx.translate(x, y); ctx.rotate(rot)
    ox = -tw / 2 - xb if anchor == "c" else (-xb if anchor == "l" else -tw - xb)
    ctx.move_to(ox, 0); ctx.text_path(s)
    if sw:
        ctx.set_source_rgba(*stroke[:3], a); ctx.set_line_width(sw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*fill[:3], a); ctx.fill(); ctx.restore()
    return tw

# ---------------------------------------------------------------- water + sky
def sea_column(ctx, W, H, top=(.36, .62, .70, 1), bot=(.03, .09, .16, 1), seed=3):
    vgrad(ctx, 0, 0, W, H, [(0, top), (.55, mix(top, bot, .7)), (1, bot)])
    texture_layer(ctx, 0, 0, W, H, seed, .22, 70)

def light_rays(ctx, W, top_y, length, t=0, a=.10, n=6, seed=2):
    r = random.Random(seed)
    for i in range(n):
        x = W * (i + .5) / n + r.uniform(-60, 60) + math.sin(t * .6 + i) * 25
        w = r.uniform(50, 110)
        g = cairo.LinearGradient(0, top_y, 0, top_y + length)
        g.add_color_stop_rgba(0, .9, .98, 1, a); g.add_color_stop_rgba(1, .9, .98, 1, 0)
        ctx.save(); ctx.move_to(x - w * .4, top_y); ctx.line_to(x + w * .4, top_y)
        ctx.line_to(x + w * 1.6 + 120, top_y + length); ctx.line_to(x - w * .2 + 120, top_y + length); ctx.close_path()
        ctx.set_source(g); ctx.fill(); ctx.restore()

def bubbles(ctx, x0, y0, w, h, t, n=14, seed=5, a=.75, rise=120, size=1.0):
    r = random.Random(seed)
    for i in range(n):
        bx = x0 + r.uniform(0, w); sp = r.uniform(.6, 1.4) * rise; ph = r.uniform(0, h)
        by = y0 + h - ((ph + t * sp) % h); rr = r.uniform(5, 14) * size
        bx += math.sin(t * 2 + i) * 6
        ctx.save(); ctx.arc(bx, by, rr, 0, 6.29); ctx.set_source_rgba(.85, .97, 1, a * .25); ctx.fill_preserve()
        ctx.set_source_rgba(.95, 1, 1, a); ctx.set_line_width(2.2 * size); ctx.stroke()
        ctx.arc(bx - rr * .35, by - rr * .35, rr * .25, 0, 6.29); ctx.set_source_rgba(1, 1, 1, a); ctx.fill(); ctx.restore()

def night_sky(ctx, W, H, seed=4, moon=(0.75, 0.16)):
    vgrad(ctx, 0, 0, W, H, [(0, (.08, .10, .22, 1)), (1, (.27, .25, .40, 1))])
    texture_layer(ctx, 0, 0, W, H, seed, .2, 80)
    r = random.Random(seed)
    for i in range(70):
        x, y = r.uniform(0, W), r.uniform(0, H * .9)
        ctx.save(); ctx.arc(x, y, r.uniform(1.5, 3.2), 0, 6.29); ctx.set_source_rgba(1, .96, .85, r.uniform(.4, .9)); ctx.fill(); ctx.restore()
    mx, my = W * moon[0], H * moon[1]
    glow(ctx, mx, my, 220, (1, .95, .8), .25)
    pts = blob(mx, my, 70, 70, seed=8, wob=.03)
    paint(ctx, pts, (.98, .94, .82, 1), seed=8, tex=.12, shade=(mx + 30, my + 40, 80, .35))
    outline(ctx, pts, 5, 8, a=.6)

def sea_surface(ctx, W, y, t=0, col=(.13, .22, .36, 1), deep=(.04, .08, .16, 1), H=600, seed=6, a=1):
    pts = [(0, y + 400)]
    for i in range(0, 41):
        x = W * i / 40
        pts.append((x, y + math.sin(x * .012 + t * 1.3) * 14 + math.sin(x * .031 - t * 2.1) * 6))
    pts.append((W, y + H)); pts.append((0, y + H))
    ctx.save(); path(ctx, pts[1:]); g = cairo.LinearGradient(0, y, 0, y + H)
    g.add_color_stop_rgba(0, *col[:3], a); g.add_color_stop_rgba(1, *deep[:3], a); ctx.set_source(g); ctx.fill(); ctx.restore()
    ink(ctx, pts[1:42], 5, seed=seed, taper=.02, a=.85 * a)
    r = random.Random(seed)
    for i in range(9):          # foam dashes
        x = r.uniform(0, W); yy = y + 30 + r.uniform(0, 160)
        ink(ctx, [(x, yy), (x + 40, yy - 4), (x + 80, yy)], 3, seed=i, col=(.8, .9, 1), a=.35 * a)

# ---------------------------------------------------------------- boats
def tug(ctx, x, y, s=1.0, rot=0.0, name=True, lights=True, seed=11):
    """Offshore tug, side view, waterline at (x, y), bow to the right."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    hull = catmull([(-330, -70), (300, -80), (380, -130), (360, -40), (300, 60), (-280, 60), (-340, 10)], closed=True, n=5)
    paint(ctx, hull, hexc('#B6382F'), seed=seed, tex=.12, shade=(0, 90, 380, .45), light=(-200, -80, 260, .15))
    ctx.save(); path(ctx, hull); ctx.clip(); ctx.rectangle(-400, 0, 800, 100); ctx.set_source_rgb(.15, .12, .14); ctx.fill(); ctx.restore()
    outline(ctx, hull, 7, seed)
    deck = catmull([(-260, -78), (110, -82), (130, -200), (40, -215), (-200, -205), (-240, -170)], closed=True, n=4)
    paint(ctx, deck, hexc('#F2EDE2'), seed=seed + 1, tex=.1, shade=(-60, -60, 240, .35))
    outline(ctx, deck, 6, seed + 1)
    wh = catmull([(-140, -205), (60, -212), (75, -300), (-120, -305)], closed=True, n=4)
    paint(ctx, wh, hexc('#F7F2E8'), seed=seed + 2, tex=.1, shade=(0, -200, 180, .3))
    outline(ctx, wh, 6, seed + 2)
    for k in range(4):
        wx = -120 + k * 46
        wp = wob_rect(wx, -282, 34, 34, seed + k)
        paint(ctx, wp, (1, .82, .45, 1) if lights else (.3, .4, .5, 1), seed=seed, tex=0); outline(ctx, wp, 3.5, seed + k)
    for k in range(5):
        cx = -220 + k * 60
        ctx.save(); ctx.arc(cx, -140, 13, 0, 6.29); ctx.set_source_rgb(*((1, .82, .45) if lights else (.3, .4, .5))); ctx.fill(); ctx.restore()
        outline(ctx, blob(cx, -140, 14, 14, seed=k, n=10), 3.2, k)
    fn = catmull([(-60, -305), (-10, -310), (-4, -380), (-66, -372)], closed=True, n=3)
    paint(ctx, fn, hexc('#2C3036'), seed=seed + 4, tex=.1); outline(ctx, fn, 5, seed + 4)
    ink(ctx, [(30, -305), (40, -420)], 5, seed=seed + 5)
    ink(ctx, [(10, -400), (72, -400)], 4, seed=seed + 6)
    if lights: glow(ctx, 40, -425, 30, (1, .4, .3), .8)
    for k in range(6):  # tyre fenders
        ctx.save(); ctx.arc(-260 + k * 100, -30, 18, 0, 6.29); ctx.set_source_rgb(.12, .1, .1); ctx.fill(); ctx.restore()
    if name:
        text(ctx, "JASCON-4", 60, 10, 46, fill=(.97, .95, .9), stroke=INK, sw=6)
    ctx.restore()

def tanker(ctx, x, y, s=1.0, seed=17):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    hull = catmull([(-600, -50), (560, -60), (620, -100), (600, 30), (-560, 40), (-620, -20)], closed=True, n=4)
    paint(ctx, hull, hexc('#3C4A5E'), seed=seed, tex=.1, shade=(0, 50, 500, .4)); outline(ctx, hull, 6, seed)
    br = wob_rect(-520, -170, 150, 120, seed); paint(ctx, br, hexc('#D9D2C4'), seed=seed, tex=.1); outline(ctx, br, 5, seed)
    for k in range(3):
        ctx.save(); ctx.arc(-490 + k * 45, -130, 10, 0, 6.29); ctx.set_source_rgb(1, .85, .5); ctx.fill(); ctx.restore()
    ink(ctx, [(-400, -60), (500, -66)], 5, seed=seed + 2, a=.7)
    ctx.restore()

def pirate_skiff(ctx, x, y, s=1.0, seed=23):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    hull = catmull([(-150, -20), (140, -26), (190, -60), (150, 20), (-130, 24)], closed=True, n=4)
    paint(ctx, hull, (.09, .08, .11, 1), seed=seed, tex=.05); outline(ctx, hull, 5, seed)
    for k, dx in enumerate((-90, -30, 30)):  # three hunched silhouettes
        hd = blob(dx, -86, 26, 24, seed=seed + k, wob=.08)
        bd = catmull([(dx - 26, -20), (dx - 22, -62), (dx + 24, -64), (dx + 28, -20)], closed=True, n=3)
        path(ctx, bd); ctx.set_source_rgb(.09, .08, .11); ctx.fill(); path(ctx, hd); ctx.fill()
    ink(ctx, [(-160, 10), (-240, 30), (-320, 16)], 4, seed=seed, col=(.85, .92, 1), a=.6)
    ctx.restore()

# ---------------------------------------------------------------- interiors
def wall(ctx, x, y, w, h, col='#7D8A8C', seed=1, panels=True, rivets=True):
    paint(ctx, wob_rect(x, y, w, h, seed, 0), hexc(col), seed=seed, tex=.14)
    if panels:
        for px in range(int(x), int(x + w), 260):
            ink(ctx, [(px, y), (px + 2, y + h)], 3, seed=px, a=.35)
    if rivets:
        for px in range(int(x) + 20, int(x + w), 65):
            for py in (y + 24, y + h - 24):
                ctx.save(); ctx.arc(px, py, 4, 0, 6.29); ctx.set_source_rgba(.17, .11, .1, .45); ctx.fill(); ctx.restore()

def floor(ctx, x, y, w, h, col='#5B4B44', seed=2):
    paint(ctx, wob_rect(x, y, w, h, seed, 0), hexc(col), seed=seed, tex=.16, shade=(x + w / 2, y + h, w * .6, .35))
    ink(ctx, [(x, y), (x + w, y + 3)], 6, seed=seed, taper=.02)

def ceiling_lamp(ctx, x, y, on=1.0, seed=3):
    ink(ctx, [(x, y - 60), (x, y)], 4, seed=seed)
    sh = catmull([(x - 46, y + 30), (x - 30, y), (x + 30, y), (x + 46, y + 30)], closed=True, n=3)
    paint(ctx, sh, hexc('#E0B44A'), seed=seed, tex=.1); outline(ctx, sh, 4, seed)
    if on > 0:
        g = cairo.LinearGradient(0, y + 30, 0, y + 560)
        g.add_color_stop_rgba(0, 1, .9, .6, .28 * on); g.add_color_stop_rgba(1, 1, .9, .6, 0)
        ctx.save(); ctx.move_to(x - 46, y + 30); ctx.line_to(x + 46, y + 30); ctx.line_to(x + 230, y + 560); ctx.line_to(x - 230, y + 560); ctx.close_path()
        ctx.set_source(g); ctx.fill(); ctx.restore()

def _door_back(ctx, x, y, w, h, seed, interior, glow_in):
    frame = wob_rect(x - 14, y - 14, w + 28, h + 14, seed, 2)
    paint(ctx, frame, hexc('#4A3E3A'), seed=seed, tex=.1); outline(ctx, frame, 5, seed)
    path(ctx, rect(x, y, w, h)); ctx.set_source_rgb(*interior); ctx.fill()
    if glow_in > 0:
        ctx.save(); path(ctx, rect(x, y, w, h)); ctx.clip()
        glow(ctx, x + w / 2, y + h * .4, w * 1.1, (1, .9, .6), glow_in); ctx.restore()

def door(ctx, x, y, w=210, h=430, openness=0.0, col='#C9B48A', seed=5, interior=(.07, .06, .08), sign=None, lock=None, glow_in=0.0, part='all'):
    """Cabin door at (x, y) top-left. openness 0 closed .. 1 fully open (panel swings toward viewer)."""
    if part in ('all', 'back'):
        _door_back(ctx, x, y, w, h, seed, interior, glow_in)
    if part == 'back': return
    pw = w * (1 - .78 * openness)
    panel = wob_rect(x, y, pw, h, seed + 1, 2)
    paint(ctx, panel, hexc(col), seed=seed + 1, tex=.14, shade=(x + pw, y + h, pw, .35), light=(x, y, pw * .9, .15))
    outline(ctx, panel, 5, seed + 1)
    if pw > 70:
        pp = blob(x + pw * .5, y + h * .28, min(38, pw * .3), 38, seed=seed, wob=.02, n=12)
        paint(ctx, pp, (.25, .32, .38, 1), seed=seed, tex=.05); outline(ctx, pp, 4, seed)
        ctx.save(); ctx.arc(x + pw - 30, y + h * .55, 10, 0, 6.29); ctx.set_source_rgb(.85, .7, .3); ctx.fill(); ctx.restore()
    if sign:
        sp = wob_rect(x + w / 2 - 60, y - 90, 120, 56, seed + 3, 2)
        paint(ctx, sp, hexc('#F3EEDD'), seed=seed, tex=.08); outline(ctx, sp, 4, seed + 3)
        text(ctx, sign, x + w / 2, y - 47, 34, fill=INK)

def lock_badge(ctx, x, y, s=1.0, locked=True, pop=1.0):
    if pop <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * pop, s * pop)
    sh = catmull([(-26, -10), (-26, -40), (-14, -58), (14, -58), (26, -40), (26, -10)], closed=False, n=4)
    if not locked: sh = [(px + (16 if py < -30 else 0), py - (12 if py < -30 else 0)) for px, py in sh]
    ink(ctx, sh, 9, seed=3, taper=.05)
    body = wob_rect(-38, -14, 76, 62, 4, 2)
    paint(ctx, body, hexc('#E2B33C') if locked else hexc('#6FC46B'), seed=4, tex=.1); outline(ctx, body, 5, 4)
    ctx.save(); ctx.arc(0, 12, 8, 0, 6.29); ctx.set_source_rgb(*INK); ctx.fill(); ctx.restore()
    ctx.restore()

def toilet(ctx, x, y, s=1.0, seed=31):
    """Toilet standing on floor at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    tank = wob_rect(20, -250, 110, 140, seed, 2); paint(ctx, tank, hexc('#F4F1EA'), seed=seed, tex=.08, shade=(75, -110, 90, .3)); outline(ctx, tank, 5, seed)
    bowl = catmull([(-90, -110), (130, -112), (120, -70), (60, -20), (70, 0), (-20, 0), (-10, -30), (-80, -70)], closed=True, n=4)
    paint(ctx, bowl, hexc('#FBF8F2'), seed=seed + 1, tex=.08, shade=(20, 0, 120, .35)); outline(ctx, bowl, 5, seed + 1)
    ink(ctx, [(-92, -112), (20, -122), (132, -114)], 6, seed=seed + 2)
    ctx.restore()

def sink(ctx, x, y, s=1.0, seed=41):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    basin = catmull([(-90, 0), (90, 0), (70, 60), (-70, 60)], closed=True, n=4)
    paint(ctx, basin, hexc('#F4F1EA'), seed=seed, tex=.08, shade=(0, 60, 90, .3)); outline(ctx, basin, 5, seed)
    ink(ctx, [(0, 60), (4, 220)], 9, seed=seed + 1)
    ink(ctx, [(30, 0), (34, -40), (10, -46)], 6, seed=seed + 2)
    mir = wob_rect(-70, -230, 140, 170, seed + 3, 2); paint(ctx, mir, (.6, .74, .8, 1), seed=seed, tex=.05, light=(-60, -230, 120, .35)); outline(ctx, mir, 5, seed + 3)
    ctx.restore()

def tiles(ctx, x, y, w, h, col='#B9D3CF', seed=9, size=80):
    paint(ctx, rect(x, y, w, h), hexc(col), seed=seed, tex=.12)
    for gx in range(int(x), int(x + w) + 1, size): ink(ctx, [(gx, y), (gx + 2, y + h)], 2.4, seed=gx, a=.25, taper=.02)
    for gy in range(int(y), int(y + h) + 1, size): ink(ctx, [(x, gy), (x + w, gy + 2)], 2.4, seed=gy, a=.25, taper=.02)

def mattress(ctx, x, y, w=420, h=70, seed=51, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    m = catmull([(-w / 2, -h / 2 + 6), (0, -h / 2 - 4), (w / 2, -h / 2 + 4), (w / 2 + 6, h / 2), (0, h / 2 + 6), (-w / 2 - 4, h / 2)], closed=True, n=4)
    paint(ctx, m, hexc('#E7DCC2'), seed=seed, tex=.14, shade=(0, h, w * .6, .4))
    ctx.save(); path(ctx, m); ctx.clip()
    for k in range(-w // 2, w // 2, 46): ink(ctx, [(k, -h), (k + 6, h)], 10, seed=k, col=hexc('#7FA6C9')[:3], a=.55, taper=.02)
    ctx.restore(); outline(ctx, m, 5.5, seed)
    ctx.restore()

def cola_bottle(ctx, x, y, s=1.0, rot=0.0, seed=61, glow_a=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    if glow_a > 0: glow(ctx, 0, -60, 130, (1, .6, .4), glow_a)
    b = catmull([(-12, -150), (12, -150), (14, -118), (30, -80), (34, -20), (26, 40), (34, 90), (30, 120), (-30, 120), (-34, 90), (-26, 40), (-34, -20), (-30, -80), (-14, -118)], closed=True, n=4)
    paint(ctx, b, (.32, .14, .1, 1), seed=seed, tex=.1, light=(-20, -40, 60, .3))
    ctx.save(); path(ctx, b); ctx.clip(); ctx.rectangle(-40, 0, 80, 52); ctx.set_source_rgb(.82, .12, .12); ctx.fill()
    ink(ctx, [(-34, 28), (-10, 16), (14, 34), (36, 20)], 5, seed=seed, col=(1, 1, 1), a=.9); ctx.restore()
    outline(ctx, b, 4.5, seed)
    cap = wob_rect(-14, -164, 28, 16, seed, 1); paint(ctx, cap, (.82, .12, .12, 1), seed=seed, tex=0); outline(ctx, cap, 3.5, seed)
    ink(ctx, [(-16, -96), (-20, -30)], 4, seed=seed + 1, col=(1, 1, 1), a=.55)
    ctx.restore()

def wall_clock(ctx, x, y, r=110, hh=4, mm=30, seed=71):
    pts = blob(x, y, r, r, seed=seed, wob=.02, n=18)
    paint(ctx, pts, hexc('#FBF5E6'), seed=seed, tex=.08, shade=(x + 10, y + r, r, .3)); outline(ctx, pts, 7, seed)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        ink(ctx, [(x + math.sin(a) * r * .78, y - math.cos(a) * r * .78), (x + math.sin(a) * r * .9, y - math.cos(a) * r * .9)], 5, seed=k, taper=.05)
    ah = (hh % 12 + mm / 60) / 12 * 2 * math.pi; am = mm / 60 * 2 * math.pi
    ink(ctx, [(x, y), (x + math.sin(ah) * r * .5, y - math.cos(ah) * r * .5)], 11, seed=1, taper=.2)
    ink(ctx, [(x, y), (x + math.sin(am) * r * .76, y - math.cos(am) * r * .76)], 7, seed=2, taper=.2)
    ctx.save(); ctx.arc(x, y, 9, 0, 6.29); ctx.set_source_rgb(*INK); ctx.fill(); ctx.restore()

def hand(ctx, x, y, s=1.0, ang=0.0, col='#8A5A3C', grip=0.0, glove=False, sleeve=None, arm_len=700, seed=81):
    """Big close-up cartoon hand reaching along +x (rotated by ang). grip 0 open .. 1 closed."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    skin = hexc(col); edge = (.86, .86, .9) if glove else INK
    arm = catmull([(-arm_len, -50), (-60, -44), (-6, -40), (-6, 40), (-60, 46), (-arm_len, 52)], closed=True, n=3)
    paint(ctx, arm, hexc(sleeve) if sleeve else skin, seed=seed, tex=.14, shade=(-200, 60, 300, .4), light=(-200, -50, 260, .15))
    outline(ctx, arm, 6, seed)
    if glove: ink(ctx, [(-14, -42), (-14, 42)], 12, seed=seed + 40, col=hexc('#E55B2D')[:3], taper=0)
    fingers = []
    for k, (fy, fl) in enumerate(((-36, 70), (-12, 80), (12, 76), (34, 62))):
        b = grip * 1.9; x0, y0 = 70, fy
        x1, y1 = x0 + fl * .5, fy * 1.08
        x2, y2 = x1 + fl * .5 * math.cos(b), y1 + fl * .5 * math.sin(b)
        fingers.append([(x0, y0), (x1, y1), (x2, y2)])
    tb = grip * 1.3
    fingers.append([(30, -34), (62, -70), (62 + 40 * math.cos(-.6 + tb), -70 + 40 * math.sin(-.6 + tb))])
    def stroke(pts, w, c):
        ctx.new_path(); ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]
        ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgb(*c[:3]); ctx.stroke()
    for f in fingers: stroke(f, 31, edge)
    for f in fingers: stroke(f, 22, skin)
    palm = blob(36, 0, 50, 46, seed=seed + 1, wob=.04, n=14)
    paint(ctx, palm, skin, seed=seed + 1, tex=.1, shade=(40, 46, 60, .4))
    ctx.save(); path(ctx, palm); ctx.set_source_rgb(*edge[:3]); ctx.set_line_width(5); ctx.stroke(); ctx.restore()
    for f in fingers[:4]: stroke(f[:2], 22, skin)
    for f in fingers[:4]: stroke([f[1], f[2]], 22, skin)
    ctx.restore()

def beam(ctx, x, y, ang, length=1200, spread=.22, a=.45, col=(1, .96, .78)):
    g = cairo.RadialGradient(x, y, 10, x, y, length)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    ctx.save(); ctx.move_to(x, y)
    ctx.line_to(x + math.cos(ang - spread) * length, y + math.sin(ang - spread) * length)
    ctx.line_to(x + math.cos(ang + spread) * length, y + math.sin(ang + spread) * length); ctx.close_path()
    ctx.set_source(g); ctx.fill(); ctx.restore()

def debris(ctx, W, H, t, seed=91, n=10, a=.55):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(0, W) + math.sin(t * .4 + i) * 20; y = r.uniform(0, H) + math.cos(t * .5 + i) * 14
        pts = blob(x, y, r.uniform(6, 18), r.uniform(4, 9), seed=i, wob=.2, tilt=r.uniform(0, 3) + t * .2)
        path(ctx, pts); ctx.set_source_rgba(.75, .85, .82, a * .5); ctx.fill()

def window_day(ctx, x, y, w, h, seed=7):
    fr = wob_rect(x - 16, y - 16, w + 32, h + 32, seed, 2); paint(ctx, fr, hexc('#8A5E3C'), seed=seed, tex=.1); outline(ctx, fr, 5, seed)
    vgrad(ctx, x, y, w, h, [(0, (.55, .8, .95, 1)), (1, (.92, .95, .85, 1))])
    for k in range(3):
        cx = x + w * (.25 + k * .3); cy = y + h * (.7 - k * .1)
        pts = blob(cx, cy, 70, 40, seed=k + seed, wob=.1); paint(ctx, pts, (.35, .6, .3, 1), seed=k, tex=.1)
    ink(ctx, [(x + w / 2, y), (x + w / 2, y + h)], 8, seed=seed, col=hexc('#8A5E3C')[:3])
    ink(ctx, [(x, y + h / 2), (x + w, y + h / 2)], 8, seed=seed + 1, col=hexc('#8A5E3C')[:3])

def phone(ctx, x, y, s=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    p = wob_rect(-22, -42, 44, 84, 3, 1.5); paint(ctx, p, (.12, .12, .14, 1), seed=3, tex=0); outline(ctx, p, 4, 3)
    path(ctx, rect(-16, -34, 32, 60)); ctx.set_source_rgb(.55, .8, .95); ctx.fill()
    ctx.restore()

def fins(ctx, x, y, s, ang=0.0):
    for dx in (-24, 24):
        ctx.save(); ctx.translate(x + dx * s, y); ctx.rotate(ang); ctx.scale(s, s)
        f = catmull([(-10, -6), (14, -8), (70, 4), (74, 26), (-8, 14)], closed=True, n=3)
        paint(ctx, f, hexc('#E55B2D'), seed=7, tex=.1); outline(ctx, f, 4, 7); ctx.restore()

def air_tank(ctx, x, y, s):
    t = catmull([(x - 40 * s, y), (x + 40 * s, y), (x + 44 * s, y + 200 * s), (x - 44 * s, y + 200 * s)], closed=True, n=4)
    paint(ctx, t, hexc('#9AA7AE'), seed=5, tex=.12, light=(x - 30 * s, y, 60 * s, .3)); outline(ctx, t, 5 * s, 5)
