"""Code-painted worlds and prop sprites (Portugal 1925 banknote heist)."""
import math, random
from kit import *

WR = 1.25  # world art pixels per world px


def sky(c, w, h, top=(126, 170, 205), bot=(246, 214, 170)):
    c.shape([(0, 0), (w, 0), (w, c.h), (0, c.h)], bot, outline=0, tex=0.02, shade=(1, 1))
    # vertical gradient by bands
    n = 24
    for i in range(n):
        y0 = h * i / n
        c.shape([(0, y0), (w, y0), (w, y0 + h / n + 2), (0, y0 + h / n + 2)], mix(top, bot, i / (n - 1)), outline=0, tex=0.015, shade=(1, 1))


def cloud(c, x, y, s=1.0):
    for dx, dy, r in ((0, 0, 70), (70, -25, 80), (150, 0, 65), (75, 25, 75)):
        c.ellipse(x + dx * s, y + dy * s, r * s * 1.2, r * s * 0.8, (252, 246, 238), outline=0, tex=0.02, shade=(1.02, 0.9))


def tree(c, x, ground, h=520, col=(108, 150, 96), seed=1):
    c.shape([(x - 22, ground), (x - 14, ground - h * 0.55), (x + 14, ground - h * 0.55), (x + 24, ground)], (120, 86, 62), outline=6, tex=0.1, shade=(1.05, .8))
    r = random.Random(seed)
    for k in range(6):
        cx = x + r.uniform(-120, 120); cy = ground - h * 0.62 + r.uniform(-140, 60)
        c.ellipse(cx, cy, r.uniform(110, 160), r.uniform(90, 130), mix(col, (255, 255, 230), r.uniform(0, .15)), outline=6, wob=0.08, seed=seed * 10 + k, shade=(1.15, 0.78), tex=0.08)


def bush(c, x, ground, w=180, col=(96, 138, 88), seed=2):
    for k in range(3):
        c.ellipse(x - w * 0.3 + k * w * 0.3, ground - 50 - (k % 2) * 25, w * 0.32, 60, mix(col, (240, 255, 220), k * .05), outline=5, wob=0.1, seed=seed + k, shade=(1.15, .8), tex=0.08)


def house(c, x, ground, w=420, h=320, wall=(236, 228, 210), roof=(170, 90, 70), door=(80, 110, 140), seed=3, chimney=True):
    if chimney:
        c.rect(x + w * 0.62, ground - h - 170, 50, 120, (160, 96, 80), outline=5, tex=0.1)
    c.rect(x, ground - h, w, h, wall, outline=6, tex=0.06, shade=(1.08, 0.88))
    for i in range(1, 7):  # clapboard lines
        c.ink([(x + 6, ground - h + i * h / 7), (x + w - 6, ground - h + i * h / 7)], 2.2, color=mix(wall, INK, .3), wob=0.1)
    c.shape([(x - 30, ground - h + 4), (x + w / 2, ground - h - 170), (x + w + 30, ground - h + 4)], roof, outline=6, tex=0.1, shade=(1.15, .82))
    c.rect(x + w * 0.12, ground - h * 0.62, 90, h * 0.62, door, outline=6, tex=0.06)
    c.ellipse(x + w * 0.12 + 72, ground - h * 0.32, 6, 6, (220, 180, 80), outline=2, tex=0)
    window(c, x + w * 0.5, ground - h * 0.78, 140, 120)


def window(c, x, y, w, h, glass=(170, 205, 225), frame=(248, 244, 236), glow=False):
    c.rect(x - 10, y - 10, w + 20, h + 20, frame, outline=6, tex=0.03)
    g = (255, 214, 140) if glow else glass
    c.rect(x, y, w, h, g, outline=4, tex=0.02, shade=(1.1, 0.9), hi=(0.3, 0.3, 0.12))
    c.ink([(x + w / 2, y), (x + w / 2, y + h)], 5, color=frame)
    c.ink([(x, y + h / 2), (x + w, y + h / 2)], 5, color=frame)


def car(c, x, ground, col=(196, 70, 64)):
    c.shape([(x, ground - 60), (x + 40, ground - 130), (x + 120, ground - 200), (x + 330, ground - 200), (x + 410, ground - 125), (x + 520, ground - 110), (x + 540, ground - 50), (x + 530, ground - 30), (x + 10, ground - 30)],
            col, outline=7, smooth=1, tex=0.06, shade=(1.2, 0.78), hi=(0.4, 0.2, 0.15))
    c.shape([(x + 140, ground - 185), (x + 225, ground - 185), (x + 225, ground - 128), (x + 92, ground - 128)], (190, 220, 235), outline=5, tex=0.02, hi=(0.3, 0.3, 0.2))
    c.shape([(x + 245, ground - 185), (x + 320, ground - 185), (x + 385, ground - 128), (x + 245, ground - 128)], (190, 220, 235), outline=5, tex=0.02, hi=(0.3, 0.3, 0.2))
    for wx in (x + 115, x + 430):
        c.ellipse(wx, ground - 32, 48, 48, (50, 44, 44), outline=6, tex=0.05)
        c.ellipse(wx, ground - 32, 20, 20, (190, 190, 196), outline=3, tex=0)
    c.ellipse(x + 520, ground - 90, 14, 10, (250, 236, 170), outline=3, tex=0)


def wall_room(c, w, h, wall=(226, 196, 160), wains=(170, 110, 80), floor=(150, 96, 70), floor_y=None, pattern=None, seed=1):
    fy = floor_y or h * 0.72
    c.shape([(0, 0), (w, 0), (w, fy), (0, fy)], wall, outline=0, tex=0.05, shade=(1.08, 0.9))
    if pattern == 'flowers':
        r = random.Random(seed)
        for yy in range(80, int(fy * 0.62), 120):
            for xx in range(40 + (yy // 120 % 2) * 60, w, 120):
                c.ellipse(xx, yy, 9, 9, mix(wall, (255, 255, 255), .3), outline=0, tex=0)
                for a in range(5):
                    c.ellipse(xx + 14 * math.cos(a * 1.26), yy + 14 * math.sin(a * 1.26), 7, 7, mix(wall, (200, 120, 110), .35), outline=0, tex=0)
    if pattern == 'stripes':
        for xx in range(0, w, 70):
            c.shape([(xx, 0), (xx + 30, 0), (xx + 30, fy * 0.62), (xx, fy * 0.62)], mix(wall, (255, 255, 255), .12), outline=0, tex=0.02)
    wy = fy * 0.62
    c.shape([(0, wy), (w, wy), (w, fy), (0, fy)], wains, outline=0, tex=0.06, shade=(1.1, 0.85))
    c.ink([(0, wy), (w, wy)], 7)
    for xx in range(60, w, 220):
        c.rect(xx, wy + 30, 160, fy - wy - 60, mix(wains, (255, 230, 200), .1), outline=4, tex=0.04)
    c.shape([(0, fy), (w, fy), (w, h), (0, h)], floor, outline=0, tex=0.08, shade=(1.08, 0.75))
    c.ink([(0, fy), (w, fy)], 7)
    for yy in range(int(fy + 60), h, 90):
        c.ink([(0, yy), (w, yy)], 2.5, color=mix(floor, INK, .35), wob=0.1)


def rug(c, cx, cy, rx, ry, col=(72, 128, 120), border=(214, 178, 100)):
    c.shape([(cx - rx, cy - ry * 0.4), (cx + rx, cy - ry * 0.4), (cx + rx * 1.25, cy + ry), (cx - rx * 1.25, cy + ry)], border, outline=6, tex=0.06)
    c.shape([(cx - rx * 0.9, cy - ry * 0.3), (cx + rx * 0.9, cy - ry * 0.3), (cx + rx * 1.1, cy + ry * 0.85), (cx - rx * 1.1, cy + ry * 0.85)], col, outline=4, tex=0.08, shade=(1.1, .85))


def frame_pic(c, x, y, w, h, inner=(150, 180, 140), gold=(196, 156, 74), kind='flowers'):
    c.rect(x, y, w, h, gold, outline=6, tex=0.06, shade=(1.2, 0.8))
    c.rect(x + 16, y + 16, w - 32, h - 32, inner, outline=4, tex=0.08)
    if kind == 'flowers':
        c.ellipse(x + w / 2, y + h * 0.7, w * 0.15, h * 0.12, (230, 220, 200), outline=3)
        for k in range(5):
            c.ellipse(x + w / 2 - 30 + k * 15, y + h * 0.45 - (k % 2) * 15, 20, 20, (230, 150, 150) if k % 2 else (240, 210, 140), outline=3)
    elif kind == 'landscape':
        c.shape([(x + 16, y + h * 0.65), (x + w * 0.4, y + h * 0.35), (x + w * 0.7, y + h * 0.55), (x + w - 16, y + h * 0.4), (x + w - 16, y + h - 16), (x + 16, y + h - 16)], (110, 150, 110), outline=3)


def lamp(c, x, ground, h=420, shade_col=(232, 200, 120), glow=True):
    if glow: c.blob(x, ground - h, 220, 200, (255, 220, 150), alpha=110, blur=40)
    c.ink([(x, ground - 10), (x, ground - h + 40)], 8, color=(120, 90, 50))
    c.shape([(x - 70, ground), (x + 70, ground), (x + 50, ground - 20), (x - 50, ground - 20)], (120, 90, 50), outline=5)
    c.shape([(x - 60, ground - h + 50), (x + 60, ground - h + 50), (x + 40, ground - h - 50), (x - 40, ground - h - 50)], shade_col, outline=6, tex=0.06, shade=(1.15, .9), hi=(0.5, 0.6, 0.1))


def plant(c, x, ground, s=1.0):
    c.shape([(x - 60 * s, ground - 120 * s), (x + 60 * s, ground - 120 * s), (x + 45 * s, ground), (x - 45 * s, ground)], (196, 120, 80), outline=5, tex=0.08, shade=(1.1, .85))
    r = random.Random(int(x))
    for k in range(7):
        a = -math.pi / 2 + r.uniform(-1.1, 1.1)
        L = r.uniform(120, 200) * s
        bx, by = x, ground - 120 * s
        tx, ty = bx + L * math.cos(a), by + L * math.sin(a)
        nx, ny = -math.sin(a) * 26 * s, math.cos(a) * 26 * s
        c.shape([(bx, by), ((bx + tx) / 2 + nx, (by + ty) / 2 + ny), (tx, ty), ((bx + tx) / 2 - nx, (by + ty) / 2 - ny)], mix((90, 140, 90), (180, 210, 140), r.random() * .4), outline=4, smooth=1, tex=0.06)


def table(c, x, y, w, h=40, legs=200, col=(150, 96, 62)):
    for lx in (x + 30, x + w - 50):
        c.rect(lx, y + h - 6, 22, legs, mix(col, INK, .15), outline=5, tex=0.06)
    c.shape([(x - 20, y), (x + w + 20, y), (x + w + 10, y + h), (x - 10, y + h)], col, outline=6, tex=0.1, shade=(1.15, .85), hi=(0.4, 0.2, 0.08))


def curtain(c, x, top, w, h, col=(84, 130, 112)):
    c.shape([(x, top), (x + w, top), (x + w * 0.75, top + h * 0.5), (x + w, top + h), (x, top + h)], col, outline=6, smooth=1, tex=0.08, shade=(1.15, .8), gradient_dir=(1, 0))
    for k in range(3):
        c.ink([(x + w * (0.25 + k * 0.2), top + 10), (x + w * (0.2 + k * 0.17), top + h - 10)], 3, color=mix(col, INK, .4), smooth=1)


def money_stack(c, x, y, s=1.0, n=3):
    for k in range(n):
        yy = y - k * 26 * s
        c.rect(x, yy, 170 * s, 26 * s, (150, 196, 130), outline=4, tex=0.05)
        c.rect(x + 60 * s, yy, 30 * s, 26 * s, (236, 226, 190), outline=2.5, tex=0)


def certificate(c, x, y, w=300, h=200, col=(120, 160, 120), title='ABBOTT', sub='ONE SHARE'):
    c.rect(x, y, w, h, (246, 238, 214), outline=5, tex=0.05, shade=(1.04, 0.92))
    c.rect(x + 14, y + 14, w - 28, h - 28, (246, 238, 214), outline=0, tex=0)
    c.ink([(x + 16, y + 16), (x + w - 16, y + 16), (x + w - 16, y + h - 16), (x + 16, y + h - 16), (x + 16, y + 16)], 6, color=col, wob=0.05)
    c.text(x + w / 2, y + h * 0.33, title, w * 0.12, mix(col, INK, .5))
    c.text(x + w / 2, y + h * 0.55, sub, w * 0.07, INK)
    c.ellipse(x + w * 0.8, y + h * 0.75, w * 0.07, w * 0.07, (200, 60, 60), outline=3)
    for k in range(3):
        c.ink([(x + w * 0.15, y + h * (0.72 + k * 0.06)), (x + w * 0.6, y + h * (0.72 + k * 0.06))], 2.2, color=(140, 130, 110))


# ---------------------------------------------------------------------------
# Worlds (each returns (Image, res))
# ---------------------------------------------------------------------------
def w_street():
    w, h = 2400, 1920
    c = Canvas(w, h, WR)
    sky(c, w, 1000)
    for x, y, s in ((200, 180, 1.0), (900, 120, 0.8), (1600, 220, 1.1), (2200, 140, 0.9)): cloud(c, x, y, s)
    # far houses
    for i, x in enumerate((-80, 420, 980, 1560, 2080)):
        house(c, x, 1180, 430, 300, wall=[(236, 226, 206), (212, 226, 222), (238, 214, 196), (226, 222, 236), (240, 230, 200)][i],
              roof=[(170, 90, 70), (90, 110, 130), (150, 80, 70), (110, 90, 120), (160, 110, 70)][i], seed=i)
    c.shape([(0, 1180), (w, 1180), (w, 1330), (0, 1330)], (130, 176, 110), outline=0, tex=0.08, shade=(1.1, .9))
    for x in (380, 940, 1520, 2040): tree(c, x, 1200, 560, seed=int(x))
    for x in (150, 700, 1300, 1850, 2300): bush(c, x, 1300, seed=int(x))
    # sidewalk + curb + road
    c.shape([(0, 1330), (w, 1330), (w, 1470), (0, 1470)], (222, 210, 190), outline=5, tex=0.06, shade=(1.05, .9))
    for x in range(0, w, 160): c.ink([(x, 1334), (x - 20, 1466)], 2.5, color=(180, 166, 146))
    c.shape([(0, 1470), (w, 1470), (w, 1500), (0, 1500)], (200, 190, 176), outline=4, tex=0.04)
    c.shape([(0, 1500), (w, 1500), (w, h), (0, h)], (96, 96, 104), outline=0, tex=0.06, shade=(1.05, .85))
    for x in range(40, w, 300): c.rect(x, 1700, 150, 18, (236, 220, 150), outline=0, tex=0.03)
    # driveway & car in front of neighbour house
    c.shape([(1260, 1180), (1660, 1180), (1700, 1330), (1220, 1330)], (205, 196, 182), outline=4, tex=0.05)
    car(c, 1210, 1325)
    return c.final(), WR


def w_window_house():
    w, h = 1400, 2200
    c = Canvas(w, h, WR)
    sky(c, w, 700, top=(70, 80, 130), bot=(220, 150, 140))
    c.shape([(0, 1650), (w, 1650), (w, h), (0, h)], (110, 150, 96), outline=0, tex=0.08, shade=(1.0, .8))
    # facade
    c.rect(120, 300, 1160, 1360, (236, 228, 210), outline=7, tex=0.05, shade=(1.06, 0.86))
    for i in range(1, 15): c.ink([(126, 300 + i * 90), (1274, 300 + i * 90)], 2.4, color=(196, 186, 168), wob=0.1)
    c.shape([(70, 310), (700, -60), (1330, 310)], (150, 86, 70), outline=7, tex=0.1, shade=(1.15, .8))
    # big window with warm interior
    c.rect(330, 470, 740, 560, (248, 244, 236), outline=7, tex=0.03)
    c.rect(360, 500, 680, 500, (255, 206, 140), outline=5, tex=0.05, shade=(1.05, 0.8))
    c.blob(700, 760, 320, 220, (255, 236, 170), alpha=150, blur=40)
    curtain(c, 360, 500, 140, 500, (190, 90, 90)); curtain(c, 900, 500, 140, 500, (190, 90, 90))
    table(c, 520, 860, 360, 30, 140, (130, 84, 56))
    money_stack(c, 560, 850, 0.9, 4); money_stack(c, 710, 850, 0.9, 5)
    certificate(c, 600, 700, 200, 120)
    c.rect(330, 1030, 740, 40, (248, 244, 236), outline=6, tex=0.03)
    # flower box
    c.rect(360, 1070, 680, 60, (150, 100, 70), outline=5, tex=0.08)
    for k in range(9): c.ellipse(390 + k * 78, 1060, 26, 22, [(230, 120, 130), (240, 200, 120), (200, 150, 220)][k % 3], outline=4, seed=k)
    bush(c, 220, 1660, 260, seed=5); bush(c, 1180, 1660, 260, seed=6)
    c.shape([(560, 1660), (840, 1660), (900, h), (500, h)], (214, 200, 176), outline=5, tex=0.06)
    return c.final(), WR


def w_livingroom():
    w, h = 1300, 2100
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(170, 196, 168), wains=(140, 98, 72), floor=(140, 92, 64), floor_y=1650, pattern='flowers', seed=2)
    frame_pic(c, 140, 520, 240, 300, kind='flowers'); frame_pic(c, 920, 480, 260, 220, kind='landscape', inner=(170, 200, 220))
    frame_pic(c, 960, 760, 180, 220, inner=(230, 210, 190))
    lamp(c, 1130, 1660, 520)
    plant(c, 170, 1660, 1.1)
    return c.final(), WR


def w_cottage():
    w, h = 1600, 2200
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(120, 170, 210), bot=(250, 222, 180))
    cloud(c, 200, 300, 1.2); cloud(c, 1100, 200, 0.9)
    c.shape([(0, 1500), (w, 1500), (w, h), (0, h)], (126, 170, 100), outline=0, tex=0.08, shade=(1.1, .8))
    tree(c, 1380, 1520, 700, seed=9)
    house(c, 420, 1520, 700, 520, wall=(246, 240, 226), roof=(120, 70, 66), door=(70, 104, 140), seed=8)
    # porch steps + single chair
    c.rect(470, 1500, 160, 30, (200, 186, 166), outline=4)
    c.shape([(500, 1680), (640, 1680), (620, 1530), (520, 1530)], (214, 200, 176), outline=5, tex=0.05)
    c.shape([(480, h), (660, h), (640, 1680), (500, 1680)], (214, 200, 176), outline=5, tex=0.05)
    # picket fence
    for x in range(0, w, 70):
        if 440 < x < 680: continue
        c.shape([(x + 10, 1720), (x + 40, 1720), (x + 40, 1580), (x + 25, 1555), (x + 10, 1580)], (250, 248, 240), outline=4, tex=0.03)
    c.rect(0, 1610, 440, 20, (250, 248, 240), outline=3); c.rect(680, 1610, w - 680, 20, (250, 248, 240), outline=3)
    # mailbox
    c.rect(300, 1560, 22, 200, (120, 90, 60), outline=4)
    c.shape([(240, 1560), (380, 1560), (380, 1490), (310, 1460), (240, 1490)], (70, 104, 140), outline=5, smooth=1, tex=0.06)
    c.text(310, 1520, 'GRONER', 24, (250, 244, 230))
    bush(c, 330, 1525, 200, seed=3)
    return c.final(), WR


