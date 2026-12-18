"""Shot timeline: the Great Diamond Hoax (1872). Beats locked to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from dprops import *
from dchars import C

DUR = 55.9
TAU = 2 * math.pi
_actors = {}


def A(name):
    if name not in _actors: _actors[name] = Actor(C[name])
    return _actors[name]


_worlds = {}


def WORLD(name):
    """World art, softened a little (depth of field) so the characters read in front of it."""
    if name not in _worlds:
        img, res = cached_world(name, WORLDS[name])
        _worlds[name] = (img.filter(ImageFilter.GaussianBlur(1.1 * res)), res)
    return _worlds[name]


def clamp_cam(cam, name):
    img, res = WORLD(name)
    ww, wh = img.width / res, img.height / res
    cx, cy, z = cam
    z = max(z, W / ww, H / wh)
    hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), ww - hw), min(max(cy, hh), wh - hh), z)


def s2w(cam, sx, sy):
    cx, cy, z = cam
    return (sx - W / 2) / z + cx, (sy - H / 2) / z + cy


# ---------------------------------------------------------------- pose helpers
CLOSED = ('blink', 'sad_closed', 'peace', 'shock', 'wow')


def P(t, seed=0, expr='neutral', talk=None, **kw):
    """Idle pose: breathing bob, blinks, optional talking (talk=(t0,t1))."""
    e = expr
    if talk and talk[0] <= t <= talk[1] and expr in ('neutral', 'smile', 'talk', 'happy', 'smug'):
        e = 'talk' if int(t * 7.5 + seed) % 2 == 0 else expr if expr != 'talk' else 'neutral'
    if ((t + seed * 0.77) % 3.3) < 0.12 and e not in CLOSED:
        e = 'blink'
    pose = dict(expr=e, bob=2.2 * math.sin(TAU * (t + seed) / 2.6))
    pose.update(kw)
    return pose


def walk_pose(dist, unit, face=1):
    ph = TAU * dist / (152 * unit)
    return dict(legs=('walk', ph), face=face, bob=4 * abs(math.sin(ph)),
                arms={'l': (-28 - 26 * math.sin(ph) * face, 148), 'r': (28 + 26 * math.sin(ph) * face, 148)})


def wpos(keys, t):
    """keys [(t, x, y)] -> (x, y, dist_travelled)"""
    x, y = spline(keys, t)
    # distance: integrate coarse
    d, px, py = 0, *spline(keys, keys[0][0])
    n = 40
    for i in range(1, n + 1):
        tt = keys[0][0] + (min(t, keys[-1][0]) - keys[0][0]) * i / n
        qx, qy = spline(keys, tt)
        d += math.hypot(qx - px, qy - py); px, py = qx, qy
    return x, y, d


def u(t, t0, dur=0.3):
    return max(0.0, min(1.0, (t - t0) / dur))


# ---------------------------------------------------------------- screen-space UI
SAFE = 50  # px: every pop-up stays this far inside the 9:16 frame


def put_ui(frame, key, builder, sx, sy, s=1.0, alpha=1.0, angle=0, anchor=(0.5, 0.5), clamp=True):
    """Sprite (2 px per unit) drawn at screen (sx,sy); s = screen px per sprite unit. Clamped inside the safe area."""
    if s <= 0.01 or alpha <= 0.01: return
    im = sprite(key, builder)
    img = im.resize((max(1, int(im.width * s / 2)), max(1, int(im.height * s / 2))), Image.LANCZOS)
    if angle: img = img.rotate(angle, resample=Image.BICUBIC, expand=True); angle = 0
    if clamp:
        if img.width > W - 2 * SAFE:  # too wide for 9:16: shrink to fit
            f = (W - 2 * SAFE) / img.width
            img = img.resize((int(img.width * f), int(img.height * f)), Image.LANCZOS)
        x0 = sx - img.width * anchor[0]; y0 = sy - img.height * anchor[1]
        sx += max(0, SAFE - x0) - max(0, x0 + img.width - (W - SAFE))
        sy += max(0, SAFE - y0) - max(0, y0 + img.height - (H - SAFE))
        UIBOX.append((sx - img.width * anchor[0], sy - img.height * anchor[1], sx - img.width * anchor[0] + img.width, sy - img.height * anchor[1] + img.height, key))
    place(frame, img, sx, sy, anchor, alpha, angle)


_txt = {}


def ui_text(frame, text, sx, sy, size, col=(244, 196, 64), s=1.0, alpha=1.0):
    key = (text, size, col)
    if key not in _txt:
        ss = 3
        f = font('ArchivoBlack.ttf', size * ss)
        wd = int(f.getlength(text) + size * ss)
        im = Image.new('RGBA', (wd, int(size * ss * 1.6)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((wd / 2, size * ss * 0.8), text, font=f, fill=col + (255,), anchor='mm',
                                stroke_width=int(size * ss * 0.08), stroke_fill=(23, 19, 25, 255))
        _txt[key] = im.resize((wd // ss, im.height // ss), Image.LANCZOS)
    im = _txt[key]
    s *= min(1.0, (W - 2 * SAFE) / im.width)  # auto-fit: a title is never wider than the 9:16 safe area
    if s != 1.0:
        if s <= 0.01: return
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    sx = min(max(sx, SAFE + im.width / 2), W - SAFE - im.width / 2)
    UIBOX.append((sx - im.width / 2, sy - im.height / 2, sx + im.width / 2, sy + im.height / 2, text))
    place(frame, im, sx, sy, (0.5, 0.5), alpha)


def hand(hands, side='r'):
    return hands[side][2]


def held(frame, hands, side, key, builder, cam, scale, dy=0, dx=0, angle=0, anchor=(0.5, 0.5)):
    hx, hy = hand(hands, side)
    wx, wy = s2w(cam, hx + dx * cam[2], hy + dy * cam[2])
    put_sprite(frame, key, builder, wx, wy, cam, scale, anchor, angle=angle)


def stamp_x(frame, t, t0, sx, sy, size=1.0):
    if t < t0: return
    k = pop(u(t, t0, 0.22))
    put_ui(frame, 'xstamp', s_xstamp, sx, sy, s=size * (2.6 - 1.6 * k), alpha=min(1, u(t, t0, 0.1)), angle=-12)


def s_flame2():
    def f(c):
        c.blob(80, 120, 50, 60, (255, 210, 120), alpha=120, blur=18)
        c.shape([(80, 40), (104, 110), (96, 140), (64, 140), (56, 110)], (255, 196, 80), outline=4, smooth=2, tex=0)
        c.shape([(80, 90), (92, 124), (80, 136), (68, 124)], (255, 244, 200), outline=0, smooth=2, tex=0)
    return sp(160, 180, f)


# ================================================================= SHOTS
# Each shot: dict(t0, t1, world, cam=[(t,cx,cy,z)...], draw=fn(frame,t,cam))
SHOTS = []


def shot(t0, t1, world, cam):
    def deco(fn):
        SHOTS.append(dict(t0=t0, t1=t1, world=world, cam=Cam(cam), draw=fn))
        return fn
    return deco




def grip(key, builder, cam, scale, side='r', anchor=(0.5, 0.5), angle=0, both=False):
    """Prop held in the hand: drawn behind the arms so the hand sits on top of it (pose['holds'])."""
    def fn(cv, hands, k, S):
        im = sprite(key, builder)
        s = cam[2] * scale  # actor canvas is 2x screen, sprites are 2 px per world px
        img = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if angle: img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
        if both:
            hx, hy = (hands['l'][2][0] + hands['r'][2][0]) / 2, (hands['l'][2][1] + hands['r'][2][1]) / 2
        else:
            hx, hy = hands[side][2]
        cv.paste(img, (int(hx - img.width * anchor[0]), int(hy - img.height * anchor[1])), img)
    return dict(fn=fn, sides=('l', 'r') if both else (side,))





# ================================================================= Salad Oil helpers
GOLD, RED, GREEN, WHITE, BLUE = (244, 196, 64), (236, 80, 70), (120, 220, 120), (250, 244, 230), (110, 180, 240)
SHAKES = []  # (t0, strength): impact camera shakes, applied in render_frame
FLASH = []   # t0: white impact flash


def impact(t0, k=18):
    SHAKES.append((t0, k)); FLASH.append(t0)


def label_over(f, cam, wx, wy, text, size=58, col=WHITE, t=0, t0=0):
    sx, sy = world_to_screen(cam, wx, wy)
    ui_text(f, text, sx, sy, size, col, s=pop(u(t, t0, 0.25)))


def handover(t, ta, tb):
    reach = ease(u(t, ta, 0.4)) * (1 - ease(u(t, tb + 0.15, 0.35)))
    take = ease(u(t, ta + 0.3, 0.3)); back = ease(u(t, tb + 0.15, 0.4))
    return reach, take, back, t > tb


def stick_from_hand(f, cam, h, side, oil, hatch_wy=None, length=330):
    """Dipstick hanging from the hand; below the hatch line it is hidden inside the tank."""
    hx, hy = hand(h, side)
    wx, wy = s2w(cam, hx, hy)
    vis = length if hatch_wy is None else max(20, min(length, hatch_wy - wy))
    q = int(vis // 10) * 10
    def b():
        full = s_dipstick(oil)
        crop = full.crop((0, 0, full.width, int(full.height * q / length)))
        return crop
    put_sprite(f, f'stick_{q}_{int(oil * 10)}', b, wx, wy - 12, cam, length / 320 * 1.0, (0.5, 0.0))


def _lp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def arm_to(name, pose, wx, wy, cam, unit, targets):
    """Aim each listed hand at an exact world point (the rig clamps to arm reach), so props sit in the fist."""
    z = cam[2]
    _, foot, hands = A(name).render(dict(pose, arms=None, holds=None), unit * z)  # probe: shoulder positions
    arms = dict(pose.get('arms') or {})
    for side, (tx, ty) in targets.items():
        sx, sy = hands[side][0]
        arms[side] = (((tx - wx) * z - (sx - foot[0])) / (unit * z), ((ty - wy) * z - (sy - foot[1])) / (unit * z))
    pose['arms'] = arms
    return pose


from PIL import ImageChops


# ================================================================= Diamond Hoax helpers
GOLD, RED, GREEN, WHITE, BLUE = (244, 196, 64), (236, 80, 70), (120, 220, 120), (250, 244, 230), (110, 180, 240)
NAVY = (40, 60, 110)
SHAKES, FLASH = [], []
FIST = lambda sides: dict(fn=lambda *a: None, sides=sides)
FC = {}   # face centre per actor name this frame (screen px): filled by actor()


def impact(t0, k=18):
    SHAKES.append((t0, k)); FLASH.append(t0)


def actor(f, name, pose, wx, wy, cam, U, alpha=1.0):
    h = put_actor(f, A(name), pose, wx, wy, cam, U, alpha)
    x0, y0, x1, y1, _ = FACES[-1]
    FC[name] = ((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2)
    return h


def ring(f, sx, sy, r, alpha=1.0, lw=20):
    """Red search circle (the 'watch one man' game)."""
    if alpha <= 0.02: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * alpha)
    d.ellipse((sx - r - 4, sy - r - 4, sx + r + 4, sy + r + 4), outline=(20, 10, 10, a), width=lw + 8)
    d.ellipse((sx - r, sy - r, sx + r, sy + r), outline=(236, 50, 44, a), width=lw)
    f.alpha_composite(lay)


def spotlight(f, sx, sy, r, k):
    """Darken everything except a circle (k = 0..1 strength)."""
    if k <= 0: return
    m = Image.new('L', (W, H), int(190 * k)); ImageDraw.Draw(m).ellipse((sx - r, sy - r, sx + r, sy + r), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(30))
    lay = Image.new('RGBA', (W, H), (8, 6, 12, 255)); lay.putalpha(m)
    f.alpha_composite(lay)


def tint(f, col, a):
    if a > 0: f.alpha_composite(Image.new('RGBA', (W, H), col + (int(a),)))


def path_at(keys, t):
    """keys [(t, x, y)] piecewise ease between stops."""
    if t <= keys[0][0]: return keys[0][1:]
    for (ta, xa, ya), (tb, xb, yb) in zip(keys, keys[1:]):
        if t <= tb:
            k = ease((t - ta) / (tb - ta)); return xa + (xb - xa) * k, ya + (yb - ya) * k
    return keys[-1][1:]



# ================================================================= Diamond Hoax actors with props
def hang(x, y, U, side='r', dx=120, dy=380):
    """World point beside the hip where a hanging bag is held."""
    return (x + (dx if side == 'r' else -dx) * U, y - dy * U)


def cousins(f, t, cam, x, y, U, expr_a='smug', expr_s='grin', bag=None, walk=None, face=1, sacks=False, gap=340):
    """Arnold (tall, beard, slouch hat) + Slack (short, bowler). bag: Arnold's leather bag in his right hand.
    walk: distance walked (None = standing). sacks: both carry money sacks."""
    xs = x - gap * U * face
    for name, ax, expr, seed in (('slack', xs, expr_s, 82), ('arnold', x, expr_a, 81)):
        if walk is not None:
            pose = P(t, seed, expr, **walk_pose(walk + seed, U, face=face))
        else:
            pose = P(t, seed, expr, face=face)
        targets, holds = {}, []
        if name == 'arnold' and bag:
            targets['r'] = hang(ax, y, U, 'r')
            holds.append(grip('bag_c', lambda: s_bag(False), cam, 0.42 * U, 'r', anchor=(0.62, 0.2)))
        if sacks:
            side = 'r' if name == 'arnold' else 'l'
            targets[side] = hang(ax, y, U, side)
            holds.append(grip('msack', s_moneysack, cam, 0.42 * U, side, anchor=(0.5, 0.15)))
        if targets: pose = arm_to(name, pose, ax, y, cam, U, targets)
        pose['holds'] = holds + [FIST(tuple(targets))] if targets else None
        actor(f, name, pose, ax, y, cam, U)


def gem_label(f, t, t0, sx, sy, kind, text, col):
    if t < t0: return
    k = pop(u(t, t0, 0.25))
    put_ui(f, 'g_' + kind, lambda: s_gem(kind), sx, sy, s=1.5 * k)
    ui_text(f, text, sx, sy + 140, 50, col, s=k)


def bills_fly(f, t, t0, sx, sy, n=7, seed=1, spread=1.0):
    if t < t0: return
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(-2.6, -0.5); sp_ = r.uniform(500, 900) * spread
        tt = t - t0 - i * 0.05
        if tt < 0: continue
        x = sx + math.cos(a) * sp_ * tt; y = sy + math.sin(a) * sp_ * tt + 900 * tt * tt
        put_ui(f, 'bill1', s_cash, x, y, s=0.5, angle=(i * 47 + tt * 300) % 360, clamp=False)


# ================================================================= SHOTS
# 1 -- You'd never lose $500,000 to 2 cousins, would you? ---------------------------------------------------------------
@shot(0.0, 4.24, 'bank', [(0.0, 1070, 1290, 0.86), (4.24, 1070, 1380, 0.96)])
def d01(f, t, cam):
    U, Y = 1.45, 2280
    # Arnold holds the $500,000 stack out with both hands; Slack grins beside him
    x = 1330
    pose = P(t, 81, 'smug', look=(-0.2, 0.2))
    pose = arm_to('arnold', pose, x, Y, cam, U, {'l': (x - 100 * U, Y - 300 * U), 'r': (x + 100 * U, Y - 300 * U)})
    pose['holds'] = [grip('cash500', lambda: s_cash(''), cam, 0.75 * U, 'l', anchor=(0.5, 0.45), both=True), FIST(('l', 'r'))]
    actor(f, 'arnold', pose, x, Y, cam, U)
    actor(f, 'slack', P(t, 82, 'grin', look=(0.3, 0.1)), 800, Y, cam, U)
    if t > 0.88: ui_text(f, '$500,000', W / 2, 330, 150, GREEN, s=pop(u(t, 0.88, 0.25)))
    if t > 2.72: ui_text(f, '2 COUSINS', W / 2, 500, 92, WHITE, s=pop(u(t, 2.72, 0.25)))


# 2 -- In 1872, top bankers did ---------------------------------------------------------------------------------------
@shot(4.24, 6.96, 'bank', [(4.24, 1100, 1200, 0.8), (6.96, 1100, 1240, 0.84)])
def d02(f, t, cam):
    U, Y = 1.12, 2240
    lost = t > 6.0
    for name, x, seed in (('financier', 680, 87), ('ralston', 1100, 83), ('gen', 1520, 86)):
        actor(f, name, P(t, seed, 'shock' if lost else 'smug', look=(0, -0.3 if lost else 0.1)), x, Y, cam, U)
    if t > 4.40: ui_text(f, '1872', W / 2, 300, 150, GOLD, s=pop(u(t, 4.40, 0.25)))
    if t > 5.52: ui_text(f, 'TOP BANKERS', W / 2, 470, 84, WHITE, s=pop(u(t, 5.52, 0.25)))
    if lost:
        for k, (name, seed) in enumerate((('financier', 1), ('ralston', 2), ('gen', 3))):
            fx, fy, fr = FC[name]
            bills_fly(f, t, 6.0 + k * 0.05, fx, fy + fr * 2.2, n=6, seed=seed)


# 3 -- Almost nobody sees why. Can you, before the end? -------------------------------------------------------------
@shot(6.96, 10.0, 'desk', [(6.96, 800, 1200, 1.0), (10.0, 800, 1200, 1.14)])
def d03(f, t, cam):
    put_sprite(f, 'bag_c', lambda: s_bag(False), 800, 1260, cam, 1.4)
    spotlight(f, *world_to_screen(cam, 800, 1180), 420, min(1, u(t, 7.0, 0.4)))
    # a magnifier sweeps over the bag, looking for the lie
    a = (t - 6.96) * 2.2
    mx, my = 800 + 260 * math.cos(a), 1180 + 160 * math.sin(a)
    put_sprite(f, 'magn', s_magnifier, mx, my, cam, 1.0, angle=-10)
    if t > 7.36: put_ui(f, 'q1', s_question, 180, 520, s=1.1 * pop(u(t, 7.36, 0.25)), angle=-10)
    if t > 7.68: put_ui(f, 'q2', s_question, 900, 460, s=0.9 * pop(u(t, 7.68, 0.25)), angle=12)
    if t > 8.48: ui_text(f, 'CAN YOU?', W / 2, 1290, 150, GOLD, s=pop(u(t, 8.48, 0.25)))


# 4 -- The lie is in the next ten seconds. Almost everyone misses it ------------------------------------------------
CROWD = (('cit_cap', 59, 560, 1980), ('financier', 87, 1040, 1980), ('cit_old', 60, 1520, 1980),
         ('cit_cloche', 58, 760, 2290), ('gen', 86, 1300, 2290))


@shot(10.0, 13.76, 'street', [(10.0, 1040, 1360, 0.78), (13.76, 1040, 1400, 0.82)])
def d04(f, t, cam):
    miss = t > 12.24
    for name, seed, x, y in CROWD:
        look = (0.6 * math.sin(t * 2 + seed), -0.2) if not miss else (0, 0.2)
        actor(f, name, P(t, seed, 'doubt' if miss else 'neutral', look=look), x, y, cam, 0.95 if y < 2000 else 1.05)
    if t > 10.24: ui_text(f, 'SPOT THE LIE', W / 2, 430, 110, GOLD, s=pop(u(t, 10.24, 0.25)))


# 5+6 -- 1872. Two Kentucky cousins walk into a San Francisco bank with a leather bag ----------------------------------
@shot(13.76, 18.40, 'street', [(13.76, 780, 1206, 0.84), (14.9, 780, 1220, 0.85), (16.35, 1180, 1275, 0.9), (17.8, 1570, 1320, 0.95), (18.40, 1580, 1334, 0.96)])
def d05(f, t, cam):
    U, Y = 1.35, 2230
    walk = ease(u(t, 14.9, 2.9)) * 800
    x = 1000 + walk
    cousins(f, t, cam, x, Y, U, 'smug', 'grin', bag=True, walk=walk if 14.9 < t < 17.8 else None)
    if 13.8 < t < 15.0:
        k = pop(u(t, 13.8, 0.22))
        ui_text(f, '1872', W / 2, 480, 220, GOLD, s=2.2 - 1.2 * k, alpha=1 - u(t, 14.75, 0.25))
    if t > 15.12:
        a = 1 - u(t, 16.6, 0.25)
        if a > 0: ui_text(f, 'KENTUCKY COUSINS', W / 2, 440, 76, WHITE, s=pop(u(t, 15.12, 0.25)), alpha=a)
    if t > 16.72: ui_text(f, 'SAN FRANCISCO', W / 2, 440, 90, GOLD, s=pop(u(t, 16.72, 0.25)))


# 7 -- Inside: diamonds, rubies and sapphires from one secret field out West ------------------------------------------
@shot(18.40, 23.44, 'desk', [(18.40, 800, 1300, 1.05), (23.44, 800, 1280, 0.98)])
def d07(f, t, cam):
    op = t > 18.55
    put_sprite(f, 'bag_o' if op else 'bag_c', (lambda: s_bag(True)) if op else (lambda: s_bag(False)), 560, 1500, cam, 1.2)
    if op:   # stones tumble out onto the green felt
        k = ease_out(u(t, 18.6, 0.6))
        put_sprite(f, 'pile', s_gem_pile, 560 + 380 * k, 1560 + 40 * k, cam, 1.3 * (0.4 + 0.6 * k))
        if t < 19.4:
            for i in range(10):
                put_ui(f, 'spark', s_sparkle, *world_to_screen(cam, 700 + 60 * i % 500, 1450 + 37 * i % 200), s=0.5 * (1 - u(t, 18.8, 0.6)), clamp=False)
    if t < 21.36:
        gem_label(f, t, 19.04, 230, 600, 'diamond', 'DIAMONDS', WHITE)
        gem_label(f, t, 19.68, W / 2, 600, 'ruby', 'RUBIES', RED)
        gem_label(f, t, 20.40, 850, 600, 'sapphire', 'SAPPHIRES', BLUE)
    else:
        put_ui(f, 'map', s_map, W / 2, 640, s=1.3 * pop(u(t, 21.36, 0.3)), angle=-3)


# 8 -- Charles Tiffany himself checks them. A hundred and fifty thousand dollars ---------------------------------------
TX, TY, TU = 1000, 2250, 1.45


def tiffany_loupe(f, t, cam, expr='neutral', x=TX, y=TY, U=TU, gem_kind='ruby', look=(0.2, -0.1)):
    """Tiffany: loupe held up to his right eye, the stone pinched in his other hand in front of it."""
    pose = P(t, 84, expr, look=look)
    pose = arm_to('tiffany', pose, x, y, cam, U, {'r': (x + 230 * U, y - 320 * U), 'l': (x - 230 * U, y - 320 * U)})
    pose['holds'] = [grip('gem_' + gem_kind, lambda: s_gem(gem_kind), cam, 0.85 * U, 'r', anchor=(0.5, 0.9)),
                     grip('loupe', s_loupe, cam, 0.9 * U, 'l', anchor=(0.2, 0.55), angle=20), FIST(('l', 'r'))]
    actor(f, 'tiffany', pose, x, y, cam, U)


@shot(23.44, 27.76, 'tiffany', [(23.44, 1000, 1201, 0.82), (25.8, 1000, 1372, 0.98), (27.76, 1000, 1423, 1.04)])
def d08(f, t, cam):
    put_sprite(f, 'pile', s_gem_pile, 620, 1250, cam, 0.9)
    tiffany_loupe(f, t, cam, 'wow' if t > 25.5 else 'neutral', look=(0.6, 0.3))
    if t > 23.84:
        a = 1 - u(t, 25.4, 0.2)
        if a > 0: put_ui(f, 'b_tiff', s_banner('CHARLES TIFFANY', 760, (30, 30, 36)), W / 2, 300, s=pop(u(t, 23.84, 0.25)), alpha=a)
    if t > 25.87: ui_text(f, '$150,000', W / 2, 330, 160, GREEN, s=pop(u(t, 25.87, 0.25)))


# 9 -- The bankers' own expert calls the field "wonderfully rich" ------------------------------------------------------
@shot(27.76, 30.72, 'mesa', [(27.76, 1250, 1350, 0.86), (30.72, 1250, 1435, 0.94)])
def d09(f, t, cam):
    U, Y = 1.35, 2350
    x = 1380
    up = ease(u(t, 29.3, 0.3))
    pose = P(t, 85, 'happy' if t > 29.5 else 'talk', talk=(29.6, 30.6), look=(0.3, -0.3))
    pose = arm_to('janin', pose, x, Y, cam, U, {'r': _lp((x + 170 * U, Y - 330 * U), (x + 240 * U, Y - 480 * U), up)})
    pose['holds'] = [grip('gem_d', lambda: s_gem('diamond'), cam, 0.7 * U, 'r', anchor=(0.5, 0.85)), FIST(('r',))]
    actor(f, 'janin', pose, x, Y, cam, U)
    actor(f, 'arnold', P(t, 81, 'smug', look=(0.4, 0)), 920, Y - 110, cam, 1.1)
    if t > 28.56:
        a = 1 - u(t, 29.4, 0.2)
        if a > 0: put_ui(f, 'b_janin', s_banner('THE EXPERT', 620, NAVY), W / 2, 300, s=pop(u(t, 28.56, 0.25)), alpha=a)
    if t > 29.6: put_ui(f, 'bub', lambda: s_bubble('WONDERFULLY RICH!', 820, 44), 540, 420, s=1.15 * pop(u(t, 29.6, 0.25)))


# 10 -- Generals and bankers pile in ---------------------------------------------------------------------------------
@shot(30.72, 32.72, 'bank', [(30.72, 1100, 1290, 0.82), (32.72, 1100, 1350, 0.88)])
def d10(f, t, cam):
    U, Y = 1.0, 2240
    n = int(min(6, (t - 30.72) * 5))
    for k in range(n):   # cash stacks pile up on the counter
        put_sprite(f, 'cash_s', s_cash, 1100 + (k % 3 - 1) * 150, 1250 - (k // 3) * 60, cam, 0.7)
    for name, x, seed, tx in (('gen', 690, 86, 950), ('financier', 1100, 87, 1100), ('ralston', 1510, 83, 1250)):
        push = ease(u(t, 30.8 + seed % 3 * 0.15, 0.35))
        pose = P(t, seed, 'happy', look=(0, -0.3))
        pose = arm_to(name, pose, x, Y, cam, U, {'l' if x > 1100 else 'r': _lp((x + (120 if x <= 1100 else -120), Y - 420), (tx, Y - 330), push)})
        side = 'l' if x > 1100 else 'r'
        pose['holds'] = [grip('cash_s', s_cash, cam, 0.42, side, anchor=(0.5, 0.5)), FIST((side,))] if push < 0.95 else None
        actor(f, name, pose, x, Y, cam, U)
    if t > 31.2: ui_text(f, 'EVERYONE INVESTS', W / 2, 330, 88, GOLD, s=pop(u(t, 31.2, 0.25)))


# 11 -- The cousins cash out ------------------------------------------------------------------------------------------
@shot(32.72, 34.00, 'street', [(32.72, 1150, 1275, 0.9), (34.0, 1300, 1315, 0.94)])
def d11(f, t, cam):
    walk = (t - 32.72) * 300
    cousins(f, t, cam, 1300 + walk, 2230, 1.35, 'grin', 'happy', walk=walk, sacks=True)
    if t > 33.36: ui_text(f, 'CASHED OUT', W / 2, 340, 120, GREEN, s=pop(u(t, 33.36, 0.25)))


# 12 -- Did you catch the lie?… Diamonds, rubies and sapphires never grow in the same ground --------------------------
@shot(34.00, 38.72, 'desk', [(34.0, 800, 1300, 0.98), (38.72, 800, 1260, 1.08)])
def d12(f, t, cam):
    put_sprite(f, 'pile', s_gem_pile, 800, 1620, cam, 1.2)
    if t < 35.0:   # rewind to the clue
        put_ui(f, 'rew', s_rewind, W / 2, 900, s=1.6 * pop(u(t, 34.0, 0.2)))
        tint(f, (40, 40, 60), 90 * (1 - u(t, 34.8, 0.2)))
    if t > 34.24 and t < 35.5:
        ui_text(f, 'CATCH IT?', W / 2, 360, 140, GOLD, s=pop(u(t, 34.24, 0.25)), alpha=1 - u(t, 35.3, 0.2))
    for t0, sx, kind, col, txt in ((35.52, 250, 'diamond', WHITE, 'DIAMONDS'), (36.0, W / 2, 'ruby', RED, 'RUBIES'), (36.48, 830, 'sapphire', BLUE, 'SAPPHIRES')):
        gem_label(f, t, t0, sx, 590, kind, txt, col)
    if t > 37.12:   # a red 'not allowed' circle around all three: they never share one ground
        k = pop(u(t, 37.12, 0.22))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        hw, hh = 470 * k, 170 * k
        d.rounded_rectangle((W / 2 - hw - 4, 640 - hh - 4, W / 2 + hw + 4, 640 + hh + 4), 40, outline=(20, 10, 10, 255), width=26)
        d.rounded_rectangle((W / 2 - hw, 640 - hh, W / 2 + hw, 640 + hh), 36, outline=(236, 50, 44, 255), width=18)
        f.alpha_composite(lay)
        ui_text(f, 'NEVER TOGETHER', W / 2, 1000, 100, RED, s=k)


# 13 -- Who saw it? A young government geologist ---------------------------------------------------------------------
@shot(38.72, 41.28, 'mesa', [(38.72, 1300, 1326, 0.84), (41.28, 1300, 1445, 0.95)])
def d13(f, t, cam):
    U, Y = 1.45, 2350
    walk = ease(u(t, 38.72, 1.2)) * 600
    x = 1800 - walk
    pose = P(t, 88, 'doubt' if t < 40 else 'neutral', look=(-0.4, 0.2), **(walk_pose(walk, U, face=-1) if walk < 599 else dict(face=-1)))
    pose = arm_to('king', pose, x, Y, cam, U, {'l': hang(x, Y, U, 'l', 190, 380)})
    pose['holds'] = [grip('hammer', s_hammer, cam, 0.6 * U, 'l', anchor=(0.45, 0.2)), FIST(('l',))]
    actor(f, 'king', pose, x, Y, cam, U)
    if t > 38.72: ui_text(f, 'WHO SAW IT?', W / 2, 330, 120, GOLD, s=pop(u(t, 38.72, 0.25)))
    if t > 39.68:
        k = ease_out(u(t, 39.68, 0.35))
        put_ui(f, 'b_king', s_banner('CLARENCE KING, 30', 820, NAVY), W / 2, -100 + 600 * k, s=1.0)
    if t > 40.32: ui_text(f, 'U.S. GEOLOGIST', W / 2, 640, 60, WHITE, s=pop(u(t, 40.32, 0.25)))


# 14 -- He found a diamond balanced on a thin rock. Nature can't do that ----------------------------------------------
@shot(41.28, 44.64, 'mesa', [(41.28, 1150, 1374, 0.9), (43.0, 1150, 1470, 1.0), (44.64, 1150, 1520, 1.06)])
def d14(f, t, cam):
    SX, SY = 1500, 2200
    put_sprite(f, 'spire', s_spire, SX, SY, cam, 1.7, (0.5, 1.0))
    U, Y, x = 1.25, 2330, 1000
    pose = P(t, 88, 'shock' if t > 43.0 else 'wow', look=(0.5, -0.2), lean=8)
    pose = arm_to('king', pose, x, Y, cam, U, {'r': (x + 220 * U, Y - 340 * U), 'l': hang(x, Y, U, 'l', 190, 380)})
    pose['holds'] = [grip('magn', s_magnifier, cam, 0.7 * U, 'r', anchor=(0.62, 0.62), angle=180),
                     grip('hammer', s_hammer, cam, 0.6 * U, 'l', anchor=(0.45, 0.2)), FIST(('l', 'r'))]
    actor(f, 'king', pose, x, Y, cam, U)
    if t > 41.76:   # the ring sits on the diamond at the spire's tip
        gx, gy = world_to_screen(cam, SX, SY - (490 - 46) * 1.7)
        ring(f, gx, gy, 95 * cam[2], alpha=min(1, u(t, 41.76, 0.2)))
    if t > 42.16 and t < 43.5: ui_text(f, 'BALANCED?', W / 2, 330, 120, GOLD, s=pop(u(t, 42.16, 0.25)), alpha=1 - u(t, 43.3, 0.2))
    if t > 43.6: ui_text(f, "NATURE CAN'T DO THAT", W / 2, 330, 72, RED, s=pop(u(t, 43.6, 0.25)))


# 15 -- He dug a ten-foot trench. Nothing. The field was sprinkled by hand -------------------------------------------
@shot(44.64, 48.80, 'trench', [(44.64, 1000, 1500, 0.8), (46.1, 1000, 1560, 0.84), (48.80, 1000, 1420, 0.9)])
def d15(f, t, cam):
    U, Y, x = 1.05, 2300, 1000
    dig = math.sin((t - 44.64) * 7) if t < 46.0 else 0
    pose = P(t, 88, 'doubt' if t > 46.08 else 'neutral', look=(0.2, 0.5))
    hy = Y - 440 + 50 * dig
    pose = arm_to('king', pose, x, Y, cam, U, {'r': (x + 200, hy - 120), 'l': (x + 210, hy + 80)})
    pose['holds'] = [grip('shovel', s_shovel, cam, 0.85, 'r', anchor=(0.5, 0.2), angle=-18), FIST(('l', 'r'))]
    actor(f, 'king', pose, x, Y, cam, U)
    if t > 45.32: put_sprite(f, 'ruler', s_ruler, 1480, 2300, cam, 1.75, (0.5, 1.0), alpha=min(1, u(t, 45.32, 0.2)))
    if t > 46.08 and t < 46.9: ui_text(f, 'NOTHING.', W / 2, 330, 170, WHITE, s=pop(u(t, 46.08, 0.25)), alpha=1 - u(t, 46.7, 0.2))
    if t > 46.72:   # a hand above the rim sprinkles gems from the leather bag (how it was done)
        k = ease(u(t, 46.72, 0.4))
        put_sprite(f, 'bag_o', lambda: s_bag(True), 760 - 200 * (1 - k), 900, cam, 0.9, angle=150)
        r = random.Random(3)
        for i in range(14):
            tt = (t - 46.9 - i * 0.07)
            if tt <= 0: continue
            kind = ('diamond', 'ruby', 'sapphire')[i % 3]
            put_sprite(f, 'gem_' + kind, lambda kind=kind: s_gem(kind), 720 + r.uniform(-120, 160), 1000 + min(1, tt / 0.8) * r.uniform(150, 600), cam, 0.4)
        if t > 47.44: ui_text(f, 'SPRINKLED BY HAND', W / 2, 330, 76, RED, s=pop(u(t, 47.44, 0.25)))


# 16 -- The stones' real cost? Twenty thousand dollars… from England --------------------------------------------------
@shot(48.80, 52.32, 'london', [(48.80, 1000, 1201, 0.82), (52.32, 1000, 1315, 0.92)])
def d16(f, t, cam):
    U, Y = 1.35, 2250
    put_sprite(f, 'scale', s_scale, 1000, 1250, cam, 0.9, (0.5, 1.0))
    actor(f, 'dealer', P(t, 89, 'happy', look=(-0.3, 0)), 1340, Y, cam, U)
    x = 660
    pose = P(t, 81, 'sly', look=(0.4, 0))
    pose = arm_to('arnold', pose, x, Y, cam, U, {'r': hang(x, Y, U, 'r', 160, 380)})
    pose['holds'] = [grip('bag_c', lambda: s_bag(False), cam, 0.42 * U, 'r', anchor=(0.62, 0.2)), FIST(('r',))]
    actor(f, 'arnold', pose, x, Y, cam, U)
    if t > 49.44 and t < 50.1: ui_text(f, 'REAL COST?', W / 2, 330, 120, GOLD, s=pop(u(t, 49.44, 0.25)))
    if t > 50.06:
        k = pop(u(t, 50.06, 0.22))
        put_ui(f, 'tag20k', lambda: s_pricetag('$20,000'), W / 2, 360, s=1.4 * k, angle=-6)
    if t > 51.44: ui_text(f, 'FROM ENGLAND', W / 2, 560, 96, WHITE, s=pop(u(t, 51.44, 0.25)))


# 17 -- And the man everyone trusted to spot a fake never saw the lie -------------------------------------------------
@shot(52.32, 55.9, 'tiffany', [(52.32, 1000, 1295, 0.9), (55.9, 1000, 1450, 1.15)])
def d17(f, t, cam):
    put_sprite(f, 'pile', s_gem_pile, 620, 1250, cam, 0.9)
    tiffany_loupe(f, t, cam, 'shock' if t > 54.64 else 'smug', gem_kind='diamond', look=(0.6, 0.3))
    if t > 52.88 and t < 54.5: ui_text(f, 'THE EXPERT', W / 2, 330, 110, GOLD, s=pop(u(t, 52.88, 0.25)), alpha=1 - u(t, 54.3, 0.2))
    if t > 54.64: ui_text(f, 'NEVER SAW IT', W / 2, 330, 130, RED, s=pop(u(t, 54.64, 0.25)))


# ================================================================= captions (one short line, timed to the words)
CUES = [(0.00, "You'd never lose"), (0.88, "$500,000"), (2.48, "to 2 cousins,"), (3.68, "would you?"), (4.24, "In 1872,"),
        (5.52, "top bankers did."), (6.96, "Almost nobody"), (7.68, "sees why."), (8.48, "Can you,"), (9.04, "before the end?"),
        (10.00, "The lie is in"), (10.88, "the next ten seconds."), (11.84, "Almost everyone"), (12.72, "misses it."), (13.76, "1872."),
        (14.96, "Two Kentucky cousins"), (16.00, "walk into"), (16.48, "a San Francisco bank"), (17.44, "with a leather bag."),
        (18.40, "Inside:"), (19.04, "diamonds,"), (19.68, "rubies"), (20.24, "and sapphires"), (21.12, "from one secret field"),
        (22.56, "out West."), (23.44, "Charles Tiffany"), (24.40, "himself checks them."), (25.50, "A hundred and fifty"),
        (27.01, "thousand dollars."), (27.76, "The bankers' own expert"), (28.88, "calls the field"), (29.60, "\"wonderfully rich.\""),
        (30.72, "Generals and bankers"), (31.92, "pile in."), (32.72, "The cousins"), (33.36, "cash out."), (34.00, "Did you catch the lie?"),
        (35.52, "Diamonds, rubies"), (36.40, "and sapphires"), (37.12, "never grow"), (37.60, "in the same ground."), (38.72, "Who saw it?"),
        (39.52, "A young"), (39.92, "government geologist."), (41.28, "He found a diamond"), (42.16, "balanced"), (42.64, "on a thin rock."),
        (43.60, "Nature can't do that."), (44.64, "He dug"), (45.04, "a ten-foot trench."), (46.08, "Nothing."), (46.72, "The field was"),
        (47.44, "sprinkled by hand."), (48.80, "The stones' real cost?"), (50.06, "Twenty thousand"), (50.98, "dollars…"), (51.44, "from England."),
        (52.32, "And the man"), (52.88, "everyone trusted"), (53.60, "to spot a fake"), (54.64, "never saw the lie.")]


def _words():
    import json, os
    return json.load(open(os.path.join(os.path.dirname(__file__), 'words.json')))


def _cue_ends():
    words = _words()
    out = []
    for i, (s, txt) in enumerate(CUES):
        nxt = CUES[i + 1][0] if i + 1 < len(CUES) else DUR
        last = max([w['e'] for w in words if s - 0.05 <= w['s'] < nxt - 0.05] or [s + 0.8])
        out.append((s, min(nxt, last + 0.45) if i + 1 < len(CUES) else DUR, txt))
    return out


def _check_wide(cues):
    from engine import cap_width
    for s, e, txt in cues: assert cap_width(txt) <= 980, txt
    return cues


CUE_T = _check_wide(_cue_ends())


def caption_at(t):
    for s, e, txt in CUE_T:
        if s <= t < e: return txt
    return None


# ================================================================= countdown (10.88 -> 20.88 s: "the next ten seconds"; the clue lands inside it)
def overlay(f, t):
    if 10.88 <= t < 21.4:
        n = max(0, 10 - int(t - 10.88))
        k = pop(u(t, 10.88, 0.3)) * (1 - ease(u(t, 21.1, 0.3)))
        cx, cy, r = 115, 250, int(68 * k)
        if r < 4: return
        d = ImageDraw.Draw(f)
        d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(23, 19, 25, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 40, 36, 255))
        frac = (t - 10.88) % 1
        d.arc((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * (1 - frac), fill=(250, 244, 230, 255), width=7)
        ui_text(f, str(n), cx, cy, int(70 * k) if k > 0.2 else 14, WHITE)
        UIBOX.pop()


# ================================================================= whip transitions, impact shake + flash
CUTS = [sh['t0'] for sh in SHOTS[1:]]
impact(13.8, 14); impact(25.87, 10); impact(37.12, 14); impact(46.08, 12); impact(50.06, 14); impact(54.64, 10)


def fx_post(frame, t):
    import numpy as np
    for b in CUTS:
        d = abs(t - b)
        if d < 0.09:
            k = int(70 * (1 - d / 0.09))
            a = np.asarray(frame.convert('RGB'), np.float32)
            acc = np.zeros_like(a)
            steps = range(-k, k + 1, max(1, k // 6))
            for s_ in steps: acc += np.roll(a, s_, axis=1)
            frame = Image.fromarray((acc / len(steps)).astype(np.uint8)).convert('RGBA')
            break
    for t0, k in SHAKES:
        if 0 <= t - t0 < 0.35:
            amp = k * math.exp(-(t - t0) * 10)
            dx, dy = amp * math.sin(t * 90), amp * math.cos(t * 70)
            m = 30
            frame = frame.crop((m + dx, m + dy, W - m + dx, H - m + dy)).resize((W, H), Image.BICUBIC)
    for t0 in FLASH:
        if 0 <= t - t0 < 0.15:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - (t - t0) / 0.15))))
            frame = frame.copy(); frame.alpha_composite(fl)
    return frame


# ================================================================= frame
def shot_at(t):
    for sh in SHOTS:
        if sh['t0'] <= t < sh['t1']: return sh
    return SHOTS[-1]


import os as _os
IG_LIFT = max(0, 1560 - int(_os.environ.get('CAP_Y', 1560)))


def render_frame(t):
    sh = shot_at(t)
    cx_, cy_, z_ = sh['cam'].at(t)
    cam = clamp_cam((cx_, cy_ + IG_LIFT / z_, z_), sh['world'])  # IG cut: picture moves up with the higher captions
    FACES.clear(); UIBOX.clear(); FC.clear()
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    overlay(frame, t)
    frame = fx_post(frame, t)
    txt = caption_at(t)
    frame = film_look(frame, t).convert('RGBA')
    if txt: draw_caption(frame, txt)
    return frame.convert('RGB')
