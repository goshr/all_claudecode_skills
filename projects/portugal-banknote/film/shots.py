"""Shot timeline for the Portugal banknote heist (Alves dos Reis, 1925). Beats timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from props import *
from chars import C

DUR = 56.2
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





# ================================================================= Portugal helpers
GOLD, RED, GREEN, WHITE = (244, 196, 64), (236, 80, 70), (120, 220, 120), (250, 244, 230)
NOTE = s_escudo()
CONTRACT = s_contract()
CERT = s_certificate('BANCO DE PORTUGAL', 'ONE SHARE')
FIST = lambda sides: dict(fn=lambda *a: None, sides=sides)  # empty hands closed into fists (gripping bars)


def label_over(f, cam, wx, wy, text, size=58, col=WHITE, t=0, t0=0):
    sx, sy = world_to_screen(cam, wx, wy)
    ui_text(f, text, sx, sy, size, col, s=pop(u(t, t0, 0.25)))


def flying_notes(f, cam, t, t0, x0, y0, n=40, floor=2200, scale=0.32, spread=900, seed=1):
    """Banknotes burst from (x0,y0), flutter and settle on the floor."""
    for i in range(n):
        r = random.Random(seed * 1000 + i)
        st = t0 + i * 0.025
        if t < st: continue
        dt = t - st
        vx = r.uniform(-1, 1) * spread; vy = r.uniform(700, 1500)
        x = x0 + vx * dt * math.exp(-dt * 0.6)
        y = min(floor - r.uniform(0, 160), y0 - vy * dt + 900 * dt * dt)
        a = r.uniform(-180, 180) + 220 * dt * (1 if i % 2 else -1) * (0 if y >= floor - 170 else 1)
        put_sprite(f, 'note_s', NOTE, x, y, cam, scale, angle=a)


def notes_rain(f, t, t0, n=24, seed=3, scale=0.28):
    """Screen-space notes drifting down (in front of everything)."""
    for i in range(n):
        r = random.Random(seed * 100 + i)
        ph = (t - t0) * r.uniform(0.35, 0.6) + r.random()
        y = -150 + (ph % 1.0) * (H + 300)
        x = r.uniform(60, W - 60) + 60 * math.sin(ph * 6 + i)
        put_ui(f, 'note_s', NOTE, x, y, s=scale * 2, angle=40 * math.sin(ph * 5 + i), clamp=False)


def handover(t, ta, tb):
    """reach (giver arm out), take (receiver reaches), back (receiver pulls it in), passed flag."""
    reach = ease(u(t, ta, 0.4)) * (1 - ease(u(t, tb + 0.15, 0.35)))
    take = ease(u(t, ta + 0.3, 0.3)); back = ease(u(t, tb + 0.15, 0.4))
    return reach, take, back, t > tb


# 1 -- Lisbon, 1925: tram and street life ------------------------------------------------------------
@shot(0.0, 1.80, 'lisbon_street', [(0.0, 1200, 1300, 0.95), (1.80, 1200, 1340, 1.02)])
def p01(f, t, cam):
    put_sprite(f, 'tram', s_tram, 2300 - 520 * t, 2110, cam, 1.15, (0.5, 1.0))
    for name, x0, sp_, seed, face in (('cit_old', 760, 60, 60, 1), ('cit_cap', 1300, -80, 59, -1), ('cit_cloche', 1640, -50, 58, -1)):
        d = abs(sp_) * t
        put_actor(f, A(name), P(t, seed, 'smile', **walk_pose(d, 0.85, face)), x0 + sp_ * t, 2200, cam, 0.85)
    k = ease_out(u(t, 0.1, 0.35))
    put_ui(f, 'b_lis', s_banner('LISBON, 1925', 760), W / 2, -120 + 450 * k, s=1.0, angle=2 * (1 - k))


# 2 -- a 28-year-old con man flooded Portugal with fake cash -----------------------------------------------
@shot(1.80, 6.30, 'lisbon_street', [(1.80, 1000, 1470, 1.1), (3.40, 1000, 1460, 1.1), (4.80, 1100, 1350, 0.92), (6.30, 1100, 1340, 0.95)])
def p02(f, t, cam):
    walk = t < 2.9
    x = 620 + 380 * ease(u(t, 1.8, 1.1))
    lift = ease(u(t, 3.2, 0.3))
    if walk:
        pose = P(t, 51, 'smug', **walk_pose(380 * ease(u(t, 1.8, 1.1)), 1.05))
        pose['arms'] = {'l': (-30, 148), 'r': (34, 150)}
    else:
        pose = P(t, 51, 'grin' if t > 3.4 else 'smug', look=(0.2, -0.3), arms={'l': (-30, 148), 'r': (80 + 40 * lift, 150 - 330 * lift)})
    pose['holds'] = [grip('suitcase', s_suitcase, cam, 0.62, 'r', anchor=(0.5, 0.18))]
    h = put_actor(f, A('reis'), pose, x, 2150, cam, 1.05)
    if t > 3.42:
        cx, cy = s2w(cam, *hand(h, 'r'))
        flying_notes(f, cam, t, 3.42, cx, cy + 40, n=46, floor=2240)
    for name, x0, seed, face in (('cit_old', 420, 60, 1), ('cit_cap', 1500, 59, -1), ('cit_cloche', 1760, 58, -1)):
        up = t > 3.9
        put_actor(f, A(name), P(t, seed, 'wow' if up else 'neutral', face=face, look=(0.3 * face, -0.6 if up else 0),
                                arms={'l': (-90, -160), 'r': (90, -160)} if up else None), x0, 2200, cam, 0.9)
    if t > 1.86:
        sx, sy = world_to_screen(cam, x, 2150 - 830)
        ui_text(f, 'AGE 28', sx + 250, sy - 90, 64, WHITE, s=pop(u(t, 1.86, 0.25)), alpha=1 - u(t, 3.3, 0.2))
    if t > 4.84: ui_text(f, 'FAKE CASH?', W / 2, 330, 120, RED, s=pop(u(t, 4.84, 0.25)))


# 3 -- except every single bill was 100% real ---------------------------------------------------------------
@shot(6.30, 11.62, 'desk_top', [(6.30, 700, 1000, 1.0), (11.62, 700, 980, 1.16)])
def p03(f, t, cam):
    put_sprite(f, 'note_big', NOTE, 700, 1000, cam, 1.55, angle=-3)
    mx = 420 + 520 * (0.5 - 0.5 * math.cos((t - 6.3) * 1.3))
    sx, sy = world_to_screen(cam, mx, 1000 + 60 * math.sin((t - 6.3) * 2.1))
    put_ui(f, 'magnifier', s_magnifier, sx + 60, sy + 60, s=1.6)
    if t > 7.32: ui_text(f, 'EVERY SINGLE BILL', W / 2, 300, 84, WHITE, s=pop(u(t, 7.32, 0.25)))
    if t > 8.36:
        put_ui(f, 'real', s_bigtext('100% REAL', 140, GREEN), W / 2, 1300, s=1.0 * (2.2 - 1.2 * pop(u(t, 8.36, 0.22))), angle=-8)


# 4 -- Artur Alves dos Reis didn't print money in a basement ------------------------------------------------------
@shot(11.62, 15.02, 'basement', [(11.62, 820, 1250, 1.0), (15.02, 980, 1240, 1.06)])
def p04(f, t, cam):
    wag = math.sin((t - 13.0) * 10) if 13.0 < t < 14.4 else 0
    put_actor(f, A('reis_bare'), P(t, 51, 'smug', talk=(13.0, 14.4), look=(0.4, 0),
                                   arms={'l': (-30, 148), 'r': (70 + 20 * wag, -80)} if t > 12.9 else {'l': (-60, 60), 'r': (60, 60)}), 760, 1990, cam, 1.08)
    put_sprite(f, 'handpress', s_handpress, 1260, 1990, cam, 1.0, (0.5, 1.0))
    k = ease_out(u(t, 11.66, 0.35))
    put_ui(f, 'b_reis', s_banner('ARTUR ALVES DOS REIS', 980), W / 2, -140 + 470 * k, s=1.0)
    if t > 14.26:
        sx, sy = world_to_screen(cam, 1260, 1830)
        stamp_x(f, t, 14.26, sx, sy, 0.9)


# 5 -- he forged a government contract ---------------------------------------------------------------------
@shot(15.02, 18.42, 'reis_office', [(15.02, 900, 1320, 1.0), (18.42, 880, 1260, 1.18)])
def p05(f, t, cam):
    put_sprite(f, 'contract_desk', CONTRACT, 780, 1520, cam, 0.62, angle=-80)
    if t > 16.9: put_sprite(f, 'sealmark', s_seal(True), 760, 1530, cam, 0.5 * pop(u(t, 16.9, 0.18)))
    if t < 16.0:  # signing with the pen
        wr = math.sin((t - 15.0) * 14)
        arms = {'l': (-40, 120), 'r': (40 + 10 * wr, 135)}
        holds = [grip('pen', s_pen, cam, 0.42, 'r', anchor=(0.5, 0.5))]
    elif t < 17.34:  # lift the seal ... and slam it at 16.9
        lift = ease(u(t, 16.05, 0.4)) * (1 - ease_in(u(t, 16.72, 0.18)))
        arms = {'l': (-40, 120), 'r': (40, 135 - 200 * lift)}
        holds = [grip('seal', s_seal(), cam, 0.6, 'r', anchor=(0.5, 0.35))]
    else:  # hold the finished contract up, both hands
        up = ease(u(t, 17.34, 0.35))
        arms = {'l': (-70, 100 - 120 * up), 'r': (70, 100 - 120 * up)}
        holds = [grip('contract', CONTRACT, cam, 0.42, both=True, anchor=(0.5, 0.75))]
    shake = 8 * math.sin(t * 80) * math.exp(-(t - 16.9) * 12) if t > 16.9 else 0
    put_actor(f, A('reis_bare'), P(t, 51, 'sly' if t < 17.3 else 'grin', look=(0, 0.6) if t < 17.3 else (0.3, 0), arms=arms, holds=holds), 900, 1880, cam, 1.05)
    put_sprite(f, 'desk_f', s_desk_front(1000), 900 + shake, 1990, cam, 1.0, (0.5, 1.0))
    if t > 15.22: ui_text(f, 'FORGED', W / 2, 320, 130, RED, s=pop(u(t, 15.22, 0.25)))
    if t > 16.32: ui_text(f, 'GOVERNMENT CONTRACT', W / 2, 450, 70, WHITE, s=pop(u(t, 16.32, 0.25)))


# 6a -- the actual London firm ---------------------------------------------------------------------------
@shot(18.42, 19.90, 'london_street', [(18.42, 900, 1150, 0.98), (19.90, 1200, 1180, 1.02)])
def p06a(f, t, cam):
    x = 640 + 300 * (t - 18.42)
    put_actor(f, A('reis'), P(t, 51, 'smug', holds=[grip('contract', CONTRACT, cam, 0.42, 'r', anchor=(0.5, 0.7))],
                              **{**walk_pose(300 * (t - 18.42), 1.0), 'arms': {'l': (-30, 148), 'r': (60, 60)}}), x, 2000, cam, 1.0)
    ui_text(f, 'LONDON', W / 2, 330, 120, WHITE, s=pop(u(t, 18.5, 0.25)))


# 6b -- the firm that printed Portugal's official currency: the handover -----------------------------------------
@shot(19.90, 22.00, 'waterlow_office', [(19.90, 900, 1290, 1.05), (22.00, 900, 1270, 1.14)])
def p06b(f, t, cam):
    reach, take, back, passed = handover(t, 19.95, 20.55)
    wp = P(t, 52, 'happy' if passed else 'neutral', face=-1, look=(-0.4, 0.3 if passed else 0),
           arms={'l': (-30 - 140 * take + 80 * back, 148 - 110 * take - 20 * back), 'r': (30 - 60 * back, 148 - 140 * back)},
           holds=[grip('contract', CONTRACT, cam, 0.42, both=True, anchor=(0.5, 0.75))] if passed else None)
    put_actor(f, A('waterlow'), wp, 1150, 1950, cam, 1.0)
    rp = P(t, 51, 'grin', look=(0.6, 0), arms={'l': (-30, 148), 'r': (40 + 150 * reach, 110 - 50 * reach)},
           holds=None if passed else [grip('contract', CONTRACT, cam, 0.42, 'r', anchor=(0.15, 0.6))])
    put_actor(f, A('reis'), rp, 680, 1950, cam, 1.0)
    ui_text(f, 'WATERLOW & SONS', W / 2, 300, 96, GOLD, s=pop(u(t, 19.95, 0.25)))
    if t > 20.62: ui_text(f, "PORTUGAL'S REAL PRINTER", W / 2, 420, 66, WHITE, s=pop(u(t, 20.62, 0.25)))


# 7 -- using the real plates, paper and ink ------------------------------------------------------------------
@shot(22.00, 24.62, 'print_hall', [(22.00, 1200, 1300, 0.95), (22.74, 1200, 1285, 1.02), (23.44, 1200, 1272, 1.08), (23.90, 1200, 1262, 1.13), (24.62, 1200, 1255, 1.17)])
def p07(f, t, cam):
    show = ease(u(t, 22.6, 0.3))
    put_actor(f, A('foreman'), P(t, 53, 'happy', look=(0, 0), arms={'l': (-70, 100 - 140 * show), 'r': (70, 100 - 140 * show)},
                                 holds=[grip('plate', s_plate, cam, 0.62, both=True, anchor=(0.5, 0.8))] if t > 22.6 else None), 1200, 1980, cam, 1.08)
    for i, (t0, key, b, lab) in enumerate(((22.74, 'plate', s_plate, 'PLATES'), (23.44, 'ream', s_ream, 'PAPER'), (23.90, 'ink', s_inkcan, 'INK'))):
        if t < t0: continue
        x = 220 + 320 * i
        put_ui(f, key + '_c', b, x, 470, s=0.7 * pop(u(t, t0, 0.25)))
        ui_text(f, lab, x, 610, 60, GOLD, s=pop(u(t, t0, 0.25)))
    ui_text(f, 'THE REAL', W / 2, 270, 90, WHITE, s=pop(u(t, 22.26, 0.25)) if t > 22.26 else 0)


# 8 -- they printed him 200,000 notes ------------------------------------------------------------------------
@shot(24.62, 27.24, 'print_hall', [(24.62, 1950, 1300, 1.12), (27.24, 1750, 1250, 0.96)])
def p08(f, t, cam):
    for i in range(14):  # notes stream out of the press
        ph = ((t - 24.62) * 1.6 + i / 14) % 1
        put_sprite(f, 'note_s', NOTE, 1650 - 560 * ph, 1100 + 300 * ph * ph, cam, 0.3, angle=-20 + 50 * ph)
    hgt = int(2 + 14 * ease(u(t, 24.7, 2.3)))
    for k in range(hgt):
        put_sprite(f, 'note_s', NOTE, 1080 + (k % 2) * 6, 1690 - k * 22, cam, 0.36, angle=(k % 3 - 1) * 2)
    put_actor(f, A('foreman'), P(t, 53, 'grin', face=-1, look=(-0.4, 0.3), arms={'l': (-60, 40), 'r': (40, 148)}), 1500, 1960, cam, 1.0)
    if t > 25.36:
        k = ease_out(u(t, 25.4, 0.9))
        ui_text(f, '{:,}'.format(int(200000 * k / 1000) * 1000), W / 2, 330, 140, GOLD, s=pop(u(t, 25.36, 0.25)))
        ui_text(f, 'NOTES', W / 2, 470, 80, WHITE, s=pop(u(t, 25.6, 0.25)) if t > 25.6 else 0)


# 9 -- nearly 1% of Portugal's entire economy -------------------------------------------------------------------
MAPPTS = [(random.Random(i).uniform(400, 700), random.Random(i + 50).uniform(350, 1700)) for i in range(60)]


@shot(27.24, 31.26, 'portugal_map', [(27.24, 480, 1050, 1.35), (31.26, 700, 1000, 0.98)])
def p09(f, t, cam):
    for i, (x, y) in enumerate(MAPPTS):
        if x > 380 + (720 - 380) * (y - 220) / 1560 + 120 or x < 360: continue  # keep inside Portugal
        t0 = 27.3 + i * 0.03
        if t > t0: put_sprite(f, 'note_s', NOTE, x, y - 200 * (1 - ease_out(u(t, t0, 0.3))), cam, 0.22, angle=(i * 37) % 60 - 30)
    if t > 27.72:
        put_ui(f, 'pie', s_pie, 820, 640, s=1.2 * pop(u(t, 27.72, 0.3)))
        ui_text(f, 'NEARLY 1%', W / 2, 300, 130, GOLD, s=pop(u(t, 27.72, 0.25)))
    if t > 29.44: ui_text(f, 'OF THE WHOLE ECONOMY', W / 2, 1380, 72, WHITE, s=pop(u(t, 29.44, 0.25)))


# 10 -- inspectors couldn't spot a fake because there wasn't one ---------------------------------------------------
@shot(31.26, 35.32, 'bank_hall', [(31.26, 1000, 1310, 1.0), (35.32, 1000, 1190, 1.32)])
def p10(f, t, cam):
    shrug = ease(u(t, 33.7, 0.3))
    lk = math.sin((t - 31.3) * 3.2)
    e = 'doubt' if t > 33.68 else 'worried' if t > 32.2 else 'neutral'
    ip = P(t, 54, e, look=(0.6 * lk, 0.2), arms={'l': (-120 + 20 * shrug, 40 - 110 * shrug), 'r': (120 - 20 * shrug, 40 - 110 * shrug)},
           holds=[grip('note_s', NOTE, cam, 0.3, 'l', anchor=(0.8, 0.5)), grip('note_s', NOTE, cam, 0.3, 'r', anchor=(0.2, 0.5))])
    put_actor(f, A('inspector'), ip, 1000, 1960, cam, 1.08)
    if t > 31.36: ui_text(f, 'BANK INSPECTORS', W / 2, 300, 86, WHITE, s=pop(u(t, 31.36, 0.25)))
    if t > 33.68: ui_text(f, 'NO FAKE TO FIND', W / 2, 430, 100, GOLD, s=pop(u(t, 33.68, 0.25)))


# 11 -- instead of running, Reis opened his own bank -----------------------------------------------------------
@shot(35.32, 37.68, 'reis_bank', [(35.32, 900, 980, 0.95), (36.40, 900, 1440, 1.0), (37.68, 900, 1450, 1.04)])
def p11(f, t, cam):
    snap = t > 36.56
    for name, x, seed, face in (('cit_cap', 400, 59, 1), ('cit_cloche', 1400, 58, -1)):
        clap = snap and int(t * 8) % 2 == 0
        put_actor(f, A(name), P(t, seed, 'happy' if snap else 'smile', face=face, arms={'l': (40 if clap else -10, 40), 'r': (-40 if clap else 10, 40)}), x, 2120, cam, 0.92)
    if not snap:
        put_sprite(f, 'ribbon', s_note('', 900, (200, 40, 50), 10), 900, 1830, cam, 1.0)
    else:
        k = ease_in(u(t, 36.56, 0.5))
        put_sprite(f, 'ribbon', s_note('', 900, (200, 40, 50), 10), 650, 1830 + 200 * k, cam, 0.5, angle=-60 * k)
        put_sprite(f, 'ribbon', s_note('', 900, (200, 40, 50), 10), 1150, 1830 + 200 * k, cam, 0.5, angle=60 * k)
    cut = math.sin((t - 36.3) * 30) if 36.3 < t < 36.6 else 0
    put_actor(f, A('reis'), P(t, 51, 'grin' if snap else 'smug', look=(0, 0.4), arms={'l': (-30, 148), 'r': (70 + 10 * cut, 40)},
                              holds=[grip('scissors', s_scissors, cam, 0.42, 'r', anchor=(0.2, 0.5))]), 900, 2070, cam, 1.05)
    if snap: ui_text(f, 'HIS OWN BANK', W / 2, 330, 110, GOLD, s=pop(u(t, 36.6, 0.25)))


# 12 -- buying Portugal's central bank, to make the heist legal ---------------------------------------------------
@shot(37.68, 42.96, 'bop_facade', [(37.68, 900, 1420, 1.12), (42.96, 900, 1330, 0.96)])
def p12(f, t, cam):
    n = int(ease(u(t, 38.2, 4.0)) * 12)
    for k in range(n):
        put_sprite(f, 'cert_s', CERT, 1180 + (k % 3) * 18, 2050 - k * 40, cam, 0.55, angle=(k % 3 - 1) * 4)
    toss = (t * 1.5) % 1
    put_actor(f, A('reis'), P(t, 51, 'smug', face=1, look=(0.5, 0), arms={'l': (-60, 70), 'r': (80 + 70 * toss, 60 - 60 * toss)},
                              holds=[grip('cert_s', CERT, cam, 0.42, 'r', anchor=(0.2, 0.6))]), 800, 2100, cam, 1.05)
    if t > 38.42:
        pct = 0.42 * ease(u(t, 38.5, 3.5))
        ui_text(f, 'BUYING THE CENTRAL BANK', W / 2, 290, 74, WHITE, s=pop(u(t, 38.42, 0.25)))
        bar = Image.new('RGBA', (760, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
        d.rounded_rectangle((0, 0, 759, 59), 18, fill=(30, 26, 30, 230), outline=(250, 244, 230, 255), width=5)
        d.rounded_rectangle((8, 8, 8 + int(744 * pct), 51), 12, fill=GOLD + (255,))
        place(f, bar, W / 2, 400, (0.5, 0.5))
        UIBOX.append((W / 2 - 380, 370, W / 2 + 380, 430, 'bar'))
    if t > 41.0: ui_text(f, 'TO MAKE IT LEGAL', W / 2, 520, 92, GOLD, s=pop(u(t, 41.0, 0.25)))


# 13a -- one teller spotted two real bills ---------------------------------------------------------------------
@shot(42.96, 46.20, 'teller', [(42.96, 800, 1300, 1.0), (46.20, 800, 1220, 1.22)])
def p13a(f, t, cam):
    up = ease(u(t, 44.3, 0.35))
    lk = math.sin((t - 44.6) * 5) if t > 44.6 else 0
    rp = P(t, 55, 'shock' if t > 45.6 else 'neutral', look=(0.6 * lk, 0), arms={'l': (-60 - 70 * up, 100 - 170 * up), 'r': (60 + 70 * up, 100 - 170 * up)},
           holds=[grip('note_s', NOTE, cam, 0.3, 'l', anchor=(0.8, 0.6)), grip('note_s', NOTE, cam, 0.3, 'r', anchor=(0.2, 0.6))])
    put_actor(f, A('rosa'), rp, 800, 1900, cam, 1.08)
    put_sprite(f, 'cfront', s_counter_front, 800, 2010, cam, 0.62, (0.5, 1.0))
    if t > 43.68: ui_text(f, 'ONE TELLER', W / 2, 320, 100, WHITE, s=pop(u(t, 43.68, 0.25)))


# 13b -- the exact same serial number (insert) -----------------------------------------------------------------
@shot(46.20, 48.10, 'desk_top', [(46.20, 700, 1000, 1.0), (48.10, 700, 1000, 1.08)])
def p13b(f, t, cam):
    hl = t > 46.84
    for i, y in enumerate((760, 1260)):
        k = ease_out(u(t, 46.2 + i * 0.12, 0.3))
        put_sprite(f, 'note_hl' if hl else 'note_big', s_escudo(hl=True) if hl else NOTE, 700 + (1 - k) * (600 if i else -600), y, cam, 1.3, angle=(-3, 3)[i])
    if hl:
        ui_text(f, 'SAME SERIAL NUMBER', W / 2, 300, 90, RED, s=pop(u(t, 46.84, 0.25)))
        ui_text(f, '=', W / 2 + 230, 1010, 150, RED, s=pop(u(t, 46.9, 0.25)))


# 14 -- that single slip shattered trust in the currency -----------------------------------------------------------
@shot(48.10, 51.00, 'bank_hall', [(48.10, 1000, 1300, 0.96), (51.00, 1000, 1260, 1.1)])
def p14(f, t, cam):
    for i, (name, seed) in enumerate((('cit_cap', 59), ('cit_old', 60), ('cit_cloche', 58))):
        x = 200 + 380 * i + 260 * (t - 48.1)
        put_actor(f, A(name), P(t, seed, 'shock', **{**walk_pose(400 * (t - 48.1), 0.95), 'arms': {'l': (-90, -150), 'r': (90, -150)}}), x, 2050 + 30 * i, cam, 0.95)
    k = pop(u(t, 48.2, 0.25))
    split = ease_in(u(t, 49.6, 0.8))
    if split < 0.01:
        put_ui(f, 'note_big', NOTE, W / 2, 760, s=1.5 * k, angle=-4)
        if t > 48.72: put_ui(f, 'crack', s_crack, W / 2, 760, s=1.5 * pop(u(t, 48.72, 0.15)), clamp=False)
    else:
        for sgn in (-1, 1):
            put_ui(f, 'note_big', NOTE, W / 2 + sgn * 160 * split, 760 + 500 * split, s=1.5 * (1 - 0.3 * split), angle=-4 + sgn * 40 * split, clamp=False)
    if t > 49.14: ui_text(f, 'TRUST: SHATTERED', W / 2, 300, 96, RED, s=pop(u(t, 49.14, 0.25)))


# 15 -- helped spark a military coup ---------------------------------------------------------------------------
@shot(51.00, 53.10, 'lisbon_square', [(51.00, 1000, 1310, 0.98), (53.10, 1300, 1290, 1.05)])
def p15(f, t, cam):
    for i in range(4):
        x = 300 + 520 * i + 160 * (t - 51.0) - (900 if i == 3 else 0)
        put_actor(f, A('soldier'), P(t + i, 57, 'angry', **walk_pose(160 * (t - 51.0) + i * 40, 0.9)), x, 2000 + (i % 2) * 60, cam, 0.9)
    sal = ease(u(t, 51.5, 0.3))
    put_actor(f, A('general'), P(t, 56, 'angry', look=(0, 0), arms={'l': (-30, 148), 'r': (40 + 10 * sal, 148 - 300 * sal)}), 1250, 2140, cam, 1.08)
    if t > 51.94:
        ui_text(f, 'MILITARY COUP', W / 2, 300, 110, RED, s=pop(u(t, 51.94, 0.25)))
        ui_text(f, '1926', W / 2, 430, 90, WHITE, s=pop(u(t, 52.2, 0.25)) if t > 52.2 else 0)


# 16 -- and ended history's boldest heist --------------------------------------------------------------------
@shot(53.10, DUR, 'prison', [(53.10, 800, 1300, 1.0), (DUR, 800, 1250, 1.15)])
def p16(f, t, cam):
    put_actor(f, A('reis_jail'), P(t, 51, 'sly' if t > 54.6 else 'sad', look=(0, 0), arms={'l': (-95, -55), 'r': (95, -55)}, holds=[FIST(('l', 'r'))]), 800, 1960, cam, 1.08)
    put_ui(f, 'bars', s_bars, W / 2, H / 2, s=1.0 * 2 * 1.08, clamp=False)
    if t > 53.84: ui_text(f, "HISTORY'S BOLDEST HEIST", W / 2, 300, 80, GOLD, s=pop(u(t, 53.84, 0.25)))
    if t > 54.6: ui_text(f, 'SENTENCED: 20 YEARS', W / 2, 420, 60, WHITE, s=pop(u(t, 54.6, 0.25)))


# ================================================================= captions
CUES = [(0.00, "In 1925,"), (1.80, "a 28-year-old con man"), (3.42, "flooded Portugal with fake cash."), (6.30, "Except every single bill"),
        (8.02, "was 100% real."), (11.62, "Artur Alves dos Reis"), (13.06, "didn't print money in a basement."),
        (15.02, "He forged a government contract"), (16.96, "and hired the actual London firm"), (19.16, "that printed Portugal's"),
        (20.62, "official currency."), (22.00, "Using the real plates,"), (23.44, "paper, and ink,"), (24.62, "they printed him 200,000 notes,"),
        (27.24, "nearly 1% of Portugal's"), (29.44, "entire economy."), (31.26, "Bank inspectors couldn't spot a fake"),
        (32.74, "because there wasn't one."), (35.32, "Instead of running,"), (36.54, "Reis opened his own bank"),
        (37.68, "and started buying"), (38.96, "Portugal's central bank"), (40.30, "to make his heist legal."),
        (42.96, "Then one teller spotted"), (44.38, "two real bills"), (45.60, "with the exact same serial number."),
        (48.10, "That single slip"), (49.14, "shattered trust in the currency,"), (51.00, "helped spark a military coup,"),
        (53.10, "and ended history's boldest heist.")]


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
    FACES.clear(); UIBOX.clear()
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    txt = caption_at(t)
    frame = film_look(frame, t).convert('RGBA')
    if txt: draw_caption(frame, txt)  # captions stay crisp, after the film pass
    return frame.convert('RGB')
