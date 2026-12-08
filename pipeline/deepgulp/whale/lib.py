"""Reused worlds from the Mariana film: small boat, water-at-depth, depth gauge."""
from kit2 import *

def boat(ctx, x, y, T, s=1.0):
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.4)); ctx.rotate(.03 * math.sin(T * 1.1)); ctx.scale(s, s)
    ctx.move_to(-160, -30); ctx.line_to(170, -30); ctx.line_to(130, 30); ctx.line_to(-130, 30); ctx.close_path(); fs(ctx, "#E8E2D6", "#1A1622", 4)
    ctx.rectangle(-160, -30, 330, 12); fill(ctx, "#C0392B")
    rrect(ctx, -40, -90, 100, 60, 8); fs(ctx, "#F4F1E8", "#1A1622", 4)
    ctx.restore()

ZONES = [(0, 200, "SUNLIGHT ZONE", "#7FE3FF"), (200, 1000, "TWILIGHT ZONE", "#5AA8D8"), (1000, 4000, "MIDNIGHT ZONE", "#8A7AE8"),
         (4000, 6000, "ABYSSAL ZONE", "#B8AE96"), (6000, 11000, "HADAL ZONE", "#FF8A7A")]

def water_at(depth):
    """Background colours for a depth in metres (light fades, colour drains)."""
    k = clamp(math.log10(max(1, depth)) / 4.05)
    top = mix("#4FB8E0", "#010509", k ** .8); bot = mix("#1C6F9C", "#000204", k ** .7)
    return top, bot

def deep(ctx, T, depth, rays=True, snow_n=120, glints=0.0):
    top, bot = water_at(depth)
    ctx.set_source(lin(0, 0, 0, H, [(0, top, 1), (1, bot, 1)])); ctx.paint()
    if rays and depth < 900:
        a = clamp(1 - depth / 900) * .5
        for i in range(6): X.beam(ctx, 200 + i * 300, -40, 90 + (i - 3) * 3, 5, 1400, c="#E8FBFF", a=a, t=T, seed=i)
    X.snow(ctx, T, snow_n, seed=101, layer_z=.7, a=.35 + .25 * clamp(depth / 1000), fall=-20)
    if glints:
        for i in range(16):
            x = hash1(i, 61) * W; y = hash1(i, 62) * H; f = max(0, math.sin(T * (1 + hash1(i, 63) * 2) + i * 3))
            glow(ctx, x, y, 18, "#8AE8FF", glints * f ** 4); ell(ctx, x, y, 2, 2); fill(ctx, "#BFF6FF", glints * f ** 4)

def gauge(ctx, depth, zone_name=None, a=1.0):
    zn, zc = next(((z[2], z[3]) for z in ZONES if z[0] <= depth < z[1]), ("HADAL ZONE", "#FF8A7A"))
    depth_gauge(ctx, 110, 130, depth, zone_name or zn, a, zc)

def depth_strip(ctx, depth, a=1.0):
    """Right-side mini strip of all zones with a marker at the current depth (log-ish scale)."""
    x, y0, y1 = 1820, 120, 900
    f = lambda d: y0 + (y1 - y0) * (d / 11000) ** .6
    for d0, d1, n, c in ZONES:
        ctx.rectangle(x, f(d0), 24, f(d1) - f(d0)); fill(ctx, c, .55 * a)
        text(ctx, n.split()[0], x - 12, (f(d0) + f(d1)) / 2 + 8, 18, c, "cond", bold=True, align="right", a=a)
    yy = f(depth); poly(ctx, [(x + 30, yy), (x + 52, yy - 12), (x + 52, yy + 12)]); fill(ctx, "#FFFFFF", a)

