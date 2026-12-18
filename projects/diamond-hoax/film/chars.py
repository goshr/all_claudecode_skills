from kit import *

C = {}
# Old Grace (2000s): white curly bun, round glasses, lavender cardigan over dusty-rose dress, pearl earrings
b, f = hair_bun_old()
C['grace_old'] = CharSpec(name='Grace (old)', old=True, female=True, back_hair=b, hair=f, lip=(200, 110, 120),
    accessory=combine(glasses_round((120, 100, 90)), earrings((245, 240, 230))),
    body_draw=dress_body(rgb('#C98B8B'), collar=(250, 246, 236), cardigan=rgb('#9C8DB8'), flare=0.25), body_w=190, body_h=250,
    leg_len=135, shoe=(90, 70, 60), seed=11)
# Young Grace (1935): dark brown finger-wave bob, navy dress with white collar, lipstick, lashes
b, f = hair_bob(rgb('#3E2A22'))
C['grace_young'] = CharSpec(name='Grace (1935)', female=True, back_hair=b, hair=f, lip=(196, 64, 70), accessory=earrings(),
    body_draw=dress_body(rgb('#34486B'), collar=(250, 246, 236), belt=rgb('#B8443C'), flare=0.22, pattern='dots'), body_w=180, body_h=255,
    leg_len=150, shoe=(150, 50, 45), seed=12)
# Neighbor Hal: old man, bald + grey sides, mustache, green sweater vest
C['hal'] = CharSpec(name='Neighbor Hal', old=True, hair=hair_bald_sides(), accessory=combine(mustache((200, 196, 190)), glasses_square((80, 60, 50))),
    body_draw=coat_body(rgb('#5E7A57'), inner=(236, 228, 210), tie=None, buttons=True, collar=False, flare=0.05), body_w=210, body_h=250, leg_len=150, seed=13)
# Neighbor Bev: middle-aged woman, curlers + pink scarf, yellow robe
b, f = hair_bob(rgb('#B5562E'), waves=False)
C['bev'] = CharSpec(name='Neighbor Bev', female=True, back_hair=b, hair=f, lip=(210, 80, 100), accessory=combine(curlers_scarf(), earrings()),
    body_draw=dress_body(rgb('#E2B64E'), collar=None, belt=rgb('#C9963A'), flare=0.18), body_w=200, body_h=250, leg_len=145, seed=14)
# Lottery seller Vinnie: sly, visor cap, striped shirt look (red coat)
C['vinnie'] = CharSpec(name='Lottery Vinnie', hair=hair_side_part(rgb('#2A2420')), accessory=visor_cap(rgb('#2F7D5B'), rgb('#215A41')),
    body_draw=coat_body(rgb('#B83A33'), inner=(245, 238, 220), tie=rgb('#E8C24A'), collar=True, flare=0.06), body_w=200, body_h=240, leg_len=150, seed=15)
# Rich suitor Reginald: top hat, monocle, black tux, mustache
C['reggie'] = CharSpec(name='Rich Reginald', accessory=combine(top_hat(), monocle(), mustache((60, 45, 38))), brow=7,
    body_draw=coat_body(rgb('#2C2A33'), inner=(250, 248, 242), tie=rgb('#8E1E2C'), vest=rgb('#E9E1CF'), collar=True, flare=0.08), body_w=205, body_h=265, leg_len=155, seed=16)
# Stock clerk Mr. Pratt (1935): slick center part, round glasses, mustard vest, sleeve look
C['pratt'] = CharSpec(name='Clerk Pratt', hair=hair_side_part(rgb('#1F1A18')), accessory=combine(glasses_round((40, 30, 26)), mustache((40, 30, 26))),
    body_draw=coat_body(rgb('#E9E1CF'), inner=(250, 248, 242), tie=rgb('#2E4A6B'), vest=rgb('#C8963E'), collar=False, flare=0.04), body_w=200, body_h=245, leg_len=150, seed=17)
# Chemist coworker Dr. Lund: lab coat, ginger hair
C['lund'] = CharSpec(name='Chemist Lund', hair=hair_side_part(rgb('#C2662F')), accessory=glasses_round((60, 60, 70)),
    body_draw=coat_body(rgb('#F4F1EA'), inner=(205, 220, 235), tie=rgb('#4E6E8E'), collar=True, flare=0.1), body_w=200, body_h=275, leg_len=150, seed=18)
# Lawyer Mr. Whitaker: bald top, white sides, thick black glasses, navy three-piece
C['lawyer'] = CharSpec(name='Lawyer Whitaker', old=True, hair=hair_bald_sides((240, 238, 234)), accessory=glasses_square((25, 22, 20)),
    body_draw=coat_body(rgb('#26344F'), inner=(250, 248, 242), tie=rgb('#9E2B2B'), vest=rgb('#2F3E5C'), collar=True, flare=0.06), body_w=215, body_h=260, leg_len=150, seed=19)
# Students
b, f = hair_afro_puff(rgb('#2B1E18'))
C['maya'] = CharSpec(name='Student Maya', female=True, back_hair=b, hair=f, lip=(170, 70, 80), accessory=earrings((240, 200, 90)),
    body_draw=hoodie_body(rgb('#E6B33F')), body_w=190, body_h=230, leg_len=150, seed=20)
