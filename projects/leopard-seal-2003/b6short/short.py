"""Kirsty Brown / leopard seal B6 Short: painted-in-code 2D animation, 1080x1920 @30fps, voice by the channel owner.

Uses the directing-stickman-videos repo: B6 drawing grammar (../b6/kit.py), the repo's own B6 caption renderer
(scripts/b6_caption.py, Archivo Black portrait profile), the repo's b-audio-library SFX/music, and the repo's
smoothstep motion (b6_space.smooth) for every camera move.
"""
import sys, os, math, json, subprocess
SKILL = '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos'
sys.path.insert(0, SKILL + '/scripts')
import numpy as np
from scene import *
from cues import CUES
import b6_caption as bc
from b6_space import smooth

W, H, FPS = 1080, 1920, 30
END = 54.7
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

# ------------------------------------------------------------------ extra helpers for this film
def seal(ctx, x, y, s=1.0, flip=False, rot=0.0, **kw):
    """Leopard seal + record its head as a face so captions never sit over its mouth."""
    leopard_seal(ctx, x, y, s, rot=rot, flip=flip, **kw)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(-s if flip else s, s)
    dx, dy = ctx.user_to_device(340, -6); ex, ey = ctx.user_to_device(440, -6)
    ctx.restore()
    FACES.append(('seal', dx, dy, math.hypot(ex - dx, ey - dy)))

def swimmer(ctx, who, x, y, s, t, expr='neutral', left=False, kick=1.0):
    """Face-down snorkeller lying flat at the surface; (x, y) = hips, head toward +x (or -x)."""
    return actor(ctx, who, x, y + 150 * s, s, view='side', expr=expr, rot=-math.pi / 2 if left else math.pi / 2,
                 pivot=(x, y), flip=left, ground=False, t=t, pose=swim_pose(t, kick))

def silhouette(ctx, col, fn, rim=None):
    ctx.push_group(); fn(); pat = ctx.pop_group()
    if rim:                                   # soft light edge so a dark shape reads against dark water
        for dx, dy in ((-4, -4), (4, -4), (-4, 4), (4, 4), (0, -6)):
            ctx.save(); ctx.translate(dx, dy); ctx.set_source_rgba(*rim); ctx.mask(pat); ctx.restore()
    ctx.set_source_rgba(*col); ctx.mask(pat)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(min(1, a))

def antarctic(c, w, h, sea_y, seed=1, top=(.62, .80, .93, 1), height=380):
    polar_sky(c, 0, 0, w, sea_y + 20, top=top)
    mountains(c, w, sea_y - 6, seed=seed, height=height, n=max(6, int(w / 220)))
    vgrad(c, 0, sea_y, w, h - sea_y, [(0, (.18, .44, .56, 1)), (.45, (.06, .20, .30, 1)), (1, (.01, .04, .08, 1))])
    texture_layer(c, 0, sea_y, w, h - sea_y, seed + 1, .2)

def water(c, w, y, t, h=1500, a=.45):
    sea_surface(c, w, y, t, col=(.24, .52, .64, 1), deep=(.03, .10, .16, 1), H=h, a=a)

def snow_puffs(c, x, y, t, rate=6):
    for k in range(4):
        ph = (t * rate / 4 + k / 4) % 1
        path(c, blob(x - ph * 120 - k * 20, y - ph * 40, 14 + ph * 30, 10 + ph * 18, seed=k)); c.set_source_rgba(1, 1, 1, .7 * (1 - ph)); c.fill()

# ====================================================================== SHOTS
# A 0.00-3.50  you, snorkelling 20 m from shore in Antarctica
@shot(0.0, 3.50, 1400, 2489, [(0, 700, 1245, .78), (3.5, 820, 1120, 1.2)],
      labels=lambda c, t: tag(c, "20 m FROM SHORE", LABEL_TOP, 66, t, 1.0) if t < 2.72 else tag(c, "ANTARCTICA", LABEL_TOP, 78, t, 2.72))