def w_rummage():
    w, h = 1600, 2000
    c = Canvas(w, h, WR)
    sky(c, w, 1000, top=(150, 190, 220), bot=(250, 230, 190))
    c.shape([(0, 1000), (w, 1000), (w, h), (0, h)], (130, 176, 104), outline=0, tex=0.08, shade=(1.05, .8))
    # church-hall wall behind
    c.rect(-20, 560, w + 40, 460, (230, 206, 180), outline=6, tex=0.06)
    for x in (140, 560, 980, 1400): window(c, x, 640, 120, 200, glass=(170, 196, 214))
    tree(c, 80, 1030, 640, seed=12)
    # bunting banner
    pts = [(260, 760), (800, 820), (1340, 760)]
    c.ink(pts, 4, smooth=2)
    c.rect(520, 700, 560, 110, (246, 238, 214), outline=6, tex=0.04)
    c.text(800, 755, 'RUMMAGE SALE', 50, (180, 60, 50))
    for k in range(9):
        x = 280 + k * 120
        c.shape([(x, 770 + (k % 3) * 8), (x + 60, 770 + (k % 3) * 8), (x + 30, 830)], [(230, 120, 110), (240, 200, 110), (110, 160, 200)][k % 3], outline=3)
    # clothes rack
    c.ink([(1150, 1440), (1150, 1050), (1500, 1050), (1500, 1440)], 8, color=(90, 80, 80))
    for k, col in enumerate(((200, 90, 90), (90, 140, 170), (220, 180, 90), (120, 160, 110))):
        x = 1190 + k * 80
        c.shape([(x, 1070), (x + 70, 1070), (x + 80, 1300), (x - 10, 1300)], col, outline=5, tex=0.1, shade=(1.1, .8))
    # sale table with folded clothes and price sign
    table(c, 360, 1330, 760, 40, 220, (170, 120, 80))
    for k, col in enumerate(((150, 180, 210), (230, 170, 150), (200, 200, 150), (170, 150, 200), (220, 120, 120))):
        x = 390 + k * 140
        for j in range(2):
            c.rect(x, 1290 - j * 34, 120, 36, mix(col, (255, 255, 255), j * .12), outline=4, tex=0.08)
    c.rect(1010, 1150, 130, 110, (250, 246, 230), outline=5, tex=0.02)
    c.text(1075, 1205, '25¢', 52, (200, 60, 50))
    c.ink([(1075, 1260), (1075, 1290)], 5)
    return c.final(), WR


def w_board():
    w, h = 1400, 2100
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(120, 104, 120), wains=(80, 60, 66), floor=(96, 70, 60), floor_y=1720, pattern='stripes')
    c.blob(700, 600, 600, 500, (255, 220, 160), alpha=60, blur=60)
    # cork board
    c.rect(170, 330, 1060, 820, (130, 90, 60), outline=8, tex=0.08)
    c.rect(200, 360, 1000, 760, (200, 160, 110), outline=4, tex=0.16, shade=(1.08, 0.9))
    return c.final(), WR


def w_kiosk():
    w, h = 1300, 2000
    c = Canvas(w, h, WR)
    sky(c, w, 900, top=(130, 180, 215), bot=(250, 225, 190))
    c.shape([(0, 1300), (w, 1300), (w, h), (0, h)], (200, 190, 176), outline=0, tex=0.06)
    for x in range(0, w, 130): c.ink([(x, 1300), (x - 60, h)], 2.5, color=(170, 160, 146))
    # shop fronts behind
    c.rect(-10, 500, w + 20, 800, (214, 150, 120), outline=6, tex=0.08)
    for x in (60, 980): window(c, x, 640, 240, 300, glass=(150, 190, 210))
    # kiosk
    c.rect(300, 640, 700, 660, (60, 120, 100), outline=7, tex=0.08, shade=(1.15, .8))
    c.rect(350, 760, 600, 300, (40, 50, 60), outline=5, tex=0.04)
    for k in range(7):
        c.shape([(260 + k * 112, 560), (372 + k * 112, 560), (372 + k * 112, 660), (260 + k * 112, 660)], (236, 210, 90) if k % 2 else (240, 240, 230), outline=4, tex=0.04)
    c.shape([(240, 650), (1060, 650), (1060, 680), (240, 680)], (200, 60, 50), outline=4)
    c.rect(400, 460, 500, 100, (240, 200, 80), outline=6, tex=0.04)
    c.text(650, 512, 'LOTTERY', 60, (190, 40, 40))
    c.rect(330, 1060, 640, 60, (170, 120, 80), outline=6, tex=0.08)
    for k in range(6):
        c.rect(380 + k * 95, 1150, 80, 120, [(240, 200, 90), (230, 120, 120), (130, 190, 220)][k % 3], outline=4, tex=0.04)
    return c.final(), WR


def w_ballroom():
    w, h = 1300, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(236, 200, 170), wains=(180, 60, 64), floor=(120, 40, 44), floor_y=1560, pattern='stripes')
    curtain(c, 0, 200, 260, 1360, (150, 40, 50)); curtain(c, 1040, 200, 260, 1360, (150, 40, 50))
    for x in (380, 920):
        c.rect(x - 40, 300, 80, 1260, (244, 236, 220), outline=6, tex=0.04, shade=(1.1, 0.85), gradient_dir=(1, 0))
    c.blob(650, 260, 200, 140, (255, 236, 180), alpha=140, blur=30)
    for k in range(7):  # chandelier
        c.ellipse(500 + k * 50, 300 + (k % 2) * 20, 14, 20, (255, 240, 190), outline=3)
    rug(c, 650, 1700, 360, 160, col=(160, 50, 60))
    return c.final(), WR


def w_family():
    w, h = 1700, 2000
    c = Canvas(w, h, WR)
    # left: rich room with chest; right: plain grey room
    wall_room(c, w, h, wall=(170, 170, 184), wains=(110, 110, 124), floor=(120, 104, 96), floor_y=1560)
    c.shape([(0, 0), (760, 0), (760, 1560), (0, 1560)], (214, 186, 120), outline=0, tex=0.06)
    c.ink([(760, 0), (760, 1560)], 8)
    window(c, 1180, 560, 280, 360, glass=(150, 170, 200))
    for k in range(8): c.ink([(1190 + k * 34, 580 + (k % 3) * 40), (1180 + k * 34, 640 + (k % 3) * 40)], 2.5, color=(220, 230, 245))
    return c.final(), WR


