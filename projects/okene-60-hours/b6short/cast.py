"""Distinct B6 cast for the Okene Short: different faces, heads, bodies and colours."""
import sys, math, random
sys.path.insert(0, '../b6')
from kit import *

def hair_bald_stubble(x, y, rx, ry, s, view, seed):
    sh = {"front": 0, "three_quarter": -10, "side": -36}[view] * s
    return catmull([(x - rx * 1.1, y - ry * .35), (x - rx * .6 + sh, y - ry * .78), (x + rx * .5 + sh, y - ry * .8),
                    (x + rx * 1.1, y - ry * .4), (x + rx * 1.1, y - ry * 1.3), (x - rx * 1.1, y - ry * 1.3)], closed=True, n=6)

def hair_wrap(x, y, rx, ry, s, view, seed):   # headwrap (gele-like) for the wife
    sh = {"front": 0, "three_quarter": -10, "side": -36}[view] * s
    return catmull([(x - rx * 1.15, y - ry * .05), (x - rx * .9 + sh, y - ry * .7), (x + sh, y - ry * .82),
                    (x + rx * .9 + sh, y - ry * .62), (x + rx * 1.15, y - ry * .05), (x + rx * 1.15, y - ry * 1.4), (x - rx * 1.15, y - ry * 1.4)], closed=True, n=6)

def wrap_top(ctx, x, y, s, view):     # tall headwrap knot for the wife
    sh = {"front": 0, "three_quarter": -10, "side": -36}[view] * s
    pts = catmull([(x - 128 * s, y - 66 * s), (x - 120 * s + sh, y - 130 * s), (x - 40 * s + sh, y - 190 * s), (x + 60 * s + sh, y - 200 * s),
                   (x + 140 * s + sh, y - 140 * s), (x + 130 * s, y - 66 * s), (x, y - 86 * s)], closed=True, n=5)
    paint(ctx, pts, hexc('#E8A23A'), seed=44, tex=.14, shade=(x, y - 40 * s, 140 * s, .3), light=(x - 80 * s, y - 180 * s, 100 * s, .2))
    outline(ctx, pts, 6 * s, 44)
    for k in range(3):
        ink(ctx, [(x - 100 * s + sh, y - (80 + 35 * k) * s), (x + sh, y - (110 + 30 * k) * s), (x + 110 * s + sh, y - (80 + 32 * k) * s)], 4 * s, seed=45 + k, col=hexc('#B5541F')[:3], a=.8)

def cap_peak(ctx, x, y, s, view):     # captain's cap brim
    pts = catmull([(x - 130 * s, y - 62 * s), (x - 20 * s, y - 92 * s), (x + 120 * s, y - 70 * s), (x + 150 * s, y - 52 * s), (x + 20 * s, y - 50 * s)], closed=True, n=5)
    paint(ctx, pts, hexc('#22303F'), seed=4, tex=.1); outline(ctx, pts, 5 * s, 4)
    ctx.save(); ctx.arc(x + 10 * s, y - 78 * s, 9 * s, 0, 6.29); ctx.set_source_rgb(.95, .78, .3); ctx.fill(); ctx.restore()

def mustache(ctx, x, y, s, view):
    off = {"front": 0, "three_quarter": 26, "side": 58}[view] * s
    ink(ctx, [(x + off - 26 * s, y + 38 * s), (x + off + 4 * s, y + 30 * s), (x + off + 32 * s, y + 36 * s)], 11 * s, seed=9, taper=.4)

