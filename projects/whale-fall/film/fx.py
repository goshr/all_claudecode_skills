"""Shared scene builders for the whale-fall acts (on top of fall.py)."""
from fall import *
from fall import _reef as reef_patch, _skeleton_raw as skeleton_raw
from diver import scuba, minisub

def scuba_limit(ctx, y, a):
    """Dashed line at 40 m: recreational scuba stops here."""
    if a <= 0: return
    ctx.set_dash([18, 14]); ctx.move_to(60, y); ctx.line_to(1860, y); stroke(ctx, "#FFC24A", 4, .8 * a); ctx.set_dash([])
    rrect(ctx, 70, y - 54, 330, 42, 10); fill(ctx, "#05101A", .75 * a)
    text(ctx, "40 m  \u00b7  SCUBA LIMIT", 235, y - 24, 26, "#FFC24A", "cond", bold=True, align="center", a=a)


def wd(p, i): return w(p, ts(i) - .3)
def wdo(p, i, d=None):
    """Word time if found, else fallback d (or shot start)."""
    try: return wd(p, i)
    except KeyError: return ts(i) if d is None else d

FLOOR = 800          # mud line for full-floor scenes
WX, WY, WS = 1010, 652, .66    # carcass placement on the floor

# ---------------- Manim / HyperFrames inserts, painted frame by frame (4K PNGs)
_IMG = {}
def insert(ctx, name, T, t0):
    d = HERE / "inserts" / name
    n = _IMG.get(name + "#n") or len(list(d.glob("f*.png"))); _IMG[name + "#n"] = n
    k = min(n, max(1, int((T - t0) * 30) + 1)); p = str(d / f"f{k:04d}.png")
    if _IMG.get(name + "#p") != p:
        _IMG[name] = cairo.ImageSurface.create_from_png(p); _IMG[name + "#p"] = p
    ctx.save(); ctx.scale(.5, .5); ctx.set_source_surface(_IMG[name], 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()

# ---------------- light and framing
def dark(ctx, x, y, r=520, a=.9):
    """Everything outside a lamp pool at (x, y) falls into black."""
    g = rad(x, y, r * .35, r, [(0, "#000000", 0), (1, "#000000", a)]); g.set_extend(cairo.EXTEND_PAD)
    ctx.set_source(g); ctx.paint()

def frame_in(ctx, x, y, w_, h_, fn, border="#9FB4C2", r=14):
    """Draw a full-screen scene fn(ctx) shrunk into a box (monitor, inset map)."""
    if w_ < 24 or h_ < 14: return
    ctx.save(); rrect(ctx, x, y, w_, h_, r); ctx.clip(); ctx.translate(x, y); ctx.scale(w_ / W, h_ / H); fn(ctx); ctx.restore()
    rrect(ctx, x, y, w_, h_, r); stroke(ctx, border, 5)

def live_badge(ctx, x, y, T):
    rrect(ctx, x, y, 120, 46, 8); fill(ctx, "#E0342A")
    ell(ctx, x + 24, y + 23, 8, 8); fill(ctx, "#FFFFFF", .5 + .5 * math.sin(T * 6))
    text(ctx, "LIVE", x + 42, y + 35, 30, "#FFFFFF", "cond", bold=True, track=.12)

def title(ctx, s, u, y=150, size=44, c="#FFFFFF"):
    label(ctx, s, 960, y, u, size, c)

def on(T, t0, d=.4): return seg(T, t0, t0 + d)

# ---------------- worlds
def floor_scene(ctx, T, flesh=0.0, bites=0.0, osedax=0.0, mats=0.0, reef=0.0, fat=0.0, light=(960, 640, 900), x=WX, s=WS, snow=True):
    seafloor(ctx, T, FLOOR, snow=snow, light=light)
    if flesh > 0: carcass(ctx, x, WY, s, T, flesh, bites, osedax)
    else: skeleton(ctx, x, FLOOR - 175 * s, s, T, osedax=osedax, mats=mats, reef=reef, fat=fat)

def column(ctx, T, depth, n=120):
    deep(ctx, T, depth, snow_n=n)

def sinking_whale(ctx, T, x, y, s, tilt=0.0, flesh=1.0, bites=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); carcass(ctx, 0, 0, s, T, flesh, bites); ctx.restore()

def eyes(ctx, T, t0, n=14, seed=3, c="#DDF8FF"):
    """Pairs of eyeshine waking up in the dark around the carcass."""
    for k in range(n):
        u = seg(T, t0 + k * .18, t0 + k * .18 + .5)
        if u <= 0: continue
        x = 120 + 1680 * hash1(k, seed); y = 200 + 420 * hash1(k, seed + 1)
        if 520 < x < 1400 and y > 420: y -= 260
        bl = 1 - there_and_back(seg((T + k) % 4, 3.6, 3.8))
        for dx in (-9, 9): ell(ctx, x + dx, y, 4.5, 4.5 * bl); fill(ctx, c, smooth(u))
        glow(ctx, x, y, 26, c, .35 * smooth(u))

def mouth_icon(ctx, x, y, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-70, 0); ctx.curve_to(-30, -34, 30, -34, 70, 0); ctx.curve_to(30, 44, -30, 44, -70, 0); ctx.close_path(); fs(ctx, "#C94A4A", "#5A1A1A", 5, a)
    ctx.move_to(-62, 0); ctx.curve_to(-20, 12, 20, 12, 62, 0); stroke(ctx, "#5A1A1A", 4, a)
    ctx.restore()

def thought(ctx, x, y, u, s="?"):
    if u <= 0: return
    a = smooth(u)
    for k, (dx, dy, r) in enumerate(((-60, 70, 10), (-36, 40, 16))): ell(ctx, x + dx, y + dy, r, r); fs(ctx, "#F4F1E8", "#1A1622", 3, a)
    ell(ctx, x, y - 20, 70 * a, 54 * a); fs(ctx, "#F4F1E8", "#1A1622", 4, a)
    text(ctx, s, x, y, 70, "#1A1622", "display", align="center", a=a)

# ---------------- people
def desk_room(ctx, T, screen_fn, crew, monitor=(560, 170, 800, 450)):
    """Control room: big monitor showing screen_fn, crew standing behind a desk.
    crew = list of (char, x, mood, hands, look, talk)."""
    st.room(ctx, T, False, "#24303E", 860, window=False)
    mx, my, mw, mh = monitor
    rrect(ctx, mx - 20, my - 20, mw + 40, mh + 40, 18); fill(ctx, "#0E141A")
    frame_in(ctx, mx, my, mw, mh, screen_fn, "#3A4A5A", 8)
    for ch, x, mood, hands, look, talk in crew:
        st.person(ctx, min(max(x, 330), 1600), 980, 1.05, T, ch, 1 if x < 960 else -1, mood, hands, look=look, talk=talk, rim="#9FE3FF", shadow=False)
    rrect(ctx, 180, 800, 1560, 300, 10); ctx.set_source(lin(0, 800, 0, 1100, [(0, "#3A4552", 1), (1, "#1A2028", 1)])); ctx.fill()
    for k in range(5):
        rrect(ctx, 260 + k * 300, 820, 200, 26, 5); fill(ctx, "#0E141A")
        for j in range(6): ell(ctx, 280 + k * 300 + j * 30, 833, 5, 5); fill(ctx, ("#4ACBFF", "#6CCB5F", "#FFC24A")[(j + k) % 3], .8)

def lab_room(ctx, T, crew, scope=True):
    st.room(ctx, T, False, "#2E3E4C", 860, window=False)
    for i in range(5):
        sx = 160 + i * 130; rrect(ctx, sx, 300, 70, 110, 10); fs(ctx, "#2A3644", "#0E141A", 3)
        ctx.rectangle(sx + 10, 340, 50, 60); fill(ctx, ("#5AC8FA", "#7ACB4A", "#E0A938", "#E8735A", "#C94A4A")[i], .55)
    for ch, x, mood, hands, look, talk in crew:
        st.person(ctx, x, 980, 1.05, T, ch, 1 if x < 960 else -1, mood, hands, look=look, talk=talk, shadow=False)
    rrect(ctx, 120, 790, 1680, 40, 6); fs(ctx, "#C9D2DA", "#1A2028", 4)
    ctx.rectangle(150, 830, 40, 260); ctx.rectangle(1730, 830, 40, 260); fill(ctx, "#5A6670")
    if scope:   # microscope on the bench
        ctx.move_to(1260, 790); ctx.line_to(1340, 790); stroke(ctx, "#1A2028", 14)
        ctx.move_to(1300, 790); ctx.curve_to(1360, 720, 1360, 660, 1310, 610); stroke(ctx, "#E6ECF0", 18)
        rrect(ctx, 1270, 560, 40, 110, 8); fs(ctx, "#E6ECF0", "#1A2028", 3); ctx.rectangle(1240, 690, 120, 14); fill(ctx, "#1A2028")

# ---------------- anatomy checklist (shots 63-65)
def anatomy(ctx, T, marks):
    """marks = list of (label, t0): each gets a red X at t0."""
    ctx.set_source(rad(960, 540, 100, 1200, [(0, "#14324A", 1), (1, "#03101C", 1)])); ctx.paint()
    bone_block(ctx, 160, 760, 760, 240, T, 5)
    osedax(ctx, 540, 770, 2.4, T, 1, 1, 1, 2)
    for k, (lab_, t0) in enumerate(marks):
        y = 330 + k * 170; u = on(T, t0, .3)
        rrect(ctx, 1080, y - 70, 600, 120, 16); fill(ctx, "#05101A", .7)
        text(ctx, lab_, 1130, y + 12, 64, "#FFFFFF", "display", a=max(.35, smooth(u)))
        xmark(ctx, 1600, y - 10, 38, seg(T, t0, t0 + .35))

# ---------------- three shift chips (used in several shots)
SHIFTS = [("1", "SCAVENGERS", "#E8735A"), ("2", "BONE EATERS", "#FF4A3A"), ("3", "NIGHT SHIFT", "#7FE3FF")]
def shift_chips(ctx, T, times, y=900, active=None):
    for k, (n, lab_, c) in enumerate(SHIFTS):
        u = on(T, times[k], .4) if times[k] is not None else 0
        if u <= 0: continue
        x = 420 + k * 540; a = smooth(u) * (1 if active in (None, k) else .4)
        rrect(ctx, x - 230, y - 60, 460, 90, 45); fill(ctx, "#05101A", .75 * a); rrect(ctx, x - 230, y - 60, 460, 90, 45); stroke(ctx, c, 4, a)
        ell(ctx, x - 180, y - 15, 32, 32); fill(ctx, c, a); text(ctx, n, x - 180, y + 2, 40, "#05101A", "display", align="center", a=a)
        text(ctx, lab_, x - 130, y + 2, 38, "#FFFFFF", "cond", bold=True, track=.1, a=a)

def mini_world(box, pins=(), T=0.0, labels=()):
    def f(c):
        P = real_map(c, T, box, labels=labels)
        for lon, lat, u in pins: map_pin(c, P, lon, lat, T, u)
    return f

def shellfish(ctx, x, y, s=1.0, T=0.0, a=1.0):
    """A clam, a mussel and a snail side by side (centre x, ground y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-130, 0); ctx.curve_to(-126, -50, -54, -50, -50, 0); ctx.close_path(); fs(ctx, "#EDE4CE", "#8A7E66", 3, a)
    for k in range(5): ctx.move_to(-90, 0); ctx.line_to(-124 + k * 17, -26 + 7 * abs(k - 2)); stroke(ctx, "#B8AC90", 2, a)
    ctx.save(); ctx.rotate(-.3); ell(ctx, 10, -10, 44, 17); fs(ctx, "#2A3550", "#10141F", 3, a); ell(ctx, 0, -16, 20, 5); fill(ctx, "#7A8AB0", .5 * a); ctx.restore()
    ell(ctx, 100, -26, 30, 27); fs(ctx, "#C9A46A", "#6A5030", 3, a); ctx.new_path(); ctx.arc(100, -26, 15, 0, 4.8); stroke(ctx, "#6A5030", 3, a)
    ctx.move_to(70, 0); ctx.curve_to(110, 4, 140, 2, 150, -6); stroke(ctx, "#B89A70", 8, a)
    ctx.restore()

def vent(ctx, x, y, T, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    poly(ctx, [(-90, 0), (-50, -260), (-20, -300), (20, -300), (50, -250), (100, 0)]); ctx.set_source(lin(-90, 0, 100, 0, [(0, "#2A2420", 1), (.5, "#4A3E34", 1), (1, "#1A1612", 1)])); ctx.fill()
    for k in range(14):
        ph = (T * .35 + k / 14) % 1; r = 20 + 120 * ph
        ell(ctx, 10 * math.sin(k * 2.1 + T) * ph * 3, -300 - 520 * ph, r, r * .8); fill(ctx, "#15120F", .55 * (1 - ph))
    glow(ctx, 0, -300, 60, "#FF8A3A", .45)
    ctx.restore()

# ---------------- real-photo b-roll pop-ups (used sparingly: 4 in the whole film)
_PH = {}
PHOTO_CREDITS = {
    "davidson": "NOAA National Marine Sanctuaries / OET · CC BY 2.0",
    "octopuses": "NOAA National Marine Sanctuaries / OET · CC BY 2.0",
    "mats": "Craig Smith / NOAA · public domain",
    "osedax": "Syced, Enoshima Aquarium · CC0",
}

def photo_pop(ctx, T, t0, dur, name, cx=1420, cy=420, w=600, tag="REAL PHOTO"):
    """A framed real photo that pops in over the animation for a beat, slowly pushing in, then fades."""
    u_in = seg(T, t0, t0 + .45); u_out = seg(T, t0 + dur - .35, t0 + dur)
    if u_in <= 0 or u_out >= 1: return
    a = smooth(u_in) * (1 - smooth(u_out))
    if name not in _PH:
        import pathlib
        _PH[name] = cairo.ImageSurface.create_from_png(str(pathlib.Path(__file__).parent / "photos" / f"{name}.png"))
    img = _PH[name]; iw, ih = img.get_width(), img.get_height()
    h = w * 9 / 16
    k = .86 + .14 * back_out(min(1, u_in))
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-.025); ctx.scale(k, k)
    rrect(ctx, -w / 2 - 6, -h / 2 - 2, w + 24, h + 50, 12); fill(ctx, "#000000", .45 * a)          # drop shadow
    rrect(ctx, -w / 2 - 12, -h / 2 - 12, w + 24, h + 50, 10); fill(ctx, "#F4F1EA", a)              # print border, deep bottom for the credit
    ctx.save(); ctx.rectangle(-w / 2, -h / 2, w, h); ctx.clip()
    z = max(w / iw, h / ih) * (1.0 + .08 * seg(T, t0, t0 + dur))                                     # slow push-in
    ctx.scale(z, z); ctx.set_source_surface(img, -iw / 2, -ih / 2); ctx.paint_with_alpha(a)
    ctx.restore()
    for g in range(90):                                                                               # light film grain
        gx = (hash1(g, int(T * 24) % 97) - .5) * w; gy = (hash1(g + 300, int(T * 24) % 89) - .5) * h
        ell(ctx, gx, gy, 1.2, 1.2); fill(ctx, "#FFFFFF", .12 * a)
    rrect(ctx, -w / 2 + 14, -h / 2 + 14, 170, 34, 6); fill(ctx, "#D7372C", a)
    text(ctx, tag, -w / 2 + 99, -h / 2 + 38, 22, "#FFFFFF", "cond", bold=True, align="center", a=a)
    text(ctx, PHOTO_CREDITS.get(name, ""), 0, h / 2 + 26, 17, "#3A3530", "cond", align="center", a=a)
    ctx.restore()
