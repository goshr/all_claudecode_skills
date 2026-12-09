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



# ================================================================= extra helpers
TIN = 0.5
TIN_TOP = 1615 - 310 * TIN


def phone_on(frame, jh, cam, unit, lit=True, side='r'):
    """Phone pressed to the ear with the hand wrapped over it (drawn over the head, so it reads)."""
    hx, hy = hand(jh, side)
    z = unit * cam[2]
    w, h = 46 * z, 92 * z
    lay = Image.new('RGBA', (int(w * 3), int(h * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = lay.width / 2, lay.height / 2
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=w * 0.22, fill=(30, 32, 40, 255), outline=(16, 14, 20, 255), width=max(2, int(5 * z)))
    if lit: d.rounded_rectangle((cx - w / 2 + 6 * z, cy - h / 2 + 9 * z, cx + w / 2 - 6 * z, cy + h / 2 - 9 * z), radius=w * 0.14, fill=(130, 205, 255, 255))
    r = 19 * z
    d.ellipse((cx - r, cy + h * 0.12 - r, cx + r, cy + h * 0.12 + r), fill=LIMB + (255,))
    lay = lay.rotate(-12 if side == 'r' else 12, resample=Image.BICUBIC)
    frame.alpha_composite(lay, (int(hx - lay.width / 2), int(hy - h * 0.12 - lay.height / 2)))
    return hx, hy


def s_glow():
    return sp(300, 300, lambda c: c.blob(150, 150, 140, 140, (255, 214, 110), alpha=200, blur=40))


def s_drape():
    return sp(420, 260, lambda c: c.shape([(10, 250), (40, 40), (200, 10), (380, 50), (410, 250)], (196, 92, 84), outline=6, smooth=2, tex=0.12, shade=(1.15, .8)))

def beam(frame, cam, x0, y0, x1, y1, key='beam', alpha=1.0):
    """Flashlight cone from (x0,y0) toward (x1,y1) in world space."""
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    put_sprite(frame, key, s_beam(), mx, my, cam, L / 900, (0.5, 0.5), alpha=alpha, angle=-ang)


def night_tint(frame, col=(10, 14, 40), a=90):
    frame.alpha_composite(Image.new('RGBA', (W, H), col + (a,)))


def flash(frame, k, col=(255, 255, 255)):
    if k > 0.01: frame.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * min(1, k)),)))


def wpt(cam, x, y):
    return world_to_screen(cam, x, y)


def screen_text(frame, cam, text, wx, wy, size, col, alpha=1.0, s=1.0):
    sx, sy = wpt(cam, wx, wy)
    ui_text(frame, text, sx, sy, size, col, s=s * cam[2], alpha=alpha)


def shake(cam, t, t0, amp=14, dur=0.35):
    k = max(0.0, 1 - (t - t0) / dur) if t >= t0 else 0
    if k <= 0: return cam
    return (cam[0] + amp * k * math.sin(t * 90), cam[1] + amp * k * math.cos(t * 77), cam[2])


def coins_burst(frame, cam, t, t0, ox, oy, n=14, spread=520, up=700, size=1.0, seed=1):
    if t < t0: return
    r = random.Random(seed)
    for i in range(n):
        dt = t - t0 - i * 0.03
        if dt < 0: continue
        vx = (r.random() - 0.5) * spread * 2.2
        vy = -up * (0.6 + 0.6 * r.random())
        x = ox + vx * dt
        y = oy + vy * dt + 900 * dt * dt
        if y > oy + 400: continue
        put_sprite(frame, 'btc64', s_btc(64), x, y, cam, size * (0.8 + 0.5 * r.random()), angle=(dt * 300 * (1 if i % 2 else -1)) % 360)


# ui sprite pixel (1080x820 design) -> world point on the big monitor (worlds 'screen' and 'monitor19')
def scr(ux, uy):
    return 650 + (ux - 540), 710 + (uy - 410)


