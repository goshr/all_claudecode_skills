"""Worlds and props for the Great Diamond Hoax (1872). Painted in code, 1 world px = WR art px."""
import math, random
from props import *

WOOD, WOOD_D, BRASS = (130, 84, 50), (90, 56, 34), (214, 176, 90)
RUBY, SAPH, DIAM = (214, 40, 64), (50, 90, 220), (236, 246, 252)


def gas_lamp(c, x, y):
    c.ink([(x, y), (x, y + 120)], 8, color=(60, 50, 40))
    c.shape([(x - 34, y + 120), (x + 34, y + 120), (x + 24, y + 200), (x - 24, y + 200)], (250, 230, 170), outline=5, tex=0.02)
    c.blob(x, y + 160, 140, 140, (255, 226, 150), alpha=70, blur=50)


# ================================================================= worlds
def w_bank():
    """Bank of California, San Francisco 1872: marble columns, brass teller cages, wood counter, gas lamps, big safe."""
    w, h = 2200, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(226, 212, 186), wains=(120, 80, 54), floor=(150, 110, 80), floor_y=1760)
    for x in range(0, w, 180):
        for y in range(1760, h, 180):
            if (x // 180 + y // 180) % 2: c.rect(x, y, 180, 180, (120, 86, 62), outline=0, tex=0.05)
    c.rect(500, 120, 1200, 130, (52, 40, 30), outline=7, tex=0.05)
    c.text(1100, 168, 'BANK OF CALIFORNIA', 66, (236, 206, 130)); c.text(1100, 226, 'SAN FRANCISCO  1872', 34, (220, 196, 140))
    for x in (130, 1960): column(c, x, 340, 1720, 120, (232, 226, 212))
    # teller cages (brass bars) behind the counter
    for k in range(3):
        x0 = 420 + k * 480
        c.rect(x0, 560, 400, 620, (236, 224, 196), outline=6, tex=0.04)
        c.rect(x0 + 30, 600, 340, 380, (70, 54, 40), outline=5, tex=0.06)
        for i in range(9): c.ink([(x0 + 40 + i * 40, 600), (x0 + 40 + i * 40, 980)], 6, color=BRASS)
        c.ellipse(x0 + 200, 1080, 60, 40, (90, 60, 40), outline=4, tex=0.04)
    # wall clock
    gas_lamp(c, 330, 360); gas_lamp(c, 1870, 360)
    c.ellipse(1100, 420, 90, 90, (250, 244, 226), outline=7, tex=0.02)
    c.ink([(1100, 420), (1100, 360)], 7); c.ink([(1100, 420), (1146, 440)], 6)
    # counter
    c.rect(-20, 1240, w + 40, 50, (190, 150, 100), outline=7, tex=0.06, shade=(1.1, .85))
    c.rect(-20, 1290, w + 40, 470, WOOD, outline=7, tex=0.08, shade=(1.08, .8))
    for x in range(60, w, 300): c.rect(x, 1340, 240, 360, WOOD_D, outline=5, tex=0.08)
    return c.final(), WR


def w_street():
    """San Francisco street 1872: wooden false-front buildings, boardwalk, dirt road, sepia sky, hills."""
    w, h = 2400, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1100, top=(200, 170, 130), bot=(246, 220, 176))
    c.shape([(0, 1000), (300, 820), (700, 900), (1100, 780), (1600, 880), (2000, 800), (w, 900), (w, 1300), (0, 1300)], (170, 150, 110), outline=4, tex=0.08)
    cols = [(176, 120, 80), (150, 104, 72), (196, 160, 110), (130, 96, 70), (186, 140, 96)]
    signs = ['ASSAY OFFICE', 'BANK', 'HOTEL', 'GENERAL STORE', 'SALOON']
    for k in range(5):
        x0 = k * 480 + 10; top = 520 + (k % 2) * 80
        c.rect(x0, top, 460, 1340 - top, cols[k], outline=7, tex=0.1, shade=(1.08, .82))
        c.rect(x0 + 30, top + 40, 400, 90, (240, 226, 196), outline=5, tex=0.04)
        c.text(x0 + 230, top + 86, signs[k], 44, (70, 40, 30))
        for j in range(2): window(c, x0 + 60 + j * 200, top + 200, 140, 200, glass=(120, 140, 150), frame=(236, 226, 206))
        c.rect(x0 + 170, 1100, 120, 240, (80, 54, 36), outline=6, tex=0.08)
    c.rect(-10, 1340, w + 20, 60, (150, 110, 70), outline=6, tex=0.1)            # boardwalk
    for x in range(0, w, 70): c.ink([(x, 1342), (x, 1398)], 3, color=(110, 80, 50))
    c.shape([(0, 1400), (w, 1400), (w, h), (0, h)], (196, 164, 120), outline=4, tex=0.14, shade=(1.05, .85))  # dirt road
    for i in range(40):
        r = random.Random(i); x, y = r.uniform(0, w), r.uniform(1500, h)
        c.ink([(x, y), (x + r.uniform(40, 120), y + r.uniform(-6, 6))], 3, color=(170, 136, 96))
    for x in (480, 1440): gas_lamp(c, x, 1000)
    return c.final(), WR


