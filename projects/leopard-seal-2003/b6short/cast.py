"""Distinct B6 cast for the leopard-seal Short: different faces, heads, bodies, colours and gear."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'b6'))
from kit import *

VOFF = {"front": 0, "three_quarter": 26, "side": 58}

# ---------------------------------------------------------------- head gear
def hood(col, rim=None):
    """Drysuit hood: covers hair and ears, leaves an oval face opening."""
    def fn(ctx, x, y, s, view):
        off = VOFF[view] * s
        outer = blob(x, y - 6 * s, 150 * s, 140 * s, seed=61, wob=.03, n=18)
        face = blob(x + off * .8, y + 14 * s, 104 * s, 96 * s, seed=62, wob=.02, n=16)
        ctx.save(); path(ctx, outer); ctx.new_sub_path(); ctx.move_to(*face[0]); [ctx.line_to(*p) for p in face[1:]]; ctx.close_path()
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.set_source_rgb(*hexc(col)[:3]); ctx.fill(); ctx.restore()
        paint(ctx, outer, (0, 0, 0, 0), seed=61, tex=0, shade=(x + 60 * s, y + 120 * s, 160 * s, .35), light=(x - 90 * s, y - 100 * s, 110 * s, .22))
        outline(ctx, outer, 7 * s, 61); outline(ctx, face, 5 * s, 62)
        if rim: ink(ctx, face[2:9], 6 * s, seed=63, col=hexc(rim)[:3], taper=.1, a=.9)
    return fn

def mask(frame, snorkel=None):
    """Snorkel mask over the eyes (glass tinted, eyes stay visible) + snorkel tube on the left side."""
    def fn(ctx, x, y, s, view):
        off = VOFF[view] * s
        w = (190 if view == "front" else 170 if view == "three_quarter" else 110) * s
        cx = x + off + (8 if view != "side" else 26) * s
        g = catmull([(cx - w / 2, y - 44 * s), (cx + w / 2, y - 48 * s), (cx + w / 2 + 6 * s, y + 6 * s),
                     (cx + 14 * s, y + 18 * s), (cx - 14 * s, y + 18 * s), (cx - w / 2 - 6 * s, y + 8 * s)], closed=True, n=5)
        path(ctx, g); ctx.set_source_rgba(.70, .90, 1, .22); ctx.fill()
        ink(ctx, g, 11 * s, seed=71, col=hexc(frame)[:3], closed=True, taper=0)
        ink(ctx, [(cx - w * .32, y - 30 * s), (cx - w * .12, y - 38 * s)], 5 * s, seed=72, col=(1, 1, 1), a=.75)
        if snorkel:
            sx = x - 132 * s if view != "side" else x - 40 * s
            ink(ctx, [(sx, y + 20 * s), (sx - 6 * s, y - 120 * s), (sx + 4 * s, y - 200 * s)], 15 * s, seed=73, col=INK, taper=0)
            ink(ctx, [(sx, y + 20 * s), (sx - 6 * s, y - 120 * s), (sx + 4 * s, y - 200 * s)], 9 * s, seed=73, col=hexc(snorkel)[:3], taper=0)
    return fn

def wisp(col):
    def fn(ctx, x, y, s, view):
        off = VOFF[view] * s
        ink(ctx, [(x + off - 60 * s, y - 78 * s), (x + off - 30 * s, y - 62 * s), (x + off - 44 * s, y - 40 * s)], 9 * s, seed=81, col=hexc(col)[:3], taper=.4)
    return fn

def beard(col, full=True):
    def fn(ctx, x, y, s, view):
        off = VOFF[view] * s
        if full:
            b = catmull([(x + off - 96 * s, y + 18 * s), (x + off - 60 * s, y + 92 * s), (x + off + 10 * s, y + 118 * s),
                         (x + off + 84 * s, y + 88 * s), (x + off + 108 * s, y + 18 * s), (x + off + 60 * s, y + 70 * s),
                         (x + off + 8 * s, y + 80 * s), (x + off - 50 * s, y + 66 * s)], closed=True, n=4)
            paint(ctx, b, hexc(col), seed=82, tex=.15); outline(ctx, b, 5 * s, 82)
            path(ctx, blob(x + off + 8 * s, y + 52 * s, 22 * s, 9 * s, seed=83)); ctx.set_source_rgb(.33, .12, .12); ctx.fill()
        ink(ctx, [(x + off - 30 * s, y + 36 * s), (x + off + 8 * s, y + 28 * s), (x + off + 44 * s, y + 34 * s)], 12 * s, seed=84, col=hexc(col)[:3], taper=.4)
    return fn

def specs(ctx, x, y, s, view):
    off = VOFF[view] * s
    for dx in ((-44, 46) if view == "front" else (-36, 40)):
        ctx.save(); ctx.arc(x + off + dx * s, y - 8 * s, 27 * s, 0, 6.29); ctx.set_source_rgba(.85, .95, 1, .15); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(5 * s); ctx.stroke(); ctx.restore()
    ink(ctx, [(x + off - 17 * s, y - 10 * s), (x + off + 19 * s, y - 10 * s)], 4 * s, seed=85, taper=0)

def fur_hat(col, fur='#D9CBB3'):
    def fn(ctx, x, y, s, view):
        top = catmull([(x - 140 * s, y - 40 * s), (x - 120 * s, y - 150 * s), (x, y - 182 * s), (x + 120 * s, y - 150 * s),
                       (x + 140 * s, y - 40 * s), (x, y - 92 * s)], closed=True, n=5)
        paint(ctx, top, hexc(col), seed=86, tex=.16, shade=(x + 60 * s, y - 40 * s, 140 * s, .3)); outline(ctx, top, 6 * s, 86)
        band = catmull([(x - 146 * s, y - 70 * s), (x, y - 108 * s), (x + 146 * s, y - 70 * s), (x + 140 * s, y - 36 * s),
                        (x, y - 74 * s), (x - 140 * s, y - 36 * s)], closed=True, n=4)
        paint(ctx, band, hexc(fur), seed=87, tex=.25); outline(ctx, band, 5 * s, 87)
        for dx in (-138, 138):          # ear flaps
            f = blob(x + dx * s, y + 6 * s, 30 * s, 58 * s, seed=88 + dx, wob=.08)
            paint(ctx, f, hexc(fur), seed=88, tex=.25); outline(ctx, f, 5 * s, 88)
    return fn

def flat_cap(col):
    def fn(ctx, x, y, s, view):
        c = catmull([(x - 136 * s, y - 50 * s), (x - 90 * s, y - 128 * s), (x + 40 * s, y - 136 * s), (x + 130 * s, y - 90 * s),
                     (x + 190 * s, y - 62 * s), (x + 120 * s, y - 52 * s)], closed=True, n=5)
        paint(ctx, c, hexc(col), seed=89, tex=.18, light=(x - 60 * s, y - 120 * s, 90 * s, .2)); outline(ctx, c, 6 * s, 89)
    return fn

def parka_hood(col, fur='#E9E2D2'):
    """Expedition parka hood up, thick fur ruff around the face."""
    inner = hood(col)
    def fn(ctx, x, y, s, view):
        inner(ctx, x, y, s, view)
        off = VOFF[view] * s
        for k in range(22):
            a = k / 22 * 6.283
            px, py = x + off * .8 + math.cos(a) * 112 * s, y + 14 * s + math.sin(a) * 104 * s
            path(ctx, blob(px, py, 22 * s, 18 * s, seed=90 + k, wob=.2)); ctx.set_source_rgb(*hexc(fur)[:3]); ctx.fill()
        ink(ctx, blob(x + off * .8, y + 14 * s, 132 * s, 124 * s, seed=91, wob=.05, n=18), 4 * s, seed=91, closed=True, a=.6, taper=0)
    return fn

def goggles_up(col):
    def fn(ctx, x, y, s, view):
        ink(ctx, [(x - 120 * s, y - 96 * s), (x + 120 * s, y - 100 * s)], 10 * s, seed=92, taper=0)
        for dx in (-40, 40):
            g = blob(x + dx * s, y - 100 * s, 34 * s, 24 * s, seed=93 + dx)
            paint(ctx, g, hexc(col), seed=93, tex=0, light=(x + dx * s - 10 * s, y - 108 * s, 14 * s, .6)); outline(ctx, g, 5 * s, 93)
    return fn

def beanie(col):
    def fn(ctx, x, y, s, view):
        b = catmull([(x - 132 * s, y - 40 * s), (x - 110 * s, y - 130 * s), (x, y - 160 * s), (x + 110 * s, y - 130 * s), (x + 132 * s, y - 40 * s)], closed=True, n=5)
        paint(ctx, b, hexc(col), seed=94, tex=.2, shade=(x + 60 * s, y - 40 * s, 120 * s, .3)); outline(ctx, b, 6 * s, 94)
        ink(ctx, [(x - 130 * s, y - 62 * s), (x + 130 * s, y - 64 * s)], 7 * s, seed=95, a=.5)
    return fn

def chain(*fns):
    def fn(ctx, x, y, s, view):
        for f in fns: f(ctx, x, y, s, view)
    return fn

# ---------------------------------------------------------------- body decoration
def suit_stripe(col):
    def fn(ctx, x, top, s, view, seed):
        for dx in (-1, 1):
            ink(ctx, [(x + dx * 46 * s, top + 8 * s), (x + dx * 52 * s, top + 160 * s)], 9 * s, seed=seed + dx, col=hexc(col)[:3], a=.95)
        ink(ctx, [(x - 4 * s, top + 12 * s), (x + 2 * s, top + 120 * s)], 4 * s, seed=seed, col=(.85, .85, .85), a=.9)
    return fn

def coat_buttons(ctx, x, top, s, view, seed):
    for k in range(4):
        ctx.save(); ctx.arc(x + 6 * s, top + (30 + 34 * k) * s, 6 * s, 0, 6.29); ctx.set_source_rgb(*INK); ctx.fill(); ctx.restore()
    ink(ctx, [(x - 60 * s, top + 120 * s), (x + 60 * s, top + 118 * s)], 10 * s, seed=seed, col=hexc('#3A2A1C')[:3])

def parka_deco(ctx, x, top, s, view, seed):
    ink(ctx, [(x, top + 10 * s), (x + 4 * s, top + 160 * s)], 5 * s, seed=seed, col=(.2, .2, .2))
    for dy in (60, 120): ink(ctx, [(x - 70 * s, top + dy * s), (x + 70 * s, top + (dy - 2) * s)], 8 * s, seed=seed + dy, col=(.95, .9, .8), a=.8)

def survival_deco(ctx, x, top, s, view, seed):
    for dy in (40, 110): ink(ctx, [(x - 64 * s, top + dy * s), (x + 64 * s, top + (dy - 3) * s)], 11 * s, seed=seed + dy, col=(.86, .88, .9), a=.95)

CAST = {
  # "you" in the hook: grey suit, red mask
  'you': dict(skin='#E8B894', top='#3B3F47', shorts='#3B3F47', torso_w=128, torso_h=170, seed=11,
              head_extra=chain(hood('#2E3238'), mask('#C8352E', '#F2B632')), deco=suit_stripe('#C8352E')),
  # Kirsty: slim, teal drysuit with pink stripes, auburn wisp under the hood, freckle-light skin
  'kirsty': dict(skin='#F3D2BE', top='#1F6A70', shorts='#1F6A70', torso_w=118, torso_h=176, seed=23,
                 head_extra=chain(hood('#1A5A5F', rim='#E2708A'), wisp('#A4472A'), mask('#E2708A', '#E2708A')), deco=suit_stripe('#E2708A')),
  # Partner: broad, navy suit with yellow stripes, stubble moustache, darker skin
  'partner': dict(skin='#B9835E', top='#22304A', shorts='#22304A', torso_w=158, torso_h=186, seed=37,
                  head_extra=chain(hood('#1B2639', rim='#F2C94C'), beard('#2A1E1A', full=False), mask('#F2C94C', '#F2C94C')), deco=suit_stripe('#F2C94C')),
  # 1916: Shackleton's man, fur hat, round glasses, full beard, brown wool coat
  'orde': dict(skin='#F1D3BC', top='#7A5A3A', shorts='#6A4C30', torso_w=150, torso_h=178, seed=41,
               head_extra=chain(beard('#6B4A2E'), specs, fur_hat('#5B3E26')), deco=coat_buttons),
  # 1916: the man with the rifle, flat cap, big moustache, dark green coat, short and stocky
  'wild': dict(skin='#E7C3A2', top='#3E5240', shorts='#33443A', torso_w=146, torso_h=150, seed=47,
               head_extra=chain(beard('#9A6A3A', full=False), flat_cap('#4A4036')), deco=coat_buttons),
  # 1985: explorer in a red parka, fur ruff, goggles up, beard
  'wood': dict(skin='#EFC9A9', top='#C8352E', shorts='#2F3640', torso_w=156, torso_h=176, seed=53,
               head_extra=chain(beard('#8A5A34'), parka_hood('#A92B26'), goggles_up('#F2B632')), deco=parka_deco),
  # 2003 boat crew: orange survival suits, different hats, skins and builds
  'boat1': dict(skin='#F0CDB0', top='#E8742A', shorts='#E8742A', torso_w=150, torso_h=170, seed=59,
                head_extra=beanie('#2F5D9A'), deco=survival_deco),
  'boat2': dict(skin='#6B4430', top='#E8742A', shorts='#E8742A', torso_w=126, torso_h=196, seed=61,
                head_extra=beanie('#B8443A'), deco=survival_deco),
}
