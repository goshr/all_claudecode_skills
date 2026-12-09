"""Shot timeline for 'She Turned $180 Into $7 Million'. Every beat is timed to words.json (absolute seconds)."""
import math, random
from PIL import Image, ImageDraw
from engine import *
from zprops import *
from chars import C

DUR = 59.42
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
                                stroke_width=int(size * ss * 0.08), stroke_fill=(23, 19, 25, 255) if sum(col) > 240 else (255, 255, 255, 255))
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

