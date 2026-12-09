"""Harrison Okene B6 Short: painted-in-code 2D animation, 1080x1920 @30fps, voice by the channel owner.

Uses the directing-stickman-videos repo: B6 drawing grammar (../b6/kit.py), the repo's own B6 caption renderer
(scripts/b6_caption.py, Archivo Black portrait profile), the repo's b-audio-library SFX/music, and the repo's
smoothstep motion (b6_space.smooth) for every camera move.
"""
import sys, os, math, json, subprocess
SKILL = '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos'
sys.path.insert(0, SKILL + '/scripts')
import numpy as np
from props import *
from cues import CUES
import b6_caption as bc
from b6_space import smooth

W, H, FPS = 1080, 1920, 30
END = 53.0
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ helpers
def lerp(a, b, u): return a + (b - a) * u
def ease(t, a, b): return smooth(a, b, t) if b > a else (1.0 if t >= b else 0.0)
def pulse(t, t0, d=.25): return max(0., 1 - abs(t - t0) / d) if abs(t - t0) < d else 0.

FACES = []          # (name, device cx, cy, radius) of every face drawn this frame, for the caption-vs-face check

def actor(ctx, who, x, y, s=1.0, view='front', expr='neutral', pose=None, look=(0, 0), flip=False,
          rot=0.0, pivot=None, ground=True, helmet_on=False, t=0.0, blink=True, hold=()):
    if blink and expr not in ('shocked', 'sleepy', 'tired') and (t * 1000 + sum(map(ord, who)) * 37 % 997) % 3300 < 110:
        expr = 'sleepy'
    ctx.save()
    if rot:
        px, py = pivot or (x, y); ctx.translate(px, py); ctx.rotate(rot); ctx.translate(-px, -py)
    if flip:
        ctx.translate(x, 0); ctx.scale(-1, 1); ctx.translate(-x, 0)
    info = character(ctx, CAST[who], x, y, s, view=view, expr=expr, pose=pose, look=look, ground=ground)
    if helmet_on: helmet(ctx, info['head'][0], info['head'][1], s, view)
    for side, fn in hold:                      # prop sits in the hand, then the hand closes over it
        wx, wy = info['wrist_' + side]
        fn(ctx, wx, wy, s)
        grip(ctx, wx, wy, s)
    hx, hy = info['head']
    dx, dy = ctx.user_to_device(hx, hy)
    ex, ey = ctx.user_to_device(hx + (160 if helmet_on else 130) * s, hy)
    FACES.append((who, dx, dy, math.hypot(ex - dx, ey - dy)))
    ctx.restore()
    return info

def grip(ctx, x, y, s):
    path(ctx, blob(x, y, 13 * s, 12 * s, seed=3, wob=.06, n=10)); ctx.set_source_rgb(*INK); ctx.fill()
    ink(ctx, [(x - 10 * s, y - 6 * s), (x + 12 * s, y - 9 * s)], 5 * s, seed=4, taper=.2)

# held props, drawn at the wrist in the character's own space
def torch(dirn=math.pi / 2, length=1100, a=.38):
    def fn(c, x, y, s):
        beam(c, x, y, dirn, length, .22, a)
        c.save(); c.translate(x, y); c.rotate(dirn); c.scale(s, s)
        b = wob_rect(-14, -11, 58, 22, 3, 1); paint(c, b, (.85, .78, .25, 1), seed=3, tex=0); outline(c, b, 4, 3)
        path(c, blob(48, 0, 9, 13, seed=2)); c.set_source_rgb(1, .98, .8); c.fill()
        c.restore()
    return fn

def bottle_in_hand(rot=-.15, g=0.0):
    def fn(c, x, y, s): cola_bottle(c, x, y + 10 * s, .5 * s, rot=rot, glow_a=g)
    return fn

def phone_in_hand(rot=.25):
    def fn(c, x, y, s): phone(c, x, y - 18 * s, .95 * s, rot=rot)
    return fn

def ladle(a):
    def fn(c, x, y, s):
        ex, ey = x + 70 * s, y + 120 * s
        ink(c, [(x, y), (ex, ey)], 7 * s, seed=3, taper=.05)
        path(c, blob(ex, ey + 8 * s, 18 * s, 12 * s, seed=4)); c.set_source_rgb(.35, .36, .4); c.fill()
    return fn

def walk_pose(p, amp=1.0):
    legs = []
    for i in range(2):
        ph = p + i * math.pi
        legs.append(((14 * math.sin(ph) * amp + 8, 0), (34 * math.sin(ph) * amp, -16 * max(0, math.cos(ph)) * amp)))
    sw = math.sin(p) * amp
    return dict(legs=legs, l=((-14 - 18 * sw, 70), (-10 - 46 * sw, 136)), r=((14 + 18 * sw, 70), (10 + 46 * sw, 136)))

def sit_pose(hold=False):
    p = dict(legs=[((75 + 22, -95), (95 + 23, -106)), ((75 - 22, -95), (95 - 23, -106))],
             l=((60, 80), (110, 112)), r=((22, 76), (40, 116)))
    if hold: p['r'] = ((50, 70), (105, 78))
    return p

def swim_pose(t, amp=1.0):
    k = math.sin(t * 7) * amp
    return dict(legs=[((0, 0), (10 * k, 0)), ((0, 0), (-10 * k, 0))],
                l=((-20, -70 + 20 * k), (-10, -150 + 10 * k)), r=((20, -70 - 20 * k), (10, -150 - 10 * k)))

def lying_pose():
    return dict(l=((-24, 70), (-30, 140)), r=((30, 66), (60, 120)))

