"""B6-style drawing kit, painted entirely in code (no AI images, no copied example art).

Follows the B6 drawing grammar from directing-stickman-videos/references/b6-art-direction.md:
asymmetric slightly flattened meme heads, heavy short lids with low pupils, uneven brows, off-centre mouths,
loose pressure-varying ink (#2B1D19) with a few repasses, broad matte paint with local texture,
pale-violet underside shadows, warm diffuse light, sparse single-stroke stick limbs with small dark hands.
"""
import math, random
import cairo
import numpy as np

INK = (0x2B / 255, 0x1D / 255, 0x19 / 255)

def hexc(s, a=1.0):
    s = s.lstrip("#")
    return (int(s[0:2], 16) / 255, int(s[2:4], 16) / 255, int(s[4:6], 16) / 255, a)

def mix(c1, c2, t):
    return tuple(c1[i] * (1 - t) + c2[i] * t for i in range(3)) + ((c1[3] if len(c1) > 3 else 1),)

# ---------------------------------------------------------------- geometry
def catmull(pts, closed=False, n=12):
    """Smooth a polyline with Catmull-Rom; returns dense points."""
    P = list(pts)
    if len(P) < 3: return P
    if closed: P = [P[-1]] + P + [P[0], P[1]]
    else: P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            x = .5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = .5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed: out.append(P[-2])
    return out