def _A():
    SY = 1000
    def bg(c):
        antarctic(c, 1400, 2489, SY, seed=3)
        ice_block(c, 1080, SY - 34, 380, 64, seed=8, face=50)
        ice_block(c, -40, SY - 66, 520, 110, seed=5, face=96)
        station(c, 40, SY - 66, .42)
        light_rays(c, 1400, SY + 40, 1300, a=.10)
    def fg(c, t, lt):
        bob = math.sin(t * 1.6) * 5
        swimmer(c, 'you', 780, SY + 16 + bob, .72, t, kick=.35)
        water(c, 1400, SY, t, 1489, .42)
        bubbles(c, 640, SY + 60, 300, 500, t, n=6, seed=3, rise=100)
        u = ease(t, 1.0, 1.6)
        for k in range(8):
            x0 = 486 + k * 34
            if x0 < 486 + 230 * u: ink(c, [(x0, SY - 46), (x0 + 18, SY - 46)], 5, seed=k, col=(1, 1, 1), a=.95)
    return bg, fg

# B 3.50-6.40  under the surface: something rises out of the dark
@shot(3.50, 6.40, 1200, 2134, [(0, 600, 1067, 1.0), (2.9, 600, 1000, 1.14)])
def _B():
    SY = 260
    def bg(c):
        vgrad(c, 0, 0, 1200, 2134, [(0, (.62, .84, .88, 1)), (.13, (.24, .54, .64, 1)), (.55, (.06, .20, .30, 1)), (1, (.01, .04, .08, 1))])
        texture_layer(c, 0, 0, 1200, 2134, 9, .2)
        light_rays(c, 1200, SY, 1500, a=.16, n=7)
    def fg(c, t, lt):
        silhouette(c, (.04, .10, .16, .92), lambda: swimmer(c, 'you', 520, SY + 40, .62, t, kick=.6))
        bubbles(c, 430, SY + 60, 300, 400, t, n=8, seed=4, rise=140)
        u = smooth(3.55, 6.3, t)
        seal(c, lerp(860, 520, u), lerp(1180, 1230, u), lerp(.32, 1.0, u), rot=lerp(-.85, -1.15, u), phase=t * 3, wave=.8,
             sil=(.02, .05, .09, lerp(.45, .96, u)), glint=.25 + .75 * pulse(t, 5.68, .4))
    return bg, fg

# C 6.40-8.60  the leopard seal (this animal has done it before)
def floe_bg(c, seed=11, SY=1330):
    antarctic(c, 1300, 2311, SY, seed=seed)
    ice_block(c, 80, 1200, 1120, 150, seed=seed + 1, face=130)

@shot(6.40, 8.60, 1300, 2311, [(0, 650, 1155, 1.0), (2.2, 780, 1120, 1.38)],
      labels=lambda c, t: tag(c, "LEOPARD SEAL", LABEL_TOP, 76, t, 6.7))
def _C():
    def bg(c): floe_bg(c)
    def fg(c, t, lt):
        water(c, 1300, 1350, t, 960, .5)
        j = ease(t, 7.3, 7.55) * (1 - .35 * ease(t, 8.2, 8.5))
        seal(c, 560, 1146, 1.0, phase=t * .8, wave=.12, jaw=j, rest=True)
    return bg, fg

# D 8.60-12.55  1916: a leopard seal chases a man across the ice
def old_ice_bg(c, w, G, seed):
    polar_sky(c, 0, 0, w, G + 20, top=(.70, .76, .82, 1), bot=(.92, .92, .9, 1))
    mountains(c, w, G - 30, seed=seed, height=360, n=max(6, int(w / 260)))
    snow_ground(c, -20, G - 10, w + 40, 1920, seed=seed + 1)

