"""Code-painted worlds and prop sprites for the Jimmy Zhong short (same painted 2D grammar as the Grace film)."""
from props import *  # noqa: F401,F403  (sky, tree, house, window, lamp, plant, table, curtain, rug, sp, s_* ...)

FLOOR = 1640
BTCF = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


# ================================================================= helpers
def tiles(c, x0, y0, x1, y1, col, size=90, grout=None):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, outline=0, tex=0.05, shade=(1.06, 0.88))
    g = grout or mix(col, INK, .25)
    y = y0
    while y < y1:
        c.ink([(x0, y), (x1, y)], 2.2, color=g, wob=0.05); y += size
    x = x0
    while x < x1:
        c.ink([(x, y0), (x, y1)], 2.2, color=g, wob=0.05); x += size


def shade_overlay(c, col=(20, 24, 50), alpha=120):
    lay = Image.new('RGBA', c.px, col + (alpha,))
    c.img.alpha_composite(lay)


def blinds(c, x, y, w, h, col=(236, 228, 210), light=(250, 240, 200)):
    c.rect(x - 10, y - 10, w + 20, h + 20, (120, 100, 80), outline=6)
    c.rect(x, y, w, h, light, outline=3, tex=0.02)
    for k in range(int(h // 34)):
        c.shape([(x, y + k * 34), (x + w, y + k * 34), (x + w, y + k * 34 + 22), (x, y + k * 34 + 22)], col, outline=2.5, tex=0.03)


def filing_cabinet(c, x, ground, col=(126, 136, 130), drawers=4, w=200):
    h = drawers * 130 + 30
    c.rect(x, ground - h, w, h, col, outline=6, tex=0.06, shade=(1.1, .85))
    for k in range(drawers):
        c.rect(x + 18, ground - h + 22 + k * 130, w - 36, 108, mix(col, (255, 255, 255), .08), outline=3.5)
        c.rect(x + w / 2 - 40, ground - h + 60 + k * 130, 80, 16, (210, 200, 170), outline=2.5)
        c.rect(x + w / 2 - 28, ground - h + 34 + k * 130, 56, 20, (248, 244, 230), outline=2)


def monitor_box(c, x, y, w, h, screen=(30, 34, 44), stand=True):
    if stand:
        c.rect(x + w / 2 - 22, y + h, 44, 70, (60, 60, 66), outline=5)
        c.shape([(x + w / 2 - 110, y + h + 70), (x + w / 2 + 110, y + h + 70), (x + w / 2 + 90, y + h + 50), (x + w / 2 - 90, y + h + 50)], (60, 60, 66), outline=5)
    c.rect(x, y, w, h, (48, 48, 54), outline=7, tex=0.04, shade=(1.15, .85))
    c.rect(x + 18, y + 18, w - 36, h - 36, screen, outline=4, tex=0.02)


def poster(c, x, y, w, h, bg, title, sub=None, tcol=(250, 244, 230), angle=0):
    c.rect(x, y, w, h, bg, outline=6, tex=0.08)
    c.text(x + w / 2, y + h * 0.42, title, w * 0.16, tcol, stroke=2, stroke_color=INK)
    if sub: c.text(x + w / 2, y + h * 0.7, sub, w * 0.08, tcol)
    for px, py in ((x + 14, y + 14), (x + w - 14, y + 14)): c.ellipse(px, py, 7, 7, (200, 60, 50), outline=2, tex=0)


def blanket_pile(c, cx, ground, w=420):
    cols = [(196, 92, 84), (92, 132, 170), (226, 190, 96), (140, 170, 120)]
    for k in range(4):
        y = ground - 40 - k * 46
        c.shape([(cx - w / 2 + k * 14, y + 40), (cx - w / 2 + 6 + k * 14, y + 6), (cx, y - 6 + (k % 2) * 8), (cx + w / 2 - k * 12, y + 4), (cx + w / 2 - k * 14 + 4, y + 40)],
                cols[k], outline=5, smooth=1, tex=0.12, shade=(1.15, .82))
        for j in range(3): c.ink([(cx - w * 0.3 + j * w * 0.25, y + 12), (cx - w * 0.26 + j * w * 0.25, y + 34)], 2.5, color=mix(cols[k], INK, .4))


# ================================================================= worlds (portrait-friendly, 1 world px = 1.25 art px)
def bathroom(night):
    w, h = 1700, 2000
    c = Canvas(w, h, WR)
    tiles(c, 0, 0, w, FLOOR, (176, 204, 206), 110)
    c.shape([(0, 0), (w, 0), (w, 420), (0, 420)], (232, 224, 206), outline=0, tex=0.05)  # painted upper wall
    c.ink([(0, 420), (w, 420)], 7)
    tiles(c, 0, FLOOR, w, h, (150, 140, 132), 120)
    c.ink([(0, FLOOR), (w, FLOOR)], 7)
    # sink + mirror (left)
    c.rect(120, 520, 330, 420, (214, 228, 232), outline=7, tex=0.02, hi=(0.3, 0.25, 0.25))
    c.ink([(170, 580), (260, 660)], 6, color=(250, 252, 252)); c.ink([(200, 600), (300, 700)], 4, color=(250, 252, 252))
    c.shape([(90, 1090), (480, 1090), (440, 1200), (130, 1200)], (240, 240, 236), outline=7, tex=0.03, shade=(1.1, .85))
    c.rect(255, 1200, 60, 440, (220, 220, 216), outline=6)
    c.ink([(285, 1060), (285, 1010), (330, 1010)], 9, color=(170, 176, 180))
    # towel rail
    c.ink([(520, 700), (700, 700)], 9, color=(170, 176, 180))
    c.shape([(540, 700), (680, 700), (670, 960), (550, 960)], (220, 120, 110), outline=6, tex=0.1, shade=(1.1, .85))
    # closet frame (right), inside shelves
    X0, X1, TOP = 820, 1580, 360
    c.rect(X0 - 30, TOP - 30, X1 - X0 + 60, FLOOR - TOP + 30, (246, 240, 226), outline=7, tex=0.03)
    c.rect(X0, TOP, X1 - X0, FLOOR - TOP, (98, 84, 74), outline=6, tex=0.08, shade=(1.0, 0.7))
    for sy in (620, 900, 1180):
        c.rect(X0 + 10, sy, X1 - X0 - 20, 26, (200, 170, 130), outline=5, tex=0.06)
    # folded towels / boxes on shelves
    cols = [(230, 230, 222), (126, 168, 196), (232, 196, 120), (196, 120, 130)]
    for i, sy in enumerate((620, 900, 1180)):
        for j in range(3):
            x = X0 + 50 + j * 230
            for k in range(3):
                c.rect(x, sy - 46 - k * 44, 180, 44, cols[(i + j + k) % 4], outline=4, tex=0.06)
    blanket_pile(c, 1200, FLOOR - 4, 560)
    # toilet between sink and closet
    c.shape([(560, 1380), (740, 1380), (730, 1520), (700, FLOOR), (600, FLOOR), (570, 1520)], (244, 244, 240), outline=6, smooth=1, tex=0.02, shade=(1.1, .85))
    c.rect(560, 1150, 180, 230, (240, 240, 236), outline=6, tex=0.02)
    c.ellipse(650, 1385, 100, 30, (250, 250, 248), outline=5)
    c.rect(760, 900, 40, 64, (250, 248, 240), outline=4); c.rect(772, 916, 16, 30, (220, 216, 206), outline=2)
    c.blob(1200, FLOOR - 8, 420, 40, (0, 0, 0), alpha=70, blur=20)
    # bath mat
    rug(c, 520, 1800, 260, 70, col=(120, 160, 190), border=(236, 232, 220))
    if night:
        shade_overlay(c, (16, 22, 52), 150)
    return c.final(), WR


def w_closet_night(): return bathroom(True)
def w_closet_lit(): return bathroom(False)


def jimmy_room(night=True):
    w, h = 1900, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(92, 96, 140) if night else (176, 190, 214), wains=(70, 66, 96) if night else (120, 120, 150), floor=(120, 92, 74), floor_y=FLOOR)
    # window with moon + city
    window(c, 140, 360, 420, 440, glass=(36, 46, 90) if night else (170, 205, 225))
    if night:
        c.ellipse(450, 450, 44, 44, (250, 240, 200), outline=4)
        for k in range(7): c.rect(170 + k * 52, 640 - (k * 37 % 90), 40, 140 + (k * 37 % 90), (50, 58, 96), outline=2)
    poster(c, 690, 300, 260, 340, (36, 40, 52), 'HACK', 'THE PLANET', (110, 220, 140))
    poster(c, 1000, 380, 220, 280, (230, 120, 60), '</>', None)
    # bed (left)
    c.rect(60, 1240, 640, 200, (86, 120, 170), outline=7, tex=0.1, shade=(1.1, .8))
    c.rect(40, 1180, 60, 460, (130, 90, 60), outline=6); c.rect(60, 1440, 640, 70, (130, 90, 60), outline=6)
    c.ellipse(220, 1215, 120, 50, (240, 236, 226), outline=5)
    # desk (right) with monitor + tower + lamp
    table(c, 1050, 1180, 760, 44, 420, (150, 104, 70))
    monitor_box(c, 1180, 760, 520, 360, screen=(22, 26, 34))
    c.rect(1720, 900, 110, 280, (50, 50, 56), outline=6, tex=0.05)
    c.ellipse(1775, 960, 10, 10, (90, 230, 140), outline=0)
    c.rect(1240, 1150, 400, 30, (70, 70, 76), outline=4)  # keyboard
    if night:
        c.blob(1440, 940, 420, 300, (120, 200, 255), alpha=60, blur=60)  # screen glow
    # cans / mess
    for k, x in enumerate((1110, 1150, 1700)):
        c.rect(x, 1110, 34, 70, [(220, 60, 60), (60, 160, 220), (240, 200, 60)][k], outline=4)
    rug(c, 900, 1820, 420, 110, col=(130, 90, 120))
    return c.final(), WR


def w_room_night(): return jimmy_room(True)


def w_screen():
    """Close-up desk: big monitor filling the upper frame (UI is drawn on top in screen space)."""
    w, h = 1300, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (52, 54, 82), outline=0, tex=0.05, shade=(1.05, 0.8))
    c.blob(650, 760, 700, 600, (110, 170, 240), alpha=70, blur=80)
    monitor_box(c, 70, 260, 1160, 900, screen=(16, 18, 24), stand=True)
    c.shape([(0, 1400), (w, 1400), (w, h), (0, h)], (140, 98, 66), outline=7, tex=0.12, shade=(1.15, .8))
    c.rect(200, 1470, 900, 90, (60, 60, 66), outline=6, tex=0.04)
    for r in range(3):
        for k in range(14): c.rect(220 + k * 62, 1480 + r * 26, 54, 20, (90, 90, 98), outline=2, tex=0)
    c.ellipse(1150, 1560, 60, 34, (60, 60, 66), outline=5)
    c.rect(60, 1440, 90, 110, (240, 240, 236), outline=5); c.ellipse(105, 1440, 45, 14, (90, 60, 40), outline=4)
    return c.final(), WR


