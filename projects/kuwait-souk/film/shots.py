"""Shot timeline for the Kuwait parking-garage crash (Souk Al-Manakh, 1982). Beats timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from props import *
from chars import C

DUR = 47.3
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



# ================================================================= Kuwait helpers
GREEN, RED, CHALK, WHITE = (120, 220, 120), (236, 80, 70), (236, 240, 230), (250, 244, 230)
CHK = s_check()
CHK_HL = s_check(hl=True)


def big_money(f, t, t0, val, y=330, size=92, col=(244, 196, 64)):
    """Count-up of a dollar amount (sized so $90,000,000,000 fits the 1080 frame)."""
    k = ease_out(u(t, t0 + 0.05, 0.8))
    ui_text(f, '${:,}'.format(int(val * k / 1e6) * 1_000_000 if val >= 1e7 else int(val * k)), W / 2, y, size, col, s=pop(u(t, t0, 0.25)))


def s_arrow():
    def f(c):
        c.shape([(50, 0), (90, 0), (90, 110), (130, 110), (70, 180), (10, 110), (50, 110)], (244, 196, 64), outline=6, tex=0.03)
    return sp(140, 190, f)


def s_uparrow(col=(120, 220, 120)):
    def f(c):
        c.shape([(60, 10), (120, 90), (84, 90), (84, 200), (36, 200), (36, 90), (0, 90)], col, outline=6, tex=0.03)
    return lambda: sp(130, 210, f)


CROWD = (('trader1', 720, 41, 1), ('trader2', 1010, 42, -1), ('trader3', 1420, 43, 1), ('trader4', 1700, 44, -1))


def crowd(f, t, cam, mood='happy', wave=True, un=0.8, tables=True, y=1820):
    """Four traders at two trading tables, waving postdated checks."""
    for i, (name, x, seed, face) in enumerate(CROWD):
        ph = math.sin(t * 6 + i * 1.7)
        up = wave and mood != 'shock'
        arms = {'l': (-60, 40), 'r': (110 + 20 * ph, -150 - 20 * ph)} if up else {'l': (-90, -60), 'r': (90, -60)}
        holds = [grip('chk_s', CHK, cam, 0.32, 'r', anchor=(0.2, 0.8), angle=8 * ph)] if up else None
        e = mood if name != 'trader3' or mood != 'happy' else 'grin'
        p = P(t, seed, e, talk=(0, 99) if mood == 'happy' and i % 2 == 0 else None, face=face, arms=arms, holds=holds, look=(0.3 * face, -0.2))
        put_actor(f, A(name), p, x, y, cam, un)
    if tables:
        for x in (865, 1560):
            put_sprite(f, 'ttable', s_trade_table(), x, y + 190, cam, 0.85, (0.5, 1.0))


# 1 -- Kuwait, 1982 ------------------------------------------------------------------------------
@shot(0.0, 1.70, 'kuwait_city', [(0.0, 900, 1250, 0.96), (1.70, 900, 1390, 1.06)])
def k01(f, t, cam):
    x = 560 + 170 * t
    put_actor(f, A('trader1'), P(t, 41, 'smile', holds=[grip('chk_s', CHK, cam, 0.32, 'r', anchor=(0.2, 0.8))],
                                 **{**walk_pose(170 * t, 0.85), 'arms': {'l': (-30, 148), 'r': (90, 20)}}), x, 1960, cam, 0.85)
    k = ease_out(u(t, 0.1, 0.35))
    put_ui(f, 'b_kw', s_banner('KUWAIT, 1982', 760), W / 2, -120 + 470 * k, s=1.0, angle=2 * (1 - k))


# 2 -- a parking garage lost $90 billion ---------------------------------------------------------------
@shot(1.70, 5.98, 'garage', [(1.70, 1200, 1400, 0.92), (5.98, 1210, 1420, 1.0)])
def k02(f, t, cam):
    crowd(f, t, cam, 'shock' if t > 3.2 else 'happy', wave=t < 3.2)
    if t < 3.2:
        ui_text(f, 'A PARKING GARAGE', W / 2, 420, 84, WHITE, s=pop(u(t, 2.12, 0.3)) if t > 2.12 else 0)
    else:
        ui_text(f, 'LOST', W / 2, 250, 90, RED, s=pop(u(t, 3.2, 0.25)))
        if t > 3.76: big_money(f, t, 3.76, 90_000_000_000, y=380)


# 3 -- you never heard about it ----------------------------------------------------------------------
@shot(5.98, 7.26, 'garage', [(5.98, 1420, 1430, 1.5), (7.26, 1420, 1420, 1.6)])
def k03(f, t, cam):
    put_actor(f, A('trader3'), P(t, 43, 'sly', look=(-0.4, 0), arms={'l': (-30, 148), 'r': (60, -40)}), 1420, 1820, cam, 0.8)
    if t > 6.18: ui_text(f, 'NEVER HEARD OF IT?', W / 2, 330, 76, WHITE, s=pop(u(t, 6.18, 0.3)))


# 4 -- not stolen, not spent: it never existed ----------------------------------------------------------
@shot(7.26, 11.26, 'desk_top', [(7.26, 700, 1000, 1.0), (11.26, 700, 980, 1.14)])
def k04(f, t, cam):
    fade = 1 - 0.88 * ease(u(t, 9.45, 0.9))
    put_sprite(f, 'bills', s_bills, 700, 1080, cam, 3.2, alpha=fade)
    if t > 9.45:
        for i in range(8):
            ph = (t * 0.8 + i / 8) % 1
            put_sprite(f, 'spark', s_sparkle, 470 + 70 * i, 1100 - 260 * ph, cam, 0.8 * math.sin(ph * math.pi))
    if t < 9.34:
        if t > 7.26: ui_text(f, 'NOT STOLEN', W / 2, 300, 96, WHITE, s=pop(u(t, 7.26, 0.25)))
        if t > 8.3: ui_text(f, 'NOT SPENT', W / 2, 430, 96, WHITE, s=pop(u(t, 8.3, 0.25)))
        stamp_x(f, t, 7.5, 420, 980, 0.75); stamp_x(f, t, 8.4, 660, 980, 0.75)
    else:
        ui_text(f, 'IT NEVER', W / 2, 300, 110, WHITE, s=pop(u(t, 9.34, 0.25)))
        if t > 9.7: ui_text(f, 'EXISTED', W / 2, 440, 140, RED, s=pop(u(t, 9.7, 0.3)))


# 5 -- that garage was a stock market ---------------------------------------------------------------
@shot(11.26, 14.16, 'garage', [(11.26, 1000, 800, 0.9), (14.16, 1300, 1400, 0.95)])
def k05(f, t, cam):
    crowd(f, t, cam, 'happy')
    if t > 13.02: ui_text(f, '= STOCK MARKET', W / 2, 330, 92, GREEN, s=pop(u(t, 13.02, 0.3)))


# 6 -- no rules: almost anyone could list a company -----------------------------------------------------
LISTED = ['DESERT SAND CO.', 'CAMEL CARGO', 'PEARL HOLDING', 'OASIS TRADING', 'GULF DREAMS', 'DATE PALM INC.']


def board_cam(t0, t1):
    return [(t0, 850, 760, 1.0), (t1, 850, 780, 1.05)]


@shot(14.16, 16.74, 'priceboard', board_cam(14.16, 16.74))
def k06(f, t, cam):
    n = 0 if t < 15.7 else min(len(LISTED), 1 + int((t - 15.7) / 0.17))
    for i in range(n):
        sx, sy = world_to_screen(cam, 850, 420 + i * 140)
        ui_text(f, LISTED[i], sx, sy, 62, CHALK, s=pop(u(t, 15.7 + i * 0.17, 0.2)))
    if t > 14.36:
        a = 1 - u(t, 15.6, 0.2)
        if a > 0: put_ui(f, 'norules', s_bigtext('NO RULES', 150, RED), W / 2, 900, s=1.0 * pop(u(t, 14.36, 0.25)), alpha=a, angle=-8)
    if t > 15.7: ui_text(f, 'ANYONE COULD LIST', W / 2, 260, 70, WHITE, s=pop(u(t, 15.7, 0.3)))


# 7 -- nobody paid with cash: a check changes hands ---------------------------------------------------------
@shot(16.74, 18.76, 'garage', [(16.74, 980, 1420, 1.2), (18.76, 980, 1420, 1.26)])
def k07(f, t, cam):
    reach = ease(u(t, 16.9, 0.4)) * (1 - ease(u(t, 17.75, 0.35)))
    take = ease(u(t, 17.2, 0.3)); back = ease(u(t, 17.75, 0.4))
    passed = t > 17.55
    t2 = P(t, 42, 'smile' if passed else 'neutral', face=-1, look=(-0.5, 0),
           arms={'l': (-30 - 130 * take + 280 * back, 148 - 110 * take - 80 * back), 'r': (30, 148)},
           holds=[grip('chk_s', CHK, cam, 0.34, 'l', anchor=(0.85 - 0.7 * back, 0.5 + 0.3 * back), angle=4 * (1 - back))] if passed else None)
    put_actor(f, A('trader2'), t2, 1170, 1830, cam, 0.85)
    t1 = P(t, 41, 'grin', look=(0.6, 0), arms={'l': (-30, 148), 'r': (40 + 150 * reach, 110 - 50 * reach)},
           holds=None if passed else [grip('chk_s', CHK, cam, 0.34, 'r', anchor=(0.15, 0.5), angle=-4)])
    put_actor(f, A('trader1'), t1, 790, 1830, cam, 0.85)
    if t > 17.72:
        put_ui(f, 'bills', s_bills, W / 2, 470, s=1.6 * pop(u(t, 17.72, 0.25)))
        stamp_x(f, t, 17.8, W / 2, 470, 0.7)
        ui_text(f, 'NO CASH', W / 2, 260, 100, WHITE, s=pop(u(t, 17.72, 0.25)))


# 8 -- you paid with a check dated next year -------------------------------------------------------------
@shot(18.76, 21.94, 'desk_top', [(18.76, 700, 1000, 1.0), (21.94, 720, 980, 1.1)])
def k08(f, t, cam):
    k = ease_out(u(t, 18.8, 0.45))
    hl = t > 20.14
    put_sprite(f, 'chk_hl' if hl else 'chk_s', CHK_HL if hl else CHK, 700 + 700 * (1 - k), 1000, cam, 1.3 * (1.04 if hl and t < 20.3 else 1), angle=-3 * (1 - k))
    if t > 20.14:
        put_ui(f, 'cal1983', s_calendar('1983'), 860, 1250, s=0.75 * pop(u(t, 20.52, 0.3)) if t > 20.52 else 0, angle=6)
        ui_text(f, 'DATED', W / 2, 300, 100, WHITE, s=pop(u(t, 20.14, 0.25)))
        if t > 20.52: ui_text(f, 'NEXT YEAR', W / 2, 430, 110, (244, 196, 64), s=pop(u(t, 20.52, 0.25)))


# 9 -- the later the date, the higher the price -------------------------------------------------------------
LADDER = (('JAN 1983', '$100', 22.42), ('JUN 1983', '$150', 22.98), ('JAN 1984', '$250', 23.3))


@shot(21.94, 24.08, 'desk_top', [(21.94, 700, 1050, 1.0), (24.08, 700, 1050, 1.06)])
def k09(f, t, cam):
    for i, (d, price, t0) in enumerate(LADDER):
        if t < t0 - 0.3: continue
        y = 1350 - i * 300
        put_sprite(f, 'lad' + d, s_check(d, price, 'BADER'), 600, y, cam, 0.95 * pop(u(t, t0 - 0.3, 0.25)), angle=(i - 1) * 3)
        if t > t0:
            sx, sy = world_to_screen(cam, 1040, y)
            ui_text(f, price, sx, sy, 70 + 22 * i, GREEN, s=pop(u(t, t0, 0.25)))
    ui_text(f, 'LATER DATE', W / 2, 260, 96, WHITE, s=pop(u(t, 22.1, 0.25)) if t > 22.1 else 0)
    if t > 22.98: ui_text(f, 'HIGHER PRICE', W / 2, 380, 96, GREEN, s=pop(u(t, 22.98, 0.25)))


# 10 -- so prices just kept climbing --------------------------------------------------------------------
@shot(24.08, 26.74, 'priceboard', board_cam(24.08, 26.74))
def k10(f, t, cam):
    g = ease_in(u(t, 24.2, 2.4))
    for i, nm in enumerate(LISTED[:5]):
        sx, sy = world_to_screen(cam, 500, 420 + i * 140)
        ui_text(f, nm.split()[0], sx, sy, 52, CHALK)
        base = (40, 25, 60, 15, 80)[i]
        ui_text(f, str(int(base * (1 + 9 * g))), sx + 560, sy, 62, GREEN)
    # rising chalk line drawn across the board
    pts = [world_to_screen(cam, 200 + 1300 * k / 30, 1180 - 900 * (k / 30) ** 2.2) for k in range(int(31 * min(1, u(t, 24.2, 2.3))))]
    if len(pts) > 1: ImageDraw.Draw(f).line(pts, fill=(244, 196, 64, 255), width=12, joint='curve')
    if t > 25.28:
        put_ui(f, 'upar', s_uparrow(), 930, 330, s=1.0 * pop(u(t, 25.28, 0.25)))
        ui_text(f, 'UP. UP. UP.', 470, 330, 90, GREEN, s=pop(u(t, 25.28, 0.25)))


# 11 -- then one day somebody tried to cash one -----------------------------------------------------------
def bank_scene(f, t, cam, clerk_holds=False, clerk_e='neutral', tr_e='smile', reach=0.0, take=0.0, back=0.0, walk_x=520, walking=False):
    vp = P(t + 0.3, 45, clerk_e, face=-1, look=(-0.5, 0.2 if clerk_holds else 0),
           arms={'l': (-30 - 140 * take + 260 * back, 148 - 110 * take - 90 * back), 'r': (30, 148)},
           holds=[grip('chk_s', CHK, cam, 0.34, 'l', anchor=(0.85 - 0.7 * back, 0.5 + 0.4 * back), angle=4 * (1 - back))] if clerk_holds else None)
    put_actor(f, A('clerk'), vp, 880, 1720, cam, 0.95)
    put_sprite(f, 'cfront', s_counter_front, 1000, 1760, cam, 0.5, (0.5, 1.0))
    pose = P(t, 42, tr_e, look=(0.6, 0), arms={'l': (-30, 148), 'r': (40 + 150 * reach, 110 - 50 * reach)},
             holds=None if clerk_holds else [grip('chk_s', CHK, cam, 0.34, 'r', anchor=(0.15, 0.5), angle=-4)])
    if walking: pose.update(walk_pose(walk_x, 0.85)); pose['arms'] = {'l': (-30, 148), 'r': (40, 110)}
    put_actor(f, A('trader2'), pose, walk_x, 1710, cam, 0.85)


@shot(26.74, 29.70, 'counter', [(26.74, 720, 1150, 1.08), (29.70, 720, 1130, 1.16)])
def k11(f, t, cam):
    x = 140 + 380 * ease(u(t, 26.74, 1.0))
    reach = ease(u(t, 28.1, 0.4)) * (1 - ease(u(t, 28.9, 0.35)))
    take = ease(u(t, 28.35, 0.3)); back = ease(u(t, 28.85, 0.4))
    bank_scene(f, t, cam, clerk_holds=t > 28.65, tr_e='grin', reach=reach, take=take, back=back, walk_x=x, walking=t < 27.75)
    if t > 27.78: ui_text(f, 'CASH IT, PLEASE', W / 2, 330, 80, WHITE, s=pop(u(t, 27.78, 0.3)))


# 12 -- it bounced --------------------------------------------------------------------------------------
@shot(29.70, 31.44, 'counter', [(29.70, 740, 1120, 1.2), (31.44, 740, 1110, 1.28)])
def k12(f, t, cam):
    bank_scene(f, t, cam, clerk_holds=False, clerk_e='angry' if t > 29.94 else 'doubt', tr_e='shock' if t > 30.0 else 'smile')
    # the check itself bounces off the counter
    if t > 29.94:
        tb = t - 29.94
        hop = abs(math.sin(tb * 9)) * 260 * math.exp(-tb * 2.2)
        put_ui(f, 'chk_s', CHK, W / 2, 760 - hop, s=1.3, angle=6 * math.sin(tb * 9))
        put_ui(f, 'bounced', s_bounced, W / 2, 760 - hop, s=1.2 * (2.4 - 1.4 * pop(u(t, 29.94, 0.2))), alpha=min(1, u(t, 29.94, 0.08)), angle=-12)


# 13 -- every check was backed by another check -------------------------------------------------------------
CHAIN = [(31.52 + 0.25 * i, 450 if i % 2 == 0 else 950, 300 + i * 340) for i in range(5)]


@shot(31.44, 33.54, 'desk_top', [(31.44, 700, 600, 1.0), (33.54, 700, 1140, 1.12)])
def k13(f, t, cam):
    for i, (t0, x, y) in enumerate(CHAIN):
        if t < t0: continue
        put_sprite(f, 'chain%d' % i, s_check('%s 198%d' % (('JAN', 'APR', 'JUL', 'OCT', 'DEC')[i], 3 + i // 2), '$%d,000,000' % (i + 2), ('BADER', 'SAAD', 'FAHAD', 'JASSIM', 'BADER')[i]),
                   x, y, cam, 0.8 * pop(u(t, t0, 0.25)), angle=(-4, 3)[i % 2])
        if i:
            px = CHAIN[i - 1][1]
            put_sprite(f, 'arr', s_arrow, (px + x) / 2, y - 175, cam, 0.9 * pop(u(t, t0, 0.2)), angle=50 if x < px else -50)
    ui_text(f, 'BACKED BY', W / 2, 230, 84, WHITE)
    if t > 32.54: ui_text(f, 'ANOTHER CHECK', W / 2, 340, 84, (244, 196, 64), s=pop(u(t, 32.54, 0.25)))


# 14 -- so they all fell at once ------------------------------------------------------------------------
@shot(33.54, 35.38, 'garage_dark', [(33.54, 1200, 1400, 0.95), (35.38, 1200, 1420, 1.02)])
def k14(f, t, cam):
    crowd(f, t, cam, 'shock' if t > 34.1 else 'worried', wave=False, tables=False, y=1760)
    for i in range(9):
        t0 = 34.04 + i * 0.07
        a = -84 * ease_in(u(t, t0, 0.22))
        sx, sy = world_to_screen(cam, 780 + i * 105, 1840)
        put_ui(f, 'dom', CHK, sx, sy, s=0.55, angle=90 + a, anchor=(0.5, 1.0))
    if t > 34.44: ui_text(f, 'ALL AT ONCE', W / 2, 330, 110, RED, s=pop(u(t, 34.44, 0.25)))


# 15 -- $90 billion in checks -------------------------------------------------------------------------
PILE = [(random.Random(i).uniform(250, 1150), random.Random(i + 99).uniform(800, 1650), random.Random(i + 7).uniform(-40, 40)) for i in range(26)]


@shot(35.38, 36.98, 'desk_top', [(35.38, 700, 1150, 1.0), (36.98, 700, 1170, 1.1)])
def k15(f, t, cam):
    for i, (x, y, a) in enumerate(PILE):
        t0 = 35.38 + i * 0.03
        if t > t0: put_sprite(f, 'chk_s', CHK, x, y - 300 * (1 - ease_out(u(t, t0, 0.25))), cam, 1.0, angle=a)
    big_money(f, t, 35.38, 90_000_000_000, y=330)
    if t > 36.1: ui_text(f, 'IN CHECKS', W / 2, 460, 90, WHITE, s=pop(u(t, 36.1, 0.25)))


# 16 -- in a country of about 1.5 million people ------------------------------------------------------------
@shot(36.98, 40.02, 'kuwait_city', [(36.98, 900, 1150, 0.96), (40.02, 900, 1120, 1.04)])
def k16(f, t, cam):
    n = int(150 * ease(u(t, 37.3, 1.1)))
    for i in range(n):
        put_ui(f, 'person', s_person, 150 + (i % 15) * 56, 640 + (i // 15) * 76, s=1.0)
    if t > 38.3: ui_text(f, '1.5 MILLION PEOPLE', W / 2, 300, 78, WHITE, s=pop(u(t, 38.3, 0.3)))
    if t > 39.04:
        ui_text(f, '= $60,000 EACH', W / 2, 1420, 92, (244, 196, 64), s=pop(u(t, 39.04, 0.3)))


# 17 -- it dragged the whole Gulf into a recession ---------------------------------------------------------
@shot(40.02, 42.84, 'gulf_map', [(40.02, 700, 1000, 0.98), (42.84, 700, 1000, 1.02)])
def k17(f, t, cam):
    kx, ky = world_to_screen(cam, 410, 300)
    r = 700 * ease(u(t, 40.4, 1.6))
    if r > 1:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((kx - r, ky - r * 1.3, kx + r, ky + r * 1.3), fill=(214, 40, 40, 110))
        f.alpha_composite(lay)
    put_ui(f, 'dot', s_coin, kx, ky, s=0.5)
    ui_text(f, 'KUWAIT', kx + 10, ky - 70, 56, WHITE)
    if t > 41.42:
        put_ui(f, 'dnar', s_uparrow(RED), W / 2 + 400, 330, s=1.0 * pop(u(t, 41.42, 0.25)), angle=180)
        ui_text(f, 'RECESSION', W / 2 - 60, 330, 110, RED, s=pop(u(t, 41.42, 0.25)))


# 18 -- so next time someone says "trust me, I'll pay you later" -------------------------------------------------
PAYLATER = s_check('SOMEDAY', '$500', 'YOU')


@shot(42.84, 46.40, 'breakroom', [(42.84, 860, 1150, 1.05), (46.4, 860, 1140, 1.15)])
def k18(f, t, cam):
    offer = ease(u(t, 44.2, 0.4))
    vp = P(t, 15, 'grin', talk=(44.24, 45.4), face=1, look=(0.6, 0), arms={'l': (-30, 148), 'r': (40 + 130 * offer, 110 - 40 * offer)},
           holds=[grip('paylater', PAYLATER, cam, 0.34, 'r', anchor=(0.15, 0.5), angle=-4)])
    put_actor(f, A('vinnie'), vp, 600, 1760, cam, 0.95)
    put_actor(f, A('leo'), P(t, 21, 'doubt' if t > 44.3 else 'neutral', face=-1, look=(-0.6, 0.2)), 1200, 1760, cam, 0.95)
    if t > 44.24: ui_text(f, '"TRUST ME..."', W / 2, 300, 100, WHITE, s=pop(u(t, 44.24, 0.25)))
    if t > 44.76: ui_text(f, "I'LL PAY YOU LATER", W / 2, 420, 70, (244, 196, 64), s=pop(u(t, 44.76, 0.25)))


# 19 -- send them this -----------------------------------------------------------------------------------
@shot(46.40, DUR, 'breakroom', [(46.4, 1150, 1220, 1.35), (DUR, 1150, 1210, 1.42)])
def k19(f, t, cam):
    lp = P(t, 21, 'smug', face=-1, look=(0.2, 0.3), arms={'l': (-60, 20), 'r': (30, 148)},
           holds=[grip('phone', s_phone, cam, 0.5, 'l', anchor=(0.5, 0.6))])
    put_actor(f, A('leo'), lp, 1200, 1760, cam, 0.95)
    ui_text(f, 'SEND THEM THIS', W / 2, 330, 100, (244, 196, 64), s=pop(u(t, 46.4, 0.25)))


# ================================================================= captions
CUES = [(0.00, "In 1982,"), (1.58, "a parking garage in Kuwait"), (3.20, "lost $90 billion"), (5.98, "you never heard about."),
        (7.26, "Not stolen."), (8.30, "Not spent."), (9.34, "It never existed."), (11.26, "That garage in Kuwait"),
        (12.50, "was a stock market."), (14.16, "No rules."), (15.02, "Almost anyone"), (15.46, "could list a company."),
        (16.74, "And nobody paid with cash."), (18.76, "You paid with a check"), (20.14, "dated next year."),
        (21.94, "The later the date,"), (22.84, "the higher the price."), (24.08, "So prices just kept climbing."),
        (26.74, "Then one day,"), (27.78, "somebody tried to cash one."), (29.70, "It bounced."),
        (31.44, "Every check was backed"), (32.32, "by another check."), (33.54, "So they all fell at once."),
        (35.38, "$90 billion in checks"), (36.98, "in a country of about"), (38.04, "a million and a half people."),
        (40.02, "It dragged the whole Gulf"), (41.02, "into a recession."), (42.84, "So next time someone says"),
        (44.24, "\"Trust me,"), (44.76, "I'll pay you later,\""), (46.40, "send them this.")]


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