@shot(8.60, 12.55, 2800, 1920, [(0, 700, 960, 1.0), (3.95, 2200, 960, 1.0)],
      labels=lambda c, t: tag(c, "1916 · SHACKLETON'S EXPEDITION", LABEL_TOP, 56, t, 8.8))
def _D():
    G = 1250
    def bg(c):
        old_ice_bg(c, 2800, G, 21)
    def fg(c, t, lt):
        u = smooth(8.6, 12.55, t)
        xo = lerp(800, 2330, u)
        lunge = max(0, math.sin((t - 9.4) * 5)) * 70 if t > 9.4 else 0
        xs = xo - 660 + lunge
        hump = 16 * abs(math.sin(t * 6))
        seal(c, xs, G - 62 - hump, .8, rot=.06 * math.sin(t * 6), jaw=.25 + .55 * max(0, math.sin((t - 9.4) * 5)), phase=t * 6, wave=.5, rest=True)
        snow_puffs(c, xs - 300, G - 10, t)
        actor(c, 'orde', xo, G, .85, view='side', expr='scared', t=t, pose=walk_pose(t * 13, 1.4))
        snow_puffs(c, xo - 40, G - 6, t, 8)
        sepia(c, 0, 0, 2800, 1920, .32)
    return bg, fg

# E 12.55-14.25  a rifle shot stops it
@shot(12.55, 14.25, 1200, 2134, [(0, 600, 1000, 1.0), (1.7, 600, 980, 1.02)],
      shake=lambda t: 16 * max(0, 1 - (t - 12.98) / .4) if t >= 12.98 else 0,
      labels=lambda c, t: tag(c, "1916", LABEL_TOP, 74, t, 12.6))
def _E():
    G = 1160
    def bg(c): old_ice_bg(c, 1200, G, 25)
    def fg(c, t, lt):
        fl = pulse(t, 12.98, .12)
        actor(c, 'wild', 220, G, .85, view='side', expr='neutral', t=t,
              pose=dict(r=((40, 30), (110, 26)), l=((70, 40), (160, 30))), hold=(('r', rifle(-.04, fl)),))
        if t > 13.0:
            a = 1 - ease(t, 13.0, 14.0)
            path(c, blob(560 + (t - 13) * 80, G - 260 - (t - 13) * 60, 30 + (t - 13) * 60, 22 + (t - 13) * 40, seed=3)); c.set_source_rgba(.95, .95, .95, .6 * a); c.fill()
        back = ease(t, 13.0, 13.6)
        seal(c, 860 + 30 * back, G - 30, .5, flip=True, jaw=.9 * (1 - ease(t, 13.0, 13.2)), phase=t * 2, wave=.3 * (1 - back), rest=True)
        sepia(c, 0, 0, 1200, 2134, .32)
    return bg, fg

# F 14.25-18.10  1985: another one bites an explorer's leg and drags
def shelf_bg(c, seed=41):
    polar_sky(c, 0, 0, 1200, 1300, top=(.58, .70, .82, 1)); mountains(c, 1200, 1180, seed=seed, height=300)
    vgrad(c, 0, 1250, 1200, 884, [(0, (.14, .34, .46, 1)), (1, (.02, .07, .12, 1))]); texture_layer(c, 0, 1250, 1200, 884, seed, .2)
    ice_block(c, -60, 1250, 760, 120, seed=seed + 2, face=320)

def shelf_water(c, t, a=.6):
    c.save(); c.rectangle(696, 0, 600, 2134); c.clip()
    sea_surface(c, 1200, 1266, t, col=(.20, .44, .56, 1), deep=(.02, .07, .12, 1), H=870, a=a); c.restore()

@shot(14.25, 18.10, 1200, 2134, [(0, 560, 1067, 1.0), (.8, 600, 1100, 1.1), (3.85, 650, 1140, 1.2)],
      shake=lambda t: 14 * max(0, 1 - (t - 14.88) / .5) if t >= 14.88 else 0,
      labels=lambda c, t: tag(c, "1985", LABEL_TOP, 76, t, 14.4))
