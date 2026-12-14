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

