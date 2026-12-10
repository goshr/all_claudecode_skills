"""IRS tax Short (9:16, 1080x1920, 51.4 s): "THE RECEIPT".
Concept: your whole tax year prints as one endless thermal receipt out of a machine. Every spoken fact prints as a
receipt line on its word; the pile on the floor grows; at 4 s the camera pulls back and the printer is the IRS's;
at the end the receipt turns out to be your Wage & Income Transcript on a phone. Last frame matches the first (loop).
Run: python3 film.py stills 1,5,10 | python3 film.py all --out short.mp4"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../.claude/skills/2d-animation/scripts"))
import techcm.core as C, techcm.film as F
K = 2 if os.environ.get("RES") == "4k" else 1          # draw in 1080x1920 units, render at 2160x3840 for 4K
C.W, C.H = F.W, F.H = 1080 * K, 1920 * K                 # vertical frame; engine reads these at call time
from techcm.core import *
from techcm import stick as S
W, H = 1080, 1920

# ---------------------------------------------------------------- palette
BG, BG2 = "#141A2E", "#1F2742"
PAPER, INK, FADE = "#F7F4EC", "#1B1B22", "#8C8A84"
RED, GREEN, BLUE, GOLD, WHITE = "#E5484D", "#2FBF71", "#3B6FD8", "#F2C14E", "#FFFFFF"
END = json.load(open(os.path.join(HERE, "words.json")))["duration"]
WORDS = json.load(open(os.path.join(HERE, "words.json")))["words"]

# ---------------------------------------------------------------- receipt lines: (time, label, value, colour, bold)
# times are the spoken word each line lands on (words.json)
LINES = [
    (0.32, "PAYCHECK", "$11,200", INK, 0), (0.74, "SIDE GIGS", "$2,400", INK, 0), (1.22, "APP SALES", "$2,300", INK, 0),
    (1.46, "TOTAL INCOME", "$15,900", INK, 1),
    (6.86, "[x] SINGLE", "", INK, 0), (7.34, "[x] UNDER 65", "", INK, 0), (9.14, "[x] UNDER $16,100", "", INK, 0),
    (13.7, "EMPLOYER -> IRS", "W-2", BLUE, 0), (14.46, "BANK -> IRS", "1099-INT", BLUE, 0), (15.2, "APPS -> IRS", "1099-K", BLUE, 0),
    (18.5, "SIDE-HUSTLE PROFIT", "$400", RED, 1),
    (25.44, "TAX OWED", "$0.00", GREEN, 1), (26.46, "BUT YOU LOSE:", "", RED, 1),
    (27.62, "WITHHELD TAX", "REFUND", RED, 0), (30.62, "EARNED INCOME CREDIT", "CASH", RED, 0),
    (35.32, "PROOF OF INCOME", "NONE", RED, 0),
    (44.52, "WAGE & INCOME TRANSCRIPT", "", BLUE, 1), (45.96, "FORM W-2", "FOUND", BLUE, 0), (46.86, "FORM 1099", "FOUND", BLUE, 0),
]
SLOT_Y, RX, RW, LH, FLOOR, GROUND = 300, 170, 740, 74, 1030, 1500


def printed(T):
    """Smooth count of printed lines (each line feeds out over 0.22 s)."""
    return sum(ease_out(seg(T, t - .05, t + .17), 3) for t, *_ in LINES)


def world_zoom(T):
    """(scale, pivot_y): pull back to reveal the IRS machine, and at the end to show the phone."""
    z = kf(T, [(4.3, 1), (5.2, .56, "io"), (6.0, .56), (6.6, 1, "io"),
               (39.4, 1), (40.4, .72, "io"), (50.6, .72), (51.3, 1, "io")])
    return z


def machine(ctx, T):
    """The printer. Its body sits above the frame; only the slot shows until the pull-back."""
    rrect(ctx, 60, -620, 960, 900, 46); fs(ctx, "#2B3352", "#0D1120", 8)
    rrect(ctx, 110, -560, 860, 300, 30); fill(ctx, "#222A45")
    reveal = seg(T, 4.6, 5.2)
    text(ctx, "IRS", 540, -330, 230, GOLD, "display", align="center", a=reveal, track=.08)
    for i, x in enumerate((210, 870)):                    # two scanning lamps
        on = .5 + .5 * math.sin(T * 6 + i * 2)
        glow(ctx, x, -420, 70, RED, .35 * on); ell(ctx, x, -420, 26, 26); fill(ctx, RED, .5 + .5 * on)
    rrect(ctx, 130, SLOT_Y - 40, 820, 60, 20); fill(ctx, "#0A0D18")       # paper slot
    text(ctx, "YOUR 2026", 540, SLOT_Y - 70, 40, "#AEB6D6", "cond", bold=True, align="center", track=.25)


def receipt(ctx, T):
    n = printed(T)
    ctx.save(); ctx.rectangle(RX - 20, SLOT_Y - 12, RW + 40, FLOOR - SLOT_Y + 12); ctx.clip()
    rrect(ctx, RX, SLOT_Y - 30, RW, FLOOR - SLOT_Y + 60, 6); fill(ctx, PAPER)
    for k in range(0, 40):                                # faint fold lines scroll with the paper
        y = SLOT_Y + ((k * 260 + n * LH) % 1200)
        ctx.move_to(RX, y); ctx.line_to(RX + RW, y); stroke(ctx, "#E3DED2", 2)
    for i, (t, lab, val, col, bold) in enumerate(LINES):
        if T < t - .05: continue
        y = SLOT_Y + 64 + (n - 1 - i) * LH
        if y > FLOOR + 40: continue
        role = "mono"
        text(ctx, lab, RX + 34, y, 40, col, role, bold=bool(bold), max_w=RW * .62)
        if val:
            text(ctx, val, RX + RW - 34, y, 40, col, role, bold=True, align="right")
        ctx.move_to(RX + 30, y + 22); ctx.line_to(RX + RW - 30, y + 22); stroke(ctx, "#D9D3C4", 2, dash=(8, 8))
    ctx.restore()
    # paper curls into a pile on the floor; it grows with every line
    pile = 1 + .045 * n
    ctx.save(); ctx.translate(540, FLOOR + 8); ctx.scale(pile, 1)
    for k in range(5):
        ell(ctx, (k - 2) * 46, 10 + k % 2 * 8, 150 - k * 12, 26 - k * 2); fs(ctx, PAPER, "#C9C2B2", 3)
    ctx.restore()


def stamp(ctx, x, y, word, col, u, rot=-.12, size=96):
    """Rubber stamp that slams on at u=0 (scale 1.6 -> 1)."""
    if u <= 0: return
    k = 1 + .6 * (1 - back_out(min(1, u * 2.2)))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k)
    w = text_w(ctx, word, "display", size) + 60
    rrect(ctx, -w / 2, -size * .85, w, size * 1.15, 14); stroke(ctx, col, 9, min(1, u * 3))
    text(ctx, word, 0, size * .12, size, col, "display", align="center", a=min(1, u * 3))
    ctx.restore()


def coin(ctx, x, y, r, label="$", a=1.0, col=GOLD):
    ell(ctx, x, y, r, r); fs(ctx, col, "#7A5A12", 5, a)
    ell(ctx, x, y, r * .72, r * .72); stroke(ctx, "#C9962A", 4, a)
    text(ctx, label, x, y + r * .32, r * .9, "#7A5A12", "display", align="center", a=a)


def sam(ctx, T, x=180, mood="neutral", hands=None, hold=None, face=1, s=.9):
    S.person(ctx, x, GROUND, s, T, "hero", face, mood, hands, hold=hold, talk=False)


# ---------------------------------------------------------------- stage (lower third): one beat at a time
def stage(ctx, T):
    y0 = GROUND
    if T < 4.16:                                          # shrug -> crumple -> refund falls away
        sam(ctx, T, mood="smirk" if T < 2.4 else "shock", hands=dict(l=(-60, -40), r=(60, -40)) if T < 2.4 else dict(r="front"))
        if T > 2.96:
            u = seg(T, 2.96, 4.1); cx, cy = 520 + 260 * u, y0 - 160 + 420 * ease_in(u, 2)
            coin(ctx, cx, cy, 58, "$", 1 - u * .3)
            text(ctx, "REFUND", cx, cy - 78, 34, GOLD, "cond", bold=True, align="center", a=1 - u)
            if T > 3.3: hand_circle(ctx, 640, y0 - 150, 120, 60, RED, 7, u=seg(T, 3.3, 3.7))
    elif 6.24 <= T < 12.48:                               # the rule: you're under the line
        sam(ctx, T, mood="happy" if T > 10.9 else "think", hands=dict(r="chin") if T < 10.9 else dict(r="up"))
        u = seg(T, 8.58, 9.6)
        bx, by, bw = 380, y0 - 250, 560
        rrect(ctx, bx, by, bw, 40, 20); fill(ctx, "#2A3150")
        rrect(ctx, bx, by, bw * .95 * ease_out(u), 40, 20); fill(ctx, GREEN)
        lx = bx + bw * .985
        ctx.move_to(lx, by - 40); ctx.line_to(lx, by + 80); stroke(ctx, WHITE, 5, u, dash=(10, 8))
        text(ctx, "$16,100", lx, by - 52, 38, WHITE, "cond", bold=True, align="center", a=u)
        text(ctx, count(0, 15900, u, "${:,.0f}"), bx + 20, by + 100, 44, GREEN, "display", a=u)
        stamp(ctx, 650, y0 - 30, "DON'T HAVE TO FILE*", GREEN, seg(T, 10.92, 11.4), size=60)
    elif 12.48 <= T < 17.8:                               # the trap: three pipes feed the printer
        u = seg(T, 13.04, 13.5)
        if T < 13.6:
            k = 1 + 2.5 * ease_out(u); text(ctx, "*", 540, y0 - 170 + 40 * k, 140 * k, RED, "display", align="center")
        else:
            srcs = [(13.7, "EMPLOYER", "W-2"), (14.46, "BANK", "1099"), (15.2, "PAYMENT APPS", "1099-K")]
            for i, (t, who, form) in enumerate(srcs):
                a = seg(T, t - .1, t + .25); x = 200 + i * 340; yy = y0 - 120
                rrect(ctx, x - 140, yy - 60, 280, 110, 18); fs(ctx, BG2, "#3A4470", 4, a)
                text(ctx, who, x, yy + 10, 38, WHITE, "cond", bold=True, align="center", a=a, max_w=250)
                f = ease_in(seg(T, t + .3, max(t + 1.1, 15.96 + i * .12)), 2)     # slip flies up into the machine
                sx, sy = lerp(x, 540, f), lerp(yy - 90, SLOT_Y + 40, f)
                if T > t + .3 and f < 1:
                    rrect(ctx, sx - 70, sy - 40, 140, 80, 8); fs(ctx, PAPER, BLUE, 4); text(ctx, form, sx, sy + 12, 34, BLUE, "display", align="center")
                arrow(ctx, [(x, yy - 70), (lerp(x, 540, .5), yy - 220)], BLUE, 6, u=seg(T, t, t + .4), a=.7)
    elif 17.8 <= T < 22.06:                               # $400 side hustle -> MUST FILE
        lap = lambda c, hx, hy: (rrect(c, hx - 10, hy - 40, 90, 60, 6), fs(c, "#C9D2E8", INK, 4))
        sam(ctx, T, mood="worried" if T > 20.8 else "happy", hands=dict(r="front"), hold=lap)
        u = seg(T, 18.5, 19.4)
        text(ctx, count(0, 400, u, "${:,.0f}"), 700, y0 - 160, 150, GOLD, "display", align="center")
        text(ctx, "SIDE-HUSTLE PROFIT", 700, y0 - 100, 40, WHITE, "cond", bold=True, align="center", a=u)
        stamp(ctx, 700, y0 - 10, "MUST FILE", RED, seg(T, 20.84, 21.3), size=84)
    elif 22.06 <= T < 25.02:                              # the mailbox
        sam(ctx, T, x=170, mood="shock" if T > 24.3 else "worried")
        mx = 680
        ctx.rectangle(mx - 14, y0 - 200, 28, 200); fill(ctx, "#5A4636")
        rrect(ctx, mx - 150, y0 - 330, 300, 150, 60); fs(ctx, "#4A6FA5", "#0D1120", 6)
        flag = seg(T, 24.3, 24.6); ctx.save(); ctx.translate(mx + 150, y0 - 270); ctx.rotate(-math.pi / 2 * back_out(flag))
        ctx.rectangle(0, -8, 90, 16); fill(ctx, RED); ctx.rectangle(70, -8, 20, 40); fill(ctx, RED); ctx.restore()
        e = ease_out(seg(T, 22.74, 23.4)); ex = lerp(1250, mx - 60, e)
        rrect(ctx, ex - 110, y0 - 300, 220, 120, 6); fs(ctx, PAPER, INK, 4)
        ctx.move_to(ex - 110, y0 - 300); ctx.line_to(ex, y0 - 240); ctx.line_to(ex + 110, y0 - 300); stroke(ctx, INK, 4)
        text(ctx, "IRS NOTICE", ex, y0 - 196, 30, RED, "cond", bold=True, align="center")
    elif 25.02 <= T < 27.2:                               # owe zero... but
        sam(ctx, T, mood="happy" if T < 26.3 else "worried")
        text(ctx, "$0", 640, y0 - 120, 220 * (1 + .1 * pulse(T, 25.44)), GREEN, "display", align="center")
        if T > 26.34: text(ctx, "COSTS YOU", 640, y0 - 10, 80, RED, "display", align="center", a=seg(T, 26.34, 26.6))
    elif 27.2 <= T < 30.3:                                # paycheck bitten -> return brings it back
        sam(ctx, T, mood="sad" if T < 28.8 else "happy", hands=dict(r="front"))
        px, py = 660, y0 - 170
        rrect(ctx, px - 230, py - 80, 460, 160, 12); fs(ctx, "#DDEFD9", "#2E5A33", 5)
        text(ctx, "PAYCHECK", px - 200, py - 30, 36, "#2E5A33", "cond", bold=True)
        bite = seg(T, 27.62, 27.9)
        if bite: ell(ctx, px + 230, py, 90 * bite, 70 * bite); fill(ctx, BG)
        f = ease_io(seg(T, 28.82, 29.7))
        cx, cy = lerp(px + 230, 220, f), lerp(py, y0 - 130, f) - 160 * math.sin(f * math.pi)
        coin(ctx, cx, cy, 48, "$")
        if T > 28.82: stamp(ctx, px, py + 130, "FILE = GET IT BACK", GREEN, seg(T, 29.1, 29.5), size=52)
    elif 30.3 <= T < 33.58:                               # EITC: free cash, only if you file
        sam(ctx, T, mood="laugh" if T > 31.9 else "think", hands=dict(l="up", r="up") if T > 31.9 else None)
        jx, jy = 680, y0 - 40
        ctx.rectangle(jx - 120, jy - 220, 240, 220); fs(ctx, "#BFE3EE", "#4A7A8C", 6, .8)
        fillh = seg(T, 31.96, 33.0)
        ctx.rectangle(jx - 114, jy - 4 - 200 * fillh, 228, 200 * fillh); fill(ctx, GOLD, .9)
        for i in range(9):
            t0 = 31.96 + i * .11; u = seg(T, t0, t0 + .5)
            if 0 < u < 1: coin(ctx, jx - 80 + (i * 53) % 170, lerp(y0 - 520, jy - 60, ease_in(u, 2)), 26)
        text(ctx, "TAX CREDIT", jx, jy - 240, 44, WHITE, "cond", bold=True, align="center")
        stamp(ctx, jx, jy + 20, "ONLY IF YOU FILE", RED, seg(T, 32.64, 33.0), size=54)
    elif 33.58 <= T < 36.9:                               # apartment / car loan wants proof
        S.person(ctx, 850, y0, .9, T, "boss", -1, "think" if T < 35.3 else "happy", dict(r="front" if T < 35.3 else "up"))
        doc = (lambda c, hx, hy: (rrect(c, hx - 30, hy - 70, 90, 110, 6), fs(c, PAPER, INK, 4),
                                  text(c, "1040", hx + 15, hy - 10, 26, BLUE, "display", align="center"))) if T > 35.22 else None
        sam(ctx, T, x=200, mood="worried" if T < 35.2 else "happy", hands=dict(r="up") if T > 35.22 else None, hold=doc)
        for t, lab, x in ((33.86, "APARTMENT", 420), (34.62, "CAR LOAN", 650)):
            a = seg(T, t, t + .3); rrect(ctx, x - 110, y0 - 330, 220, 70, 35); fs(ctx, BG2, GOLD, 4, a)
            text(ctx, lab, x, y0 - 282, 34, GOLD, "cond", bold=True, align="center", a=a)
        if T < 36.06: text(ctx, "PROOF?", 760, y0 - 380, 60, WHITE, "display", align="center", a=seg(T, 34.9, 35.1))
        stamp(ctx, 540, y0 - 150, "APPROVED", GREEN, seg(T, 36.06, 36.4), size=84)
    elif 36.9 <= T < 39.38:                               # three years later the refund turns to dust
        sam(ctx, T, mood="sad")
        yr = 2026 + int(3 * seg(T, 37.16, 37.9) + .001)
        rrect(ctx, 480, y0 - 330, 300, 200, 16); fs(ctx, PAPER, INK, 5)
        rrect(ctx, 480, y0 - 330, 300, 60, 16); fill(ctx, RED)
        text(ctx, str(min(yr, 2029)), 630, y0 - 165, 110, INK, "display", align="center")
        u = seg(T, 38.58, 39.2)
        coin(ctx, 900, y0 - 230, 50, "$", 1 - u)
        for i in range(14):
            ang = i * 2.39; r = 40 + 160 * u
            ell(ctx, 900 + r * math.cos(ang), y0 - 230 + r * math.sin(ang) - 80 * u, 6, 6); fill(ctx, "#9A9A9A", u * (1 - u) * 3)
        text(ctx, "GONE", 900, y0 - 120, 54, RED, "display", align="center", a=u)
    elif T >= 39.38:                                      # phone in hand, then the big check
        hold = lambda c, hx, hy: (rrect(c, hx - 10, hy - 70, 54, 96, 10), fs(c, "#0D1120", "#3A4470", 3))
        sam(ctx, T, mood="happy" if T > 50.7 else "think", hands=dict(r="phone"), hold=hold)
        if T >= 49.08:
            q = seg(T, 49.08, 49.4); text(ctx, "?", 700, y0 - 60, 260, WHITE, "display", align="center", a=q * (1 - seg(T, 50.6, 50.8)))
            if T < 50.7: hand_line(ctx, [(560, y0 - 300), (840, y0 - 20)], RED, 14, u=seg(T, 49.24, 49.6))
            cu = seg(T, 50.7, 51.0)
            if cu: brush(ctx, [(540, y0 - 150), (640, y0 - 50), (900, y0 - 330)], GREEN, 46, u=cu)


def phone_frame(ctx, T):
    """At 'check what the IRS already has' the receipt turns into a phone screen: the transcript."""
    a = seg(T, 39.6, 40.4) * (1 - seg(T, 50.7, 51.2))
    if a <= 0: return
    x0, y0, w, h = RX - 70, SLOT_Y - 230, RW + 140, FLOOR - SLOT_Y + 290
    rrect(ctx, x0, y0, w, h, 70); stroke(ctx, "#0B0E18", 46, a); rrect(ctx, x0, y0, w, h, 70); stroke(ctx, "#59618A", 6, a)
    rrect(ctx, x0 + 30, y0 + 30, w - 60, 140, 30); fill(ctx, BLUE, a)
    text(ctx, "IRS ONLINE ACCOUNT", 540, y0 + 115, 52, WHITE, "cond", bold=True, align="center", a=a * seg(T, 41.58, 42.0))
    hl = seg(T, 48.44, 48.8) * (1 - seg(T, 49.6, 50))
    if hl: rrect(ctx, RX + 10, SLOT_Y + 20, RW - 20, 180, 14); stroke(ctx, GOLD, 8, hl)


# ---------------------------------------------------------------- captions (Shorts style, 1-3 words, key words gold)
KEY = {"$16", ",100,", "$400", "IRS", "IRS.", "refund.", "zero,", "trap.", "free", "three", "transcript.", "first.", "65,", "file.", "file", "Free", "W", "-2"}
FIX = {"$10": "1099", ".99": "", "inside": "in side-", "$16": "$16,100", ",100,": "", "-2": "", "W": "W-2"}
CAPS = []
cur = []
for w in WORDS:
    word = FIX.get(w["w"], w["w"])
    if word == "": continue
    cur.append((word, w["s"], w["e"], w["w"] in KEY))
    if len(cur) == 3 or word[-1] in ".,?!":
        CAPS.append(cur); cur = []
if cur: CAPS.append(cur)


def captions(ctx, T, fi):
    for i, g in enumerate(CAPS):
        t0 = g[0][1]; t1 = CAPS[i + 1][0][1] if i + 1 < len(CAPS) else END
        if not (t0 <= T < t1) or T - g[-1][2] > 1.2: continue
        k = 1 + .18 * (1 - back_out(seg(T, t0, t0 + .18)))
        line = " ".join(x[0] for x in g).upper().replace(" -", "-")
        size = fit(ctx, line, 940, "display", 92)
        tw = text_w(ctx, line, "display", size); x = 540 - tw * k / 2
        ctx.save(); ctx.translate(540, 1610); ctx.scale(k, k); ctx.translate(-540, -1610)
        x = 540 - tw / 2
        for word, s, e, key in g:
            wd = word.upper() + " "
            col = GOLD if key else WHITE
            if T < s: col = "#9AA3C2"
            font(ctx, "display", size); ctx.move_to(x, 1640); ctx.text_path(wd)
            stroke(ctx, "#05070D", 14, keep=True); fill(ctx, col)
            x += text_w(ctx, wd, "display", size)
        ctx.restore()


# ---------------------------------------------------------------- film
film = F.Film(dur=END, fps=30, finish=dict(grain=0, vignette=.30, bloom=.10), fade_in=0.0, fade_out=0.0, workdir=HERE)


@film.scene(0, END, name="receipt")
def main(ctx, t, s):
    T = t; ctx.scale(K, K)
    ctx.set_source(lin(0, 0, 0, H, [(0, BG), (1, "#0E1222")])); ctx.paint()
    for i in range(30):                                   # slow dust motes in the light
        x = (i * 137 + T * 8 * (1 + i % 3)) % W; y = (i * 263 - T * 14) % H
        ell(ctx, x, y, 2.5, 2.5); fill(ctx, "#AEB6D6", .15)
    z = world_zoom(T)
    shake = 6 * pulse(T, 13.04, .02, .4) + 5 * pulse(T, 24.3, .02, .3) + 4 * pulse(T, 20.84, .02, .3)
    ctx.save(); ctx.translate(540 + shake * math.sin(T * 90), 760); ctx.scale(z, z); ctx.translate(-540, -760)
    machine(ctx, T); receipt(ctx, T); phone_frame(ctx, T)
    ctx.restore()
    rrect(ctx, -10, FLOOR + 50, W + 20, 560, 0); fill(ctx, "#0A0D18", .55)   # stage floor
    stage(ctx, T)
    if T < .5: flash(ctx, 1 - seg(T, 0, .5), "#000000")


film.overlay(lambda ctx, T, fi: (ctx.scale(K, K), captions(ctx, T, fi)))

# ---------------------------------------------------------------- sound (every reveal has one, on its word)
for t, *_ in LINES: film.cue(t, "data", dur=.25, gain=.25)
for t in (10.92, 20.84, 29.1, 32.64, 36.06): film.cue(t, "stamp", weight=.9)
for t in (4.3, 39.4, 22.74): film.cue(t - .1, "whoosh", gain=.6)
film.cue(2.96, "swish"); film.cue(3.3, "scratch", dur=.4)
film.cue(13.04, "impact", weight=.8); film.cue(24.3, "impact", weight=.6)
for t in (13.7, 14.46, 15.2): film.cue(t, "pop")
film.cue(15.96, "paper")
for i in range(9): film.cue(31.96 + i * .11, "tick", freq=2200 + i * 120, gain=.35)
film.cue(37.16, "paper"); film.cue(38.58, "ink", dur=.8)
for t in (45.96, 46.86): film.cue(t, "blip")
film.cue(50.7, "ding")
film.voice("voice.mp3")

if __name__ == "__main__":
    film.run()