def _F():
    def bg(c): shelf_bg(c)
    def fg(c, t, lt):
        pull = ease(t, 16.4, 17.6)
        wx = 520 + 60 * pull
        lean = -.22 * pull + .05 * math.sin(t * 14) * pull
        e = 'neutral' if t < 14.88 else 'shocked' if t < 15.5 else 'scared'
        pose = dict(legs=[((0, 0), (0, 0)), ((10, 0), (70, -10))])
        if t > 14.9: pose.update(l=((-40, -40), (-100, -110)), r=((60, -40), (120, -120)))
        fx, fy = wx + 74, 1240
        burst = smooth(14.7, 14.95, t)
        fin = (fx + 210, fy + 142); st = (fx + 290, fy + 300)
        cx_, cy_ = lerp(st[0], fin[0], burst), lerp(st[1], fin[1], burst)
        jaw = ease(t, 14.6, 14.8) * (1 - .75 * ease(t, 14.95, 15.05))
        if t > 14.82: seal(c, cx_, cy_, .6, flip=True, rot=.59, jaw=jaw, phase=t * 4, wave=.4)
        actor(c, 'wood', wx, 1250, .8, view='side', expr=e, t=t, rot=lean, pivot=(wx, 1250), pose=pose)
        shelf_water(c, t)
        splash(c, fx + 150, 1262, 14.88, t, 1.3)
        ripples(c, fx + 160, 1270, 14.9, t, 3, .6)
    return bg, fg

# G 18.10-19.25  he escapes
@shot(18.10, 19.25, 1200, 2134, [(0, 650, 1140, 1.2), (1.15, 560, 1100, 1.06)])
def _G():
    def bg(c): shelf_bg(c)
    def fg(c, t, lt):
        sk = smooth(18.1, 18.7, t)
        if t < 18.34:
            faded(c, 1 - ease(t, 18.12, 18.34), lambda: seal(c, lerp(794, 860, sk), lerp(1382, 1620, sk), .6, flip=True, rot=.59 + .3 * sk, phase=t * 3, wave=.5))
        u = smooth(18.15, 19.15, t)
        actor(c, 'wood', lerp(560, 250, u), 1250, .8, view='side', flip=True, expr='scared', t=t, pose=walk_pose(t * 13, 1.3))
        shelf_water(c, t)
        splash(c, 760, 1262, 18.45, t, 1.0); ripples(c, 780, 1270, 18.5, t, 3, .6)
    return bg, fg

# H 19.25-23.35  two attacks, two men alive. The third time is different.
@shot(19.25, 23.35, 1080, 1920, [(0, 540, 960, 1.0), (4.1, 540, 900, 1.08)])
def _H():
    def bg(c):
        vgrad(c, 0, 0, 1080, 1920, [(0, (.10, .18, .26, 1)), (1, (.02, .05, .09, 1))]); texture_layer(c, 0, 0, 1080, 1920, 51, .25)
    def fg(c, t, lt):
        seal(c, lerp(-320, 1400, lt / 4.1), 1720, .5, sil=(0, .02, .05, .75), phase=t * 3, glint=.5)
        if t > 21.48: glow(c, 540, 980, 360, (.9, .2, .2), .35 * ease(t, 21.48, 21.7) * (.8 + .2 * math.sin(t * 8)))
        dates_card(c, 540, 380, 640, 250, '1916', 'ALIVE', True, ease(t, 19.34, 19.55), seed=1)
        dates_card(c, 540, 680, 640, 250, '1985', 'ALIVE', True, ease(t, 20.14, 20.35), seed=2)
        dates_card(c, 540, 980, 640, 250, '2003', '?', False, ease(t, 21.48, 21.7), seed=3)
    return bg, fg