# ------------------------------------------------------------------ camera
class Shot:
    def __init__(self, t0, t1, w, h, bg, fg, cams, shake=None, labels=None, tint=None):
        self.t0, self.t1, self.w, self.h, self.bg, self.fg = t0, t1, w, h, bg, fg
        self.cams, self.shake, self.labels, self.tint = cams, shake, labels, tint
        self.zmin = max(W / w, H / h)
        self._bg = None

    def cam(self, t):
        lt = t - self.t0; k = self.cams
        if lt <= k[0][0]: c = k[0][1:]
        elif lt >= k[-1][0]: c = k[-1][1:]
        else:
            for a, b in zip(k, k[1:]):
                if a[0] <= lt <= b[0]:
                    u = smooth(a[0], b[0], lt) if b[0] > a[0] else 1
                    c = tuple(lerp(a[i], b[i], u) for i in (1, 2, 3)); break
        cx, cy, z = c
        if self.shake:
            amp = self.shake(t)
            if amp > 0:
                cx += math.sin(t * 61) * amp + math.sin(t * 37) * amp * .5
                cy += math.cos(t * 53) * amp
                z *= 1 + amp * .0012          # tiny push so shaking never shows the world edge
        z = max(z, self.zmin)
        vw, vh = W / z, H / z
        cx = min(max(cx, vw / 2), self.w - vw / 2); cy = min(max(cy, vh / 2), self.h - vh / 2)
        return cx, cy, z

    def bg_surface(self):
        if self._bg is None:
            zmax = min(2.4, max(c[3] for c in self.cams) * 1.04)
            sc = max(1.0, zmax)
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(self.w * sc), int(self.h * sc))
            c = cairo.Context(surf); c.scale(sc, sc); self.bg(c)
            self._bg = (surf, sc)
        return self._bg

SHOTS = []
def shot(t0, t1, w, h, cams, shake=None, labels=None, tint=None):
    def deco(fn):
        bg, fg = fn()
        SHOTS.append(Shot(t0, t1, w, h, bg, fg, cams, shake, labels, tint)); return fn
    return deco

# ------------------------------------------------------------------ screen labels (top zone only, never in caption band)
def tag(ctx, s, y, size=64, t=0, t_in=0, fill=(.97, .94, .86), ink_col=INK, x=W / 2):
    u = ease(t, t_in, t_in + .18)
    if u <= 0: return
    ctx.save(); ctx.select_font_face(FONT); ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    while tw + 70 > W - 240:                       # a tag never leaves the frame
        size -= 2; ctx.set_font_size(size); xb, yb, tw, th, _, _ = ctx.text_extents(s)
    pw, ph = tw + 70, size * 1.45
    ctx.translate(x, y); ctx.scale(.92 + .08 * u, .92 + .08 * u)
    pts = wob_rect(-pw / 2, -ph / 2, pw, ph, hash(s) % 97, 3)
    ctx.push_group()
    paint(ctx, pts, (*fill, 1), seed=hash(s) % 7, tex=.08, shade=(0, ph / 2, pw * .6, .25)); outline(ctx, pts, 6, hash(s) % 91)
    text(ctx, s, 0, size * .36, size, fill=ink_col)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(u); ctx.restore()
LABEL_TOP = 250      # all labels live between y 150 and 560; captions sit at 1296-1426

# ====================================================================== SHOTS
# A 0.00-3.30  diver descends 30 m
@shot(0.0, 3.30, 1300, 3600, [(0, 650, 1150, 1.0), (3.3, 650, 2650, 1.12)],
      labels=lambda c, t: tag(c, f"DEPTH  {int(min(30, t / 2.9 * 30)):2d} m", LABEL_TOP, 60, t, 0.05))
def _A():
    def bg(c):
        sea_column(c, 1300, 3600, top=(.40, .68, .74, 1), bot=(.04, .10, .17, 1))
        light_rays(c, 1300, 0, 1800, a=.12)
        sand = catmull([(0, 3380), (300, 3350), (700, 3390), (1000, 3340), (1300, 3370), (1300, 3600), (0, 3600)], closed=True, n=4)
        paint(c, sand, (.30, .30, .30, 1), seed=4, tex=.2); outline(c, sand, 5, 4, a=.5)
        tug(c, 650, 3330, 1.25, rot=math.pi, name=False, lights=False)
        path(c, rect(0, 3000, 1300, 600)); c.set_source_rgba(.03, .08, .14, .45); c.fill()
    def fg(c, t, lt):
        y = lerp(1500, 3000, smooth(0, 3.3, lt))
        bubbles(c, 300, y - 1400, 700, 1300, t, n=18, seed=3)
        actor(c, 'nico', 650, y, 1.2, view='three_quarter', expr='neutral', helmet_on=True, t=t,
              pose=dict(l=((-40, 40), (-80, -10)), r=((40, 90), (70, 170)), legs=[((-10, 0), (-20, -10)), ((10, 0), (24, -4))]),
              hold=(('r', torch(math.pi / 2 + .25, 1300, .35)),))
        fins(c, 650, y - 4, 1.2, .5)
    return bg, fg

# B 3.30-4.85  inside the wreck, a hand in the dark
@shot(3.30, 4.85, 1300, 2311, [(0, 650, 1150, 1.0), (1.55, 600, 1230, 1.22)])
def _B():
    def bg(c):
        vgrad(c, 0, 0, 1300, 2311, [(0, (.05, .14, .20, 1)), (1, (.02, .05, .09, 1))])
        texture_layer(c, 0, 0, 1300, 2311, 5, .25)
        for k in range(5):
            ink(c, [(k * 280 + 40, 0), (k * 280 + 60, 2311)], 8, seed=k, col=(.12, .22, .28), a=.8)
        door(c, 120, 900, 260, 520, 1.0, col='#566A6E', seed=8, interior=(.01, .02, .04))
    def fg(c, t, lt):
        debris(c, 1300, 2311, t, n=14)
        u = smooth(.2, 1.5, lt)
        hand(c, lerp(100, 330, u), 1200, 1.25, ang=-.15, col='#7A5034', grip=0.0, arm_len=500)
        actor(c, 'nico', 830, 1760, 1.15, view='three_quarter', expr='worried', helmet_on=True, flip=True, t=t, ground=False,
              pose=dict(l=((-50, 30), (-130, -20)), r=((30, 70), (40, 140))),
              hold=(('l', torch(-math.pi - .35 + math.sin(t * 2) * .08 + math.pi, 1100, .32)),))
        bubbles(c, 900, 600, 300, 800, t, n=8, seed=9)
    return bg, fg

# C 4.85-5.70  grab!
@shot(4.85, 5.70, 1200, 2134, [(0, 600, 1060, 1.12), (.12, 600, 1060, 1.3), (.85, 600, 1060, 1.36)],
      shake=lambda t: 22 * max(0, 1 - (t - 4.95) / .5) if t >= 4.95 else 0)