def w_monitor_2019():
    w, h = 1300, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (214, 200, 176), outline=0, tex=0.05, shade=(1.08, 0.86))
    plant(c, 1120, 1400, 0.9)
    monitor_box(c, 70, 260, 1160, 900, screen=(246, 248, 250), stand=True)
    c.shape([(0, 1400), (w, 1400), (w, h), (0, h)], (186, 150, 110), outline=7, tex=0.1, shade=(1.15, .82))
    c.rect(200, 1470, 900, 90, (220, 222, 226), outline=6, tex=0.04)
    for r in range(3):
        for k in range(14): c.rect(220 + k * 62, 1480 + r * 26, 54, 20, (240, 240, 244), outline=2, tex=0)
    return c.final(), WR


def georgia_house(night):
    w, h = 2000, 2000
    c = Canvas(w, h, WR)
    G = 1560
    if night:
        sky(c, w, G, top=(16, 20, 50), bot=(60, 64, 110))
        c.ellipse(1650, 300, 70, 70, (250, 242, 210), outline=4)
        for x, y in ((200, 200), (520, 120), (900, 260), (1300, 140), (1800, 520), (760, 420)): c.ellipse(x, y, 5, 5, (250, 240, 200), outline=0)
    else:
        sky(c, w, G, top=(120, 176, 220), bot=(236, 226, 196))
        cloud(c, 200, 250, 1.1); cloud(c, 1300, 180, 0.9)
    c.shape([(0, G - 40), (w, G - 40), (w, h), (0, h)], (104, 156, 92) if not night else (40, 70, 60), outline=0, tex=0.1, shade=(1.1, .8))
    tree(c, 170, G - 30, 700, col=(98, 146, 88), seed=4)
    # two-storey brick house
    X, HW = 460, 1100
    c.rect(X, G - 1000, HW, 960, (186, 98, 78), outline=7, tex=0.12, shade=(1.08, .86))
    for yy in range(G - 980, G - 40, 40):
        for xx in range(X + (yy // 40 % 2) * 40, X + HW, 80):
            c.ink([(xx, yy), (xx, yy + 40)], 1.6, color=(150, 76, 60), wob=0.05)
        c.ink([(X, yy), (X + HW, yy)], 1.6, color=(150, 76, 60), wob=0.05)
    c.shape([(X - 60, G - 990), (X + HW / 2, G - 1330), (X + HW + 60, G - 990)], (70, 70, 84), outline=7, tex=0.1, shade=(1.15, .8))
    glass = (250, 214, 130) if night else (170, 205, 225)
    for wx, wy in ((X + 120, G - 880), (X + 460, G - 880), (X + 800, G - 880), (X + 120, G - 480), (X + 800, G - 480)):
        window(c, wx, wy, 180, 220, glass=glass)
        c.rect(wx - 40, wy - 10, 30, 240, (40, 60, 70), outline=4); c.rect(wx + 190, wy - 10, 30, 240, (40, 60, 70), outline=4)
    c.rect(X + 470, G - 400, 160, 360, (40, 70, 80), outline=7, tex=0.06)
    c.ellipse(X + 600, G - 220, 9, 9, (230, 190, 80), outline=2, tex=0)
    c.rect(X + 440, G - 40, 220, 40, (200, 196, 190), outline=5)
    for bx in (X + 60, X + 340, X + 760, X + 1000): bush(c, bx, G - 30, 200, col=(86, 132, 80) if not night else (40, 70, 56), seed=int(bx))
    # neighbour houses at the edges (so it reads as a real street)
    house(c, -260, G - 30, 520, 380, wall=(226, 218, 200) if not night else (90, 92, 110), roof=(90, 80, 80), door=(120, 60, 50), chimney=False)
    house(c, 1760, G - 30, 520, 360, wall=(206, 222, 230) if not night else (80, 88, 110), roof=(110, 70, 60), door=(60, 90, 70), chimney=False)
    # sidewalk + street + curb
    c.shape([(0, 1800), (w, 1800), (w, 1880), (0, 1880)], (206, 202, 196) if not night else (96, 96, 108), outline=5, tex=0.08)
    c.shape([(0, 1880), (w, 1880), (w, h), (0, h)], (90, 92, 98) if not night else (44, 46, 56), outline=6, tex=0.1, shade=(1.05, .85))
    for x in range(40, w, 260): c.rect(x, 1950, 140, 18, (240, 220, 120), outline=0, tex=0.03)
    # driveway + parked car
    c.shape([(X + 820, G - 20), (X + 1100, G - 20), (X + 1200, 1800), (X + 760, 1800)], (196, 190, 180) if not night else (84, 84, 96), outline=5, tex=0.06)
    car(c, X + 720, 1760, col=(60, 90, 140) if not night else (40, 56, 90))
    # front path
    c.shape([(X + 450, G), (X + 650, G), (X + 700, 1800), (X + 400, 1800)], (210, 200, 180) if not night else (90, 90, 100), outline=5, tex=0.06)
    # street lamp
    c.ink([(1880, 1800), (1880, 1100), (1800, 1060)], 12, color=(70, 74, 80))
    c.shape([(1760, 1050), (1830, 1050), (1820, 1085), (1770, 1085)], (240, 230, 190) if night else (200, 200, 196), outline=5)
    if night: c.blob(1795, 1300, 260, 420, (255, 220, 140), alpha=60, blur=60)
    c.rect(1700, G - 260, 26, 230, (110, 80, 60), outline=5); c.rect(1650, G - 320, 130, 80, (60, 90, 130), outline=6)
    c.text(1715, G - 280, '2525', 26, (250, 244, 230))
    if night:
        c.blob(X + 550, G - 700, 700, 600, (10, 10, 30), alpha=60, blur=60)
        for wx, wy in ((X + 120, G - 880), (X + 460, G - 880), (X + 800, G - 480)): c.blob(wx + 90, wy + 300, 160, 120, (255, 210, 120), alpha=50, blur=40)
    else:
        c.blob(1500, 300, 600, 400, (255, 240, 200), alpha=60, blur=80)
    return c.final(), WR


def w_house_day(): return georgia_house(False)
def w_house_night(): return georgia_house(True)


def w_living():
    w, h = 1800, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(198, 182, 156), wains=(120, 96, 80), floor=(130, 96, 70), floor_y=FLOOR, pattern='stripes')
    window(c, 1180, 420, 460, 440, glass=(30, 36, 70))
    c.ellipse(1520, 520, 30, 30, (250, 240, 200), outline=3)
    frame_pic(c, 260, 420, 300, 220, kind='landscape', inner=(170, 200, 220))
    # sofa: tall back, seat top at y=1540, front down to the floor
    c.blob(540, FLOOR, 520, 40, (0, 0, 0), alpha=80, blur=20)
    c.rect(120, 1150, 840, 410, (136, 82, 92), outline=7, tex=0.1, shade=(1.12, .85))          # back
    for k in range(3): c.rect(170 + k * 255, 1190, 235, 330, (146, 90, 100), outline=5, tex=0.1, shade=(1.1, .88))  # back cushions
    c.rect(150, 1520, 780, 70, (150, 92, 104), outline=6, tex=0.1, shade=(1.15, .85))          # seat cushion top
    c.rect(150, 1580, 780, 60, (116, 66, 78), outline=6, tex=0.1, shade=(1.05, .8))           # seat front
    for x in (80, 900): c.rect(x, 1340, 110, 300, (120, 70, 82), outline=7, tex=0.1, shade=(1.12, .8))  # arms
    for x in (110, 950): c.rect(x, 1640, 30, 20, (60, 40, 30), outline=3)
    # ransacked: open drawer, scattered papers, tipped lamp
    c.rect(1280, 1300, 360, 340, (150, 104, 70), outline=7, tex=0.1)
    c.rect(1300, 1220, 320, 120, (170, 120, 80), outline=6, tex=0.08)
    for k, (x, y, a) in enumerate(((300, 1700, 10), (520, 1760, -14), (760, 1690, 6), (1000, 1780, -8), (1200, 1720, 12))):
        c.shape([(x - 60, y - 40), (x + 60, y - 30), (x + 50, y + 40), (x - 70, y + 30)], (248, 244, 232), outline=4, tex=0.02)
    c.shape([(1660, 1600), (1760, 1560), (1770, 1610), (1670, 1640)], (232, 200, 120), outline=5)
    # bookshelf + door frame
    c.rect(40, 700, 120, 940, (120, 84, 60), outline=6, tex=0.1)
    for k in range(4):
        c.rect(40, 760 + k * 220, 120, 18, (100, 70, 50), outline=3)
        for j in range(4): c.rect(52 + j * 26, 760 + k * 220 - 120, 22, 120, [(180, 60, 60), (60, 100, 160), (200, 170, 80), (90, 140, 90)][(j + k) % 4], outline=2.5)
    c.blob(760, FLOOR - 10, 700, 60, (0, 0, 0), alpha=60, blur=30)
    rug(c, 760, 1850, 500, 110, col=(90, 120, 110))
    return c.final(), WR


def w_irs():
    w, h = 1800, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(206, 212, 220), wains=(90, 100, 120), floor=(120, 120, 130), floor_y=FLOOR)
    c.rect(360, 140, 1080, 150, (28, 44, 80), outline=7, tex=0.05)
    c.text(900, 195, 'IRS CRIMINAL', 56, (246, 206, 64))
    c.text(900, 255, 'INVESTIGATION', 40, (240, 240, 236))
    # flag
    c.rect(80, 380, 300, 200, (250, 248, 242), outline=6)
    for k in range(4): c.rect(80, 380 + k * 50, 300, 25, (196, 60, 56), outline=0)
    c.rect(80, 380, 130, 105, (40, 60, 120), outline=3)
    c.ink([(80, 380), (80, 1640)], 8, color=(180, 150, 80))
    # evidence board with strings
    c.rect(1240, 380, 480, 420, (196, 160, 110), outline=7, tex=0.12)
    pins = [(1330, 470), (1620, 500), (1480, 640), (1340, 720), (1640, 730)]
    for a, b in ((0, 2), (1, 2), (2, 3), (2, 4)): c.ink([pins[a], pins[b]], 3, color=(200, 50, 50))
    for x, y in pins:
        c.rect(x - 50, y - 36, 100, 72, (248, 244, 232), outline=4); c.ellipse(x, y - 30, 8, 8, (200, 50, 50), outline=2)
    c.text(1480, 640, '₿', 40, (230, 140, 40), fname=BTCF)
    filing_cabinet(c, 1560, FLOOR, drawers=3, w=180)
    window(c, 480, 420, 600, 360, glass=(170, 200, 225))
    for k in range(6): c.rect(510 + k * 95, 560 - (k * 53 % 140), 80, 220 + (k * 53 % 140), (120, 140, 170), outline=3, tex=0.04)
    for x in (300, 900, 1500):  # ceiling lights
        c.rect(x - 140, 20, 280, 34, (250, 250, 240), outline=5); c.blob(x, 120, 260, 120, (255, 255, 230), alpha=60, blur=40)
    for x in (420, 1000):  # back-row desks with monitors
        table(c, x, 1180, 420, 34, 420, (150, 150, 156))
        monitor_box(c, x + 110, 980, 200, 140, screen=(40, 80, 120))
    return c.final(), WR