# I1 23.35-26.10  Kirsty Brown, 28, marine biologist
@shot(23.35, 26.10, 1200, 2134, [(0, 600, 1067, 1.25), (2.75, 600, 1010, 1.08)],
      labels=lambda c, t: tag(c, "KIRSTY BROWN · 28", LABEL_TOP, 66, t, 23.6) if t < 25.2 else tag(c, "MARINE BIOLOGIST", LABEL_TOP, 66, t, 25.2))
def _I1():
    def bg(c):
        polar_sky(c, 0, 0, 1200, 1250); mountains(c, 1200, 1150, seed=61, height=380)
        snow_ground(c, -20, 1140, 1240, 1000, seed=62)
        station(c, 640, 1160, .55)
    def fg(c, t, lt):
        wave_ = 23.7 < t < 24.7
        w = math.sin(t * 9) * 22
        actor(c, 'kirsty', 520, 1500, 1.2, view='three_quarter', expr='grin' if t < 25.0 else 'neutral', t=t,
              pose=dict(r=((60, -20), (110 + w, -120))) if wave_ else None)
    return bg, fg

# I2 26.10-28.45  snorkelling near her research station
@shot(26.10, 28.45, 1400, 2489, [(0, 760, 1245, .8), (2.35, 800, 1150, 1.0)],
      labels=lambda c, t: tag(c, "ROTHERA STATION · 2003", LABEL_TOP, 60, t, 27.5))
def _I2():
    SY = 1000
    def bg(c):
        antarctic(c, 1400, 2489, SY, seed=71)
        ice_block(c, -40, SY - 70, 620, 120, seed=72, face=100); station(c, 30, SY - 70, .6)
        light_rays(c, 1400, SY + 40, 1300, a=.1)
    def fg(c, t, lt):
        bob = math.sin(t * 1.6) * 5
        swimmer(c, 'kirsty', 880, SY + 16 + bob, .7, t, kick=.5)
        water(c, 1400, SY, t, 1489, .42)
        bubbles(c, 760, SY + 60, 300, 500, t, n=6, seed=13, rise=100)
    return bg, fg

# J 28.45-31.55  her partner is close by; the water looks empty
@shot(28.45, 31.55, 1200, 3200, [(0, 600, 1000, 1.0), (1.7, 600, 1000, 1.0), (2.75, 600, 2240, 1.0), (3.1, 600, 2240, 1.0)])
def _J():
    SY = 700
    def bg(c):
        polar_sky(c, 0, 0, 1200, SY + 20); mountains(c, 1200, SY - 6, seed=81, height=300)
        vgrad(c, 0, SY, 1200, 2500, [(0, (.20, .46, .58, 1)), (.5, (.06, .18, .28, 1)), (1, (.01, .03, .06, 1))]); texture_layer(c, 0, SY, 1200, 2500, 82, .2)
        light_rays(c, 1200, SY + 30, 1800, a=.12)
    def fg(c, t, lt):
        bob = math.sin(t * 1.6) * 5
        swimmer(c, 'kirsty', 300, SY + 16 + bob, .66, t, kick=.4)
        swimmer(c, 'partner', 800, SY + 18 - bob, .62, t, kick=.4)
        water(c, 1200, SY, t, 2500, .4)
        debris(c, 1200, 3200, t, n=40, a=.3)
        g = ease(t, 31.0, 31.25)
        if g > 0:
            for dx in (0, 34):
                c.arc(740 + dx, 3020, 6, 0, 6.29); c.set_source_rgba(.9, .95, 1, .7 * g); c.fill()
    return bg, fg

# K 31.55-34.20  Kirsty cries out... and disappears
@shot(31.55, 34.20, 1200, 2134, [(0, 600, 1000, 1.05), (1.4, 540, 960, 1.25), (2.65, 540, 960, 1.25)],
      shake=lambda t: 18 * max(0, 1 - (t - 33.1) / .6) if t >= 33.1 else 0)