def _C():
    def bg(c):
        vgrad(c, 0, 0, 1200, 2134, [(0, (.06, .16, .22, 1)), (1, (.02, .05, .09, 1))])
        texture_layer(c, 0, 0, 1200, 2134, 6, .25)
    def fg(c, t, lt):
        glow(c, 820, 1020, 420, (1, .95, .7), .28)
        g = ease(t, 4.90, 5.0)
        hand(c, 1010, 1010, 1.8, ang=math.pi, col='#3A3F48', sleeve='#2A2E36', glove=True, grip=g * .6, arm_len=600)
        hand(c, lerp(-60, 640, g), lerp(1300, 1080, g), 1.8, ang=-.45 + .25 * g, col='#7A5034', grip=g, arm_len=700)
        bubbles(c, 300, 700, 600, 700, t, n=12, seed=12, rise=260)
        if t > 4.95:
            for k in range(8):
                a = k / 8 * 6.28; r0 = 200 + (t - 4.95) * 900
                ink(c, [(700 + math.cos(a) * r0, 1030 + math.sin(a) * r0), (700 + math.cos(a) * (r0 + 60), 1030 + math.sin(a) * (r0 + 60))],
                    9, seed=k, col=(1, .95, .8), a=max(0, .9 - (t - 4.95) * 1.6))
    return bg, fg

# D 5.70-6.40  diver's shocked face
@shot(5.70, 6.40, 1200, 2134, [(0, 600, 1200, 1.15), (.15, 600, 1210, 1.45), (.7, 600, 1210, 1.5)])
def _D():
    def bg(c):
        vgrad(c, 0, 0, 1200, 2134, [(0, (.07, .18, .24, 1)), (1, (.02, .06, .10, 1))])
        texture_layer(c, 0, 0, 1200, 2134, 7, .25)
    def fg(c, t, lt):
        actor(c, 'nico', 600, 1900, 1.75, view='front', expr='shocked', helmet_on=True, t=t, ground=False,
              pose=dict(l=((-60, -40), (-90, -140)), r=((60, -40), (90, -140))))
        bubbles(c, 300, 0, 600, 900, t, n=16, seed=14, rise=420, size=1.4)
    return bg, fg

# E 6.40-8.45  His name was Harrison Okene
def galley_bg(c, w, h, seed=21):
    wall(c, 0, 0, w, h * .72, col='#E3C79A', seed=seed, panels=False, rivets=False)
    tiles(c, 0, h * .22, w, h * .3, col='#F0DDB4', seed=seed, size=90)
    floor(c, 0, h * .72, w, h * .28, col='#8C5B45', seed=seed + 1)
    for k, x in enumerate((w * .2, w * .62)):
        ceiling_lamp(c, x, 160, 1.0, seed + k)
    sh = wob_rect(60, h * .18, 520, 34, seed, 2); paint(c, sh, hexc('#9A6A44'), seed=seed, tex=.12); outline(c, sh, 5, seed)
    for k in range(4):
        jar = blob(110 + k * 120, h * .18 - 40, 34, 44, seed=k, wob=.05)
        paint(c, jar, hexc(['#D96C3C', '#E8C04A', '#6FA36A', '#C94F4F'][k]), seed=k, tex=.1); outline(c, jar, 4, k)
    pt = blob(w - 140, h * .25, 70, 70, seed=4, wob=.04)
    paint(c, pt, hexc('#5A8FB0'), seed=4, tex=.1, light=(w - 180, h * .25 - 40, 60, .3)); outline(c, pt, 5, 4)
    path(c, blob(w - 140, h * .25, 50, 50, seed=5, wob=.03)); c.set_source_rgb(.98, .7, .45); c.fill()

@shot(6.40, 8.45, 1300, 2311, [(0, 650, 1310, 1.55), (2.05, 650, 1260, 1.12)],
      labels=lambda c, t: tag(c, "HARRISON OKENE", LABEL_TOP, 72, t, 6.96))
def _E():
    def bg(c): galley_bg(c, 1300, 2311)
    def fg(c, t, lt):
        e = 'neutral' if t < 7.2 else 'grin'
        actor(c, 'harrison', 650, 1820, 1.35, view='front', expr=e, t=t, look=(.2, 0))
    return bg, fg

# F 8.45-9.90  the cook (galley wide)
@shot(8.45, 9.90, 1900, 2311, [(0, 560, 1250, 1.05), (1.45, 1340, 1250, 1.05)],
      labels=lambda c, t: tag(c, "60 HOURS EARLIER", LABEL_TOP, 68, t, 8.52))
def _F():
    def bg(c):
        galley_bg(c, 1900, 2311, seed=31)
        stv = wob_rect(1180, 1300, 420, 380, 3, 2); paint(c, stv, hexc('#6C7378'), seed=3, tex=.12); outline(c, stv, 6, 3)
        tb = wob_rect(140, 1480, 520, 40, 4, 2); paint(c, tb, hexc('#A0714A'), seed=4, tex=.12); outline(c, tb, 5, 4)
        for x in (190, 600): ink(c, [(x, 1520), (x + 4, 1700)], 10, seed=x)
    def fg(c, t, lt):
        pot = catmull([(1260, 1200), (1500, 1200), (1480, 1300), (1280, 1300)], closed=True, n=3)
        paint(c, pot, hexc('#3C4148'), seed=6, tex=.1); outline(c, pot, 6, 6)
        for k in range(3):
            ph = (t * .7 + k / 3) % 1
            ink(c, [(1330 + k * 60, 1190 - ph * 260), (1350 + k * 60 + math.sin(t * 3 + k) * 20, 1120 - ph * 260), (1330 + k * 60, 1060 - ph * 260)],
                10, seed=k, col=(1, 1, 1), a=.5 * (1 - ph))
        a = t * 5
        actor(c, 'harrison', 1100, 1760, 1.0, view='three_quarter', expr='grin', t=t,
              pose=dict(r=((60, 20), (150 + math.cos(a) * 30, -10 + math.sin(a) * 12)), l=((40, 60), (90, 90))), hold=(('r', ladle(a)),))
        actor(c, 'crew', 420, 1700, .9, view='three_quarter', expr='smug', t=t, pose=sit_pose())
        plate = blob(420, 1470, 70, 18, seed=2, wob=.03); paint(c, plate, (1, 1, 1, 1), seed=2, tex=0); outline(c, plate, 4, 2)
    return bg, fg

# G 9.90-11.60  tug off Nigeria at dusk
@shot(9.90, 11.60, 1800, 2700, [(0, 900, 1500, 1.7), (1.7, 900, 1380, .72)],
      labels=lambda c, t: tag(c, "OFF NIGERIA  ·  2013", LABEL_TOP, 58, t, 10.6))
