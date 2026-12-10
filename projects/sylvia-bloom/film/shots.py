"""Shot timeline for 'A Secretary Secretly Made $9 Million'. Every beat is timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from props import *
from chars import C

DUR = 41.5
TAU = 2 * math.pi
_actors = {}


def A(name):
    if name not in _actors: _actors[name] = Actor(C[name])
    return _actors[name]


_worlds = {}


def WORLD(name):
    if name not in _worlds: _worlds[name] = cached_world(name, WORLDS[name])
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
def put_ui(frame, key, builder, sx, sy, s=1.0, alpha=1.0, angle=0, anchor=(0.5, 0.5)):
    """Sprite (2 px per unit) drawn at screen (sx,sy); s = screen px per sprite unit."""
    if s <= 0.01 or alpha <= 0.01: return
    im = sprite(key, builder)
    img = im.resize((max(1, int(im.width * s / 2)), max(1, int(im.height * s / 2))), Image.LANCZOS)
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
    if s != 1.0:
        if s <= 0.01: return
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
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


# Sprites for this film
ORDER = s_note('BUY ORDER', 300, (250, 246, 236), 34)
BOSS_ORDER = s_note("BOSS'S ORDER", 460, (250, 236, 130), 44)
SYL_ORDER = s_note("SYLVIA'S ORDER", 460, (200, 230, 200), 44)
STMT = s_certificate('BROKERAGE', 'STATEMENT')
BANKBOOK = s_note('BANK', 170, (130, 170, 210), 34)
STOCK = s_certificate('STOCK', 'SHARES')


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
    return dict(fn=fn)


def desk_order(f, t, cam, glow_t=None):
    if glow_t is not None and t > glow_t:
        for i in range(3):
            ph = (t * 1.1 + i / 3) % 1
            put_sprite(f, 'spark', s_sparkle, 520 + 80 * (i - 1), 1300 - 90 * ph, cam, 1.0 * math.sin(ph * math.pi))
    put_sprite(f, 'order', ORDER, 520, 1372, cam, 0.9, angle=-6)


def boss_desk(f, t, cam, expr='neutral', arms=None):
    lp = P(t, 11, expr, hidden_legs=True, face=-1, look=(-0.4, 0.3), arms=arms or {'l': (-30, 148), 'r': (30, 148)})
    lh = put_actor(f, A('boss'), lp, 1040, 1640, cam, 0.95)
    put_sprite(f, 'desk1100', s_desk_front(1000), 1040, 1820, cam, 1.0, (0.5, 1.0))
    return lh


def syl_typing(f, t, cam, who='syl_old', expr='smile', x=1080, un=0.85):
    tp = math.sin(t * 22)
    gp = P(t, 8, expr, legs='sit', hidden_legs=True, arms={'l': (-50, 90 + 8 * tp), 'r': (50, 90 - 8 * tp)}, look=(0, 0.5))
    put_actor(f, A(who), gp, x, 1450, cam, un)
    put_sprite(f, 'tw', s_typewriter, x, 1350, cam, 0.6, (0.5, 1.0))
    put_sprite(f, 'desk900', s_desk_front(900), x, 1800, cam, 1.0, (0.5, 1.0))
    put_sprite(f, 'nameplate', s_note('SECRETARY', 300, (236, 214, 150), 30), x, 1500, cam, 0.9)


def count_up(f, t, t0, val, y=330):
    k = ease_out(u(t, t0 + 0.08, 0.85))
    ui_text(f, '${:,}'.format(int(val * k / 1000) * 1000), W / 2, y, 120, s=pop(u(t, t0, 0.25)))


# 1 -- secretary at her typewriter: $9 million ------------------------------------------------
@shot(0.0, 3.04, 'lawfirm_night', [(0.0, 1080, 1180, 1.0), (3.04, 1080, 1160, 1.18)])
def s01(f, t, cam):
    syl_typing(f, t, cam, expr='smile' if t < 1.8 else 'smug')
    if t > 1.30: count_up(f, t, 1.30, 9_000_000)


# 2 -- the boss's desk: the secret ---------------------------------------------------------
@shot(3.04, 6.98, 'lawyer_desk', [(3.04, 780, 1200, 1.0), (5.0, 760, 1260, 1.12), (6.98, 760, 1270, 1.18)])
def s02(f, t, cam):
    boss_desk(f, t, cam, 'neutral')
    desk_order(f, t, cam, glow_t=3.16)
    if t > 5.06:
        ui_text(f, '67 YEARS', W / 2, 330, 140, s=pop(u(t, 5.06, 0.3)))


# 3 -- meet Sylvia ------------------------------------------------------------------------
@shot(6.98, 9.76, 'nyc_street', [(6.98, 850, 1250, 0.95), (9.76, 850, 1330, 1.1)])
def s03(f, t, cam):
    wave = math.sin((t - 6.98) * 9)
    pose = P(t, 4, 'happy' if t > 7.2 else 'smile', arms={'r': (90 + 18 * wave, -150), 'l': (-30, 148)}, tilt=4 * wave)
    put_actor(f, A('syl_old'), pose, 850, 1920, cam, 1.0)
    k = ease_out(u(t, 7.0, 0.35))
    put_ui(f, 'b_syl', s_banner('SYLVIA BLOOM', 760), W / 2, -120 + 520 * k, s=1.0, angle=2 * (1 - k))
    if t > 7.6: ui_text(f, 'LEGAL SECRETARY  -  NEW YORK', W / 2, 500, 40, (250, 244, 230), alpha=u(t, 7.6, 0.3))


# 4 -- the subway, into her 90s ---------------------------------------------------------------
@shot(9.76, 11.82, 'subway', [(9.76, 1300, 1150, 1.15), (11.82, 1340, 1150, 1.22)])
def s04(f, t, cam):
    sway = 3 * math.sin(t * 2.4)
    gp = P(t, 0, 'smile', arms={'r': (105, -60), 'l': (-40, 140)}, tilt=sway, look=(0.3, 0),
           holds=[grip('bag', s_grocery, cam, 0.75, 'l', anchor=(0.5, 0.18))])
    put_actor(f, A('syl_old'), gp, 1370, 1740, cam, 1.0)
    if t > 10.88:
        ui_text(f, 'INTO HER 90s', W / 2, 330, 120, (250, 244, 230), s=pop(u(t, 10.88, 0.3)))


# 5 -- nobody suspected a thing ------------------------------------------------------------
@shot(11.82, 12.94, 'lawfirm', [(11.82, 880, 1150, 1.0), (12.94, 900, 1150, 1.06)])
def s05(f, t, cam):
    syl_typing(f, t, cam, expr='smug', x=1300, un=0.75)
    for name, x0, s in (('cow_f', 360, 33), ('cow_m', 620, 17)):
        x = x0 + 90 * (t - 11.82)
        pose = P(t, s, 'happy', talk=(11.9, 12.9), **walk_pose(90 * (t - 11.82), 0.9))
        put_actor(f, A(name), pose, x, 1740, cam, 0.9)


# 6 -- the boss's habit: he bought stocks -----------------------------------------------------
@shot(12.94, 15.02, 'ticker', [(12.94, 850, 1150, 1.0), (15.02, 880, 1180, 1.1)])
def s06(f, t, cam):
    up = t > 14.18
    bp = P(t, 11, 'grin' if up else 'smug', face=-1, look=(-0.4, -0.6), arms={'l': (-120, -160) if up else (-30, 148), 'r': (30, 148)})
    put_actor(f, A('boss'), bp, 1150, 1800, cam, 1.0)
    if up:
        for i, (x, y, a) in enumerate(((420, 1250, -8), (700, 1180, 4))):
            put_sprite(f, 'stock', STOCK, x, y, cam, 0.9 * pop(u(t, 14.18 + i * 0.12, 0.25)), angle=a)
        ui_text(f, 'BUY!', W / 2, 330, 140, (120, 220, 120), s=pop(u(t, 14.2, 0.3)))


# 7 -- who placed his orders? Sylvia, at the broker's counter -------------------------------------
@shot(15.02, 16.76, 'counter', [(15.02, 720, 1150, 1.1), (16.76, 720, 1130, 1.18)])
def s07(f, t, cam):
    reach = ease(u(t, 15.20, 0.4)) * (1 - ease(u(t, 16.0, 0.35)))
    take = ease(u(t, 15.45, 0.3)); back = ease(u(t, 15.95, 0.4))  # reach out, then pull the order up to read it
    passed = t > 15.75
    ord_ = grip('order', ORDER, cam, 0.62, 'r', anchor=(0.15, 0.5), angle=-4)
    vp = P(t + 0.3, 15, 'smile' if passed else 'neutral', face=-1, look=(-0.5, 0),
           arms={'l': (-30 - 140 * take + 300 * back, 148 - 110 * take - 90 * back), 'r': (30, 148)},
           holds=[grip('order', ORDER, cam, 0.62, 'l', anchor=(0.85 - 0.7 * back, 0.5 + 0.4 * back), angle=4 * (1 - back))] if passed else None)
    put_actor(f, A('vinnie'), vp, 880, 1720, cam, 0.95)
    put_sprite(f, 'cfront', s_counter_front, 1000, 1760, cam, 0.5, (0.5, 1.0))
    gp = P(t, 8, 'grin' if t > 16.26 else 'smile', look=(0.6, 0),
           arms={'l': (-30, 148), 'r': (40 + 150 * reach, 110 - 50 * reach)}, holds=None if passed else [ord_])
    put_actor(f, A('syl_young'), gp, 520, 1820, cam, 0.95)
    if t > 15.56:
        sx, sy = world_to_screen(cam, 520, 1820 - 702 * 0.95)
        put_ui(f, 'q', s_question, sx - 60, sy - 30, s=0.9 * pop(u(t, 15.56, 0.3)))


# 8 -- same stock, smaller, on a secretary's pay -------------------------------------------------
@shot(16.76, 20.86, 'desk_top', [(16.76, 700, 960, 1.0), (20.86, 700, 980, 1.12)])
def s08(f, t, cam):
    if t > 16.86:
        put_sprite(f, 'bo', BOSS_ORDER, 700, 700, cam, 1.3 * pop(u(t, 16.86, 0.3)), angle=-3)
    if t > 17.76:
        shrink = 1 - 0.45 * ease(u(t, 19.40, 0.5))
        put_sprite(f, 'so', SYL_ORDER, 700, 1150, cam, 1.3 * shrink * pop(u(t, 17.76, 0.3)), angle=3)
    if t > 18.36:
        ui_text(f, 'SAME STOCK', W / 2, 330, 110, (250, 244, 230), s=pop(u(t, 18.36, 0.3)), alpha=1 - u(t, 19.9, 0.2))
    if t > 20.02:
        ui_text(f, "SECRETARY'S PAY", W / 2, 330, 96, (250, 244, 230), s=pop(u(t, 20.02, 0.3)))
        for i in range(4):
            ph = (t * 0.9 + i * 0.25) % 1
            put_sprite(f, 'coin', s_coin, 560 + i * 90, 1500 - 120 * ph, cam, 0.9, alpha=math.sin(ph * math.pi))


# 9 -- not once, for decades: young Sylvia walks into old age ---------------------------------------
GK = [(20.86, 260, 1800), (21.6, 1000, 1800), (22.48, 1900, 1800)]
CALS = [(20.98, 560, '1950'), (21.42, 1100, '1975'), (21.9, 1640, '2000')]


@shot(20.86, 22.48, 'history', [(t, wpos(GK, t)[0] + 120, 1140, 1.15) for t in (20.86, 21.3, 21.7, 22.1, 22.48)])
def s09(f, t, cam):
    for t0, x, yr in CALS:
        if t > t0: put_ui(f, 'cal' + yr, s_calendar(yr), 200 + 340 * CALS.index((t0, x, yr)), 760, s=0.75 * pop(u(t, t0, 0.25)), angle=(-4, 2, -3)[CALS.index((t0, x, yr))])
    if t > 21.54:
        ui_text(f, 'FOR DECADES', W / 2, 330, 120, s=pop(u(t, 21.54, 0.3)))
    x, y, d = wpos(GK, t)
    who = 'syl_young' if x < 1150 else 'syl_old'
    put_actor(f, A(who), P(t, 8, 'smug', look=(0.4, -0.3), **walk_pose(d, 1.0)), x, y, cam, 1.0)


# 10 -- she never told her coworkers -----------------------------------------------------------
@shot(22.48, 23.78, 'breakroom', [(22.48, 850, 1150, 1.05), (23.78, 850, 1140, 1.12)])
def s10(f, t, cam):
    put_actor(f, A('cow_f'), P(t, 33, 'happy', talk=(22.5, 23.7), face=1, look=(0.5, 0)), 420, 1760, cam, 0.95)
    put_actor(f, A('cow_m'), P(t, 17, 'smile', face=-1, look=(-0.5, 0)), 720, 1760, cam, 0.95)
    gp = P(t, 8, 'sly', face=-1, look=(-0.6, 0))
    put_actor(f, A('syl_old'), gp, 1280, 1760, cam, 0.95)
    if t > 23.12:
        ui_text(f, 'NOT A WORD', W / 2, 330, 120, (250, 244, 230), s=pop(u(t, 23.12, 0.3)))


# 11 -- maybe not even her husband: Ray sits and reads ---------------------------------------
@shot(23.78, 24.92, 'livingroom', [(23.78, 760, 1100, 1.15), (24.92, 760, 1110, 1.22)])
def s11(f, t, cam):
    put_sprite(f, 'chair_ray', s_chair_side((120, 80, 56)), 470, 1730, cam, 1.25, (0.5, 1.0))
    rp = P(t, 34, 'neutral', legs='sit', face=1, arms={'l': (40, 40), 'r': (150, 40)}, look=(0.4, 0.3),
           holds=[grip('np_ray', s_newspaper('DAILY NEWS', '1990', 'x'), cam, 0.55, both=True, anchor=(0.5, 0.6), angle=-4)])
    put_actor(f, A('ray'), rp, 470, 1730, cam, 1.0)
    put_actor(f, A('syl_old'), P(t, 8, 'smug', face=-1, look=(-0.6, 0)), 1000, 1720, cam, 1.0)
    if t > 24.46:
        sx, sy = world_to_screen(cam, 500, 1730 - 560)
        put_ui(f, 'q', s_question, sx + 120, sy - 60, s=0.9 * pop(u(t, 24.46, 0.3)))


# 12 -- 2016: the empty chair -------------------------------------------------------------------
@shot(24.92, 27.06, 'night', [(24.92, 640, 1300, 1.08), (27.06, 620, 1330, 1.3)])
def s12(f, t, cam):
    put_sprite(f, 'ach_b', s_armchair_back, 620, 1800, cam, 1.15, (0.5, 1.0))
    put_sprite(f, 'ach_f', s_armchair_front, 620, 1800, cam, 1.15, (0.5, 1.0))
    put_sprite(f, 'tw', s_typewriter, 1060, 1640, cam, 0.5, (0.5, 1.0))
    if t > 25.24:
        put_sprite(f, 'cal2016', s_calendar('2016'), 640, 980, cam, 0.8 * pop(u(t, 25.24, 0.3)))


# 13 -- the niece opens the accounts: 3 brokerages, 11 banks -----------------------------------------
@shot(27.06, 30.80, 'kitchen', [(27.06, 760, 1150, 1.0), (30.8, 760, 1120, 1.1)])
def s13(f, t, cam):
    e = 'wow' if t > 29.98 else 'shock' if t > 28.14 else 'neutral'
    np_ = P(t, 35, e, face=-1, look=(-0.4, 0.4), arms={'l': (-80, 40), 'r': (-20, 60)})
    put_actor(f, A('niece'), np_, 1150, 1760, cam, 1.0)
    for i in range(3):
        t0 = 28.14 + i * 0.25
        if t > t0: put_sprite(f, 'stmt', STMT, 470 + i * 170, 1180 - i * 30, cam, 0.7 * pop(u(t, t0, 0.25)), angle=(i - 1) * 7)
    if t > 28.14:
        ui_text(f, '3 BROKERAGE FIRMS', W / 2, 300, 80, (250, 244, 230), s=pop(u(t, 28.14, 0.3)))
    for i in range(11):
        t0 = 29.98 + i * 0.05
        if t > t0: put_sprite(f, 'bank', BANKBOOK, 420 + (i % 4) * 130, 1290 - (i // 4) * 40, cam, 0.8 * pop(u(t, t0, 0.2)), angle=(i % 3 - 1) * 6)
    if t > 29.98:
        ui_text(f, '11 BANKS', W / 2, 420, 100, (120, 220, 120), s=pop(u(t, 29.98, 0.3)))


# 14 -- the real shock: her last order -----------------------------------------------------------
@shot(30.80, 32.78, 'lawyer_office', [(30.8, 860, 1180, 1.0), (32.78, 860, 1140, 1.12)])
def s14(f, t, cam):
    sh = t > 31.16
    np_ = P(t, 35, 'shock' if sh else 'neutral', arms={'l': (-70, 40), 'r': (70, 40)}, look=(0, 0.6), lean=-4 if sh else 0,
            holds=[grip('will', s_paper, cam, 1.05, both=True, anchor=(0.5, 0.35))])
    put_actor(f, A('niece'), np_, 860, 1780, cam, 0.95)
    if t > 31.98:
        ui_text(f, 'LAST ORDER', W / 2, 330, 130, (250, 244, 230), s=pop(u(t, 31.98, 0.3)))


# 15a -- $6 million: 3D cash stack rendered in Blender 5.3 (blender/cash_stack.py, 49 frames @30fps) --
_BLEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender', 'frames')
_backdrop = []


def blender_cash(f, t, cam):
    if not _backdrop:  # warm radial backdrop, built once
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.clip(np.hypot((xx - W / 2) / W, (yy - H * 0.55) / H) * 1.6, 0, 1)[..., None]
        _backdrop.append(Image.fromarray((np.array([250, 238, 210]) * (1 - d) + np.array([196, 160, 112]) * d).astype(np.uint8)).convert('RGBA'))
    f.paste(_backdrop[0], (0, 0))
    n = min(49, max(1, int((t - 32.78) * 30) + 1))
    im = Image.open(os.path.join(_BLEND, '%04d.png' % n)).convert('RGBA')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    f.alpha_composite(im)
    count_up(f, t, 32.78, 6_000_000)


SHOTS.append(dict(t0=32.78, t1=34.40, world='campus', cam=Cam([(32.78, 850, 1000, 0.92), (34.4, 850, 1000, 0.92)]), draw=blender_cash))


# 15 -- $6 million to help poor kids get to college ------------------------------------------------
@shot(34.40, 36.20, 'campus', [(34.4, 850, 1450, 0.95), (36.2, 850, 1610, 1.04)])
def s15(f, t, cam):
    count_up(f, t, 32.78, 6_000_000)
    k = ease(u(t, 33.0, 2.4))
    y = 1700 + 380 * k
    un = 0.5 + 0.3 * k
    for i, (name, x0, seed) in enumerate((('maya', 560, 20), ('leo', 850, 21), ('sofia', 1140, 22))):
        x = 850 + (x0 - 850) * (0.75 + 0.6 * k)
        e = 'wow' if t > 35.62 else 'happy' if t > 34.4 else 'smile'
        toss = ease(u(t, 35.62, 0.25))
        pose = P(t, seed, e, look=(0, -0.8) if t > 35.62 else (0, 0))
        if t < 35.6: pose.update(walk_pose(1300 * k, 0.55 * (1 + k)))
        else: pose['arms'] = {'l': (-90, 60 - 260 * toss), 'r': (90, 60 - 260 * toss)}
        h = put_actor(f, A(name), pose, x, y, cam, un)
        mx, my = s2w(cam, *hand(h, 'r'))
        if t < 35.7:
            put_sprite(f, 'mb', s_mortarboard, mx, my - 20, cam, 0.7 * un / 0.55, angle=10)
        else:
            fl = t - 35.7
            put_sprite(f, 'mb', s_mortarboard, mx + (i - 1) * 60 * fl, my - 700 * fl + 300 * fl * fl, cam, 0.7 * un / 0.55, angle=10 + 260 * fl * (i - 1 or 1))


# 16 -- the biggest gift that charity ever got from one person --------------------------------------
@shot(36.20, 38.70, 'charity', [(36.2, 850, 1300, 0.95), (38.7, 850, 1350, 1.05)])
def s16(f, t, cam):
    for i, (name, x, seed) in enumerate((('maya', 520, 20), ('leo', 850, 21), ('sofia', 1180, 22))):
        jump = max(0, math.sin((t - 36.5) * 7 + i)) * 40 if t > 36.48 else 0
        pose = P(t, seed, 'happy', arms={'l': (-90, -150), 'r': (90, -150)} if t > 36.48 else None)
        put_actor(f, A(name), pose, x, 2060 - jump, cam, 0.8)
    if t > 36.48:
        ui_text(f, 'BIGGEST GIFT', W / 2, 300, 120, s=pop(u(t, 36.48, 0.3)))
        ui_text(f, 'FROM ONE PERSON', W / 2, 430, 70, (250, 244, 230), s=pop(u(t, 37.04, 0.3)))


# 17 -- all from a secret on her boss's desk ------------------------------------------------------
@shot(38.70, 41.5, 'lawyer_desk', [(38.7, 760, 1200, 1.0), (40.4, 580, 1270, 1.18), (41.5, 570, 1280, 1.22)])
def s17(f, t, cam):
    put_sprite(f, 'desk1100', s_desk_front(1000), 1040, 1820, cam, 1.0, (0.5, 1.0))  # boss is out: only his desk
    desk_order(f, t, cam, glow_t=39.16)
    k = ease(u(t, 39.0, 0.6))
    put_actor(f, A('syl_old'), P(t, 8, 'smug', face=-1, look=(-0.6, 0.2)), 820 + 160 * (1 - k), 1900, cam, 1.0)


# ================================================================= captions
CUES = [(0.00, "This secretary died"), (1.08, "with $9 million."), (3.04, "The secret sat"), (3.78, "on her boss's desk"),
        (4.76, "for 67 years."), (6.98, "Sylvia Bloom."), (7.48, "One New York law firm,"), (8.48, "her whole career."),
        (9.76, "She took the subway"), (10.34, "to work into her 90s."), (11.82, "Nobody suspected a thing."),
        (12.94, "But her boss had a habit."), (14.18, "He bought stocks."), (15.02, "And who placed his orders?"),
        (16.26, "Sylvia."), (16.76, "So right after,"), (17.68, "she bought the same stock"), (18.70, "for herself."),
        (19.40, "Smaller,"), (19.66, "on a secretary's pay."), (20.86, "Not once."), (21.42, "For decades."),
        (22.48, "She never told her coworkers."), (23.78, "Maybe not even"), (24.26, "her husband."), (24.92, "Then in 2016,"),
        (26.38, "Sylvia died."), (27.06, "Her niece opened the accounts."), (28.14, "Three brokerage firms."), (29.98, "11 banks."),
        (30.80, "But the real shock"), (31.48, "was her last order."), (32.78, "$6 million."), (34.40, "To help poor kids"),
        (35.32, "get to college."), (36.20, "The biggest gift"), (36.78, "one person ever gave"), (37.84, "that charity."),
        (38.70, "All from a secret"), (39.46, "on her boss's desk.")]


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


# ================================================================= frame
def render_frame(t):
    for sh in SHOTS:
        if sh['t0'] <= t < sh['t1'] or (sh is SHOTS[-1] and t >= sh['t0']): break
    cam = clamp_cam(sh['cam'].at(t), sh['world'])
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    txt = caption_at(t)
    if txt: draw_caption(frame, txt)
    return frame.convert('RGB')