def _K():
    SY = 1000
    def bg(c):
        polar_sky(c, 0, 0, 1200, SY + 20, top=(.55, .66, .78, 1)); mountains(c, 1200, SY - 6, seed=91, height=360)
        vgrad(c, 0, SY, 1200, 1134, [(0, (.18, .42, .54, 1)), (1, (.02, .06, .10, 1))]); texture_layer(c, 0, SY, 1200, 1134, 92, .2)
    def fg(c, t, lt):
        bob = math.sin(t * 1.8) * 5
        pe = 'neutral' if t < 32.35 else 'shocked'
        ppose = dict(l=((-50, -30), (-90, -110)), r=((50, -30), (90, -110))) if t > 32.4 else None
        actor(c, 'partner', 850, SY - 50 + 428 * .55 + bob, .55, view='three_quarter', flip=True, expr=pe, t=t, ground=False, pose=ppose)
        down = 165 * smooth(33.0, 33.3, t); alpha = 1 - ease(t, 33.18, 33.32)
        ke = 'neutral' if t < 32.24 else 'shocked'
        kpose = dict(l=((-60, -40), (-100, -140 + 20 * math.sin(t * 20))), r=((60, -40), (100, -140 - 20 * math.sin(t * 20)))) if t > 32.3 else None
        if alpha > 0:
            faded(c, alpha, lambda: actor(c, 'kirsty', 420, SY - 80 + 418 * .85 + bob + down, .85, view='front', expr=ke, t=t, ground=False, pose=kpose, blink=t < 32.2))
        water(c, 1200, SY, t * 1.4, 1134, .72)
        splash(c, 420, SY, 33.1, t, 1.5); ripples(c, 420, SY + 6, 33.2, t, 4, .8)
        if t > 33.45: snorkel_float(c, 470, SY + 2 + bob, .9, rot=math.sin(t * 2) * .1)
    return bg, fg

# L 34.20-37.35  a leopard seal has her, and it is swimming down
@shot(34.20, 37.35, 1200, 2600, [(0, 600, 960, 1.0), (3.15, 600, 1640, 1.0)])
def _L():
    def bg(c):
        vgrad(c, 0, 0, 1200, 2600, [(0, (.36, .62, .70, 1)), (.35, (.10, .28, .38, 1)), (1, (.01, .03, .06, 1))])
        texture_layer(c, 0, 0, 1200, 2600, 101, .22); light_rays(c, 1200, 0, 1600, a=.14)
    def fg(c, t, lt):
        u = smooth(0, 3.15, lt)
        cxs, cys = lerp(520, 640, u), lerp(700, 1380, u)
        rot = 1.05; s = .9
        nx, ny = cxs + math.cos(rot) * 410 * s, cys + math.sin(rot) * 410 * s
        seal(c, cxs, cys, s, rot=rot, sil=(.01, .03, .06, .95), phase=t * 4, wave=.8, glint=.7)
        silhouette(c, (.03, .07, .10, .97), rim=(.70, .88, .95, .55), fn=lambda: actor(c, 'kirsty', nx - 10, ny, .5, view='front', expr='scared', ground=False, t=t, blink=False,
                   rot=rot, pivot=(nx - 10, ny), pose=dict(l=((-60, -60), (-90, -150 + 14 * math.sin(t * 9))), r=((60, -60), (90, -150 - 14 * math.sin(t * 9))))))
        bubbles(c, nx - 260, cys - 900, 420, 900, t, n=14, seed=8, rise=220)
    return bg, fg