def _G():
    def bg(c):
        vgrad(c, 0, 0, 1800, 1400, [(0, (.24, .22, .42, 1)), (.7, (.92, .55, .40, 1)), (1, (1, .78, .5, 1))])
        texture_layer(c, 0, 0, 1800, 1400, 9, .2)
        glow(c, 1300, 1330, 260, (1, .85, .55), .7)
        coast = catmull([(0, 1360), (200, 1300), (420, 1330), (600, 1290), (760, 1340), (760, 1400), (0, 1400)], closed=True, n=4)
        paint(c, coast, (.20, .22, .26, 1), seed=3, tex=.1)
        for k in range(7):
            x = 60 + k * 95; ink(c, [(x, 1320), (x + 6, 1240)], 6, seed=k, col=(.2, .22, .26))
            path(c, blob(x + 6, 1235, 38, 16, seed=k, wob=.2)); c.set_source_rgb(.2, .22, .26); c.fill()
        tanker(c, 1350, 1390, .55)
    def fg(c, t, lt):
        sea_surface(c, 1800, 1390, t, col=(.30, .32, .52, 1), deep=(.08, .10, .22, 1), H=1310)
        x = 900 + lt * 30
        c.save(); c.translate(0, math.sin(t * 2) * 6)
        tug(c, x, 1420, .9, rot=math.sin(t * 1.6) * .02); c.restore()
        sea_surface(c, 1800, 1440, t + 1, col=(.22, .26, .46, 1), deep=(.06, .08, .18, 1), H=1260, a=.55)
    return bg, fg

# H 11.60-14.85  every man locks his cabin door
DOORS_H = [(260, 'captain', 12.40), (1160, 'crew', 13.36), (2060, 'engineer', 14.20)]
@shot(11.60, 14.85, 2700, 1920, [(0, 540, 960, 1.0), (.9, 540, 960, 1.0), (1.5, 1290, 960, 1.0), (1.95, 1290, 960, 1.0), (2.45, 2160, 960, 1.0), (3.25, 2160, 960, 1.05)])
def _H():
    def bg(c):
        wall(c, 0, 0, 2700, 1250, col='#5E6E78', seed=41)
        floor(c, 0, 1250, 2700, 670, col='#3E3A3E', seed=42)
        for x in (700, 1600, 2500): ceiling_lamp(c, x, 120, .7, x)
        path(c, rect(0, 0, 2700, 1920)); c.set_source_rgba(.05, .06, .20, .30); c.fill()
        sg = wob_rect(1460, 420, 300, 170, 7, 3); paint(c, sg, hexc('#D8463B'), seed=7, tex=.1); outline(c, sg, 5, 7)
        text(c, "PIRATE ALERT", 1610, 490, 38, fill=(1, 1, 1)); text(c, "LOCK YOUR DOOR", 1610, 550, 32, fill=(1, .9, .6))
    def fg(c, t, lt):
        for k, (dx, who, tc) in enumerate(DOORS_H):
            op = 1 - ease(t, tc - .55, tc)
            door(c, dx, 800, 260, 450, op, seed=50 + k, part='back', glow_in=.35)
            if op > .02:
                actor(c, who, dx + 130, 1245, .78, view='front', expr='worried', t=t, ground=False,
                      pose=dict(r=((50, 40), (110 - 20 * (1 - op), 60))))
            door(c, dx, 800, 260, 450, op, seed=50 + k, part='front')
            lock_badge(c, dx + 130, 730, 1.0, True, ease(t, tc, tc + .15))
    return bg, fg

# I 14.85-16.20  because of pirates
@shot(14.85, 16.20, 1200, 2134, [(0, 600, 1000, 1.12), (1.35, 600, 900, 1.45)])
def _I():
    def bg(c):
        wall(c, 0, 0, 1200, 2134, col='#4E5C66', seed=61)
        path(c, rect(0, 0, 1200, 2134)); c.set_source_rgba(.04, .05, .18, .3); c.fill()
    def fg(c, t, lt):
        cx, cy, r = 600, 900, 330
        c.save(); c.arc(cx, cy, r, 0, 6.29); c.clip()
        night_sky(c, 1200, 2134, seed=6, moon=(.62, .32))
        sea_surface(c, 1200, 1000, t, col=(.12, .16, .30, 1), deep=(.04, .06, .14, 1), H=400)
        pirate_skiff(c, lerp(1000, 520, smooth(0, 1.35, lt)), 1010, .75)
        c.restore()
        ring = blob(cx, cy, r + 30, r + 30, seed=3, wob=.01, n=24)
        c.save(); path(c, ring); c.new_sub_path(); c.arc(cx, cy, r, 0, 6.29); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.set_source_rgb(*hexc('#A88B54')[:3]); c.fill(); c.restore()
        outline(c, ring, 7, 3); outline(c, blob(cx, cy, r, r, seed=4, wob=.01, n=24), 6, 4)
        for k in range(8):
            a = k / 8 * 6.28; c.save(); c.arc(cx + math.cos(a) * (r + 15), cy + math.sin(a) * (r + 15), 7, 0, 6.29); c.set_source_rgb(*INK); c.fill(); c.restore()
    return bg, fg

# J 16.20-19.30  4:30 am, Harrison walks to the toilet
@shot(16.20, 19.30, 2400, 1920, [(0, 540, 960, 1.0), (3.1, 1860, 960, 1.0)],
      labels=lambda c, t: tag(c, "4:30 AM", LABEL_TOP, 76, t, 16.48))
def _J():
    def bg(c):
        wall(c, 0, 0, 2400, 1250, col='#5E6E78', seed=71)
        floor(c, 0, 1250, 2400, 670, col='#3E3A3E', seed=72)
        for x in (500, 1400, 2200): ceiling_lamp(c, x, 120, .45, x)
        path(c, rect(0, 0, 2400, 1920)); c.set_source_rgba(.04, .05, .22, .38); c.fill()
        wall_clock(c, 380, 440, 120, 4, 30)
        door(c, 1000, 800, 240, 450, 0, seed=80)
    def fg(c, t, lt):
        op = ease(t, 18.5, 18.9)
        door(c, 2050, 800, 250, 450, op, seed=90, sign="WC", glow_in=.5 * op)
        x = lerp(420, 1980, smooth(.3, 2.9, lt)) if lt < 2.9 else 1980
        moving = .3 < lt < 2.9
        actor(c, 'harrison', x, 1250, .85, view='side', expr='sleepy', t=t,
              pose=walk_pose(lt * 7.5, 1 if moving else 0), blink=False)
    return bg, fg

