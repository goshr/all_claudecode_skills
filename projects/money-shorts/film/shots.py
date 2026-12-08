"""Shot timeline for 'She Turned $180 Into $7 Million'. Every beat is timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from props import *
from chars import C

DUR = 58.0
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


# 1 -- street: Grace walks past the neighbour's shiny car ------------------------------
@shot(0.0, 2.55, 'street', [(0.0, 760, 800, 1.2), (2.55, 1150, 800, 1.25)])
def s01(f, t, cam):
    un = 0.95
    # Hal polishing his car (behind the walking line)
    ph = t * 5
    pose = P(t, 3, 'smug', arms={'l': (-120 + 22 * math.cos(ph), 40 + 14 * math.sin(ph)), 'r': (40, 140)}, face=-1)
    hh = put_actor(f, A('hal'), pose, 1340, 1345, cam, 0.85)
    held(f, hh, 'l', 'cloth', s_hose_cloth, cam, 1.0)
    x = 560 + (960 - 560) * t / 2.55
    wp = walk_pose(x - 560, un)
    e = 'smile' if t < 2.1 else 'smug'
    gp = P(t, 0, e, **wp, look=(0.6, 0) if t > 2.0 else (0.2, 0))
    gh = put_actor(f, A('grace_old'), gp, x, 1440, cam, un)


# 2 -- window: the hidden money, then the neighbours shrug --------------------------------
@shot(2.55, 6.80, 'window_house', [(2.55, 700, 760, 1.55), (4.6, 700, 790, 1.42), (5.6, 700, 1150, 0.92), (6.8, 700, 1150, 0.94)])
def s02(f, t, cam):
    un = 1.15
    if t > 4.55:
        a = 1.0
        e1 = 'doubt' if t < 5.5 else 'shock'
        put_actor(f, A('hal'), P(t, 1, e1, look=(0.5, -0.6), arms={'l': (-60, -150), 'r': (60, -150)} if t > 5.3 else None), 450, 2010, cam, un, alpha=a)
        put_actor(f, A('bev'), P(t, 2, 'worried' if t < 5.5 else 'wow', look=(-0.5, -0.6), arms={'l': (-60, -150), 'r': (60, -150)} if t > 5.3 else None), 960, 2010, cam, un, alpha=a)
        if t > 5.6:
            for i, x in enumerate((450, 960)):
                sx, sy = world_to_screen(cam, x, 2010 - 702 * un)
                put_ui(f, 'q', s_question, sx + 70, sy - 40, s=0.9 * pop(u(t, 5.6 + i * 0.12, 0.3)))
    # count-up
    if 3.40 <= t < 5.0:
        k = ease_out(u(t, 3.48, 0.85))
        val = int(7_000_000 * k / 1000) * 1000
        sc = pop(u(t, 3.40, 0.25)) * (1 - 0.0 * k)
        ui_text(f, '${:,}'.format(val), W / 2, 330, 120, s=sc, alpha=1 - u(t, 4.7, 0.3))


# 3 -- living room: meet Grace ------------------------------------------------------------
@shot(6.80, 8.20, 'livingroom', [(6.8, 650, 1090, 1.25), (8.2, 650, 1110, 1.36)])
def s03(f, t, cam):
    un = 1.0
    wave = math.sin((t - 6.8) * 9)
    pose = P(t, 4, 'happy' if t > 7.0 else 'smile', arms={'r': (90 + 18 * wave, -150), 'l': (-30, 148)}, tilt=4 * wave)
    put_actor(f, A('grace_old'), pose, 650, 1720, cam, un)
    k = ease_out(u(t, 7.0, 0.35))
    put_ui(f, 'b_grace', s_banner('GRACE GRONER', 760), W / 2, -120 + 520 * k, s=1.0, angle=2 * (1 - k))
    if t > 7.2: ui_text(f, '1909 - 2010', W / 2, 500 + 0 * k, 44, (250, 244, 230), alpha=u(t, 7.2, 0.3))


# 4 -- cottage: one-bedroom house in Illinois ------------------------------------------------
@shot(8.20, 10.70, 'cottage', [(8.2, 780, 1000, 0.95), (9.6, 760, 1330, 1.05), (10.7, 740, 1330, 1.1)])
def s04(f, t, cam):
    un = 0.95
    keys = [(8.2, 1300, 1960), (10.2, 700, 1960), (10.7, 680, 1960)]
    x, y, d = wpos(keys, t)
    wp = walk_pose(d, un, face=-1) if t < 10.15 else dict(face=-1)
    gp = P(t, 0, 'smile', look=(-0.5, -0.2), **wp)
    gp['arms'] = dict(gp.get('arms', {}), r=(20, 120))
    gh = put_actor(f, A('grace_old'), gp, x, y, cam, un)
    held(f, gh, 'r', 'grocery', s_grocery, cam, 0.85, dy=-20)
    if t > 10.0:
        put_ui(f, 'b_ill', s_banner('ILLINOIS', 560, (60, 100, 150)), W / 2, 330, s=pop(u(t, 10.0, 0.3)))


# 5 -- rummage sale: buys her clothes ----------------------------------------------------------
@shot(10.70, 12.85, 'rummage', [(10.7, 820, 1040, 0.98), (12.85, 1000, 1100, 1.15)])
def s05(f, t, cam):
    un = 0.95
    put_actor(f, A('bev'), P(t, 2, 'smile', talk=(10.9, 11.5), arms={'l': (-30, 148), 'r': (120, -30)}), 450, 1680, cam, un)
    up = ease(u(t, 11.55, 0.4))
    e = 'happy' if t > 11.85 else 'smile'
    gp = P(t, 0, e, face=-1, arms={'l': (-70 - 10 * up, 60 - 200 * up), 'r': (70 + 10 * up, 60 - 200 * up)}, look=(-0.2, -0.5 * up))
    gh = put_actor(f, A('grace_old'), gp, 1250, 1720, cam, un)
    lx, ly = hand(gh, 'l'); rx, ry = hand(gh, 'r')
    wx, wy = s2w(cam, (lx + rx) / 2, (ly + ry) / 2)
    put_sprite(f, 'cardigan', s_cardigan, wx, wy + 60, cam, 0.9, (0.5, 0.25))
    if t > 11.9:
        sx, sy = world_to_screen(cam, 1250, 1720)
        for i, (dx, dy) in enumerate(((-210, -620), (200, -660), (-150, -760))):
            put_ui(f, 'spark', s_sparkle, sx + dx * cam[2], sy + dy * cam[2], s=1.2 * pop(u(t, 11.9 + i * .08, .25)))


# 6 -- evidence board: where did it come from? ------------------------------------------------
@shot(12.85, 15.75, 'board', [(12.85, 700, 1140, 1.0), (15.75, 700, 1090, 1.1)])
def s06(f, t, cam):
    put_sprite(f, 'note7m', s_note('$7,000,000 ?', 460), 700, 430, cam, 1.0, angle=-2)
    put_sprite(f, 'photo_g', s_photo_grace, 700, 690, cam, 0.85)
    cards = [(14.40, 360, 960, 'LOTTERY?', 'ticket', 4), (14.70, 700, 1000, 'RICH HUSBAND?', 'hat', -3), (15.00, 1040, 960, 'FAMILY MONEY?', 'chest', 3)]
    d = ImageDraw.Draw(f)
    for t0, x, y, lab, kind, ang in cards:
        if t < t0: continue
        a, b = world_to_screen(cam, 700, 760), world_to_screen(cam, x, y - 90)
        k = ease_out(u(t, t0, 0.25))
        d.line([a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)], fill=(200, 40, 40, 255), width=int(5 * cam[2]))
    for t0, x, y, lab, kind, ang in cards:
        if t < t0: continue
        put_sprite(f, 'card_' + kind, s_card(lab, kind), x, y, cam, 0.78 * pop(u(t, t0, 0.25)), angle=ang)
    un = 0.68
    hp = P(t, 1, 'doubt', talk=(13.0, 14.9), arms={'r': (120, -150), 'l': (-30, 148)}, look=(0.4, -0.8))
    put_actor(f, A('hal'), hp, 330, 2000, cam, un)
    scr = math.sin(t * 14) * 10
    bp = P(t, 2, 'worried', arms={'l': (-30, 148), 'r': (40 + scr, -150)}, look=(-0.4, -0.8), tilt=-6)
    put_actor(f, A('bev'), bp, 1070, 2000, cam, un)


# 7 -- lottery kiosk: NO ---------------------------------------------------------------------------
@shot(15.75, 17.85, 'kiosk', [(15.75, 760, 1030, 1.12), (17.85, 820, 1080, 1.28)])
def s07(f, t, cam):
    un = 1.05
    sad = t > 17.2
    shake = 10 * math.sin(t * 20) if not sad else 0
    vp = P(t, 5, 'sad' if sad else 'grin', talk=None, arms={'l': (-30, 148), 'r': (150 + shake, -40) if not sad else (150, 0)},
           look=(0, 0.6) if sad else (-0.3, 0), tilt=-8 if sad else 0, lean=0 if not sad else -3)
    vh = put_actor(f, A('vinnie'), vp, 820, 1720, cam, un)
    held(f, vh, 'r', 'ticket', s_card('LUCKY 7', 'ticket'), cam, 0.7, dy=-40, angle=8)
    hx, hy = hand(vh, 'r')
    stamp_x(f, t, 17.14, hx + 30, hy - 30, 0.9)


# 8 -- ballroom: rich husband? NO ------------------------------------------------------------------
@shot(17.85, 20.20, 'ballroom', [(17.85, 580, 1080, 1.12), (20.2, 680, 1110, 1.24)])
def s08(f, t, cam):
    un = 1.05
    sh = t > 19.15
    rp = P(t, 6, 'shock' if sh else 'smug', talk=(18.0, 18.9), arms={'l': (-30, 148), 'r': (150, 20) if not sh else (140, -10)},
           look=(0.4, 0), lean=0 if not sh else 6)
    rh = put_actor(f, A('reggie'), rp, 640, 1780, cam, un)
    held(f, rh, 'r', 'ring', s_ring_box, cam, 0.7, dy=-20)
    if t > 18.0:
        hx, hy = hand(rh, 'r')
        for i in range(3):
            ph = (t * 1.3 + i / 3) % 1
            put_ui(f, 'spark', s_sparkle, hx + 40 * math.cos(i * 2.1), hy - 70 - 60 * ph, s=1.1 * math.sin(ph * math.pi))
    hx, hy = hand(rh, 'r')
    stamp_x(f, t, 19.1, hx + 10, hy - 20, 0.8)


# 9 -- family money? orphan at 12 ----------------------------------------------------------------
@shot(20.20, 23.35, 'family', [(20.2, 440, 1150, 1.12), (21.4, 450, 1150, 1.14), (22.25, 1230, 1150, 1.14), (23.35, 1260, 1140, 1.22)])
def s09(f, t, cam):
    put_sprite(f, 'chest', s_chest, 380, 1610, cam, 1.0, (0.5, 1.0))
    put_sprite(f, 'note_ff', s_note('FAMILY FORTUNE', 520, (246, 238, 214), 42), 380, 1070, cam, 1.0, angle=-3)
    if t > 20.6:
        for i in range(4):
            ph = (t * 0.9 + i * 0.25) % 1
            put_sprite(f, 'coin', s_coin, 280 + i * 70, 1300 - 120 * ph, cam, 0.9, alpha=math.sin(ph * math.pi))
    sx, sy = world_to_screen(cam, 380, 1250)
    stamp_x(f, t, 20.95, sx, sy, 1.6)
    un = 1.05
    kp = P(t, 7, 'sad', arms={'l': (-60, 60), 'r': (60, 60)}, look=(0, 0.6), tilt=-5)
    kh = put_actor(f, A('grace_kid'), kp, 1260, 1700, cam, un)
    lx, ly = hand(kh, 'l'); rx, ry = hand(kh, 'r')
    wx, wy = s2w(cam, (lx + rx) / 2, (ly + ry) / 2)
    put_sprite(f, 'photo_par', s_photo_parents, wx, wy, cam, 0.8, (0.5, 0.75))
    if t > 22.1:
        ui_text(f, 'AGE 12', W / 2, 330, 96, (250, 244, 230), s=pop(u(t, 22.1, 0.3)))


# 10 -- bank, 1935 ----------------------------------------------------------------------------
@shot(23.35, 26.05, 'bank', [(23.35, 680, 1500, 1.0), (24.45, 700, 1460, 1.0), (25.1, 700, 620, 1.12), (26.05, 700, 600, 1.16)])
def s10(f, t, cam):
    un = 1.0
    keys = [(23.35, 200, 2150), (24.6, 600, 2150), (25.0, 640, 2150)]
    x, y, d = wpos(keys, t)
    wp = walk_pose(d, un) if t < 24.6 else {}
    put_actor(f, A('grace_young'), P(t, 8, 'smile', look=(0.4, -0.3), **wp), x, y, cam, un)
    if t > 25.12:
        put_sprite(f, 'cal1935', s_calendar('1935'), 700, 520, cam, 1.05 * pop(u(t, 25.12, 0.3)))


# 11 -- the counter: $180 --------------------------------------------------------------------
@shot(26.05, 28.90, 'counter', [(26.05, 740, 1150, 1.1), (28.9, 740, 1130, 1.18)])
def s11(f, t, cam):
    un = 0.95
    grin = t > 27.35
    pp = P(t + 0.3, 9, 'grin' if grin else 'neutral', talk=(26.2, 26.9), face=-1,
           arms={'l': (-110, 30) if 26.7 < t < 27.4 else (-30, 148), 'r': (30, 148)}, look=(-0.5, 0))
    ph = put_actor(f, A('pratt'), pp, 1000, 1720, cam, un)
    put_sprite(f, 'cfront', s_counter_front, 1060, 1760, cam, 0.62, (0.5, 1.0))
    reach = ease(u(t, 26.3, 0.45))
    gp = P(t, 8, 'smile', arms={'l': (-30, 148), 'r': (60 + 90 * reach, 80 - 60 * reach)}, look=(0.6, 0))
    gh = put_actor(f, A('grace_young'), gp, 480, 1820, cam, un)
    # bills travel from Grace's hand to Pratt's
    a = hand(gh, 'r'); b = hand(ph, 'l')
    k = ease(u(t, 26.8, 0.5))
    if t < 27.45:
        sx, sy = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 30 * math.sin(k * math.pi)
        wx, wy = s2w(cam, sx, sy)
        put_sprite(f, 'bills', s_bills, wx, wy, cam, 0.8)
    if t > 27.22:
        ui_text(f, '$180', W / 2, 560, 170, s=pop(u(t, 27.22, 0.3)))


# 12 -- three shares of Abbott --------------------------------------------------------------
@shot(28.90, 30.95, 'desk_top', [(28.9, 700, 960, 1.0), (30.95, 700, 940, 1.12)])
def s12(f, t, cam):
    for i, (t0, x, y, ang) in enumerate(((29.32, 450, 760, 8), (29.55, 950, 820, -6), (29.80, 700, 1120, 3))):
        if t < t0: continue
        k = u(t, t0, 0.25)
        sc = 1.25 * (1.6 - 0.6 * ease_out(k))
        put_sprite(f, 'cert', s_certificate(), x, y, cam, sc, alpha=min(1, k * 3), angle=ang)
    if t > 30.4:
        ui_text(f, 'ABBOTT LABS', W / 2, 330, 90, (250, 244, 230), s=pop(u(t, 30.4, 0.3)))


# 13 -- secretary at Abbott ---------------------------------------------------------------
@shot(30.95, 33.75, 'office', [(30.95, 820, 1160, 1.05), (33.75, 1060, 1150, 1.16)])
def s13(f, t, cam):
    # Lund at the far desk, checking a flask
    lp = P(t, 10, 'doubt', look=(0.6, -0.6), arms={'l': (-30, 148), 'r': (60, -40)})
    lh = put_actor(f, A('lund'), lp, 470, 1560, cam, 0.7)
    held(f, lh, 'r', 'flask', s_flask, cam, 0.7, dy=-30)
    un = 0.85
    tp = math.sin(t * 22)
    gp = P(t, 8, 'smile' if t < 32.8 else 'happy', legs='sit', hidden_legs=True, arms={'l': (-50, 90 + 8 * tp), 'r': (50, 90 - 8 * tp)}, look=(0, 0.5))
    put_actor(f, A('grace_young'), gp, 1080, 1450, cam, un)
    put_sprite(f, 'tw', s_typewriter, 1080, 1350, cam, 0.6, (0.5, 1.0))
    put_sprite(f, 'desk900', s_desk_front(900), 1080, 1800, cam, 1.0, (0.5, 1.0))
    put_sprite(f, 'nameplate', s_note('SECRETARY', 300, (236, 214, 150), 30), 1080, 1500, cam, 0.9)


# 14 -- never sold them ------------------------------------------------------------------
@shot(33.75, 35.55, 'bedroom', [(33.75, 640, 1120, 1.15), (35.55, 640, 1100, 1.22)])
def s14(f, t, cam):
    un = 1.0
    k = ease(u(t, 33.9, 0.7))
    pat = t > 34.75
    lx = -150 - 40 * k
    gp = P(t, 8, 'smug' if pat else 'smile', face=-1, look=(-0.6, 0.3),
           arms={'l': (lx + (8 * math.sin(t * 16) if pat else 0), 40 - 40 * k), 'r': (-60 - 60 * k, 60 - 30 * k)})
    gh = put_actor(f, A('grace_young'), gp, 840, 1740, cam, un)
    bx, by = s2w(cam, *hand(gh, 'l'))
    if t < 34.6:
        put_sprite(f, 'box', s_box, bx - 40, by + 10, cam, 0.9, (0.5, 0.5))
    else:
        put_sprite(f, 'box', s_box, 470, 1082, cam, 0.9, (0.5, 1.0))
        if t > 35.0:
            ui_text(f, 'NEVER SOLD', W / 2, 340, 100, (250, 244, 230), s=pop(u(t, 35.0, 0.3)))


# 15 -- history wall: Depression, WWII, crashes ... 75 years ---------------------------------
GKEYS = [(35.55, 260, 1800), (36.3, 640, 1800), (37.2, 1120, 1800), (38.6, 1690, 1800), (40.0, 2190, 1800), (41.4, 2420, 1800)]
PAPERS = [(36.06, 600, 'DEPRESSION', '1929'), (37.04, 1120, 'WORLD WAR II', '1941'), (38.50, 1640, 'MARKET CRASH', '1987')]


def _cam15(t):
    x, _, _ = wpos(GKEYS, t)
    return x


@shot(35.55, 41.40, 'history', [(t, _cam15(t) + 120, 1140, 1.15) for t in (35.55, 36.5, 37.5, 38.5, 39.5, 40.4, 41.4)])
def s15(f, t, cam):
    for t0, x, head, yr in PAPERS:
        a = pop(u(t, t0 - 0.05, 0.3)) if t > t0 - 0.05 else 0
        if a > 0: put_sprite(f, 'np_' + yr, s_newspaper(head, yr, 'x'), x, 880, cam, 0.95 * a, angle=(-3, 2, -2)[PAPERS.index((t0, x, head, yr))])
    if t > 39.95:
        ui_text(f, '75 YEARS', W / 2, 330, 150, s=pop(u(t, 39.95, 0.3)))
    un = 1.0
    x, y, d = wpos(GKEYS, t)
    who = 'grace_young' if x < 1380 else 'grace_old'
    wp = walk_pose(d, un)
    gp = P(t, 8, 'smug' if who == 'grace_young' else 'smile', look=(0.4, -0.4), **wp)
    put_actor(f, A(who), gp, x, y, cam, un)
    put_sprite(f, 'pillar', s_pillar, 1380, 2000, cam, 1.0, (0.5, 1.0))


# 16 -- every dividend straight back in ------------------------------------------------------
@shot(41.40, 44.35, 'kitchen', [(41.4, 800, 1100, 1.08), (44.35, 800, 1080, 1.2)])
def s16(f, t, cam):
    un = 1.0
    nod = 5 * math.sin(t * 6) if t > 43.0 else 0
    gp = P(t, 0, 'smile' if t < 43.4 else 'smug', face=-1, tilt=nod, look=(-0.6, 0.3), arms={'l': (-70, 40), 'r': (30, 148)})
    put_actor(f, A('grace_old'), gp, 1130, 1760, cam, un)
    # coins falling into the jar
    for i in range(7):
        t0 = 41.9 + i * 0.1
        if t < t0: continue
        k = min(1, (t - t0) / 0.45)
        y = 650 + (1150 - 650) * k * k
        if k < 1:
            put_sprite(f, 'coin', s_coin, 560 + (i % 3 - 1) * 30, y, cam, 1.0, angle=i * 50 + t * 300)
    put_sprite(f, 'jar', s_jar, 560, 1305, cam, 1.0, (0.5, 1.0))
    # certificate stack grows
    n = 0 if t < 43.0 else min(6, 1 + int((t - 43.0) / 0.1))
    for i in range(n):
        put_sprite(f, 'cert', s_certificate(), 860 + (i % 2) * 8, 1290 - i * 26, cam, 0.55, (0.5, 1.0), angle=(i % 3 - 1) * 3)
    if t > 42.2:
        ui_text(f, '+ DIVIDENDS', W / 2, 330, 84, (250, 244, 230), s=pop(u(t, 42.2, 0.3)))


# 17 -- night, the twist begins ------------------------------------------------------------
@shot(44.35, 46.80, 'night', [(44.35, 640, 1300, 1.08), (46.8, 620, 1330, 1.35)])
def s17(f, t, cam):
    un = 0.8
    put_sprite(f, 'ach_b', s_armchair_back, 620, 1800, cam, 1.15, (0.5, 1.0))
    sip = ease(u(t, 45.2, 0.4)) * (1 - ease(u(t, 46.1, 0.4)))
    gp = P(t, 0, 'peace' if sip > 0.5 else 'smile', legs='sit', hidden_legs=True, look=(0.3, 0),
           arms={'l': (-30, 120), 'r': (40 - 10 * sip, 70 - 110 * sip)})
    gh = put_actor(f, A('grace_old'), gp, 620, 1730, cam, un)
    held(f, gh, 'r', 'cup', s_cup, cam, 0.7, dy=-10)
    put_sprite(f, 'ach_f', s_armchair_front, 620, 1800, cam, 1.15, (0.5, 1.0))


# 18 -- the will ----------------------------------------------------------------------------
@shot(46.80, 48.40, 'lawyer_desk', [(46.8, 740, 1210, 1.1), (48.4, 760, 1200, 1.18)])
def s18(f, t, cam):
    un = 0.85
    lp = P(t, 11, 'wow' if t > 47.65 else 'neutral', hidden_legs=True, face=-1, look=(-0.5, 0.3),
           arms={'l': (-70, 90) if t > 47.6 else (-30, 148), 'r': (30, 148)})
    lh = put_actor(f, A('lawyer'), lp, 1040, 1640, cam, 0.95)
    put_sprite(f, 'desk1100', s_desk_front(1000), 1040, 1820, cam, 1.0, (0.5, 1.0))
    k = ease(u(t, 47.1, 0.5))
    gp = P(t, 0, 'smile', arms={'r': (90 + 70 * k, 60 - 20 * k), 'l': (-30, 148)}, look=(0.6, 0.2))
    gh = put_actor(f, A('grace_old'), gp, 470, 1900, cam, 1.0)
    a = s2w(cam, *hand(gh, 'r'))
    b = (800, 1372)
    ex = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    put_sprite(f, 'env', s_envelope, ex[0], ex[1], cam, 0.75)


# 19 -- 100 candles go out ------------------------------------------------------------------
@shot(48.40, 50.05, 'cake', [(48.4, 600, 1120, 1.25), (50.05, 600, 1080, 1.42)])
def s19(f, t, cam):
    put_sprite(f, 'cake', s_cake, 600, 1335, cam, 1.0, (0.5, 1.0))
    for i, ch in enumerate('100'):
        x = 520 + i * 80
        put_sprite(f, 'cand_' + ch, s_candle(ch), x, 1100, cam, 0.62, (0.5, 1.0))
        if t < 49.35:
            fl = 1 + 0.08 * math.sin(t * 25 + i)
            put_sprite(f, 'flame2', s_flame2, x, 990, cam, 0.62 * fl, (0.5, 1.0))
        else:
            k = u(t, 49.35, 0.7)
            put_sprite(f, 'smoke', s_smoke, x + 10 * math.sin(t * 3 + i), 985 - 80 * k, cam, 0.6, (0.5, 1.0), alpha=1 - k * 0.8)


# 20 -- the college & students she'd never meet ------------------------------------------------
@shot(50.05, 54.35, 'campus', [(50.05, 850, 1000, 0.92), (51.4, 850, 1500, 0.95), (54.35, 850, 1610, 1.04)])
def s20(f, t, cam):
    k = ease(u(t, 50.3, 2.6))
    y = 1700 + 380 * k
    un = 0.5 + 0.3 * k
    walking = t < 52.9
    for i, (name, x0, seed) in enumerate((('maya', 560, 20), ('leo', 850, 21), ('sofia', 1140, 22))):
        x = 850 + (x0 - 850) * (0.75 + 0.6 * k)
        e = 'wow' if t > 52.42 else 'happy' if t > 51.5 else 'smile'
        toss = ease(u(t, 53.15, 0.25))
        pose = P(t, seed, e, look=(0, -0.8) if t > 52.42 else (0, 0))
        if walking:
            pose.update(walk_pose(1300 * k, 0.55 * (1 + k)))
        if t > 52.9:
            pose['arms'] = {'l': (-90, 60 - 260 * toss), 'r': (90, 60 - 260 * toss)}
        h = put_actor(f, A(name), pose, x, y, cam, un)
        mx, my = s2w(cam, *hand(h, 'r'))
        if t < 53.2:
            put_sprite(f, 'mb', s_mortarboard, mx, my - 20, cam, 0.7 * un / 0.55, angle=10)
        else:
            fl = t - 53.2
            put_sprite(f, 'mb', s_mortarboard, mx + (i - 1) * 60 * fl, my - 700 * fl + 300 * fl * fl, cam, 0.7 * un / 0.55, angle=10 + 260 * fl * (i - 1 or 1))
    if t > 51.5:
        for i in range(8):
            ph = (t * 0.8 + i / 8) % 1
            sx = 160 + (i * 137) % 760
            put_ui(f, 'spark', s_sparkle, sx, 420 + (i * 211) % 600 - 80 * ph, s=1.4 * math.sin(ph * math.pi))


# 21 -- reading the will: nobody had a clue ----------------------------------------------------
@shot(54.35, 58.0, 'lawyer_office', [(54.35, 860, 1180, 1.0), (56.4, 860, 1170, 1.0), (57.1, 860, 1140, 1.05), (58.0, 860, 1130, 1.06)])
def s21(f, t, cam):
    un = 0.8
    sh = t > 56.5
    hp = P(t, 1, 'wow' if sh else 'neutral', look=(0.5, 0), arms={'l': (-110, -60), 'r': (110, -60)} if sh else None, lean=-4 if sh else 0)
    put_actor(f, A('hal'), hp, 470, 1800, cam, un)
    bp = P(t, 2, 'shock' if sh else 'neutral', look=(-0.5, 0), arms={'l': (-60, -150), 'r': (60, -150)} if sh else None, lean=4 if sh else 0)
    put_actor(f, A('bev'), bp, 1250, 1800, cam, un)
    lp = P(t, 11, 'neutral', talk=(54.5, 56.3), arms={'l': (-60, 40), 'r': (60, 40)}, look=(0, 0.6))
    lh = put_actor(f, A('lawyer'), lp, 860, 1760, cam, un)
    lx, ly = hand(lh, 'l'); rx, ry = hand(lh, 'r')
    wx, wy = s2w(cam, (lx + rx) / 2, (ly + ry) / 2)
    put_sprite(f, 'will', s_paper, wx, wy, cam, 0.75, (0.5, 0.65))
    if t > 56.55:
        ui_text(f, '$7,000,000', W / 2, 340, 130, s=pop(u(t, 56.55, 0.3)))
        for x in (470, 1250):
            sx, sy = world_to_screen(cam, x, 1800 - 702 * un)
            put_ui(f, 'q', s_question, sx + 80, sy - 60, s=0.8 * pop(u(t, 56.6, 0.3)))


# ================================================================= captions
CUES = [(0.00, "Do you know why"), (0.60, "a woman who"), (1.24, "never owned a car..."), (2.62, "died with seven million dollars"),
        (4.58, "that nobody knew about?"), (7.06, "Grace Groner."), (8.32, "She lived alone"), (8.86, "in a one-bedroom house"),
        (9.84, "in Illinois."), (10.82, "Bought her clothes"), (11.40, "at rummage sales."), (13.00, "So where'd"),
        (13.74, "seven million dollars"), (14.40, "come from?"), (15.98, "The lottery?"), (17.14, "No."), (18.00, "A rich husband?"),
        (19.10, "She never married."), (20.38, "Family money?"), (21.42, "She was an orphan"), (22.08, "at twelve."),
        (23.50, "It came from something"), (24.56, "she bought in 1935..."), (26.16, "for..."), (27.22, "a hundred and eighty"),
        (27.95, "bucks."), (29.32, "Three shares of stock"), (30.50, "in Abbott,"), (31.56, "the company where she"),
        (32.18, "worked as a secretary."), (33.94, "And she never sold them."), (35.62, "Not in the Depression."),
        (36.82, "Not in World War Two."), (37.92, "Not in a single crash."), (39.82, "For seventy-five years."),
        (41.90, "Every dividend?"), (43.02, "Straight back in."), (44.76, "But here's the part"), (45.58, "that got me."),
        (47.06, "She didn't keep it."), (48.64, "When she died"), (49.18, "at a hundred,"), (50.22, "almost all of it"),
        (50.98, "went to her old college,"), (52.42, "for students"), (52.78, "she'd never meet."), (54.52, "And until they"),
        (55.10, "read her will..."), (56.52, "nobody had a clue.")]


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
