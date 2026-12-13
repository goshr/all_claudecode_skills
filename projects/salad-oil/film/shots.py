"""Shot timeline for the Portugal banknote heist (Alves dos Reis, 1925). Beats timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from props import *
from chars import C

DUR = 56.4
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


def s_dipstick2(oil=0.0):
    """Long gauge stick, 490 world px; oil = gold fraction from the bottom."""
    def f(c):
        c.rect(40, 10, 26, 950, (204, 182, 140), outline=5, tex=0.08)
        for y in range(80, 950, 70): c.ink([(40, y), (58, y)], 3)
        if oil > 0:
            c.rect(40, 960 - 950 * oil, 26, 950 * oil, (230, 178, 36), outline=5, tex=0.02)
            c.ellipse(53, 962, 12, 16, (230, 178, 36), outline=3)
    return sp(110, 980, f)


HATCH_X, HATCH_LIP = 1000, 1734   # tank_top world: hole centre x, near lip y (anything lower is inside the tank)


def dip_stick(f, cam, top_y, oil, x=HATCH_X):
    """Stick hanging straight down over the hatch; the part below the near lip is hidden inside the tank."""
    vis = max(0, min(490, HATCH_LIP - top_y))
    q = int(vis // 6) * 6
    if q <= 0: return
    o = round(oil, 2)
    def b():
        full = s_dipstick2(o)
        return full.crop((0, 0, full.width, int(full.height * q / 490)))
    put_sprite(f, f'dip2_{q}_{int(o * 100)}', b, x, top_y, cam, 0.5, (0.5, 0.0))  # sprite is 980 tall -> 490 world


def s_drop():
    def f(c): c.shape([(30, 6), (48, 40), (40, 56), (20, 56), (12, 40)], (232, 180, 40), outline=4, smooth=2, tex=0)
    return sp(60, 64, f)


def s_handset():
    """Phone receiver, earpiece at the top, mouthpiece at the bottom."""
    def f(c):
        c.shape([(60, 20), (130, 20), (140, 60), (110, 90), (100, 330), (130, 360), (120, 400), (50, 400), (40, 360), (70, 330), (80, 90), (50, 60)],
                (34, 34, 38), outline=7, smooth=1, tex=0.04)
        c.ellipse(95, 45, 30, 16, (70, 70, 76), outline=4); c.ellipse(95, 375, 30, 16, (70, 70, 76), outline=4)
    return sp(190, 420, f)


def s_phone_base():
    def f(c):
        c.shape([(30, 250), (60, 120), (240, 120), (270, 250)], (34, 34, 38), outline=7, smooth=1, tex=0.04)
        c.ellipse(150, 185, 44, 44, (225, 225, 225), outline=5)
        for k in range(8):
            a = k * math.pi / 4; c.ellipse(150 + 28 * math.cos(a), 185 + 28 * math.sin(a), 6, 6, (60, 60, 64), outline=0)
        c.rect(70, 104, 160, 22, (54, 54, 60), outline=5)
    return sp(300, 270, f)


# 1 -- You'd swear these tanks were full of oil ------------------------------------------------------------------
LOOPCAM = (1300, 1250, 0.78)


@shot(0.0, 3.10, 'tank_farm', [(0.0, *LOOPCAM), (3.10, 1300, 1290, 0.9)])
def o01(f, t, cam):
    for i, (x, t0) in enumerate(((930, 1.72), (1570, 1.95), (2210, 2.2))):
        if t > t0:
            sx, sy = world_to_screen(cam, x, 1150)
            put_ui(f, 'chk', s_check, sx, sy, s=0.9 * pop(u(t, t0, 0.25)))
    for i in range(6):  # gold glints rolling over the tanks
        ph = (t * 0.6 + i / 6) % 1
        sx, sy = world_to_screen(cam, 200 + 2200 * ph, 1000 + 200 * math.sin(i))
        put_ui(f, 'spark', s_sparkle, sx, sy, s=0.6 * math.sin(math.pi * ph), alpha=0.8, clamp=False)


# 2 -- Inspectors did too --------------------------------------------------------------------------------------
@shot(3.10, 4.50, 'tank_top', [(3.10, 1000, 1230, 1.0), (4.50, 1000, 1215, 1.08)])
def o02(f, t, cam):
    up = ease_out(u(t, 3.25, 0.3))
    put_actor(f, A('insp'), P(t, 72, 'happy', look=(0, 0), arms={'l': (-30, 148), 'r': (60 + 40 * up, 120 - 290 * up)},
                              holds=[FIST(('r',))] if up > 0.5 else None), 760, 1740, cam, 1.1)
    if t > 3.5:
        sx, sy = world_to_screen(cam, 1250, 1000)
        put_ui(f, 'chk', s_check, sx, sy, s=1.1 * pop(u(t, 3.5, 0.25)))


FIST = lambda sides: dict(fn=lambda *a: None, sides=sides)


# 3 -- So how did they lose $150 million? -----------------------------------------------------------------------
@shot(4.50, 8.36, 'tank_farm', [(4.50, 1000, 1400, 0.95), (8.36, 1000, 1390, 1.06)])
def o03(f, t, cam):
    shock = t > 5.4
    put_actor(f, A('banker'), P(t, 73, 'shock' if shock else 'doubt', look=(0, -0.3 if shock else 0),
                                arms={'l': (-110, -120), 'r': (110, -120)} if shock else {'l': (-60, 60), 'r': (60, 60)}), 820, 2060, cam, 1.05)
    put_actor(f, A('insp'), P(t, 72, 'worried' if shock else 'neutral', face=-1, look=(-0.4, 0), arms={'l': (-60, 40), 'r': (40, 148)}), 1250, 2060, cam, 1.0)
    if t > 5.5:
        k = ease_out(u(t, 5.55, 0.9))
        ui_text(f, '${:,}'.format(int(150 * k) * 1000000), W / 2, 330, 120, RED, s=pop(u(t, 5.5, 0.25)))
    if t > 6.7: put_ui(f, 'q', s_question, W / 2, 560, s=0.9 * pop(u(t, 6.7, 0.25)), angle=8 * math.sin(t * 3))


# 4 -- New Jersey, 1963 ------------------------------------------------------------------------------------------
@shot(8.36, 10.60, 'tank_farm', [(8.36, 700, 1150, 0.8), (10.60, 1500, 1170, 0.84)])
def o04(f, t, cam):
    k = ease_out(u(t, 8.46, 0.35))
    put_ui(f, 'b_nj', s_banner('NEW JERSEY, 1963', 820), W / 2, -140 + 470 * k, s=1.0, angle=2 * (1 - k))
    sx, sy = world_to_screen(cam, 1300, 960)
    if t > 9.2: ui_text(f, 'NEW YORK', sx, sy, 50, WHITE, s=pop(u(t, 9.2, 0.25)))


# 5 -- Tino De Angelis ran a salad oil empire -------------------------------------------------------------------------
@shot(10.60, 13.86, 'tank_farm', [(10.60, 1300, 1390, 1.0), (13.86, 1300, 1370, 1.1)])
def o05(f, t, cam):
    d = 300 * ease(u(t, 10.6, 1.0))
    wide = ease_out(u(t, 12.2, 0.35))
    if t < 11.6:
        pose = P(t, 71, 'smug', **walk_pose(d, 1.05))
    else:
        pose = P(t, 71, 'grin', look=(0, 0), arms={'l': (-40 - 90 * wide, 140 - 230 * wide), 'r': (40 + 90 * wide, 140 - 230 * wide)})
    put_actor(f, A('tino'), pose, 1000 + d, 2080, cam, 1.1)
    k = ease_out(u(t, 10.7, 0.35))
    put_ui(f, 'b_tino', s_banner('TINO DE ANGELIS', 820), W / 2, -140 + 470 * k, s=1.0)
    for i in range(5):  # salad oil bottles pop in a row
        t0 = 12.3 + i * 0.12
        if t > t0: put_ui(f, 'bottle', s_oil_bottle, 160 + 190 * i, 620, s=0.6 * pop(u(t, t0, 0.25)))


# 6 -- Banks lent him millions against the oil in these tanks ---------------------------------------------------------
@shot(13.86, 16.74, 'ny_bank', [(13.86, 1000, 1290, 1.02), (16.74, 1000, 1270, 1.12)])
def o06(f, t, cam):
    BX, TX, Y, MX, MY = 1230, 780, 1990, 1005, 1590
    out = ease(u(t, 14.0, 0.45))           # banker holds the bag out
    take = ease(u(t, 14.3, 0.35))          # Tino reaches for it
    swap = t > 14.62                       # both fists on the neck, then it changes hands
    back = ease(u(t, 14.72, 0.45))
    bh = _lp((1105, 1700), (MX + 18, MY), out * (1 - back))
    bp = arm_to('banker', P(t, 73, 'neutral' if not swap else 'worried', face=-1, look=(-0.4, 0.2)), BX, Y, cam, 1.08, {'l': bh})
    bp['holds'] = [FIST(('l',))] if swap else [grip('bag', s_moneybag, cam, 0.8, 'l', anchor=(0.64, 0.12))]
    put_actor(f, A('banker'), bp, BX, Y, cam, 1.08)
    th = _lp((930, 1700), (MX - 18, MY), take) if not swap else _lp((MX - 18, MY), (905, 1610), back)
    tp = arm_to('tino', P(t, 71, 'grin' if swap else 'smug', look=(0.5, 0)), TX, Y, cam, 1.1, {'r': th})
    tp['holds'] = [grip('bag', s_moneybag, cam, 0.8, 'r', anchor=(0.36, 0.12))] if swap else ([FIST(('r',))] if take > 0.9 else None)
    put_actor(f, A('tino'), tp, TX, Y, cam, 1.1)
    if t > 14.3: ui_text(f, 'MILLIONS', W / 2, 330, 120, GOLD, s=pop(u(t, 14.3, 0.25)))


# 7 -- American Express vouched for every drop -----------------------------------------------------------------------
@shot(16.74, 19.52, 'amex_office', [(16.74, 820, 1330, 1.05), (19.52, 800, 1320, 1.15)])
def o07(f, t, cam):
    CX, CY, U, PX, PY = 760, 1720, 1.05, 760, 1450   # she stands behind the counter (desk top ~1560)
    paper = ease_out(u(t, 17.1, 0.4))                      # lifts the warehouse receipt onto the counter
    pre = ease(u(t, 17.3, 0.35))                           # picks up the rubber stamp
    lift = ease(u(t, 17.7, 0.45)) * (1 - ease_in(u(t, 18.56, 0.18)))   # raised, slammed down at 18.74
    away = ease(u(t, 18.95, 0.35))                         # lifts it off so the red mark shows
    hit = (PX + 10, PY - 90)                               # stamp face lands on the paper centre
    rh = _lp(_lp(_lp((860, 1610), hit, pre), (850, 1220), lift), (930, 1290), away)
    lh = _lp((690, 1610), (PX - 70, PY + 70), paper)
    pose = arm_to('clerk', P(t, 74, 'happy' if t > 18.9 else 'neutral', look=(0, 0.7)), CX, CY, cam, U, {'l': lh, 'r': rh})
    pose['holds'] = [grip('receipt', s_receipt, cam, 0.45, 'l', anchor=(0.11, 0.81)),
                     grip('rstamp', s_rubber_stamp, cam, 0.75, 'r', anchor=(0.5, 0.25))]
    put_actor(f, A('clerk'), pose, CX, CY, cam, U)
    if t > 18.74:
        k = pop(u(t, 18.74, 0.16))
        put_sprite(f, 'cert', s_certified, PX + 4, PY + 14, cam, 0.34 * (1.5 - 0.5 * k), angle=-8, alpha=min(1, u(t, 18.74, 0.06)))
    shake = 8 * math.sin(t * 80) * math.exp(-(t - 18.74) * 12) if t > 18.74 else 0
    put_sprite(f, 'desk_f', s_desk_front(1000), 760 + shake, 1990, cam, 1.0, (0.5, 1.0))
    if t > 16.84: ui_text(f, 'AMERICAN EXPRESS', W / 2, 300, 92, BLUE, s=pop(u(t, 16.84, 0.25)))


# 8 -- Inspectors climbed up, dipped a stick, dripping with oil, every time -------------------------------------------------
@shot(19.52, 24.24, 'tank_top', [(19.52, 930, 1420, 1.12), (24.24, 960, 1400, 1.22)])
def o08(f, t, cam):
    IX, IY, U = 790, 1720, 1.1
    walk = ease(u(t, 19.52, 0.78)); x = IX - 190 * (1 - walk)
    over = ease(u(t, 20.3, 0.5))     # carries the stick over the open hatch
    dip = ease(u(t, 20.85, 0.5))     # lowers it straight down into the tank
    up = ease(u(t, 21.45, 0.45))     # pulls it back out
    hy = 1250 * (1 - over) + 1180 * over + 220 * dip - 200 * up
    hx = (x + 190) * (1 - over) + HATCH_X * over
    oil = 0.24 if t > 21.45 else 0.0   # only the part that went below the lip comes out gold
    dip_stick(f, cam, hy - 40, oil, hx)
    if t > 21.9:  # oil dripping off the tip back into the hatch
        bot = hy - 40 + 488
        for k in range(3):
            ph = ((t - 21.9) / 0.6 + k / 3) % 1
            y = bot + ph * (1712 - bot)
            if y < 1705: put_sprite(f, 'drop', s_drop, HATCH_X, y, cam, 0.5)
    if t < 20.3:
        pose = P(t, 72, 'neutral', **walk_pose(190 * walk, U))
    else:
        pose = P(t, 72, 'happy' if t > 21.95 else 'neutral', look=(0.6, 0.7) if t < 21.9 else (0.6, 0.1), lean=-9 * over * (1 - up))
    pose = arm_to('insp', pose, x, IY, cam, U, {'r': (hx, hy)})
    pose['holds'] = [FIST(('r',))]
    put_actor(f, A('insp'), pose, x, IY, cam, U)
    for i, t0 in enumerate((22.6, 23.0, 23.44)):
        if t > t0: put_ui(f, 'chk', s_check, 620 + 140 * i, 420, s=0.85 * pop(u(t, t0, 0.22)))


# 9 -- So the loans got bigger --------------------------------------------------------------------------------------
@shot(24.24, 25.96, 'ny_bank', [(24.24, 1000, 1300, 1.0), (25.96, 1000, 1310, 0.95)])
def o09(f, t, cam):
    n = 2 + int(10 * ease(u(t, 24.3, 1.4)))
    for k in range(n):
        put_sprite(f, 'bag', s_moneybag, 980 + (k % 3 - 1) * 150, 2000 - (k // 3) * 140, cam, 0.5)
    put_actor(f, A('tino'), P(t, 71, 'grin', look=(0.4, 0), arms={'l': (-90, -80), 'r': (90, -80)}), 660, 2060, cam, 1.08)
    put_actor(f, A('banker'), P(t, 73, 'worried', face=-1, look=(-0.5, 0)), 1330, 2060, cam, 1.04)


# 10a -- Then oil prices crashed ------------------------------------------------------------------------------------
PRICE = [(0, 0.55), (0.12, 0.6), (0.25, 0.58), (0.38, 0.66), (0.5, 0.7), (0.58, 0.68), (0.68, 0.3), (0.8, 0.2), (1.0, 0.08)]


def chart_line(f, cam, prog, pts, col):
    xs = []
    for i in range(len(pts) - 1):
        (a, va), (b, vb) = pts[i], pts[i + 1]
        if a > prog: break
        e = min(b, prog); vv = va + (vb - va) * (e - a) / (b - a)
        xs.append(((240 + 1020 * a, 1800 - 1300 * va), (240 + 1020 * e, 1800 - 1300 * vv)))
    from PIL import ImageDraw
    d = ImageDraw.Draw(f)
    for (x0, y0), (x1, y1) in xs:
        p0, p1 = world_to_screen(cam, x0, y0), world_to_screen(cam, x1, y1)
        d.line([p0, p1], fill=(20, 16, 16), width=int(22 * cam[2])); d.line([p0, p1], fill=col, width=int(12 * cam[2]))
    return world_to_screen(cam, *xs[-1][1]) if xs else None


@shot(25.96, 27.96, 'chart', [(25.96, 750, 1150, 0.9), (27.96, 780, 1200, 0.98)])
def o10a(f, t, cam):
    prog = 0.6 * ease(u(t, 26.0, 0.8)) + 0.4 * ease_in(u(t, 26.85, 0.55))
    tip = chart_line(f, cam, prog, PRICE, RED if t > 26.85 else GREEN)
    if tip: put_ui(f, 'dot', s_coin, tip[0], tip[1], s=0.35, clamp=False)
    ui_text(f, 'SOYBEAN OIL PRICE', W / 2, 300, 72, WHITE, s=pop(u(t, 26.0, 0.25)))
    if t > 26.94: ui_text(f, 'CRASH', W / 2, 1300, 140, RED, s=pop(u(t, 26.94, 0.25)))


# 10b -- and Tino couldn't pay ------------------------------------------------------------------------------------
@shot(27.96, 29.36, 'ny_bank', [(27.96, 1000, 1290, 1.05), (29.36, 960, 1270, 1.14)])
def o10b(f, t, cam):
    pockets = ease_out(u(t, 28.3, 0.3))
    put_actor(f, A('tino'), P(t, 71, 'worried', look=(0.4, -0.2), arms={'l': (-60 - 60 * pockets, 148 - 60 * pockets), 'r': (60 + 60 * pockets, 148 - 60 * pockets)}), 760, 2000, cam, 1.1)
    put_actor(f, A('banker'), P(t, 73, 'angry', face=-1, look=(-0.5, 0), arms={'l': (-120, -40), 'r': (30, 148)}), 1230, 2000, cam, 1.06)
    if t > 28.72: ui_text(f, '$0', W / 2, 340, 150, RED, s=pop(u(t, 28.72, 0.25)))


# 11 -- The lenders came for their oil. They opened the tanks... ---------------------------------------------------------
VALVE = (560, 1600)


def valve_spoke(turn, R=50):
    """World point of the spoke end nearest 3 o'clock; the hand regrips as the wheel turns."""
    a = -200 * turn
    ph = min((a + 90 * k for k in range(-4, 5)), key=lambda v: abs(v))
    return VALVE[0] + R * math.cos(math.radians(ph)), VALVE[1] - R * math.sin(math.radians(ph))