# M1 37.35-39.20  her partner sees her one last time
@shot(37.35, 39.20, 1200, 2134, [(0, 600, 1000, 1.15), (1.85, 600, 980, 1.3)])
def _M1():
    SY = 1000
    def bg(c):
        polar_sky(c, 0, 0, 1200, SY + 20, top=(.50, .60, .72, 1)); mountains(c, 1200, SY - 6, seed=111, height=330)
        vgrad(c, 0, SY, 1200, 1134, [(0, (.16, .40, .52, 1)), (1, (.02, .06, .10, 1))]); texture_layer(c, 0, SY, 1200, 1134, 112, .2)
    def fg(c, t, lt):
        bob = math.sin(t * 1.6) * 5
        actor(c, 'partner', 600, 840 + 428 * 1.25 + bob, 1.25, view='front', expr='scared', look=(0, 1), t=t, ground=False,
              pose=dict(l=((-50, 80), (-40, 170)), r=((50, 80), (40, 170))))
        water(c, 1200, SY, t, 1134, .66)
        bubbles(c, 300, SY + 80, 600, 700, t, n=10, seed=21, rise=120)
    return bg, fg

# M2 39.20-42.45  about five metres under; the seal still won't let go
@shot(39.20, 42.45, 1080, 1920, [(0, 540, 960, 1.0), (3.25, 560, 960, 1.12)],
      labels=lambda c, t: tag(c, "ABOUT 5 m DOWN", LABEL_TOP, 66, t, 39.3))
def _M2():
    def bg(c):
        vgrad(c, 0, 0, 1080, 1920, [(0, (.42, .68, .76, 1)), (.25, (.14, .36, .46, 1)), (1, (.01, .04, .08, 1))])
        texture_layer(c, 0, 0, 1080, 1920, 121, .22); light_rays(c, 1080, 0, 1500, a=.15, n=7)
    def fg(c, t, lt):
        y0, y5 = 430, 1060
        ink(c, [(120, y0), (124, y5)], 6, seed=3, col=(1, .96, .86), taper=0)
        for m in range(6):
            y = lerp(y0, y5, m / 5); ink(c, [(100, y), (150, y)], 5, seed=m, col=(1, .96, .86))
        text(c, "0 m", 170, y0 + 14, 40, fill=(1, .96, .86), stroke=INK, sw=6, anchor='l')
        text(c, "5 m", 170, y5 + 14, 40, fill=(1, .96, .86), stroke=INK, sw=6, anchor='l')
        sh = .14 * math.sin(t * 18) * ease(t, 40.78, 40.95) * (1 - ease(t, 41.9, 42.2))
        rot = .3 + sh; s = .5; cxs, cys = 560, 1000
        nx, ny = cxs + math.cos(rot) * 410 * s, cys + math.sin(rot) * 410 * s
        seal(c, cxs, cys, s, rot=rot, sil=(.01, .03, .06, .92), phase=t * 3, wave=.6, glint=.6)
        silhouette(c, (.03, .07, .10, .95), rim=(.70, .88, .95, .5), fn=lambda: actor(c, 'kirsty', nx - 6, ny, .34, view='front', expr='scared', ground=False, t=t, blink=False,
                   rot=rot, pivot=(nx - 6, ny), pose=dict(l=((-60, -60), (-90, -150)), r=((60, -60), (90, -150)))))
        bubbles(c, 480, 300, 300, 700, t, n=12, seed=31, rise=200)
    return bg, fg

