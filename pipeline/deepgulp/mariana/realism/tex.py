"""Texture + post layer for the realism upgrade: numpy noise fields, painterly grain, depth fog,
volumetric light and depth-of-field particles. Everything is a pure function of (t, seed)."""
import math, functools
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(open(Path(__file__).resolve().parent.parent / "skill_path.txt").read().strip()) / "scripts"))
from techcm.core import cairo, W, H, rgb, clamp, lerp, smooth, rad, lin, ell, layer, paint, hash1, noise1

# ------------------------------------------------------------------ noise fields
@functools.lru_cache(maxsize=64)
def fbm2(w, h, seed=0, octaves=5, base=4, persist=.55):
    """Tileable-ish fractal value noise, float32 in 0..1, shape (h, w)."""
    r = np.random.default_rng(abs(int(seed))); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n + 1, int(n * h / w) + 2)).astype(np.float32).T  # (gh, gw)
        gh, gw = g.shape
        ys = np.linspace(0, gh - 1.001, h); xs = np.linspace(0, n - .001, w)
        y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= persist
    return out / tot


def to_surface(rgba):
    """float RGBA (h, w, 4) 0..1, straight alpha -> cairo ARGB32 surface (premultiplied)."""
    h, w = rgba.shape[:2]; a = rgba[..., 3:4]
    pm = np.concatenate([rgba[..., 2:3] * a, rgba[..., 1:2] * a, rgba[..., 0:1] * a, a], 2)  # BGRA
    buf = np.ascontiguousarray((clamp_arr(pm) * 255 + .5).astype(np.uint8))
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride())[:, :w * 4] = buf.reshape(h, w * 4)
    s.mark_dirty(); return s


def clamp_arr(a): return np.clip(a, 0, 1)


def surf_array(s):
    """cairo surface -> numpy view (h, w, 4) BGRA uint8."""
    s.flush(); h, w = s.get_height(), s.get_width()
    return np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]