def blob(cx, cy, rx, ry, seed=1, wob=.06, tilt=0.0, flat=0.0, n=14):
    """Irregular closed contour (asymmetric head / rock / cloud)."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        r = 1 + wob * (math.sin(2 * a + ph[0]) * .6 + math.sin(3 * a + ph[1]) * .3 + math.sin(5 * a + ph[2]) * .15)
        x, y = math.cos(a) * rx * r, math.sin(a) * ry * r
        if y > 0: y *= (1 - flat)                       # flatter jaw
        ca, sa = math.cos(tilt), math.sin(tilt)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def path(ctx, pts, closed=True):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    if closed: ctx.close_path()

# ---------------------------------------------------------------- texture
_TEX = {}
def noise_surface(w, h, seed=0, scale=48, contrast=1.0):
    """Low-frequency value noise as an ARGB surface of grey (for matte paint variation)."""
    key = (w, h, seed, scale)
    if key in _TEX: return _TEX[key]
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for octave in range(4):
        s = max(2, scale >> octave)
        gh, gw = h // s + 2, w // s + 2
        g = rng.random((gh, gw)).astype(np.float32)
        ys = np.linspace(0, gh - 1.001, h); xs = np.linspace(0, gw - 1.001, w)
        y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        acc += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= .5
    acc = (acc / tot - .5) * contrast + .5
    v = np.clip(acc * 255, 0, 255).astype(np.uint8)
    arr = np.zeros((h, w, 4), np.uint8); arr[..., 0] = v; arr[..., 1] = v; arr[..., 2] = v; arr[..., 3] = 255
    surf = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, w, h)
    _TEX[key] = (surf, arr)
    return _TEX[key]

def paint(ctx, pts, col, seed=0, tex=.10, shade=None, light=None, closed=True):
    """Matte painted fill: flat pigment + local texture (moves with the art) + optional soft shade/light."""
    ctx.save()
    path(ctx, pts, closed); ctx.set_source_rgba(*col); ctx.fill_preserve(); ctx.clip()
    x0, y0, x1, y1 = ctx.clip_extents()
    w, h = int(x1 - x0) + 2, int(y1 - y0) + 2
    if tex > 0 and w > 2 and h > 2:
        surf, _ = noise_surface(min(w, 1400), min(h, 1400), seed % 7, 40)
        ctx.save(); ctx.translate(x0, y0)
        ctx.scale(w / surf.get_width(), h / surf.get_height())
        ctx.set_source_surface(surf, 0, 0); ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); ctx.paint_with_alpha(tex * 3.2)
        ctx.restore()
    if shade:                                           # pale-violet underside shadow, soft edge
        sx, sy, sr, sa = shade
        g = cairo.RadialGradient(sx, sy, 0, sx, sy, sr)
        g.add_color_stop_rgba(0, .55, .45, .70, sa); g.add_color_stop_rgba(1, .55, .45, .70, 0)
        ctx.set_source(g); ctx.paint()
    if light:                                           # warm diffuse light from one side
        lx, ly, lr, la = light
        g = cairo.RadialGradient(lx, ly, 0, lx, ly, lr)
        g.add_color_stop_rgba(0, 1, .93, .78, la); g.add_color_stop_rgba(1, 1, .93, .78, 0)
        ctx.set_source(g); ctx.paint()
    ctx.restore()

# ---------------------------------------------------------------- ink
def ink(ctx, pts, w=6.0, seed=0, closed=False, smooth=True, col=INK, a=1.0, taper=.35, press=.35, repass=.0):
    """Pressure-varying ink stroke built as a filled ribbon; optional faint repass on part of it."""
    rnd = random.Random(seed)
    P = catmull(pts + ([pts[0]] if closed else []), closed=False, n=10) if smooth and len(pts) > 2 else list(pts)
    if len(P) < 2: return
    L = [0.0]
    for i in range(1, len(P)): L.append(L[-1] + math.dist(P[i], P[i - 1]))
    tot = L[-1] or 1
    ph = rnd.uniform(0, 6.28); f = rnd.uniform(1.5, 3.0)
    left, right = [], []
    for i, p in enumerate(P):
        s = L[i] / tot
        q0 = P[max(0, i - 1)]; q1 = P[min(len(P) - 1, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]; d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        pr = 1 + press * math.sin(s * f * math.pi + ph)
        tp = 1.0 if closed else min(1, (s / taper) if s < taper else ((1 - s) / taper if s > 1 - taper else 1)) ** .6
        ww = w * .5 * pr * max(.25, tp)
        left.append((p[0] + nx * ww, p[1] + ny * ww)); right.append((p[0] - nx * ww, p[1] - ny * ww))
    ctx.save(); ctx.new_path(); ctx.move_to(*left[0])
    for p in left[1:]: ctx.line_to(*p)
    for p in reversed(right): ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.fill()
    if repass > 0:                                       # a faint second pass over part of the line
        i0 = rnd.randint(0, max(0, len(P) // 2)); i1 = min(len(P), i0 + len(P) // 3)
        seg = [(x + rnd.uniform(-1, 1) * w * .25, y + rnd.uniform(-1, 1) * w * .25) for x, y in P[i0:i1]]
        if len(seg) > 1:
            ctx.new_path(); ctx.move_to(*seg[0])
            for p in seg[1:]: ctx.line_to(*p)
            ctx.set_line_width(w * .35); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(col[0], col[1], col[2], a * repass); ctx.stroke()
    ctx.restore()

def outline(ctx, pts, w=6.0, seed=0, a=1.0):
    """Closed contour drawn as two or three broken pressure strokes (not one perfect loop)."""
    rnd = random.Random(seed)
    n = len(pts); cuts = sorted(rnd.sample(range(n), 3))
    segs = [(cuts[0], cuts[1]), (cuts[1], cuts[2]), (cuts[2], cuts[0] + n)]
    for k, (a0, a1) in enumerate(segs):
        idx = [pts[i % n] for i in range(a0, a1 + 2)]
        ink(ctx, idx, w * rnd.uniform(.85, 1.15), seed=seed * 7 + k, taper=.12, press=.4, a=a, repass=.35 if k == 0 else 0)

def soft_shadow(ctx, cx, cy, rx, ry, a=.28):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, .17, .11, .14, a); g.add_color_stop_rgba(1, .17, .11, .14, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 6.29); ctx.fill(); ctx.restore()

def glow(ctx, cx, cy, r, col=(1, .85, .55), a=.5):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.save(); ctx.set_source(g); ctx.arc(cx, cy, r, 0, 6.29); ctx.fill(); ctx.restore()

# ---------------------------------------------------------------- meme face
EXPR = {
    # lid: upper-lid tilt/heaviness, pupil drop, brows (inner, outer heights), mouth type
    "neutral":  dict(lid=.55, pup=.45, brow=(0, 0), mouth="flat", teeth=0, open_=0),
    "sleepy":   dict(lid=.85, pup=.65, brow=(-4, 6), mouth="flat", teeth=0, open_=0),
    "smug":     dict(lid=.6, pup=.5, brow=(8, -6), mouth="smirk", teeth=3, open_=0),
    "worried":  dict(lid=.35, pup=.35, brow=(-14, 6), mouth="wobble", teeth=0, open_=0),
    "shocked":  dict(lid=.0, pup=.25, brow=(-18, -12), mouth="o", teeth=0, open_=1),
    "scared":   dict(lid=.15, pup=.2, brow=(-16, 4), mouth="grit", teeth=5, open_=.6),
    "tired":    dict(lid=.9, pup=.7, brow=(-8, 10), mouth="droop", teeth=0, open_=0),
    "relieved": dict(lid=.7, pup=.55, brow=(-10, 4), mouth="smile", teeth=4, open_=.4),
    "grin":     dict(lid=.45, pup=.45, brow=(6, -4), mouth="smile", teeth=5, open_=.55),
}

def eye(ctx, x, y, s, e, look=(0, 0), side=1, seed=0, sclera=(1, 1, 1, 1)):
    rw, rh = 15 * s, 13 * s
    ctx.save(); path(ctx, blob(x, y, rw, rh, seed=seed, wob=.05, n=10)); ctx.set_source_rgba(*sclera); ctx.fill_preserve(); ctx.restore()
    # pupil sits low, under the heavy lid
    px, py = x + look[0] * 5 * s, y + (e["pup"] * 7 - 2) * s + look[1] * 3 * s
    ctx.save(); path(ctx, blob(x, y, rw, rh, seed=seed, wob=.05, n=10)); ctx.clip()
    ctx.arc(px, py, 5.6 * s, 0, 6.29); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()
    # heavy short upper lid (a thick stroke), lowered by lid amount
    lid_y = y - rh * (1 - e["lid"] * 1.25)
    tilt = 4 * s * side if e["lid"] > .5 else -2 * s * side
    pts = [(x - rw * 1.15, lid_y + tilt), (x, lid_y - 2 * s), (x + rw * 1.15, lid_y - tilt)]
    if e["lid"] > .2:
        ctx.save(); path(ctx, blob(x, y, rw, rh, seed=seed, wob=.05, n=10)); ctx.clip()
        ctx.rectangle(x - rw * 2, y - rh * 2, rw * 4, (lid_y - (y - rh * 2)))
        ctx.set_source_rgba(*sclera[:3], 1); ctx.fill(); ctx.restore()
    ink(ctx, pts, 5.2 * s, seed=seed + 3, taper=.3, press=.3)
    ink(ctx, blob(x, y + 1 * s, rw, rh, seed=seed, wob=.05, n=10)[1:6], 2.0 * s, seed=seed + 4, taper=.4, a=.6)

def mouth(ctx, x, y, s, e, seed=0, skin_dark=False):
    m = e["mouth"]; rnd = random.Random(seed)
    if m in ("o",):
        pts = blob(x, y + 6 * s, 15 * s, 20 * s, seed=seed, wob=.12, n=10)
        path(ctx, pts); ctx.set_source_rgb(.33, .12, .12); ctx.fill(); outline(ctx, pts, 3.8 * s, seed)
        return
    if m == "grit" or (m == "smile" and e["open_"] > 0):
        w = 34 * s; h = (16 if m == "grit" else 18) * s * max(.5, e["open_"] + .3)
        top = [(x - w, y - 2 * s), (x - w * .3, y - 4 * s), (x + w * .4, y - 3 * s), (x + w, y - 6 * s)]
        bot = [(x + w, y - 6 * s), (x + w * .45, y + h * (.6 if m == "grit" else 1.1)), (x - w * .3, y + h * (.7 if m == "grit" else 1.0)), (x - w, y - 2 * s)]
        pts = catmull(top + bot, closed=True, n=6)
        path(ctx, pts); ctx.set_source_rgb(.33, .12, .12); ctx.fill_preserve(); ctx.save(); ctx.clip()
        # irregular simplified teeth along the top
        n = e["teeth"]; tx = x - w * .8
        for i in range(n):
            tw = rnd.uniform(.9, 1.3) * w * 1.6 / n * .62
            th = rnd.uniform(7, 11) * s
            ctx.rectangle(tx, y - 8 * s, tw, th + 6 * s); ctx.set_source_rgb(.99, .97, .94); ctx.fill()
            tx += w * 1.6 / n
        ctx.restore(); outline(ctx, pts, 3.8 * s, seed)
        return
    shapes = {
        "flat":   [(x - 22 * s, y), (x, y + 1 * s), (x + 18 * s, y - 2 * s)],
        "smirk":  [(x - 24 * s, y + 2 * s), (x, y + 4 * s), (x + 24 * s, y - 8 * s)],
        "wobble": [(x - 22 * s, y + 2 * s), (x - 8 * s, y - 3 * s), (x + 6 * s, y + 3 * s), (x + 20 * s, y - 1 * s)],
        "droop":  [(x - 22 * s, y + 6 * s), (x, y), (x + 20 * s, y + 7 * s)],
        "smile":  [(x - 24 * s, y - 4 * s), (x - 4 * s, y + 8 * s), (x + 22 * s, y - 6 * s)],
    }
    ink(ctx, shapes.get(m, shapes["flat"]), 4.6 * s, seed=seed, taper=.35, press=.35)

def head(ctx, x, y, s=1.0, view="front", expr="neutral", skin="#FBF6F2", hair=None, hair_col="#3A2A24",
         seed=3, look=(0, 0), blush=True, tilt=0.0, sclera=(1, 1, 1, 1), extra=None):
    """Asymmetric flattened meme head. view: front | three_quarter | side (facing right)."""
    e = EXPR[expr]
    rx, ry = 128 * s, 112 * s
    pts = blob(x, y, rx, ry, seed=seed, wob=.05, tilt=tilt, flat=.08, n=16)
    if view == "side":                                   # nose bump on the right
        pts = [(px + (10 * s if (px > x + rx * .7 and abs(py - y - 10 * s) < 30 * s) else 0), py) for px, py in pts]
    sk = hexc(skin)
    paint(ctx, pts, sk, seed=seed, tex=.06, shade=(x + 6 * s, y + ry * 1.15, rx * .95, .62), light=(x - rx * .6, y - ry * .6, rx * 1.2, .22))
    # hair mass (irregular, not a perfect cap)
    if hair:
        hp = hair(x, y, rx, ry, s, view, seed)
        ctx.save(); path(ctx, pts); ctx.clip()
        paint(ctx, hp, hexc(hair_col), seed=seed + 11, tex=.12, light=(x - rx * .5, y - ry, rx, .12))
        ctx.restore()
        ctx.save(); path(ctx, pts); ctx.clip()
        ink(ctx, hp[2:-2] if len(hp) > 6 else hp, 4.2 * s, seed=seed + 12, taper=.2, a=.85)
        ctx.restore()
    outline(ctx, pts, 7.0 * s, seed=seed)
    # face placement per view
    off = {"front": 0, "three_quarter": 26, "side": 58}[view] * s
    ex = x + off
    if blush:
        for bx in ((ex - 62 * s, ex + 58 * s) if view != "side" else (ex + 22 * s,)):
            glow(ctx, bx, y + 26 * s, 22 * s, (.93, .45, .45), .35)
    if view == "side":
        eye(ctx, ex + 26 * s, y - 8 * s, s * .95, e, look=(1 + look[0], look[1]), side=1, seed=seed + 20, sclera=sclera)
        brow(ctx, ex + 26 * s, y - 34 * s, s, e, 1, seed + 30)
        mouth(ctx, ex + 30 * s, y + 46 * s, s * .8, e, seed + 40)
    else:
        sp = 44 * s if view == "front" else 38 * s
        eye(ctx, ex - sp, y - 6 * s, s, e, look=look, side=-1, seed=seed + 20, sclera=sclera)
        eye(ctx, ex + sp + 2 * s, y - 10 * s, s * (1 if view == "front" else .9), e, look=look, side=1, seed=seed + 21, sclera=sclera)
        brow(ctx, ex - sp, y - 36 * s, s, e, -1, seed + 30)
        brow(ctx, ex + sp + 2 * s, y - 40 * s, s, e, 1, seed + 31)
        mouth(ctx, ex + 8 * s, y + 50 * s, s, e, seed + 40)
    if extra: extra(ctx, x, y, s, view)
    return pts

def brow(ctx, x, y, s, e, side, seed):
    inner, outer = e["brow"]
    if side < 0: pts = [(x - 20 * s, y - outer * s * .5), (x + 16 * s, y - inner * s * .5)]
    else: pts = [(x - 16 * s, y - inner * s * .5), (x + 20 * s, y - outer * s * .5)]
    mid = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2 - 4 * s)
    ink(ctx, [pts[0], mid, pts[1]], 5.5 * s, seed=seed, taper=.45, press=.3)

# ---------------------------------------------------------------- body + limbs
def limb(ctx, a, b, c, w=6.0, seed=0, hand=True, foot=False, hand_col=INK, s=1.0):
    """Single-stroke stick limb (shoulder -> elbow -> wrist), heavy Sample-1 weight, small dark hand."""
    ink(ctx, [a, b, c], w * s, seed=seed, taper=.08, press=.22)
    if hand:
        ctx.save(); path(ctx, blob(c[0], c[1], 11 * s, 10.5 * s, seed=seed, wob=.06, n=10)); ctx.set_source_rgb(*hand_col[:3]); ctx.fill(); ctx.restore()
    if foot:
        ctx.save(); path(ctx, blob(c[0] + 6 * s, c[1] + 2 * s, 15 * s, 7 * s, seed=seed, wob=.1, n=8)); ctx.set_source_rgb(*INK); ctx.fill(); ctx.restore()

def torso(ctx, x, y, s, col, seed=0, w=130, h=170, view="front", lean=0.0, shade=True):
    """Simple slightly crooked clothed torso; returns (shoulder_l, shoulder_r, hip_l, hip_r)."""
    rnd = random.Random(seed)
    tw = w * s * (1 if view == "front" else .78 if view == "three_quarter" else .6)
    top = y; bot = y + h * s
    pts = [(x - tw * .48 + lean * 10, top + 4 * s), (x - tw * .05, top - 3 * s), (x + tw * .5 + lean * 10, top + 2 * s),
           (x + tw * .56 + rnd.uniform(-3, 3) * s, bot - 6 * s), (x, bot + 4 * s), (x - tw * .55 + rnd.uniform(-3, 3) * s, bot - 2 * s)]
    pts = catmull(pts, closed=True, n=5)
    paint(ctx, pts, hexc(col) if isinstance(col, str) else col, seed=seed, tex=.12,
          shade=(x + tw * .3, bot, tw * .9, .32) if shade else None, light=(x - tw * .5, top, tw, .2))
    outline(ctx, pts, 6 * s, seed=seed)
    return (x - tw * .42, top + 14 * s), (x + tw * .42, top + 12 * s), (x - tw * .2, bot - 4 * s), (x + tw * .2, bot - 4 * s)

def character(ctx, spec, x, y, s=1.0, view="front", expr="neutral", pose=None, look=(0, 0), seed=None, tilt=0.0, ground=True):
    """Draw a whole B6 character standing with feet at (x, y). spec: dict from CAST."""
    seed = spec.get("seed", 5) if seed is None else seed
    pose = pose or {}
    if ground: soft_shadow(ctx, x, y + 4 * s, 70 * s, 12 * s, .3 if ground is True else ground)
    leg = 150 * s; th = spec.get("torso_h", 165) * s
    hip_y = y - leg; top = hip_y - th
    # legs first (behind torso)
    if spec.get("legs", True):
        for i, dx in enumerate((-22, 22)):
            kx = pose.get("knee", (0, 0))[0] * (1 if i else -1)
            (kdx, kdy), (fdx, fdy) = pose["legs"][i] if "legs" in pose else ((0, 0), (0, 0))
            limb(ctx, (x + dx * s * .9, hip_y - 6 * s), (x + dx * s + (kx + kdx) * s, hip_y + leg * .5 + kdy * s),
                 (x + dx * s * 1.05 + fdx * s, y - 4 * s + fdy * s), seed=seed + 50 + i, hand=False, foot=True, s=s)
    if spec.get("shorts"):
        sp = catmull([(x - 58 * s, hip_y - 20 * s), (x + 58 * s, hip_y - 22 * s), (x + 62 * s, hip_y + 46 * s), (x + 6 * s, hip_y + 48 * s), (x, hip_y + 20 * s), (x - 6 * s, hip_y + 48 * s), (x - 62 * s, hip_y + 46 * s)], closed=True, n=4)
        paint(ctx, sp, hexc(spec["shorts"]), seed=seed + 5, tex=.12); outline(ctx, sp, 5 * s, seed + 5)
    sl, sr, hl, hr = torso(ctx, x, top, s, spec["top"], seed=seed + 7, w=spec.get("torso_w", 130), h=spec.get("torso_h", 165), view=view)
    if spec.get("deco"): spec["deco"](ctx, x, top, s, view, seed)
    # arms: pose gives elbow/wrist offsets relative to the shoulders
    la = pose.get("l", ((-30, 70), (-40, 140))); ra = pose.get("r", ((30, 70), (40, 140)))
    wrists = []
    for (sh, arm, k) in ((sl, la, 0), (sr, ra, 1)):
        el = (sh[0] + arm[0][0] * s, sh[1] + arm[0][1] * s); wr = (sh[0] + arm[1][0] * s, sh[1] + arm[1][1] * s)
        limb(ctx, sh, el, wr, seed=seed + 60 + k, s=s); wrists.append(wr)
    if spec.get("held"): spec["held"](ctx, x, top, s, pose)
    hy = top - 92 * s
    head(ctx, x + spec.get("head_dx", 0) * s, hy, s, view=view, expr=expr, skin=spec["skin"], hair=spec.get("hair"),
         hair_col=spec.get("hair_col", "#2A1E1A"), seed=seed, look=look, tilt=tilt, sclera=spec.get("sclera", (1, 1, 1, 1)),
         extra=spec.get("head_extra"))
    return dict(head=(x, hy), top=top, hip=hip_y, wrist_l=wrists[0], wrist_r=wrists[1], s=s)

# ---------------------------------------------------------------- hair styles
def hair_short_crop(x, y, rx, ry, s, view, seed):
    """Close-cropped dark hair on top, a slightly uneven hairline."""
    rnd = random.Random(seed)
    sh = {"front": 0, "three_quarter": -12, "side": -40}[view] * s
    pts = [(x - rx * 1.1, y - ry * .1), (x - rx * .9 + sh, y - ry * .55 + rnd.uniform(-4, 4) * s), (x - rx * .3 + sh, y - ry * .62),
           (x + rx * .3 + sh, y - ry * .6 + rnd.uniform(-4, 4) * s), (x + rx * .85 + sh, y - ry * .5), (x + rx * 1.1, y - ry * .05),
           (x + rx * 1.1, y - ry * 1.3), (x - rx * 1.1, y - ry * 1.3)]
    return catmull(pts, closed=True, n=6)

def hair_side_part(x, y, rx, ry, s, view, seed):
    rnd = random.Random(seed)
    sh = {"front": 0, "three_quarter": -14, "side": -46}[view] * s
    pts = [(x - rx * 1.1, y + ry * .1), (x - rx * .95 + sh, y - ry * .35), (x - rx * .45 + sh, y - ry * .5), (x - rx * .05 + sh, y - ry * .72),
           (x + rx * .35 + sh, y - ry * .5 + rnd.uniform(-3, 3) * s), (x + rx * .9 + sh, y - ry * .38), (x + rx * 1.1, y - ry * .2),
           (x + rx * 1.1, y - ry * 1.3), (x - rx * 1.1, y - ry * 1.3)]
    return catmull(pts, closed=True, n=6)