@shot(29.36, 33.04, 'tank_base', [(29.36, 900, 1300, 0.95), (31.20, 880, 1310, 0.98), (33.04, 870, 1320, 1.0)])
def o11(f, t, cam):
    for i, (name, seed, x1, y, un) in enumerate((('lender_b', 77, 1035, 1965, 0.95), ('banker', 73, 1215, 2040, 1.0))):
        d = 500 * ease(u(t, 29.36 + i * 0.12, 1.3))
        x = x1 + 500 - d
        pose = P(t, seed, 'angry', **walk_pose(d, un, -1)) if d < 499 else P(t, seed, 'angry', face=-1, look=(-0.6, 0))
        put_actor(f, A(name), pose, x, y, cam, un)
    turn = ease(u(t, 31.3, 1.5))
    grab = ease(u(t, 31.0, 0.3))
    put_sprite(f, 'valve', s_valve, *VALVE, cam, 0.9, angle=-200 * turn)
    hl = _lp((700, 1790), valve_spoke(turn), grab)
    pose = arm_to('lender_a', P(t, 76, 'neutral' if t < 31.3 else 'doubt', face=-1, look=(-0.6, -0.2)), 830, 2000, cam, 1.08, {'l': hl})
    pose['holds'] = [FIST(('l',))] if grab > 0.6 else None
    put_actor(f, A('lender_a'), pose, 830, 2000, cam, 1.08)