def w_police():
    w, h = 1800, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(196, 206, 186), wains=(98, 110, 96), floor=(140, 126, 110), floor_y=FLOOR)
    c.rect(440, 130, 920, 160, (30, 44, 74), outline=7, tex=0.05)
    c.text(900, 190, 'ATHENS-CLARKE COUNTY', 44, (240, 240, 236))
    c.text(900, 252, 'POLICE DEPARTMENT', 36, (236, 190, 70))
    blinds(c, 120, 400, 420, 460)
    # wanted board
    c.rect(640, 400, 520, 400, (176, 140, 96), outline=7, tex=0.12)
    for k, (x, y) in enumerate(((720, 460), (880, 470), (1040, 460), (760, 630), (960, 640))):
        c.rect(x - 60, y - 10, 130, 150, (248, 240, 220), outline=4, tex=0.03)
        c.text(x + 5, y + 14, 'WANTED', 18, (170, 50, 40))
        c.ellipse(x + 5, y + 80, 34, 38, (220, 214, 200), outline=3)
    for x in (1280, 1500):
        filing_cabinet(c, x, FLOOR, drawers=4, w=200)
    c.ellipse(1400, 560, 80, 80, (250, 248, 240), outline=7); c.ink([(1400, 560), (1400, 505)], 6); c.ink([(1400, 560), (1440, 580)], 6)
    for x in (380, 1100):
        c.rect(x - 140, 20, 280, 34, (250, 250, 240), outline=5); c.blob(x, 120, 260, 120, (255, 255, 230), alpha=60, blur=40)
    c.rect(40, 1100, 160, 160, (70, 70, 76), outline=6); c.rect(70, 1180, 100, 60, (30, 30, 34), outline=4)
    c.rect(95, 1210, 50, 50, (240, 240, 236), outline=4)
    table(c, 0, 1260, 260, 34, 380, (120, 110, 100))
    return c.final(), WR