# ================================================================= SHOTS (world coords; floors at 1640 unless noted)
# 1 -- 2021, bathroom closet at night: agents find the tin -------------------------------------------
@shot(0.0, 4.70, 'closet_night', [(0.0, 760, 1000, 0.96), (2.4, 960, 1180, 1.08), (4.7, 1000, 1260, 1.15)])
def s01(f, t, cam):
    un = 1.0
    # Dana (left, flashlight) and Marcus (kneels at the closet)
    dp = P(t, 2, 'neutral' if t < 2.2 else 'wow', look=(0.7, 0.4), arms={'r': (120, -20), 'l': (-30, 148)})
    dh = put_actor(f, A('agent_d'), dp, 700, 1660, cam, un)
    kneel = ease(u(t, 0.9, 0.6))
    reach = ease(u(t, 2.0, 0.5))
    mp = P(t, 1, 'neutral' if t < 2.4 else 'shock', look=(0.4, 0.6), legs='sit' if kneel > 0.5 else 'stand', face=1,
           arms={'r': (90 + 50 * reach, 40 + 60 * reach), 'l': (-20, 120)})
    put_sprite(f, 'tin_c', s_tin(False), 1200, 1615, cam, TIN, (0.5, 1.0))
    # the blanket over the tin is pulled away by Marcus
    if reach < 1:
        put_sprite(f, 'drape', s_drape,
                   1200 - 200 * reach, 1622, cam, 0.62, (0.5, 1.0), angle=20 * reach)
    mh = put_actor(f, A('agent_m'), mp, 980, 1700, cam, un * (1 - 0.0 * kneel))
    sx, sy = hand(dh, 'r')
    wx, wy = s2w(cam, sx, sy)
    beam(f, cam, wx, wy, 1200, TIN_TOP + 40 - 80 * (1 - reach), alpha=0.9)
    held(f, dh, 'r', 'flash', s_flashlight, cam, 0.9)
    if t > 3.0:
        k = pop(u(t, 3.0, 0.3))
        put_ui(f, 'y2021', s_tag('NOV 2021 · GEORGIA', 640, (30, 44, 74), (246, 206, 64), 44), W / 2, 300, s=k)


# 2 -- the tin opens: 3.36 billion in stolen Bitcoin --------------------------------------------------
@shot(4.70, 8.35, 'closet_night', [(4.7, 1160, 1360, 1.4), (6.2, 1120, 1300, 1.3), (8.35, 1060, 1220, 1.12)])
def s02(f, t, cam):
    cam = shake(cam, t, 4.78, 10)
    put_actor(f, A('agent_m'), P(t, 1, 'shock', look=(0.5, 0.6), legs='sit', arms={'l': (-60, -140), 'r': (60, -140)}), 930, 1700, cam, 1.0)
    put_actor(f, A('agent_d'), P(t, 2, 'wow', look=(-0.6, 0.5), arms={'l': (-50, -60), 'r': (40, -80)}), 1360, 1660, cam, 0.85)
    put_sprite(f, 'tin_o', s_tin(True), 1200, 1615, cam, TIN, (0.5, 1.0))
    lid = ease_out(u(t, 4.78, 0.5))
    put_sprite(f, 'lid', s_lid, 1200 + 150 * lid, TIN_TOP - 160 * lid + 300 * lid * lid, cam, TIN, angle=-60 * lid)
    put_sprite(f, 'glow', s_glow, 1200, TIN_TOP, cam, 2.2 * ease(u(t, 4.78, 0.4)), alpha=0.85)
    coins_burst(f, cam, t, 4.85, 1200, TIN_TOP, n=18, spread=380, up=850, size=0.9, seed=3)
    if t > 4.9:
        k = ease_out(u(t, 4.9, 1.6))
        val = 3_360_000_000 * k
        ui_text(f, '${:,.0f}'.format(int(val / 1e6) * 1e6), W / 2, 330, 92, s=pop(u(t, 4.9, 0.25)))
    if t > 6.86:
        put_ui(f, 'stolen', s_tag('STOLEN BITCOIN', 600, (200, 50, 46), (250, 244, 230), 56), W / 2, 470, s=pop(u(t, 6.86, 0.25)), angle=-4)
    night_tint(f, (10, 14, 40), 30)


# 3 -- one phone call cost him everything --------------------------------------------------------------
@shot(8.35, 12.15, 'living', [(8.35, 600, 1250, 1.05), (12.15, 560, 1220, 1.3)])
def s03(f, t, cam):
    call = ease(u(t, 9.0, 0.35))
    e = 'sly' if t < 9.6 else 'worried' if t < 10.2 else 'shock'
    jp = P(t, 0, e, look=(0.4, -0.2), legs='sit', arms={'r': (40 + 65 * call, 120 - 190 * call), 'l': (-20, 110)})
    jh = put_actor(f, A('jimmy'), jp, 560, 1630, cam, 0.8)
    sx, sy = phone_on(f, jh, cam, 0.8, lit=t > 9.0)
    if t > 9.12:
        put_ui(f, 'ring', s_ring, sx + 40, sy - 30, s=0.8 + 0.15 * math.sin(t * 20), alpha=0.9)
    # coins drain away from around him on "cost him everything"
    r = random.Random(9)
    for i in range(16):
        x0 = 280 + r.random() * 660; y0 = 1500 + r.random() * 160
        fall = max(0, t - 9.74 - i * 0.03)
        a = 1 - min(1, fall * 1.4)
        if a <= 0: continue
        put_sprite(f, 'btc64', s_btc(64), x0 + (r.random() - .5) * 200 * fall, y0 + 600 * fall * fall, cam, 1.0, alpha=a)
    if t > 9.8:
        put_ui(f, 'q', s_question, 820, 520, s=1.0 * pop(u(t, 9.8, 0.3)))
    night_tint(f, (10, 12, 40), 70)