# 12 -- and found water --------------------------------------------------------------------------------------------
impact(33.14, 24)
impact(18.74, 10)


@shot(33.04, 34.96, 'tank_base', [(33.04, 870, 1320, 1.0), (33.20, 870, 1300, 0.97), (34.96, 870, 1300, 0.95)])
def o12(f, t, cam):
    for i, (name, seed, x, y, un) in enumerate((('lender_b', 77, 1035, 1965, 0.95), ('banker', 73, 1215, 2040, 1.0))):
        put_actor(f, A(name), P(t, seed, 'shock', face=-1, look=(-0.6, 0), arms={'l': (-110, -140), 'r': (110, -140)}), x, y, cam, un)
    put_sprite(f, 'valve', s_valve, *VALVE, cam, 0.9, angle=-200)
    if t > 33.12:
        k = ease_out(u(t, 33.12, 0.25))
        for j in range(3):
            put_sprite(f, f'splash', s_splash, 540 - 60 * j, 1720, cam, (0.9 + 0.25 * j) * k, (0.5, 0.85), angle=(-14 + 14 * j) + 4 * math.sin(t * 20 + j))
    put_actor(f, A('lender_a'), P(t, 76, 'shock', face=1, look=(0.6, -0.2), arms={'l': (-120, -150), 'r': (120, -150)}), 830, 2010, cam, 1.08)
    if t > 33.36: ui_text(f, 'WATER', W / 2, 340, 170, BLUE, s=pop(u(t, 33.36, 0.25)))