def helmet(ctx, x, y, s, view):       # yellow diving helmet over the head, glass face port
    pts = blob(x, y, 160 * s, 150 * s, seed=21, wob=.03, n=18)
    ctx.save(); path(ctx, pts); ctx.new_sub_path()
    off = {"front": 0, "three_quarter": 26, "side": 58}[view] * s
    port = blob(x + off + 4 * s, y + 8 * s, 120 * s, 100 * s, seed=22, wob=.02, n=16)
    ctx.move_to(*port[0]); [ctx.line_to(*p) for p in port[1:]]; ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.set_source_rgb(*hexc('#F2B632')[:3]); ctx.fill(); ctx.restore()
    paint(ctx, pts, (0, 0, 0, 0), seed=21, tex=0, shade=(x + 40 * s, y + 140 * s, 180 * s, .35), light=(x - 90 * s, y - 100 * s, 120 * s, .25))
    outline(ctx, pts, 7 * s, 21); outline(ctx, port, 6 * s, 22)
    path(ctx, port); ctx.set_source_rgba(.75, .9, 1, .18); ctx.fill()
    ink(ctx, [(x + off - 70 * s, y - 50 * s), (x + off - 40 * s, y - 72 * s)], 6 * s, seed=23, col=(1, 1, 1), a=.7)
    # head lamp
    ctx.save(); ctx.arc(x - 10 * s, y - 150 * s, 22 * s, 0, 6.29); ctx.set_source_rgb(.98, .96, .8); ctx.fill(); ctx.restore()
    outline(ctx, blob(x - 10 * s, y - 150 * s, 22 * s, 22 * s, seed=24, n=10), 5 * s, 24)

def singlet_deco(ctx, x, top, s, view, seed):   # cook's apron strap
    ink(ctx, [(x - 30 * s, top + 4 * s), (x - 24 * s, top + 120 * s)], 5 * s, seed=seed + 1, col=(.96, .95, .9), a=.9)

def suit_deco(ctx, x, top, s, view, seed):      # drysuit chest zip + tank straps
    ink(ctx, [(x - 6 * s, top + 10 * s), (x + 4 * s, top + 150 * s)], 4 * s, seed=seed, col=(.85, .85, .85), a=.9)
    for dx in (-40, 40): ink(ctx, [(x + dx * s, top + 6 * s), (x + dx * .7 * s, top + 160 * s)], 9 * s, seed=seed + dx, col=hexc('#E55B2D')[:3])

def stripes(ctx, x, top, s, view, seed):        # crewmate striped tee
    for k in range(4): ink(ctx, [(x - 60 * s, top + (30 + 34 * k) * s), (x + 60 * s, top + (26 + 34 * k) * s)], 9 * s, seed=seed + k, col=(.95, .93, .88), a=.85)

CAST = {
  # Harrison: Nigerian cook, warm brown skin, round broad head, short crop, white singlet + blue shorts
  'harrison': dict(skin='#8A5A3C', top='#F1ECE2', shorts='#3B6EA8', hair=hair_short_crop, hair_col='#1E1512',
                   torso_w=150, torso_h=150, deco=singlet_deco, seed=7, sclera=(1, .98, .95, 1)),
  # Nico: diver, pale pink skin, tall narrow body, black drysuit, yellow helmet
  'nico': dict(skin='#F2C9AE', top='#2A2E36', shorts='#2A2E36', hair=hair_side_part, hair_col='#C9A15A',
               torso_w=118, torso_h=190, deco=suit_deco, seed=31),
  # Captain: older, tall, mustache, navy coat, cap
  'captain': dict(skin='#F0D2BC', top='#2F4058', hair=hair_bald_stubble, hair_col='#9A9088', torso_w=140, torso_h=180,
                  head_extra=lambda c, x, y, s, v: (mustache(c, x, y, s, v), cap_peak(c, x, y, s, v)), seed=13),
  # Crewmate: short, wide, red-striped tee, darker skin
  'crew': dict(skin='#6B4430', top='#B8443A', shorts='#4A4A3F', hair=hair_bald_stubble, hair_col='#140E0C', torso_w=170, torso_h=130, deco=stripes, seed=19),
  # Engineer: thin, very tall, orange overalls, grey side-part, pale skin
  'engineer': dict(skin='#E9C3A0', top='#D9772F', shorts='#D9772F', hair=hair_side_part, hair_col='#7C7A76', torso_w=112, torso_h=200, seed=27),
  # Child: small, yellow tee
  'kid': dict(skin='#8A5A3C', top='#F2C94C', shorts='#5B7FB5', hair=hair_short_crop, hair_col='#1E1512', torso_w=120, torso_h=120, seed=53),
  # Wife: headwrap, green dress
  'wife': dict(skin='#7A4E35', top='#2E8A6E', hair=hair_wrap, hair_col='#E8A23A', torso_w=136, torso_h=200, seed=43, head_extra=wrap_top),
}