# ------------------------------------------------------------------ water body
def abyss_bg(ctx, t, depth=1.0, drift=(0, 0), seed=1, tint=("#0a3b55", "#020b14", "#000204")):
    """Deep water with slow turbulent density variation. depth 0 = sunlit twilight, 1 = pitch abyss."""
    w, h = 384, 216
    n1 = fbm2(w * 2, h * 2, seed, 5)
    ox = int((t * 6 + drift[0]) % w); oy = int((t * 2 + drift[1]) % h)
    n = n1[oy:oy + h, ox:ox + w]
    n2 = fbm2(w * 2, h * 2, seed + 7, 4)[(oy * 2) % h:(oy * 2) % h + h, (ox * 3) % w:(ox * 3) % w + w]
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    top, mid, bot = [np.array(rgb(c), np.float32) for c in tint]
    k = np.clip(yy * (0.6 + .4 * depth) + depth * .45, 0, 1)
    col = np.where(k[..., None] < .5, top + (mid - top) * (k[..., None] * 2), mid + (bot - mid) * ((k[..., None] - .5) * 2))
    dens = (.75 + .5 * (n[..., None] - .5) + .25 * (n2[..., None] - .5))
    col = col * dens
    rgba = np.concatenate([col, np.ones((h, w, 1), np.float32)], 2)
    s = to_surface(rgba)
    ctx.save(); ctx.scale(W / w, H / h); ctx.set_source_surface(s, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint(); ctx.restore()


def snow(ctx, t, n=160, seed=4, layer_z=1.0, a=.55, light=None, fall=18, cam=(0, 0), c="#d8eef2"):
    """Marine snow. layer_z: 0.3 far (tiny, sharp, dim) .. 1 mid .. 2 near (big soft bokeh).
    light=(x, y, dirx, diry, half_angle_deg, reach) brightens flakes inside a lamp cone."""
    R = rgb(c); ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    for i in range(n):
        h1, h2, h3, h4 = hash1(i, seed), hash1(i, seed + 1), hash1(i, seed + 2), hash1(i, seed + 3)
        x = (h1 * (W + 200) - cam[0] * layer_z + 30 * math.sin(t * .3 + i) ) % (W + 200) - 100
        y = (h2 * (H + 200) + t * fall * layer_z * (.6 + h3) - cam[1] * layer_z) % (H + 200) - 100
        r = (0.8 + 2.2 * h4) * layer_z ** 1.4
        al = a * (.35 + .65 * h3) * (1.0 / max(.6, layer_z) if layer_z > 1 else layer_z)
        if light:
            lx, ly, dx, dy, ang, reach = light
            vx, vy = x - lx, y - ly; d = math.hypot(vx, vy) + 1e-3
            cosang = (vx * dx + vy * dy) / d
            inside = clamp((cosang - math.cos(math.radians(ang))) / .08) * clamp(1 - d / reach)
            al = al * (.18 + 2.6 * inside)
        if layer_z > 1.3:   # bokeh disc
            ctx.set_source(rad(x, y, 0, r * 2.2, [(0, R, al * .55), (.7, R, al * .35), (1, R, 0)]))
            ell(ctx, x, y, r * 2.2, r * 2.2); ctx.fill()
        else:
            ctx.set_source_rgba(*R, clamp(al)); ell(ctx, x, y, r, r); ctx.fill()
    ctx.restore()


def beam(ctx, x, y, ang_deg, spread_deg, reach, c="#cfeeff", a=.35, t=0.0, seed=0):
    """Volumetric lamp cone, additive, with turbulent density streaks."""
    R = rgb(c); ang = math.radians(ang_deg); sp = math.radians(spread_deg)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    for k in range(7):
        f = 1 - k / 7; s2 = sp * (0.35 + .65 * f)
        flick = .85 + .15 * noise1(t * 1.3 + k, seed)
        ctx.move_to(x, y)
        ctx.line_to(x + reach * math.cos(ang - s2), y + reach * math.sin(ang - s2))
        ctx.line_to(x + reach * math.cos(ang + s2), y + reach * math.sin(ang + s2)); ctx.close_path()
        ctx.set_source(rad(x, y, 0, reach, [(0, R, a * .22 * flick), (.25, R, a * .10 * flick), (1, R, 0)])); ctx.fill()
    # streaks
    for i in range(9):
        o = (hash1(i, seed) - .5) * sp * 1.6; L = reach * (.5 + .5 * hash1(i, seed + 3))
        ww = (2 + 8 * hash1(i, seed + 5)) * (1 + .3 * math.sin(t * .7 + i))
        ctx.set_line_width(ww); ctx.move_to(x, y); ctx.line_to(x + L * math.cos(ang + o), y + L * math.sin(ang + o))
        ctx.set_source(lin(x, y, x + L * math.cos(ang + o), y + L * math.sin(ang + o), [(0, R, a * .10), (1, R, 0)])); ctx.stroke()
    ctx.restore()


def lens_post(surface, fi, ca=1.5, grain=.06, vignette=.55, lift=(0.0, 0.01, 0.015)):
    """Cinematic finish on the final frame: chromatic aberration at edges, film grain, vignette, shadow tint."""
    a = surf_array(surface).astype(np.float32)
    h, w = a.shape[:2]
    if ca:
        sh = int(round(ca))
        a[:, sh:, 2] = a[:, :-sh, 2]; a[:, :-sh, 0] = a[:, sh:, 0]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx / w - .5) ** 2 * 1.2 + (yy / h - .5) ** 2 * 1.6)
    v = 1 - vignette * np.clip(d * 2.0, 0, 1) ** 1.3
    a[..., :3] *= v[..., None]
    if grain:
        g = np.random.default_rng(fi // 2).standard_normal((h // 2 + 1, w // 2 + 1)).astype(np.float32)
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)[:h, :w]
        a[..., :3] += g[..., None] * 255 * grain * .35
    for ch, l in zip((2, 1, 0), lift): a[..., ch] += l * 255 * (1 - a[..., ch] / 255)
    surf_array(surface)[:] = np.clip(a, 0, 255).astype(np.uint8)
    surface.mark_dirty()
