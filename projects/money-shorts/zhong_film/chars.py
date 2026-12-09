"""Cast for 'One Phone Call Cost Him $3.36 Billion'. Every person has a different face, hair, skin, outfit and build."""
from kit import *

C = {}


def raid_jacket(color, text='IRS-CI', txt_col=(246, 206, 64)):
    """Federal raid windbreaker: zip line, big yellow back-style letters on the chest."""
    def f(c, cx, top, bw, bh, spec):
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.3, top), (cx + bw * 0.3, top), (R, top + 30), (R + 10, top + bh), (L - 10, top + bh), (L, top + 30)]
        c.shape(pts, color, outline=7, smooth=1, shade=(1.12, 0.8), tex=0.06, hi=(0.35, 0.2, 0.06))
        c.shape([(cx - 40, top - 4), (cx + 40, top - 4), (cx + 26, top + 22), (cx - 26, top + 22)], mix(color, (0, 0, 0), .25), outline=5, tex=0.04)
        c.ink([(cx, top + 22), (cx, top + bh - 4)], 3.5, color=mix(color, (0, 0, 0), .45))
        c.text(cx, top + bh * 0.42, text, min(34, bw * 0.16), txt_col, stroke=2, stroke_color=INK)
        c.shape([(L - 6, top + bh - 26), (R + 6, top + bh - 26), (R + 10, top + bh), (L - 10, top + bh)], mix(color, (0, 0, 0), .2), outline=5, tex=0.04)
    return f


def police_shirt(color=(92, 132, 186), tie=(32, 40, 70)):
    def f(c, cx, top, bw, bh, spec):
        coat_body(color, inner=mix(color, (255, 255, 255), .25), tie=tie, buttons=True, flare=0.04, collar=True)(c, cx, top, bw, bh, spec)
        # gold badge + shoulder patch + belt
        bx, by = cx - bw * 0.24, top + 92
        pts = [(bx + 26 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if i % 2 == 0 else .45), by + 26 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if i % 2 == 0 else .45)) for i, a in enumerate(range(10))]
        c.shape(pts, (236, 190, 70), outline=4, tex=0.03, hi=(0.4, 0.3, 0.2))
        c.shape([(cx - bw * 0.52, top + bh - 34), (cx + bw * 0.52, top + bh - 34), (cx + bw * 0.52, top + bh - 6), (cx - bw * 0.52, top + bh - 6)], (40, 34, 32), outline=5, tex=0.04)
        c.rect(cx - 16, top + bh - 34, 32, 28, (200, 190, 170), outline=3)
    return f


def robe(color=(30, 28, 34)):
    def f(c, cx, top, bw, bh, spec):
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.3, top), (cx + bw * 0.3, top), (R + 4, top + 34), (R + bw * 0.22, top + bh), (L - bw * 0.22, top + bh), (L - 4, top + 34)]
        c.shape(pts, color, outline=7, smooth=2, shade=(1.25, 0.8), tex=0.05, hi=(0.35, 0.2, 0.06))
        c.shape([(cx - 30, top + 2), (cx + 30, top + 2), (cx, top + 70)], (250, 248, 242), outline=4, tex=0.02)
        for s in (-1, 1):
            c.ink([(cx + s * 30, top + 4), (cx + s * 36, top + bh - 10)], 4, color=(70, 66, 76))
    return f


def burglar_top():
    def f(c, cx, top, bw, bh, spec):
        L, R = cx - bw / 2, cx + bw / 2
        pts = [(cx - bw * 0.3, top), (cx + bw * 0.3, top), (R, top + 30), (R + 6, top + bh), (L - 6, top + bh), (L, top + 30)]
        c.shape(pts, (54, 56, 64), outline=7, smooth=1, shade=(1.1, 0.8), tex=0.07)
        for k in range(5):  # stripes
            y = top + 50 + k * (bh - 70) / 5
            c.shape([(L - 2, y), (R + 2, y), (R + 3, y + 18), (L - 3, y + 18)], (226, 222, 214), outline=0, tex=0.05)
        c.ink(pts + [pts[0]], 7)
    return f


def eye_mask(color=(26, 24, 28)):
    def f(c, cx, cy, rx, ry, spec, expr):
        ey = cy - ry * 0.05
        c.shape([(cx - rx * 0.92, ey - 30), (cx + rx * 0.92, ey - 30), (cx + rx * 0.96, ey + 26), (cx + rx * 0.2, ey + 30), (cx, ey + 14),
                 (cx - rx * 0.2, ey + 30), (cx - rx * 0.96, ey + 26)], color, outline=5, smooth=1, tex=0.05, alpha=235)
        for s in (-1, 1):  # eye holes so the eyes still read
            c.ellipse(cx + s * rx * 0.36, ey + 2, 30, 24, (250, 246, 242), outline=3, tex=0)
            c.ellipse(cx + s * rx * 0.36 + 4, ey + 4, 9, 11, INK, outline=0, tex=0)
    return f