# K 19.30-21.95  the boat flips and sinks
@shot(19.30, 21.95, 1500, 2800, [(0, 750, 900, 1.2), (.9, 750, 1000, 1.05), (2.65, 750, 1750, 1.0)],
      shake=lambda t: 14 * ease(t, 19.6, 19.9) * (1 - ease(t, 20.9, 21.3)))
def _K():
    def bg(c):
        night_sky(c, 1500, 1200, seed=11, moon=(.2, .2))
        vgrad(c, 0, 1100, 1500, 1700, [(0, (.10, .16, .30, 1)), (1, (.02, .05, .10, 1))])
        texture_layer(c, 0, 1100, 1500, 1700, 8, .2)
    def fg(c, t, lt):
        roll = math.pi * smooth(19.95, 21.0, t)
        sink = 900 * smooth(20.9, 21.95, t) + 60 * smooth(19.95, 21.0, t)
        tug(c, 750, 1160 + sink, 1.0, rot=roll, lights=t < 20.3)
        if t > 20.2: bubbles(c, 450, 1150, 600, sink + 400, t, n=20, seed=21, rise=300)
        sea_surface(c, 1500, 1150, t * 1.6, col=(.12, .20, .36, 1), deep=(.02, .05, .10, 1), H=1650, a=.62)
        if 19.9 < t < 21.2:
            for k in range(10):
                a = -math.pi * (k + .5) / 10; r0 = 300 + (t - 19.9) * 250
                path(c, blob(750 + math.cos(a) * r0, 1140 + math.sin(a) * r0 * .5, 18, 12, seed=k)); c.set_source_rgba(.85, .95, 1, .8 * (1 - (t - 19.9) / 1.3)); c.fill()
    return bg, fg

# L 21.95-24.90  every door locked, except one (flooded, upside-down corridor)
DOORS_L = [300, 900, 1500, 2100]
@shot(21.95, 24.90, 2700, 1920, [(0, 540, 960, 1.0), (1.7, 2160, 960, 1.0), (2.95, 2300, 940, 1.1)])
def _L():
    def bg(c):
        c.save(); c.translate(2700, 1920); c.rotate(math.pi)       # everything upside down
        wall(c, 0, 0, 2700, 1250, col='#5E6E78', seed=81)
        floor(c, 0, 1250, 2700, 670, col='#3E3A3E', seed=82)
        for k, x in enumerate(DOORS_L[:3]): door(c, 2700 - x - 260, 800, 260, 450, 0, seed=100 + k)
        c.restore()
        path(c, rect(0, 0, 2700, 1920)); c.set_source_rgba(.04, .22, .30, .55); c.fill()
        texture_layer(c, 0, 0, 2700, 1920, 3, .2)
    def fg(c, t, lt):
        x0 = 2700 - DOORS_L[3] - 260 + 2700 - 2700
        # the one open door (drawn upright in world space at the far right)
        dx = 2240
        door(c, dx, 670, 260, 450, ease(t, 23.6, 24.0), seed=120, glow_in=.8 * ease(t, 23.6, 24.0), interior=(.02, .08, .10))
        for k, x in enumerate(DOORS_L[:3]):
            wx = 2700 - (2700 - x - 260) - 130
            lock_badge(c, wx, 1200, 1.0, True, ease(t, 22.6 + k * .28, 22.75 + k * .28))
        lock_badge(c, dx + 130, 1200, 1.0, False, ease(t, 23.74, 23.9))
        hx = lerp(300, 2000, smooth(0, 1.75, lt))
        actor(c, 'harrison', hx, 560, .7, view='side', expr='scared', rot=math.pi / 2, pivot=(hx, 560 - 150 * .7), t=t,
              pose=swim_pose(t), ground=False)
        debris(c, 2700, 1920, t, n=24, seed=5)
        bubbles(c, hx - 100, 100, 500, 500, t, n=10, seed=31, rise=200)
    return bg, fg

# M1 24.90-27.15  the tiny washroom, air at the top
def washroom_bg(c, w, h, water_y, seed=111):
    c.save(); c.translate(w, h); c.rotate(math.pi)               # capsized: floor is now the ceiling
    tiles(c, 0, 0, w, h, col='#A9CBC6', seed=seed, size=90)
    floor(c, 0, h - 260, w, 260, col='#7E8F8C', seed=seed + 1)
    toilet(c, w * .70, h - 260, 1.2); sink(c, w * .25, h - 700, 1.1)
    c.restore()
    g = cairo.LinearGradient(0, water_y, 0, h)
    g.add_color_stop_rgba(0, .10, .36, .44, .78); g.add_color_stop_rgba(1, .02, .08, .12, .95)
    c.save(); c.rectangle(0, water_y, w, h - water_y); c.set_source(g); c.fill(); c.restore()
    path(c, rect(0, 0, w, water_y)); c.set_source_rgba(.05, .05, .16, .35); c.fill()

@shot(24.90, 27.15, 1200, 2134, [(0, 600, 1010, 1.6), (2.25, 600, 1010, 1.12)])
def _M1():
    WY = 1120
    def bg(c): washroom_bg(c, 1200, 2134, WY)
    def fg(c, t, lt):
        actor(c, 'harrison', 600, WY + 330, 1.0, view='front', expr='scared', t=t, ground=False,
              pose=dict(l=((-70, 10), (-130, -30)), r=((70, 10), (130, -30))), look=(0, -1))
        g = cairo.LinearGradient(0, WY, 0, 2134)
        g.add_color_stop_rgba(0, .12, .42, .50, .55); g.add_color_stop_rgba(1, .02, .08, .12, .85)
        sea_surface(c, 1200, WY + 4, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1100, a=.6)
        bubbles(c, 200, WY + 100, 800, 900, t, n=10, seed=41, rise=180)
    return bg, fg

# M2 27.15-30.30  pull out: the bubble is 30 m down
@shot(27.15, 30.30, 1700, 3020, [(0, 1000, 1910, 2.3), (2.2, 850, 1565, .66)],
      labels=None)
