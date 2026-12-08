"""Painterly, low-key lit human figures (profile / three-quarter busts). Realism comes from anatomy-correct
profile curves, a warm key light, a cool fill, rim light, skin texture and soft cast shadows.
Characters are defined by a spec dict so the same person looks identical in every scene."""
import math
import numpy as np
from .tex import fbm2, to_surface, cairo, rgb, rad, lin, ell, clamp, smooth, hash1, noise1, lerp, W, H

PICCARD = dict(name="piccard", skin="#c99a7c", hair="#3a2c22", hair_kind="side_part", sweater="#3d4a3a", collar="#d9d4c8",
               jaw=1.0, nose=1.08, brow=1.0, age=.45, glasses=True)
WALSH = dict(name="walsh", skin="#d3a585", hair="#2a211b", hair_kind="crew", sweater="#2c3646", collar="#8a8f86",
             jaw=1.08, nose=.96, brow=1.05, age=.2, glasses=False)


def _profile(s):
    """Profile outline facing +x, origin at the ear, units ~ px at scale 1 (head height ~ 230)."""
    n, j, b = s["nose"], s["jaw"], s["brow"]
    return [(-102, -60), (-98, -112), (-62, -148), (-5, -162), (48, -146), (78, -112),   # skull -> forehead
            (88, -72), (93 + 2 * b, -50), (88, -36),                                      # brow ridge, nasion
            (98 + 4 * n, -14), (110 * n, 6), (104 * n, 15), (95, 18),                     # nose
            (99, 27), (96, 37), (99, 45), (92, 57),                                       # lips
            (95 * j, 71), (86 * j, 88), (62, 97 * j),                                     # chin
            (32, 102), (24, 130), (22, 190), (-56, 190), (-58, 130),                      # throat, neck
            (-66, 95), (-92, 50), (-112, 0), (-114, -35)]                                                         # nape


def _smooth_path(ctx, pts):
    from techcm.core import spline_pts
    sp = spline_pts(pts + [pts[0]], 8, closed=True)
    ctx.new_path(); ctx.move_to(*sp[0])
    for p in sp[1:]: ctx.line_to(*p)
    ctx.close_path()


def _skin_tex(ctx, x0, y0, w, h, seed, a=.18):
    tw, th = 160, 160
    n = fbm2(tw, th, seed, 6, base=8)
    m = (n - .5)
    rgba = np.zeros((th, tw, 4), np.float32)
    rgba[..., 0] = .35; rgba[..., 1] = .18; rgba[..., 2] = .12
    rgba[..., 3] = np.clip(m * 2.2, 0, 1) * a
    s = to_surface(rgba)
    ctx.save(); ctx.translate(x0, y0); ctx.scale(w / tw, h / th); ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint(); ctx.restore()


