"""World helpers for the sperm whale film (on top of kit2 + lib)."""
from lib import *
from realism.whale import sperm_whale, blow, fluke_up, beak, ambergris, cargo_ship, wpt, whale_top

st.CHARS["hero"] = dict(head="#F3E3C8", top="#E8735A", legs="#2B2D42", hair="short", haircol="#3A2A1A", eye="#1A1622")
st.CHARS["mate"] = dict(head="#E2BE98", top="#3A4A5A", legs="#2B2D42", hair="cap", haircol="#5A3A22", eye="#1A1622")
st.CHARS["capt"] = dict(head="#EFD2B4", top="#1F2E4F", legs="#141A2A", hair="cap", haircol="#141A2A", eye="#1A1622")

def split(ctx, T, sea_y=420, deep=1.0, time="day"):
    """Above + below the surface in one frame."""
    sky = {"day": ("#7EC4E0", "#E8F6FA"), "dusk": ("#3B2F63", "#F0A35E")}[time]
    ctx.set_source(lin(0, 0, 0, sea_y, [(0, sky[0], 1), (1, sky[1], 1)])); ctx.rectangle(0, 0, W, sea_y); ctx.fill()
    ctx.set_source(lin(0, sea_y, 0, H, [(0, "#2E86B3", 1), (.45, mix("#2E86B3", "#06223A", deep), 1), (1, mix("#0E4A6E", "#010A12", deep), 1)])); ctx.rectangle(0, sea_y, W, H - sea_y); ctx.fill()
    for i in range(5): X.beam(ctx, 250 + i * 360, sea_y, 90 + (i - 2) * 4, 5, 900, c="#E8FBFF", a=.25, t=T, seed=i)
    X.snow(ctx, T, 60, seed=7, layer_z=.6, a=.3, fall=-10)

def waterline(ctx, T, sea_y, alpha=.5):
    """Draw OVER the scene: translucent water below sea_y and a wavy surface line."""
    ctx.move_to(0, sea_y)
    for x in range(0, W + 30, 30): ctx.line_to(x, sea_y + 5 * math.sin(x * .012 + T * 2))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source(lin(0, sea_y, 0, H, [(0, "#2E86B3", alpha), (1, "#06223A", alpha + .2)])); ctx.fill()
    ctx.move_to(0, sea_y)
    for x in range(0, W + 30, 30): ctx.line_to(x, sea_y + 5 * math.sin(x * .012 + T * 2))
    stroke(ctx, "#E8F6FA", 3, .7)

def hero_boat(ctx, x, sea_y, T, s=1.0, mood="neutral", look=(1, 0), hands=None, talk=False):
    """Small boat with the viewer sitting in it."""
    bob = 6 * s * math.sin(T * 1.4)
    st.person(ctx, x - 60 * s, sea_y - 26 * s + bob, .48 * s, T, "hero", 1, mood, hands, look=look, sit=True, talk=talk, shadow=False)
    boat(ctx, x, sea_y, T, s)

def surface_whale(ctx, T, x, sea_y, s, flip=False, blow_t=None, wet=.6, amp=.2):
    """Sperm whale lying at the surface: back and head out, body under the waterline."""
    sperm_whale(ctx, x, sea_y + 62 * s, s, T, flip=flip, amp=amp, wet=wet)
    waterline(ctx, T, sea_y, .38)
    if blow_t is not None:
        bx, by = wpt(x, sea_y + 42 * s, s, .47, 0, flip)
        blow(ctx, bx, by - 10, T, blow_t, s * 2.2)

def sonar(ctx, x, y, T, t0, ang=-90, spread=50, n=4, period=.7, rmax=700, c="#9AF7FF", a=.7):
    """Expanding click wavefronts from (x, y)."""
    if T < t0: return
    for k in range(n):
        r = ((T - t0) / period + k / n) % 1 * rmax
        ctx.new_path(); ctx.arc(x, y, r, math.radians(ang - spread), math.radians(ang + spread))
        stroke(ctx, c, 4, a * (1 - r / rmax))

def knock(ctx, x, y, T, times, c="#FFE2B0"):
    """Rings that pulse out from a point on each knock time."""
    for t0 in times:
        u = T - t0
        if 0 <= u < .9:
            for k in range(3):
                r = 20 + u * 260 + k * 30
                ell(ctx, x, y, r, r * .32); stroke(ctx, c, 4 - k, (1 - u / .9) * .8)

def whaleboat(ctx, x, sea_y, T, s=1.0, crew=4, harpoon=0.0, flip=False):
    ctx.save(); ctx.translate(x, sea_y + 4 * math.sin(T * 1.6 + x)); ctx.scale(-s if flip else s, s)
    for i in range(crew):
        px = -110 + i * 60; ph = T * 2.4 + i * .3
        ctx.move_to(px, -30); ctx.line_to(px - 60 + 30 * math.sin(ph), 20); stroke(ctx, "#6A4A2E", 4)
        st.person(ctx, px, -6, .32, T, ("sailorA", "sailorB", "mate", "sailorA")[i % 4], 1, "worried", dict(r=(40 + 15 * math.sin(ph), 10)), sit=True, shadow=False)
    if harpoon > 0:
        st.person(ctx, 140, -10, .36, T, "capt", 1, "angry", dict(r=(30, -100 * harpoon)), shadow=False)
        ctx.move_to(150, -60 - 30 * harpoon); ctx.line_to(230, -90 - 30 * harpoon); stroke(ctx, "#3A2A18", 4)
    poly(ctx, spline_pts([(-200, -28), (200, -28), (230, -40), (180, 20), (-170, 20), (-230, -40)], 4, True)); fs(ctx, "#E8DCC0", "#2A1A10", 4)
    ctx.move_to(-200, -14); ctx.line_to(200, -14); stroke(ctx, "#8A6A40", 3)
    ctx.restore()