def w_bank():
    w, h = 1400, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(214, 196, 160), wains=(110, 70, 46), floor=(70, 90, 80), floor_y=2000)
    # big wall calendar up top
    c.rect(450, 230, 500, 560, (246, 240, 226), outline=7, tex=0.03)
    c.rect(450, 230, 500, 120, (190, 60, 50), outline=6, tex=0.05)
    for k in range(5):
        for j in range(5):
            c.rect(490 + j * 86, 560 + k * 42, 60, 30, (230, 222, 206), outline=2)
    c.text(700, 290, 'JANUARY', 40, (250, 244, 230))
    # sign + counter with brass grille
    c.rect(330, 900, 740, 110, (60, 40, 30), outline=6, tex=0.06)
    c.text(700, 955, 'STOCKS  &  BONDS', 46, (226, 190, 100))
    c.rect(150, 1100, 1100, 480, (90, 60, 40), outline=7, tex=0.06)
    for x in range(200, 1250, 60): c.ink([(x, 1110), (x, 1420)], 4, color=(200, 160, 80))
    c.rect(560, 1250, 280, 180, (60, 50, 40), outline=5)
    c.rect(100, 1520, 1200, 480, (130, 84, 56), outline=7, tex=0.1, shade=(1.1, .8))
    c.rect(80, 1490, 1240, 50, (160, 110, 72), outline=6, tex=0.06)
    return c.final(), WR


def w_counter():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(206, 186, 150), wains=(110, 70, 46), floor=(70, 90, 80), floor_y=1700)
    lamp(c, 1250, 1210, 300, shade_col=(110, 160, 110))
    frame_pic(c, 160, 420, 260, 200, kind='landscape', inner=(170, 200, 200))
    c.ellipse(710, 520, 110, 110, (246, 236, 214), outline=7)
    c.ink([(710, 520), (710, 445)], 6); c.ink([(710, 520), (765, 545)], 6)
    return c.final(), WR


def w_desk_top():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (150, 96, 62), outline=0, tex=0.12, shade=(1.1, 0.85))
    r = random.Random(3)
    for k in range(26):
        y = r.uniform(0, h)
        c.ink([(0, y), (w * 0.3, y + r.uniform(-20, 20)), (w * 0.7, y + r.uniform(-20, 20)), (w, y)], 3, color=(120, 74, 46), smooth=2, wob=0.4)
    c.rect(80, 120, 300, 380, (246, 238, 214), outline=5, tex=0.04)  # notepad
    for k in range(7): c.ink([(110, 180 + k * 44), (350, 180 + k * 44)], 2.2, color=(150, 170, 200))
    c.ink([(1040, 140), (1300, 420)], 14, color=(60, 60, 70))  # pen
    c.ellipse(1150, 1700, 130, 130, (240, 236, 226), outline=6)  # cup
    c.ellipse(1150, 1700, 95, 95, (120, 76, 50), outline=4)
    return c.final(), WR


def w_office():
    w, h = 2000, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(204, 210, 190), wains=(120, 100, 80), floor=(150, 120, 90), floor_y=1560)
    for x in (120, 760, 1400):
        window(c, x, 300, 420, 560, glass=(190, 214, 226))
    c.rect(600, 120, 800, 110, (40, 56, 50), outline=6, tex=0.05)
    c.text(1000, 175, 'ABBOTT LABORATORIES', 46, (236, 214, 150))
    for x in (40, 1820):  # filing cabinets
        c.rect(x, 1000, 160, 560, (110, 120, 110), outline=6, tex=0.06)
        for k in range(4): c.rect(x + 20, 1030 + k * 130, 120, 100, (130, 140, 130), outline=3); c.ellipse(x + 80, 1080 + k * 130, 14, 6, (200, 190, 150), outline=2)
    # far desks
    table(c, 300, 1250, 360, 34, 300, (130, 90, 60)); table(c, 1400, 1250, 360, 34, 300, (130, 90, 60))
    return c.final(), WR


def w_bedroom():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(206, 190, 210), wains=(150, 120, 140), floor=(140, 100, 74), floor_y=1640, pattern='flowers', seed=5)
    frame_pic(c, 820, 360, 300, 240, kind='landscape', inner=(180, 210, 230))
    # dresser
    c.rect(140, 1080, 560, 560, (150, 100, 66), outline=7, tex=0.1, shade=(1.15, .8))
    for k in range(3):
        c.rect(170, 1110 + k * 175, 500, 150, (170, 116, 76), outline=4, tex=0.08)
        c.ellipse(420, 1185 + k * 175, 22, 12, (220, 180, 90), outline=3)
    plant(c, 260, 1080, 0.8)
    return c.final(), WR


def w_history():
    w, h = 3000, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(226, 214, 190), wains=(120, 80, 60), floor=(110, 76, 58), floor_y=1640)
    return c.final(), WR


def w_kitchen():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(240, 222, 170), wains=(110, 150, 140), floor=(200, 170, 140), floor_y=1640)
    for x in range(0, w, 90):  # checker floor
        for y in range(1640, h, 90):
            if (x // 90 + y // 90) % 2: c.rect(x, y, 90, 90, (230, 216, 196), outline=0, tex=0.04)
    window(c, 480, 380, 440, 360, glass=(170, 210, 230))
    curtain(c, 440, 340, 120, 460, (220, 120, 110)); curtain(c, 840, 340, 120, 460, (220, 120, 110))
    table(c, 380, 1300, 640, 40, 340, (176, 120, 80))
    return c.final(), WR


def w_night():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(70, 80, 110), wains=(60, 56, 70), floor=(80, 62, 56), floor_y=1640, pattern='flowers', seed=7)
    c.rect(760, 320, 440, 520, (250, 240, 220), outline=7, tex=0.03)
    c.rect(790, 350, 380, 460, (40, 50, 90), outline=5, tex=0.04, shade=(1.1, 0.8))
    c.ellipse(1060, 460, 52, 52, (250, 240, 200), outline=4)
    for sx, sy in ((860, 420), (900, 600), (1120, 700), (980, 520)): c.ellipse(sx, sy, 5, 5, (250, 240, 200), outline=0)
    c.ink([(980, 350), (980, 810)], 6, color=(250, 240, 220)); c.ink([(790, 580), (1170, 580)], 6, color=(250, 240, 220))
    lamp(c, 200, 1650, 520, shade_col=(240, 200, 120))
    c.blob(400, 1300, 600, 500, (255, 200, 120), alpha=70, blur=70)
    rug(c, 700, 1800, 420, 150, col=(140, 70, 70))
    return c.final(), WR


def w_lawyer_desk():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(150, 110, 80), wains=(90, 60, 40), floor=(80, 54, 40), floor_y=1700)
    shelves(c, 80, 260, 1240, 900)
    return c.final(), WR


def shelves(c, x, y, w, h):
    c.rect(x, y, w, h, (100, 66, 44), outline=7, tex=0.08)
    rows = 4
    r = random.Random(5)
    for k in range(rows):
        yy = y + 20 + k * (h - 40) / rows
        c.rect(x + 20, yy + (h - 40) / rows - 24, w - 40, 22, (130, 86, 56), outline=4)
        bx = x + 30
        while bx < x + w - 60:
            bw = r.uniform(26, 50); bh = r.uniform(120, 170)
            col = r.choice([(150, 50, 50), (50, 80, 120), (60, 110, 80), (200, 160, 80), (120, 70, 110), (220, 210, 190)])
            c.rect(bx, yy + (h - 40) / rows - 24 - bh, bw, bh, col, outline=3.5, tex=0.06)
            bx += bw + 4


def w_cake():
    w, h = 1200, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(196, 176, 190), wains=(140, 110, 130), floor=(120, 90, 80), floor_y=1700, pattern='stripes')
    table(c, 140, 1320, 920, 50, 400, (160, 110, 76))
    c.shape([(110, 1325), (1090, 1325), (1120, 1420), (80, 1420)], (246, 240, 232), outline=6, tex=0.03)
    return c.final(), WR


def w_campus():
    w, h = 1700, 2400
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(110, 165, 215), bot=(250, 230, 190))
    cloud(c, 200, 260, 1.1); cloud(c, 1200, 180, 1.0)
    # brick hall with clock tower
    c.rect(700, 280, 300, 600, (180, 90, 70), outline=7, tex=0.1)
    c.shape([(680, 290), (850, 120), (1020, 290)], (90, 70, 70), outline=7)
    c.ellipse(850, 420, 80, 80, (246, 240, 226), outline=6)
    c.ink([(850, 420), (850, 370)], 5); c.ink([(850, 420), (885, 430)], 5)
    c.rect(150, 700, 1400, 800, (184, 96, 74), outline=7, tex=0.1, shade=(1.1, .85))
    for x in range(160, 1550, 40):
        for y in range(720, 1500, 40):
            if (x // 40 + y // 40) % 3 == 0: c.ink([(x, y), (x + 30, y)], 1.8, color=(150, 70, 56), wob=0)
    for x in (220, 440, 1080, 1300):
        for y in (800, 1080):
            window(c, x, y, 160, 200, glass=(180, 206, 226))
    c.shape([(140, 700), (850, 520), (1560, 700)], (110, 80, 76), outline=7, tex=0.08)
    c.rect(720, 1150, 260, 350, (90, 64, 50), outline=6)
    c.shape([(0, 1500), (w, 1500), (w, h), (0, h)], (126, 176, 104), outline=0, tex=0.08, shade=(1.08, .8))
    c.shape([(700, 1500), (1000, 1500), (1300, h), (400, h)], (214, 200, 176), outline=5, tex=0.06)
    for x in (120, 1580): tree(c, x, 1560, 760, col=(110, 156, 90), seed=int(x))
    # gate arch (in front)
    for x in (430, 1240):
        c.rect(x, 1240, 60, 520, (150, 74, 60), outline=6, tex=0.08)
    c.shape([(400, 1250), (850, 1080), (1300, 1250), (1300, 1290), (850, 1130), (400, 1290)], (40, 40, 44), outline=5, smooth=1)
    c.rect(650, 1000, 400, 90, (246, 238, 214), outline=6, tex=0.03)
    c.text(850, 1046, 'COLLEGE', 56, (150, 60, 50))
    return c.final(), WR


def w_lawyer_office():
    w, h = 1700, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(160, 120, 90), wains=(90, 60, 40), floor=(84, 56, 42), floor_y=1640)
    shelves(c, 900, 260, 720, 900)
    window(c, 150, 330, 420, 520, glass=(190, 210, 220))
    curtain(c, 110, 290, 120, 600, (120, 40, 50)); curtain(c, 500, 290, 120, 600, (120, 40, 50))
    rug(c, 850, 1800, 600, 150, col=(60, 90, 80))
    return c.final(), WR


def w_lawfirm():
    w, h = 2000, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(196, 206, 214), wains=(96, 84, 76), floor=(120, 96, 80), floor_y=1560)
    for x in (120, 760, 1400):
        window(c, x, 300, 420, 560, glass=(176, 200, 220))
        for k in range(5): c.rect(x + 30 + k * 76, 560 + (k % 3) * 40, 60, 300 - (k % 3) * 40, (120, 136, 156), outline=3)  # skyline
    c.rect(600, 120, 800, 110, (40, 46, 60), outline=6, tex=0.05)
    c.text(1000, 175, 'LAW OFFICES  -  NEW YORK', 44, (236, 214, 150))
    for x in (40, 1820):
        c.rect(x, 1000, 160, 560, (110, 116, 126), outline=6, tex=0.06)
        for k in range(4): c.rect(x + 20, 1030 + k * 130, 120, 100, (130, 136, 146), outline=3); c.ellipse(x + 80, 1080 + k * 130, 14, 6, (200, 190, 150), outline=2)
    table(c, 300, 1250, 360, 34, 300, (120, 84, 60)); table(c, 1400, 1250, 360, 34, 300, (120, 84, 60))
    return c.final(), WR


