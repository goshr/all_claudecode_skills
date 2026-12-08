"""Detailed, shaded 2D props for the Mariana Trench film. Painterly realism: layered gradients,
grime textures clipped to the silhouette, specular rims, panel seams, rivets, contact shadows."""
import math
import numpy as np
from .tex import fbm2, to_surface
from .tex import W, H, cairo, rgb, rad, lin, ell, clamp, smooth, hash1, noise1, lerp


def _grime(ctx, x0, y0, w, h, seed, a=.35, c="#3b2a1a", streak=True):
    """Paint grime/rust texture into the current clip."""
    tw, th = 256, 128
    n = fbm2(tw, th, seed, 6, base=6)
    if streak:   # vertical run-off streaks
        cols = fbm2(tw, 8, seed + 3, 3, base=24)[0]
        n = n * .6 + .4 * np.clip((cols[None, :] - .45) * 3, 0, 1) * np.linspace(.2, 1, th)[:, None]
    m = np.clip((n - .45) * 2.4, 0, 1) * a
    col = np.array(rgb(c), np.float32)
    rgba = np.concatenate([np.broadcast_to(col, (th, tw, 3)), m[..., None]], 2).astype(np.float32)
    s = to_surface(rgba)
    ctx.save(); ctx.translate(x0, y0); ctx.scale(w / tw, h / th); ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint(); ctx.restore()


def _float_path(ctx, x, y, L, R):
    """Cigar float centred at (x, y), length L, radius R."""
    ctx.new_path()
    ctx.move_to(x - L / 2 + R * .2, y - R)
    ctx.curve_to(x - L / 6, y - R * 1.04, x + L / 6, y - R * 1.04, x + L / 2 - R * 1.4, y - R * .96)
    ctx.curve_to(x + L / 2 - R * .2, y - R * .85, x + L / 2 + R * .15, y - R * .2, x + L / 2 + R * .1, y + R * .05)
    ctx.curve_to(x + L / 2, y + R * .5, x + L / 2 - R * .6, y + R * .98, x + L / 2 - R * 1.6, y + R)
    ctx.curve_to(x + L / 6, y + R * 1.03, x - L / 6, y + R * 1.03, x - L / 2 + R * 1.0, y + R * .98)
    ctx.curve_to(x - L / 2 - R * .2, y + R * .7, x - L / 2 - R * .25, y - R * .7, x - L / 2 + R * .2, y - R)
    ctx.close_path()