# 13 -- Oil floats on water. Most tanks held water, thin layer of oil on top. That's all the stick ever touched. -------------------
@shot(34.96, 42.10, 'blueprint', [(34.96, 750, 1100, 1.0), (42.10, 750, 1080, 1.06)])
def o13(f, t, cam):
    gk = pop(u(t, 35.0, 0.3)) * (1 - ease(u(t, 36.5, 0.3)))
    if gk > 0.01: put_ui(f, 'glass', s_glass, W / 2, 900, s=1.5 * gk)
    if t > 35.14 and t < 36.7:
        ui_text(f, 'OIL', W / 2 + 330, 760, 80, GOLD, s=pop(u(t, 35.14, 0.25)))
        ui_text(f, 'WATER', W / 2 + 330, 1000, 80, BLUE, s=pop(u(t, 35.7, 0.25)))
    if t > 36.6:
        fill = ease(u(t, 36.7, 1.2))
        q = int(fill * 20)
        put_ui(f, f'tcut_{q}', lambda: s_tank_cut(q / 20, 0.08), W / 2, 960, s=1.3 * pop(u(t, 36.6, 0.3)))
        if t > 37.62: ui_text(f, 'WATER', W / 2, 1200, 110, BLUE, s=pop(u(t, 37.62, 0.25)))
        if t > 38.44:
            ui_text(f, 'THIN LAYER OF OIL', W / 2, 300, 76, GOLD, s=pop(u(t, 38.44, 0.25)))
            from PIL import ImageDraw
            d = ImageDraw.Draw(f)
            d.line([(W / 2, 350), (W / 2, 470)], fill=GOLD, width=10)
    if t > 40.4:  # the stick dips: it only ever touches the oil band
        dip = ease(u(t, 40.5, 0.6)) * (1 - ease(u(t, 41.4, 0.5)))
        q = 4 if t > 41.0 else 0
        put_ui(f, f'stk{q}', lambda: s_dipstick(0.12 if q else 0), W / 2 + 120, -670 + 680 * dip, s=1.0, anchor=(0.5, 0.0), clamp=False)  # tip stops inside the oil band (~y 800)
        if t > 41.26: ui_text(f, 'ONLY THE TOP', W / 2, 1420, 74, WHITE, s=pop(u(t, 41.26, 0.25)))