def w_subway():
    w, h = 2200, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (206, 210, 200), outline=0, tex=0.05, shade=(1.05, .92))
    c.rect(0, 60, w, 120, (230, 232, 224), outline=5, tex=0.03)
    for x in range(60, w, 440):
        c.rect(x, 70, 360, 100, (246, 238, 200), outline=4, tex=0.03)
        c.text(x + 180, 120, ['NEXT: WALL ST', 'MIND THE GAP', 'LOCAL', 'DOWNTOWN', 'BROOKLYN'][(x // 440) % 5], 28, (60, 60, 70))
    for x in range(140, w, 520):
        c.rect(x, 320, 380, 420, (60, 66, 80), outline=7, tex=0.04, shade=(1.1, .8))
        c.rect(x + 20, 340, 340, 380, (40, 46, 62), outline=3, tex=0.06)
        for k in range(4): c.ink([(x + 30 + k * 90, 360), (x + 80 + k * 90, 700)], 3, color=(90, 100, 120))
    c.rect(0, 1240, w, 300, (190, 120, 60), outline=7, tex=0.08, shade=(1.1, .8))  # bench seats
    c.rect(0, 1200, w, 60, (170, 104, 50), outline=6, tex=0.06)
    c.shape([(0, 1540), (w, 1540), (w, h), (0, h)], (120, 120, 118), outline=0, tex=0.07, shade=(1.05, .85))
    for x in range(0, w, 200): c.ink([(x, 1540), (x - 60, h)], 2.5, color=(100, 100, 100))
    for x in (520, 1480):
        c.rect(x - 14, 0, 28, 1560, (210, 214, 220), outline=5, tex=0.02)
    c.rect(0, 220, w, 24, (210, 214, 220), outline=4)
    return c.final(), WR


def w_charity():
    w, h = 1700, 2400
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(120, 170, 215), bot=(250, 228, 190))
    cloud(c, 260, 230, 1.0); cloud(c, 1300, 160, 0.9)
    c.rect(150, 420, 1400, 1080, (176, 84, 66), outline=7, tex=0.1, shade=(1.1, .85))
    for x in range(160, 1550, 40):
        for y in range(440, 1500, 40):
            if (x // 40 + y // 40) % 3 == 0: c.ink([(x, y), (x + 30, y)], 1.8, color=(146, 66, 52), wob=0)
    for x in (230, 470, 1070, 1310):
        for y in (560, 880):
            window(c, x, y, 160, 220, glass=(180, 206, 226))
    c.rect(130, 400, 1440, 50, (120, 70, 60), outline=6)
    c.rect(420, 1180, 860, 100, (40, 56, 70), outline=6, tex=0.04)
    c.text(850, 1232, 'HENRY STREET SETTLEMENT', 44, (246, 226, 160))
    c.rect(720, 1290, 260, 210, (70, 54, 44), outline=6)
    c.shape([(0, 1500), (w, 1500), (w, h), (0, h)], (210, 200, 186), outline=0, tex=0.06, shade=(1.05, .85))
    for x in range(0, w, 170): c.ink([(x, 1504), (x - 30, h)], 2.5, color=(180, 166, 146))
    for x in (90, 1610): tree(c, x, 1540, 700, col=(110, 156, 90), seed=int(x))
    return c.final(), WR


def w_lawfirm_night():
    w, h = 2000, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(150, 120, 96), wains=(80, 56, 42), floor=(96, 70, 54), floor_y=1560)
    for x in (120, 760, 1400):
        window(c, x, 300, 420, 560, glass=(36, 44, 74))
        r = random.Random(x)
        for k in range(5):
            bx, bh = x + 30 + k * 76, 200 + (k % 3) * 60
            c.rect(bx, 860 - bh, 60, bh, (24, 28, 46), outline=2)
            for j in range(6):
                if r.random() < 0.5: c.rect(bx + 12 + (j % 2) * 22, 880 - bh + 30 * (j // 2) + 20, 12, 14, (250, 220, 120), outline=0)
    lamp(c, 1750, 1560, 460, shade_col=(240, 200, 120))
    c.blob(1750, 1150, 360, 300, (255, 210, 130), alpha=70, blur=70)
    return c.final(), WR


def w_nyc_street():
    w, h = 1700, 2300
    c = Canvas(w, h, WR)
    sky(c, w, 1400, top=(120, 170, 215), bot=(246, 222, 186))
    cloud(c, 260, 200, 1.0); cloud(c, 1350, 140, 0.8)
    r = random.Random(4)
    for i, x in enumerate(range(-60, w, 260)):  # far skyline
        bh = 700 + r.randint(0, 500)
        c.rect(x, 1500 - bh, 230, bh, [(150, 160, 176), (170, 176, 190), (140, 150, 168)][i % 3], outline=5, tex=0.05)
        for yy in range(1500 - bh + 40, 1460, 70):
            for xx in (x + 30, x + 100, x + 170):
                c.rect(xx, yy, 34, 40, (206, 220, 232), outline=2)
    c.rect(450, 520, 800, 1000, (196, 176, 150), outline=7, tex=0.08, shade=(1.1, .85))  # the law firm
    for yy in range(600, 1300, 150):
        for xx in (510, 690, 870, 1050):
            window(c, xx, yy, 120, 110, glass=(180, 204, 222))
    c.rect(520, 1300, 660, 80, (40, 46, 60), outline=6)
    c.text(850, 1342, 'LAW OFFICES', 44, (236, 214, 150))
    c.rect(740, 1390, 220, 130, (70, 54, 44), outline=6)
    c.shape([(0, 1520), (w, 1520), (w, 2000), (0, 2000)], (214, 206, 192), outline=4, tex=0.06, shade=(1.05, .9))
    for x in range(0, w, 160): c.ink([(x, 1524), (x - 30, 1996)], 2.5, color=(186, 176, 160))
    c.shape([(0, 2000), (w, 2000), (w, h), (0, h)], (90, 92, 100), outline=0, tex=0.06)
    c.rect(1320, 1240, 40, 760, (60, 66, 60), outline=4)  # lamp post
    c.ellipse(1340, 1230, 50, 30, (250, 230, 160), outline=5)
    c.rect(150, 1700, 200, 300, (40, 110, 70), outline=6, tex=0.05)  # newsstand
    c.text(250, 1760, 'NEWS', 40, (250, 240, 200))
    return c.final(), WR


def w_breakroom():
    w, h = 1700, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(228, 220, 190), wains=(120, 140, 130), floor=(180, 170, 150), floor_y=1640)
    for x in range(0, w, 100):
        for y in range(1640, h, 100):
            if (x // 100 + y // 100) % 2: c.rect(x, y, 100, 100, (206, 196, 176), outline=0, tex=0.04)
    c.rect(950, 1150, 650, 490, (150, 110, 80), outline=7, tex=0.08, shade=(1.1, .85))  # counter
    c.rect(930, 1120, 690, 40, (226, 222, 214), outline=6)
    c.rect(1040, 950, 170, 170, (60, 60, 66), outline=6, tex=0.04)  # coffee machine
    c.rect(1080, 1050, 90, 60, (200, 60, 50), outline=4)
    c.ellipse(1400, 1100, 50, 20, (240, 236, 226), outline=4)
    c.rect(150, 1100, 170, 540, (220, 224, 230), outline=6, tex=0.03)  # water cooler
    c.ellipse(235, 1020, 80, 110, (170, 210, 236), outline=6)
    c.rect(420, 380, 520, 380, (190, 150, 100), outline=7, tex=0.1)  # notice board
    for k, (nx, ny) in enumerate(((470, 420), (640, 450), (790, 410), (520, 580), (720, 600))):
        c.rect(nx, ny, 120, 130, [(250, 240, 160), (240, 240, 236), (200, 230, 210)][k % 3], outline=3)
    c.ellipse(1300, 520, 100, 100, (246, 236, 214), outline=7)
    c.ink([(1300, 520), (1300, 450)], 6); c.ink([(1300, 520), (1350, 545)], 6)
    return c.final(), WR


def w_ticker():
    w, h = 1700, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(46, 62, 58), wains=(30, 40, 38), floor=(90, 70, 56), floor_y=1700)
    c.rect(120, 220, 1460, 760, (20, 24, 22), outline=8, tex=0.04)
    r = random.Random(9)
    names = ['ACME', 'ZENO', 'BOLT', 'ORCA', 'MAPL', 'TIDE', 'NOVA', 'RYE', 'KITE', 'LUXE']
    for row in range(6):
        for col in range(2):
            nm = names[(row * 2 + col) % len(names)]
            up = r.random() < 0.7
            col_ = (110, 220, 120) if up else (230, 90, 80)
            c.text(540 + col * 620, 300 + row * 115, nm + (' +' if up else ' -') + str(r.randint(1, 9)) + '.' + str(r.randint(10, 99)), 46, col_)
    c.rect(120, 1000, 1460, 90, (30, 34, 32), outline=6)
    c.text(850, 1046, 'STOCK  QUOTES', 44, (236, 214, 150))
    return c.final(), WR


WORLDS = dict(street=w_street, window_house=w_window_house, livingroom=w_livingroom, cottage=w_cottage, rummage=w_rummage, board=w_board,
              kiosk=w_kiosk, ballroom=w_ballroom, family=w_family, bank=w_bank, counter=w_counter, desk_top=w_desk_top, office=w_office,
              bedroom=w_bedroom, history=w_history, kitchen=w_kitchen, night=w_night, lawyer_desk=w_lawyer_desk, cake=w_cake, campus=w_campus,
              lawyer_office=w_lawyer_office, lawfirm=w_lawfirm, subway=w_subway, charity=w_charity, lawfirm_night=w_lawfirm_night, nyc_street=w_nyc_street, breakroom=w_breakroom, ticker=w_ticker)


# ---------------------------------------------------------------------------
# Sprites: builders return RGBA at 2 px per world px
# ---------------------------------------------------------------------------
def sp(w, h, fn):
    c = Canvas(w, h, 2.0)
    fn(c)
    return c.final()


def s_bills():
    return sp(220, 120, lambda c: money_stack(c, 20, 80, 1.0, 3))


def s_certificate(title='ABBOTT', sub='ONE SHARE'):
    return lambda: sp(340, 240, lambda c: certificate(c, 20, 20, 300, 200, title=title, sub=sub))


def s_card(label, kind):
    def f(c):
        c.rect(20, 20, 300, 230, (250, 246, 236), outline=6, tex=0.03, shade=(1.02, 0.92))
        c.ellipse(170, 30, 14, 14, (200, 50, 50), outline=4)
        if kind == 'ticket':
            c.rect(80, 70, 180, 90, (240, 200, 90), outline=5); c.text(170, 115, '7 7 7', 36, (190, 40, 40))
        elif kind == 'hat':
            c.rect(120, 60, 100, 80, (40, 36, 40), outline=5); c.rect(90, 135, 160, 18, (40, 36, 40), outline=5)
            c.ellipse(170, 175, 18, 14, (240, 240, 250), outline=4)
        elif kind == 'chest':
            c.rect(90, 90, 160, 80, (150, 96, 50), outline=5); c.shape([(90, 90), (250, 90), (230, 60), (110, 60)], (170, 110, 60), outline=5)
            for k in range(4): c.ellipse(120 + k * 33, 80, 12, 9, (240, 200, 80), outline=3)
        c.text(170, 220, label, 26, INK)
    return lambda: sp(340, 270, f)


def s_photo_grace():
    def f(c):
        c.rect(20, 20, 260, 320, (250, 246, 236), outline=6)
        c.rect(40, 40, 220, 230, (200, 210, 220), outline=4)
        c.ellipse(150, 150, 70, 62, SKIN, outline=5)
        c.shape([(80, 140), (90, 95), (150, 82), (210, 95), (220, 140), (190, 115), (110, 115)], (224, 222, 218), outline=4, smooth=1)
        c.ink([(120, 150), (130, 154)], 4); c.ink([(170, 154), (180, 150)], 4); c.ink([(130, 180), (150, 188), (170, 180)], 4, smooth=1)
        c.text(150, 305, 'GRACE', 34, INK)
    return sp(300, 360, f)


def s_note(text, w=420, col=(250, 236, 130), size=46):
    def f(c):
        c.shape([(20, 26), (w - 20, 20), (w - 26, 140), (26, 146)], col, outline=6, tex=0.05)
        c.text(w / 2, 84, text, size, INK)
    return lambda: sp(w, 170, f)


def s_xstamp():
    def f(c):
        c.ink([(40, 40), (320, 320)], 46, color=(214, 52, 48), wob=0.15)
        c.ink([(320, 40), (40, 320)], 46, color=(214, 52, 48), wob=0.15)
    return sp(360, 360, f)


def s_question():
    def f(c):
        c.text(90, 100, '?', 150, (240, 200, 70), stroke=7, stroke_color=INK)
    return sp(180, 200, f)


def s_banner(text, w=760, col=(196, 66, 56)):
    def f(c):
        c.shape([(30, 40), (w - 30, 40), (w - 60, 100), (w - 30, 160), (30, 160), (60, 100)], col, outline=7, tex=0.06, shade=(1.15, .85))
        c.text(w / 2, 100, text, 60, (250, 244, 230), stroke=3, stroke_color=INK)
    return lambda: sp(w, 200, f)


def s_bigtext(text, size=150, col=(244, 196, 64), w=None):
    w = w or int(size * 0.75 * len(text) + 80)
    def f(c):
        c.text(w / 2, size * 0.75, text, size, col, stroke=size * 0.06, stroke_color=INK)
    return lambda: sp(w, int(size * 1.5), f)


def s_ring_box():
    def f(c):
        c.shape([(20, 90), (180, 90), (170, 170), (30, 170)], (120, 30, 50), outline=5, tex=0.06)
        c.shape([(20, 90), (180, 90), (160, 20), (40, 20)], (150, 40, 60), outline=5, tex=0.06)
        c.ellipse(100, 95, 26, 20, (230, 190, 80), outline=4)
        c.shape([(85, 70), (115, 70), (125, 52), (100, 38), (75, 52)], (210, 240, 255), outline=4)
    return sp(200, 190, f)


def s_chest():
    def f(c):
        c.rect(40, 150, 360, 200, (150, 96, 50), outline=7, tex=0.1, shade=(1.15, .8))
        c.shape([(40, 150), (400, 150), (380, 70), (60, 70)], (170, 110, 60), outline=7, tex=0.1)
        for k in range(9): c.ellipse(80 + k * 36, 140 - (k % 2) * 16, 24, 18, (246, 200, 80), outline=4, seed=k)
        c.rect(200, 190, 40, 50, (220, 180, 80), outline=4)
        c.text(220, 300, 'FAMILY FORTUNE', 30, (250, 236, 200))
    return sp(440, 380, f)


def s_photo_parents():
    def f(c):
        c.rect(10, 10, 240, 200, (196, 156, 74), outline=5, tex=0.06)
        c.rect(30, 30, 200, 160, (220, 210, 190), outline=3)
        for k, x in enumerate((90, 170)):
            c.ellipse(x, 90, 34, 30, SKIN, outline=4)
            c.rect(x - 28, 120, 56, 70, [(90, 90, 120), (170, 90, 100)][k], outline=4)
    return sp(260, 220, f)


def s_calendar(year='1935'):
    def f(c):
        c.rect(20, 20, 380, 300, (246, 240, 226), outline=6, tex=0.03)
        c.rect(20, 20, 380, 80, (190, 60, 50), outline=5)
        c.text(210, 210, year, 130, (40, 30, 26))
    return lambda: sp(420, 340, f)


def s_typewriter():
    def f(c):
        c.shape([(30, 120), (330, 120), (360, 230), (0, 230)], (40, 40, 44), outline=6, tex=0.06, hi=(0.4, 0.3, 0.1))
        c.rect(60, 70, 240, 50, (60, 60, 66), outline=5)
        c.rect(100, 10, 160, 70, (250, 246, 236), outline=4)
        for k in range(3):
            for j in range(8): c.ellipse(70 + j * 32 + k * 8, 150 + k * 24, 10, 8, (220, 214, 200), outline=2)
    return sp(360, 240, f)


def s_flask():
    def f(c):
        c.shape([(50, 10), (70, 10), (70, 70), (110, 150), (10, 150), (50, 70)], (190, 230, 220), outline=5, tex=0.02)
        c.shape([(26, 120), (94, 120), (110, 150), (10, 150)], (110, 200, 120), outline=3)
    return sp(120, 160, f)


def s_box():
    def f(c):
        c.rect(20, 60, 300, 140, (120, 74, 46), outline=6, tex=0.1)
        c.shape([(20, 60), (320, 60), (300, 20), (40, 20)], (140, 90, 56), outline=6, tex=0.1)
        c.rect(150, 90, 40, 40, (220, 180, 80), outline=4)
    return sp(340, 220, f)


def s_newspaper(head, year, pic):
    def f(c):
        c.rect(20, 20, 420, 520, (244, 238, 222), outline=6, tex=0.05)
        c.text(230, 70, 'THE DAILY TIMES', 26, INK)
        c.ink([(40, 95), (420, 95)], 4)
        c.text(230, 150, head, 48 if len(head) < 11 else 40, (30, 26, 24))
        c.text(230, 205, year, 32, (170, 50, 40))
        c.rect(60, 240, 340, 180, (200, 196, 186), outline=4)
        if pic == 'line':
            for k in range(6): c.ellipse(90 + k * 50, 340, 18, 18, SKIN, outline=3); c.rect(78 + k * 50, 356, 24, 50, (90, 90, 100), outline=3)
        elif pic == 'plane':
            c.shape([(120, 330), (340, 300), (360, 320), (140, 350)], (110, 120, 110), outline=4); c.shape([(220, 300), (260, 260), (270, 330)], (110, 120, 110), outline=4)
        elif pic == 'chart':
            c.ink([(80, 270), (160, 300), (220, 290), (300, 380), (380, 400)], 7, color=(200, 50, 50))
        for k in range(4): c.ink([(60, 450 + k * 22), (400, 450 + k * 22)], 3, color=(150, 146, 136))
    return lambda: sp(460, 560, f)


def s_pillar():
    def f(c):
        c.rect(20, 0, 200, 2000, (226, 220, 206), outline=7, tex=0.05, shade=(1.15, 0.82), gradient_dir=(1, 0))
        for k in range(3): c.ink([(70 + k * 50, 40), (70 + k * 50, 1960)], 3, color=(190, 182, 166))
    return sp(240, 2000, f)


def s_jar():
    def f(c):
        c.shape([(40, 60), (220, 60), (240, 120), (240, 330), (20, 330), (20, 120)], (210, 232, 236), outline=6, smooth=1, tex=0.02, hi=(0.3, 0.3, 0.2))
        c.rect(50, 30, 160, 40, (170, 120, 70), outline=5)
        c.rect(50, 170, 160, 70, (250, 244, 226), outline=4)
        c.text(130, 205, 'DIVIDENDS', 22, INK)
    return sp(260, 350, f)


def s_coin():
    return sp(70, 70, lambda c: (c.ellipse(35, 35, 26, 26, (240, 196, 70), outline=5, shade=(1.2, .85)), c.text(35, 36, '$', 30, (160, 110, 30))))


def s_cup():
    def f(c):
        c.shape([(20, 30), (110, 30), (100, 110), (30, 110)], (240, 236, 226), outline=5)
        c.ink([(108, 50), (135, 62), (104, 92)], 5, smooth=1)
        c.ellipse(65, 32, 44, 10, (130, 80, 50), outline=3)
    return sp(150, 130, f)


def s_armchair_back():
    def f(c):
        c.shape([(20, 60), (60, 10), (300, 10), (340, 60), (340, 380), (20, 380)], (150, 60, 66), outline=7, smooth=1, tex=0.1, shade=(1.15, .8))
    return sp(360, 400, f)


def s_armchair_front():
    def f(c):
        c.shape([(0, 120), (70, 100), (80, 260), (290, 260), (290, 100), (360, 120), (360, 300), (330, 360), (30, 360), (0, 300)], (170, 70, 76), outline=7, smooth=1, tex=0.1, shade=(1.15, .8))
        c.ink([(60, 360), (50, 410)], 10, color=(90, 60, 40)); c.ink([(300, 360), (310, 410)], 10, color=(90, 60, 40))
    return sp(360, 420, f)


def s_envelope():
    def f(c):
        c.rect(20, 20, 300, 180, (246, 238, 214), outline=6, tex=0.04)
        c.ink([(20, 20), (170, 120), (320, 20)], 5)
        c.ellipse(170, 120, 22, 22, (180, 40, 40), outline=4)
        c.text(170, 172, 'MY WILL', 30, INK)
    return sp(340, 220, f)


def s_desk_front(w=900, col=(120, 76, 50)):
    def f(c):
        c.shape([(0, 30), (w, 30), (w - 10, 80), (10, 80)], mix(col, (255, 230, 200), .12), outline=7, tex=0.1, shade=(1.15, .85))
        c.rect(30, 80, w - 60, 360, col, outline=7, tex=0.1, shade=(1.05, .8))
        for x in (80, w - 280): c.rect(x, 120, 200, 260, mix(col, INK, .1), outline=4, tex=0.06)
    return lambda: sp(w, 460, f)


def s_counter_front():
    def f(c):
        c.shape([(0, 20), (1400, 20), (1390, 70), (10, 70)], (160, 110, 72), outline=7, tex=0.08)
        c.rect(30, 70, 1340, 500, (120, 76, 50), outline=7, tex=0.1, shade=(1.08, .8))
        for x in range(80, 1340, 260): c.rect(x, 120, 200, 400, (130, 84, 56), outline=4, tex=0.08)
    return sp(1400, 600, f)


def s_cake():
    def f(c):
        c.ellipse(260, 380, 230, 50, (246, 240, 232), outline=6)
        c.shape([(60, 380), (460, 380), (460, 220), (60, 220)], (244, 200, 210), outline=0, tex=0.04)
        c.ellipse(260, 380, 200, 40, (240, 180, 196), outline=6)
        c.shape([(60, 380), (60, 220), (460, 220), (460, 380)], (244, 200, 210), outline=6, closed=False, tex=0.04)
        c.ellipse(260, 220, 200, 40, (252, 240, 236), outline=6)
        for k in range(8): c.ellipse(90 + k * 48, 250 + (k % 2) * 6, 12, 18, (250, 250, 250), outline=3)
        c.ink([(70, 300), (160, 320), (260, 300), (360, 322), (450, 300)], 6, color=(200, 90, 110), smooth=2)
    return sp(520, 440, f)


def s_candle(ch):
    def f(c):
        c.text(70, 110, ch, 150, (120, 170, 220), stroke=6, stroke_color=INK)
        c.ink([(70, 18), (70, 34)], 4)
    return sp(140, 200, f)


def s_flame():
    def f(c):
        c.blob(40, 50, 30, 36, (255, 220, 120), alpha=160, blur=10)
        c.shape([(40, 10), (58, 50), (40, 76), (22, 50)], (255, 190, 70), outline=3, smooth=2, tex=0)
        c.shape([(40, 34), (48, 56), (40, 68), (32, 56)], (255, 246, 200), outline=0, smooth=2, tex=0)
    return sp(80, 90, f)


def s_smoke():
    def f(c):
        c.ink([(40, 190), (25, 150), (50, 110), (25, 70), (45, 20)], 8, color=(200, 196, 200), smooth=2, taper=True)
    return sp(80, 210, f)


def s_mortarboard():
    def f(c):
        c.shape([(10, 40), (100, 10), (190, 40), (100, 70)], (30, 30, 36), outline=5)
        c.rect(60, 55, 80, 34, (30, 30, 36), outline=5)
        c.ink([(100, 40), (160, 60), (165, 95)], 4, color=(230, 190, 70))
    return sp(200, 110, f)


def s_sparkle():
    def f(c):
        c.shape([(30, 0), (38, 22), (60, 30), (38, 38), (30, 60), (22, 38), (0, 30), (22, 22)], (255, 230, 130), outline=3, tex=0)
    return sp(60, 60, f)


def s_paper():
    def f(c):
        c.rect(10, 10, 220, 290, (250, 246, 236), outline=5, tex=0.03)
        for k in range(8): c.ink([(40, 60 + k * 28), (200, 60 + k * 28)], 3, color=(150, 146, 140))
        c.text(120, 36, 'LAST WILL', 22, INK)
    return sp(240, 310, f)


def s_chair_side(col=(100, 70, 50)):
    def f(c):
        c.rect(20, 10, 30, 300, col, outline=5)
        c.rect(20, 190, 200, 30, col, outline=5)
        c.rect(30, 220, 20, 150, col, outline=4); c.rect(190, 220, 20, 150, col, outline=4)
    return lambda: sp(240, 380, f)


def s_grocery():
    def f(c):
        c.shape([(20, 40), (150, 40), (160, 200), (10, 200)], (200, 170, 120), outline=5, tex=0.06)
        c.ellipse(60, 40, 24, 22, (110, 170, 90), outline=4); c.ellipse(110, 36, 20, 26, (240, 200, 90), outline=4)
    return sp(170, 210, f)


def s_cardigan():
    def f(c):
        c.shape([(40, 20), (90, 10), (130, 30), (170, 10), (220, 20), (250, 120), (215, 130), (210, 250), (50, 250), (45, 130), (10, 120)], (120, 170, 190), outline=6, smooth=1, tex=0.1, shade=(1.15, .8))
        for k in range(4): c.ellipse(130, 70 + k * 45, 7, 7, (250, 244, 230), outline=3)
    return sp(260, 270, f)


def s_hose_cloth():
    return sp(80, 60, lambda c: c.shape([(10, 10), (70, 14), (64, 50), (14, 46)], (240, 220, 120), outline=4, smooth=1))


def s_card_frame():
    """Big 'evidence card' frame for the lottery/husband/family inserts."""
    def f(c):
        c.ink([(10, 10), (1070, 10), (1070, 1900), (10, 1900), (10, 10)], 14, color=(250, 246, 236))
    return sp(1080, 1910, f)


# ===========================================================================
# Portugal 1925: Lisbon, London printer, banks, coup, prison
# ===========================================================================
def azulejo(c, x, y, w, h, base=(232, 236, 242), ink=(46, 90, 160)):
    c.rect(x, y, w, h, base, outline=5, tex=0.05)
    for yy in range(int(y) + 20, int(y + h) - 10, 60):
        for xx in range(int(x) + 20, int(x + w) - 10, 60):
            c.ink([(xx, yy + 15), (xx + 15, yy), (xx + 30, yy + 15), (xx + 15, yy + 30), (xx, yy + 15)], 2.6, color=ink, wob=0.1)


def street_lamp(c, x, ground, h=620, col=(40, 46, 44)):
    c.rect(x - 12, ground - h, 24, h, col, outline=4, tex=0.05)
    c.shape([(x - 44, ground - h), (x + 44, ground - h), (x + 30, ground - h - 70), (x - 30, ground - h - 70)], (250, 230, 160), outline=5, tex=0.02)
    c.blob(x, ground - h - 30, 120, 120, (255, 230, 160), alpha=70, blur=40)


def w_lisbon_street():
    w, h = 2400, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1100, top=(120, 176, 220), bot=(250, 226, 190))
    cloud(c, 300, 220, 1.0); cloud(c, 1700, 160, 0.8)
    for k, (x, bh, wall, roof) in enumerate(((0, 900, (236, 196, 120), (190, 90, 60)), (520, 1050, (240, 236, 226), (170, 80, 60)), (1120, 950, (214, 120, 100), (150, 70, 50)),
                                              (1660, 1080, (236, 222, 170), (180, 90, 60)), (2200, 900, (246, 240, 230), (170, 80, 60)))):
        top = 1700 - bh
        if k % 2: azulejo(c, x, top, 520, bh)
        else: c.rect(x, top, 520, bh, wall, outline=6, tex=0.08, shade=(1.08, .85))
        c.shape([(x - 20, top + 6), (x + 260, top - 120), (x + 540, top + 6)], roof, outline=6, tex=0.1)
        for yy in range(top + 80, 1500, 210):
            for xx in (x + 60, x + 210, x + 360):
                window(c, xx, yy, 100, 140, glass=(150, 190, 214))
                c.rect(xx - 20, yy + 140, 140, 18, (60, 60, 64), outline=3)  # iron balcony
        c.rect(x + 200, 1480, 120, 220, (90, 60, 44), outline=6, tex=0.06)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (176, 166, 150), outline=4, tex=0.12, shade=(1.05, .85))
    r = random.Random(25)
    for y in range(1720, h, 46):  # cobblestones
        for x in range(-20 + (y // 46 % 2) * 30, w, 60):
            c.ellipse(x + r.uniform(-4, 4), y, 26, 18, mix((190, 180, 164), (150, 140, 126), r.random()), outline=2.5, tex=0.06, wob=0.1, seed=x + y)
    for x in (0, w):
        pass
    c.ink([(0, 2050), (w, 2050)], 10, color=(120, 110, 100)); c.ink([(0, 2110), (w, 2110)], 10, color=(120, 110, 100))  # tram rails
    street_lamp(c, 420, 1720); street_lamp(c, 1960, 1720)
    return c.final(), WR


def w_basement():
    w, h = 1800, 2400
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (52, 46, 44), outline=0, tex=0.1)
    r = random.Random(3)
    for y in range(0, 1700, 110):  # stone wall
        for x in range(-60 + (y // 110 % 2) * 90, w, 180):
            c.rect(x + 6, y + 6, 168, 98, mix((86, 78, 72), (64, 58, 54), r.random()), outline=4, tex=0.12)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (60, 54, 50), outline=4, tex=0.12)
    c.ink([(900, 0), (900, 380)], 4, color=(30, 26, 24))
    c.ellipse(900, 410, 34, 44, (255, 236, 170), outline=4, tex=0)
    c.blob(900, 700, 700, 800, (255, 220, 150), alpha=60, blur=120)
    return c.final(), WR


def w_reis_office():
    w, h = 1800, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(120, 76, 56), wains=(80, 50, 36), floor=(90, 60, 44), floor_y=1700)
    window(c, 1100, 380, 520, 640, glass=(40, 50, 86))
    for k in range(9): c.ellipse(1140 + k * 55, 600 + (k % 3) * 90, 6, 6, (250, 220, 120), outline=0, tex=0)
    frame_pic(c, 200, 420, 340, 260, kind='landscape', inner=(150, 170, 140))
    lamp(c, 380, 1700, 520, shade_col=(80, 140, 90))
    c.blob(380, 1150, 420, 380, (255, 220, 140), alpha=70, blur=70)
    return c.final(), WR


def big_ben(c, x, ground, s=1.0, col=(120, 116, 120)):
    c.rect(x - 70 * s, ground - 1100 * s, 140 * s, 1100 * s, col, outline=6, tex=0.08)
    c.rect(x - 90 * s, ground - 1250 * s, 180 * s, 170 * s, col, outline=6, tex=0.08)
    c.ellipse(x, ground - 1165 * s, 60 * s, 60 * s, (240, 230, 200), outline=5, tex=0)
    c.ink([(x, ground - 1165 * s), (x, ground - 1205 * s)], 4); c.ink([(x, ground - 1165 * s), (x + 30 * s, ground - 1150 * s)], 4)
    c.shape([(x - 90 * s, ground - 1250 * s), (x + 90 * s, ground - 1250 * s), (x, ground - 1520 * s)], mix(col, INK, .2), outline=6, tex=0.08)


def w_london_street():
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(150, 160, 176), bot=(214, 210, 204))
    cloud(c, 200, 260, 1.2); cloud(c, 1300, 200, 1.0)
    big_ben(c, 300, 1500, 0.9)
    c.rect(700, 420, 1300, 1280, (150, 70, 56), outline=7, tex=0.1, shade=(1.08, .85))  # brick printer building
    for y in range(440, 1700, 40): c.ink([(706, y), (1994, y)], 1.6, color=(120, 56, 44), wob=0.2)
    for yy in (560, 860, 1160):
        for xx in (800, 1100, 1400, 1700):
            window(c, xx, yy, 160, 200, glass=(170, 190, 200))
    c.rect(820, 1380, 1060, 120, (30, 40, 34), outline=6, tex=0.04)
    c.text(1350, 1440, 'WATERLOW & SONS', 66, (236, 210, 140))
    c.rect(1250, 1520, 200, 180, (40, 30, 26), outline=6)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (150, 150, 150), outline=4, tex=0.1, shade=(1.05, .85))
    street_lamp(c, 620, 1720, 640, (30, 30, 30))
    return c.final(), WR