# 4 -- 2012: Jimmy finds a glitch on a dark web market ------------------------------------------------
@shot(12.15, 15.75, 'room_night', [(12.15, 900, 1080, 0.96), (13.6, 1300, 1050, 1.05), (15.75, 1420, 1000, 1.25)])
def s04(f, t, cam):
    typing = math.sin(t * 30)
    e = 'neutral' if t < 13.9 else 'wow' if t < 14.6 else 'sly'
    jp = P(t, 0, e, look=(0.6, -0.3), legs='sit', arms={'l': (60 + 8 * typing, 60), 'r': (100 - 8 * typing, 62)})
    put_sprite(f, 'chair', s_chair_side((70, 70, 80)), 1290, 1640, cam, 1.2, (0.5, 1.0))
    put_actor(f, A('jimmy'), jp, 1200, 1660, cam, 0.95)
    # the monitor's screen: market UI, red glitch flicker on "glitch"
    put_sprite(f, 'webui', s_web_ui(), 1440, 940, cam, 0.42)
    if 13.9 <= t < 14.7 and int(t * 18) % 2 == 0:
        put_sprite(f, 'glitchbar', lambda: sp(1080, 820, lambda c: [c.rect(0, y, 1080, 40, (255, 40, 60), outline=0, tex=0, alpha=150) for y in (90, 300, 520, 700)]),
                   1440, 940, cam, 0.42)
    if t > 12.32:
        put_ui(f, 'b2012', s_banner('2012', 420, (40, 60, 110)), W / 2, 300, s=pop(u(t, 12.32, 0.3)))
    if t > 13.95:
        sx, sy = wpt(cam, 1440, 760)
        put_ui(f, 'bug', s_tag('GLITCH!', 360, (255, 60, 70), (255, 255, 255), 54), sx, sy - 60 * cam[2], s=pop(u(t, 13.95, 0.25)), angle=6)


# 5 -- "hit withdraw fast enough... pays you twice" (close-up on the screen) ---------------------------
@shot(15.75, 18.95, 'screen', [(15.75, 650, 1000, 0.96), (18.95, 650, 960, 1.0)])
def s05(f, t, cam):
    put_sprite(f, 'webui', s_web_ui(), 650, 710, cam, 1.0)
    bal = 1 + (1 if t > 17.82 else 0) + (1 if t > 18.2 else 0)
    bx, by = scr(300, 290)
    screen_text(f, cam, f'{bal} BTC', bx + 140, by, 50, (120, 230, 150))
    # cursor + click on WITHDRAW
    cx, cy = scr(330, 640)
    press = 1 - 0.12 * max(0, 1 - abs(t - 16.1) / 0.12) - 0.12 * max(0, 1 - abs(t - 16.45) / 0.12)
    sx, sy = wpt(cam, cx + 40, cy + 30)
    put_ui(f, 'cursor', lambda: sp(80, 110, lambda c: c.shape([(10, 10), (10, 96), (32, 74), (52, 104), (64, 98), (44, 68), (72, 66)], (250, 250, 250), outline=5, tex=0)),
           sx, sy, s=1.3 * press)
    for k, t0 in enumerate((17.82, 18.2)):
        if t > t0:
            px, py = scr(820, 300 - k * 120)
            screen_text(f, cam, '+1 BTC', px, py - 60 * u(t, t0, 0.6), 56, (255, 210, 80), s=pop(u(t, t0, 0.2)))
    if t > 18.2:
        px, py = wpt(cam, *scr(860, 640)); ui_text(f, 'x2', px, py, 120, (255, 210, 80), s=pop(u(t, 18.2, 0.25)))
    # Jimmy's face in the foreground, lit by the screen
    e = 'neutral' if t < 17.8 else 'grin'
    put_actor(f, A('jimmy'), P(t, 0, e, look=(-0.6, -0.4), arms={'l': (-20, -40), 'r': (30, 148)}), 930, 1742, cam, 0.8)