C['leo'] = CharSpec(name='Student Leo', hair=hair_side_part(rgb('#5A3A26')), accessory=combine(beanie(rgb('#D9632F')), glasses_square((40, 40, 40))),
    body_draw=hoodie_body(rgb('#4F7A5C'), strings=False), body_w=195, body_h=230, leg_len=155, seed=21)
b, f = hair_ponytail(rgb('#141012'))
C['sofia'] = CharSpec(name='Student Sofia', female=True, back_hair=b, hair=f, lip=(200, 60, 80), accessory=earrings(),
    body_draw=coat_body(rgb('#A8343A'), inner=(250, 245, 235), collar=True, buttons=True, flare=0.06), body_w=185, body_h=235, leg_len=150, seed=22)
C['hal']['accessory'] = combine(mustache((214, 210, 204)), flat_cap(rgb('#7A6A58')))
C['hal']['hair'] = hair_bald_sides((214, 210, 204))
b, f = braids(rgb('#4A3226'))
C['grace_kid'] = CharSpec(name='Grace (age 12)', female=True, back_hair=b, hair=f, head_w=320,
    body_draw=dress_body(rgb('#D98C9A'), collar=(250, 246, 236), flare=0.2), body_w=150, body_h=180, leg_len=120, shoe=(80, 60, 50), seed=23,
    arm_l1=62, arm_l2=62)

# ---- Sylvia Bloom cast (each one looks different from the Grace cast)
b, f = hair_bob((214, 214, 222), waves=True)
C['syl_old'] = CharSpec(name='Sylvia (old)', old=True, female=True, back_hair=b, hair=f, lip=(190, 90, 110),
    accessory=combine(glasses_square((150, 40, 60)), pearl_necklace()),
    body_draw=dress_body(rgb('#3F6F78'), collar=(250, 246, 236), cardigan=rgb('#2C4A63'), flare=0.2), body_w=185, body_h=245,
    leg_len=135, shoe=(60, 50, 50), seed=31)
b, f = hair_bob(rgb('#2A1C16'))
C['syl_young'] = CharSpec(name='Sylvia (1947)', female=True, back_hair=b, hair=f, lip=(190, 50, 66), accessory=earrings((240, 236, 226)),
    body_draw=dress_body(rgb('#3F6F78'), collar=(250, 246, 236), belt=rgb('#2C4A63'), flare=0.2), body_w=180, body_h=250,
    leg_len=150, shoe=(60, 50, 50), seed=32)
C['boss'] = C['lawyer']
b, f = hair_ponytail(rgb('#E2C27A'))
C['cow_f'] = CharSpec(name='Coworker Peg', female=True, back_hair=b, hair=f, lip=(214, 70, 100), accessory=earrings(),
    body_draw=dress_body(rgb('#E7909C'), collar=(250, 246, 236), flare=0.15), body_w=185, body_h=245, leg_len=150, seed=33)
C['cow_m'] = C['pratt']
C['ray'] = CharSpec(name='Husband Ray', old=True, hair=hair_bald_sides((205, 200, 196)), accessory=combine(glasses_round((70, 50, 40)), mustache((205, 200, 196))),
    body_draw=coat_body(rgb('#8A6A4A'), inner=(236, 228, 210), tie=None, buttons=True, collar=False, flare=0.05), body_w=210, body_h=250, leg_len=145, seed=34)
b, f = hair_bob(rgb('#9C4A2C'), waves=False)
C['niece'] = CharSpec(name='Niece Jane', female=True, back_hair=b, hair=f, lip=(180, 70, 80), accessory=combine(glasses_round((40, 40, 50)), earrings()),
    body_draw=coat_body(rgb('#5D7F5A'), inner=(250, 245, 235), collar=True, buttons=True, flare=0.06), body_w=190, body_h=245, leg_len=150, seed=35)

# ---- Kuwait 1982 cast: ghutra + agal + dishdasha. Each trader differs (cloth, beard, glasses, robe colour)
def ghutra(cloth=(248, 246, 240), check=None):
    """Headdress: back drape to the shoulders + front cap framing the face. check = red grid colour (shemagh)."""
    def grid(c, x0, y0, x1, y1):
        if not check: return
        for k in range(1, 9):
            c.ink([(x0 + (x1 - x0) * k / 9, y0 + 8), (x0 + (x1 - x0) * k / 9, y1 - 8)], 3, color=check, wob=0.15)
            c.ink([(x0 + 8, y0 + (y1 - y0) * k / 9), (x1 - 8, y0 + (y1 - y0) * k / 9)], 3, color=check, wob=0.15)

    def back(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.0, cy - ry * 0.95), (cx + rx * 1.0, cy - ry * 0.95), (cx + rx * 1.32, cy + ry * 0.2), (cx + rx * 1.42, cy + ry * 1.32),
               (cx + rx * 0.7, cy + ry * 1.12), (cx - rx * 0.7, cy + ry * 1.12), (cx - rx * 1.42, cy + ry * 1.32), (cx - rx * 1.32, cy + ry * 0.2)]
        c.shape(pts, cloth, outline=7, smooth=2, shade=(1.05, 0.8), tex=0.05)
        grid(c, cx - rx * 1.3, cy - ry * 0.9, cx + rx * 1.3, cy + ry * 1.2)
        for s in (-1, 1):  # fold lines
            c.ink([(cx + s * rx * 1.15, cy + ry * 0.1), (cx + s * rx * 1.3, cy + ry * 1.2)], 3, color=mix(cloth, INK, .35), smooth=1)

    def front(c, cx, cy, rx, ry, spec):
        pts = [(cx - rx * 1.12, cy + ry * 0.35), (cx - rx * 1.1, cy - ry * 0.6), (cx - rx * 0.6, cy - ry * 1.12), (cx, cy - ry * 1.2), (cx + rx * 0.6, cy - ry * 1.12),
               (cx + rx * 1.1, cy - ry * 0.6), (cx + rx * 1.12, cy + ry * 0.35), (cx + rx * 0.9, cy + ry * 0.3), (cx + rx * 0.88, cy - ry * 0.32),
               (cx + rx * 0.4, cy - ry * 0.5), (cx, cy - ry * 0.52), (cx - rx * 0.4, cy - ry * 0.5), (cx - rx * 0.88, cy - ry * 0.32), (cx - rx * 0.9, cy + ry * 0.3)]
        c.shape(pts, cloth, outline=7, smooth=1, shade=(1.1, 0.86), tex=0.05, hi=(0.35, 0.25, 0.06))
        grid(c, cx - rx * 1.0, cy - ry * 1.1, cx + rx * 1.0, cy - ry * 0.55)
    return back, front