def w_waterlow_office():
    w, h = 1800, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(70, 104, 84), wains=(90, 60, 40), floor=(110, 70, 50), floor_y=1700, pattern='flowers', seed=4)
    shelves(c, 120, 500, 520, 1100)
    window(c, 900, 360, 640, 760, glass=(190, 200, 206))
    frame_pic(c, 1000, 1200, 300, 230, kind='landscape')
    return c.final(), WR


def press_machine(c, x, ground, s=1.0):
    c.rect(x, ground - 700 * s, 620 * s, 700 * s, (70, 76, 80), outline=7, tex=0.1, shade=(1.1, .8))
    for k in range(3):
        c.ellipse(x + 150 * s + k * 160 * s, ground - 420 * s, 70 * s, 70 * s, (130, 136, 140), outline=6, tex=0.06)
        c.ellipse(x + 150 * s + k * 160 * s, ground - 420 * s, 20 * s, 20 * s, (60, 60, 60), outline=3, tex=0)
    c.rect(x + 40 * s, ground - 640 * s, 540 * s, 90 * s, (180, 150, 80), outline=5, tex=0.05)
    c.ink([(x + 310 * s, ground - 700 * s), (x + 310 * s, 0)], 10 * s, color=(50, 40, 34))  # drive belt


def w_print_hall():
    w, h = 2400, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(150, 140, 120), wains=(100, 90, 76), floor=(96, 88, 78), floor_y=1700)
    for x in range(100, w, 500):  # skylights
        c.shape([(x, 0), (x + 300, 0), (x + 260, 200), (x + 40, 200)], (220, 230, 236), outline=5, tex=0.02)
        c.blob(x + 150, 600, 260, 600, (255, 250, 230), alpha=50, blur=80)
    press_machine(c, 120, 1700); press_machine(c, 1660, 1700, 0.95)
    for k in range(4): c.rect(900 + k * 150, 1560 - k * 10, 130, 140 + k * 10, (246, 240, 226), outline=4, tex=0.04)  # paper stacks
    return c.final(), WR