# 6 -- he hits it 140 times ------------------------------------------------------------------------------
@shot(18.95, 22.05, 'room_night', [(18.95, 1350, 1120, 1.25), (20.6, 1380, 1120, 1.3), (22.05, 1300, 1150, 1.18)])
def s06(f, t, cam):
    cam = shake(cam, t, 20.66, 8)
    fast = math.sin(t * 60)
    e = 'smug' if t < 19.86 else 'grin'
    jp = P(t, 0, e, look=(0.6, -0.3), legs='sit', arms={'l': (60 + 14 * fast, 60), 'r': (100 - 14 * fast, 62)}, tilt=3 * fast)
    put_sprite(f, 'chair', s_chair_side((70, 70, 80)), 1290, 1640, cam, 1.2, (0.5, 1.0))
    put_actor(f, A('jimmy'), jp, 1200, 1660, cam, 0.95)
    put_sprite(f, 'webui', s_web_ui(), 1440, 940, cam, 0.42)
    n = 1 if t < 19.86 else min(140, int(1 + 139 * ease_out(u(t, 19.86, 1.0))))
    ui_text(f, f'x{n}', W / 2, 330, 150, (255, 210, 80), s=pop(u(t, 19.0, 0.25)))
    if t > 19.86:
        r = random.Random(4)
        for i in range(int(min(30, (t - 19.86) * 22))):
            dt = (t - 19.86 - i * 0.045) % 0.8
            x = 1440 + (r.random() - 0.5) * 420
            y = 900 - 300 * dt + 500 * dt * dt
            put_sprite(f, 'btc64', s_btc(64), x, y, cam, 0.8, alpha=1 - dt / 0.8)


# 7 -- 50,000 Bitcoin; back then, 600 grand -------------------------------------------------------------
@shot(22.05, 26.75, 'room_night', [(22.05, 900, 1120, 1.2), (24.3, 950, 1060, 0.98), (26.75, 950, 1000, 0.98)])
def s07(f, t, cam):
    grow = ease_out(u(t, 22.1, 1.2))
    put_sprite(f, 'pile', s_coinpile(), 950, 1700, cam, 1.0 + 0.9 * grow, (0.5, 1.0))
    top = 1700 - 520 * (1.0 + 0.9 * grow) * 0.5 * 0.92
    e = 'happy' if t < 24.4 else 'smile'
    put_actor(f, A('jimmy'), P(t, 0, e, arms={'l': (-70, -150), 'r': (70, -150)} if t < 24.4 else {'l': (-30, 148), 'r': (60, 40)}), 950, top + 20, cam, 0.85)
    if t > 22.14:
        ui_text(f, '50,000 BTC', W / 2, 330, 110, (255, 210, 80), s=pop(u(t, 22.14, 0.3)))
    if t > 25.4:
        put_ui(f, 't600', s_tag('= $600,000 (2012)', 640, (250, 246, 236), INK, 50), W / 2, 480, s=pop(u(t, 25.4, 0.3)), angle=-3)


# 8 -- then Bitcoin explodes; where do you hide billions? -------------------------------------------------
@shot(26.75, 30.95, 'room_night', [(26.75, 760, 1000, 1.0), (30.95, 760, 1080, 1.12)])
def s08(f, t, cam):
    # chart on the wall, the line rockets up on "explodes"
    put_sprite(f, 'chart', s_chart(), 760, 620, cam, 1.1)
    cp = lambda a: (760 + (70 + a[0] * 790 - 450) * 0.55, 620 + (580 - a[1] * 480 - 320) * 0.55)
    k = ease_in(u(t, 27.2, 1.0)) if t < 28.2 else 1.0
    pts = [(0, 0), (.2, .03), (.35, .08), (.5, .2), (.62, .15), (.75, .45), (.85, .4), (1.0, 1.0)]
    n = max(2, int(2 + k * (len(pts) - 2)))
    cp = lambda a: (760 + (70 + a[0] * 790 - 450) * 0.55, 620 + (580 - a[1] * 480 - 320) * 0.55)
    for a, b in zip(pts[:n - 1], pts[1:n]):
        x0, y0 = wpt(cam, *cp(a)); x1, y1 = wpt(cam, *cp(b))
        ImageDraw.Draw(f).line([(x0, y0), (x1, y1)], fill=(40, 170, 80, 255), width=int(12 * cam[2]))
    if t > 27.66:
        sx, sy = wpt(cam, *cp((1.0, 1.0)))
        put_ui(f, 'boom', s_tag('$ BILLIONS', 420, (40, 170, 80), (255, 255, 255), 54), sx - 120, sy - 70, s=pop(u(t, 27.66, 0.25)), angle=-6)
    # Jimmy hugging an armful of coins, looking around nervously
    look = math.sin(t * 5) if t > 28.3 else 0.3
    e = 'happy' if t < 28.2 else 'worried'
    jh = put_actor(f, A('jimmy'), P(t, 0, e, look=(look, 0), arms={'l': (40, 40), 'r': (-40, 40)}, elbow=-1), 760, 1700, cam, 0.95)
    lx, ly = hand(jh, 'l'); rx, ry = hand(jh, 'r')
    wx, wy = s2w(cam, (lx + rx) / 2, (ly + ry) / 2)
    for i in range(5):
        put_sprite(f, 'btc64', s_btc(64), wx - 60 + i * 30, wy - 20 - (i % 2) * 26, cam, 0.9)
    if t > 29.4:
        for i, (dx, dy) in enumerate(((-260, -560), (240, -600))):
            sx, sy = wpt(cam, 760 + dx, 1700 + dy)
            put_ui(f, 'q', s_question, sx, sy, s=0.9 * pop(u(t, 29.4 + i * 0.12, 0.3)))