def agal(color=(26, 22, 24)):
    def f(c, cx, cy, rx, ry, spec, expr):
        for k, dy in enumerate((-0.86, -0.72)):
            y = cy + ry * dy
            c.ink([(cx - rx * 1.06, y + 22), (cx - rx * 0.5, y - 6), (cx, y - 12), (cx + rx * 0.5, y - 6), (cx + rx * 1.06, y + 22)], 15, color=color, smooth=2, wob=0.05)
    return f


def beard(color=(40, 30, 26), full=False):
    def f(c, cx, cy, rx, ry, spec, expr):
        my = cy + ry * 0.42
        if full:
            pts = [(cx - rx * 0.86, cy + ry * 0.15), (cx - rx * 0.55, my + 14), (cx - 30, my + 22), (cx + 30, my + 22), (cx + rx * 0.55, my + 14), (cx + rx * 0.86, cy + ry * 0.15),
                   (cx + rx * 0.8, cy + ry * 0.7), (cx + rx * 0.3, cy + ry * 1.12), (cx, cy + ry * 1.2), (cx - rx * 0.3, cy + ry * 1.12), (cx - rx * 0.8, cy + ry * 0.7)]
        else:  # goatee under the lip
            pts = [(cx - 44, my + 26), (cx + 44, my + 26), (cx + 34, cy + ry * 1.0), (cx, cy + ry * 1.08), (cx - 34, cy + ry * 1.0)]
        c.shape(pts, color, outline=5, smooth=1, tex=0.14, shade=(1.1, 0.85))
    return f


def dishdasha(color=(246, 244, 238), bisht=None):
    """Long robe; bisht = open cloak colour worn over it (elder)."""
    def f(c, cx, top, bw, bh, spec):
        if bisht:
            coat_body(bisht, inner=color, buttons=False, collar=False, flare=0.12)(c, cx, top, bw, bh, spec)
            c.ink([(cx - 34, top + 2), (cx - 40, top + bh)], 5, color=(200, 160, 70)); c.ink([(cx + 34, top + 2), (cx + 40, top + bh)], 5, color=(200, 160, 70))
            return
        coat_body(color, inner=color, buttons=False, collar=False, flare=0.08)(c, cx, top, bw, bh, spec)
        c.ink([(cx, top + 12), (cx, top + 110)], 3, color=mix(color, INK, .3))
        for i in range(3): c.ellipse(cx + 8, top + 30 + i * 28, 4, 4, mix(color, INK, .4), outline=0, tex=0)
        c.rect(cx + bw * 0.12, top + 90, 46, 50, color, outline=3, tex=0)  # chest pocket
    return f


# owner: make everyone a touch taller (longer legs, slightly longer robe)