def _M2():
    def bg(c):
        night_sky(c, 1700, 300, seed=13, moon=(.85, .4))
        vgrad(c, 0, 280, 1700, 2740, [(0, (.16, .34, .46, 1)), (1, (.02, .06, .10, 1))])
        texture_layer(c, 0, 280, 1700, 2740, 12, .22)
        light_rays(c, 1700, 280, 1200, a=.08)
        sand = catmull([(0, 2200), (500, 2170), (1000, 2210), (1700, 2180), (1700, 3020), (0, 3020)], closed=True, n=4)
        paint(c, sand, (.32, .30, .28, 1), seed=4, tex=.2, shade=(850, 3020, 1200, .5))
        for k in range(14):
            r_ = random.Random(k); path(c, blob(r_.uniform(0, 1700), r_.uniform(2300, 2980), r_.uniform(20, 60), r_.uniform(12, 30), seed=k))
            c.set_source_rgba(.22, .2, .19, .8); c.fill()
        tug(c, 1000, 2050, 1.5, rot=math.pi, name=False, lights=False)
        # cut-away washroom window inside the hull
        win = wob_rect(940, 1860, 120, 110, 3, 2)
        path(c, win); c.set_source_rgb(.08, .25, .30); c.fill()
        path(c, rect(940, 1860, 120, 38)); c.set_source_rgb(.85, .93, .95); c.fill()
        outline(c, win, 5, 3)
        # depth line
    def fg(c, t, lt):
        sea_surface(c, 1700, 290, t, col=(.20, .40, .52, 1), deep=(.16, .34, .46, 1), H=60, a=.9)
        da = ease(lt, 1.9, 2.3)                    # depth marker appears only once the whole frame is in view
        if da > 0:
            ink(c, [(220, 300), (224, 2050)], 7, seed=5, col=(1, .95, .85), taper=.02, a=da)
            for y in (300, 2050): ink(c, [(170, y), (270, y)], 7, seed=y, col=(1, .95, .85), a=da)
            text(c, "30 m", 260, 1220, 120, fill=(1, .95, .85), stroke=INK, sw=10, anchor='l', a=da)
        actor(c, 'harrison', 1000, 1898 + 60, .12, view='front', expr='scared', t=t, ground=False)
        glow(c, 1000, 1880, 70 + 10 * math.sin(t * 4), (1, .95, .7), .55)
        bubbles(c, 900, 1050, 200, 800, t, n=8, seed=51, rise=160, size=.8)
    return bg, fg

# N 30.30-34.25  mattress, one bottle of Coke, waiting
AIRWY = 1330
def airpocket_bg(c, w, h, wy, seed=131, dark=0.0):
    washroom_bg(c, w, h, wy, seed)
    path(c, rect(0, 0, w, h)); c.set_source_rgba(0, 0, .04, .25 + dark); c.fill()

@shot(30.30, 34.25, 1300, 2311, [(0, 650, 1150, 1.0), (1.4, 700, 1080, 1.12), (2.9, 760, 1000, 1.38), (3.95, 780, 980, 1.45)])
def _N():
    def bg(c): airpocket_bg(c, 1300, 2311, AIRWY)
    def fg(c, t, lt):
        bob = math.sin(t * 1.4) * 6
        mattress(c, 650, AIRWY + bob, 560, 80, rot=.02)
        climb = smooth(0, .8, lt)
        hold = t >= 31.76
        e = 'scared' if t < 33.3 else 'tired'
        sy = lerp(AIRWY + 260, AIRWY - 40 + bob, climb)
        actor(c, 'harrison', 620, sy + 150 * .95, .95, view='side', expr=e, t=t, ground=False, pose=sit_pose(hold),
              hold=(('r', bottle_in_hand(-.15, .35 * pulse(t, 31.95, .5))),) if hold else ())
        sea_surface(c, 1300, AIRWY + 30, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1000, a=.55)
    return bg, fg

# O 34.25-37.70  every breath poisons the bubble (CO2)
@shot(34.25, 37.70, 1300, 2311, [(0, 650, 1120, 1.18), (3.45, 650, 1040, 1.32)])
def _O():
    def bg(c): airpocket_bg(c, 1300, 2311, 1500)
    def fg(c, t, lt):
        u = smooth(0, 3.4, lt)
        path(c, rect(0, 0, 1300, 1500)); c.set_source_rgba(.35, .55, .25, .32 * u); c.fill()
        actor(c, 'harrison', 560, 1500 + 150 * 1.25 - 120, 1.25, view='three_quarter', expr='worried' if lt < 1.6 else 'tired', t=t, ground=False)
        for k in range(int(lt / .9) + 1):
            tb = k * .9; age = lt - tb
            if age < 0: continue
            x = 720 + 60 * k % 300 + age * 40 + math.sin(t + k) * 20; y = 880 - age * 160
            y = max(y, 200 + k * 30 % 160)
            r = 40 + min(age, 2) * 30
            pts = blob(x, y, r * 1.3, r, seed=k + 3, wob=.12)
            paint(c, pts, (.55, .70, .45, .85), seed=k, tex=.05); outline(c, pts, 4, k, a=.7)
            text(c, "CO2", x, y + 14, 38 + min(age, 2) * 8, fill=(.15, .2, .1))
        sea_surface(c, 1300, 1505, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=820, a=.62)
    return bg, fg

# P 37.70-40.25  40 hours, 50, 60
@shot(37.70, 40.25, 1300, 2311, [(0, 650, 1150, 1.0), (.16, 650, 1150, 1.0), (.32, 650, 1160, 1.15), (1.06, 650, 1160, 1.15),
                                 (1.22, 650, 1190, 1.3), (1.68, 650, 1190, 1.3), (1.84, 650, 1200, 1.45)],
      labels=lambda c, t: [tag(c, s, LABEL_TOP, 92, t, t0) for s, t0, t1 in (("40 HOURS", 37.86, 38.76), ("50 HOURS", 38.76, 39.38), ("60 HOURS", 39.38, 99)) if t0 <= t < t1])
def _P():
    def bg(c): airpocket_bg(c, 1300, 2311, AIRWY, dark=.1)
    def fg(c, t, lt):
        d = smooth(0, 2.5, lt)
        bob = math.sin(t * 1.2) * 5
        mattress(c, 650, AIRWY + bob, 560, 80)
        actor(c, 'harrison', 880, AIRWY - 40 + bob, .85, view='front', expr='tired', t=t, ground=False,
              rot=-math.pi / 2, pivot=(880, AIRWY - 40 + bob), pose=lying_pose())
        sea_surface(c, 1300, AIRWY + 30, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1000, a=.55)
        path(c, rect(0, 0, 1300, 2311)); c.set_source_rgba(.0, .0, .03, .12 + .25 * d); c.fill()
    return bg, fg