def trieste(ctx, x, y, s=1.0, t=0.0, lamps=1.0, crack=0.0, interior=1.0, sway=1.0, light_dir=(-.3, -1)):
    """The bathyscaphe Trieste in side view, centred on the float. s=1 -> float 1100 px long.
    Returns dict of useful points: window, lamp positions, sphere centre."""
    ctx.save()
    rot = math.radians(1.2 * sway * math.sin(t * .45) + .6 * sway * noise1(t * .3, 9))
    ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    L, R = 1100, 118
    # --- tower / hatch trunk (behind float top)
    tx = -60
    ctx.new_path(); ctx.move_to(tx - 70, -R + 10); ctx.line_to(tx - 58, -R - 105); ctx.line_to(tx + 64, -R - 105); ctx.line_to(tx + 80, -R + 10); ctx.close_path()
    ctx.set_source(lin(tx - 70, 0, tx + 80, 0, [(0, "#2d3640", 1), (.35, "#8d9aa3", 1), (.6, "#5c6973", 1), (1, "#1c242b", 1)])); ctx.fill_preserve()
    ctx.save(); ctx.clip(); _grime(ctx, tx - 80, -R - 110, 170, 130, 21, .45); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, .6); ctx.set_line_width(2); ctx.stroke()
    ctx.rectangle(tx - 66, -R - 112, 136, 10); ctx.set_source(lin(0, -R - 112, 0, -R - 102, [(0, "#a9b3ba", 1), (1, "#39434b", 1)])); ctx.fill()
    # rail posts
    for i in range(7):
        px = -L / 2 + 140 + i * 130
        ctx.rectangle(px, -R - 34, 3, 30); ctx.set_source_rgba(.12, .14, .16, 1); ctx.fill()
    ctx.move_to(-L / 2 + 140, -R - 32); ctx.line_to(-L / 2 + 140 + 6 * 130, -R - 32); ctx.set_source_rgba(.25, .28, .3, 1); ctx.set_line_width(3); ctx.stroke()
    # --- float body
    _float_path(ctx, 0, 0, L, R)
    ctx.set_source(lin(0, -R, 0, R, [(0, "#c9d1d4", 1), (.18, "#e8edee", 1), (.32, "#aab4b8", 1), (.7, "#4f5b62", 1), (1, "#1a2228", 1)]))
    ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _grime(ctx, -L / 2, -R, L, 2 * R, 5, .55, "#4a3420")
    _grime(ctx, -L / 2, -R, L, 2 * R, 11, .30, "#0d1418", streak=False)
    # panel seams
    ctx.set_line_width(1.6)
    for i in range(1, 9):
        px = -L / 2 + i * L / 9
        ctx.move_to(px, -R * 1.1); ctx.curve_to(px + 6, -R * .3, px + 6, R * .3, px, R * 1.1)
        ctx.set_source_rgba(0, 0, 0, .35); ctx.stroke()
        ctx.move_to(px + 2, -R * 1.1); ctx.curve_to(px + 8, -R * .3, px + 8, R * .3, px + 2, R * 1.1)
        ctx.set_source_rgba(1, 1, 1, .10); ctx.stroke()
        for k in range(9):
            ry = -R * .85 + k * R * .21
            ell(ctx, px + 7 + 1.5 * math.cos(ry / R), ry, 2.2, 2.2); ctx.set_source_rgba(.05, .06, .07, .5); ctx.fill()
    # rim light from above + specular streak
    ctx.set_source(lin(0, -R, 0, -R * .55, [(0, "#ffffff", .0), (.2, "#ffffff", .30), (1, "#ffffff", 0)])); ctx.paint()
    ctx.restore()
    _float_path(ctx, 0, 0, L, R); ctx.set_source_rgba(0, 0, 0, .75); ctx.set_line_width(2.4); ctx.stroke()
    # name plate
    from techcm.core import text as _text
    _text(ctx, "TRIESTE", -170, 22, 62, "#141a1e", "cond", bold=True, a=.55, track=14)
    # --- ballast hoppers + struts
    for hx in (-210, 150):
        ctx.new_path(); ctx.move_to(hx - 48, R * .8); ctx.line_to(hx + 48, R * .8); ctx.line_to(hx + 30, R + 140); ctx.line_to(hx - 30, R + 140); ctx.close_path()
        ctx.set_source(lin(hx - 48, 0, hx + 48, 0, [(0, "#1c2328", 1), (.4, "#6f7a80", 1), (1, "#141a1e", 1)])); ctx.fill_preserve()
        ctx.save(); ctx.clip(); _grime(ctx, hx - 50, R * .8, 100, 150, 31 + hx, .5); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, .7); ctx.set_line_width(2); ctx.stroke()
    # --- sphere (gondola)
    cx, cy, r = -30, R + 120, 92
    for sx in (-1, 1):
        ctx.move_to(cx + sx * 40, R * .9); ctx.line_to(cx + sx * 62, cy - r * .75); ctx.set_line_width(14); ctx.set_source_rgba(.13, .16, .18, 1); ctx.stroke()
    ell(ctx, cx + 6, cy + 8, r, r); ctx.set_source_rgba(0, 0, 0, .5); ctx.fill()
    ell(ctx, cx, cy, r, r)
    ctx.set_source(rad(cx - r * .35, cy - r * .45, r * .05, r * 1.15, [(0, "#d5dbde", 1), (.25, "#8e999f", 1), (.65, "#3a454c", 1), (1, "#0e1316", 1)])); ctx.fill_preserve()
    ctx.save(); ctx.clip(); _grime(ctx, cx - r, cy - r, 2 * r, 2 * r, 77, .45, "#3a2a1a")
    ctx.set_line_width(1.5)
    for k in range(-3, 4):   # weld bands
        ctx.new_path(); ctx.arc(cx, cy + k * 26, r, 0, math.pi); ctx.set_source_rgba(0, 0, 0, .0); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(cx, cy); ctx.scale(1, .32); ctx.arc(0, 0, r, 0, math.pi * 2); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, .45); ctx.set_line_width(3); ctx.stroke()
    for i in range(22):
        a = i / 22 * math.pi * 2; ell(ctx, cx + r * math.cos(a), cy + r * .32 * math.sin(a), 2.5, 2.5); ctx.set_source_rgba(.85, .9, .92, .25); ctx.fill()
    ctx.restore()
    ell(ctx, cx, cy, r, r); ctx.set_source_rgba(0, 0, 0, .8); ctx.set_line_width(2.4); ctx.stroke()
    # viewport (conical window) facing the camera-right side
    wx, wy, wr = cx + r * .62, cy + r * .18, 17
    ell(ctx, wx, wy, wr + 9, wr + 9); ctx.set_source(rad(wx, wy, wr, wr + 9, [(0, "#20282d", 1), (1, "#4c585f", 1)])); ctx.fill()
    ell(ctx, wx, wy, wr, wr)
    ctx.set_source(rad(wx - 4, wy - 4, 0, wr, [(0, "#ffe6a8", .95 * interior), (.5, "#e9a040", .75 * interior), (1, "#5a3510", .9)])); ctx.fill()
    if crack > 0:
        ctx.save(); ell(ctx, wx, wy, wr, wr); ctx.clip()
        pts = [(wx - wr, wy - 4), (wx - 6, wy + 2), (wx + 2, wy - 6), (wx + 9, wy + 3), (wx + wr, wy - 2)]
        n = 1 + int(crack * (len(pts) - 1)); ctx.move_to(*pts[0])
        for p in pts[1:n + 1]: ctx.line_to(*p)
        ctx.set_source_rgba(1, 1, 1, .95); ctx.set_line_width(1.4); ctx.stroke()
        ctx.move_to(wx - 6, wy + 2); ctx.line_to(wx - 9, wy + 12); ctx.move_to(wx + 2, wy - 6); ctx.line_to(wx + 5, wy - 15)
        ctx.set_source_rgba(1, 1, 1, .7 * clamp(crack * 2 - 1)); ctx.set_line_width(1); ctx.stroke(); ctx.restore()
    ctx.set_source_rgba(1, 1, 1, .5); ctx.set_line_width(1.5); ctx.new_path(); ctx.arc(wx, wy, wr - 3, 3.6, 4.6); ctx.stroke()
    # lamps (under float, front + rear)
    lamp_pts = []
    for lx in (L / 2 - 210, -L / 2 + 170):
        ly = R * .92
        ctx.rectangle(lx - 14, ly - 4, 28, 20); ctx.set_source_rgba(.1, .12, .13, 1); ctx.fill()
        ell(ctx, lx, ly + 18, 11, 7); ctx.set_source_rgba(1, .95, .8, lamps); ctx.fill()
        lamp_pts.append((lx, ly + 20))
    # guide rope dangling below
    ctx.new_path(); ctx.move_to(L / 2 - 120, R * .9)
    for i in range(1, 30):
        yy = R + i * 18; xx = L / 2 - 120 + 14 * math.sin(i * .35 - t * 1.1) * (i / 30)
        ctx.line_to(xx, yy)
    ctx.set_source_rgba(.15, .13, .1, .9); ctx.set_line_width(3.5); ctx.stroke()
    m = ctx.get_matrix()
    import os; _S = {"4k": 2, "8k": 4}.get(os.environ.get("RES", ""), 1)
    dv = lambda x, y: tuple(v / _S for v in ctx.user_to_device(x, y))
    out = dict(window=dv(wx, wy), sphere=dv(cx, cy), lamps=[dv(*p) for p in lamp_pts], rot=math.degrees(rot), s=s)
    ctx.restore()
    return out