# ===================== Portugal 1925 cast: every head, face and body different =====================
def fedora(color=(40, 44, 60), band=(150, 40, 46)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.7
        c.shape([(cx - rx * 1.3, top + 16), (cx + rx * 1.3, top + 6), (cx + rx * 1.22, top + 34), (cx - rx * 1.22, top + 42)], color, outline=6, smooth=1, tex=0.06)
        c.shape([(cx - rx * 0.78, top + 20), (cx - rx * 0.7, top - ry * 0.55), (cx - rx * 0.15, top - ry * 0.68), (cx + rx * 0.1, top - ry * 0.5),
                 (cx + rx * 0.35, top - ry * 0.68), (cx + rx * 0.72, top - ry * 0.55), (cx + rx * 0.78, top + 14)], color, outline=6, smooth=2, tex=0.07, hi=(0.3, 0.3, 0.06))
        c.shape([(cx - rx * 0.78, top + 4), (cx + rx * 0.78, top - 2), (cx + rx * 0.78, top + 18), (cx - rx * 0.78, top + 22)], band, outline=4, tex=0.03)
    return f


def pencil_mustache(color=(26, 20, 18)):
    def f(c, cx, cy, rx, ry, spec, expr):
        my = cy + ry * 0.33
        c.ink([(cx - 48, my + 6), (cx - 10, my - 2)], 6, color=color, wob=0.05)
        c.ink([(cx + 10, my - 2), (cx + 48, my + 6)], 6, color=color, wob=0.05)
    return f


def whiskers(color=(240, 238, 232)):
    def f(c, cx, cy, rx, ry, spec, expr):
        for s in (-1, 1):
            c.shape([(cx + s * rx * 0.88, cy - ry * 0.35), (cx + s * rx * 1.18, cy), (cx + s * rx * 1.12, cy + ry * 0.62), (cx + s * rx * 0.7, cy + ry * 0.55), (cx + s * rx * 0.8, cy + ry * 0.05)],
                    color, outline=6, smooth=2, tex=0.16, shade=(1.05, 0.85))
    return f


def walrus(color=(170, 166, 160)):
    def f(c, cx, cy, rx, ry, spec, expr):
        my = cy + ry * 0.32
        c.shape([(cx, my - 16), (cx - 40, my - 14), (cx - 86, my + 14), (cx - 76, my + 40), (cx - 30, my + 22), (cx, my + 18), (cx + 30, my + 22), (cx + 76, my + 40), (cx + 86, my + 14), (cx + 40, my - 14)],
                color, outline=5, smooth=1, tex=0.15)
    return f


def kepi(color=(86, 100, 70), band=(170, 40, 40)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.62
        c.shape([(cx - rx * 0.86, top + 18), (cx - rx * 0.76, top - ry * 0.62), (cx + rx * 0.76, top - ry * 0.68), (cx + rx * 0.86, top + 12)], color, outline=6, tex=0.06, shade=(1.12, 0.85))
        c.shape([(cx - rx * 0.88, top - 4), (cx + rx * 0.88, top - 10), (cx + rx * 0.88, top + 14), (cx - rx * 0.88, top + 18)], band, outline=4, tex=0.03)
        c.shape([(cx - rx * 0.9, top + 14), (cx + rx * 0.9, top + 8), (cx + rx * 0.6, top + 42), (cx - rx * 0.6, top + 46)], (30, 30, 30), outline=5, smooth=1, tex=0.02)
        c.ellipse(cx, top - ry * 0.3, 16, 16, (230, 190, 70), outline=3, tex=0)
    return f


def cloche(color=(150, 60, 90)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.5
        c.shape([(cx - rx * 1.12, top + 30), (cx - rx * 1.0, top - ry * 0.55), (cx, top - ry * 0.75), (cx + rx * 1.0, top - ry * 0.55), (cx + rx * 1.12, top + 30), (cx, top + 10)],
                color, outline=6, smooth=2, tex=0.08, shade=(1.15, 0.85))
        c.ellipse(cx + rx * 0.6, top - 6, 22, 18, (240, 220, 160), outline=4, tex=0)
    return f


def hair_pin(color=(230, 190, 80)):
    def f(c, cx, cy, rx, ry, spec, expr):
        c.ink([(cx - rx * 0.75, cy - ry * 0.75), (cx - rx * 0.4, cy - ry * 0.85)], 6, color=color)
    return f


def with_extras(base, stripes=None, bowtie=None, chain=False, medals=False, sash=None, bands=None):
    """Wrap a body: pinstripes, bow tie, watch chain, medals + sash, prison bands."""
    def f(c, cx, top, bw, bh, spec):
        base(c, cx, top, bw, bh, spec)
        if bands:
            for k in range(1, 7):
                y = top + 30 + k * (bh - 40) / 7
                hw = bw / 2 * (0.96 + 0.1 * k / 7)
                c.ink([(cx - hw + 10, y), (cx + hw - 10, y)], 16, color=bands, wob=0.05)
        if stripes:
            for k in range(-4, 5):
                if abs(k) < 1: continue
                x = cx + k * bw * 0.1
                c.ink([(x, top + 40), (x + k * 3, top + bh - 12)], 2.2, color=stripes, wob=0.05)
        if bowtie:
            c.shape([(cx, top + 22), (cx - 30, top + 6), (cx - 30, top + 40)], bowtie, outline=4, tex=0.02)
            c.shape([(cx, top + 22), (cx + 30, top + 6), (cx + 30, top + 40)], bowtie, outline=4, tex=0.02)
            c.ellipse(cx, top + 22, 9, 9, bowtie, outline=3, tex=0)
        if chain:
            c.ink([(cx - 8, top + bh * 0.55), (cx + bw * 0.18, top + bh * 0.62), (cx + bw * 0.3, top + bh * 0.55)], 4, color=(220, 180, 70), smooth=1)
        if sash:
            c.shape([(cx - bw * 0.42, top + 30), (cx - bw * 0.25, top + 22), (cx + bw * 0.48, top + bh * 0.85), (cx + bw * 0.32, top + bh * 0.92)], sash, outline=4, tex=0.04)
        if medals:
            for k in range(3):
                c.ellipse(cx - bw * 0.25 + k * 26, top + 110, 11, 11, (230, 190, 70), outline=3, tex=0)
                c.rect(cx - bw * 0.25 + k * 26 - 9, top + 80, 18, 18, [(200, 50, 50), (60, 90, 170), (60, 140, 80)][k], outline=2)
    return f


# Artur Alves dos Reis (28): long head, olive skin, slick hair, pencil mustache, fedora, slim pinstripe suit
# ================================================================= Salad Oil Swindle (1963) cast
def cigar():
    def f(c, cx, cy, rx, ry, spec, expr):
        x0, y0 = cx + rx * 0.22, cy + ry * 0.46
        c.shape([(x0, y0 - 9), (x0 + rx * 0.62, y0 - 26), (x0 + rx * 0.64, y0 - 6), (x0, y0 + 11)], (122, 74, 44), outline=5, tex=0.08)
        c.shape([(x0 + rx * 0.58, y0 - 25), (x0 + rx * 0.66, y0 - 27), (x0 + rx * 0.68, y0 - 7), (x0 + rx * 0.6, y0 - 5)], (190, 186, 180), outline=4, tex=0.1)
        c.ellipse(x0 + rx * 0.72, y0 - 70, 16, 22, (236, 236, 236), outline=0, alpha=120)
    return f


def hard_hat(color=(248, 248, 244)):
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.62
        c.shape([(cx - rx * 0.95, top + 14), (cx - rx * 0.82, top - ry * 0.45), (cx, top - ry * 0.62), (cx + rx * 0.82, top - ry * 0.45), (cx + rx * 0.95, top + 14)],
                color, outline=6, smooth=2, tex=0.04, hi=(0.35, 0.3, 0.1))
        c.shape([(cx - rx * 1.12, top + 10), (cx + rx * 1.12, top + 10), (cx + rx * 1.12, top + 32), (cx - rx * 1.12, top + 32)], mix(color, INK, .12), outline=5, tex=0.03)
        c.ink([(cx, top - ry * 0.6), (cx, top + 10)], 5, color=mix(color, INK, .25))
    return f


def thick_glasses(frame=(20, 18, 18)):
    def f(c, cx, cy, rx, ry, spec, expr):
        ey = cy - ry * 0.05
        for s_ in (-1, 1):
            c.rect(cx + s_ * rx * 0.38 - rx * 0.27, ey - ry * 0.2, rx * 0.54, ry * 0.4, (255, 255, 255), outline=11, tex=0, alpha=30, ink=frame)
        c.ink([(cx - rx * 0.11, ey - ry * 0.05), (cx + rx * 0.11, ey - ry * 0.05)], 9, color=frame)
    return f


# Tino De Angelis: short and round, olive skin, receding black hair, cigar, brown double-breasted suit, gold tie
C['tino'] = CharSpec(name='Tino De Angelis', head_shape='round', skin=(226, 186, 150), nose='big', ears=True, head_w=390,
    hair=hair_bald_sides((34, 28, 26)), accessory=combine(cigar()), brow=9,
    body_draw=coat_body(rgb('#6B4A2E'), inner=(250, 246, 236), tie=rgb('#E0B040'), collar=True, flare=0.16),
    body_w=270, body_h=240, leg_len=128, shoe=(40, 28, 22), seed=71)
# Warehouse inspector: long pale head, square glasses, white hard hat, khaki coverall, tall and thin
C['insp'] = CharSpec(name='Inspector', head_shape='long', skin=(250, 230, 214), nose='long', eye=0.9, head_w=330,
    accessory=combine(glasses_square((50, 40, 34)), hard_hat()),
    body_draw=coat_body(rgb('#C8B07C'), inner=(214, 196, 150), buttons=True, collar=True, flare=0.03),
    body_w=175, body_h=290, leg_len=190, shoe=(70, 52, 40), seed=72)
# Banker: square head, grey side part, round glasses, grey mustache, navy suit, red tie, wide
C['banker'] = CharSpec(name='Banker', old=True, head_shape='square', skin=(246, 220, 204), nose='button', head_w=370,
    hair=hair_side_part((176, 172, 168)), accessory=combine(glasses_round((40, 34, 30)), mustache((170, 166, 160))),
    body_draw=coat_body(rgb('#2C3550'), inner=(250, 248, 242), tie=rgb('#B8333A'), vest=rgb('#3A4466'), collar=True, flare=0.12),
    body_w=245, body_h=270, leg_len=160, shoe=(26, 22, 22), seed=73)
# AmEx clerk: egg head, warm brown skin, beehive-ish bob, cat-eye-ish glasses, teal dress
b_, f_ = hair_bob(rgb('#2A1A12'), waves=False)
C['clerk'] = CharSpec(name='AmEx clerk', female=True, skin=(176, 122, 88), eye=1.15, nose='button', head_w=345,
    back_hair=b_, hair=f_, lip=(170, 50, 60), accessory=combine(glasses_square((120, 40, 60)), earrings()),
    body_draw=dress_body(rgb('#2F8C88'), collar=(250, 246, 236), belt=rgb('#1E5E5A'), flare=0.18), body_w=180, body_h=255, leg_len=165, shoe=(60, 30, 30), seed=74)
# Young Warren Buffett (1963, age 33): long egg head, light brown side part, thick black glasses, white shirt, dark thin tie
C['buffett'] = CharSpec(name='Warren Buffett', head_shape='long', skin=(248, 226, 206), nose='long', ears=True, head_w=340,
    hair=hair_side_part(rgb('#7A5A3A')), accessory=thick_glasses(),
    body_draw=coat_body((244, 242, 236), inner=(244, 242, 236), tie=rgb('#23263A'), buttons=False, collar=True, flare=0.03),
    body_w=180, body_h=280, leg_len=180, shoe=(40, 30, 26), seed=75)
# Lenders / brokers: different heads, skin tones, hats
C['lender_a'] = CharSpec(name='Lender (ginger)', head_shape='round', skin=(252, 222, 200), nose='button', head_w=350,
    accessory=combine(mustache(rgb('#B8562C')), fedora((110, 110, 116), (40, 40, 46))),
    body_draw=coat_body(rgb('#7C7C84'), inner=(250, 248, 242), tie=rgb('#3E6E4A'), collar=True, flare=0.08), body_w=215, body_h=260, leg_len=165, seed=76)
C['lender_b'] = CharSpec(name='Lender (glasses)', head_shape='egg', skin=(140, 96, 70), nose='big', head_w=355,
    hair=hair_side_part((24, 20, 18)), accessory=glasses_round((30, 26, 24)),
    body_draw=coat_body(rgb('#3E3A36'), inner=(250, 248, 242), tie=rgb('#C08A2A'), collar=True, flare=0.06), body_w=200, body_h=270, leg_len=170, seed=77)
C['lender_c'] = CharSpec(name='Lender (old)', old=True, head_shape='long', skin=(246, 230, 220), nose='hook', head_w=330,
    hair=hair_bald_sides((214, 210, 204)), accessory=walrus((214, 210, 204)),
    body_draw=coat_body(rgb('#5A4636'), inner=(250, 248, 242), tie=rgb('#6A2A3A'), collar=True, flare=0.1), body_w=210, body_h=255, leg_len=150, seed=78)

C['reis'] = CharSpec(name='Artur Alves dos Reis', head_shape='long', skin=(236, 212, 186), nose='button', head_w=345,
    hair=hair_side_part(rgb('#15100E')), accessory=combine(pencil_mustache(), fedora()),
    body_draw=with_extras(coat_body(rgb('#26304A'), inner=(250, 248, 242), tie=rgb('#B8333A'), collar=True, flare=0.05), stripes=(150, 160, 190)),
    body_w=185, body_h=285, leg_len=185, shoe=(30, 26, 26), seed=51)
C['reis_bare'] = CharSpec(C['reis']); C['reis_bare']['accessory'] = pencil_mustache()  # hat off (office, basement)
C['reis_jail'] = CharSpec(C['reis_bare']); C['reis_jail']['name'] = 'Reis (prison)'
C['reis_jail']['body_draw'] = with_extras(coat_body((236, 232, 220), inner=(236, 232, 220), buttons=False, collar=False, flare=0.04), bands=(40, 40, 50))
# Sir Waterlow (London printer): square head, bald, white whiskers, monocle, long nose, wide grey three-piece
C['waterlow'] = CharSpec(name='Sir Waterlow', old=True, head_shape='square', skin=(250, 226, 214), nose='long', head_w=380,
    hair=hair_bald_sides((240, 238, 232)), accessory=combine(whiskers(), monocle()),
    body_draw=with_extras(coat_body(rgb('#6E6E72'), inner=(250, 248, 242), tie=rgb('#2E3E5C'), vest=rgb('#8A8A8E'), collar=True, flare=0.14), chain=True),
    body_w=250, body_h=265, leg_len=150, shoe=(40, 30, 26), seed=52)
# Press foreman: round head, ginger beard, flat cap, big ears, stocky with a leather apron
C['foreman'] = CharSpec(name='Foreman', head_shape='round', skin=(250, 220, 200), nose='big', ears=True, head_w=370,
    accessory=combine(beard(rgb('#B8562C'), full=True), mustache(rgb('#B8562C')), flat_cap(rgb('#5A4A3C'))),
    body_draw=coat_body(rgb('#7A5236'), inner=(214, 226, 236), buttons=False, collar=False, flare=0.1),
    body_w=240, body_h=255, leg_len=160, shoe=(60, 44, 34), seed=53)
# Bank inspector: egg head, pale, hook nose, round glasses, thin and tall, beige suit, bow tie
C['inspector'] = CharSpec(name='Bank inspector', skin=(252, 238, 228), nose='hook', eye=0.9, head_w=330,
    hair=hair_side_part(rgb('#7A6A5A')), accessory=combine(glasses_round((40, 34, 30)), pencil_mustache((90, 70, 56))),
    body_draw=with_extras(coat_body(rgb('#C9B48C'), inner=(250, 248, 242), collar=True, flare=0.04), bowtie=rgb('#3E5E8C')),
    body_w=170, body_h=285, leg_len=185, shoe=(70, 50, 40), seed=54)
# Teller Rosa: round head, tan skin, dark bob with a pin, big eyes, green visor
b, f = hair_bob(rgb('#1E1412'), waves=True)
C['rosa'] = CharSpec(name='Teller Rosa', female=True, head_shape='round', skin=(220, 178, 140), eye=1.2, nose='button', head_w=350,
    back_hair=b, hair=f, lip=(190, 50, 60), accessory=combine(visor_cap(rgb('#3E8C5A'), rgb('#2C6A44')), earrings(), hair_pin()),
    body_draw=dress_body(rgb('#EDE2C8'), collar=(250, 246, 236), belt=rgb('#3E8C5A'), flare=0.2), body_w=185, body_h=260, leg_len=165, shoe=(90, 50, 40), seed=55)
# General (1926 coup): square head, grey walrus mustache, kepi, broad army uniform, medals, sash
C['general'] = CharSpec(name='General', old=True, head_shape='square', skin=(244, 214, 194), nose='big', head_w=375,
    accessory=combine(walrus(), kepi()),
    body_draw=with_extras(coat_body(rgb('#56663E'), inner=(86, 100, 70), buttons=True, collar=True, flare=0.08), medals=True, sash=rgb('#B83A3A')),
    body_w=240, body_h=280, leg_len=165, shoe=(30, 26, 24), seed=56)
C['soldier'] = CharSpec(name='Soldier', head_shape='egg', skin=(230, 196, 160), nose='button', head_w=330, accessory=kepi(),
    body_draw=coat_body(rgb('#56663E'), inner=(86, 100, 70), collar=True, flare=0.04), body_w=190, body_h=265, leg_len=175, shoe=(30, 26, 24), seed=57)
# Citizens: different heads and skin tones
C['cit_cloche'] = CharSpec(name='Citizen (cloche)', female=True, head_shape='egg', skin=(200, 150, 110), eye=1.1, lip=(170, 50, 70), head_w=340,
    accessory=combine(cloche(), earrings()), body_draw=dress_body(rgb('#4E7A8C'), collar=None, flare=0.18), body_w=180, body_h=255, leg_len=160, shoe=(60, 40, 40), seed=58)
C['cit_cap'] = CharSpec(name='Citizen (cap)', head_shape='round', skin=(244, 210, 180), nose='big', ears=True, head_w=350,
    accessory=combine(flat_cap(rgb('#4A5A6A')), mustache((60, 44, 34))),
    body_draw=coat_body(rgb('#8C6A4A'), inner=(236, 228, 210), vest=rgb('#5A4A3A'), collar=False, flare=0.06), body_w=205, body_h=255, leg_len=165, seed=59)
C['cit_old'] = CharSpec(name='Citizen (old lady)', old=True, female=True, head_shape='long', skin=(250, 236, 226), nose='hook', head_w=330,
    back_hair=hair_bun_old()[0], hair=hair_bun_old()[1], accessory=glasses_round((90, 70, 60)),
    body_draw=dress_body(rgb('#6A4A6A'), collar=(250, 246, 236), cardigan=rgb('#4A3A4A'), flare=0.22), body_w=190, body_h=250, leg_len=150, shoe=(50, 40, 40), seed=60)


# ================================================================= McDonald's Monopoly (1989-2001) cast
def shades(frame=(18, 18, 22)):
    """Dark aviator sunglasses (FBI agent)."""
    def f(c, cx, cy, rx, ry, spec, expr):
        ey = cy - ry * 0.05
        for s_ in (-1, 1):
            x = cx + s_ * rx * 0.36
            c.shape([(x - rx * 0.26, ey - ry * 0.16), (x + rx * 0.26, ey - ry * 0.16), (x + rx * 0.22, ey + ry * 0.12), (x, ey + ry * 0.2), (x - rx * 0.22, ey + ry * 0.12)],
                    (30, 34, 44), outline=6, smooth=1, tex=0.02, hi=(0.3, 0.25, 0.25), ink=frame)
        c.ink([(cx - rx * 0.1, ey - ry * 0.1), (cx + rx * 0.1, ey - ry * 0.1)], 7, color=frame)
    return f


def crew_cut(color):
    def f(c, cx, cy, rx, ry, spec):
        c.shape([(cx - rx * 0.86, cy - ry * 0.38), (cx - rx * 0.7, cy - ry * 0.86), (cx, cy - ry * 1.02), (cx + rx * 0.7, cy - ry * 0.86), (cx + rx * 0.86, cy - ry * 0.38),
                 (cx + rx * 0.7, cy - ry * 0.6), (cx, cy - ry * 0.72), (cx - rx * 0.7, cy - ry * 0.6)], color, outline=5, smooth=1, tex=0.12)
    return f


def ball_cap(color, bill=None, letter=None):
    """Baseball cap worn forward (customer)."""
    def f(c, cx, cy, rx, ry, spec, expr):
        top = cy - ry * 0.55
        c.shape([(cx - rx * 0.92, top + 10), (cx - rx * 0.8, top - ry * 0.4), (cx, top - ry * 0.55), (cx + rx * 0.8, top - ry * 0.4), (cx + rx * 0.92, top + 10)],
                color, outline=6, smooth=2, tex=0.05, hi=(0.35, 0.3, 0.12))
        b = bill or mix(color, INK, .2)
        c.shape([(cx - rx * 0.2, top + 2), (cx + rx * 1.3, top + 4), (cx + rx * 1.25, top + 30), (cx - rx * 0.2, top + 26)], b, outline=5, smooth=1, tex=0.03)
        if letter: c.text(cx - rx * 0.05, top - ry * 0.22, letter, 50, (250, 246, 236))
    return f


def badge_body(base):
    """Security blazer: gold shield badge on the left chest + a name tag on the right."""
    def f(c, cx, top, bw, bh, spec):
        base(c, cx, top, bw, bh, spec)
        x, y = cx - bw * 0.26, top + bh * 0.3
        c.shape([(x - 22, y - 24), (x, y - 32), (x + 22, y - 24), (x + 20, y + 10), (x, y + 30), (x - 20, y + 10)], (236, 192, 70), outline=4, tex=0.03, hi=(0.3, 0.3, 0.3))
        c.ellipse(x, y, 7, 7, (190, 140, 40), outline=2, tex=0)
        c.rect(cx + bw * 0.12, top + bh * 0.26, 64, 22, (250, 248, 240), outline=3, tex=0)
    return f


def hawaiian_body(color, flower=(250, 240, 220)):
    def f(c, cx, top, bw, bh, spec):
        coat_body(color, inner=color, buttons=True, collar=True, flare=0.05)(c, cx, top, bw, bh, spec)
        r = random.Random(4)
        for k in range(9):
            x = cx + r.uniform(-bw * 0.4, bw * 0.4); y = top + r.uniform(40, bh - 30)
            for a in range(5):
                c.ellipse(x + 9 * math.cos(a * 1.26), y + 9 * math.sin(a * 1.26), 6, 6, flower, outline=0, tex=0)
    return f


# Jerry Jacobson (security director, ex-cop): square head, white bald sides, thick grey mustache, navy blazer + gold badge, broad
C['jerry'] = CharSpec(name='Jerry Jacobson', old=True, head_shape='square', skin=(242, 204, 178), nose='big', ears=True, head_w=385,
    hair=hair_bald_sides((236, 234, 230)), accessory=combine(walrus((214, 210, 204))), brow=9,
    body_draw=badge_body(coat_body(rgb('#1F2B4A'), inner=(236, 240, 246), tie=rgb('#7A1E26'), collar=True, flare=0.1)),
    body_w=250, body_h=275, leg_len=165, shoe=(22, 20, 22), seed=91)
# You, the customer: young, round face, brown side part, red ball cap, grey hoodie
C['you'] = CharSpec(name='Customer', head_shape='round', skin=(250, 220, 196), nose='button', head_w=360,
    hair=hair_side_part(rgb('#6A4426')), accessory=ball_cap(rgb('#C8322C')),
    body_draw=hoodie_body(rgb('#8A929E')), body_w=200, body_h=235, leg_len=160, shoe=(240, 240, 240), seed=92)
# Customer 2: blonde ponytail, freckled, denim jacket look
b_, f_ = hair_ponytail(rgb('#E2B65A'))
C['girl'] = CharSpec(name='Customer 2', female=True, head_shape='egg', skin=(252, 226, 206), eye=1.15, head_w=340,
    back_hair=b_, hair=f_, lip=(210, 90, 100), accessory=earrings((240, 236, 226)),
    body_draw=coat_body(rgb('#4A6E9C'), inner=(250, 246, 236), buttons=True, collar=True, flare=0.08), body_w=180, body_h=240, leg_len=160, shoe=(220, 60, 70), seed=93)
# Game executive: long head, black slick hair, thick glasses, charcoal suit, yellow tie
C['exec'] = CharSpec(name='Executive', head_shape='long', skin=(236, 208, 186), nose='long', head_w=335,
    hair=hair_side_part(rgb('#121010')), accessory=thick_glasses(),
    body_draw=coat_body(rgb('#3A3A40'), inner=(250, 248, 242), tie=rgb('#F2C230'), collar=True, flare=0.05), body_w=190, body_h=285, leg_len=180, shoe=(20, 18, 18), seed=94)
# Executive 2: older woman, silver bob, pearls, burgundy suit
b_, f_ = hair_bob((206, 206, 214), waves=False)
C['exec2'] = CharSpec(name='Executive 2', old=True, female=True, head_shape='round', skin=(210, 160, 120), head_w=345,
    back_hair=b_, hair=f_, lip=(180, 60, 80), accessory=combine(pearl_necklace(), glasses_round((150, 110, 60))),
    body_draw=dress_body(rgb('#7A2436'), collar=(250, 246, 236), flare=0.16), body_w=190, body_h=255, leg_len=150, shoe=(60, 30, 36), seed=95)
# FBI agent: square jaw, dark skin, crew cut, aviator sunglasses, black suit, black tie
C['fbi'] = CharSpec(name='FBI agent', head_shape='square', skin=(150, 100, 72), nose='big', head_w=360,
    hair=crew_cut((24, 20, 18)), accessory=shades(),
    body_draw=coat_body(rgb('#1A1A1E'), inner=(250, 250, 250), tie=rgb('#101012'), collar=True, flare=0.06), body_w=215, body_h=280, leg_len=175, shoe=(16, 14, 14), seed=96)
# Friend / buyer: chubby, ginger beard, Hawaiian shirt, flat cap
C['buddy'] = CharSpec(name='Buddy', head_shape='round', skin=(252, 214, 190), nose='big', head_w=380,
    accessory=combine(beard(rgb('#B8562C'), full=True), flat_cap(rgb('#3E5A3A'))),
    body_draw=hawaiian_body(rgb('#2E9C8C')), body_w=265, body_h=235, leg_len=140, shoe=(120, 80, 50), seed=97)
# Mystery caller: same rig, drawn as a black silhouette in the shot (trench coat + fedora)
C['caller'] = CharSpec(name='Caller', head_shape='egg', head_w=340, accessory=fedora((30, 30, 34), (30, 30, 34)),
    body_draw=coat_body(rgb('#2A2A2E'), inner=(40, 40, 44), collar=True, flare=0.18), body_w=210, body_h=300, leg_len=150, seed=98)