def w_portugal_map():
    w, h = 1400, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (96, 160, 200), outline=0, tex=0.05, shade=(1.08, .88))
    c.shape([(560, 0), (w, 0), (w, h), (700, h), (760, 1500), (720, 900), (640, 300)], (226, 206, 160), outline=7, smooth=1, tex=0.1)  # Spain
    c.shape([(420, 220), (640, 300), (720, 900), (760, 1500), (700, 1780), (460, 1760), (380, 1300), (330, 800), (360, 420)], (150, 196, 120), outline=8, smooth=1, tex=0.1)  # Portugal
    c.text(1020, 900, 'SPAIN', 70, (140, 120, 90))
    c.text(560, 900, 'PORTUGAL', 54, (40, 80, 40))
    c.ellipse(390, 1300, 16, 16, (200, 50, 50), outline=4, tex=0); c.text(390, 1360, 'LISBON', 36, INK)
    return c.final(), WR


def column(c, x, top, bottom, w=110, col=(230, 224, 210)):
    c.rect(x, top, w, bottom - top, col, outline=6, tex=0.06, shade=(1.08, .85), gradient_dir=(1, 0))
    for k in range(1, 4): c.ink([(x + k * w / 4, top + 30), (x + k * w / 4, bottom - 30)], 2.4, color=mix(col, INK, .25))
    c.rect(x - 20, top - 40, w + 40, 40, col, outline=5, tex=0.04); c.rect(x - 20, bottom, w + 40, 40, col, outline=5, tex=0.04)


def w_bank_hall():
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(226, 214, 190), wains=(150, 120, 90), floor=(200, 190, 176), floor_y=1700)
    for x in range(0, w, 160):
        for y in range(1700, h, 160):
            if (x // 160 + y // 160) % 2: c.rect(x, y, 160, 160, (120, 110, 100), outline=0, tex=0.04)
    for x in (120, 760, 1400): column(c, x, 300, 1660)
    c.rect(500, 160, 1000, 120, (60, 50, 40), outline=6, tex=0.05)
    c.text(1000, 220, 'BANCO DE PORTUGAL', 60, (236, 210, 140))
    c.ellipse(1000, 420, 120, 60, (250, 230, 160), outline=5); c.blob(1000, 460, 400, 300, (255, 236, 170), alpha=60, blur=60)
    return c.final(), WR


def w_reis_bank():
    w, h = 1800, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 900, top=(130, 180, 220), bot=(250, 232, 200))
    c.rect(100, 380, 1600, 1320, (236, 226, 204), outline=7, tex=0.07, shade=(1.06, .88))
    c.shape([(60, 400), (900, 140), (1740, 400)], (214, 204, 182), outline=7, tex=0.06)
    c.rect(220, 470, 1360, 150, (30, 60, 50), outline=6, tex=0.04)
    c.text(900, 520, 'BANCO ANGOLA', 70, (240, 214, 130)); c.text(900, 585, 'E METROPOLE', 48, (240, 214, 130))
    for x in (230, 560, 1130, 1460): column(c, x, 700, 1560, 110)
    c.rect(760, 1100, 280, 460, (80, 54, 40), outline=7, tex=0.06)
    for k in range(4): c.rect(40 + k * 30, 1560 + k * 35, 1720 - k * 60, 35, (220, 212, 196), outline=4, tex=0.04)  # steps
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (176, 166, 150), outline=4, tex=0.12)
    return c.final(), WR


def w_bop_facade():
    w, h = 1800, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 900, top=(110, 160, 210), bot=(246, 226, 196))
    c.rect(60, 300, 1680, 1400, (214, 206, 190), outline=7, tex=0.07, shade=(1.06, .86))
    c.rect(160, 340, 1480, 140, (60, 50, 40), outline=6, tex=0.05)
    c.text(900, 410, 'BANCO DE PORTUGAL', 74, (236, 210, 140))
    for x in range(160, 1700, 260): column(c, x, 560, 1580, 120, (236, 230, 218))
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (176, 166, 150), outline=4, tex=0.12)
    return c.final(), WR


def w_teller():
    w, h = 1600, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(196, 176, 140), wains=(100, 66, 44), floor=(70, 90, 80), floor_y=1700)
    c.ellipse(800, 420, 120, 120, (246, 236, 214), outline=7)
    c.ink([(800, 420), (800, 340)], 6); c.ink([(800, 420), (860, 450)], 6)
    frame_pic(c, 160, 460, 280, 210, kind='landscape')
    c.rect(1150, 420, 300, 360, (60, 40, 30), outline=6, tex=0.06)
    c.text(1300, 600, 'PORTO', 50, (236, 210, 140))
    return c.final(), WR


def w_lisbon_square():
    w, h = 2400, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1100, top=(90, 110, 140), bot=(220, 190, 160))
    c.rect(0, 600, w, 1100, (236, 212, 140), outline=6, tex=0.08, shade=(1.06, .85))  # yellow arcades (Praça do Comércio style)
    for x in range(40, w, 240):
        c.shape([(x, 1700), (x, 1300), (x + 90, 1200), (x + 180, 1300), (x + 180, 1700)], (90, 70, 50), outline=5, smooth=1, tex=0.06)
    for x in range(60, w, 240): window(c, x + 30, 760, 120, 160, glass=(150, 170, 190))
    c.rect(1100, 760, 200, 940, (120, 120, 124), outline=6, tex=0.1)  # statue plinth
    c.ellipse(1200, 700, 80, 70, (100, 110, 100), outline=6)
    for x in (400, 2000):
        c.rect(x, 300, 12, 600, (60, 50, 40), outline=3)
        c.shape([(x + 12, 300), (x + 260, 330), (x + 260, 460), (x + 12, 430)], (40, 110, 60), outline=5, tex=0.05)
        c.shape([(x + 12, 300), (x + 100, 310), (x + 100, 440), (x + 12, 430)], (200, 50, 50), outline=4, tex=0.05)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (196, 186, 170), outline=4, tex=0.12)
    return c.final(), WR