def w_desk():
    """Close-up: bank desk top, green leather, brass lamp, ledger, ink pot (camera looks down at it)."""
    w, h = 1600, 2400
    c = Canvas(w, h, WR)
    c.rect(-10, -10, w + 20, h + 20, (60, 40, 28), outline=0, tex=0.1)
    c.rect(60, 260, w - 120, h - 520, (52, 96, 70), outline=10, tex=0.12, shade=(1.08, .82))
    c.rect(90, 290, w - 180, h - 580, (60, 110, 80), outline=0, tex=0.12)
    c.rect(150, 420, 420, 300, (236, 226, 200), outline=6, tex=0.05)                # ledger
    for i in range(8): c.ink([(180, 460 + i * 30), (540, 460 + i * 30)], 2, color=(150, 140, 120))
    c.ellipse(1300, 520, 80, 80, (30, 30, 40), outline=6, tex=0.03)                  # ink pot
    c.ink([(1330, 480), (1420, 360)], 6, color=(240, 236, 226))                       # quill
    c.blob(800, 1200, 600, 700, (255, 236, 180), alpha=50, blur=120)
    return c.final(), WR


def w_tiffany():
    """New York jewelry shop 1872: dark wood, glass display cases, gold sign, green lamp, velvet tray on the counter."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(64, 50, 46), wains=(90, 56, 38), floor=(110, 74, 50), floor_y=1760)
    c.rect(360, 120, 1280, 150, (24, 22, 24), outline=7, tex=0.04)
    c.text(1000, 175, 'TIFFANY & CO.', 76, (236, 206, 120)); c.text(1000, 240, 'JEWELERS  ·  NEW YORK', 32, (220, 196, 140))
    for k in range(4):   # wall cases with glittering trays
        x0 = 120 + k * 460
        c.rect(x0, 380, 380, 640, (40, 30, 26), outline=7, tex=0.05)
        c.rect(x0 + 24, 404, 332, 592, (190, 210, 214), outline=4, tex=0.02)
        for j in range(3):
            c.rect(x0 + 50, 470 + j * 180, 280, 90, (120, 30, 50), outline=4, tex=0.08)
            for g in range(5): c.ellipse(x0 + 80 + g * 55, 515 + j * 180, 10, 10, (250, 246, 220), outline=2, tex=0)
    c.blob(1000, 600, 900, 500, (255, 230, 170), alpha=40, blur=100)
    c.rect(-20, 1240, w + 40, 50, (200, 214, 220), outline=6, tex=0.02)            # glass counter top
    c.rect(-20, 1290, w + 40, 470, (70, 44, 30), outline=7, tex=0.08, shade=(1.08, .8))
    for x in range(40, w, 330): c.rect(x, 1330, 280, 380, (40, 28, 22), outline=5, tex=0.06)
    return c.final(), WR


def w_mesa():
    """The secret field out West: high desert mesa, red rock, sagebrush, blue sky, a tent and a little flag."""
    w, h = 2600, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(100, 160, 220), bot=(240, 222, 190))
    cloud(c, 500, 300, 1.2); cloud(c, 1800, 420, 0.9)
    c.shape([(0, 1100), (300, 900), (420, 760), (760, 760), (900, 960), (1400, 980), (1600, 700), (2100, 700), (2240, 980), (w, 1000), (w, 1400), (0, 1400)],
            (196, 110, 70), outline=6, tex=0.1, shade=(1.1, .8))
    for y in (820, 900): c.ink([(440, y), (740, y)], 3, color=(160, 84, 50)); c.ink([(1620, y - 60), (2080, y - 60)], 3, color=(160, 84, 50))
    c.shape([(0, 1300), (w, 1260), (w, h), (0, h)], (214, 178, 120), outline=5, tex=0.14, shade=(1.05, .85))
    for i in range(26):
        r = random.Random(i + 7); x, y = r.uniform(40, w - 40), r.uniform(1380, h - 60)
        bush(c, x, y, w=r.uniform(90, 160), col=(140, 150, 100), seed=i)
    for i in range(30):   # ant hills / gravel
        r = random.Random(i + 70); x, y = r.uniform(0, w), r.uniform(1400, h)
        c.ellipse(x, y, r.uniform(20, 40), r.uniform(8, 14), (186, 150, 100), outline=3, tex=0.1)
    c.shape([(2120, 1340), (2300, 1120), (2480, 1340)], (236, 226, 200), outline=6, tex=0.06)   # tent
    c.ink([(2300, 1120), (2300, 1000)], 5); c.shape([(2300, 1000), (2390, 1030), (2300, 1060)], (200, 50, 50), outline=4, tex=0)
    return c.final(), WR


def w_trench():
    """Cutaway of the mesa ground: a 10-foot trench, layered soil, nothing inside."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 700, top=(100, 160, 220), bot=(240, 222, 190))
    c.shape([(0, 700), (w, 680), (w, h), (0, h)], (196, 150, 100), outline=6, tex=0.12)
    for k, col in enumerate(((176, 128, 84), (160, 112, 72), (140, 98, 64), (120, 84, 56))):
        y = 900 + k * 400
        c.shape([(0, y), (w, y - 20), (w, y + 400), (0, y + 400)], col, outline=0, tex=0.14)
        for i in range(14):
            r = random.Random(k * 31 + i); c.ellipse(r.uniform(0, w), r.uniform(y + 40, y + 360), r.uniform(10, 30), r.uniform(8, 18), mix(col, (90, 70, 50), .4), outline=3, tex=0.1)
    c.shape([(560, 690), (1440, 690), (1360, 2300), (640, 2300)], (70, 50, 36), outline=8, tex=0.16, shade=(1.0, .7))  # the trench
    c.shape([(380, 700), (560, 640), (560, 700)], (200, 160, 110), outline=5, tex=0.1)
    c.shape([(1440, 700), (1440, 630), (1640, 700)], (200, 160, 110), outline=5, tex=0.1)   # dirt piles
    return c.final(), WR