# 14 -- Over $150 million of oil had never existed -----------------------------------------------------------------
@shot(42.10, 46.40, 'tank_farm', [(42.10, 1300, 1150, 0.78), (46.40, 1300, 1190, 0.86)])
def o14(f, t, cam):
    if t > 42.4:
        k = ease_out(u(t, 42.5, 1.0))
        ui_text(f, '${:,}'.format(int(150 * k) * 1000000), W / 2, 560, 120, GOLD, s=pop(u(t, 42.4, 0.25)))
    if t > 44.6:
        ui_text(f, 'NEVER EXISTED', W / 2, 760, 110, RED, s=pop(u(t, 44.74, 0.25)) if t > 44.74 else 0)
        put_ui(f, 'crack', s_crack, W / 2, 560, s=1.6 * pop(u(t, 45.1, 0.15)), clamp=False) if t > 45.1 else None


impact(45.12, 10)


# 15 -- A Wall Street firm collapsed ---------------------------------------------------------------------------------
impact(47.55, 20)


@shot(46.40, 48.40, 'wall_street', [(46.40, 1500, 1300, 0.96), (48.40, 1450, 1320, 1.06)])
def o15(f, t, cam):
    fall = ease_in(u(t, 47.1, 0.45))
    put_sprite(f, 'signfall', s_sign_fall, 1690, 1436 + 520 * fall, cam, 1.0 / 1.0 * 1.0, angle=-14 * fall)
    for i, (name, seed, x) in enumerate((('lender_b', 77, 1250), ('lender_c', 78, 1720))):
        sh = t > 47.4
        put_actor(f, A(name), P(t, seed, 'shock' if sh else 'worried', face=1 if i == 0 else -1, look=(0, -0.5 if sh else 0),
                                arms={'l': (-110, -150), 'r': (110, -150)} if sh else {'l': (-60, 60), 'r': (60, 60)}), x, 2060, cam, 1.0)
    if t > 46.7: ui_text(f, 'WALL STREET', W / 2, 330, 100, WHITE, s=pop(u(t, 46.7, 0.25)))
    if t > 47.5: ui_text(f, 'COLLAPSED', W / 2, 470, 110, RED, s=pop(u(t, 47.5, 0.25)))