def w_desk_top():
    w, h = 1200, 2000
    c = Canvas(w, h, WR)
    c.shape([(0, 0), (w, 0), (w, h), (0, h)], (132, 92, 62), outline=0, tex=0.14, shade=(1.15, .85))
    for y in range(40, h, 120): c.ink([(0, y), (w, y + 20)], 2.5, color=(104, 70, 46), wob=0.4)
    c.ellipse(1020, 300, 110, 110, (240, 240, 236), outline=6); c.ellipse(1020, 300, 80, 80, (90, 60, 40), outline=4)
    c.ink([(120, 1760), (420, 1640)], 12, color=(40, 60, 140)); c.ink([(410, 1644), (430, 1636)], 12, color=(230, 200, 80))
    c.rect(860, 1560, 260, 330, (250, 236, 130), outline=5, tex=0.03)
    for k in range(5): c.ink([(890, 1620 + k * 50), (1090, 1620 + k * 50)], 2.5, color=(170, 150, 90))
    return c.final(), WR


def w_court():
    w, h = 1800, 2000
    c = Canvas(w, h, WR)
    wall_room(c, w, h, wall=(150, 104, 72), wains=(110, 70, 46), floor=(96, 62, 44), floor_y=FLOOR)
    for x in range(40, w, 230): c.rect(x, 140, 180, 700, mix((150, 104, 72), (255, 230, 200), .08), outline=4, tex=0.06)
    c.ellipse(900, 380, 170, 170, (214, 180, 96), outline=7, shade=(1.2, .8), hi=(0.4, 0.3, 0.15))
    c.ellipse(900, 380, 120, 120, (40, 60, 110), outline=5)
    c.shape([(840, 340), (960, 340), (930, 450), (870, 450)], (236, 214, 150), outline=4)
    for x in (230, 1570):  # hanging flags on poles (US + Georgia-style)
        c.ink([(x, 380), (x, FLOOR)], 9, color=(190, 160, 80)); c.ellipse(x, 372, 14, 14, (220, 190, 90), outline=3)
        fx = x + 12
        c.shape([(fx, 400), (fx + 150, 400), (fx + 140, 520), (fx + 152, 660), (fx + 4, 680)], (250, 248, 242), outline=5, smooth=1, tex=0.06, gradient_dir=(1, 0))
        for k in range(4): c.shape([(fx + 2, 420 + k * 64), (fx + 146, 420 + k * 64), (fx + 146, 450 + k * 64), (fx + 2, 450 + k * 64)], (196, 60, 56), outline=0, tex=0.04)
        c.shape([(fx, 400), (fx + 70, 400), (fx + 70, 490), (fx, 490)], (40, 60, 120), outline=3, tex=0.04)
    # jury rail + gallery bench in front
    c.rect(0, 1380, w, 30, (150, 100, 64), outline=6, tex=0.1)
    for x in range(30, w, 70): c.rect(x, 1410, 24, 230, (128, 82, 52), outline=3, tex=0.06)
    c.blob(900, 1700, 900, 120, (0, 0, 0), alpha=60, blur=40)
    return c.final(), WR