def w_prison():
    w, h = 1600, 2400
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (70, 72, 78), outline=0, tex=0.1)
    r = random.Random(9)
    for y in range(0, 1700, 120):
        for x in range(-50 + (y // 120 % 2) * 100, w, 200):
            c.rect(x + 5, y + 5, 190, 110, mix((96, 98, 104), (76, 78, 84), r.random()), outline=4, tex=0.1)
    c.rect(560, 300, 480, 360, (180, 200, 220), outline=7, tex=0.02)
    for k in range(5): c.ink([(600 + k * 100, 300), (600 + k * 100, 660)], 14, color=(40, 40, 46))
    c.shape([(560, 660), (1040, 660), (1300, 1700), (300, 1700)], (255, 250, 220), outline=0, tex=0, alpha=50)  # light beam
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (80, 80, 84), outline=4, tex=0.1)
    return c.final(), WR


WORLDS = dict(lisbon_street=w_lisbon_street, basement=w_basement, reis_office=w_reis_office, london_street=w_london_street,
              waterlow_office=w_waterlow_office, print_hall=w_print_hall, portugal_map=w_portugal_map, bank_hall=w_bank_hall,
              reis_bank=w_reis_bank, bop_facade=w_bop_facade, teller=w_teller, lisbon_square=w_lisbon_square, prison=w_prison,
              desk_top=w_desk_top)




# ================================================================= Salad Oil Swindle (1963) worlds
def oil_tank(c, x, ground, w=520, h=900, label='ALLIED', col=(240, 238, 230), rust=0.0, ladder=True):
    top = ground - h
    c.rect(x, top, w, h, col, outline=7, tex=0.06, shade=(1.12, .8), gradient_dir=(1, 0))
    for k in range(1, 5): c.ink([(x + 4, top + k * h / 5), (x + w - 4, top + k * h / 5)], 2.2, color=mix(col, INK, .18))  # weld seams
    c.shape([(x - 6, top + 8), (x + w / 2, top - 70), (x + w + 6, top + 8)], mix(col, INK, .06), outline=7, smooth=1, tex=0.05)  # dome roof
    if ladder:
        lx = x + w - 90
        c.ink([(lx, ground), (lx, top - 30)], 6, color=(90, 90, 96)); c.ink([(lx + 50, ground), (lx + 50, top - 30)], 6, color=(90, 90, 96))
        for y in range(int(top), int(ground), 46): c.ink([(lx, y), (lx + 50, y)], 4, color=(90, 90, 96))
    if label: c.text(x + w / 2 - 30, top + h * 0.35, label, int(w * 0.15), (190, 60, 50))
    if rust: c.blob(x + w * 0.3, ground - 80, w * 0.3, 60, (170, 110, 70), alpha=int(80 * rust), blur=30)


def w_tank_farm():
    w, h = 2600, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1300, top=(110, 160, 210), bot=(248, 216, 176))
    cloud(c, 300, 220, 1.1); cloud(c, 1500, 160, 0.9); cloud(c, 2300, 260, 0.8)
    r = random.Random(63)
    for i, x in enumerate(range(0, w, 150)):  # Manhattan skyline across the water
        bh = 180 + r.randint(0, 260) + (380 if 1100 < x < 1500 else 0)
        c.rect(x, 1080 - bh, 130, bh, [(150, 166, 186), (170, 182, 200), (140, 156, 178)][i % 3], outline=3, tex=0.03)
    c.shape([(0, 1080), (w, 1080), (w, 1180), (0, 1180)], (90, 140, 176), outline=3, tex=0.06, shade=(1.05, .9))  # river
    c.shape([(0, 1180), (w, 1180), (w, h), (0, h)], (150, 146, 132), outline=4, tex=0.12, shade=(1.05, .85))
    for k, x in enumerate((60, 660, 1300, 1940)):
        oil_tank(c, x, 1700, 540, 820 + (k % 2) * 80, 'ALLIED' if k in (1, 2) else '')
    for y in (1730, 1770):  # pipes along the ground
        c.ink([(0, y), (w, y)], 16, color=(110, 110, 116)); c.ink([(0, y - 5), (w, y - 5)], 4, color=(170, 170, 176))
    c.rect(1120, 1420, 160, 300, (130, 120, 110), outline=6, tex=0.06)  # small guard hut
    c.rect(1150, 1470, 100, 80, (180, 210, 226), outline=4)
    return c.final(), WR


def w_tank_top():
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1700, top=(96, 150, 206), bot=(240, 214, 186))
    cloud(c, 280, 300, 1.2); cloud(c, 1500, 220, 1.0)
    for x, top in ((-200, 1350), (1500, 1380)):  # neighbouring tank tops below
        c.shape([(x, top + 60), (x + 350, top), (x + 700, top + 60), (x + 700, 2600), (x, 2600)], (226, 224, 216), outline=6, tex=0.05, smooth=1)
    c.shape([(-100, 1760), (300, 1660), (1000, 1630), (1700, 1660), (2100, 1760), (2100, h), (-100, h)], (236, 234, 226), outline=7, smooth=1, tex=0.06, shade=(1.1, .85))
    c.ellipse(1000, 1700, 150, 46, (70, 66, 60), outline=7, tex=0.04)  # open hatch
    c.ellipse(1000, 1704, 120, 32, (24, 20, 16), outline=0, tex=0)
    c.shape([(1150, 1700), (1290, 1560), (1310, 1580), (1170, 1716)], (110, 110, 116), outline=6, tex=0.04)  # lid open
    for x in (360, 1640):  # railing
        c.ink([(x, 1690), (x, 1500)], 7, color=(90, 90, 96))
    c.ink([(360, 1500), (1640, 1500)], 7, color=(90, 90, 96)); c.ink([(360, 1590), (1640, 1590)], 5, color=(90, 90, 96))
    return c.final(), WR


def w_tank_base():
    w, h = 2200, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 700, top=(120, 120, 140), bot=(210, 190, 180))
    c.rect(-40, 120, 2280, 1580, (236, 234, 226), outline=7, tex=0.06, shade=(1.1, .85), gradient_dir=(1, 0))
    for y in range(320, 1700, 300): c.ink([(0, y), (w, y)], 2.4, color=(196, 192, 184))
    c.text(1100, 560, 'ALLIED', 200, (190, 60, 50))
    c.ink([(560, 1500), (560, 1700)], 40, color=(110, 110, 116))  # outlet pipe
    c.ellipse(560, 1440, 90, 90, (130, 130, 136), outline=7, tex=0.05)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (150, 146, 132), outline=4, tex=0.12)
    return c.final(), WR


def w_ny_bank():
    w, h = 2000, 2600
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(214, 206, 186), wains=(110, 80, 60), floor=(186, 176, 160), floor_y=1700)
    for x in range(0, w, 160):
        for y in range(1700, h, 160):
            if (x // 160 + y // 160) % 2: c.rect(x, y, 160, 160, (150, 140, 128), outline=0, tex=0.04)
    for x in (120, 1400):
        c.rect(x, 300, 110, 1400, (236, 230, 218), outline=6, tex=0.05, shade=(1.08, .85), gradient_dir=(1, 0))
    c.rect(560, 180, 880, 130, (40, 60, 50), outline=6, tex=0.05)
    c.text(1000, 245, 'LOANS', 80, (236, 214, 150))
    c.rect(700, 420, 600, 760, (60, 64, 70), outline=8, tex=0.06)  # vault door
    c.ellipse(1000, 800, 230, 230, (150, 156, 162), outline=8, tex=0.05)
    for k in range(6):
        a = k * math.pi / 3
        c.ink([(1000, 800), (1000 + 150 * math.cos(a), 800 + 150 * math.sin(a))], 12, color=(90, 94, 100))
    c.ellipse(1000, 800, 50, 50, (200, 180, 120), outline=6)
    return c.final(), WR


def w_amex_office():
    w, h = 1800, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(196, 206, 196), wains=(100, 76, 56), floor=(120, 100, 80), floor_y=1700)
    c.rect(1080, 520, 520, 1180, (130, 96, 66), outline=7, tex=0.07)  # door
    c.rect(1140, 600, 400, 360, (220, 232, 236), outline=5, tex=0.02)
    c.text(1340, 720, 'AMERICAN', 50, (40, 60, 110)); c.text(1340, 790, 'EXPRESS', 50, (40, 60, 110)); c.text(1340, 870, 'WAREHOUSING', 32, (40, 60, 110))
    for x in (120, 330):  # filing cabinets
        c.rect(x, 1060, 180, 640, (110, 120, 110), outline=6, tex=0.06)
        for k in range(4): c.rect(x + 20, 1090 + k * 150, 140, 120, (130, 140, 130), outline=3); c.ellipse(x + 90, 1140 + k * 150, 16, 6, (200, 190, 150), outline=2)
    c.ellipse(700, 420, 100, 100, (246, 236, 214), outline=7)
    c.ink([(700, 420), (700, 350)], 6); c.ink([(700, 420), (750, 445)], 6)
    return c.final(), WR


def w_blueprint():
    w, h = 1500, 2200
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (24, 52, 96), outline=0, tex=0.06, shade=(1.08, .85))
    for x in range(0, w, 100): c.ink([(x, 0), (x, h)], 1.6, color=(60, 96, 150), wob=0)
    for y in range(0, h, 100): c.ink([(0, y), (w, y)], 1.6, color=(60, 96, 150), wob=0)
    return c.final(), WR


def w_chart():
    w, h = 1500, 2200
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (26, 30, 34), outline=0, tex=0.05, shade=(1.08, .85))
    for y in range(500, 1800, 160): c.ink([(120, y), (1380, y)], 2, color=(60, 70, 76), wob=0)
    c.ink([(120, 400), (120, 1800), (1380, 1800)], 6, color=(200, 200, 190))
    return c.final(), WR


def w_wall_street():
    w, h = 2200, 2600
    c = Canvas(w, h, WR)
    sky(c, w, 1200, top=(140, 150, 166), bot=(226, 212, 196))
    c.rect(-20, 300, 1100, 1400, (210, 200, 182), outline=7, tex=0.07, shade=(1.08, .85))  # exchange facade
    c.shape([(-40, 320), (540, 120), (1120, 320)], (200, 190, 172), outline=7, tex=0.06)
    for x in range(40, 1080, 200): c.rect(x, 460, 100, 1160, (232, 226, 212), outline=6, tex=0.05, shade=(1.08, .85), gradient_dir=(1, 0))
    c.rect(1160, 420, 1060, 1280, (150, 120, 96), outline=7, tex=0.08, shade=(1.08, .85))  # brokerage building
    for yy in range(520, 1300, 190):
        for xx in (1240, 1480, 1720, 1960): window(c, xx, yy, 150, 140, glass=(180, 196, 210))
    c.rect(1240, 1380, 900, 110, (30, 40, 36), outline=6)
    c.text(1690, 1436, 'IRA HAUPT & CO.', 58, (236, 214, 150))
    c.rect(1600, 1520, 180, 180, (50, 36, 30), outline=6)
    c.shape([(0, 1700), (w, 1700), (w, h), (0, h)], (150, 150, 150), outline=4, tex=0.1, shade=(1.05, .85))
    c.rect(20, 1720, 300, 90, (40, 46, 50), outline=5); c.text(170, 1766, 'WALL ST', 44, (250, 250, 240))
    return c.final(), WR


def w_omaha_office():
    w, h = 1800, 2400
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(226, 214, 180), wains=(130, 100, 70), floor=(140, 110, 80), floor_y=1700)
    window(c, 1000, 360, 600, 700, glass=(180, 210, 230))
    c.shape([(1010, 900), (1200, 840), (1400, 880), (1590, 830), (1590, 1050), (1010, 1050)], (150, 190, 110), outline=4, tex=0.06)  # Nebraska fields
    shelves(c, 120, 520, 480, 1100)
    frame_pic(c, 260, 300, 220, 170, kind='landscape')
    return c.final(), WR


WORLDS = dict(tank_farm=w_tank_farm, tank_top=w_tank_top, tank_base=w_tank_base, ny_bank=w_ny_bank, amex_office=w_amex_office,
              blueprint=w_blueprint, chart=w_chart, wall_street=w_wall_street, omaha_office=w_omaha_office, desk_top=w_desk_top)


def s_moneybag(label='$'):
    def f(c):
        c.shape([(60, 120), (40, 230), (90, 290), (230, 290), (280, 230), (260, 120), (200, 90), (120, 90)], (176, 150, 96), outline=7, smooth=2, tex=0.1, shade=(1.1, .8))
        c.shape([(110, 96), (210, 96), (230, 40), (90, 40)], (176, 150, 96), outline=6, smooth=1, tex=0.1)
        c.ink([(100, 96), (220, 96)], 9, color=(120, 80, 50))
        c.text(160, 200, label, 110, (60, 110, 60))
    return sp(320, 320, f)


def s_receipt(amt='1,000,000 LBS'):
    def f(c):
        c.rect(20, 20, 360, 460, (250, 246, 230), outline=6, tex=0.05)
        c.text(200, 80, 'WAREHOUSE', 34, (40, 60, 110)); c.text(200, 120, 'RECEIPT', 34, (40, 60, 110))
        c.text(200, 200, 'SALAD OIL', 40, INK); c.text(200, 260, amt, 34, (150, 50, 40))
        for y in (320, 360, 400): c.ink([(60, y), (340, y)], 3, color=(170, 170, 170))
    return sp(400, 500, f)


