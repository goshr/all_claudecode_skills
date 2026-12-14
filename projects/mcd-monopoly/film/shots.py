"""Shot timeline: McDonald's Monopoly scam (Uncle Jerry). Beats locked to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from mprops import *
from chars import C

DUR = 45.2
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


# ================================================================= McDonald's Monopoly helpers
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


def piece_in(f, cam, wx, wy, s, alpha=1.0, angle=0):
    put_sprite(f, 'piece_bw', s_piece('BOARDWALK', '$1,000,000'), wx, wy, cam, s, alpha=alpha, angle=angle)


# ================================================================= SHOTS
# 1 -- That McDonald's Monopoly prize you never won? ----------------------------------------------------------------
LOOPCAM = (900, 1350, 1.0)
CUP = (770, 1640)       # where the customer holds the soda cup (world)


def customer_peel(f, t, cam, t0, fresh_at=None):
    """Customer holds a soda cup in his left hand; the right hand peels the game sticker: TRY AGAIN."""
    reach = ease(u(t, t0, 0.3)); pull = ease(u(t, t0 + 0.4, 0.3))
    back = ease(u(t, fresh_at, 0.25)) if fresh_at else 0
    rest = (1030, 1820)
    on = (CUP[0] + 20, CUP[1] - 10)
    away = (1050, 1520)
    rh = _lp(_lp(_lp(rest, on, reach), away, pull), rest, back)
    sad = t > t0 + 0.9 and not back
    pose = arm_to('you', P(t, 92, 'doubt' if sad else 'happy', look=(-0.3, 0.6) if not pull else (0.4, 0.1)), 900, 2190, cam, 1.25,
                  {'l': CUP, 'r': rh})
    holds = [grip('soda', s_soda, cam, 0.55, 'l', anchor=(0.5, 0.62))]
    if pull > 0.05 and back < 0.95:
        holds.append(grip('try_s', s_tryagain, cam, 0.32, 'r', anchor=(0.3, 0.5)))
    pose['holds'] = holds
    actor(f, 'you', pose, 900, 2190, cam, 1.25)
    if t > t0 + 0.6 and not back:
        k = pop(u(t, t0 + 0.6, 0.25))
        put_ui(f, 'try_big', s_tryagain, W / 2, 430, s=2.2 * k, angle=-6)


@shot(0.0, 2.20, 'restaurant', [(0.0, *LOOPCAM), (2.20, 900, 1335, 1.08)])
def m01(f, t, cam):
    customer_peel(f, t, cam, 0.25)


# 2 -- It was gone before you ever bought the fries ------------------------------------------------------------------
@shot(2.20, 4.30, 'restaurant', [(2.20, 420, 880, 1.55), (4.30, 430, 900, 1.72)])
def m02(f, t, cam):
    if t < 2.7:   # the $1,000,000 piece glows over the poster, then vanishes
        k = pop(u(t, 2.22, 0.2)) * (1 - ease_in(u(t, 2.48, 0.22)))
        put_ui(f, 'piece_ui', s_piece('BOARDWALK', '$1,000,000'), W / 2, 880, s=2.6 * k, angle=-4)
    if 2.48 < t < 3.1:
        for i in range(8):
            a = i * TAU / 8; d_ = 60 + 260 * ease_out(u(t, 2.48, 0.5))
            put_ui(f, 'spark', s_sparkle, W / 2 + d_ * math.cos(a), 880 + d_ * math.sin(a), s=0.8 * (1 - u(t, 2.6, 0.5)), clamp=False)
    if t > 2.5: ui_text(f, 'GONE', W / 2, 420, 200, RED, s=pop(u(t, 2.5, 0.25)))
    if t > 3.28:
        k = ease_out(u(t, 3.28, 0.35))
        put_ui(f, 'fries_ui', s_fries, 760, 2200 - 900 * k, s=1.35)


# 3 -- Watch one man in the next ten seconds. Almost everyone misses him ----------------------------------------------------
CROWD_B = (('leo', 21, 790), ('jerry', 91, 1110), ('bev', 14, 1430))
CROWD_F = (('you', 92, 640), ('girl', 93, 955), ('hal', 13, 1270), ('maya', 20, 1585))
RING3 = [(4.34, 'you'), (4.85, 'girl'), (5.3, 'leo'), (5.75, 'hal'), (6.2, 'bev'), (6.62, 'jerry'), (7.05, 'maya')]


@shot(4.30, 7.85, 'restaurant', [(4.30, 1110, 1500, 0.76), (7.85, 1110, 1490, 0.8)])
def m03(f, t, cam):
    for name, seed, x in CROWD_B:
        actor(f, name, P(t, seed, 'smug' if name == 'jerry' else 'neutral', look=(0, 0.1)), x, 1890, cam, 0.95)
    for name, seed, x in CROWD_F:
        actor(f, name, P(t, seed, 'neutral', look=(0, 0.1)), x, 2330, cam, 1.05)
    if t > 4.34:   # the search ring glides face to face; it slides past Jerry without stopping
        # hops face to face: a quick 0.18 s glide, then it sits dead-centre on that face (eyes/nose, not hair)
        i = max(k for k, (tt, _) in enumerate(RING3) if t >= tt)
        cx, cy, cr = FC[RING3[i][1]]
        if i > 0 and t < RING3[i][0] + 0.18:
            px, py, pr = FC[RING3[i - 1][1]]; k = ease(u(t, RING3[i][0], 0.18))
            cx, cy, cr = px + (cx - px) * k, py + (cy - py) * k, pr + (cr - pr) * k
        ring(f, cx, cy + 0.08 * cr, 1.2 * cr, alpha=min(1, u(t, 4.34, 0.2)))


# 4 -- The million-dollar pieces were locked in sealed envelopes ---------------------------------------------------------
@shot(7.85, 10.55, 'secure', [(7.85, 820, 1330, 1.05), (10.55, 800, 1320, 1.16)])
def m04(f, t, cam):
    CX, CY, U, PX, PY = 760, 1720, 1.05, 760, 1450
    slide = ease(u(t, 8.16, 0.6))                      # the gold piece slides into the open envelope
    pre = ease(u(t, 9.1, 0.3))                         # wax-seal stamper comes down
    lift = ease(u(t, 9.3, 0.25)) * (1 - ease_in(u(t, 9.52, 0.16)))
    away = ease(u(t, 9.85, 0.35))
    hit = (PX + 40, PY - 60)
    rh = _lp(_lp(_lp((880, 1610), hit, pre), (900, 1260), lift), (960, 1330), away)
    lh = (PX - 60, PY + 70)
    pose = arm_to('clerk', P(t, 74, 'neutral' if t < 9.7 else 'happy', look=(0, 0.7)), CX, CY, cam, U, {'l': lh, 'r': rh})
    sealed = t > 9.68
    pose['holds'] = [grip('env_s' if sealed else 'env_o', (lambda: s_env(True)) if sealed else (lambda: s_env(False)), cam, 0.5, 'l', anchor=(0.12, 0.8)),
                     grip('sealer', s_seal(False), cam, 0.6, 'r', anchor=(0.5, 0.15))]
    if slide < 1:   # piece goes in from the right, disappears into the envelope
        put_sprite(f, 'piece_bw', s_piece('BOARDWALK', '$1,000,000'), 1150 - 350 * slide, 1330 + 120 * slide, cam, 0.42,
                   alpha=1 - ease_in(u(t, 8.6, 0.2)), angle=10 * (1 - slide))
    actor(f, 'clerk', pose, CX, CY, cam, U)
    shake = 8 * math.sin(t * 80) * math.exp(-(t - 9.68) * 12) if sealed else 0
    put_sprite(f, 'desk_g', s_desk_front(1000, (140, 146, 156)), 760 + shake, 1990, cam, 1.0, (0.5, 1.0))
    if t > 8.16: ui_text(f, '$1,000,000', W / 2, 380, 130, GOLD, s=pop(u(t, 8.16, 0.25)))
    if t > 9.28: put_ui(f, 'lock', s_padlock, 880, 660, s=1.0 * pop(u(t, 9.28, 0.25)), angle=-8)
    if t > 9.72: ui_text(f, 'SEALED', W / 2, 560, 110, RED, s=pop(u(t, 9.72, 0.25)))


# 5 -- guarded by an ex-cop, head of security, Jerry Jacobson -------------------------------------------------------------
JX5 = 1150


def jerry_env(t, cam, x, y, U, expr='neutral', look=(0, 0), face=-1, **kw):
    """Jerry holding a sealed envelope flat against his chest with both hands."""
    pose = P(t, 91, expr, face=face, look=look, **kw)
    cx = x
    pose = arm_to('jerry', pose, x, y, cam, U, {'l': (cx - 70, y - 470 * U / 1.15), 'r': (cx + 70, y - 470 * U / 1.15)})
    pose['holds'] = [grip('env_s', lambda: s_env(True), cam, 0.42, 'l', anchor=(0.5, 0.5), both=True)]
    return pose


@shot(10.55, 14.35, 'secure', [(10.55, 1020, 1390, 0.95), (12.4, 1060, 1370, 1.02), (14.35, 1080, 1350, 1.12)])
def m05(f, t, cam):
    for k in range(6):  # stack of sealed envelopes on the shelf behind
        put_sprite(f, 'env_s', lambda: s_env(True), 520 + (k % 2) * 30, 1560 - k * 40, cam, 0.42)
    walk = ease(u(t, 10.55, 0.7)); x = JX5 + 320 * (1 - walk)
    if walk < 1:
        pose = P(t, 91, 'neutral', **walk_pose(320 * walk, 1.15, face=-1))
        pose = arm_to('jerry', pose, x, 2120, cam, 1.15, {'l': (x - 70, 2120 - 470), 'r': (x + 70, 2120 - 470)})
        pose['holds'] = [grip('env_s', lambda: s_env(True), cam, 0.42, 'l', anchor=(0.5, 0.5), both=True)]
    else:
        pose = jerry_env(t, cam, x, 2120, 1.15, 'smug' if t > 13.3 else 'neutral', look=(-0.3, 0))
    actor(f, 'jerry', pose, x, 2120, cam, 1.15)
    if t > 11.28:
        fx, fy, fr = FC['jerry']
        if t < 13.2: put_ui(f, 'badge', s_badge, 190, 760, s=1.1 * pop(u(t, 11.28, 0.25)), angle=-8)
    a1 = 1 - ease(u(t, 13.1, 0.2))
    if t > 11.28 and a1 > 0: ui_text(f, 'EX-COP', W / 2, 380, 120, WHITE, s=pop(u(t, 11.28, 0.25)), alpha=a1)
    if t > 12.08 and a1 > 0: ui_text(f, 'HEAD OF SECURITY', W / 2, 520, 82, GOLD, s=pop(u(t, 12.08, 0.25)), alpha=a1)
    if t > 13.2:
        k = ease_out(u(t, 13.2, 0.35))
        put_ui(f, 'b_jerry', s_banner('JERRY JACOBSON', 820, NAVY), W / 2, -140 + 520 * k, s=1.0)
    if 13.3 < t < 14.3:   # the ring touches his face for a moment, then slides off (the planted clue)
        fx, fy, fr = FC['jerry']
        ring(f, fx, fy + 0.08 * fr, fr * 1.2, alpha=min(1, u(t, 13.3, 0.15)) * (1 - u(t, 14.0, 0.3)))


# 6 -- His job? Stop cheaters. Everyone trusted him -------------------------------------------------------------------
@shot(14.35, 17.45, 'hq', [(14.35, 960, 1390, 0.95), (17.45, 960, 1370, 1.0)])
def m06(f, t, cam):
    JX, EX, Y, U = 1265, 655, 2120, 1.1
    MX, MY = 965, 1700
    shake = 14 * math.sin((t - 16.3) * 22) if 16.3 < t < 17.1 else 0
    reach = ease(u(t, 15.95, 0.35))
    stop = ease(u(t, 15.04, 0.25)) * (1 - ease(u(t, 15.8, 0.2)))   # left palm up: "stop"
    eh = _lp((EX + 120, 1830), (MX - 10, MY + shake), reach)
    ep = arm_to('exec', P(t, 94, 'smile' if t > 16.0 else 'neutral', look=(0.5, 0)), EX, Y, cam, U, {'r': eh})
    ep['holds'] = [FIST(('r',))] if reach > 0.9 else None
    actor(f, 'exec', ep, EX, Y, cam, U)
    jl = _lp(_lp((JX - 130, 1830), (JX - 230, 1330), stop), (MX + 10, MY + shake), reach)
    jp = arm_to('jerry', P(t, 91, 'angry' if 15.0 < t < 15.9 else ('smile' if t > 16.0 else 'neutral'), face=-1, look=(-0.5, 0)),
                JX, Y, cam, U, {'l': jl})
    jp['holds'] = [FIST(('l',))] if reach > 0.9 else None
    actor(f, 'jerry', jp, JX, Y, cam, U)
    if 14.4 < t < 15.0: put_ui(f, 'q', s_question, 860, 520, s=1.0 * pop(u(t, 14.4, 0.25)), angle=8 * math.sin(t * 3))
    if 15.04 < t < 16.0: put_ui(f, 'sign_sc', s_sign('STOP CHEATERS'), 420, 420, s=1.2 * pop(u(t, 15.04, 0.25)), angle=-3)
    if t > 16.4: ui_text(f, 'TRUSTED', 430, 400, 130, GREEN, s=pop(u(t, 16.4, 0.25)))
    if t > 16.56: put_ui(f, 'chk', s_check, 430, 590, s=1.1 * pop(u(t, 16.56, 0.25)))


# 7 -- But big winners kept popping up, all strangely connected ----------------------------------------------------------
WINNERS = (('bev', 14, -118.2, 34.05, 17.84), ('hal', 13, -96.8, 32.8, 18.08), ('maya', 20, -84.4, 33.75, 18.48), ('leo', 21, -74.0, 40.7, 18.72))
HUB = (540, 1330)


@shot(17.45, 20.90, 'usmap', [(17.45, 800, 1100, 0.8), (20.90, 800, 1090, 0.84)])
def m07(f, t, cam):
    feet = []
    for name, seed, lon, lat, t0 in WINNERS:
        if t < t0: continue
        wx, wy = US(lon, lat)
        sx, sy = world_to_screen(cam, wx, wy)
        feet.append((sx, sy, t0))
        k = pop(u(t, t0, 0.3))
        actor(f, name, P(t, seed, 'grin', arms={'l': (-110, -120), 'r': (110, -120)}), wx, wy, cam, 0.5 * k + 0.001)
        fx, fy, fr = FC[name]
        put_ui(f, 'tag1m', s_sign('$1,000,000', (30, 130, 70), 420), fx, fy - fr - 50, s=0.5 * k)
    if t > 19.44:   # red strings from every winner down to one hidden point
        d = ImageDraw.Draw(f)
        for i, (sx, sy, _) in enumerate(feet):
            k = ease(u(t, 19.44 + i * 0.12, 0.45))
            ex, ey = sx + (HUB[0] - sx) * k, sy - 40 + (HUB[1] - sy + 40) * k
            d.line([(sx, sy - 40), (ex, ey)], fill=(20, 6, 6), width=13); d.line([(sx, sy - 40), (ex, ey)], fill=(236, 50, 44), width=7)
    if t > 20.1:
        put_ui(f, 'q', s_question, HUB[0], HUB[1] + 20, s=1.2 * pop(u(t, 20.1, 0.25)), angle=8 * math.sin(t * 3))
    if t > 17.84: ui_text(f, 'BIG WINNERS', W / 2, 210, 110, GOLD, s=pop(u(t, 17.84, 0.25)))


# 8 -- Did you catch the clue? Only one man touched those envelopes (rewind to shot 5) ------------------------------------
CAM5 = (1080, 1350, 1.12)


@shot(20.90, 24.40, 'secure', [(20.90, *CAM5), (24.40, 1100, 1330, 1.2)])
def m08(f, t, cam):
    for k in range(6):
        put_sprite(f, 'env_s', lambda: s_env(True), 520 + (k % 2) * 30, 1560 - k * 40, cam, 0.42)
    actor(f, 'jerry', jerry_env(t, cam, JX5, 2120, 1.15, 'smug' if t > 22.5 else 'neutral', look=(-0.3, 0)), JX5, 2120, cam, 1.15)
    fx, fy, fr = FC['jerry']
    spotlight(f, fx, fy + fr * 1.2, fr * 2.2, ease(u(t, 22.4, 0.4)))
    if t > 21.6:
        pulse = 1 + 0.05 * math.sin((t - 21.6) * 9)
        ring(f, fx, fy + 0.08 * fr, fr * 1.2 * pop(u(t, 21.6, 0.2)) * pulse)
    rw = 1 - u(t, 21.25, 0.15)    # rewind look: blue tint, scanlines, wobble
    if rw > 0:
        tint(f, (40, 80, 160), 70 * rw)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for y in range(0, H, 12): d.line([(0, y), (W, y)], fill=(255, 255, 255, int(28 * rw)), width=2)
        f.alpha_composite(lay)
        put_ui(f, 'rew', s_rewind, W / 2, 900, s=1.6, alpha=rw)
    if t > 21.04 and t < 22.4: ui_text(f, 'THE CLUE?', W / 2, 400, 130, WHITE, s=pop(u(t, 21.04, 0.25)), alpha=1 - u(t, 22.2, 0.2))
    if t > 22.72: ui_text(f, 'ONLY ONE MAN', W / 2, 400, 120, GOLD, s=pop(u(t, 22.72, 0.25)))


# 9 -- On work trips, Jerry took them into airport bathrooms -------------------------------------------------------------
@shot(24.40, 26.95, 'airport', [(24.40, 900, 1450, 0.95), (26.95, 1700, 1400, 1.0)])
def m09(f, t, cam):
    walk = ease(u(t, 24.45, 1.8))
    x = 760 + 1200 * walk
    inn = ease(u(t, 26.1, 0.6))
    y = 2050 - 300 * inn; U = 1.1 - 0.25 * inn
    if walk < 1:
        pose = P(t, 91, 'smug', **walk_pose(1200 * walk, 1.1))
    else:
        pose = P(t, 91, 'smug', look=(0.2, -0.2))
    pose['arms'] = dict(pose.get('arms') or {}); pose['arms']['l'] = (-34, 150)
    pose['holds'] = [grip('case', s_suitcase, cam, 0.55, 'l', anchor=(0.5, 0.12))]
    actor(f, 'jerry', pose, x, y, cam, U, alpha=1 - ease(u(t, 26.4, 0.35)))
    if t > 24.5: ui_text(f, 'WORK TRIPS', W / 2, 380, 120, WHITE, s=pop(u(t, 24.5, 0.25)))
    if t > 25.95: put_ui(f, 'arrow_rr', s_sign('RESTROOM', (40, 90, 160), 480), W / 2, 560, s=1.0 * pop(u(t, 25.95, 0.25)))


# 10 -- and walked out with the million-dollar pieces in his pocket ---------------------------------------------------------
@shot(26.95, 29.40, 'airport', [(26.95, 1960, 1380, 1.2), (28.5, 1960, 1420, 1.3), (29.40, 1985, 1480, 1.55)])
def m10(f, t, cam):
    out = ease(u(t, 27.05, 0.6))
    y = 1760 + 240 * out; U = 0.85 + 0.2 * out
    pose = P(t, 91, 'smug' if t > 27.5 else 'neutral', look=(0.1, 0.1))
    pose['arms'] = {'l': (-34, 150), 'r': (40, 148)}
    pose['holds'] = [grip('case', s_suitcase, cam, 0.55, 'l', anchor=(0.5, 0.12))]
    actor(f, 'jerry', pose, 1960, y, cam, U, alpha=ease(u(t, 27.05, 0.3)))
    if t > 27.76:   # gold piece sticking out of the right chest pocket
        fx, fy, fr = FC['jerry']
        px, py = fx + fr * 0.52, fy + fr * 1.55
        k = pop(u(t, 27.76, 0.25))
        put_ui(f, 'piece_ui', s_piece('BOARDWALK', '$1,000,000'), px, py - 18 * k, s=0.42 * fr / 150 * k, angle=-12, clamp=False)
        pw = fr * 0.6
        ImageDraw.Draw(f).rectangle((px - pw / 2, py + 4, px + pw / 2, py + fr * 0.32), fill=(31, 43, 74, 255), outline=(23, 19, 25, 255), width=5)
        if t > 27.8: put_ui(f, 'spark', s_sparkle, px + fr * 0.3, py - fr * 0.25, s=0.9 * math.sin(math.pi * u(t, 27.8, 0.6)), clamp=False)
        if t > 28.72:
            put_ui(f, 'xr', s_pocket_x, px, py - 10, s=fr / 105 * pop(u(t, 28.72, 0.25)), clamp=False)
    if t > 27.76:
        pk = pop(u(t, 27.76, 0.25)); ph = 120 if t < 28.9 else 250
        ImageDraw.Draw(f).rounded_rectangle((W / 2 - 420 * pk, 310, W / 2 + 420 * pk, 310 + ph * pk), 30, fill=(23, 19, 25, 235))
    if t > 27.76: ui_text(f, '$1,000,000', W / 2, 370, 130, GOLD, s=pop(u(t, 27.76, 0.25)))
    if t > 28.9: ui_text(f, 'IN HIS POCKET', W / 2, 490, 90, WHITE, s=pop(u(t, 28.9, 0.25)))


# 11 -- He sold them to friends -----------------------------------------------------------------------------------------
@shot(29.40, 30.90, 'lot', [(29.40, 1100, 1450, 0.95), (30.90, 1100, 1440, 1.03)])
def m11(f, t, cam):
    JX, BX, Y, U, MX, MY = 820, 1400, 2120, 1.1, 1110, 1700
    reach = ease(u(t, 29.5, 0.35)); swap = t > 29.95; back = ease(u(t, 30.05, 0.4))
    jh = _lp(_lp((960, 1800), (MX - 22, MY), reach), (980, 1640), back)
    bh = _lp(_lp((1260, 1800), (MX + 22, MY), reach), (1240, 1640), back)
    jp = arm_to('jerry', P(t, 91, 'smug', look=(0.4, 0.1)), JX, Y, cam, U, {'r': jh})
    jp['holds'] = [grip('cashfan', s_cash_fan, cam, 0.6, 'r', anchor=(0.5, 0.85))] if swap else [grip('piece_bw', s_piece('BOARDWALK', '$1,000,000'), cam, 0.4, 'r', anchor=(0.2, 0.5))]
    bp = arm_to('buddy', P(t, 97, 'grin' if swap else 'smile', face=-1, look=(-0.4, 0.1)), BX, Y, cam, U, {'l': bh})
    bp['holds'] = [grip('piece_bw', s_piece('BOARDWALK', '$1,000,000'), cam, 0.4, 'l', anchor=(0.8, 0.5))] if swap else [grip('cashfan', s_cash_fan, cam, 0.6, 'l', anchor=(0.5, 0.85))]
    actor(f, 'buddy', bp, BX, Y, cam, U)
    actor(f, 'jerry', jp, JX, Y, cam, U)
    if t > 30.3:
        k = pop(u(t, 30.3, 0.2))
        put_ui(f, 'sold', s_sign('SOLD', (200, 40, 36), 360), W / 2, 420, s=1.8 * (1.6 - 0.6 * k), angle=-10)


# 12 -- Over $24 million in prizes ------------------------------------------------------------------------------------
@shot(30.90, 33.55, 'stage', [(30.90, 1000, 1420, 0.9), (33.55, 1000, 1400, 0.98)])
def m12(f, t, cam):
    if t > 31.0:
        k = pop(u(t, 31.0, 0.3))
        put_sprite(f, 'carp', s_car_prize(), 1000, 1730, cam, 1.5 * k, (0.5, 1.0))
    for i in range(10):   # bills fluttering down
        ph = ((t - 31.0) * 0.45 + i / 10) % 1
        if t > 31.0: put_ui(f, 'bills', s_bills, 60 + (i * 397) % 960, 150 + 1500 * ph, s=0.7, angle=30 * math.sin(t * 2 + i), clamp=False)
    for i, (name, seed, x) in enumerate((('bev', 14, 640), ('hal', 13, 1000), ('leo', 21, 1360))):
        t0 = 31.2 + 0.2 * i
        if t < t0: continue
        pose = arm_to(name, P(t, seed, 'grin', look=(0, 0.1)), x, 2160, cam, 1.0, {'l': (x - 105, 1860), 'r': (x + 105, 1860)})
        pose['holds'] = [grip('bigchk', s_bigcheck(), cam, 0.5, 'l', anchor=(0.5, 0.42), both=True)]
        actor(f, name, pose, x, 2160, cam, 1.0, alpha=min(1, u(t, t0, 0.15)))
    if t > 31.36:
        k = ease_out(u(t, 31.36, 1.4))
        ui_text(f, '${:,}'.format(int(24 * k) * 1000000), W / 2, 360, 120, GOLD, s=pop(u(t, 31.36, 0.25)))
    if t > 32.8: ui_text(f, 'IN PRIZES', W / 2, 500, 100, WHITE, s=pop(u(t, 32.8, 0.25)))


# 13 -- So how do you catch the man who is security? -------------------------------------------------------------------
@shot(33.55, 36.35, 'hq', [(33.55, 1000, 1380, 1.0), (36.35, 1000, 1350, 1.12)])
def m13(f, t, cam):
    pose = P(t, 91, 'smug', look=(0.3, -0.2), arms={'l': (-120, -150), 'r': (120, -150)})
    actor(f, 'jerry', pose, 1000, 1760, cam, 1.1)
    put_sprite(f, 'desk_w', s_desk_front(1100), 1000, 2030, cam, 1.0, (0.5, 1.0))
    ring_on = t > 35.5
    dx = 6 * math.sin(t * 70) if ring_on else 0
    put_sprite(f, 'dphone', s_desk_phone, 1330 + dx, 1600, cam, 0.9, (0.5, 1.0))
    if ring_on:
        sx, sy = world_to_screen(cam, 1330, 1520)
        put_ui(f, 'ring', s_ring, sx, sy, s=0.8 + 0.15 * math.sin(t * 20), clamp=False)
    if t > 33.9: put_ui(f, 'q', s_question, W / 2, 440, s=1.4 * pop(u(t, 33.9, 0.25)), angle=8 * math.sin(t * 3))


# 14 -- In 2000, a mystery caller told the FBI ------------------------------------------------------------------------
def silhouette(f, name, pose, wx, wy, cam, U):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    actor(lay, name, pose, wx, wy, cam, U)
    a = lay.getchannel('A')
    dark = Image.new('RGBA', (W, H), (16, 16, 26, 255)); dark.putalpha(a)
    rim = Image.new('RGBA', (W, H), (250, 220, 160, 255)); rim.putalpha(a.filter(ImageFilter.MaxFilter(5)).point(lambda v: v // 3))
    f.alpha_composite(rim); f.alpha_composite(dark)


@shot(36.35, 38.85, 'booth', [(36.35, 910, 1260, 1.0), (38.85, 910, 1240, 1.12)])
def m14(f, t, cam):
    pose = arm_to('caller', P(t, 98, 'neutral', look=(0.3, 0)), 910, 1700, cam, 1.0, {'r': (1010, 1110)})
    pose['holds'] = [grip('hset2', s_handset2, cam, 0.42, 'r', anchor=(0.5, 0.5), angle=-10)]
    silhouette(f, 'caller', pose, 910, 1700, cam, 1.0)
    d = ImageDraw.Draw(f)
    for i in range(40):   # rain
        x = (i * 173 + t * 260) % (W + 200) - 100; y = (i * 331 + t * 1900) % H
        d.line([(x, y), (x - 18, y + 70)], fill=(200, 210, 240, 120), width=3)
    if t > 36.72:
        k = ease_out(u(t, 36.72, 0.35))
        put_ui(f, 'b_2000', s_banner('2000', 520, (40, 60, 110)), W / 2, -140 + 560 * k, s=1.0)
    if t > 37.44: ui_text(f, 'MYSTERY CALLER', W / 2, 560, 92, WHITE, s=pop(u(t, 37.44, 0.25)))


# 15 -- ...it's rigged, by Uncle Jerry -----------------------------------------------------------------------------------
@shot(38.85, 41.15, 'fbi', [(38.85, 1000, 1380, 1.0), (41.15, 1000, 1350, 1.12)])
def m15(f, t, cam):
    BX, BY, U = 1000, 1760, 1.1
    rh = (1110, 1150)
    pose = arm_to('fbi', P(t, 96, 'shock' if t > 40.4 else 'doubt', look=(0.2, 0) if t < 40.4 else (0, -0.3)), BX, BY, cam, U, {'r': rh})
    pose['holds'] = [grip('hset2', s_handset2, cam, 0.42, 'r', anchor=(0.5, 0.5), angle=-12)]
    actor(f, 'fbi', pose, BX, BY, cam, U)
    put_sprite(f, 'desk_d', s_desk_front(1100, (70, 72, 80)), 1000, 2030, cam, 1.0, (0.5, 1.0))
    if t > 38.95: ui_text(f, 'F.B.I.', W / 2, 360, 120, BLUE, s=pop(u(t, 38.95, 0.25)), alpha=1 - u(t, 39.35, 0.15))
    if t > 39.44:
        k = pop(u(t, 39.44, 0.2))
        put_ui(f, 'rigged', s_sign('RIGGED!', (200, 30, 30), 560), W / 2, 330, s=1.7 * (1.6 - 0.6 * k), angle=-8)
    if t > 40.24:
        txt = 'UNCLE JERRY'
        n = max(1, min(len(txt), int((t - 40.24) / 0.05) + 1))
        ui_text(f, txt[:n], W / 2, 520, 110, GOLD)


# 16 -- He got 37 months ------------------------------------------------------------------------------------------------
@shot(41.15, 42.65, 'prison', [(41.15, 800, 1380, 1.0), (42.65, 800, 1370, 1.08)])
def m16(f, t, cam):
    actor(f, 'jerry', P(t, 91, 'worried', look=(0, 0.3), arms={'l': (-40, 120), 'r': (40, 120)}), 800, 2080, cam, 1.1)
    k = ease_in(u(t, 41.2, 0.28))
    put_ui(f, 'bars', s_bars, W / 2 + (1 - k) * W, H / 2, s=1.0, clamp=False)
    if t > 41.68: ui_text(f, '37 MONTHS', W / 2, 400, 140, RED, s=pop(u(t, 41.68, 0.25)))


# 17 -- And that prize you never won? Now you know where it went. (loops into shot 1) ------------------------------------------
@shot(42.65, DUR, 'restaurant', [(42.65, 900, 1335, 1.08), (44.6, 900, 1345, 1.04), (DUR, *LOOPCAM)])
def m17(f, t, cam):
    customer_peel(f, t, cam, 42.75, fresh_at=44.85)
    if t > 44.24 and t < 44.95:   # the prize flies off, into a little inset of Jerry's pocket
        k = ease(u(t, 44.24, 0.45))
        put_ui(f, 'piece_ui', s_piece('BOARDWALK', '$1,000,000'), 540 + 385 * k, 900 - 220 * k, s=1.2 * (1 - 0.6 * k), angle=-10 * k, clamp=False)
    ins = pop(u(t, 44.5, 0.25)) * (1 - ease(u(t, 44.95, 0.2)))
    if ins > 0.02:
        r = int(140 * ins)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        actor(lay, 'jerry', P(t, 91, 'smug', look=(-0.4, 0.2)), 540, 1700, (540, 960, 1.0), 0.8)
        fx, fy, fr = FC['jerry']; FACES.pop()
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste(lay, (int(925 - fx), int(720 - fy)), lay)
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((925 - r, 680 - r, 925 + r, 680 + r), fill=255)
        bg = Image.new('RGBA', (W, H), (40, 60, 110, 255)); bg.putalpha(m)
        sh.putalpha(ImageChops.multiply(sh.getchannel('A'), m))
        f.alpha_composite(bg); f.alpha_composite(sh)
        ImageDraw.Draw(f).ellipse((925 - r, 680 - r, 925 + r, 680 + r), outline=(250, 244, 230, 255), width=10)
        UIBOX.append((925 - r, 680 - r, 925 + r, 680 + r, 'inset'))


# ================================================================= captions (one short line, timed to the words)
CUES = [(0.00, "That McDonald's"), (0.72, "Monopoly prize"), (1.44, "you never won?"), (2.24, "It was gone"), (2.80, "before you ever"),
        (3.28, "bought the fries."), (4.34, "Watch one man"), (5.06, "in the next ten seconds."), (6.16, "Almost everyone"),
        (6.88, "misses him."), (7.92, "The million-dollar pieces"), (9.20, "were locked"), (9.52, "in sealed envelopes."),
        (10.64, "Guarded by an ex-cop."), (12.08, "Head of security."), (13.20, "Jerry Jacobson."), (14.40, "His job?"),
        (15.04, "Stop cheaters."), (16.08, "Everyone trusted him."), (17.60, "But big winners"), (18.48, "kept popping up,"),
        (19.44, "all strangely connected."), (21.04, "Did you catch the clue?"), (22.40, "Only one man touched"),
        (23.60, "those envelopes."), (24.48, "On work trips,"), (25.28, "Jerry took them"), (25.92, "into airport bathrooms,"),
        (26.96, "and walked out"), (27.52, "with the million-dollar"), (28.32, "pieces in his pocket."), (29.68, "He sold them to friends."),
        (31.04, "Over $24 million"), (32.64, "in prizes."), (33.68, "So how do you catch"), (34.72, "the man"), (35.04, "who IS security?"),
        (36.56, "In 2000,"), (37.36, "a mystery caller"), (38.24, "told the FBI:"), (39.20, "it's rigged…"), (40.00, "by \"Uncle Jerry.\""),
        (41.36, "He got 37 months."), (42.72, "And that prize"), (43.36, "you never won?"), (44.24, "Now you know"), (44.64, "where it went.")]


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


# ================================================================= countdown (5.7 -> 15.7 s: "the next ten seconds")
def overlay(f, t):
    if 5.7 <= t < 16.2:
        n = max(0, 10 - int(t - 5.7))
        k = pop(u(t, 5.7, 0.3)) * (1 - ease(u(t, 15.9, 0.3)))
        cx, cy, r = 115, 250, int(68 * k)
        if r < 4: return
        d = ImageDraw.Draw(f)
        d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(23, 19, 25, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 40, 36, 255))
        frac = (t - 5.7) % 1
        d.arc((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * (1 - frac), fill=(250, 244, 230, 255), width=7)
        ui_text(f, str(n), cx, cy, int(70 * k) if k > 0.2 else 14, WHITE)
        UIBOX.pop()


# ================================================================= whip transitions, impact shake + flash
CUTS = [sh['t0'] for sh in SHOTS[1:]]
impact(9.68, 10); impact(39.44, 16); impact(41.45, 18); impact(30.3, 8)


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


def render_frame(t):
    sh = shot_at(t)
    cam = clamp_cam(sh['cam'].at(t), sh['world'])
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
