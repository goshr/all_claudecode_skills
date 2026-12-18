"""Great Diamond Hoax (1872) cast: every head, face, beard, hat and body different."""
from chars import *


def slouch_hat(color=(110, 84, 58), band=(60, 44, 32), brim=1.45):
    """Wide-brim prospector / field hat."""
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.68
        c.shape([(cx - rx * brim, top + 26), (cx - rx * 0.6, top + 4), (cx + rx * 0.6, top), (cx + rx * brim, top + 18),
                 (cx + rx * (brim - 0.1), top + 44), (cx - rx * (brim - 0.1), top + 52)], color, outline=6, smooth=1, tex=0.1)
        c.shape([(cx - rx * 0.74, top + 22), (cx - rx * 0.66, top - ry * 0.5), (cx, top - ry * 0.62), (cx + rx * 0.66, top - ry * 0.52),
                 (cx + rx * 0.74, top + 16)], color, outline=6, smooth=2, tex=0.12, hi=(0.3, 0.3, 0.06))
        c.shape([(cx - rx * 0.74, top + 4), (cx + rx * 0.74, top - 2), (cx + rx * 0.74, top + 18), (cx - rx * 0.74, top + 22)], band, outline=4, tex=0.04)
    return f


def derby(color=(36, 32, 30), band=(20, 18, 18)):
    """Bowler hat."""
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.66
        c.shape([(cx - rx * 1.12, top + 26), (cx + rx * 1.12, top + 18), (cx + rx * 1.02, top + 40), (cx - rx * 1.02, top + 46)], color, outline=6, smooth=1, tex=0.06)
        c.ellipse(cx, top - ry * 0.18, rx * 0.72, ry * 0.5, color, outline=6, tex=0.06, hi=(0.3, 0.25, 0.08))
        c.shape([(cx - rx * 0.72, top + 2), (cx + rx * 0.72, top - 4), (cx + rx * 0.72, top + 18), (cx - rx * 0.72, top + 22)], band, outline=4, tex=0.03)
    return f


def side_chops(color):
    """Mutton-chop sideburns joined to a mustache (1870s banker)."""
    def f(c, cx, cy, rx, ry, spec, expr):
        for s in (-1, 1):
            c.shape([(cx + s * rx * 0.9, cy - ry * 0.3), (cx + s * rx * 1.0, cy + ry * 0.3), (cx + s * rx * 0.72, cy + ry * 0.78),
                     (cx + s * rx * 0.5, cy + ry * 0.58), (cx + s * rx * 0.74, cy)], color, outline=5, smooth=2, tex=0.15)
    return f


def frock(color, inner=(248, 244, 234), vest=None, tie=None, chain=True, flare=0.1):
    return with_extras(coat_body(color, inner=inner, tie=tie, vest=vest, collar=True, flare=flare), chain=chain)


# Philip Arnold: the talker. Tall and lean, long face, thick dark beard, brown slouch hat, long tan duster coat
C['arnold'] = CharSpec(name='Philip Arnold', head_shape='long', skin=(236, 196, 160), nose='long', head_w=345, brow=8,
    accessory=combine(beard(rgb('#3A2A20'), full=True), mustache(rgb('#3A2A20')), slouch_hat(rgb('#7A5A3C'), rgb('#3E2C20'))),
    body_draw=coat_body(rgb('#B89868'), inner=rgb('#D8C8A8'), vest=rgb('#6A4A30'), buttons=True, collar=True, flare=0.14, length=1.15),
    body_w=195, body_h=300, leg_len=190, shoe=(70, 46, 30), seed=81)
# John Slack: the quiet older cousin. Short and stocky, round head, grey goatee + mustache, black bowler, dark brown coat
C['slack'] = CharSpec(name='John Slack', old=True, head_shape='round', skin=(244, 206, 176), nose='big', ears=True, head_w=380,
    accessory=combine(beard((176, 170, 162), full=False), mustache((176, 170, 162)), derby()),
    body_draw=coat_body(rgb('#4A3426'), inner=(236, 226, 206), vest=rgb('#7A5A40'), collar=True, flare=0.12),
    body_w=245, body_h=245, leg_len=135, shoe=(40, 30, 24), seed=82)