def w_london():
    """London gem dealer's back room: brick, foggy window with a clock tower, scales, sacks of rough stones."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(150, 84, 66), wains=(70, 54, 46), floor=(96, 78, 64), floor_y=1760)
    for y in range(60, 1240, 60):
        for x in range(-60 + (y // 60 % 2) * 60, w, 120): c.rect(x, y, 116, 56, (160, 92, 72), outline=3, tex=0.1)
    window(c, 1200, 300, 620, 700, glass=(190, 196, 196), frame=(70, 60, 54))
    c.rect(1460, 420, 110, 560, (120, 120, 120), outline=5, tex=0.05)                    # clock tower in the fog
    c.ellipse(1515, 520, 44, 44, (236, 230, 200), outline=4, tex=0)
    c.blob(1510, 700, 400, 400, (230, 230, 226), alpha=110, blur=60)
    c.rect(220, 260, 640, 120, (40, 34, 30), outline=6, tex=0.05)
    c.text(540, 320, 'GEM DEALER · LONDON', 44, (236, 206, 130))
    c.rect(-20, 1240, w + 40, 50, (110, 80, 56), outline=7, tex=0.06)
    c.rect(-20, 1290, w + 40, 470, (80, 56, 40), outline=7, tex=0.08, shade=(1.08, .8))
    return c.final(), WR


WORLDS.update(bank=w_bank, street=w_street, desk=w_desk, tiffany=w_tiffany, mesa=w_mesa, trench=w_trench, london=w_london)


# ================================================================= props (sprites, 2 px per unit)
def gem(c, x, y, r, col, kind='diamond'):
    if kind == 'diamond':
        pts = [(x - r, y - r * 0.3), (x - r * 0.5, y - r * 0.8), (x + r * 0.5, y - r * 0.8), (x + r, y - r * 0.3), (x, y + r)]
    else:   # cabochon-ish oval stone with facets
        pts = [(x - r, y), (x - r * 0.6, y - r * 0.8), (x + r * 0.6, y - r * 0.8), (x + r, y), (x + r * 0.6, y + r * 0.8), (x - r * 0.6, y + r * 0.8)]
    c.shape(pts, col, outline=max(3, r * 0.12), tex=0, shade=(1.25, .7), hi=(0.35, 0.3, 0.25))
    c.ink([(x - r * 0.5, y - r * 0.8), (x - r * 0.2, y - r * 0.3), (x + r * 0.2, y - r * 0.3), (x + r * 0.5, y - r * 0.8)], max(2, r * 0.06), color=mix(col, (255, 255, 255), .5))
    c.ellipse(x - r * 0.35, y - r * 0.45, r * 0.16, r * 0.1, (255, 255, 255), outline=0, tex=0)


def s_gem(kind):
    col = dict(diamond=DIAM, ruby=RUBY, sapphire=SAPH)[kind]
    return sp(140, 140, lambda c: (c.blob(70, 70, 60, 60, mix(col, (255, 255, 255), .4), alpha=90, blur=16), gem(c, 70, 72, 46, col, 'diamond' if kind == 'diamond' else 'oval')))


def s_gem_pile():
    def f(c):
        r = random.Random(5)
        for i in range(26):
            k = ('diamond', 'ruby', 'sapphire')[i % 3]
            col = dict(diamond=DIAM, ruby=RUBY, sapphire=SAPH)[k]
            x = 200 + r.uniform(-150, 150) * (1 - i / 40); y = 210 - i * 4 + r.uniform(-30, 30)
            gem(c, x, y, r.uniform(22, 32), col, 'diamond' if k == 'diamond' else 'oval')
    return sp(400, 300, f)


def s_bag(open_=False):
    """Leather drawstring bag (Arnold's)."""
    def f(c):
        c.shape([(70, 150), (40, 260), (90, 330), (250, 330), (300, 260), (270, 150), (220, 120), (120, 120)], (120, 74, 44), outline=7, smooth=2, tex=0.14, shade=(1.12, .78))
        if open_:
            c.ellipse(170, 130, 96, 30, (40, 26, 18), outline=6, tex=0.05)
            for i, (dx, col) in enumerate(((-40, DIAM), (0, RUBY), (40, SAPH), (-15, DIAM), (20, RUBY))):
                gem(c, 170 + dx, 118 - (i // 3) * 18, 18, col, 'diamond' if col == DIAM else 'oval')
        else:
            c.shape([(120, 124), (220, 124), (240, 60), (100, 60)], (120, 74, 44), outline=6, smooth=1, tex=0.14)
            c.ink([(110, 124), (230, 124)], 9, color=(70, 44, 26))
            c.ink([(230, 124), (262, 168)], 5, color=(70, 44, 26)); c.ellipse(266, 174, 9, 9, (200, 170, 100), outline=3, tex=0)
        c.ink([(90, 200), (110, 290)], 3, color=(90, 56, 34)); c.ink([(250, 200), (232, 290)], 3, color=(90, 56, 34))
    return sp(340, 360, f)


def s_loupe():
    def f(c):
        c.rect(40, 50, 70, 40, (40, 36, 34), outline=5, tex=0.05)
        c.ellipse(140, 70, 52, 52, (200, 226, 240), outline=10, tex=0, hi=(0.35, 0.3, 0.2))
    return sp(210, 140, f)


def s_hammer():
    """Geologist's rock hammer: handle down from the grip point at the top third."""
    def f(c):
        c.ink([(120, 60), (120, 330)], 22, color=(150, 104, 60))
        c.shape([(40, 30), (200, 40), (210, 80), (60, 76)], (120, 124, 130), outline=6, tex=0.04, shade=(1.2, .75))
        c.shape([(200, 40), (250, 64), (210, 80)], (100, 104, 110), outline=5, tex=0.02)
    return sp(270, 350, f)


def s_shovel():
    def f(c):
        c.ink([(100, 20), (100, 430)], 18, color=(150, 104, 60))
        c.rect(70, 10, 60, 24, (150, 104, 60), outline=5, tex=0.05)
        c.shape([(50, 420), (150, 420), (150, 520), (100, 570), (50, 520)], (130, 134, 140), outline=6, tex=0.04, shade=(1.2, .75))
    return sp(200, 590, f)


def s_spire():
    """The thin rock spire with a diamond perched on top (nature cannot do that)."""
    def f(c):
        c.shape([(120, 470), (150, 260), (140, 140), (165, 70), (190, 140), (182, 260), (220, 470)], (176, 100, 66), outline=7, tex=0.14, shade=(1.15, .75), smooth=1)
        c.blob(165, 50, 40, 40, (220, 240, 255), alpha=140, blur=12)
        gem(c, 165, 46, 26, DIAM, 'diamond')
    return sp(340, 490, f)


def s_cash(amt=''):
    """Stack of 1870s greenbacks with a paper band."""
    def f(c):
        for k in range(5):
            c.rect(30, 120 - k * 16, 260, 70, (150, 186, 130), outline=5, tex=0.06)
        c.rect(30, 56, 260, 70, (170, 206, 150), outline=5, tex=0.05)
        c.ellipse(160, 91, 26, 22, (120, 160, 110), outline=4, tex=0)
        c.rect(140, 50, 40, 82, (236, 226, 200), outline=4, tex=0.02)
        if amt: c.text(160, 230, amt, 44, (40, 80, 40))
    return sp(320, 260 if amt else 210, f)


def s_moneysack():
    def f(c):
        c.shape([(60, 120), (40, 230), (90, 290), (230, 290), (280, 230), (260, 120), (200, 90), (120, 90)], (220, 206, 170), outline=7, smooth=2, tex=0.1, shade=(1.1, .8))
        c.shape([(110, 96), (210, 96), (230, 40), (90, 40)], (220, 206, 170), outline=6, smooth=1, tex=0.1)
        c.ink([(100, 96), (220, 96)], 9, color=(120, 90, 50))
        c.text(160, 200, '$', 120, (60, 110, 60))
    return sp(320, 320, f)


def s_scale():
    def f(c):
        c.rect(140, 300, 40, 140, BRASS, outline=5, tex=0.05); c.rect(80, 430, 160, 30, BRASS, outline=5, tex=0.05)
        c.ink([(30, 300), (290, 300)], 9, color=BRASS)
        for x in (50, 270):
            c.ink([(x, 300), (x - 30, 380)], 3); c.ink([(x, 300), (x + 30, 380)], 3)
            c.ellipse(x, 384, 50, 14, BRASS, outline=5, tex=0.04)
    return sp(320, 470, f)


def s_bubble(text, w=620, size=62):
    def f(c):
        c.ellipse(w / 2, 110, w / 2 - 20, 92, (252, 250, 244), outline=8, tex=0)
        c.shape([(w * 0.3, 180), (w * 0.22, 250), (w * 0.42, 190)], (252, 250, 244), outline=0, tex=0)
        c.text(w / 2, 112, text, size, (40, 30, 26))
    return sp(w, 260, f)


def s_map():
    """Inset: the American West with a red X on a secret spot."""
    def f(c):
        c.rect(10, 10, 480, 380, (236, 222, 190), outline=8, tex=0.1)
        c.shape([(60, 60), (300, 50), (440, 80), (450, 330), (240, 350), (70, 320), (40, 200)], (214, 190, 140), outline=5, tex=0.12, smooth=1)
        c.text(250, 110, 'THE WEST', 36, (110, 70, 40))
        for i in range(5): c.shape([(120 + i * 60, 230), (150 + i * 60, 170), (180 + i * 60, 230)], (170, 120, 80), outline=3, tex=0.05)
        c.ink([(300, 250), (350, 300)], 14, color=(210, 40, 40)); c.ink([(350, 250), (300, 300)], 14, color=(210, 40, 40))
        c.text(250, 360, '???', 40, (210, 40, 40))
    return sp(500, 400, f)


def s_rewind():
    def f(c):
        for x in (20, 120):
            c.shape([(x + 90, 20), (x + 90, 140), (x, 80)], (250, 250, 250), outline=6, tex=0)
    return sp(240, 160, f)


def s_ruler():
    """10 FT measuring pole."""
    def f(c):
        c.rect(20, 20, 60, 860, (240, 210, 80), outline=6, tex=0.04)
        for i in range(11):
            c.ink([(20, 20 + i * 86), (60 if i % 5 else 80, 20 + i * 86)], 4)
        c.text(50, 450, '10 FT', 34, (40, 30, 20), angle=90)
    return sp(100, 900, f)


def s_pricetag(text):
    def f(c):
        c.shape([(60, 20), (400, 20), (400, 160), (60, 160), (10, 90)], (250, 240, 210), outline=7, tex=0.04)
        c.ellipse(52, 90, 12, 12, (60, 50, 40), outline=3, tex=0)
        c.text(230, 92, text, 64, (40, 90, 40))
    return sp(420, 180, f)