WORLDS = dict(closet_night=w_closet_night, closet_lit=w_closet_lit, room_night=w_room_night, screen=w_screen, monitor19=w_monitor_2019,
              house_day=w_house_day, house_night=w_house_night, living=w_living, irs=w_irs, police=w_police, desk_top=w_desk_top, court=w_court)


# ================================================================= sprites (2 sprite px per world px)
def s_tin(open_=False):
    def f(c):
        cx = 170
        if not open_:
            c.ellipse(cx, 70, 140, 34, (200, 50, 50), outline=6, shade=(1.2, .9))
        c.shape([(cx - 140, 70), (cx + 140, 70), (cx + 134, 330), (cx - 134, 330)], (214, 58, 52), outline=7, tex=0.06, shade=(1.2, .8), gradient_dir=(1, 0), hi=(0.3, 0.3, 0.12))
        for k in range(5):  # red/white stripes like a popcorn tin
            x = cx - 120 + k * 60
            c.shape([(x, 80), (x + 26, 80), (x + 26, 320), (x, 320)], (248, 242, 230), outline=0, tex=0.03)
        c.ellipse(cx, 330, 134, 30, (170, 40, 40), outline=6)
        c.ellipse(cx, 190, 96, 60, (250, 220, 90), outline=5)
        c.text(cx, 180, 'POPCORN', 34, (190, 40, 40))
        for sx_ in (-30, 0, 30): c.ellipse(cx + sx_, 218, 7, 7, (190, 40, 40), outline=0)
        if open_:
            c.ellipse(cx, 70, 140, 34, (60, 30, 26), outline=6)
            c.blob(cx, 60, 150, 60, (255, 220, 120), alpha=200, blur=20)
    return lambda: sp(340, 380, f)