def beard(color):
    def f(c, cx, cy, rx, ry, spec, expr):
        pts = [(cx - rx * 0.9, cy + ry * 0.05), (cx - rx * 0.7, cy + ry * 0.75), (cx, cy + ry * 1.12), (cx + rx * 0.7, cy + ry * 0.75), (cx + rx * 0.9, cy + ry * 0.05),
               (cx + rx * 0.55, cy + ry * 0.45), (cx + 40, cy + ry * 0.36), (cx - 40, cy + ry * 0.36), (cx - rx * 0.55, cy + ry * 0.45)]
        c.shape(pts, color, outline=5, smooth=2, tex=0.12, shade=(1.1, 0.85))
        c.shape([(cx - 46, cy + ry * 0.36), (cx + 46, cy + ry * 0.36), (cx + 30, cy + ry * 0.62), (cx - 30, cy + ry * 0.62)], (170, 70, 70) if expr in ('shock', 'wow', 'talk') else color, outline=3, smooth=1, tex=0.05)
    return f


def messy_hair(color):
    def f(c, cx, cy, rx, ry, spec):
        top = cy - ry * 0.98
        pts = [(cx - rx * 1.02, cy - ry * 0.2), (cx - rx * 1.05, cy - ry * 0.75), (cx - rx * 0.7, top - 34), (cx - rx * 0.45, top - 6), (cx - rx * 0.2, top - 46),
               (cx + rx * 0.05, top - 10), (cx + rx * 0.35, top - 48), (cx + rx * 0.55, top - 8), (cx + rx * 0.9, top - 28), (cx + rx * 1.06, cy - ry * 0.6),
               (cx + rx * 1.0, cy - ry * 0.18), (cx + rx * 0.75, cy - ry * 0.5), (cx + rx * 0.3, cy - ry * 0.42), (cx - rx * 0.1, cy - ry * 0.56), (cx - rx * 0.6, cy - ry * 0.45)]
        c.shape(pts, color, outline=7, smooth=1, tex=0.1, shade=(1.25, 0.85), hi=(0.4, 0.25, 0.08))
    return f


def hair_short_crop(color):
    def f(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 0.98, cy - ry * 0.25), (cx - rx * 0.9, cy - ry * 0.85), (cx, cy - ry * 1.08), (cx + rx * 0.9, cy - ry * 0.85), (cx + rx * 0.98, cy - ry * 0.25),
               (cx + rx * 0.8, cy - ry * 0.55), (cx - rx * 0.8, cy - ry * 0.55)]
        c.shape(pts, color, outline=6, smooth=2, tex=0.14, shade=(1.2, 0.9))
    return f


# Jimmy Zhong: slim young coder, messy black hair, square black glasses, teal hoodie, white sneakers
C['jimmy'] = CharSpec(name='Jimmy Zhong', hair=messy_hair(rgb('#17141A')), accessory=glasses_square((22, 20, 24)), skin=(250, 236, 214),
    body_draw=hoodie_body(rgb('#2F8C8A'), strings=True), body_w=180, body_h=235, leg_len=158, shoe=(240, 240, 236), seed=31)
# IRS-CI agent Marcus: big build, dark skin, short beard, navy raid jacket
C['agent_m'] = CharSpec(name='Agent Marcus', hair=hair_short_crop(rgb('#1A1412')), accessory=beard(rgb('#241A16')), skin=(150, 100, 74), cheeks=False,
    body_draw=raid_jacket(rgb('#22355A')), body_w=225, body_h=255, leg_len=150, shoe=(30, 28, 30), seed=32)
# IRS-CI agent Dana: ponytail, auburn, navy raid jacket, smaller
b, f = hair_ponytail(rgb('#7A3A22'))
C['agent_d'] = CharSpec(name='Agent Dana', female=True, back_hair=b, hair=f, lip=(180, 80, 80), accessory=earrings((220, 220, 230)), skin=(248, 226, 206),
    body_draw=raid_jacket(rgb('#22355A')), body_w=185, body_h=240, leg_len=150, shoe=(30, 28, 30), seed=33)
# Burglar: black beanie, eye mask, striped shirt
C['burglar'] = CharSpec(name='Burglar', accessory=combine(beanie(rgb('#1E1C22')), eye_mask()), skin=(236, 214, 196),
    body_draw=burglar_top(), body_w=190, body_h=230, leg_len=150, shoe=(30, 28, 30), seed=34)
# Local cop Officer Rhodes: police cap, ginger mustache, blue uniform with gold badge
C['cop'] = CharSpec(name='Officer Rhodes', hair=hair_side_part(rgb('#B45A2C')), accessory=combine(visor_cap(rgb('#1F2A48'), rgb('#141B30')), mustache(rgb('#B45A2C'))),
    skin=(246, 220, 200), body_draw=police_shirt(), body_w=215, body_h=250, leg_len=150, shoe=(24, 22, 24), seed=35)
# Judge: old, white sides, round glasses, black robe
C['judge'] = CharSpec(name='Judge', old=True, hair=hair_bald_sides((236, 234, 230)), accessory=glasses_round((60, 50, 45)), skin=(242, 222, 206),
    body_draw=robe(), body_w=230, body_h=270, leg_len=140, seed=36)
# Neighbour (seven quiet years): grey-haired woman with a garden hat look (bob + scarf colours)
b, f = hair_bob(rgb('#9A9894'), waves=True)
C['neighbor'] = CharSpec(name='Neighbor', old=True, female=True, back_hair=b, hair=f, lip=(190, 100, 110), accessory=glasses_round((150, 90, 110)), skin=(244, 224, 210),
    body_draw=dress_body(rgb('#7DAE7A'), collar=(250, 246, 236), flare=0.2, pattern='dots'), body_w=185, body_h=240, leg_len=140, seed=37)