# 9 -- the popcorn tin, in his bathroom closet -------------------------------------------------------------
@shot(30.95, 34.05, 'closet_lit', [(30.95, 1120, 1300, 1.3), (32.4, 1060, 1220, 1.12), (34.05, 950, 1120, 0.98)])
def s09(f, t, cam):
    # Jimmy kneels, drops the tiny computer into the tin, then piles blankets on top
    put_sprite(f, 'tin_o', s_tin(True), 1200, 1615, cam, TIN, (0.5, 1.0))
    drop = ease_in(u(t, 31.1, 0.45))
    if drop < 1:
        put_sprite(f, 'sbc', s_sbc, 1200, TIN_TOP - 200 + 220 * drop, cam, 0.38)
    lidk = ease(u(t, 31.6, 0.3))
    if lidk > 0:
        put_sprite(f, 'lid', s_lid, 1200, TIN_TOP - 120 * (1 - lidk), cam, TIN)
    cover = ease(u(t, 31.9, 0.6))
    if cover > 0:
        put_sprite(f, 'drape', s_drape, 1200 - 200 * (1 - cover), 1622, cam, 0.62, (0.5, 1.0), angle=20 * (1 - cover))
    e = 'sly' if t < 32.9 else 'smug'
    jp = P(t, 0, e, look=(0.5, 0.4), legs='sit', arms={'r': (110 - 40 * cover, 60), 'l': (-20, 120)} if t < 32.9 else {'r': (20, -95), 'l': (-30, 148)})
    put_actor(f, A('jimmy'), jp, 900, 1700, cam, 1.0)
    if t > 32.9:
        sx, sy = wpt(cam, 900, 1000)
        put_ui(f, 'shh', s_shh, sx + 260, sy - 120, s=0.8 * pop(u(t, 32.9, 0.3)))
    if t > 31.0:
        put_ui(f, 'tin_tag', s_tag('POPCORN TIN', 520, (214, 58, 52), (255, 255, 255), 50), W / 2, 330, s=pop(u(t, 31.0, 0.25)))
    if t > 31.84:
        put_ui(f, 'closet_tag', s_tag('BATHROOM CLOSET', 640, (250, 246, 236), INK, 50), W / 2, 490, s=pop(u(t, 31.84, 0.25)), angle=-2)


# 10 -- seven quiet years -----------------------------------------------------------------------------------
@shot(34.05, 36.70, 'house_day', [(34.05, 1000, 1150, 0.98), (36.7, 1000, 1180, 1.06)])
def s10(f, t, cam):
    year = 2013 + min(6, int(max(0, t - 34.18) / 0.27))
    put_ui(f, f'cal{year}', s_calendar(str(year)), W / 2, 360, s=1.0, angle=-3 + 6 * ((year % 2)))
    # the neighbour strolls by and waves; Jimmy waves back from the porch
    x = 300 + (t - 34.05) * 230
    wp = walk_pose(x - 300, 0.9)
    np_ = P(t, 3, 'smile', **wp)
    if t > 35.2: np_['arms'] = dict(np_['arms'], r=(80, -140 + 20 * math.sin(t * 12)))
    put_actor(f, A('neighbor'), np_, x, 1760, cam, 0.9)
    jp = P(t, 0, 'happy', arms={'r': (90, -150 + 20 * math.sin(t * 12)), 'l': (-30, 148)})
    put_actor(f, A('jimmy'), jp, 1180, 1530, cam, 0.85)
    if t > 35.96:  # dusk falls on "until"
        night_tint(f, (10, 14, 50), int(140 * ease(u(t, 35.96, 0.7))))


# 11 -- someone robs him (2019, night) ------------------------------------------------------------------------
@shot(36.70, 38.45, 'house_night', [(36.7, 1000, 1200, 1.0), (38.45, 900, 1260, 1.15)])
def s11(f, t, cam):
    cam = shake(cam, t, 37.18, 10)
    keys = [(36.7, 1500, 1800), (38.45, 700, 1800)]
    x, y, d = wpos(keys, t)
    bp = P(t, 5, 'sly', **walk_pose(d, 0.95, face=-1))
    bp['arms'] = dict(bp['arms'], r=(40, 60))
    bh = put_actor(f, A('burglar'), bp, x, y, cam, 0.95)
    held(f, bh, 'r', 'sack', s_sack, cam, 1.0, dy=30)
    if t > 37.18:
        sx, sy = wpt(cam, 1020, 1000)
        put_ui(f, 'crack', s_window_crack, sx, sy, s=1.2, alpha=1 - u(t, 37.9, 0.5))
        put_ui(f, 'b2019', s_banner('MARCH 2019', 560, (40, 60, 110)), W / 2, 300, s=pop(u(t, 37.18, 0.3)))
    if t > 37.58:
        put_ui(f, 'robbed', s_tag('ROBBED', 400, (200, 50, 46), (255, 255, 255), 60), W / 2, 480, s=pop(u(t, 37.58, 0.25)), angle=5)