def s_lid():
    def f(c):
        c.ellipse(150, 60, 140, 34, (200, 50, 50), outline=6, shade=(1.2, .9))
        c.shape([(10, 60), (290, 60), (290, 84), (10, 84)], (190, 44, 44), outline=5)
    return sp(300, 120, f)


def s_sbc():
    """Single-board computer (tiny green circuit board)."""
    def f(c):
        c.rect(14, 14, 200, 130, (40, 140, 80), outline=6, tex=0.05, hi=(0.3, 0.3, 0.15))
        c.rect(40, 40, 60, 60, (40, 40, 46), outline=3)
        for k in range(6): c.rect(120 + k * 14, 24, 8, 30, (220, 200, 90), outline=0, tex=0)
        c.rect(150, 90, 50, 40, (200, 200, 206), outline=3)
        c.ellipse(190, 30, 7, 7, (120, 255, 140), outline=0, tex=0)
    return sp(230, 160, f)


def s_btc(size=64):
    def f(c):
        r = size / 2 - 4
        c.ellipse(size / 2, size / 2, r, r, (247, 166, 40), outline=max(3, size / 16), shade=(1.25, .8), hi=(0.35, 0.3, 0.2))
        c.text(size / 2, size / 2 + 2, '₿', size * 0.55, (255, 246, 220), fname=BTCF, stroke=size * 0.03, stroke_color=(160, 90, 20))
    return lambda: sp(size, size, f)


def s_coinpile(w=900, h=520):
    def f(c):
        r = random.Random(5)
        for k in range(260):
            u = r.random()
            x = w / 2 + (r.random() - .5) * w * (1 - u * .85)
            y = h - 30 - u * (h - 80) + r.uniform(-10, 10)
            c.ellipse(x, y, 34, 22, mix((247, 166, 40), (255, 210, 110), r.random() * .5), outline=3.5, shade=(1.2, .85), tex=0.02)
            if r.random() < .3: c.text(x, y + 1, '₿', 22, (255, 240, 210), fname=BTCF)
    return lambda: sp(w, h, f)


