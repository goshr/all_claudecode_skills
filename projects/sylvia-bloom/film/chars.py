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