# 12 -- a smart thief stays quiet. Jimmy calls the police -----------------------------------------------------
@shot(38.45, 42.30, 'living', [(38.45, 620, 1250, 1.15), (40.5, 700, 1230, 1.05), (42.3, 820, 1200, 1.0)])
def s12(f, t, cam):
    if t < 40.62:   # the 'smart' move: stay quiet
        jp = P(t, 0, 'doubt', look=(0.2, 0), legs='sit', arms={'r': (30, 120), 'l': (-20, 110)})
        put_actor(f, A('jimmy'), jp, 560, 1630, cam, 0.8)
        put_ui(f, 'shh', s_shh, 820, 560, s=0.8 * pop(u(t, 38.6, 0.3)))
        if t > 39.4:
            put_ui(f, 'smart', s_tag('SMART MOVE', 500, (40, 160, 90), (255, 255, 255), 54), W / 2, 330, s=pop(u(t, 39.4, 0.25)))
    else:           # ...but Jimmy dials 911
        call = ease(u(t, 40.62, 0.3))
        jp = P(t, 0, 'talk' if t > 41.0 else 'neutral', talk=(41.0, 42.3), look=(0.4, 0), legs='sit', arms={'r': (30 + 75 * call, 120 - 190 * call), 'l': (-20, 110)})
        jh = put_actor(f, A('jimmy'), jp, 560, 1630, cam, 0.8)
        phone_on(f, jh, cam, 0.8)
        put_ui(f, 'x_smart', s_xstamp, W / 2, 330, s=0.6 * pop(u(t, 40.62, 0.25)), alpha=1 - u(t, 41.4, 0.3))
        put_ui(f, 'call911', s_tag('CALLING 911...', 560, (30, 44, 74), (255, 255, 255), 50), W / 2, 330, s=pop(u(t, 41.14, 0.25)))
        # red/blue lights through the window, then the officer steps in with his notepad
        if t > 41.14:
            k = int(t * 6) % 2
            put_sprite(f, 'pl_r' if k else 'pl_b', s_police_lights if k else s_police_lights_b, 1410, 640, cam, 2.0, alpha=0.8)
            cx = 1560 - 380 * ease_out(u(t, 41.2, 0.7))
            ch = put_actor(f, A('cop'), P(t, 6, 'neutral', look=(-0.5, 0), arms={'l': (-60, 40), 'r': (60, 30)}), cx, 1700, cam, 0.85)
            held(f, ch, 'r', 'notepad', s_notepad, cam, 0.75)
    night_tint(f, (10, 12, 40), 40)


# 13 -- he moves 800 bucks into an account in his own name ------------------------------------------------------
@shot(42.30, 45.95, 'monitor19', [(42.3, 650, 1000, 0.96), (45.95, 650, 960, 1.0)])
def s13(f, t, cam):
    put_sprite(f, 'xui', s_transfer_ui(), 650, 710, cam, 1.0)
    if t > 43.22:
        x, y = scr(200, 310)
        screen_text(f, cam, '$800', x, y, 60, (30, 30, 36), s=pop(u(t, 43.22, 0.2)))
    if t > 44.46:
        x, y = scr(330, 540)
        name = 'JAMES ZHONG'[:max(0, int((t - 44.46) * 18))]
        if name: screen_text(f, cam, name, x, y, 58, (30, 30, 36))
    if t > 45.06:
        x, y = scr(330, 540)
        put_sprite(f, 'circ', s_circle(560, 150), x, y, cam, 1.0 * pop(u(t, 45.06, 0.25)))
        put_ui(f, 'ownname', s_tag('HIS REAL NAME', 560, (200, 50, 46), (255, 255, 255), 50), W / 2, 230, s=pop(u(t, 45.1, 0.25)), angle=-3)
    e = 'smug' if t < 45.06 else 'smile'
    put_actor(f, A('jimmy'), P(t, 0, e, look=(-0.6, -0.4), arms={'l': (-20, 60), 'r': (30, 148)}), 930, 1742, cam, 0.8)