# Q 40.25-42.95  family told he was dead
@shot(40.25, 42.95, 1300, 2311, [(0, 650, 1351, 1.0), (2.7, 620, 1405, 1.06)])
def _Q():
    def bg(c):
        wall(c, 0, 0, 1300, 1700, col='#E7B98A', seed=141, panels=False, rivets=False)
        floor(c, 0, 1700, 1300, 611, col='#9C6B4A', seed=142)
        window_day(c, 760, 520, 380, 420)
        fr = wob_rect(140, 560, 200, 240, 5, 2); paint(c, fr, hexc('#7A4F33'), seed=5, tex=.1); outline(c, fr, 5, 5)
        path(c, rect(160, 580, 160, 200)); c.set_source_rgb(.85, .9, .95); c.fill()
        ctxh = blob(240, 660, 40, 36, seed=7); paint(c, ctxh, hexc('#8A5A3C'), seed=7, tex=0); outline(c, ctxh, 3, 7)
        sofa = catmull([(620, 1450), (1240, 1440), (1260, 1700), (600, 1710)], closed=True, n=4)
        paint(c, sofa, hexc('#B5543A'), seed=8, tex=.14, shade=(930, 1700, 400, .3)); outline(c, sofa, 6, 8)
    def fg(c, t, lt):
        e = 'worried' if t < 41.66 else 'scared'
        actor(c, 'wife', 420, 1760, .95, view='three_quarter', expr=e, t=t,
              pose=dict(r=((60, 10), (66, -96)), l=((-30, 70), (-40, 140))), hold=(('r', phone_in_hand(.25)),))
        if t > 42.0:
            for k in range(3):
                ph = ((t - 42) * 1.3 + k / 3) % 1
                yy = 1760 - (150 + 200) * .95 - 92 * .95 + 20 + ph * 140
                path(c, blob(420 - 40, yy, 7, 11, seed=k)); c.set_source_rgba(.6, .85, 1, 1 - ph); c.fill()
        actor(c, 'kid', 860, 1800, .66, view='three_quarter', expr='worried', flip=True, t=t, look=(-1, -.5))
    return bg, fg

# R 42.95-45.35  a diver's light through the water
@shot(42.95, 45.35, 1300, 2311, [(0, 650, 1170, 1.3), (2.4, 650, 1200, 1.05)])
def _R():
    def bg(c): airpocket_bg(c, 1300, 2311, AIRWY, dark=.3)
    def fg(c, t, lt):
        u = smooth(.1, 1.6, lt)
        mattress(c, 650, AIRWY, 560, 80)
        lift = smooth(.9, 1.8, lt)
        actor(c, 'harrison', 880, AIRWY - 40, .85, view='front', expr='tired' if lt < 1.2 else 'shocked', t=t, ground=False,
              rot=-math.pi / 2 + .5 * lift, pivot=(880, AIRWY - 40), pose=lying_pose(), look=(1, 1))
        glow(c, lerp(200, 640, u), 1900, 380 + 120 * u, (1, .95, .7), .55 * u)
        beam(c, lerp(200, 640, u), 1950, -math.pi / 2 + .5 - .5 * u, 900, .25, .45 * u)
        sea_surface(c, 1300, AIRWY + 30, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1000, a=.55)
    return bg, fg

# S1 45.35-47.70  Harrison reaches out and grabs it
@shot(45.35, 47.70, 1200, 2134, [(0, 600, 1060, 1.12), (1.9, 600, 1080, 1.3), (2.35, 600, 1090, 1.36)],
      shake=lambda t: 18 * max(0, 1 - (t - 47.26) / .45) if t >= 47.26 else 0)
def _S1():
    WY = 700
    def bg(c):
        vgrad(c, 0, 0, 1200, WY, [(0, (.10, .12, .20, 1)), (1, (.18, .22, .30, 1))])
        vgrad(c, 0, WY, 1200, 2134 - WY, [(0, (.10, .36, .44, 1)), (1, (.02, .07, .11, 1))])
        texture_layer(c, 0, 0, 1200, 2134, 15, .22)
    def fg(c, t, lt):
        glow(c, 820, 1250, 500, (1, .95, .7), .4)
        u = smooth(.2, 1.9, lt); g = ease(t, 47.2, 47.32)
        hand(c, lerp(-300, 600, u), lerp(100, 960, u), 1.8, ang=.9, col='#8A5A3C', grip=g, arm_len=800)
        hand(c, 980, 1320, 1.8, ang=math.pi + .6, col='#3A3F48', sleeve='#2A2E36', glove=True, grip=g * .5, arm_len=600)
        sea_surface(c, 1200, WY, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1234, a=.45)
        bubbles(c, 300, 1000, 600, 900, t, n=12, seed=61, rise=220)
    return bg, fg

# S2 47.70-49.90  found alive (two-shot)
@shot(47.70, 48.40, 1300, 2311, [(0, 650, 1100, 1.12), (2.2, 650, 1150, 1.0)],
      labels=None)
def _S2():
    def bg(c): airpocket_bg(c, 1300, 2311, AIRWY, dark=.05)
    def fg(c, t, lt):
        actor(c, 'nico', 400, AIRWY + 230, 1.0, view='three_quarter', expr='shocked' if t < 48.1 else 'relieved', helmet_on=True, t=t, ground=False,
              pose=dict(r=((60, 20), (150, 0)), l=((-40, 60), (-60, 120))), hold=(('r', torch(-.35, 800, .28)),))
        actor(c, 'harrison', 880, AIRWY + 230, 1.0, view='three_quarter', expr='relieved', flip=True, t=t, ground=False,
              pose=dict(r=((60, 20), (150, 0)), l=((-40, 60), (-60, 120))))
        sea_surface(c, 1300, AIRWY + 30, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1000, a=.6)
    return bg, fg

# T 49.90-53.00  would you have waited, or swum for it?
@shot(48.40, 50.70, 1080, 1920, [(0, 540, 960, 1.0), (2.3, 540, 960, 1.0)],
      labels=lambda c, t: (tag(c, "WAIT?", 150, 84, t, 48.71), tag(c, "SWIM?", 1080, 84, t, 49.41, fill=(.98, .86, .4))))