# 16 -- American Express stock crashed by a third --------------------------------------------------------------------
AXP = [(0, 0.8), (0.2, 0.82), (0.4, 0.78), (0.55, 0.8), (0.75, 0.6), (1.0, 0.52)]


@shot(48.40, 51.06, 'chart', [(48.40, 750, 1100, 0.9), (51.06, 760, 1150, 0.98)])
def o16(f, t, cam):
    prog = ease(u(t, 48.5, 1.8))
    tip = chart_line(f, cam, prog, AXP, RED if prog > 0.55 else WHITE)
    if tip: put_ui(f, 'dot', s_coin, tip[0], tip[1], s=0.35, clamp=False)
    ui_text(f, 'AMERICAN EXPRESS', W / 2, 300, 84, BLUE, s=pop(u(t, 48.5, 0.25)))
    ui_text(f, 'STOCK', W / 2, 410, 70, WHITE, s=pop(u(t, 48.7, 0.25)) if t > 48.7 else 0)
    if t > 50.1: ui_text(f, '-33%', W / 2, 1250, 190, RED, s=pop(u(t, 50.1, 0.25)))


# 17 -- And one young investor bought the crash. Warren Buffett ------------------------------------------------------------
@shot(51.06, 54.90, 'omaha_office', [(51.06, 900, 1300, 1.02), (54.90, 900, 1260, 1.16)])
def o17(f, t, cam):
    BX, BY, U, BASE = 900, 1880, 1.08, (1150, 1778)
    pick = ease(u(t, 51.55, 0.3))    # hand to the receiver on the desk
    call = ease(u(t, 51.85, 0.45))   # receiver up to his ear
    rh = _lp(_lp((1000, 1630), (1150, 1675), pick), (1100, 1362), call)   # beside the cheek, clear of the big head
    held = pick > 0.95
    pose = arm_to('buffett', P(t, 75, 'smile' if t < 52.7 else 'smug', look=(0.2, 0)), BX, BY, cam, U, {'r': rh})
    if held: pose['holds'] = [grip('hset', s_handset, cam, 0.36, 'r', anchor=(0.5, 0.5), angle=round(90 * (1 - call) / 6) * 6)]
    put_actor(f, A('buffett'), pose, BX, BY, cam, U)
    put_sprite(f, 'desk_f', s_desk_front(1000), 900, 1990, cam, 1.0, (0.5, 1.0))
    put_sprite(f, 'pbase', s_phone_base, *BASE, cam, 0.6, (0.5, 1.0))
    if not held: put_sprite(f, 'hset_lie', lambda: s_handset().rotate(90, expand=True), BASE[0], BASE[1] - 108, cam, 0.36)
    else:   # coiled cord from the receiver down to the base
        a0 = world_to_screen(cam, rh[0], rh[1] + 40 * (1 - call) + 40 * call)
        a1 = world_to_screen(cam, BASE[0] - 40, BASE[1] - 40)
        pts = []
        for i in range(41):
            k = i / 40
            x = a0[0] + (a1[0] - a0[0]) * k + 7 * cam[2] * math.sin(k * 60)
            y = a0[1] + (a1[1] - a0[1]) * k + 60 * cam[2] * math.sin(k * math.pi)
            pts.append((x, y))
        ImageDraw.Draw(f).line(pts, fill=(30, 30, 34, 255), width=max(2, int(5 * cam[2])))
    if t > 52.2: ui_text(f, 'BUY', W / 2, 340, 150, GREEN, s=pop(u(t, 52.2, 0.25)))
    if t > 53.7:
        k = ease_out(u(t, 53.7, 0.35))
        put_ui(f, 'b_wb', s_banner('WARREN BUFFETT', 820, (40, 110, 70)), W / 2, 1380 - 60 * k, s=1.0 * k)


