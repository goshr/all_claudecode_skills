"""Worlds and props for the McDonald's Monopoly scam (1989-2001). Painted in code, 1 world px = WR art px."""
import json, math, os, random
from props import *

HERE = os.path.dirname(__file__)
RED_M, YEL_M = (200, 40, 36), (250, 196, 40)


# ================================================================= worlds
def tiles(c, x0, y0, x1, y1, s, a, b):
    for x in range(x0, x1, s):
        for y in range(y0, y1, s):
            c.rect(x, y, s, s, a if (x // s + y // s) % 2 else b, outline=2, tex=0.05)


def w_restaurant():
    """Fast-food restaurant: red/cream walls, menu board, game poster, counter, red-white floor."""
    w, h = 2200, 2600
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, 1720), (0, 1720)], (246, 236, 214), outline=0, tex=0.05, shade=(1.06, .9))
    c.rect(-10, 1080, w + 20, 640, RED_M, outline=6, tex=0.06, shade=(1.05, .85))
    c.rect(-10, 1050, w + 20, 40, YEL_M, outline=5, tex=0.03)
    # menu board
    c.rect(300, 120, 1600, 420, (36, 34, 38), outline=8, tex=0.05)
    for k, (item, price) in enumerate((('BURGER', '0.89'), ('FRIES', '0.79'), ('SHAKE', '1.09'), ('SODA', '0.69'))):
        x = 420 + (k % 2) * 760; y = 230 + (k // 2) * 160
        c.text(x, y, item, 56, (250, 236, 200), anchor='lm'); c.text(x + 600, y, price, 56, YEL_M, anchor='rm')
    # game poster (left) and window (right)
    c.rect(120, 640, 480, 380, (250, 246, 236), outline=7, tex=0.03)
    c.rect(140, 660, 440, 90, (200, 40, 36), outline=4, tex=0.02)
    c.text(360, 706, 'MONOPOLY GAME', 50, (250, 246, 236))
    c.rect(220, 780, 280, 150, (30, 60, 140), outline=5, tex=0.03)
    c.text(360, 830, 'WIN', 44, (250, 246, 236)); c.text(360, 890, '$1,000,000', 40, YEL_M)
    c.text(360, 980, 'PEEL & PLAY!', 34, RED_M)
    window(c, 1560, 640, 520, 360, glass=(190, 220, 236))
    c.shape([(1560, 900), (1700, 860), (1900, 880), (2080, 850), (2080, 1000), (1560, 1000)], (120, 170, 110), outline=3, tex=0.05)
    # counter
    c.rect(-20, 1440, w + 40, 60, (210, 200, 190), outline=7, tex=0.05, shade=(1.1, .85))
    c.rect(-20, 1500, w + 40, 220, (230, 60, 50), outline=7, tex=0.06, shade=(1.08, .82))
    for x in range(60, w, 280): c.ink([(x, 1510), (x, 1712)], 4, color=(180, 40, 36))
    c.rect(1500, 1300, 200, 140, (60, 64, 70), outline=6, tex=0.04)  # register
    c.rect(1520, 1316, 160, 60, (120, 200, 150), outline=4, tex=0)
    tiles(c, 0, 1720, w, h, 130, (236, 232, 224), (196, 52, 46))
    return c.final(), WR


def w_secure():
    """Secure packing room: concrete wall, steel cage, camera, warning sign, steel table."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, 1700), (0, 1700)], (150, 154, 160), outline=0, tex=0.1, shade=(1.08, .86))
    for y in range(140, 1700, 220): c.ink([(0, y), (w, y)], 2.4, color=(128, 132, 138))
    for k in range(9):  # cage mesh, right side
        x = 1280 + k * 90
        c.ink([(x, 260), (x, 1700)], 5, color=(90, 94, 100))
    for y in range(260, 1700, 90): c.ink([(1280, y), (w, y)], 3, color=(110, 114, 120))
    c.rect(1270, 240, 740, 30, (80, 84, 90), outline=5)
    c.rect(250, 300, 720, 230, (250, 210, 40), outline=7, tex=0.03)
    c.text(610, 380, 'AUTHORIZED', 74, INK); c.text(610, 470, 'PERSONNEL ONLY', 54, INK)
    c.rect(120, 140, 130, 70, (220, 220, 226), outline=5, tex=0.03)  # security camera
    c.shape([(250, 160), (330, 150), (330, 200), (250, 196)], (60, 60, 66), outline=4)
    c.ellipse(140, 200, 10, 10, (230, 50, 40), outline=2, tex=0)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (110, 112, 116), outline=4, tex=0.12, shade=(1.05, .85))
    for k in range(-2, 20):  # yellow/black hazard stripe on the floor
        x = k * 120
        c.shape([(x, 1720), (x + 60, 1720), (x + 120, 1790), (x + 60, 1790)], (240, 200, 40), outline=0, tex=0.03)
    return c.final(), WR


def w_hq():
    """Corporate office (game-promotion company): wood panels, city window, SECURITY door."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(206, 196, 176), wains=(120, 84, 56), floor=(110, 96, 90), floor_y=1700)
    window(c, 180, 300, 720, 720, glass=(170, 200, 226))
    r = random.Random(21)
    for x in range(200, 880, 90):  # Chicago skyline in the window
        bh = r.randint(160, 520)
        c.rect(x, 1010 - bh, 80, bh, r.choice([(120, 136, 160), (140, 150, 170), (100, 116, 140)]), outline=3, tex=0.03)
    c.rect(1180, 520, 560, 1180, (150, 110, 74), outline=8, tex=0.07)  # door with frosted glass
    c.rect(1250, 600, 420, 380, (214, 226, 232), outline=5, tex=0.02)
    c.text(1460, 740, 'SECURITY', 60, (40, 50, 70)); c.text(1460, 820, 'DIRECTOR', 44, (40, 50, 70))
    c.ellipse(1690, 1150, 20, 20, (220, 190, 90), outline=4)
    frame_pic(c, 980, 360, 160, 200, kind='landscape')
    return c.final(), WR


def w_usmap():
    """Night-blue backdrop with the real contiguous-US outline (Natural Earth lowres)."""
    w, h = 1600, 2400
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (22, 34, 64), outline=0, tex=0.05, shade=(1.15, .8))
    for x in range(0, w, 100): c.ink([(x, 0), (x, h)], 1.4, color=(36, 52, 90), wob=0)
    for y in range(0, h, 100): c.ink([(0, y), (w, y)], 1.4, color=(36, 52, 90), wob=0)
    for poly in json.load(open(os.path.join(HERE, 'usa.json'))):
        c.shape([US(x, y) for x, y in poly], (64, 110, 160), outline=6, tex=0.06, shade=(1.1, .85), ink=(200, 220, 240))
    return c.final(), WR