# 14 -- the IRS spots it, but can't prove it's him -----------------------------------------------------------------
@shot(45.95, 48.80, 'irs', [(45.95, 900, 1040, 1.0), (48.8, 820, 980, 1.1)])
def s14(f, t, cam):
    put_sprite(f, 'desk_irs', s_desk_front(900), 760, 1500, cam, 1.0, (0.5, 0.0))
    put_sprite(f, 'irsui', s_irs_ui(), 760, 1080, cam, 0.62)
    if t > 46.58:
        k = 0.6 + 0.4 * math.sin(t * 14)
        x, y = 760 + (760 - 500) * 0.31, 1080 + (360 - 320) * 0.31
        put_sprite(f, 'rdot', lambda: sp(120, 120, lambda c: c.ellipse(60, 60, 44, 44, (240, 40, 40), outline=5)), x, y, cam, 1.0 * pop(u(t, 46.58, 0.2)))
        put_ui(f, 'spot', s_tag('$800 TO JAMES ZHONG', 700, (250, 246, 236), (200, 40, 40), 46), W / 2, 330, s=pop(u(t, 46.58, 0.25)))
    e = 'neutral' if t < 46.58 else 'wow' if t < 47.8 else 'doubt'
    arms = {'l': (60, 60), 'r': (110, -30)} if t < 47.8 else {'l': (-110, -60), 'r': (110, -60)}
    dh = put_actor(f, A('agent_d'), P(t, 2, e, look=(0.5, 0.2), arms=arms), 1110, 1700, cam, 1.0)
    if t < 47.8: held(f, dh, 'r', 'mag', s_magnifier, cam, 0.8)
    if t > 47.8:
        put_ui(f, 'proof', s_tag('NO PROOF', 420, (30, 44, 74), (255, 255, 255), 56), W / 2, 480, s=pop(u(t, 47.8, 0.25)))


# 15 -- they call the local cops ... who already have a file on him ----------------------------------------------
@shot(48.80, 52.30, 'police', [(48.8, 900, 1040, 1.0), (50.4, 920, 1240, 1.2), (51.2, 1340, 1200, 1.2), (52.3, 1450, 1150, 1.2)])
def s15(f, t, cam):
    put_sprite(f, 'desk_pd', s_desk_front(760), 700, 1480, cam, 1.0, (0.5, 0.0))
    ring = t < 49.3 and int(t * 12) % 2
    put_sprite(f, 'deskphone', lambda: sp(260, 160, lambda c: (c.rect(20, 50, 220, 100, (40, 40, 44), outline=5), c.shape([(30, 60), (230, 60), (210, 20), (50, 20)], (60, 60, 66), outline=5))),
               560 + (6 if ring else 0), 1430, cam, 1.0)
    pick = ease(u(t, 49.2, 0.3))
    walkto = ease(u(t, 50.3, 0.9))
    x = 760 + 600 * walkto
    e = 'neutral' if t < 50.44 else 'smug' if t < 51.06 else 'grin'
    arms = {'r': (40 - 10 * pick, 150 - 260 * pick), 'l': (-30, 148)} if t < 50.4 else {'r': (110, 20 - 60 * ease(u(t, 51.0, 0.3))), 'l': (-30, 148)}
    wk = walk_pose(600 * walkto, 1.0) if 0 < walkto < 1 else {}
    wk.pop('arms', None)
    cp = P(t, 6, e, talk=(49.4, 50.3), look=(0.5, 0), arms=arms, **wk)
    ch = put_actor(f, A('cop'), cp, x, 1700, cam, 1.0)
    if t < 50.4: held(f, ch, 'r', 'phone_d', s_phone(False), cam, 0.9)
    if t > 51.06:
        held(f, ch, 'r', 'folder_c', s_folder(False), cam, 0.45)
    if t > 49.0 and t < 50.4:
        put_ui(f, 'irscall', s_tag('IRS ON LINE 1', 520, (30, 44, 74), (246, 206, 64), 50), W / 2, 330, s=pop(u(t, 49.0, 0.25)))
    if t > 50.72:
        put_ui(f, 'gotfile', s_tag('ALREADY ON FILE', 640, (250, 246, 236), (200, 40, 40), 52), W / 2, 330, s=pop(u(t, 50.72, 0.25)), angle=-3)


# 16 -- his own robbery report -------------------------------------------------------------------------------------
@shot(52.30, 54.50, 'desk_top', [(52.3, 600, 1050, 1.0), (54.5, 600, 1000, 1.12)])
def s16(f, t, cam):
    k = ease_out(u(t, 52.35, 0.35))
    put_sprite(f, 'folder_o', s_folder(True), 600, 1000 + 400 * (1 - k), cam, 1.4, angle=2 * (1 - k))
    if t > 52.72:
        put_sprite(f, 'circ2', s_circle(640, 170), 544, 1010, cam, 1.25 * pop(u(t, 52.72, 0.25)))
    if t > 53.08:
        put_ui(f, 'victim', s_tag('VICTIM = SUSPECT', 640, (200, 50, 46), (255, 255, 255), 52), W / 2, 250, s=pop(u(t, 53.08, 0.25)), angle=-4)