# 18 -- Would you have caught him? (loops back into shot 1) ------------------------------------------------------------
@shot(54.90, DUR, 'tank_farm', [(54.90, 1300, 1290, 0.9), (DUR, *LOOPCAM)])
def o18(f, t, cam):
    put_ui(f, 'q', s_question, W / 2, 520, s=2.0 * pop(u(t, 55.0, 0.25)) * (1 - ease(u(t, DUR - 0.35, 0.3))), angle=8 * math.sin(t * 3))


# ================================================================= captions
CUES = [(0.00, "You'd swear these tanks"), (1.42, "were full of oil."), (3.20, "Inspectors did too."), (4.54, "So how did they lose"),
        (5.50, "$150 million?"), (8.46, "New Jersey, 1963."), (10.78, "Tino De Angelis"), (11.54, "ran a salad oil empire."),
        (13.98, "Banks lent him millions"), (14.80, "against the oil in these tanks."), (16.80, "American Express"),
        (17.60, "vouched for every drop."), (19.62, "Inspectors climbed up,"), (20.88, "dipped a stick,"), (21.78, "dripping with oil"),
        (22.60, "every time."), (24.32, "So the loans got bigger."), (26.02, "Then oil prices crashed"), (27.42, "and Tino couldn't pay."),
        (29.44, "The lenders came for their oil."), (31.30, "They opened the tanks"), (33.05, "and found water."),
        (35.14, "Oil floats on water."), (36.76, "Most tanks held water"), (38.02, "with a thin layer of oil on top."),
        (40.44, "That's all the stick ever touched."), (42.28, "Over $150 million of oil"), (44.74, "had never existed."),
        (46.58, "A Wall Street firm collapsed."), (48.52, "American Express stock"), (49.44, "crashed by a third."),
        (51.16, "And one young investor"), (52.16, "bought the crash."), (53.70, "Warren Buffett."), (55.00, "Would you have caught him?")]