def US(lon, lat):
    """lon/lat -> usmap world px (simple equirectangular, squeezed to fit the 9:16 frame)."""
    x = 100 + (lon + 125) / 59 * 1400
    y = 1300 - (lat - 24.5) / 25 * 760
    return x, y


def w_airport():
    """Airport terminal: big windows with a jet, departure board, seats, RESTROOMS door on the right."""
    w, h = 2400, 2600
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, 1700), (0, 1700)], (214, 216, 220), outline=0, tex=0.05, shade=(1.08, .88))
    c.rect(-10, 260, 1500, 1000, (150, 190, 220), outline=8, tex=0.03, shade=(1.15, .9))  # window wall
    for x in range(0, 1500, 250): c.ink([(x, 260), (x, 1260)], 10, color=(90, 96, 104))
    c.shape([(0, 1050), (1500, 1050), (1500, 1260), (0, 1260)], (120, 120, 126), outline=3, tex=0.05)  # tarmac
    c.shape([(200, 900), (900, 880), (1100, 910), (1080, 960), (230, 975), (160, 940)], (246, 246, 250), outline=6, smooth=1, tex=0.03)  # jet
    c.shape([(560, 930), (760, 1040), (840, 1040), (700, 930)], (220, 222, 230), outline=5, tex=0.02)
    c.shape([(220, 920), (170, 780), (240, 780), (320, 920)], (200, 40, 50), outline=5, tex=0.03)
    for k in range(8): c.ellipse(420 + k * 60, 915, 12, 10, (60, 90, 130), outline=2, tex=0)
    c.rect(1580, 300, 760, 520, (30, 32, 38), outline=8, tex=0.04)  # departures board
    c.text(1960, 360, 'DEPARTURES', 52, YEL_M)
    for k, (city, st) in enumerate((('CHICAGO', 'ON TIME'), ('ATLANTA', 'BOARDING'), ('DALLAS', 'ON TIME'), ('ORLANDO', 'DELAYED'))):
        c.text(1620, 450 + k * 90, city, 42, (236, 236, 230), anchor='lm'); c.text(2300, 450 + k * 90, st, 36, (120, 220, 140) if st != 'DELAYED' else (240, 90, 80), anchor='rm')
    c.rect(1700, 940, 520, 760, (180, 184, 192), outline=8, tex=0.05)  # restroom doorway
    c.rect(1600, 860, 720, 90, (40, 90, 160), outline=6, tex=0.03)
    c.text(1960, 906, 'RESTROOMS', 56, (250, 250, 250))
    for x in (120, 520, 920):  # seats
        for k in range(3): c.rect(x + k * 110, 1580, 100, 120, (70, 90, 130), outline=5, tex=0.05)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (196, 190, 180), outline=4, tex=0.08, shade=(1.08, .86))
    for x in range(0, w, 240): c.ink([(x, 1700), (x - 300, h)], 3, color=(170, 164, 156))
    return c.final(), WR