def s_beam(length=900, spread=260, col=(255, 236, 170)):
    """Flashlight cone pointing right from (0, spread)."""
    def f(c):
        lay = Image.new('RGBA', c.px, (0, 0, 0, 0))
        k = c.k(1)
        ImageDraw.Draw(lay).polygon([(0, spread * k), (length * k, 0), (length * k, 2 * spread * k)], fill=col + (120,))
        lay = lay.filter(ImageFilter.GaussianBlur(22 * k))
        c.img.alpha_composite(lay)
    return lambda: sp(length, 2 * spread, f)


def s_flashlight():
    def f(c):
        c.shape([(10, 30), (120, 24), (150, 10), (150, 70), (120, 56), (10, 50)], (40, 40, 46), outline=5, tex=0.05)
        c.ellipse(150, 40, 10, 30, (255, 244, 200), outline=3)
    return sp(170, 80, f)


def s_phone(lit=True):
    def f(c):
        c.rect(10, 10, 70, 130, (30, 30, 34), outline=5)
        c.rect(18, 22, 54, 100, (150, 220, 255) if lit else (40, 44, 52), outline=2, tex=0)
    return lambda: sp(90, 150, f)


def s_ring():
    def f(c):
        for k, r in enumerate((40, 70, 100)):
            c.ink([(130 + r * math.cos(a), 130 + r * math.sin(a)) for a in np.linspace(-0.9, 0.9, 20)], 8 - k * 1.5, color=(250, 230, 120))
            c.ink([(130 - r * math.cos(a), 130 + r * math.sin(a)) for a in np.linspace(-0.9, 0.9, 20)], 8 - k * 1.5, color=(250, 230, 120))
    return sp(260, 260, f)


def s_web_ui():
    """2012 dark-web market page (static parts)."""
    def f(c):
        W_, H_ = 1080, 820
        c.rect(0, 0, W_, H_, (20, 24, 30), outline=0, tex=0.02)
        c.rect(0, 0, W_, 110, (60, 40, 30), outline=0, tex=0.04)
        c.text(40, 58, 'SILK ROAD', 52, (230, 210, 170), anchor='lm')
        c.text(W_ - 40, 58, 'anonymous market', 26, (180, 160, 130), anchor='rm', fname='NotoSans.ttf')
        c.text(60, 200, 'MY ACCOUNT', 36, (200, 200, 206), anchor='lm')
        c.text(60, 290, 'Balance:', 40, (160, 170, 180), anchor='lm', fname='NotoSans.ttf')
        c.rect(60, 560, 520, 150, (52, 170, 90), outline=7, hi=(0.4, 0.3, 0.15))
        c.text(320, 636, 'WITHDRAW', 58, (250, 250, 246))
    return lambda: sp(1080, 820, f)


def s_transfer_ui():
    def f(c):
        W_, H_ = 1080, 820
        c.rect(0, 0, W_, H_, (246, 248, 250), outline=0, tex=0.01)
        c.rect(0, 0, W_, 110, (40, 90, 200), outline=0)
        c.text(40, 58, 'EXCHANGE · SEND', 46, (250, 250, 250), anchor='lm')
        c.text(60, 220, 'Amount', 34, (120, 124, 130), anchor='lm', fname='NotoSans.ttf')
        c.rect(60, 250, 960, 120, (236, 240, 246), outline=4)
        c.text(60, 450, 'To account', 34, (120, 124, 130), anchor='lm', fname='NotoSans.ttf')
        c.rect(60, 480, 960, 120, (236, 240, 246), outline=4)
        c.rect(640, 660, 380, 110, (40, 160, 90), outline=6)
        c.text(830, 716, 'SEND', 50, (250, 250, 250))
    return lambda: sp(1080, 820, f)


def s_irs_ui():
    def f(c):
        W_, H_ = 1000, 640
        c.rect(0, 0, W_, H_, (16, 22, 34), outline=0)
        c.text(30, 40, 'BLOCKCHAIN TRACE', 34, (120, 220, 160), anchor='lm')
        pts = [(140, 200), (330, 330), (520, 220), (520, 470), (760, 360)]
        for a, b in ((0, 1), (1, 2), (1, 3), (3, 4), (2, 4)): c.ink([pts[a], pts[b]], 4, color=(80, 160, 220))
        for x, y in pts[:-1]: c.ellipse(x, y, 30, 30, (240, 160, 50), outline=4)
    return lambda: sp(1000, 640, f)


