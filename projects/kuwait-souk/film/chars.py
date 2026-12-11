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


b, f = ghutra()
C['trader1'] = CharSpec(name='Trader Fahad', back_hair=b, hair=f, accessory=combine(agal(), mustache((36, 28, 24)), beard((36, 28, 24))),
    body_draw=dishdasha(), body_w=205, body_h=330, leg_len=80, shoe=(120, 84, 56), seed=41)
b, f = ghutra(check=(196, 52, 52))
C['trader2'] = CharSpec(name='Trader Saad', back_hair=b, hair=f, accessory=combine(agal(), mustache((30, 24, 22)), glasses_square((40, 34, 30))),
    body_draw=dishdasha((232, 226, 210)), body_w=215, body_h=325, leg_len=80, shoe=(90, 64, 48), seed=42)
b, f = ghutra()
C['trader3'] = CharSpec(name='Elder Jassim', old=True, back_hair=b, hair=f, accessory=combine(agal(), beard((236, 234, 228), full=True), mustache((236, 234, 228))),
    body_draw=dishdasha(bisht=rgb('#6B4A2E')), body_w=225, body_h=335, leg_len=80, shoe=(70, 50, 40), seed=43)
b, f = ghutra(check=(196, 52, 52))
C['trader4'] = CharSpec(name='Young Bader', back_hair=b, hair=f, accessory=agal(), head_w=340,
    body_draw=dishdasha((214, 224, 232)), body_w=195, body_h=320, leg_len=85, shoe=(140, 96, 60), seed=44)
C['clerk'] = CharSpec(name='Bank clerk', hair=hair_side_part(rgb('#1E1A1A')), accessory=combine(glasses_round((30, 26, 24)), mustache((30, 24, 22))),
    body_draw=coat_body(rgb('#2F4C6E'), inner=(250, 248, 242), tie=rgb('#C9A040'), collar=True, flare=0.05), body_w=200, body_h=250, leg_len=150, seed=45)

# owner: make everyone a touch taller (longer legs, slightly longer robe)
for _n in ('trader1', 'trader2', 'trader3', 'trader4'):
    C[_n]['leg_len'] += 22; C[_n]['body_h'] += 15
for _n in ('clerk', 'vinnie', 'leo'):
    C[_n]['leg_len'] += 18