def w_lot():
    """Diner parking lot at dusk: a 90s sedan, lamp post, diner wall."""
    w, h = 2200, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(60, 60, 120), bot=(236, 150, 110))
    c.rect(1100, 700, 1200, 1000, (170, 120, 90), outline=7, tex=0.08, shade=(1.08, .85))  # diner wall
    c.rect(1200, 800, 900, 140, (40, 160, 170), outline=6, tex=0.04)
    c.text(1650, 870, 'DINER', 90, (250, 240, 200))
    for x in (1240, 1560, 1880): window(c, x, 1040, 220, 200, glow=True)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (80, 80, 88), outline=4, tex=0.1, shade=(1.05, .85))
    for x in range(100, w, 500): c.ink([(x, 1900), (x + 120, 2500)], 10, color=(236, 230, 210))
    car(c, 80, 1720, col=(120, 140, 170))
    street_lamp(c, 900, 1720, h=900)
    return c.final(), WR


def w_stage():
    """Prize stage: red curtains, spotlight, a dark floor."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (34, 20, 30), outline=0, tex=0.05)
    for k in range(10):
        x = k * 210
        c.shape([(x, 0), (x + 210, 0), (x + 190, 1720), (x + 20, 1720)], (150 + 20 * (k % 2), 26, 40), outline=4, tex=0.08, shade=(1.2, .7), gradient_dir=(1, 0))
    c.shape([(700, 0), (1300, 0), (1700, 1720), (300, 1720)], (255, 240, 200), outline=0, tex=0, alpha=50)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (90, 60, 50), outline=5, tex=0.08, shade=(1.05, .8))
    for x in range(0, w, 160): c.ink([(x, 1700), (x, h)], 2.4, color=(70, 46, 38))
    return c.final(), WR


def w_booth():
    """Night street with a payphone booth (the mystery caller)."""
    w, h = 1800, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1500, top=(14, 18, 40), bot=(40, 46, 80))
    r = random.Random(4)
    for x in range(-40, w, 220):
        bh = r.randint(500, 1100)
        c.rect(x, 1500 - bh, 200, bh, (30, 34, 56), outline=4, tex=0.05)
        for yy in range(1500 - bh + 60, 1450, 110):
            for xx in (x + 30, x + 110):
                if r.random() < 0.4: c.rect(xx, yy, 50, 60, (250, 214, 120), outline=0, tex=0)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (40, 40, 50), outline=4, tex=0.1)
    c.rect(560, 560, 700, 1160, (60, 90, 140), outline=10, tex=0.05)  # booth frame
    c.rect(600, 700, 620, 990, (110, 140, 160), outline=6, tex=0.02, alpha=110)
    c.rect(560, 560, 700, 120, (200, 40, 40), outline=8, tex=0.04)
    c.text(910, 620, 'PHONE', 70, (250, 246, 236))
    c.blob(910, 900, 360, 400, (255, 230, 160), alpha=60, blur=60)
    return c.final(), WR


def w_fbi():
    """FBI field office: blue-grey wall, star emblem, filing cabinets, blinds."""
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(170, 182, 196), wains=(80, 90, 104), floor=(96, 100, 108), floor_y=1700)
    c.ellipse(1000, 560, 260, 260, (40, 60, 110), outline=9, tex=0.04)
    c.ellipse(1000, 560, 200, 200, (60, 90, 150), outline=5, tex=0.03)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = 120 if k % 2 == 0 else 50
        pts.append((1000 + rr * math.cos(a), 560 + rr * math.sin(a)))
    c.shape(pts, (240, 200, 70), outline=4, tex=0.02)
    c.text(1000, 880, 'F . B . I .', 90, (30, 40, 70))
    for x in (120, 1640):  # cabinets
        c.rect(x, 1000, 240, 700, (110, 116, 124), outline=6, tex=0.06)
        for k in range(4): c.rect(x + 20, 1030 + k * 165, 200, 140, (126, 132, 140), outline=3); c.ellipse(x + 120, 1080 + k * 165, 20, 7, (200, 200, 190), outline=2)
    for y in range(300, 880, 38): c.ink([(1500, y), (1880, y)], 9, color=(220, 220, 210))  # blinds
    c.rect(1490, 290, 400, 600, (0, 0, 0), outline=7, tex=0, alpha=0)
    return c.final(), WR


WORLDS.update(restaurant=w_restaurant, secure=w_secure, hq=w_hq, usmap=w_usmap, airport=w_airport, lot=w_lot, stage=w_stage,
              booth=w_booth, fbi=w_fbi, prison=w_prison)


# ================================================================= sprites (sp(w,h): w,h in world px at scale 1)
def s_piece(label='BOARDWALK', prize='$1,000,000', col=(30, 60, 140), w=260):
    """A peel-off game piece: coloured property band, name, prize."""
    def f(c):
        c.rect(10, 10, w - 20, 150, (252, 250, 244), outline=6, tex=0.02, shade=(1.02, .92))
        c.rect(22, 22, w - 44, 46, col, outline=4, tex=0.02)
        c.text(w / 2, 46, label, 26 if len(label) > 8 else 30, (250, 246, 236))
        c.text(w / 2, 110, prize, 34 if len(prize) > 6 else 40, (190, 30, 30))
    return lambda: sp(w, 170, f)


def s_tryagain():
    def f(c):
        c.rect(10, 10, 240, 130, (250, 246, 236), outline=6, tex=0.02)
        c.rect(22, 22, 216, 36, (120, 120, 126), outline=3, tex=0.02)
        c.text(130, 40, 'SORRY!', 24, (250, 250, 250))
        c.text(130, 100, 'TRY AGAIN', 34, (120, 120, 126))
    return sp(260, 150, f)


def s_fries():
    def f(c):
        r = random.Random(3)
        for k in range(11):
            x = 50 + k * 15 + r.uniform(-4, 4)
            c.rect(x, 20 + r.uniform(0, 40), 16, 150, (250, 206, 80), outline=3, tex=0.05)
        c.shape([(30, 110), (230, 110), (210, 300), (50, 300)], (210, 40, 36), outline=6, tex=0.04, shade=(1.15, .85))
        c.shape([(100, 170), (130, 220), (160, 170), (150, 250), (110, 250)], YEL_M, outline=3, tex=0)
        c.rect(70, 255, 120, 34, (250, 246, 236), outline=3, tex=0)  # the game sticker on the box
    return sp(260, 320, f)


def s_soda():
    def f(c):
        c.shape([(30, 40), (190, 40), (172, 330), (48, 330)], (250, 246, 236), outline=6, tex=0.03, shade=(1.1, .88))
        c.rect(20, 20, 180, 30, (230, 230, 230), outline=5)
        c.ink([(130, 20), (150, -40)], 9, color=(220, 50, 50))
        c.rect(52, 150, 116, 64, (30, 60, 140), outline=4, tex=0)  # game sticker
        c.text(110, 182, 'PEEL', 26, (250, 246, 236))
        c.shape([(40, 240), (180, 240), (176, 300), (44, 300)], (210, 40, 36), outline=0, tex=0.03)
    return sp(220, 340, f)


def s_env(sealed=True):
    """Security envelope: 'CONFIDENTIAL' stamp, red wax seal."""
    def f(c):
        c.rect(14, 14, 372, 232, (232, 214, 170), outline=6, tex=0.05, shade=(1.08, .9))
        c.ink([(14, 14), (200, 140), (386, 14)], 5)
        c.text(110, 200, 'CONFIDENTIAL', 26, (180, 40, 40), angle=8)
        if sealed:
            c.ellipse(200, 140, 34, 34, (180, 30, 30), outline=5, tex=0.06, hi=(0.35, 0.35, 0.3))
            c.text(200, 141, 'S', 30, (250, 210, 200))
    return sp(400, 260, f)


def s_padlock():
    def f(c):
        c.ink([(60, 110), (60, 60), (80, 30), (120, 30), (140, 60), (140, 110)], 16, color=(160, 166, 176), smooth=1)
        c.rect(30, 100, 140, 120, (230, 180, 60), outline=6, tex=0.04, hi=(0.3, 0.3, 0.3))
        c.ellipse(100, 150, 12, 12, INK, outline=0, tex=0); c.rect(94, 150, 12, 36, INK, outline=0, tex=0)
    return sp(200, 240, f)


def s_badge():
    def f(c):
        c.shape([(100, 10), (160, 40), (180, 110), (150, 180), (100, 210), (50, 180), (20, 110), (40, 40)], (240, 196, 70), outline=7, tex=0.03, hi=(0.3, 0.3, 0.35))
        c.text(100, 100, 'SECURITY', 22, (120, 80, 20))
        c.ellipse(100, 140, 16, 16, (200, 150, 40), outline=3, tex=0)
    return sp(200, 220, f)


def s_sign(text, col=(200, 40, 36), w=520):
    def f(c):
        c.rect(10, 10, w - 20, 130, col, outline=7, tex=0.03, shade=(1.1, .88))
        c.text(w / 2, 76, text, 60 if len(text) < 12 else 46, (250, 246, 236))
    return lambda: sp(w, 150, f)


def s_bigcheck(name='WINNER', amt='$1,000,000'):
    def f(c):
        c.rect(10, 10, 480, 220, (250, 248, 238), outline=7, tex=0.03, shade=(1.02, .92))
        c.rect(10, 10, 480, 40, (30, 120, 70), outline=5, tex=0.02)
        c.text(250, 30, 'PRIZE CHECK', 22, (250, 246, 236))
        c.text(30, 100, 'PAY  ' + name, 26, INK, anchor='lm')
        c.rect(300, 130, 170, 52, (236, 240, 230), outline=4)
        c.text(385, 157, amt, 26 if len(amt) > 8 else 30, (30, 100, 60))
        c.ink([(40, 200), (260, 200)], 3)
    return lambda: sp(500, 240, f)


def s_car_prize(col=(220, 40, 40)):
    def f(c):
        c.shape([(10, 140), (40, 90), (120, 40), (300, 40), (370, 90), (430, 100), (440, 150), (430, 170), (20, 170)], col, outline=6, smooth=1, tex=0.05, hi=(0.4, 0.2, 0.2))
        c.shape([(130, 52), (205, 52), (205, 92), (90, 92)], (190, 220, 235), outline=4, tex=0)
        c.shape([(220, 52), (290, 52), (345, 92), (220, 92)], (190, 220, 235), outline=4, tex=0)
        for x in (100, 350): c.ellipse(x, 170, 38, 38, (40, 40, 44), outline=5, tex=0); c.ellipse(x, 170, 14, 14, (200, 200, 206), outline=3, tex=0)
        c.rect(170, 0, 100, 36, (250, 200, 40), outline=4, tex=0); c.text(220, 18, 'WIN!', 20, (190, 30, 30))
    return lambda: sp(450, 210, f)


def s_desk_phone():
    def f(c):
        c.shape([(20, 120), (40, 60), (200, 60), (220, 120)], (40, 40, 46), outline=6, smooth=1, tex=0.03, hi=(0.3, 0.3, 0.2))
        c.shape([(10, 60), (40, 20), (200, 20), (230, 60), (200, 70), (40, 70)], (30, 30, 36), outline=6, smooth=1, tex=0.02)
        for k in range(3):
            for j in range(3): c.ellipse(90 + k * 30, 88 + j * 12, 6, 4, (220, 220, 214), outline=0, tex=0)
    return sp(240, 140, f)


def s_handset2():
    """Telephone receiver, standing upright (earpiece up)."""
    def f(c):
        c.shape([(60, 30), (130, 30), (130, 90), (110, 110), (100, 300), (120, 320), (130, 380), (60, 380), (60, 320), (80, 300), (80, 110), (60, 90)],
                (36, 36, 42), outline=6, smooth=1, tex=0.03, hi=(0.35, 0.3, 0.2))
    return sp(190, 410, f)


def s_notepad(lines=()):
    def f(c):
        c.rect(10, 10, 300, 360, (250, 240, 150), outline=6, tex=0.04)
        for y in range(80, 360, 44): c.ink([(24, y), (296, y)], 2, color=(150, 170, 220), wob=0)
    return sp(320, 380, f)


def s_cash_fan():
    def f(c):
        for k in range(5):
            a = -0.5 + k * 0.25
            cx, cy = 130 + 120 * math.sin(a), 200 - 120 * math.cos(a)
            c.shape([(130, 200), (cx - 40, cy), (cx + 40, cy)], (130, 190, 120), outline=4, tex=0.04)
        c.ellipse(130, 200, 18, 18, (90, 150, 90), outline=4, tex=0)
    return sp(260, 230, f)


def s_rewind():
    def f(c):
        for x in (20, 120):
            c.shape([(x + 90, 20), (x + 90, 140), (x, 80)], (250, 250, 250), outline=6, tex=0)
    return sp(240, 160, f)


def s_ring():
    def f(c):
        for k, r in enumerate((60, 100, 140)):
            c.ink([(150 + r * math.cos(a), 150 + r * math.sin(a)) for a in [(-0.9 + i * 0.09) for i in range(21)]], 9 - 2 * k, color=(250, 220, 80), wob=0)
            c.ink([(150 - r * math.cos(a), 150 + r * math.sin(a)) for a in [(-0.9 + i * 0.09) for i in range(21)]], 9 - 2 * k, color=(250, 220, 80), wob=0)
    return sp(300, 300, f)


def s_pocket_x():
    """X-ray circle used to show what is in a pocket."""
    def f(c):
        c.ellipse(110, 110, 100, 100, (200, 230, 255), outline=8, tex=0, alpha=60, ink=(250, 250, 250))
    return sp(220, 220, f)