# 17 -- His sentence? One year and one day ----------------------------------------------------------------------------
@shot(54.50, 56.62, 'court', [(54.5, 900, 1050, 1.0), (56.62, 900, 1100, 1.1)])
def s17(f, t, cam):
    put_actor(f, A('judge'), P(t, 7, 'doubt' if t < 55.4 else 'angry', look=(0, 0.3), arms={'r': (90, -60 - 90 * max(0, math.sin((t - 55.3) * 9)) if t > 55.3 else -60), 'l': (-30, 120)}), 900, 1300, cam, 0.9)
    put_sprite(f, 'bench', s_bench, 900, 1100, cam, 0.8, (0.5, 0.0))
    put_actor(f, A('jimmy'), P(t, 0, 'worried' if t < 55.44 else 'shock', look=(0, -0.5)), 600, 1760, cam, 0.85)
    if t > 55.44:
        ui_text(f, '1 YEAR', W / 2, 330, 140, (255, 210, 80), s=pop(u(t, 55.44, 0.25)))
    if t > 56.18:
        ui_text(f, '+ 1 DAY', W / 2, 480, 110, (250, 244, 230), s=pop(u(t, 56.18, 0.25)))


# 18 -- for a popcorn tin worth billions (loops to the opening frame) ----------------------------------------------------
@shot(56.62, DUR, 'closet_night', [(56.62, 1060, 1220, 1.05), (DUR, 1150, 1380, 1.5)])
def s18(f, t, cam):
    put_sprite(f, 'tin_c', s_tin(False), 1200, 1615, cam, TIN, (0.5, 1.0))
    beam(f, cam, 600, 1100, 1200, TIN_TOP + 40, alpha=0.9)
    put_sprite(f, 'glow', s_glow, 1200, TIN_TOP + 40, cam, 1.6 + 0.15 * math.sin(t * 6), alpha=0.7)
    if t > 58.34:
        ui_text(f, '$3,360,000,000', W / 2, 330, 92, (255, 210, 80), s=pop(u(t, 58.34, 0.25)))


# ================================================================= captions (semantic phrases on real speech)
CUES = [(0.00, "You'd never guess"), (0.84, "what agents found"), (1.84, "in this popcorn tin"), (3.00, "in 2021."),
        (4.78, "3.36 billion"), (6.30, "in stolen Bitcoin."), (8.44, "But how did one phone call"), (9.74, "cost him everything?"),
        (12.32, "2012."), (12.94, "Jimmy Zhong finds a glitch"), (14.16, "on a dark web market."), (15.84, "Hit withdraw fast enough,"),
        (17.18, "and the site pays you twice."), (18.98, "So he hits it."), (19.86, "140 times."), (22.14, "50,000 Bitcoin."),
        (24.42, "Back then?"), (25.40, "600 grand."), (26.84, "Then Bitcoin explodes."), (28.24, "So where do you"),
        (29.40, "hide billions?"), (31.00, "A popcorn tin."), (31.84, "In his bathroom closet."), (34.08, "For seven years,"),
        (35.22, "nobody has a clue."), (35.96, "Until someone robs him."), (38.52, "A smart thief"), (38.98, "would stay quiet."),
        (40.62, "Jimmy calls the police."), (42.36, "Months later,"), (42.92, "he moves 800 bucks"), (43.92, "into an account"),
        (44.76, "in his own name."), (46.14, "The IRS spots it."), (47.80, "Can't prove it's him."), (48.86, "They call the local cops"),
        (49.84, "who already have"), (50.72, "a file on him."), (52.38, "His own robbery report."), (54.56, "His sentence?"),
        (55.44, "One year"), (56.02, "and one day."), (56.64, "For a popcorn tin"), (58.34, "worth billions.")]


def _cue_ends():
    import json, os
    words = json.load(open(os.path.join(os.path.dirname(__file__), 'words.json')))['words']
    out = []
    for i, (s, txt) in enumerate(CUES):
        nxt = CUES[i + 1][0] if i + 1 < len(CUES) else DUR
        last = max([w['end'] for w in words if s - 0.05 <= w['start'] < nxt - 0.05] or [s + 0.8])
        out.append((s, min(nxt, last + 0.45) if i + 1 < len(CUES) else DUR - 0.05, txt))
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
        if s <= t < e: return txt, t - s
    return None, 0


# ================================================================= frame
def render_frame(t):
    for sh in SHOTS:
        if sh['t0'] <= t < sh['t1'] or (sh is SHOTS[-1] and t >= sh['t0']): break
    cam = clamp_cam(sh['cam'].at(t), sh['world'])
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    # soft white dip on hard time jumps (2012, 2019, 2021-return)
    for tj in (12.15, 36.70, 56.62):
        d = abs(t - tj)
        if d < 0.12: flash(frame, (1 - d / 0.12) * 0.55)
    txt, age = caption_at(t)
    if txt: draw_caption(frame, txt, s=0.9 + 0.1 * ease_out(min(1, age / 0.1)))
    return frame.convert('RGB')