def card(ctx, T, t0, big, small=None, col="#FFFFFF", bg=True):
    if bg: ctx.set_source(rad(960, 540, 100, 1200, [(0, "#0E3550", 1), (1, "#020A12", 1)])); ctx.paint()
    u = seg(T, t0, t0 + .6); k = max(.05, back_out(min(1, u)))
    ctx.save(); ctx.translate(960, 520); ctx.scale(k, k); text(ctx, big, 0, 40, 120, col, "display", align="center", a=smooth(u)); ctx.restore()
    if small: text(ctx, small, 960, 640, 36, "#9CC9DB", "cond", bold=True, align="center", track=.15, a=smooth(seg(T, t0 + .4, t0 + 1.0)))

# ---------------- real maps (Natural Earth coastlines bundled with the skill)
from techcm import geo
import numpy as _np
from realism.tex import fbm2, to_surface

def _terrain(ctx, x0, y0, w_, h_, seed=5):
    n = fbm2(320, 180, seed, 6, base=6)
    base = _np.array([[.42, .50, .30]], _np.float32)                     # olive green
    hi = _np.array([[.62, .55, .40]], _np.float32)                       # dry tan
    k = _np.clip((n - .35) * 1.8, 0, 1)[..., None]
    col = base * (1 - k) + hi * k
    col *= (.85 + .3 * (n[..., None] - .5))
    rgba = _np.concatenate([col, _np.ones((180, 320, 1), _np.float32)], 2)
    s = to_surface(rgba)
    ctx.save(); ctx.translate(x0, y0); ctx.scale(w_ / 320, h_ / 180); ctx.set_source_surface(s, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint(); ctx.restore()

def real_map(ctx, T, box, highlight=(), hl_col="#F5C242", labels=(), zoom=1.0):
    """Satellite-style map of a real lon/lat box: deep-blue ocean with depth texture, textured land, real coastlines."""
    P = geo.Proj(box)
    if zoom != 1.0:
        lon0, lat0, lon1, lat1 = box; cx, cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2; hw, hh = (lon1 - lon0) / 2 / zoom, (lat1 - lat0) / 2 / zoom
        P = geo.Proj((cx - hw, cy - hh, cx + hw, cy + hh))
    ctx.set_source(rad(960, 540, 100, 1300, [(0, "#1E5E86", 1), (1, "#0B2A44", 1)])); ctx.paint()
    n = fbm2(320, 180, 11, 5, base=5)
    rgba = _np.zeros((180, 320, 4), _np.float32); rgba[..., 0] = .02; rgba[..., 1] = .08; rgba[..., 2] = .16; rgba[..., 3] = _np.clip((n - .4) * 1.2, 0, .5)
    s = to_surface(rgba); ctx.save(); ctx.scale(W / 320, H / 180); ctx.set_source_surface(s, 0, 0); ctx.paint(); ctx.restore()
    ctx.save(); geo.land(ctx, P); ctx.clip(); _terrain(ctx, 0, 0, W, H); ctx.restore()
    ctx.save(); geo.land(ctx, P); stroke(ctx, "#BFE3EE", 6, .18); ctx.restore()            # shallow-water glow
    geo.land(ctx, P); stroke(ctx, "#1A2418", 2.2, .9)
    for name in highlight:
        try:
            for r in geo.region([name]): poly(ctx, P.pts(r))
            fill(ctx, hl_col, .28, keep=True); stroke(ctx, hl_col, 3, .9)
        except KeyError: pass
    for txt, lon, lat in labels:
        x, y = P.xy(lon, lat); text(ctx, txt, x, y, 30, "#FFFFFF", "cond", bold=True, align="center", track=.12, shadow=("#000000", 0, 3, .7))
    return P

def map_pin(ctx, P, lon, lat, T, u, col="#FF4A3A"):
    x, y = P.xy(lon, lat); y_ = y - 40 * (1 - back_out(min(1, u * 1.5)))
    if u <= 0: return x, y
    for k in range(3): r = ((T * 1.2 + k / 3) % 1) * 60; ell(ctx, x, y, r, r * .5); stroke(ctx, col, 3, (1 - r / 60) * smooth(u))
    ctx.move_to(x, y_); ctx.line_to(x, y_ - 46); stroke(ctx, "#FFFFFF", 4, smooth(u)); ell(ctx, x, y_ - 54, 14, 14); fs(ctx, col, "#FFFFFF", 3, smooth(u))
    return x, y