def s_folder(open_=False):
    def f(c):
        if not open_:
            c.rect(20, 20, 640, 470, (226, 190, 120), outline=7, tex=0.08, shade=(1.1, .85))
            c.rect(40, 0, 220, 50, (226, 190, 120), outline=6, tex=0.08)
            c.text(340, 200, 'CASE FILE', 56, (120, 70, 40))
            c.text(340, 290, '#19-0312', 40, (120, 70, 40))
        else:
            c.rect(10, 20, 760, 980, (226, 190, 120), outline=7, tex=0.08)
            c.rect(50, 50, 680, 920, (250, 248, 240), outline=5, tex=0.02)
            c.text(390, 120, 'ATHENS-CLARKE POLICE', 36, (30, 44, 74))
            c.text(390, 200, 'INCIDENT REPORT', 54, INK)
            c.ink([(90, 250), (690, 250)], 4)
            c.text(100, 330, 'TYPE:', 34, (120, 120, 120), anchor='lm'); c.text(260, 330, 'BURGLARY', 40, INK, anchor='lm')
            c.text(100, 440, 'VICTIM:', 34, (120, 120, 120), anchor='lm')
            c.text(100, 520, 'JAMES ZHONG', 58, INK, anchor='lm')
            c.text(100, 640, 'STOLEN:', 34, (120, 120, 120), anchor='lm'); c.text(270, 640, '"a lot of bitcoin"', 36, INK, anchor='lm', fname='NotoSans.ttf')
            c.text(100, 740, 'DATE:', 34, (120, 120, 120), anchor='lm'); c.text(230, 740, 'MARCH 2019', 40, INK, anchor='lm')
            for k in range(3): c.ink([(100, 830 + k * 40), (680, 830 + k * 40)], 3, color=(170, 170, 170))
    return lambda: sp(780 if open_ else 680, 1010 if open_ else 510, f)


def s_circle(w=600, h=160, col=(220, 40, 40)):
    def f(c):
        pts = ellipse_pts(w / 2, h / 2, w / 2 - 14, h / 2 - 14, 60, 0.04, 3)
        c.ink(pts + pts[:6], 9, color=col)
    return lambda: sp(w, h, f)


def s_gavel():
    def f(c):
        c.shape([(40, 40), (190, 40), (190, 110), (40, 110)], (130, 80, 46), outline=6, tex=0.1, shade=(1.2, .8))
        c.rect(30, 30, 24, 90, (170, 120, 60), outline=5); c.rect(176, 30, 24, 90, (170, 120, 60), outline=5)
        c.shape([(105, 110), (125, 110), (130, 330), (100, 330)], (150, 96, 56), outline=5, tex=0.08)
    return sp(230, 350, f)


def s_bench():
    def f(c):
        c.rect(20, 40, 1160, 560, (120, 76, 48), outline=8, tex=0.12, shade=(1.1, .8))
        c.rect(0, 10, 1200, 60, (150, 100, 64), outline=7, tex=0.1)
        for k in range(4): c.rect(70 + k * 280, 140, 220, 380, (136, 88, 56), outline=5, tex=0.1)
    return sp(1200, 620, f)


def s_sack():
    def f(c):
        c.shape([(60, 80), (180, 70), (220, 160), (210, 290), (120, 320), (30, 290), (20, 170)], (196, 170, 120), outline=6, smooth=2, tex=0.14, shade=(1.15, .8))
        c.ink([(70, 90), (170, 80)], 7)
        c.text(120, 210, '₿', 60, (160, 110, 40), fname=BTCF)
    return sp(240, 340, f)


def s_notepad():
    def f(c):
        c.rect(10, 10, 120, 160, (250, 246, 210), outline=5, tex=0.02)
        for k in range(5): c.ink([(24, 50 + k * 22), (116, 50 + k * 22)], 2, color=(150, 150, 170))
    return sp(140, 180, f)


def s_magnifier():
    def f(c):
        c.ink([(150, 150), (230, 230)], 18, color=(90, 60, 40))
        pts = ellipse_pts(100, 100, 70, 70, 50)
        c.shape(pts, (200, 230, 250), outline=10, tex=0, alpha=120)
    return sp(250, 250, f)


def s_chart():
    def f(c):
        W_, H_ = 900, 640
        c.rect(0, 0, W_, H_, (250, 248, 240), outline=7, tex=0.03)
        c.text(40, 50, 'BITCOIN PRICE', 36, INK, anchor='lm')
        c.ink([(70, 100), (70, 580), (860, 580)], 5)
        for k, yr in enumerate(('2012', '2015', '2018', '2021')): c.text(120 + k * 240, 612, yr, 26, (110, 110, 110), fname='NotoSans.ttf')
    return lambda: sp(900, 640, f)


def s_police_lights():
    def f(c):
        c.blob(150, 150, 140, 140, (255, 50, 50), alpha=170, blur=40)
    return sp(300, 300, f)


def s_police_lights_b():
    def f(c):
        c.blob(150, 150, 140, 140, (60, 90, 255), alpha=170, blur=40)
    return sp(300, 300, f)


def s_window_crack():
    def f(c):
        for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
            c.ink([(150, 150), (150 + 140 * math.cos(a), 150 + 120 * math.sin(a))], 4, color=(250, 250, 250), wob=0.5)
    return sp(300, 300, f)


def s_tag(text, w=520, col=(250, 246, 236), tcol=INK, size=54):
    def f(c):
        c.rect(14, 14, w - 28, 112, col, outline=6, tex=0.04)
        c.text(w / 2, 72, text, size, tcol)
    return lambda: sp(w, 140, f)


def s_shh():
    def f(c):
        c.text(200, 90, 'SHHH...', 90, (240, 240, 236), stroke=6, stroke_color=INK)
    return sp(420, 180, f)