# N 42.45-45.85  a boat races out; they reach her, but it's too late
@shot(42.45, 45.85, 2600, 1920, [(0, 620, 960, 1.0), (1.4, 1560, 960, 1.0), (3.4, 1660, 900, 1.12)])
def _N():
    SY = 1200
    def bg(c):
        antarctic(c, 2600, 1920, SY, seed=131, top=(.52, .60, .70, 1), height=360)
        ice_block(c, -40, SY - 40, 560, 80, seed=133, face=70); station(c, 40, SY - 40, .45)
    def fg(c, t, lt):
        bx = lerp(560, 1640, smooth(42.5, 43.9, t)); wake = 1 - ease(t, 43.6, 44.0)
        bob = math.sin(t * 2.2) * 6
        down = ease(t, 44.72, 45.2)
        if t > 43.9: ripples(c, 2090, SY + 10, 43.9, t, 3, .5, 1.2)
        if t > 43.9: snorkel_float(c, 2090, SY + 6 + bob, .8, rot=math.sin(t * 2) * .1)
        e = 'worried' if t < 44.72 else 'tired'
        actor(c, 'boat1', bx - 130, SY - 10 + bob, .7, view='three_quarter', expr=e, look=(.6, .6 * down), t=t, ground=False)
        actor(c, 'boat2', bx + 110, SY - 10 + bob, .7, view='three_quarter', expr=e, look=(.6, .6 * down), t=t, ground=False,
              pose=dict(r=((40, 10), (120, -10))) if t < 44.0 else None)
        rib(c, bx, SY + bob, 1.0, rot=-.04 * wake, wake=wake, t=t)
        water(c, 2600, SY + 12, t, 720, .5)
        path(c, rect(0, 0, 2600, 1920)); c.set_source_rgba(.16, .18, .24, .28 * down); c.fill()
    return bg, fg

# O1 45.85-49.45  the only person a leopard seal is known to have killed
@shot(45.85, 49.45, 1200, 2134, [(0, 600, 1067, 1.0), (3.6, 600, 1000, 1.1)],
      labels=lambda c, t: tag(c, "THE ONLY KNOWN HUMAN DEATH", LABEL_TOP, 56, t, 46.4))
def _O1():
    def bg(c):
        vgrad(c, 0, 0, 1200, 2134, [(0, (.16, .34, .44, 1)), (.5, (.04, .12, .19, 1)), (1, (.01, .02, .05, 1))])
        texture_layer(c, 0, 0, 1200, 2134, 141, .22); light_rays(c, 1200, 0, 1300, a=.10)
    def fg(c, t, lt):
        seal(c, lerp(160, 640, smooth(45.85, 49.45, t)), 900, .8, rot=-.05, phase=t * 2.5, wave=.7)
        path(c, rect(0, 0, 1200, 2134)); c.set_source_rgba(.01, .04, .08, .25); c.fill()
        bubbles(c, 200, 600, 800, 900, t, n=10, seed=41, rise=90, a=.5)
    return bg, fg

# O2 49.45-52.45  and no one can say for sure why it chose her
@shot(49.45, 52.45, 1200, 2134, [(0, 560, 1000, 1.1), (3.0, 640, 960, 1.45)],
      labels=lambda c, t: tag(c, "WHY?", LABEL_TOP, 110, t, 50.92, fill=(.98, .86, .4)))
def _O2():
    def bg(c):
        vgrad(c, 0, 0, 1200, 2134, [(0, (.10, .24, .32, 1)), (1, (.01, .02, .05, 1))]); texture_layer(c, 0, 0, 1200, 2134, 151, .22)
        light_rays(c, 1200, 0, 1100, a=.08)
    def fg(c, t, lt):
        seal(c, 140, 980, 2.0, phase=t * .8, wave=.12, glint=.6 + .4 * pulse(t, 50.92, .4))
        path(c, rect(0, 0, 1200, 2134)); c.set_source_rgba(.01, .04, .08, .18); c.fill()
    return bg, fg

# P 52.45-54.70  end card: comment + subscribe (no captions)
@shot(52.45, END, 1300, 2311, [(0, 650, 1200, 1.0), (2.25, 700, 1180, 1.12)],
      labels=lambda c, t: (tag(c, "WANT THE FULL VIDEO?", LABEL_TOP + 40, 58, t, 52.6), tag(c, "COMMENT + SUBSCRIBE", LABEL_TOP + 180, 58, t, 53.5, fill=(.98, .86, .4))))
def _P():
    def bg(c): floe_bg(c, seed=161)
    def fg(c, t, lt):
        water(c, 1300, 1350, t, 960, .5)
        seal(c, 560, 1146, 1.0, phase=t * .8, wave=.12, jaw=.35 * ease(t, 53.4, 53.7), rest=True)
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