def s_certified():
    def f(c):
        c.rect(20, 40, 460, 140, (0, 0, 0), outline=0, tex=0, alpha=0)
        c.shape([(30, 50), (470, 30), (480, 150), (40, 170)], (0, 0, 0), outline=0, tex=0, alpha=0)
        c.text(250, 100, 'CERTIFIED', 74, (40, 120, 70), angle=4, stroke=0)
        c.ink([(40, 46), (470, 26), (480, 150), (44, 172), (40, 46)], 9, color=(40, 120, 70))
    return sp(520, 200, f)


def s_rubber_stamp():
    def f(c):
        c.ellipse(110, 40, 46, 30, (150, 40, 40), outline=6, tex=0.06)
        c.rect(92, 60, 36, 90, (120, 76, 44), outline=5, tex=0.06)
        c.rect(40, 150, 140, 50, (60, 54, 48), outline=6, tex=0.05)
    return sp(220, 220, f)


def s_oil_bottle():
    def f(c):
        c.shape([(70, 110), (60, 330), (180, 330), (170, 110), (140, 80), (140, 30), (100, 30), (100, 80)], (236, 196, 70), outline=7, tex=0.04, shade=(1.15, .85), alpha=235)
        c.rect(96, 14, 48, 30, (190, 50, 40), outline=5)
        c.rect(62, 180, 116, 90, (250, 246, 230), outline=4); c.text(120, 210, 'SALAD', 24, (150, 50, 40)); c.text(120, 245, 'OIL', 30, (150, 50, 40))
    return sp(240, 350, f)


def s_dipstick(oil=0.0):
    def f(c):
        c.rect(40, 10, 24, 600, (200, 180, 140), outline=5, tex=0.08)
        for y in range(60, 600, 60): c.ink([(40, y), (56, y)], 3)
        if oil > 0: c.rect(40, 610 - 600 * oil, 24, 600 * oil, (226, 176, 40), outline=5, tex=0.02)
        if oil > 0: c.ellipse(52, 618, 10, 14, (226, 176, 40), outline=3)
    return sp(110, 640, f)


def s_check():
    def f(c):
        c.ink([(30, 110), (80, 160), (180, 40)], 30, color=INK); c.ink([(30, 110), (80, 160), (180, 40)], 18, color=(90, 210, 110))
    return sp(210, 200, f)


def s_glass():
    def f(c):
        c.shape([(40, 40), (240, 40), (220, 380), (60, 380)], (210, 230, 240), outline=7, tex=0.02, alpha=120)
        c.shape([(52, 160), (228, 160), (220, 374), (62, 374)], (90, 160, 220), outline=0, tex=0.03)  # water
        c.shape([(50, 120), (230, 120), (228, 160), (52, 160)], (236, 186, 50), outline=0, tex=0.03)  # oil on top
        c.ink([(50, 120), (230, 120)], 4); c.ink([(52, 160), (228, 160)], 3, color=(160, 120, 40))
    return sp(280, 420, f)


def s_tank_cut(fill=1.0, oil=0.08):
    """Cutaway of one tank: blue water below, a thin gold oil band on top. fill 0..1 animates the pour."""
    def f(c):
        c.rect(40, 120, 520, 760, (30, 60, 100), outline=8, tex=0.03)
        lvl = 880 - 700 * fill
        if fill > 0:
            wtop = lvl + 700 * oil * fill
            c.rect(44, wtop, 512, 876 - wtop, (70, 140, 210), outline=0, tex=0.04)
            c.rect(44, lvl, 512, wtop - lvl, (236, 186, 50), outline=0, tex=0.03)
            c.ink([(44, lvl), (556, lvl)], 5); c.ink([(44, wtop), (556, wtop)], 3, color=(160, 120, 40))
        c.shape([(34, 128), (300, 40), (566, 128)], (240, 238, 230), outline=8, smooth=1, tex=0.04)
        c.ink([(40, 120), (40, 880), (560, 880), (560, 120)], 9)
    return sp(600, 920, f)


def s_valve():
    def f(c):
        c.ellipse(150, 150, 120, 120, (190, 50, 40), outline=8, tex=0.05)
        c.ellipse(150, 150, 84, 84, (0, 0, 0), outline=0, tex=0, alpha=0)
        for k in range(4):
            a = k * math.pi / 2
            c.ink([(150, 150), (150 + 110 * math.cos(a), 150 + 110 * math.sin(a))], 16, color=(160, 40, 34))
        c.ellipse(150, 150, 30, 30, (120, 120, 126), outline=6)
    return sp(300, 300, f)


def s_splash():
    def f(c):
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.28
            c.ink([(200, 380), (200 + 170 * math.cos(a), 380 + 220 * math.sin(a))], 34 - abs(k - 4) * 3, color=(90, 160, 230))
        c.ellipse(200, 380, 160, 60, (110, 180, 236), outline=6, tex=0.04)
        for k in range(10):
            c.ellipse(60 + k * 32, 80 + (k % 3) * 30, 14, 18, (120, 190, 240), outline=4)
    return sp(400, 460, f)


def s_phone():
    def f(c):
        c.rect(30, 120, 240, 130, (30, 30, 34), outline=6, tex=0.04)
        c.ellipse(150, 170, 46, 46, (220, 220, 220), outline=5)
        c.shape([(20, 100), (80, 50), (220, 50), (280, 100), (260, 120), (40, 120)], (30, 30, 34), outline=6, smooth=1, tex=0.04)
    return sp(300, 270, f)


def s_sign_fall():
    def f(c):
        c.rect(10, 10, 900, 110, (30, 40, 36), outline=6)
        c.text(455, 66, 'IRA HAUPT & CO.', 58, (236, 214, 150))
    return sp(920, 130, f)


# ---------------------------------------------------------------- props (2 px per world px)
def s_escudo(serial='1A 00427', hl=False):
    """The 500-escudo 'Vasco da Gama' style note (stylised, not a copy)."""
    def f(c):
        c.rect(10, 10, 520, 260, (190, 160, 200), outline=6, tex=0.05, shade=(1.04, .9))
        c.rect(26, 26, 488, 228, (214, 196, 222), outline=3, tex=0.03)
        c.ellipse(140, 140, 70, 82, (170, 140, 180), outline=4, tex=0.04)
        c.ellipse(140, 130, 34, 38, (226, 214, 230), outline=3, tex=0)  # portrait medallion
        c.shape([(110, 200), (170, 200), (180, 168), (100, 168)], (226, 214, 230), outline=3, tex=0)
        c.text(380, 70, 'BANCO DE PORTUGAL', 26, (70, 40, 80))
        c.text(380, 150, '500', 80, (90, 50, 100))
        c.text(380, 210, 'ESCUDOS', 30, (70, 40, 80))
        c.rect(300, 228, 220, 34, (255, 230, 120) if hl else (226, 214, 230), outline=3, tex=0)
        c.text(410, 245, serial, 22, (190, 30, 30) if hl else (70, 40, 80))
    return lambda: sp(540, 280, f)


def s_suitcase():
    def f(c):
        c.shape([(110, 40), (190, 40), (190, 70), (176, 70), (176, 54), (124, 54), (124, 70), (110, 70)], (60, 40, 30), outline=4, tex=0)
        c.rect(20, 70, 260, 170, (130, 84, 50), outline=6, tex=0.08, shade=(1.12, .82))
        c.ink([(20, 150), (280, 150)], 4)
        for x in (60, 240): c.rect(x - 10, 66, 20, 28, (200, 170, 80), outline=3, tex=0)
    return sp(300, 260, f)


def s_magnifier():
    def f(c):
        c.ink([(150, 150), (250, 250)], 26, color=(80, 50, 34))
        c.ellipse(100, 100, 80, 80, (200, 226, 240), outline=10, tex=0, hi=(0.35, 0.3, 0.2))
    return sp(280, 280, f)


def s_handpress():
    def f(c):
        c.rect(40, 200, 320, 120, (80, 70, 64), outline=6, tex=0.1)
        c.rect(80, 60, 30, 150, (60, 54, 50), outline=4); c.rect(290, 60, 30, 150, (60, 54, 50), outline=4)
        c.rect(70, 40, 260, 40, (90, 80, 72), outline=5, tex=0.06)
        c.ink([(200, 40), (200, 0), (330, -10)], 10, color=(50, 44, 40))
        c.rect(120, 170, 160, 30, (240, 236, 226), outline=3)
    return sp(400, 340, f)


def s_contract(title='CONTRACT'):
    def f(c):
        c.rect(14, 14, 300, 400, (248, 242, 226), outline=5, tex=0.04, shade=(1.03, .92))
        c.text(164, 60, title, 30, INK)
        c.text(164, 96, 'BANCO DE PORTUGAL', 18, (120, 40, 40))
        for k in range(8): c.ink([(44, 140 + k * 26), (284, 140 + k * 26)], 2, color=(150, 140, 120))
        c.ink([(60, 370), (100, 352), (140, 372), (190, 350)], 3.5, color=(30, 40, 110), smooth=1)
    return lambda: sp(330, 430, f)


def s_seal(stamped=False):
    def f(c):
        if stamped:
            c.ellipse(110, 110, 86, 86, (190, 40, 40), outline=0, tex=0.1, alpha=200)
            c.text(110, 110, 'BANCO DE PORTUGAL', 14, (250, 230, 230))
        else:
            c.rect(80, 20, 60, 120, (120, 70, 40), outline=5, tex=0.08)
            c.ellipse(110, 30, 40, 26, (140, 84, 50), outline=5, tex=0.06)
            c.rect(40, 140, 140, 50, (60, 50, 44), outline=5, tex=0.05)
    return lambda: sp(220, 220, f)


def s_pen():
    def f(c):
        c.ink([(20, 160), (150, 30)], 14, color=(30, 30, 40)); c.ink([(150, 30), (166, 14)], 6, color=(200, 170, 80))
    return sp(180, 180, f)


def s_plate():
    def f(c):
        c.rect(14, 14, 300, 180, (200, 140, 90), outline=6, tex=0.1, hi=(0.3, 0.3, 0.2))
        c.text(164, 104, '500', 70, (150, 96, 60))
    return sp(330, 210, f)


def s_ream():
    def f(c):
        for k in range(5): c.rect(14 + k * 3, 120 - k * 22, 280, 26, (250, 246, 236), outline=3, tex=0.02)
        c.rect(14, 40, 280, 40, (190, 60, 60), outline=4, tex=0.04)
    return sp(320, 170, f)


def s_inkcan():
    def f(c):
        c.rect(30, 50, 180, 170, (60, 50, 90), outline=6, tex=0.06, shade=(1.15, .8))
        c.ellipse(120, 50, 90, 22, (40, 30, 70), outline=5)
        c.text(120, 140, 'INK', 40, (240, 230, 200))
    return sp(240, 240, f)


def s_tram():
    def f(c):
        c.rect(30, 80, 700, 300, (240, 196, 60), outline=8, tex=0.06, shade=(1.12, .85))
        c.rect(30, 50, 700, 40, (220, 220, 210), outline=6)
        for x in range(70, 700, 130): c.rect(x, 120, 100, 110, (180, 210, 226), outline=5, tex=0.02)
        c.rect(30, 300, 700, 30, (200, 60, 50), outline=4)
        c.text(380, 270, '28', 50, (40, 40, 40))
        for x in (170, 590): c.ellipse(x, 390, 44, 44, (50, 44, 44), outline=6)
        c.ink([(380, 50), (380, 0)], 6)
    return sp(760, 440, f)


def s_scissors():
    def f(c):
        c.ellipse(50, 150, 34, 24, (200, 60, 60), outline=6, tex=0); c.ellipse(50, 70, 34, 24, (200, 60, 60), outline=6, tex=0)
        c.shape([(80, 140), (260, 100), (90, 120)], (210, 214, 220), outline=4, tex=0)
        c.shape([(80, 80), (260, 110), (90, 100)], (190, 196, 204), outline=4, tex=0)
    return sp(280, 220, f)


def s_bars():
    def f(c):
        for k in range(7): c.rect(20 + k * 150, 0, 34, 1900, (50, 52, 58), outline=5, tex=0.06, hi=(0.4, 0.5, 0.15))
        c.rect(0, 300, 1000, 40, (50, 52, 58), outline=5); c.rect(0, 1500, 1000, 40, (50, 52, 58), outline=5)
    return sp(1000, 1920, f)


def s_crack():
    def f(c):
        r = random.Random(5)
        for k in range(9):
            a = k * 0.7 + r.uniform(0, 0.4)
            pts = [(270, 140)]
            for j in range(1, 5):
                pts.append((270 + math.cos(a) * j * 70 + r.uniform(-14, 14), 140 + math.sin(a) * j * 40 + r.uniform(-10, 10)))
            c.ink(pts, 5, color=(30, 24, 28), wob=0.2)
    return sp(540, 280, f)


def s_pie():
    def f(c):
        c.ellipse(150, 150, 130, 130, (150, 196, 120), outline=7, tex=0.04)
        c.shape([(150, 150), (150, 20), (166, 21)], (230, 60, 60), outline=4, tex=0)
    return sp(300, 300, f)