def bust(ctx, spec, x, y, s=1.0, t=0.0, flip=False, lean=0.0, look=0.0, key=("#ffb45a", 1.0), fill=("#2a5a78", .5),
         blink_seed=0, breathe=1.0, talk=0.0, worry=0.0):
    """Head + shoulders in profile. key light comes from the side the figure faces (the window).
    lean: -1..1 forward lean, look: head tilt (deg), talk: 0..1 jaw motion amount, worry: brow knit 0..1."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    br = breathe * 3 * math.sin(t * 1.6 + blink_seed)
    # ---------- shoulders / torso (sweater)
    ctx.save(); ctx.translate(0, br)
    ctx.new_path(); ctx.move_to(-250, 560); ctx.curve_to(-262, 330, -230, 232, -60, 178)
    ctx.curve_to(10, 168, 90, 175, 160, 215); ctx.curve_to(240, 270, 250, 420, 250, 560); ctx.close_path()
    sw = spec["sweater"]
    ctx.set_source(lin(-240, 0, 230, 0, [(0, "#05070a", 1), (.45, sw, 1), (.85, sw, 1), (1, "#000000", 1)])); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    # knit texture: fine ribs
    for i in range(-30, 30):
        xx = i * 8; ctx.move_to(xx, 200); ctx.line_to(xx + 20, 520)
    ctx.set_source_rgba(0, 0, 0, .18); ctx.set_line_width(2.2); ctx.stroke()
    kc, ka = key
    ctx.set_source(rad(260, 120, 20, 420, [(0, kc, .55 * ka), (1, kc, 0)])); ctx.paint()
    ctx.set_source(rad(-260, 200, 20, 380, [(0, fill[0], fill[1] * .4), (1, fill[0], 0)])); ctx.paint()
    ctx.restore()
    # collar
    ctx.new_path(); ctx.move_to(-70, 190); ctx.curve_to(-30, 222, 50, 222, 70, 192); ctx.line_to(60, 178); ctx.curve_to(30, 200, -30, 200, -60, 178); ctx.close_path()
    ctx.set_source(lin(-70, 0, 95, 0, [(0, "#111", 1), (.7, spec["collar"], 1), (1, "#555", 1)])); ctx.fill()
    ctx.restore()
    # ---------- head
    ctx.save()
    ctx.translate(0, br * .6); ctx.translate(-10, 120); ctx.rotate(math.radians(look + 10 * lean)); ctx.translate(10 * lean, -120)
    P = _profile(spec)
    jaw_open = talk * (.5 + .5 * math.sin(t * 13 + blink_seed)) * 6
    P = [(px, py + (jaw_open if py > 40 and px > 0 else 0)) for px, py in P]
    _smooth_path(ctx, P)
    sk = rgb(spec["skin"])
    dk = "#%02x%02x%02x" % tuple(int(v * 255 * .42) for v in sk)
    ctx.set_source(lin(-100, 0, 115, 0, [(0, "#050302", 1), (.45, dk, 1), (.82, spec["skin"], 1), (1, dk, 1)]))
    ctx.fill_preserve(); ctx.save(); ctx.clip()
    _skin_tex(ctx, -110, -160, 230, 360, 41 + blink_seed)
    # key light wrap (warm, from front) + fill (cool, from back) + under-chin occlusion
    ctx.set_source(rad(170, -20, 10, 230, [(0, kc, .70 * ka), (.6, kc, .18 * ka), (1, kc, 0)]))
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source(rad(-160, 0, 10, 220, [(0, fill[0], fill[1] * .5), (1, fill[0], 0)])); ctx.paint()
    ctx.set_source(lin(0, 90, 0, 150, [(0, "#000", 0), (1, "#000", .55)])); ctx.paint()
    # cheek and eye socket shading
    ell(ctx, 58, -20, 30, 18); ctx.set_source(rad(58, -20, 2, 30, [(0, "#2a120a", .35), (1, "#2a120a", 0)])); ctx.fill()
    ell(ctx, 55, 30, 34, 26); ctx.set_source(rad(55, 30, 2, 34, [(0, "#b0503a", .18), (1, "#b0503a", 0)])); ctx.fill()
    # jaw line: occlusion shadow under the mandible onto the neck
    ctx.new_path(); ctx.move_to(64, 96); ctx.curve_to(30, 92, -5, 75, -18, 30); ctx.line_to(-60, 60); ctx.line_to(-50, 160); ctx.line_to(30, 150); ctx.close_path()
    ctx.set_source(lin(0, 70, 0, 150, [(0, "#000", .55), (1, "#000", .15)])); ctx.fill()
    ctx.new_path(); ctx.move_to(64, 96); ctx.curve_to(30, 92, -5, 75, -18, 30)
    ctx.set_source(lin(-18, 0, 64, 0, [(0, kc, 0), (1, kc, .25 * ka)])); ctx.set_line_width(2); ctx.stroke()
    # ear
    ell(ctx, -26, -8, 14, 24); ctx.set_source(rad(-22, -8, 2, 22, [(0, spec["skin"], 1), (.7, "#5a3424", 1), (1, "#2a160e", 1)])); ctx.fill()
    ctx.new_path(); ctx.arc(-24, -8, 8, 4.2, 7.6); ctx.set_source_rgba(.2, .1, .06, .6); ctx.set_line_width(3); ctx.stroke()
    # nasolabial line
    ctx.new_path(); ctx.move_to(88, 18); ctx.curve_to(78, 30, 76, 44, 80, 56); ctx.set_source_rgba(.25, .12, .08, .35); ctx.set_line_width(2.5); ctx.stroke()
    # age lines on forehead
    for k in range(int(1 + 3 * spec["age"])):
        ctx.new_path(); ctx.move_to(50, -110 + k * 12); ctx.curve_to(65, -112 + k * 12, 75, -108 + k * 12, 80, -104 + k * 12)
        ctx.set_source_rgba(.25, .12, .08, .22); ctx.set_line_width(1.8); ctx.stroke()
    ctx.restore()
    # ---------- eye (profile): white wedge, iris, lid, lashes, blink
    bp = (t * .23 + hash1(blink_seed, 3) * 3) % 1.0
    blink = 1 - clamp(1 - abs(bp - .5) * 40) if bp > .47 and bp < .53 else 1.0
    ex, ey = 72, -30
    ctx.save()
    ctx.new_path(); ctx.move_to(ex - 4, ey); ctx.curve_to(ex + 6, ey - 9 * blink, ex + 14, ey - 7 * blink, ex + 18, ey)
    ctx.curve_to(ex + 12, ey + 5 * blink, ex + 4, ey + 5 * blink, ex - 4, ey); ctx.close_path()
    ctx.set_source_rgba(.92, .86, .8, 1); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ell(ctx, ex + 11 + 2 * math.sin(t * .4), ey, 6, 7); ctx.set_source_rgba(.18, .12, .08, 1); ctx.fill()
    ell(ctx, ex + 13, ey - 2, 1.8, 1.8); ctx.set_source_rgba(1, .9, .7, .9); ctx.fill()   # catchlight from window
    ctx.restore()
    ctx.new_path(); ctx.move_to(ex - 5, ey - 1); ctx.curve_to(ex + 6, ey - 10 * blink - 1, ex + 14, ey - 8 * blink - 1, ex + 19, ey - 1)
    ctx.set_source_rgba(.1, .05, .03, .9); ctx.set_line_width(2.6); ctx.stroke()
    ctx.restore()
    # brow
    wy = -46 - 4 * spec["brow"] + 3 * worry
    ctx.new_path(); ctx.move_to(56, wy + 4); ctx.curve_to(70, wy - 4 - 3 * worry, 84, wy - 2 + 2 * worry, 94, wy + 4 + 4 * worry)
    ctx.set_source_rgba(*rgb(spec["hair"]), .95); ctx.set_line_width(7); ctx.stroke()
    # glasses
    if spec.get("glasses"):
        ctx.new_path(); ell(ctx, ex + 12, ey + 2, 20, 16); ctx.set_source_rgba(.05, .04, .03, .9); ctx.set_line_width(3); ctx.stroke()
        ctx.new_path(); ctx.move_to(ex - 8, ey); ctx.line_to(-20, -12); ctx.stroke()
        ctx.new_path(); ctx.arc(ex + 12, ey + 2, 17, 4.0, 4.9); ctx.set_source_rgba(1, .85, .6, .5); ctx.set_line_width(2); ctx.stroke()
    # hair
    hc = spec["hair"]
    ctx.new_path()
    if spec["hair_kind"] == "crew":
        ctx.move_to(-114, -20); ctx.curve_to(-125, -120, -50, -172, 20, -166); ctx.curve_to(66, -160, 86, -130, 84, -106)
        ctx.curve_to(60, -122, 10, -124, -30, -104); ctx.curve_to(-55, -84, -62, -50, -66, -16); ctx.curve_to(-80, 10, -100, 20, -114, -20); ctx.close_path()
    else:
        ctx.move_to(-116, -10); ctx.curve_to(-130, -130, -45, -180, 40, -166); ctx.curve_to(82, -156, 96, -128, 90, -100)
        ctx.curve_to(60, -128, 20, -132, -20, -110); ctx.curve_to(-50, -90, -60, -50, -64, -12); ctx.curve_to(-80, 14, -104, 24, -116, -10); ctx.close_path()
    ctx.set_source(lin(-100, -160, 90, -60, [(0, "#000", 1), (.6, hc, 1), (1, hc, 1)])); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for i in range(40):
        a0 = hash1(i, 5) * 180 - 100; ctx.move_to(a0, -170); ctx.curve_to(a0 + 20, -130, a0 + 10, -90, a0 - 10, -40)
    ctx.set_source_rgba(*rgb(kc), .12 * ka); ctx.set_line_width(1.4); ctx.stroke()
    ctx.restore()
    # rim light along the face edge (key from the window)
    _smooth_path(ctx, P)
    ctx.save(); ctx.clip()
    _smooth_path(ctx, [(px + 5, py) for px, py in P]); ctx.set_source_rgba(0, 0, 0, 0); ctx.restore()
    ctx.save(); _smooth_path(ctx, P); ctx.set_source(lin(40, 0, 120, 0, [(0, kc, 0), (1, kc, .55 * ka)])); ctx.set_line_width(3.5); ctx.stroke(); ctx.restore()
    ctx.restore()
    ctx.restore()