def _cue_ends():
    import json, os
    words = json.load(open(os.path.join(os.path.dirname(__file__), 'words.json')))['words']
    out = []
    for i, (s, txt) in enumerate(CUES):
        nxt = CUES[i + 1][0] if i + 1 < len(CUES) else DUR
        last = max([w['end'] for w in words if s - 0.05 <= w['start'] < nxt - 0.05] or [s + 0.8])
        out.append((s, min(nxt, last + 0.45) if i + 1 < len(CUES) else DUR - 0.2, txt))
    return out


def _split_wide(cues):
    import json, os
    from engine import cap_width
    words = json.load(open(os.path.join(os.path.dirname(__file__), 'words.json')))['words']
    out = []
    for s, e, txt in cues:
        if cap_width(txt) <= 948:
            out.append((s, e, txt)); continue
        parts = txt.split()
        mid = len(parts) // 2
        a, b = ' '.join(parts[:mid]), ' '.join(parts[mid:])
        ws = [w for w in words if s - 0.05 <= w['start'] < e]
        tm = ws[min(mid, len(ws) - 1)]['start'] if len(ws) >= len(parts) else (s + e) / 2
        out += [(s, tm, a), (tm, e, b)]
    return out


CUE_T = _split_wide(_cue_ends())


def caption_at(t):
    for s, e, txt in CUE_T:
        if s <= t < e: return txt
    return None


# ================================================================= whip transitions, impact shake + flash
CUTS = [sh['t0'] for sh in SHOTS[1:]]


def fx_post(frame, t):
    import numpy as np
    for b in CUTS:  # whip: horizontal motion blur either side of every cut (animation-skills style)
        d = abs(t - b)
        if d < 0.09:
            k = int(70 * (1 - d / 0.09))
            a = np.asarray(frame.convert('RGB'), np.float32)
            acc = np.zeros_like(a)
            for s_ in range(-k, k + 1, max(1, k // 6)):
                acc += np.roll(a, s_, axis=1)
            n = len(range(-k, k + 1, max(1, k // 6)))
            frame = Image.fromarray((acc / n).astype(np.uint8)).convert('RGBA')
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
def render_frame(t):
    for sh in SHOTS:
        if sh['t0'] <= t < sh['t1'] or (sh is SHOTS[-1] and t >= sh['t0']): break
    cam = clamp_cam(sh['cam'].at(t), sh['world'])
    FACES.clear(); UIBOX.clear()
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    frame = fx_post(frame, t)
    txt = caption_at(t)
    frame = film_look(frame, t).convert('RGBA')
    if txt: draw_caption(frame, txt)  # captions stay crisp, after the film pass
    return frame.convert('RGB')