def _T():
    def bg(c):
        c.save(); c.rectangle(0, 0, 1080, 960); c.clip(); c.translate(-110, -380); c.scale(1.0, 1.0)
        airpocket_bg(c, 1300, 2311, AIRWY, dark=.05); c.restore()
        c.save(); c.rectangle(0, 960, 1080, 960); c.clip()
        vgrad(c, 0, 960, 1080, 960, [(0, (.06, .20, .28, 1)), (1, (.01, .04, .08, 1))]); texture_layer(c, 0, 960, 1080, 960, 17, .22)
        c.restore()
        ink(c, [(0, 960), (1080, 964)], 14, seed=3, taper=0)
    def fg(c, t, lt):
        c.save(); c.rectangle(0, 0, 1080, 958); c.clip(); c.translate(-110, -380)
        mattress(c, 650, AIRWY + math.sin(t * 1.4) * 5, 560, 80)
        actor(c, 'harrison', 620, AIRWY - 40 + 150 * .95, .95, view='side', expr='worried', t=t, ground=False, pose=sit_pose(True), hold=(('r', bottle_in_hand()),))
        sea_surface(c, 1300, AIRWY + 30, t * 2, col=(.16, .46, .54, 1), deep=(.03, .10, .14, 1), H=1000, a=.55)
        c.restore()
        c.save(); c.rectangle(0, 966, 1080, 954); c.clip()
        sx = 300 + lt * 90
        beam(c, 1080, 1250, math.pi - .1, 700, .3, .15)
        actor(c, 'harrison', sx, 1660, .62, view='side', expr='scared', rot=math.pi / 2, pivot=(sx, 1660 - 150 * .62), t=t, pose=swim_pose(t), ground=False)
        bubbles(c, sx - 80, 1300, 260, 600, t, n=8, seed=71, rise=200)
        c.restore()
        ink(c, [(0, 960), (1080, 964)], 14, seed=3, taper=0)
    return bg, fg

# U 50.70-53.00  end card: comment + subscribe (no caption here)
@shot(50.70, END, 1300, 2311, [(0, 650, 1200, 1.12), (2.3, 650, 1180, 1.05)],
      labels=lambda c, t: (tag(c, "WANT THE FULL VIDEO?", LABEL_TOP + 40, 58, t, 50.80), tag(c, "COMMENT + SUBSCRIBE", LABEL_TOP + 180, 58, t, 51.15, fill=(.98, .86, .4))))
def _U():
    def bg(c): galley_bg(c, 1300, 2311, seed=33)
    def fg(c, t, lt):
        w = math.sin(t * 9) * 25
        actor(c, 'harrison', 430, 1820, 1.0, view='three_quarter', expr='grin', t=t, pose=dict(r=((95, -10), (160 + w, -110))))
        actor(c, 'nico', 880, 1820, 1.0, view='three_quarter', expr='relieved', helmet_on=True, flip=True, t=t, pose=dict(r=((95, -10), (160 - w, -110))))
    return bg, fg

# ====================================================================== render
CAP = None
def caption_for(t):
    for a, b, s in CUES:
        if a <= t < b: return s
    return None

def caption_layer(text):
    global CAP
    if CAP is None:
        CAP = {}
        CAP['r'] = bc.CaptionRenderer(HERE, '9:16', W, H, bc.default_profile('9:16', W, H, 'archivo-black'))
    if text not in CAP:
        layer, _ = CAP['r'].raster(text)
        a = np.asarray(layer).astype(np.float32) / 255.
        rgb = a[..., :3] * a[..., 3:4]                       # premultiply
        CAP[text] = (np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0]]), a[..., 3:4])
    return CAP[text]

def shot_at(t):
    for s in SHOTS:
        if s.t0 <= t < s.t1: return s
    return SHOTS[-1]

def render(t):
    FACES.clear()
    s = shot_at(t)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    cx, cy, z = s.cam(t)
    c.save(); c.scale(z, z); c.translate(-(cx - W / z / 2), -(cy - H / z / 2))
    bgs, sc = s.bg_surface()
    c.save(); c.scale(1 / sc, 1 / sc); c.set_source_surface(bgs, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
    s.fg(c, t, t - s.t0)
    c.restore()
    # gentle B6 vignette
    g = cairo.RadialGradient(W / 2, H * .45, H * .35, W / 2, H * .45, H * .8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .08, .04, .06, .35)
    c.set_source(g); c.paint()
    if s.labels: s.labels(c, t)
    surf.flush()
    img = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    cap = caption_for(t)
    if cap:
        rgb, a = caption_layer(cap)
        f = img[..., :3].astype(np.float32) / 255.
        img[..., :3] = np.clip((rgb + f * (1 - a)) * 255 + .5, 0, 255).astype(np.uint8)
    return img

def worker(args):
    i0, i1, out = args
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out

if __name__ == '__main__':
    import multiprocessing as mp
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    os.makedirs(HERE + '/qc', exist_ok=True)
    if mode == 'faces':
        def check(i):
            t = i / FPS; render(t); cap = caption_for(t); bad = []
            if cap:
                for who, x, y, r in FACES:
                    if -r < x < W + r and y + r * .9 > 1290 and y - r < 1432:
                        bad.append((round(t, 2), who, int(x), int(y), int(r), cap))
            return bad
        with mp.Pool(4) as pool:
            res = pool.map(check, range(0, int(END * FPS), 3))
        bad = [b for r in res for b in r]
        for b in bad: print(b)
        print('violations', len(bad))
    elif mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [s.t0 + (s.t1 - s.t0) * .6 for s in SHOTS]
        for t in ts:
            img = render(t)
            cairo.ImageSurface.create_for_data(img, cairo.FORMAT_ARGB32, W, H).write_to_png(f'{HERE}/qc/t{t:05.2f}.png')
            print('wrote', t)
    else:
        N = int(END * FPS); k = 8
        bounds = [round(N * i / k) for i in range(k + 1)]
        jobs = [(bounds[i], bounds[i + 1], f'{HERE}/qc/part{i}.mp4') for i in range(k)]
        with mp.Pool(4) as pool: parts = pool.map(worker, jobs)
        with open(HERE + '/qc/parts.txt', 'w') as f:
            for p in parts: f.write(f"file '{p}'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', HERE + '/qc/parts.txt', '-c', 'copy', HERE + '/qc/video_silent.mp4'], check=True)
        print('video done')