# William Ralston: San Francisco banker. Square head, black side part, big dark walrus mustache, black frock coat, gold chain
C['ralston'] = CharSpec(name='William Ralston', head_shape='square', skin=(246, 216, 196), nose='button', head_w=375, brow=8,
    hair=hair_side_part(rgb('#1E1814')), accessory=walrus(rgb('#2A2018')),
    body_draw=frock(rgb('#22222A'), vest=rgb('#5A2A30'), tie=rgb('#1A1A1E')), body_w=240, body_h=275, leg_len=165, shoe=(20, 18, 18), seed=83)
# Charles Tiffany: New York jeweler, 60. Bald dome, white side hair, long full white beard, small round glasses, grey suit, bow tie
C['tiffany'] = CharSpec(name='Charles Tiffany', old=True, head_shape='egg', skin=(250, 228, 214), nose='long', head_w=350,
    hair=hair_bald_sides((244, 242, 238)), accessory=combine(beard((246, 244, 240), full=True), mustache((246, 244, 240)), glasses_round((150, 120, 60))),
    body_draw=with_extras(coat_body(rgb('#6A6A70'), inner=(250, 248, 242), vest=rgb('#8A8A90'), collar=True, flare=0.08), bowtie=rgb('#20283A'), chain=True),
    body_w=205, body_h=270, leg_len=160, shoe=(30, 26, 24), seed=84)
# Henry Janin: mining expert. Egg head, sandy side part (no hat), sandy pencil mustache, wire glasses, tan field jacket
C['janin'] = CharSpec(name='Henry Janin', head_shape='egg', skin=(250, 224, 204), nose='hook', eye=0.95, head_w=335,
    hair=hair_side_part(rgb('#C89A5A')), accessory=combine(pencil_mustache(rgb('#A0784A')), glasses_square((120, 100, 60))),
    body_draw=coat_body(rgb('#A88A5A'), inner=(236, 228, 210), buttons=True, collar=True, flare=0.05),
    body_w=185, body_h=280, leg_len=180, shoe=(80, 56, 36), seed=85)
# Union general (investor): square head, grey walrus, blue kepi, blue uniform, medals, gold sash
C['gen'] = CharSpec(name='General', old=True, head_shape='square', skin=(244, 214, 194), nose='big', head_w=375,
    accessory=combine(walrus(), kepi(rgb('#2C3E6A'), rgb('#C8A040'))),
    body_draw=with_extras(coat_body(rgb('#2C3E6A'), inner=rgb('#3A4E7E'), buttons=True, collar=True, flare=0.08), medals=True, sash=rgb('#C8A040')),
    body_w=240, body_h=280, leg_len=165, shoe=(24, 22, 22), seed=86)
# New York financier: long head, red mutton chops, top hat, plum frock coat
C['financier'] = CharSpec(name='Financier', head_shape='long', skin=(252, 226, 210), nose='button', head_w=335,
    accessory=combine(side_chops(rgb('#B05A2C')), mustache(rgb('#B05A2C')), top_hat()),
    body_draw=frock(rgb('#5A2E4A'), vest=rgb('#C8B890'), tie=rgb('#20202A')), body_w=200, body_h=285, leg_len=180, shoe=(24, 20, 20), seed=87)
# Clarence King: young government geologist, 30. Round young face, short light-brown beard, grey field hat, blue field shirt, belt
C['king'] = CharSpec(name='Clarence King', head_shape='round', skin=(248, 218, 190), nose='button', eye=1.1, head_w=345,
    hair=hair_side_part(rgb('#8A5A34')),
    accessory=combine(beard(rgb('#8A5A34'), full=True), mustache(rgb('#8A5A34')), slouch_hat((150, 146, 136), (70, 60, 50), 1.35)),
    body_draw=coat_body(rgb('#4E6E8E'), inner=rgb('#5E7E9E'), buttons=True, collar=True, flare=0.04),
    body_w=190, body_h=270, leg_len=185, shoe=(90, 60, 36), seed=88)
# London gem dealer: egg head, bald with black side hair, jeweler's loupe on glasses, green apron
C['dealer'] = CharSpec(name='London dealer', head_shape='egg', skin=(240, 210, 186), nose='big', head_w=355,
    hair=hair_bald_sides((40, 34, 30)), accessory=combine(glasses_round((40, 34, 30)), pencil_mustache((40, 34, 30))),
    body_draw=coat_body(rgb('#3E6A4E'), inner=(236, 228, 214), buttons=False, collar=False, flare=0.1),
    body_w=215, body_h=255, leg_len=155, shoe=(40, 30, 24), seed=89)
