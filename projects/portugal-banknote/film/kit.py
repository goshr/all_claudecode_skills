"""Code-painted B6-style drawing kit (meme-head stick characters, painted matte worlds).
All art is drawn here from code; no bundled reference art is copied."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

INK = (46, 32, 28)
LIMB = (43, 29, 25)
SKIN = (250, 246, 242)
import os as _os
FONTS = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts") + "/"  # bundled OFL fonts; the repo copy is LFS pointers


def font(name, size):
    return ImageFont.truetype(FONTS + name, int(size))


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def chaikin(pts, it=2, closed=True):
    for _ in range(it):
        out = []
        n = len(pts)
        rng = range(n) if closed else range(n - 1)
        for i in rng:
            p, q = pts[i], pts[(i + 1) % n]
            out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]), (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        if not closed: out = [pts[0]] + out + [pts[-1]]
        pts = out
    return pts


def ellipse_pts(cx, cy, rx, ry, n=64, wob=0.0, seed=0, a0=0):
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    out = []
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        k = 1 + wob * (0.5 * math.sin(3 * a + ph[0]) + 0.3 * math.sin(5 * a + ph[1]) + 0.2 * math.sin(7 * a + ph[2]))
        out.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return out


_noise_cache = {}


def grain(w, h, scale=3, seed=1):
    key = (w, h, scale, seed)
    if key not in _noise_cache:
        rs = np.random.RandomState(seed)
        small = rs.rand(max(2, h // scale), max(2, w // scale)).astype(np.float32)
        img = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        _noise_cache[key] = (np.asarray(img).astype(np.float32) / 255.0 - 0.5)
    return _noise_cache[key]


class Canvas:
    """RGBA painting surface. Coordinates are logical units; `res` = pixels per unit."""

    def __init__(self, w, h, res=1.0, bg=None):
        self.w, self.h, self.res = w, h, res
        self.S = 2  # supersample
        self.px = (int(w * res * self.S), int(h * res * self.S))
        self.img = Image.new('RGBA', self.px, bg + (255,) if bg else (0, 0, 0, 0))

    def P(self, pts):
        k = self.res * self.S
        return [(x * k, y * k) for x, y in pts]

    def k(self, v):
        return v * self.res * self.S

    # ---- painted shapes -------------------------------------------------
    def shape(self, pts, fill, outline=6, shade=(1.07, 0.86), tex=0.05, smooth=0, ink=INK, wob=0.25,
              hi=None, closed=True, gradient_dir=(0, 1), alpha=255):
        if smooth: pts = chaikin(pts, smooth)
        pp = self.P(pts)
        xs, ys = [p[0] for p in pp], [p[1] for p in pp]
        x0, y0 = max(0, int(min(xs)) - 4), max(0, int(min(ys)) - 4)
        x1, y1 = min(self.px[0], int(max(xs)) + 5), min(self.px[1], int(max(ys)) + 5)
        if x1 <= x0 or y1 <= y0: return
        bw, bh = x1 - x0, y1 - y0
        mask = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in pp], fill=alpha)
        base = np.array(fill, np.float32)
        gx, gy = gradient_dir
        yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
        t = (xx / max(bw, 1)) * gx + (yy / max(bh, 1)) * gy
        t = np.clip(t / max(abs(gx) + abs(gy), 1e-6), 0, 1)
        mult = shade[0] + (shade[1] - shade[0]) * t
        col = base[None, None, :] * mult[..., None]
        if tex:
            g = grain(bw, bh, scale=max(3, int(5 * self.S)), seed=(x0 * 7 + y0) % 997)
            g2 = grain(bw, bh, scale=max(6, int(22 * self.S)), seed=(x0 + y0 * 3) % 991)
            col = col * (1 + tex * 0.45 * g[..., None] + tex * 1.5 * g2[..., None])
        if hi:  # soft highlight blob: (rx,ry, strength) relative position
            hx, hy, hs = hi
            d = ((xx / bw - hx) ** 2 + (yy / bh - hy) ** 2)
            col = col + 255 * hs * np.exp(-d / 0.04)[..., None]
        col = np.clip(col, 0, 255).astype(np.uint8)
        patch = Image.fromarray(col, 'RGB').convert('RGBA')
        patch.putalpha(mask)
        self.img.alpha_composite(patch, (x0, y0))
        if outline:
            self.ink(pts + ([pts[0]] if closed else []), outline, ink, wob=wob)

    def ink(self, pts, width, color=INK, wob=0.25, seed=None, taper=False, smooth=0):
        """Pressure-varying brush stroke."""
        if smooth: pts = chaikin(pts, smooth, closed=False)
        pp = self.P(pts)
        d = ImageDraw.Draw(self.img)
        r = random.Random(seed if seed is not None else int(pp[0][0] * 13 + pp[0][1]) % 10007)
        ph1, ph2 = r.uniform(0, 6), r.uniform(0, 6)
        n = len(pp)
        acc = 0
        for i in range(n - 1):
            (ax, ay), (bx, by) = pp[i], pp[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            steps = max(1, int(seg / (self.k(width) * 0.35 + 1)))
            for s in range(steps + 1):
                u = s / steps
                x, y = ax + (bx - ax) * u, ay + (by - ay) * u
                a = acc + seg * u
                wv = 1 + wob * (0.6 * math.sin(a / (self.k(40)) + ph1) + 0.4 * math.sin(a / self.k(13) + ph2))
                if taper:
                    f = (i + u) / (n - 1)
                    wv *= 0.35 + 0.65 * math.sin(math.pi * min(1, max(0, f))) ** 0.6
                rr = self.k(width) * wv / 2
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=color + (255,))
            acc += seg

    def ellipse(self, cx, cy, rx, ry, fill, outline=6, wob=0.02, seed=0, **kw):
        self.shape(ellipse_pts(cx, cy, rx, ry, 72, wob, seed), fill, outline, **kw)

    def rect(self, x, y, w, h, fill, outline=6, **kw):
        j = lambda v: v + random.Random(int(x * 3 + y * 7 + v)).uniform(-1.2, 1.2)
        self.shape([(j(x), j(y)), (j(x + w), j(y)), (j(x + w), j(y + h)), (j(x), j(y + h))], fill, outline, **kw)

    def blob(self, cx, cy, rx, ry, color, alpha=90, blur=20):
        """Soft painted shadow / glow."""
        layer = Image.new('RGBA', self.px, (0, 0, 0, 0))
        k = self.k(1)
        ImageDraw.Draw(layer).ellipse(((cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k), fill=color + (alpha,))
        layer = layer.filter(ImageFilter.GaussianBlur(blur * k))
        self.img.alpha_composite(layer)

    def text(self, x, y, s, size, color=INK, fname="ArchivoBlack.ttf", anchor='mm', angle=0, stroke=0, stroke_color=None):
        f = font(fname, self.k(size))
        if angle:
            tmp = Image.new('RGBA', (int(self.k(size) * (len(s) + 2)), int(self.k(size) * 2.5)), (0, 0, 0, 0))
            ImageDraw.Draw(tmp).text((tmp.width / 2, tmp.height / 2), s, font=f, fill=color + (255,), anchor='mm',
                                     stroke_width=int(self.k(stroke)), stroke_fill=(stroke_color or INK) + (255,))
            tmp = tmp.rotate(angle, resample=Image.BICUBIC, expand=True)
            self.img.alpha_composite(tmp, (int(self.k(x) - tmp.width / 2), int(self.k(y) - tmp.height / 2)))
        else:
            ImageDraw.Draw(self.img).text((self.k(x), self.k(y)), s, font=f, fill=color + (255,), anchor=anchor,
                                          stroke_width=int(self.k(stroke)), stroke_fill=(stroke_color or INK) + (255,))

    def paste(self, other, x, y):
        """Paste another Canvas (same res) at logical x,y."""
        im = other.final_ss()
        self.img.alpha_composite(im, (int(self.k(x)), int(self.k(y))))

    def final_ss(self):
        return self.img

    def final(self):
        return self.img.resize((int(self.w * self.res), int(self.h * self.res)), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Characters
# ---------------------------------------------------------------------------
class CharSpec(dict):
    pass


def draw_head(spec, expr='neutral', look=(0, 0), res=2.0):
    """Big egg-shaped meme head. Returns (Image RGBA, anchor dict) at `res` px/unit.
    Head local units: width 300."""
    W, H = 300, 270
    hw = spec.get('head_w', 360) / 300
    pad = 80
    c = Canvas(W * hw + 2 * pad, H * hw + 2 * pad + 60, res)
    cx, cy = pad + W * hw / 2, pad + 40 + H * hw / 2
    rx, ry = W * hw / 2, H * hw / 2
    shape = spec.get('head_shape', 'egg')
    if shape == 'long': rx, ry = rx * 0.9, ry * 1.12
    elif shape == 'round': ry = rx * 0.97
    seed = spec.get('seed', 3)
    back_hair = spec.get('back_hair')
    if back_hair: back_hair(c, cx, cy, rx, ry, spec)
    skin = spec.get('skin', SKIN)
    if spec.get('ears'):
        for s in (-1, 1):
            c.ellipse(cx + s * rx * 0.98, cy + ry * 0.08, rx * 0.17, ry * 0.22, mix(skin, (230, 170, 160), .25), outline=6, tex=0.02)
    # head shape: egg (wider at bottom) / round / long / square (super-ellipse)
    pts = []
    for i in range(90):
        a = 2 * math.pi * i / 90
        ca, sa = math.cos(a), math.sin(a)
        if shape == 'square':
            ca = math.copysign(abs(ca) ** 0.55, ca); sa = math.copysign(abs(sa) ** 0.55, sa)
        k = 1 + (0.06 if shape in ('egg', 'long') else 0.0) * math.sin(a)  # wider lower half
        pts.append((cx + rx * k * ca, cy + ry * sa))
    c.shape(pts, skin, outline=7.5, shade=(1.0, 0.93), tex=0.02, hi=(0.4, 0.3, 0.05), wob=0.3)
    # lavender underside shade
    c.blob(cx + rx * 0.05, cy + ry * 0.85, rx * 0.8, ry * 0.25, (196, 182, 214), alpha=60, blur=10)
    # re-ink the bottom outline a bit (the blob softened it)
    if shape != 'square':
        c.ink([(cx + rx * 1.06 * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 40)], 7.5, wob=0.3)
    # age lines
    if spec.get('old'):
        for s in (-1, 1):
            ex = cx + s * rx * 0.36
            c.ink([(ex + s * 52, cy - 8), (ex + s * 62, cy + 4)], 2.2, wob=0.2)
            c.ink([(ex + s * 54, cy + 4), (ex + s * 62, cy + 16)], 2.0, wob=0.2)
        c.ink([(cx - 35, cy - ry * 0.55), (cx + 35, cy - ry * 0.57)], 2.0, smooth=1)
        c.ink([(cx - 28, cy - ry * 0.47), (cx + 28, cy - ry * 0.48)], 2.0, smooth=1)
        c.ink([(cx - rx * 0.28, cy + ry * 0.38), (cx - rx * 0.36, cy + ry * 0.5)], 2.2)
        c.ink([(cx + rx * 0.28, cy + ry * 0.38), (cx + rx * 0.36, cy + ry * 0.5)], 2.2)
    # cheeks
    if spec.get('cheeks', True):
        for s in (-1, 1):
            c.blob(cx + s * rx * 0.55, cy + ry * 0.25, rx * 0.17, ry * 0.11, (236, 140, 150), alpha=120, blur=4)
            for h in range(4):
                hx = cx + s * rx * 0.55 - 18 + h * 10
                c.ink([(hx, cy + ry * 0.21), (hx + 6, cy + ry * 0.31)], 1.6, color=(222, 120, 128), wob=0.1)
    face(c, cx, cy, rx, ry, expr, look, spec)
    front_hair = spec.get('hair')
    if front_hair: front_hair(c, cx, cy, rx, ry, spec)
    acc = spec.get('accessory')
    if acc: acc(c, cx, cy, rx, ry, spec, expr)
    img = c.final()
    anchor = {'cx': cx * res, 'cy': cy * res, 'neck': (cx * res, (cy + ry * 0.95) * res), 'rx': rx * res, 'ry': ry * res}
    return img, anchor


def face(c, cx, cy, rx, ry, expr, look, spec):
    lx, ly = look
    fem = spec.get('female')
    ey = cy - ry * 0.05
    sep = rx * 0.36
    # eyes
    for s in (-1, 1):
        ex = cx + s * sep + lx * 10
        if expr in ('blink', 'sad_closed', 'peace'):
            c.ink([(ex - 24, ey + 2), (ex, ey + 10), (ex + 24, ey + 2)], 5.5, smooth=1)
            if fem:
                c.ink([(ex + s * 22, ey + 2), (ex + s * 34, ey - 6)], 3)
            continue
        if expr in ('shock', 'wow'):
            c.ellipse(ex, ey, 22, 26, (255, 255, 255), outline=4.5, tex=0, shade=(1, 1))
            c.ellipse(ex + lx * 6, ey + ly * 6, 9, 10, (30, 22, 20), outline=0, tex=0, shade=(1, 1))
        else:
            # half-lidded meme eye: white almond + pupil + heavy lid
            es = spec.get('eye', 1.0)
            c.shape(ellipse_pts(ex, ey + 3, 24 * es, 14 * es, 40), (255, 255, 255), outline=4.5, tex=0, shade=(1, 1))
            c.ellipse(ex + lx * 9 + 3, ey + 5 + ly * 4, 9.5 * min(es, 1.2), 9.5 * min(es, 1.2), (30, 22, 20), outline=0, tex=0, shade=(1, 1))
            lid = 7 if expr in ('smug', 'sly', 'doubt') else 1
            c.ink([(ex - 27, ey + lid - 6), (ex, ey + lid - 11), (ex + 27, ey + lid - 6)], 5.5, smooth=1)
        if fem:  # lashes
            for j in range(3):
                bx = ex + s * (14 + j * 7)
                c.ink([(bx, ey - 6 + j * 2), (bx + s * 9, ey - 14 + j * 3)], 2.6, wob=0)
    # brows
    bw = spec.get('brow', 6.5)
    for s in (-1, 1):
        ex = cx + s * sep
        if expr in ('smug', 'sly'):
            tilt = -12 if s == 1 else 0
            c.ink([(ex - 26, ey - 36 + (6 if s == -1 else 0)), (ex + 26, ey - 36 + tilt)], bw, wob=0.2)
        elif expr in ('sad', 'sad_closed', 'worried'):
            c.ink([(ex - 26 * s, ey - 46), (ex + 26 * s, ey - 34)], bw, wob=0.2)
        elif expr in ('shock', 'wow'):
            c.ink([(ex - 24, ey - 50), (ex, ey - 60), (ex + 24, ey - 50)], bw, smooth=1)
        elif expr == 'doubt':
            yy = -52 if s == 1 else -36
            c.ink([(ex - 24, ey + yy + 4), (ex, ey + yy - 4), (ex + 24, ey + yy + 4)], bw, smooth=1)
        elif expr in ('angry',):
            c.ink([(ex - 26 * s, ey - 46), (ex + 26 * s, ey - 30)], bw)
        else:
            c.ink([(ex - 24, ey - 38), (ex, ey - 44), (ex + 24, ey - 38)], bw, smooth=1)
    # nose
    nose = spec.get('nose')
    ny = cy + ry * 0.18
    nc = mix(spec.get('skin', SKIN), (200, 120, 110), .35)
    if nose == 'button':
        c.ellipse(cx + lx * 6, ny, 13, 10, nc, outline=4, tex=0)
    elif nose == 'long':
        c.ink([(cx + lx * 6 - 2, ny - 36), (cx + lx * 6 + 10, ny + 4), (cx + lx * 6 - 10, ny + 10)], 4.5, smooth=1)
    elif nose == 'hook':
        c.ink([(cx + lx * 6 - 6, ny - 34), (cx + lx * 6 + 16, ny), (cx + lx * 6 + 6, ny + 14), (cx + lx * 6 - 8, ny + 8)], 4.5, smooth=1)
    elif nose == 'big':
        c.ellipse(cx + lx * 6, ny + 2, 22, 17, nc, outline=4.5, tex=0)
    # mouth
    my = cy + ry * 0.42
    lip = spec.get('lip')
    if expr in ('smile', 'peace', 'happy'):
        pts = [(cx - 38, my - 6), (cx, my + 16), (cx + 38, my - 6)]
        if lip:
            c.shape([(cx - 36, my - 6), (cx, my + 2), (cx + 36, my - 6), (cx + 10, my + 18), (cx - 10, my + 18)], lip, outline=3.5, smooth=2, tex=0)
        c.ink(pts, 5, smooth=2)
    elif expr in ('grin', 'sly'):
        c.shape([(cx - 46, my - 10), (cx + 40, my - 16), (cx + 22, my + 16), (cx - 26, my + 14)], (255, 255, 255), outline=5, smooth=1, tex=0)
        for tx in (-20, 0, 20):
            c.ink([(cx + tx, my - 10), (cx + tx, my + 2)], 2.5)
    elif expr in ('shock', 'wow'):
        c.ellipse(cx, my + 4, 17, 22, (90, 40, 40), outline=5, tex=0, shade=(1, 0.8))
    elif expr in ('sad', 'sad_closed', 'worried'):
        c.ink([(cx - 28, my + 10), (cx, my), (cx + 28, my + 10)], 5, smooth=2)
    elif expr in ('smug', 'doubt'):
        c.ink([(cx - 24, my + 4), (cx + 6, my + 2), (cx + 26, my - 8)], 5, smooth=1)
    elif expr == 'talk':
        c.ellipse(cx, my + 2, 22, 12, (110, 50, 50), outline=5, tex=0, shade=(1, .85))
    else:
        c.ink([(cx - 24, my + 4), (cx + 24, my + 2)], 5)
        if lip:
            c.ink([(cx - 16, my + 3), (cx + 16, my + 2)], 4, color=lip)


def draw_body(spec, res=2.0):
    """Coat/dress silhouette with closed contour (no armholes). Body local width ~ 210, height ~ body_h."""
    bw = spec.get('body_w', 200)
    bh = spec.get('body_h', 260)
    pad = 40
    c = Canvas(bw + 2 * pad + 80, bh + 2 * pad, res)
    cx = pad + 40 + bw / 2
    top = pad
    spec['body_draw'](c, cx, top, bw, bh, spec)
    img = c.final()
    anchors = {
        'neck': (cx * res, (top + 6) * res),
        'sh_l': ((cx - bw * 0.36) * res, (top + 30) * res),
        'sh_r': ((cx + bw * 0.36) * res, (top + 30) * res),
        'hip_l': ((cx - bw * 0.18) * res, (top + bh - 8) * res),
        'hip_r': ((cx + bw * 0.18) * res, (top + bh - 8) * res),
    }
    return img, anchors


def coat_body(color, inner=(240, 232, 214), tie=None, vest=None, buttons=True, flare=0.12, length=1.0, collar=True):
    def f(c, cx, top, bw, bh, spec):
        hb = bh * length
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.28, top), (cx + bw * 0.28, top), (R - 4, top + 26), (R + bw * flare, top + hb), (L - bw * flare, top + hb), (L + 4, top + 26)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.1, 0.8), tex=0.07, hi=(0.35, 0.2, 0.05))
        # shirt V
        c.shape([(cx - 34, top + 2), (cx + 34, top + 2), (cx, top + 120)], inner, outline=4, tex=0.03)
        if vest:
            c.shape([(cx - 30, top + 40), (cx + 30, top + 40), (cx + 34, top + hb * 0.62), (cx, top + hb * 0.7), (cx - 34, top + hb * 0.62)], vest, outline=4, tex=0.05)
            for i in range(3): c.ellipse(cx, top + 75 + i * 34, 6, 6, (60, 40, 30), outline=0, tex=0)
        if tie:
            c.shape([(cx - 9, top + 10), (cx + 9, top + 10), (cx + 13, top + 95), (cx, top + 112), (cx - 13, top + 95)], tie, outline=3.5, tex=0.04)
        if collar:
            c.ink([(cx - 34, top + 2), (cx - 58, top + 70), (cx - 8, top + 130)], 4.5)
            c.ink([(cx + 34, top + 2), (cx + 58, top + 70), (cx + 8, top + 130)], 4.5)
        if buttons and not vest:
            for i in range(3): c.ellipse(cx + 14, top + 150 + i * 36, 6, 6, mix(color, (20, 15, 10), .5), outline=0, tex=0)
    return f


def dress_body(color, collar=(250, 246, 236), cardigan=None, belt=None, flare=0.3, pattern=None):
    def f(c, cx, top, bw, bh, spec):
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.26, top), (cx + bw * 0.26, top), (R - 6, top + 30), (cx + bw * 0.34, top + bh * 0.42),
               (R + bw * flare, top + bh), (L - bw * flare, top + bh), (cx - bw * 0.34, top + bh * 0.42), (L + 6, top + 30)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.1, 0.82), tex=0.06, hi=(0.4, 0.2, 0.06))
        if pattern == 'dots':
            r = random.Random(4)
            for _ in range(26):
                x = r.uniform(cx - bw * 0.5, cx + bw * 0.5); y = r.uniform(top + 50, top + bh - 20)
                c.ellipse(x, y, 5, 5, (250, 244, 230), outline=0, tex=0)
        if belt:
            c.shape([(cx - bw * 0.36, top + bh * 0.4), (cx + bw * 0.36, top + bh * 0.4), (cx + bw * 0.36, top + bh * 0.46), (cx - bw * 0.36, top + bh * 0.46)], belt, outline=3.5, tex=0.03)
        if cardigan:
            for s in (-1, 1):
                c.shape([(cx + s * 30, top + 4), (cx + s * bw * 0.27, top), (cx + s * (bw * 0.5 + 2), top + 30), (cx + s * (bw * 0.56), top + bh * 0.62), (cx + s * 22, top + bh * 0.62)],
                        cardigan, outline=6, smooth=1, shade=(1.08, 0.85), tex=0.08)
            for i in range(4): c.ellipse(cx + 32, top + 50 + i * 34, 5.5, 5.5, (245, 238, 225), outline=2.5, tex=0)
        if collar:
            for s in (-1, 1):
                c.shape([(cx, top + 6), (cx + s * 40, top - 2), (cx + s * 36, top + 30)], collar, outline=4, tex=0.02)
    return f


def hoodie_body(color, pocket=True, strings=True, text=None):
    def f(c, cx, top, bw, bh, spec):
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.3, top), (cx + bw * 0.3, top), (R, top + 34), (R + 6, top + bh), (L - 6, top + bh), (L, top + 34)]
        c.shape(pts, color, outline=7, smooth=1, shade=(1.08, 0.84), tex=0.07)
        c.shape([(cx - 46, top - 6), (cx + 46, top - 6), (cx + 30, top + 26), (cx - 30, top + 26)], mix(color, (0, 0, 0), .15), outline=5, smooth=1, tex=0.05)
        if strings:
            for s in (-1, 1): c.ink([(cx + s * 14, top + 20), (cx + s * 16, top + 80)], 3.5)
        if pocket:
            c.shape([(cx - 60, top + bh * 0.62), (cx + 60, top + bh * 0.62), (cx + 70, top + bh * 0.9), (cx - 70, top + bh * 0.9)], mix(color, (0, 0, 0), .1), outline=4.5, tex=0.05)
        if text:
            c.text(cx, top + bh * 0.4, text, 30, (250, 244, 230))
    return f


# ---- hair & accessories ------------------------------------------------------
def hair_side_part(color):
    def f(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.02, cy + ry * 0.05), (cx - rx * 1.0, cy - ry * 0.55), (cx - rx * 0.55, cy - ry * 1.02), (cx + rx * 0.3, cy - ry * 1.08),
               (cx + rx * 0.92, cy - ry * 0.7), (cx + rx * 1.04, cy - ry * 0.05), (cx + rx * 0.86, cy - ry * 0.1), (cx + rx * 0.8, cy - ry * 0.5),
               (cx + rx * 0.1, cy - ry * 0.62), (cx - rx * 0.45, cy - ry * 0.5), (cx - rx * 0.8, cy - ry * 0.35), (cx - rx * 0.86, cy + ry * 0.02)]
        c.shape(pts, color, outline=7, smooth=1, shade=(1.15, 0.85), tex=0.12, hi=(0.4, 0.25, 0.06))
    return f


def hair_bob(color, waves=True):
    def back(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.16, cy + ry * 0.5), (cx - rx * 1.2, cy - ry * 0.3), (cx - rx * 0.8, cy - ry * 1.0), (cx, cy - ry * 1.15), (cx + rx * 0.8, cy - ry * 1.0),
               (cx + rx * 1.2, cy - ry * 0.3), (cx + rx * 1.16, cy + ry * 0.5), (cx + rx * 0.9, cy + ry * 0.62), (cx - rx * 0.9, cy + ry * 0.62)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.1, 0.8), tex=0.12)

    def front(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.02, cy - ry * 0.1), (cx - rx * 0.9, cy - ry * 0.75), (cx - rx * 0.3, cy - ry * 1.06), (cx + rx * 0.5, cy - ry * 1.02), (cx + rx * 1.0, cy - ry * 0.55),
               (cx + rx * 1.04, cy + ry * 0.0), (cx + rx * 0.84, cy - ry * 0.35), (cx + rx * 0.25, cy - ry * 0.62), (cx - rx * 0.2, cy - ry * 0.45), (cx - rx * 0.6, cy - ry * 0.62), (cx - rx * 0.86, cy - ry * 0.4)]
        c.shape(pts, color, outline=7, smooth=1, shade=(1.15, 0.85), tex=0.12, hi=(0.35, 0.3, 0.06))
        if waves:
            for k in range(3):
                c.ink([(cx - rx * 0.6 + k * 60, cy - ry * 0.9 + k * 6), (cx - rx * 0.45 + k * 60, cy - ry * 0.75 + k * 6)], 3, color=mix(color, (255, 255, 255), .25))
    return back, front


def hair_bun_old(color=(224, 222, 218)):
    def back(c, cx, cy, rx, ry, spec):
        c.ellipse(cx + rx * 0.05, cy - ry * 1.12, rx * 0.36, ry * 0.3, color, outline=7, shade=(1.1, 0.82), tex=0.12, wob=0.05, seed=4)
        for k in range(3):
            c.ink([(cx - rx * 0.2 + k * 25, cy - ry * 1.3), (cx - rx * 0.1 + k * 25, cy - ry * 1.0)], 2.5, color=(170, 168, 170))

    def front(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.06, cy + ry * 0.15), (cx - rx * 1.04, cy - ry * 0.55), (cx - rx * 0.6, cy - ry * 1.0), (cx, cy - ry * 1.08), (cx + rx * 0.6, cy - ry * 1.0),
               (cx + rx * 1.04, cy - ry * 0.55), (cx + rx * 1.06, cy + ry * 0.15), (cx + rx * 0.88, cy - ry * 0.25), (cx + rx * 0.45, cy - ry * 0.6),
               (cx, cy - ry * 0.52), (cx - rx * 0.45, cy - ry * 0.6), (cx - rx * 0.88, cy - ry * 0.25)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.08, 0.84), tex=0.14, hi=(0.35, 0.25, 0.05))
        for k in range(5):  # curly texture
            a = -2.6 + k * 0.5
            x, y = cx + rx * 0.8 * math.cos(a), cy + ry * 0.85 * math.sin(a)
            c.ink([(x - 10, y), (x, y - 8), (x + 10, y)], 2.4, color=(160, 158, 160), smooth=1)
    return back, front


def hair_bald_sides(color=(225, 222, 216)):
    def front(c, cx, cy, rx, ry, spec):
        for s in (-1, 1):
            pts = [(cx + s * rx * 1.06, cy + ry * 0.1), (cx + s * rx * 1.02, cy - ry * 0.45), (cx + s * rx * 0.78, cy - ry * 0.62), (cx + s * rx * 0.84, cy - ry * 0.2)]
            c.shape(pts, color, outline=6, smooth=2, shade=(1.05, 0.85), tex=0.12)
    return front


def hair_afro_puff(color):
    def back(c, cx, cy, rx, ry, spec):
        c.ellipse(cx + rx * 0.15, cy - ry * 1.25, rx * 0.5, ry * 0.42, color, outline=7, wob=0.12, seed=7, shade=(1.15, 0.8), tex=0.18)

    def front(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.05, cy), (cx - rx * 0.95, cy - ry * 0.7), (cx - rx * 0.4, cy - ry * 1.05), (cx + rx * 0.4, cy - ry * 1.05), (cx + rx * 0.95, cy - ry * 0.7),
               (cx + rx * 1.05, cy), (cx + rx * 0.86, cy - ry * 0.35), (cx + rx * 0.2, cy - ry * 0.6), (cx - rx * 0.5, cy - ry * 0.55), (cx - rx * 0.86, cy - ry * 0.3)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.12, 0.82), tex=0.18, wob=0.5)
    return back, front


def hair_ponytail(color):
    def back(c, cx, cy, rx, ry, spec):
        c.shape([(cx + rx * 0.7, cy - ry * 0.6), (cx + rx * 1.4, cy - ry * 0.2), (cx + rx * 1.45, cy + ry * 0.8), (cx + rx * 1.2, cy + ry * 1.2), (cx + rx * 1.0, cy + ry * 0.5), (cx + rx * 0.8, cy - ry * 0.1)],
                color, outline=7, smooth=2, shade=(1.1, 0.8), tex=0.12)
    _, front = hair_bob(color, waves=False)
    return back, front


def glasses_round(frame=(60, 50, 45)):
    def f(c, cx, cy, rx, ry, spec, expr):
        ey = cy - ry * 0.05 + 4
        for s in (-1, 1):
            ex = cx + s * rx * 0.36
            pts = ellipse_pts(ex, ey, 40, 34, 48)
            c.ink(pts + [pts[0]], 4.5, color=frame, wob=0.1)
        c.ink([(cx - rx * 0.36 + 40, ey - 4), (cx, ey - 10), (cx + rx * 0.36 - 40, ey - 4)], 4, color=frame, smooth=1)
    return f


def glasses_square(frame=(30, 26, 24)):
    def f(c, cx, cy, rx, ry, spec, expr):
        ey = cy - ry * 0.05 + 4
        for s in (-1, 1):
            ex = cx + s * rx * 0.36
            c.ink([(ex - 42, ey - 30), (ex + 42, ey - 30), (ex + 40, ey + 28), (ex - 40, ey + 28), (ex - 42, ey - 30)], 8, color=frame, wob=0.05)
        c.ink([(cx - rx * 0.36 + 42, ey - 14), (cx + rx * 0.36 - 42, ey - 14)], 6, color=frame)
    return f


def combine(*fs):
    def f(*a):
        for g in fs:
            if g: g(*a)
    return f


def mustache(color=(70, 50, 40)):
    def f(c, cx, cy, rx, ry, spec, expr):
        my = cy + ry * 0.3
        c.shape([(cx - 8, my - 8), (cx - 60, my + 2), (cx - 70, my - 12), (cx - 50, my + 18), (cx, my + 10), (cx + 50, my + 18), (cx + 70, my - 12), (cx + 60, my + 2), (cx + 8, my - 8)],
                color, outline=4, smooth=1, tex=0.1)
    return f


def top_hat(color=(36, 32, 34), band=(150, 40, 50)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.85
        c.shape([(cx - rx * 0.95, top + 6), (cx + rx * 0.95, top + 6), (cx + rx * 0.9, top - 20), (cx - rx * 0.9, top - 20)], color, outline=6, smooth=1, tex=0.05)
        c.shape([(cx - rx * 0.55, top - 10), (cx + rx * 0.55, top - 10), (cx + rx * 0.5, top - ry * 1.0), (cx - rx * 0.5, top - ry * 1.0)], color, outline=6, tex=0.06, hi=(0.3, 0.3, 0.05))
        c.shape([(cx - rx * 0.55, top - 22), (cx + rx * 0.55, top - 22), (cx + rx * 0.54, top - 46), (cx - rx * 0.54, top - 46)], band, outline=4, tex=0.04)
    return f


def monocle():
    def f(c, cx, cy, rx, ry, spec, expr):
        ex, ey = cx + rx * 0.36, cy - ry * 0.05 + 4
        pts = ellipse_pts(ex, ey, 40, 40, 40)
        c.ink(pts + [pts[0]], 5, color=(190, 150, 60))
        c.ink([(ex + 30, ey + 30), (ex + 50, ey + 120)], 2.5, color=(190, 150, 60))
    return f


def visor_cap(color, bill=None):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.65
        c.shape([(cx - rx * 0.98, top + 10), (cx - rx * 0.8, top - ry * 0.4), (cx, top - ry * 0.5), (cx + rx * 0.8, top - ry * 0.4), (cx + rx * 0.98, top + 10)], color, outline=7, smooth=2, tex=0.1, shade=(1.15, 0.85))
        c.shape([(cx - rx * 0.2, top + 4), (cx + rx * 1.25, top - 6), (cx + rx * 1.3, top + 22), (cx - rx * 0.1, top + 26)], bill or mix(color, (0, 0, 0), .2), outline=6, smooth=1, tex=0.06)
    return f


def beanie(color):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.55
        c.shape([(cx - rx * 1.0, top + 10), (cx - rx * 0.85, top - ry * 0.45), (cx, top - ry * 0.62), (cx + rx * 0.85, top - ry * 0.45), (cx + rx * 1.0, top + 10)], color, outline=7, smooth=2, tex=0.14)
        c.shape([(cx - rx * 1.04, top - 4), (cx + rx * 1.04, top - 4), (cx + rx * 1.04, top + 34), (cx - rx * 1.04, top + 34)], mix(color, (0, 0, 0), .15), outline=6, tex=0.1)
    return f


def curlers_scarf(color=(232, 120, 150)):
    def f(c, cx, cy, rx, ry, spec, expr):
        for k in range(4):
            x = cx - rx * 0.6 + k * rx * 0.4
            c.ellipse(x, cy - ry * 0.95, 26, 20, (120, 170, 210), outline=5, tex=0.05, seed=k)
        c.shape([(cx - rx * 1.05, cy - ry * 0.55), (cx - rx * 0.7, cy - ry * 0.95), (cx + rx * 0.7, cy - ry * 0.95), (cx + rx * 1.05, cy - ry * 0.55), (cx + rx * 0.7, cy - ry * 0.75), (cx - rx * 0.7, cy - ry * 0.75)],
                color, outline=6, smooth=1, tex=0.1)
        c.shape([(cx + rx * 0.85, cy - ry * 0.75), (cx + rx * 1.25, cy - ry * 1.05), (cx + rx * 1.2, cy - ry * 0.6)], color, outline=5, tex=0.1)
    return f


def earrings(color=(230, 190, 80)):
    def f(c, cx, cy, rx, ry, spec, expr):
        for s in (-1, 1):
            c.ellipse(cx + s * rx * 0.98, cy + ry * 0.3, 9, 9, color, outline=3, tex=0)
    return f


def pearl_necklace():
    def f(c, cx, cy, rx, ry, spec, expr):
        pass
    return f


# ---------------------------------------------------------------------------
# Posing
# ---------------------------------------------------------------------------
def two_bone(sx, sy, hx, hy, l1, l2, bend=1):
    """Elbow position for shoulder S -> hand H with segment lengths (planar IK)."""
    dx, dy = hx - sx, hy - sy
    d = math.hypot(dx, dy)
    d = min(d, l1 + l2 - 0.01)
    if d < 1e-3: return sx + l1, sy
    a = math.atan2(dy, dx)
    cosb = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    b = math.acos(max(-1, min(1, cosb)))
    ang = a - bend * b
    return sx + l1 * math.cos(ang), sy + l1 * math.sin(ang)


def limb_stroke(draw, pts, width, color=LIMB):
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=color + (255,), width=int(width))
    for p in pts[1:-1] + [pts[0]]:
        r = width / 2
        draw.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=color + (255,))


class Actor:
    """A posable meme-head character. All anchor math in character units (head width 300)."""

    def __init__(self, spec):
        self.spec = spec
        self.head_cache = {}
        self.body_img, self.body_anchor = draw_body(spec, res=2.0)
        self.res = 2.0

    def head(self, expr, look):
        key = (expr, look)
        if key not in self.head_cache:
            self.head_cache[key] = draw_head(self.spec, expr, look, res=self.res)
        return self.head_cache[key]

    def render(self, pose, scale):
        cv, foot, hands = self._render(pose, scale * 2)
        cv = cv.resize((cv.width // 2, cv.height // 2), Image.LANCZOS)
        hands = {k: tuple((p[0] / 2, p[1] / 2) for p in v) for k, v in hands.items()}
        self.last_face = tuple(v / 2 for v in self.last_face)
        return cv, (foot[0] / 2, foot[1] / 2), hands

    def _render(self, pose, scale):
        """Return (RGBA image, foot_anchor_px) for the given pose at `scale` screen px per char unit.
        pose: dict(expr, look, tilt (deg), bob, lean (deg), arms: {'l': (hx,hy) or None, 'r': ...} relative to shoulder in units,
              legs: 'stand'|('walk',phase)|'sit', hold: fn(draw, pts) optional, hidden_legs bool)"""
        S = self.res
        k = scale / S  # sprite px -> screen px
        spec = self.spec
        bimg, ba = self.body_img, self.body_anchor
        expr, look = pose.get('expr', 'neutral'), pose.get('look', (0, 0))
        himg, ha = self.head(expr, look)
        leg_len = spec.get('leg_len', 170) * 0.78
        limb_w = spec.get('limb_w', 9.5)
        # canvas big enough
        Wc = int((max(bimg.width, himg.width) + 500 * S) * k) + 40
        Hc = int((bimg.height + himg.height + leg_len * S + 120 * S) * k) + 40
        cv = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
        ox = Wc / 2
        foot_y = Hc - 20
        # body position: hips at foot_y - leg_len
        hip_y = foot_y - (leg_len * S * k if pose.get('legs', 'stand') != 'sit' else leg_len * S * k * 0.55)
        hip_y -= pose.get('bob', 0) * S * k
        bx = ox - ba['neck'][0] * k
        by = hip_y - ba['hip_l'][1] * k
        lean = pose.get('lean', 0)
        # legs
        d = ImageDraw.Draw(cv)
        lw = limb_w * S * k
        legs = pose.get('legs', 'stand')
        for side, hip in (('l', ba['hip_l']), ('r', ba['hip_r'])):
            hx, hy = bx + hip[0] * k, by + hip[1] * k
            if legs == 'stand':
                fx, fy = hx + (-6 if side == 'l' else 6) * S * k, foot_y
                pts = [(hx, hy), (fx, fy)]
            elif legs == 'sit':
                kx = hx + (70 if side == 'l' else 80) * S * k * pose.get('face', 1)
                pts = [(hx, hy), (kx, hy + 4 * S * k), (kx + 6 * S * k, hy + 90 * S * k)]
                fx, fy = pts[-1]
            else:
                ph = legs[1] + (0 if side == 'l' else math.pi)
                sw = math.sin(ph) * pose.get('stride', 38) * S * k * pose.get('face', 1)
                lift = max(0, math.cos(ph)) * 16 * S * k
                fx, fy = hx + sw, foot_y - lift
                kx, ky = (hx + fx) / 2 + 12 * S * k * pose.get('face', 1) * max(0, math.cos(ph)), (hy + fy) / 2
                pts = [(hx, hy), (kx, ky), (fx, fy)]
            if not pose.get('hidden_legs'):
                limb_stroke(d, pts, lw)
                sh = spec.get('shoe', LIMB)
                fx, fy = pts[-1]
                d.ellipse((fx - lw * 1.9, fy - lw * 1.0, fx + lw * 1.9 + lw * pose.get('face', 1) * 0.6, fy + lw * 0.9), fill=sh + (255,))
        # body (with lean via rotate around hips)
        bl = bimg.resize((max(1, int(bimg.width * k)), max(1, int(bimg.height * k))), Image.LANCZOS)
        if lean:
            bl = bl.rotate(lean, resample=Image.BICUBIC, expand=False, center=(ba['hip_l'][0] * k + 0.5 * (ba['hip_r'][0] - ba['hip_l'][0]) * k, ba['hip_l'][1] * k))
        cv.alpha_composite(bl, (int(bx), int(by)))
        # shoulders (rotate with lean)
        cxh, cyh = bx + (ba['hip_l'][0] + ba['hip_r'][0]) / 2 * k, by + ba['hip_l'][1] * k
        rl = math.radians(-lean)

        def rot(px, py):
            dx, dy = px - cxh, py - cyh
            return cxh + dx * math.cos(rl) - dy * math.sin(rl), cyh + dx * math.sin(rl) + dy * math.cos(rl)
        neck = rot(bx + ba['neck'][0] * k, by + ba['neck'][1] * k)
        arm_l1, arm_l2 = spec.get('arm_l1', 82), spec.get('arm_l2', 82)
        hands = {}
        for side in ('l', 'r'):
            sp = rot(bx + ba['sh_' + side][0] * k, by + ba['sh_' + side][1] * k)
            tgt = (pose.get('arms') or {}).get(side)
            if tgt is None:
                tgt = ((-28 if side == 'l' else 28), 150)
            tx, ty = sp[0] + tgt[0] * S * k, sp[1] + tgt[1] * S * k
            bend = (1 if side == 'l' else -1) * pose.get('elbow', 1)
            ex, ey = two_bone(sp[0], sp[1], tx, ty, arm_l1 * S * k, arm_l2 * S * k, bend)
            hx2, hy2 = two_bone(sp[0], sp[1], tx, ty, arm_l1 * S * k, arm_l2 * S * k, bend), None
            # actual hand after clamp
            ang = math.atan2(ty - ey, tx - ex)
            dd = min(math.hypot(tx - ex, ty - ey), arm_l2 * S * k)
            hx, hy = ex + dd * math.cos(ang), ey + dd * math.sin(ang)
            hands[side] = (sp, (ex, ey), (hx, hy))
        # props held behind hands
        holds = pose.get('holds') or []
        for hfn in holds:
            if hfn.get('behind_arms', True): hfn['fn'](cv, hands, k, S)
        for side in ('l', 'r'):
            sp, el, hd = hands[side]
            limb_stroke(d, [sp, el, hd], lw)
            r = lw * 1.55
            d.ellipse((hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r), fill=LIMB + (255,))
        for hfn in holds:
            if not hfn.get('behind_arms', True): hfn['fn'](cv, hands, k, S)
            for side in hfn.get('sides', ()):  # fingers curl OVER the prop so it sits inside a fist
                draw_fist(d, hands[side], lw, side)
        # head
        hl = himg.resize((max(1, int(himg.width * k)), max(1, int(himg.height * k))), Image.LANCZOS)
        tilt = pose.get('tilt', 0) + lean * 0.6
        if tilt:
            hl = hl.rotate(tilt, resample=Image.BICUBIC, expand=False, center=(ha['neck'][0] * k, ha['neck'][1] * k))
        hx0 = neck[0] - ha['neck'][0] * k
        hy0 = neck[1] - ha['neck'][1] * k + spec.get('neck_overlap', 30) * S * k
        cv.alpha_composite(hl, (int(hx0), int(hy0)))
        self.last_face = (hx0 + ha['cx'] * k, hy0 + ha['cy'] * k, ha['rx'] * k * 0.95, ha['ry'] * k * 0.95)
        return cv, (ox, foot_y), hands


def draw_fist(d, hand, lw, side):
    """Three knuckle pads across the forearm direction plus a thumb, drawn on top of the held prop."""
    _, el, hd = hand
    ang = math.atan2(hd[1] - el[1], hd[0] - el[0])
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    r = lw * 1.55
    fx, fy = hd[0] + ux * r * 0.85, hd[1] + uy * r * 0.85
    for j in (-1, 0, 1):
        cx_, cy_ = fx + px * j * r * 0.72, fy + py * j * r * 0.72
        rr = r * (0.52 if j else 0.58)
        d.ellipse((cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr), fill=LIMB + (255,))
    s = 1 if side == 'r' else -1
    tx, ty = hd[0] + px * s * r * 1.05 + ux * r * 0.25, hd[1] + py * s * r * 1.05 + uy * r * 0.25
    limb_stroke(d, [hd, (tx, ty)], lw * 1.05)
    d.ellipse((tx - r * 0.45, ty - r * 0.45, tx + r * 0.45, ty + r * 0.45), fill=LIMB + (255,))


def ss_line_layer(size, fn, ss=2):
    """Helper to draw antialiased things: fn(draw, ss) draws at ss scale; returns downsampled RGBA."""
    im = Image.new('RGBA', (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), ss)
    return im.resize(size, Image.LANCZOS)


def flat_cap(color=(120, 100, 80)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.62
        c.shape([(cx - rx * 1.02, top + 20), (cx - rx * 0.85, top - ry * 0.32), (cx + rx * 0.2, top - ry * 0.45), (cx + rx * 0.95, top - ry * 0.25), (cx + rx * 1.25, top + 18), (cx + rx * 0.6, top + 30)],
                color, outline=7, smooth=2, tex=0.18, shade=(1.15, 0.82))
        c.ink([(cx - rx * 0.6, top - 10), (cx + rx * 0.4, top - ry * 0.3)], 3, color=mix(color, INK, .4), smooth=1)
    return f


def braids(color):
    def back(c, cx, cy, rx, ry, spec):
        for s in (-1, 1):
            x = cx + s * rx * 1.0
            pts = [(x - 16, cy - ry * 0.3), (x + 16, cy - ry * 0.3), (x + 18 * s + 10, cy + ry * 1.0), (x + 18 * s - 12, cy + ry * 1.0)]
            c.shape(pts, color, outline=6, smooth=1, tex=0.1)
            for k in range(4):
                yy = cy - ry * 0.1 + k * ry * 0.28
                c.ink([(x + 18 * s * k / 4 - 14, yy), (x + 18 * s * k / 4 + 14, yy + 10)], 2.5, color=mix(color, (255, 255, 255), .2))
            c.ellipse(x + 18 * s, cy + ry * 1.05, 16, 10, (220, 80, 100), outline=4)
    _, front = hair_bob(color, waves=False)
    return back, front
