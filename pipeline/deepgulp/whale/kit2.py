"""Extended kit for the Sperm Whale film: plan-indexed shots, captions, worlds and props."""
from kit import *
import plan as PLAN

# ---------------- plan-indexed timing: shot i runs from its anchor word to the next shot's anchor
T0 = PLAN.build(str(HERE / "scene_plan.md"))
T0.append(END)
def pshot(i, trans="cut", td=.35):
    """Shot number i (1-based, as in scene_plan.md)."""
    return shot(T0[i - 1], T0[i], PLAN.S[i - 1][1], trans, td)
def ts(i): return T0[i - 1]
def te(i): return T0[i]

# ---------------- captions: small, one line, at the very bottom, never overlapping each other
def _caption_chunks(maxc=46):
    import re
    from realism.wordalign import norm_tokens
    words = WT.words; k = 0; disp = []
    for s in WT.sent:
        for dw in s["text"].split():
            n = len(norm_tokens(dw))
            if n == 0: continue
            disp.append([dw, words[k]["s"], words[k + n - 1]["e"], s["i"]]); k += n
    chunks, cur = [], []
    for i, d in enumerate(disp):
        cur.append(d)
        line = " ".join(x[0] for x in cur)
        nxt = disp[i + 1] if i + 1 < len(disp) else None
        brk = nxt is None or nxt[3] != d[3] or len(line) + 1 + len(nxt[0]) > maxc or (re.search(r"[,;:]$", d[0]) and len(line) > 22)
        if brk: chunks.append([line, cur[0][1], cur[-1][2]]); cur = []
    for i in range(len(chunks) - 1):                    # each caption holds until the next starts (max +0.6 s), never overlapping
        chunks[i][2] = min(chunks[i + 1][1] - .02, chunks[i][2] + .6)
    return chunks
CAPS = _caption_chunks()

def captions(ctx, T, fi):
    for line, a, b in CAPS:
        if a - .05 <= T <= b:
            size = 24; wdt = text_w(ctx, line, "sans", size, True) + 30
            if wdt > 1500: size = 24 * 1500 / wdt; wdt = 1500
            rrect(ctx, 960 - wdt / 2, 1026, wdt, 40, 8); fill(ctx, "#000000", .6)
            text(ctx, line, 960, 1054, size, "#FFFFFF", "sans", bold=True, align="center")
            break

# ---------------- generic helpers
def xmark(ctx, x, y, r, u, c="#FF4A3A"):
    if u <= 0: return
    a = smooth(seg(u, 0, .5)); b = smooth(seg(u, .5, 1))
    ctx.move_to(x - r, y - r); ctx.line_to(x - r + 2 * r * a, y - r + 2 * r * a); stroke(ctx, c, 12)
    if b > 0: ctx.move_to(x + r, y - r); ctx.line_to(x + r - 2 * r * b, y - r + 2 * r * b); stroke(ctx, c, 12)

def icon(ctx, kind, x, y, s=1.0, T=0.0, c="#E6F6FF", a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if kind == "sonar":
        for r in (30, 60, 90): ctx.new_path(); ctx.arc(-60, 40, r, -1.0, .2); stroke(ctx, c, 6, a)
        ell(ctx, -60, 40, 10, 10); fill(ctx, c, a)
    elif kind in ("satellite",):
        rrect(ctx, -20, -20, 40, 40, 6); fs(ctx, c, None); ctx.rectangle(-90, -12, 60, 24); ctx.rectangle(30, -12, 60, 24); fill(ctx, c, a * .8)
        ctx.move_to(0, 20); ctx.line_to(0, 46); stroke(ctx, c, 5, a)
    elif kind == "radio":
        ctx.move_to(0, 60); ctx.line_to(0, -40); stroke(ctx, c, 7, a)
        for r in (25, 45): ctx.new_path(); ctx.arc(0, -40, r, -2.4, -.7); stroke(ctx, c, 5, a)
    elif kind == "gps":
        ctx.new_path(); ctx.move_to(0, 60); ctx.curve_to(-60, -10, -40, -70, 0, -70); ctx.curve_to(40, -70, 60, -10, 0, 60); fs(ctx, c, None); ell(ctx, 0, -25, 18, 18); fill(ctx, "#0A2236", a)
    elif kind == "wifi":
        for r in (20, 45, 70): ctx.new_path(); ctx.arc(0, 40, r, -2.4, -.75); stroke(ctx, c, 8, a)
        ell(ctx, 0, 40, 8, 8); fill(ctx, c, a)
    elif kind == "sun":
        ell(ctx, 0, 0, 34, 34); fill(ctx, "#FFD45A", a)
        for k in range(10): an = k / 10 * TAU; ctx.move_to(46 * math.cos(an), 46 * math.sin(an)); ctx.line_to(66 * math.cos(an), 66 * math.sin(an))
        stroke(ctx, "#FFD45A", 6, a)
    elif kind == "clock":
        ell(ctx, 0, 0, 60, 60); fs(ctx, "#0A2236", c, 5); ctx.move_to(0, 0); ctx.line_to(0, -40); ctx.move_to(0, 0); ctx.line_to(28 * math.cos(T), 28 * math.sin(T)); stroke(ctx, c, 6, a)
    elif kind == "thermo":
        rrect(ctx, -14, -70, 28, 110, 14); fs(ctx, "#0A2236", c, 4); ell(ctx, 0, 50, 26, 26); fill(ctx, "#5AC8FA", a); ctx.rectangle(-6, -10, 12, 50); fill(ctx, "#5AC8FA", a)
    elif kind == "plant":
        ctx.move_to(0, 60); ctx.curve_to(0, 20, -10, -10, 0, -50); stroke(ctx, "#6CCB5F", 7, a)
        ctx.move_to(0, 10); ctx.curve_to(-40, -10, -50, -40, -20, -40); ctx.curve_to(-10, -30, -4, -10, 0, 10); fill(ctx, "#6CCB5F", a)
        ctx.move_to(0, -10); ctx.curve_to(40, -30, 50, -60, 20, -60); ctx.curve_to(10, -50, 4, -30, 0, -10); fill(ctx, "#6CCB5F", a)
    elif kind == "season":
        for k in range(4): ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, 55, k * TAU / 4, (k + 1) * TAU / 4); ctx.close_path(); fill(ctx, ("#6CCB5F", "#FFD45A", "#E8735A", "#BFE3EE")[k], a)
    elif kind == "phone":
        rrect(ctx, -34, -60, 68, 120, 12); fs(ctx, "#1A1622", c, 4); rrect(ctx, -26, -48, 52, 92, 4); fill(ctx, "#203040", a)
    elif kind == "water":
        ctx.move_to(-60, 0)
        for xx in range(-60, 61, 10): ctx.line_to(xx, 10 * math.sin(xx * .1 + T * 3))
        stroke(ctx, "#5AC8FA", 8, a); ctx.move_to(-60, 30)
        for xx in range(-60, 61, 10): ctx.line_to(xx, 30 + 10 * math.sin(xx * .1 + T * 3 + 1))
        stroke(ctx, "#5AC8FA", 8, a)
    ctx.restore()

def bignum(ctx, s, x, y, u, size=110, c=wt.AMBER, sub=None, subc="#E6F6FF", plate=True):
    if u <= 0 or os.environ.get("NOLABEL"): return
    a = smooth(seg(u, 0, .35)); y = min(y, 900)
    if plate:
        wdt = max(text_w(ctx, s, "display", size), text_w(ctx, sub or "", "cond", size * .3, True)) + 80
        rrect(ctx, x - wdt / 2, y - size - 20, wdt, size + (size * .55 if sub else 0) + 50, 16); fill(ctx, "#05101A", .6 * a)
    text(ctx, s, x, y, size, c, "display", align="center", a=a)
    if sub: text(ctx, sub, x, y + size * .45, size * .3, subc, "cond", bold=True, align="center", track=.12, a=smooth(seg(u, .3, .8)))

def hud(ctx, T, title, sub=None, u=1.0): wt.hud_bg(ctx, T, title, sub, u)

def depth_gauge(ctx, x, y, depth_m, zone, a=1.0, zc="#7FE3FF"):
    rrect(ctx, x - 20, y - 70, 340, 120, 14); fill(ctx, "#05101A", .65 * a)
    text(ctx, f"{depth_m:,.0f} m", x, y, 56, "#FFFFFF", "mono", a=a)
    text(ctx, zone, x, y + 34, 24, zc, "cond", bold=True, track=.14, a=a)

# ---------------- ocean surface, sky and ships (side view)
def seascape(ctx, T, horizon=560, time="day", cam_x=0.0, sepia=0.0):
    top, mid, low = {"day": ("#6FB8DC", "#BFE3EE", "#F3EAD2"), "dawn": ("#5A6FA8", "#E8A38A", "#FBD9A0"), "dusk": ("#3B2F63", "#B3546B", "#F0A35E")}[time]
    ctx.set_source(lin(0, 0, 0, horizon, [(0, top, 1), (.7, mid, 1), (1, low, 1)])); ctx.paint()
    for i in range(5):                                   # clouds drifting
        cx = (hash1(i, 21) * 2400 - cam_x * .2 + T * 6) % 2400 - 240; cy = 90 + hash1(i, 22) * 220
        for j in range(4): ell(ctx, cx + j * 50, cy + 8 * math.sin(j), 70 - j * 6, 30); fill(ctx, "#FFFFFF", .55)
    ctx.rectangle(0, horizon, W, H - horizon)
    ctx.set_source(lin(0, horizon, 0, H, [(0, "#3E8FB8", 1), (.4, "#1F5F86", 1), (1, "#0D3350", 1)])); ctx.fill()
    for k in range(10):
        yy = horizon + 12 + k * k * 6; amp = 2 + k * .9
        ctx.move_to(0, yy)
        for x in range(0, W + 30, 30): ctx.line_to(x, yy + amp * math.sin(x * .01 + T * (1 + k * .1) - cam_x * .002 * k + k))
        stroke(ctx, "#E6F6FF", 2, .18)
    if sepia: grade(ctx, "#B08850", .35 * sepia)

def challenger(ctx, x, y, s=1.0, T=0.0, flip=False):
    """HMS Challenger: three-masted wooden steam corvette, side view. y = waterline."""
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 1.1)); ctx.rotate(.015 * math.sin(T * .9)); ctx.scale(-s if flip else s, s)
    ctx.move_to(-330, -40); ctx.line_to(330, -40); ctx.curve_to(360, -40, 380, -60, 390, -80); ctx.line_to(360, 10); ctx.curve_to(200, 40, -200, 40, -320, 10); ctx.line_to(-340, -60); ctx.close_path()
    ctx.set_source(lin(0, -80, 0, 40, [(0, "#3A2618", 1), (1, "#1A0F08", 1)])); ctx.fill_preserve(); stroke(ctx, "#0E0805", 4)
    ctx.move_to(-330, -18); ctx.line_to(350, -18); stroke(ctx, "#E8D9B8", 6)
    for i in range(12): ctx.rectangle(-280 + i * 50, -14, 18, 12); fill(ctx, "#0E0805")
    rrect(ctx, -40, -120, 40, 80, 4); fs(ctx, "#2A2A2A", "#0E0805", 3)                     # funnel
    for i in range(5):
        ph = (T * .4 + i * .2) % 1; ell(ctx, -20 - 80 * ph, -140 - 120 * ph, 20 + 40 * ph, 14 + 26 * ph); fill(ctx, "#5A5A5A", .35 * (1 - ph))
    for mx, mh in ((-220, 360), (40, 420), (240, 340)):
        ctx.move_to(mx, -40); ctx.line_to(mx, -40 - mh); stroke(ctx, "#2A1A10", 8)
        for k, (wd, yy) in enumerate(((150, .25), (120, .5), (90, .72))):
            yv = -40 - mh * yy; bil = 10 * math.sin(T * 1.3 + mx + k)
            ctx.move_to(mx - wd, yv); ctx.line_to(mx + wd, yv); stroke(ctx, "#2A1A10", 5)
            ctx.move_to(mx - wd + 6, yv + 4); ctx.curve_to(mx - wd + 10 + bil, yv + 40, mx + wd - 10 + bil, yv + 40, mx + wd - 6, yv + 4)
            ctx.line_to(mx + wd - 10, yv + mh * .2); ctx.curve_to(mx + bil * 1.5, yv + mh * .24, mx + bil * 1.5, yv + mh * .24, mx - wd + 10, yv + mh * .2); ctx.close_path()
            ctx.set_source(lin(mx - wd, 0, mx + wd, 0, [(0, "#E2D6BC", 1), (.5, "#F6EEDC", 1), (1, "#CDBF9F", 1)])); ctx.fill_preserve(); stroke(ctx, "#8A7A5A", 2)
    ctx.move_to(-330, -60); ctx.line_to(-220, -400); ctx.line_to(40, -460); ctx.line_to(240, -380); ctx.line_to(390, -80); stroke(ctx, "#2A1A10", 2, .7)
    fl = 8 * math.sin(T * 4)
    ctx.move_to(-220, -400); ctx.line_to(-170, -395 + fl); ctx.line_to(-170, -365 + fl); ctx.line_to(-220, -370); ctx.close_path(); fill(ctx, "#C0392B")
    ctx.restore()

def deck(ctx, T, cam=None, rail_y=760):
    """Wooden deck of HMS Challenger at sea: sky, sea beyond the rail, planks, rail, mast and rigging."""
    seascape(ctx, T, 520)
    ctx.rectangle(0, rail_y, W, H - rail_y); ctx.set_source(lin(0, rail_y, 0, H, [(0, "#8A6440", 1), (1, "#4A3020", 1)])); ctx.fill()
    for i in range(0, W, 120): ctx.move_to(i + (rail_y - 760) * 0, rail_y); ctx.line_to(i - 260, H); stroke(ctx, "#3A2416", 3, .6)
    ctx.rectangle(0, rail_y - 120, W, 16); fs(ctx, "#5A3A22", "#2A1A10", 3)                      # rail
    for i in range(0, W + 1, 90): ctx.rectangle(i, rail_y - 110, 12, 110); fill(ctx, "#4A2E1A")
    ctx.rectangle(0, rail_y - 4, W, 10); fill(ctx, "#2A1A10")
    ctx.rectangle(1640, 0, 46, rail_y); ctx.set_source(lin(1640, 0, 1686, 0, [(0, "#3A2416", 1), (.5, "#6A4A2E", 1), (1, "#2A1A10", 1)])); ctx.fill()
    ctx.move_to(1663, 40); ctx.line_to(900, rail_y - 120); ctx.move_to(1663, 40); ctx.line_to(1920, rail_y - 120); stroke(ctx, "#2A1A10", 3, .7)

def coil(ctx, x, y, r=60):
    for k in range(5): ell(ctx, x, y, r - k * 9, (r - k * 9) * .35); stroke(ctx, "#C9A777", 7); ell(ctx, x, y, r - k * 9, (r - k * 9) * .35); stroke(ctx, "#6A4A2E", 2)

def rope_line(ctx, pts, a=1.0, w_=6):
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; stroke(ctx, "#3A2A18", w_ + 3, a); ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; stroke(ctx, "#C9A777", w_, a)

# cast for the 1875 ship and later scenes (each distinct)
st.CHARS["captain"] = dict(head="#EFD2B4", top="#1F2E4F", legs="#141A2A", hair="cap", haircol="#141A2A", eye="#1A1622")
st.CHARS["sailorA"] = dict(head="#F2D7B8", top="#D8DEE6", legs="#2B3550", hair="short", haircol="#B5652E", eye="#1A1622")
st.CHARS["sailorB"] = dict(head="#D9B08C", top="#7A4E3A", legs="#2B2D42", hair="cap", haircol="#3A4A6A", eye="#1A1622")
st.CHARS["scientist"] = dict(head="#F0D9BE", top="#4A3A2E", legs="#2A2420", hair="short", haircol="#6A5A4A", eye="#1A1622")
st.CHARS["petermann"] = dict(head="#EAD0B2", top="#2A2A33", legs="#1A1A22", hair="short", haircol="#4A3A2A", eye="#1A1622")
st.CHARS["diver"] = dict(head="#E9C9A6", top="#2FA39A", legs="#1F6B66", hair="short", haircol="#3A2A1A", eye="#1A1622")
st.CHARS["kobayashi"] = dict(head="#EDD3B5", top="#F4F4F0", legs="#2B3550", hair="short", haircol="#101010", eye="#1A1622")
st.CHARS["pilot"] = dict(head="#E6C7A2", top="#2E3A4A", legs="#1E2430", hair="short", haircol="#3A2A1A", eye="#1A1622")
st.CHARS["cameron"] = dict(head="#EFD3B6", top="#3E8A3E", legs="#1E2A1E", hair="cap", haircol="#2E6A2E", eye="#1A1622")
st.CHARS["vescovo"] = dict(head="#E8CBA8", top="#1E2230", legs="#14161E", hair="short", haircol="#5A4A3A", eye="#1A1622")
st.CHARS["radio"] = dict(head="#D7AE88", top="#B8A47A", legs="#4A4232", hair="short", haircol="#2A1E14", eye="#1A1622")
st.CHARS["biologist"] = dict(head="#F1D8BC", top="#F4F1E8", legs="#3A3550", hair="short", haircol="#B0B0B0", eye="#1A1622")
st.CHARS["astro"] = dict(head="#F2F2F2", top="#F2F2F2", legs="#DADADA", hair=None, eye="#1A1622")

# ---------------- maps and geology
def pacific_map(ctx, T, zoom=1.0, cx=960, cy=540, trench_u=1.0, label_u=1.0, parchment=False):
    """Stylised bathymetry of the western Pacific around the Mariana arc. Islands roughly placed (approximate)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(zoom, zoom); ctx.translate(-960, -540)
    if parchment:
        ctx.set_source(rad(960, 540, 200, 1300, [(0, "#EAD9B0", 1), (1, "#B89A66", 1)])); ctx.paint()
        dc, lc = "#7A6A4A", "#5A4A30"
    else:
        ctx.set_source(rad(960, 540, 100, 1300, [(0, "#1C5F86", 1), (1, "#0A2A44", 1)])); ctx.paint()
        dc, lc = "#7FE3FF", "#E6F6FF"
    for k in range(9):                                   # contour lines
        ctx.new_path(); ctx.arc(700, 330, 380 + k * 70, -.3, 1.6); stroke(ctx, dc, 1.2, .25)
    arc = [(700 + 520 * math.cos(a), 330 + 520 * math.sin(a)) for a in [-.15 + i / 30 * 1.55 for i in range(31)]]
    p = part(arc, trench_u)
    if len(p) > 1:
        ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#02101C" if not parchment else "#3A2A18", 26, .85)
        ctx.move_to(*p[0]); [ctx.line_to(*q) for q in p[1:]]; stroke(ctx, "#FF6A4A" if not parchment else "#8A2A1A", 4, .9)
    for i, (ix, iy, r, nm) in enumerate(((930, 420, 14, "Saipan"), (880, 580, 18, "Guam"), (975, 300, 10, ""), (1010, 190, 8, ""), (1035, 90, 7, ""))):
        ell(ctx, ix, iy, r, r * .8); fill(ctx, "#C9B27A" if not parchment else "#8A7A4A")
        if nm: text(ctx, nm, ix - 30, iy + 6, 22, lc, "cond", bold=True, align="right", a=label_u)
    ctx.restore()
    return [(cx + (x - 960) * zoom, cy + (y - 540) * zoom) for x, y in arc]

def subduction(ctx, T, u=1.0, show_labels=1.0, glow_v=0.0):
    """Cross-section: ocean, Pacific Plate (left) diving under the Mariana Plate (right) into the mantle."""
    ctx.set_source(lin(0, 0, 0, H, [(0, "#9CD3EA", 1), (.12, "#9CD3EA", 1), (.12, "#2A79A8", 1), (.36, "#0B3550", 1), (.36, "#E07A3A", 1), (1, "#7A1E0A", 1)])); ctx.paint()
    for i in range(14):                                  # mantle convection glow
        x = hash1(i, 5) * W; y = 520 + hash1(i, 6) * 560 + 20 * math.sin(T * .5 + i)
        ctx.set_source(rad(x, y, 0, 160, [(0, "#FFB060", .35), (1, "#FFB060", 0)])); ell(ctx, x, y, 160, 160); ctx.fill()
    sh = 90 * u
    slab = [(0, 360), (900 + sh * .3, 360), (1040 + sh * .3, 420 + sh * .2), (1220 + sh, 760 + sh), (1150 + sh, 820 + sh), (980 + sh * .3, 520), (0, 520)]
    poly(ctx, slab); ctx.set_source(lin(0, 360, 0, 520, [(0, "#4A5A6A", 1), (1, "#2A3440", 1)])); ctx.fill_preserve(); stroke(ctx, "#0E141A", 4)
    for i in range(0, 900, 60): ctx.move_to(i + (T * 6) % 60, 380); ctx.line_to(i + 20 + (T * 6) % 60, 500); stroke(ctx, "#6A7A8A", 2, .5)
    poly(ctx, [(1040, 360), (W, 330), (W, 560), (1300, 600), (1120, 470)]); ctx.set_source(lin(0, 330, 0, 600, [(0, "#6A5A4A", 1), (1, "#3A3028", 1)])); ctx.fill_preserve(); stroke(ctx, "#1A140E", 4)
    poly(ctx, [(1250, 330), (1330, 200), (1410, 330)]); fill(ctx, "#5A4A3A")
    if glow_v: glow(ctx, 1330, 200, 90, "#FF7A2A", glow_v)
    ctx.move_to(960, 360); ctx.line_to(1040, 470); ctx.line_to(1110, 360); fill(ctx, "#05223A", .6)
    if show_labels:
        text(ctx, "PACIFIC PLATE", 300, 460, 40, "#FFFFFF", "cond", bold=True, track=.12, a=show_labels)
        text(ctx, "MARIANA PLATE", 1480, 470, 40, "#FFFFFF", "cond", bold=True, track=.12, a=show_labels)
        text(ctx, "MANTLE", 600, 860, 46, "#FFE2B0", "cond", bold=True, track=.2, a=show_labels)
        text(ctx, "TRENCH", 1040, 300, 30, "#E6F6FF", "cond", bold=True, align="center", a=show_labels)

def globe(ctx, T, cx, cy, R, ring=0.0, quake=0.0):
    ell(ctx, cx, cy, R, R); ctx.set_source(rad(cx - R * .3, cy - R * .3, 10, R * 1.1, [(0, "#3FA2CF", 1), (1, "#0A2A44", 1)])); ctx.fill()
    ctx.save(); ell(ctx, cx, cy, R, R); ctx.clip()
    rot = T * 6
    for i, (lx, ly, rx, ry) in enumerate(((-.75, -.2, .32, .45), (.78, -.25, .3, .5), (.55, .55, .25, .18), (-.4, .6, .2, .2))):
        ell(ctx, cx + (lx * R + rot) , cy + ly * R, rx * R, ry * R); fill(ctx, "#5A9A5A")
    ctx.restore()
    if ring > 0:
        pts = [(cx + R * .62 * math.cos(a), cy + R * .62 * math.sin(a) * .95) for a in [math.pi * (.62 + 1.75 * k / 60) for k in range(61)]]
        p = part(pts, ring)
        for k, (x, y) in enumerate(p[::3]):
            fl = .6 + .4 * math.sin(T * 6 + k); ell(ctx, x, y, 7, 7); fill(ctx, "#FF6A2A", fl); glow(ctx, x, y, 26, "#FF6A2A", .4 * fl)
    if quake > 0:
        for k in range(3):
            r = (quake * 300 + k * 80) % 300; ctx.new_path(); ctx.arc(cx + R * .5, cy - R * .1, r, 0, TAU); stroke(ctx, "#FFE2B0", 3, .5 * (1 - r / 300))
    ctx.set_source(rad(cx + R * .4, cy + R * .4, R * .3, R * 1.05, [(0, "#000", 0), (1, "#000", .55)])); ell(ctx, cx, cy, R, R); ctx.fill()

# ---------------- deep-sea floor + creatures
def floor(ctx, T, y=760, kind="ivory", cam_x=0.0, depth=1.0, snow=True):
    tint = ("#0A2E48", "#04182A", "#010810") if depth > .5 else ABYSS
    X.abyss_bg(ctx, T, depth=.6, seed=17, tint=tint)
    if snow: X.snow(ctx, T, 100, seed=23, layer_z=.5, a=.4, fall=-10)
    col = {"ivory": ("#CFC6AE", "#6E6656"), "grey": ("#8A8A86", "#3E3E3A"), "lunar": ("#A9A79E", "#4A4A46")}[kind]
    ctx.move_to(0, H)
    for x in range(0, W + 40, 40): ctx.line_to(x, y + 18 * math.sin((x + cam_x) * .006) + 10 * math.sin((x + cam_x) * .017))
    ctx.line_to(W, H); ctx.close_path(); ctx.set_source(lin(0, y - 20, 0, H, [(0, col[0], 1), (1, col[1], 1)])); ctx.fill()
    for i in range(30):
        x = (hash1(i, 31) * 2600 - cam_x) % 2600 - 300; yy = y + 40 + hash1(i, 32) * 260
        ell(ctx, x, yy, 6 + 22 * hash1(i, 33), 3 + 6 * hash1(i, 33)); fill(ctx, col[1], .4)

def lit(ctx, x, y, r=700, a=.55):
    """A submersible's floodlight pool on the floor/creatures."""
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(rad(x, y, 0, r, [(0, "#FFF2D8", a * .5), (.6, "#FFF2D8", a * .12), (1, "#FFF2D8", 0)])); ell(ctx, x, y, r, r * .6); ctx.fill(); ctx.restore()

def snailfish(ctx, x, y, s=1.0, T=0.0, flip=False, a=1.0, xray=0.0, melt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    wv = lambda u: 10 * math.sin(T * 3 - u * 5) * u
    top = [(150, -10), (110, -42), (40, -52), (-60, -38), (-160, -12 + wv(1) * .2), (-230, wv(1))]
    bot = [(-230, wv(1) + 4), (-160, 16 + wv(1) * .2), (-60, 40), (40, 52 - 20 * melt), (110, 40), (150, 10)]
    pts = spline_pts(top + bot, 6, True)
    if melt: pts = [(px * (1 + .25 * melt), py * (1 - .45 * melt) + 30 * melt) for px, py in pts]
    poly(ctx, pts); ctx.set_source(lin(0, -50, 0, 50, [(0, "#F7C9CF", .88 * a), (1, "#E89AA6", .80 * a)])); ctx.fill_preserve(); stroke(ctx, "#B86A78", 3, a)
    ctx.move_to(-40, -48); ctx.curve_to(-80, -70, -160, -50, -220, -6); stroke(ctx, "#F2B6BF", 6, .6 * a)
    ctx.move_to(-40, 48); ctx.curve_to(-80, 70, -160, 50, -220, 8); stroke(ctx, "#F2B6BF", 6, .6 * a)
    ell(ctx, 30, 10, 34, 22); fill(ctx, "#B0505E", .35 + .5 * xray)               # liver seen through the skin
    if xray: text(ctx, "LIVER", 30, 70, 22, "#FFFFFF", "cond", bold=True, align="center", a=xray)
    ell(ctx, 112, -10, 9, 9); fill(ctx, "#1A1622", a); ell(ctx, 115, -13, 3, 3); fill(ctx, "#FFFFFF", a)
    ctx.restore()

def amphipod(ctx, x, y, s=1.0, T=0.0, flip=False, metal=0.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    base = mix("#F3E6D2", "#C8D2DA", metal)
    for k in range(7):
        sx = 50 - k * 18; sy = -6 * math.sin(k * .5)
        ell(ctx, sx, sy, 16, 20 - k); fs(ctx, base, "#8A7A66", 2.5)
        ctx.move_to(sx, sy + 16); ctx.line_to(sx - 6 + 4 * math.sin(T * 8 + k), sy + 34); stroke(ctx, "#B8A890", 3, a)
    ell(ctx, 66, -4, 14, 12); fs(ctx, base, "#8A7A66", 2.5)
    ctx.move_to(76, -10); ctx.curve_to(110, -40, 130, -30, 140, -20 + 5 * math.sin(T * 5)); stroke(ctx, "#B8A890", 2.5)
    ell(ctx, 70, -8, 3, 3); fill(ctx, "#1A1622")
    if metal > 0:
        ctx.move_to(-70, -24); ctx.curve_to(0, -40, 50, -30, 80, -16); stroke(ctx, "#FFFFFF", 4, .7 * metal)
        glow(ctx, 0, -10, 110, "#BFE3FF", .25 * metal)
    ctx.restore()

def cucumber(ctx, x, y, s=1.0, T=0.0, a=.8):
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * .7 + x)); ctx.scale(s, s)
    pts = spline_pts([(-90, 0), (-40, -40 - 4 * math.sin(T)), (50, -36), (100, -6), (60, 30), (-40, 28)], 6, True)
    poly(ctx, pts); ctx.set_source(lin(0, -40, 0, 30, [(0, "#C9A8F0", a * .7), (1, "#8A5ACF", a * .6)])); ctx.fill_preserve(); stroke(ctx, "#E4D2FF", 2, a)
    for k in range(6): ell(ctx, -60 + k * 25, 26, 6, 10); fill(ctx, "#B08AE6", a * .6)
    ell(ctx, 10, -6, 40, 14); fill(ctx, "#6A3AA6", .25 * a)
    ctx.restore()

def xeno(ctx, x, y, s=1.0, T=0.0, seed=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ell(ctx, 0, 0, 110, 60); fs(ctx, "#B8AE96", "#6A6250", 3)
    for k in range(9):
        r = 20 + k * 10; ctx.new_path(); ctx.arc(0, 0, r, hash1(k, seed) * 6, hash1(k, seed) * 6 + 4.2); ctx.save(); ctx.scale(1, .55); ctx.restore(); stroke(ctx, "#7A705C", 3, .8)
    ctx.restore()

def squid(ctx, x, y, s=1.0, T=0.0, flip=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    pts = spline_pts([(-220, 0), (-120, -40), (60, -36), (110, 0), (60, 36), (-120, 40)], 6, True)
    poly(ctx, pts); ctx.set_source(lin(0, -40, 0, 40, [(0, "#C2584A", 1), (1, "#7A2E22", 1)])); ctx.fill_preserve(); stroke(ctx, "#3A140E", 3)
    poly(ctx, [(-220, 0), (-280, -50), (-260, 0), (-280, 50)]); fill(ctx, "#A8463A")
    for k in range(8):
        ctx.move_to(100, -16 + k * 4); ctx.curve_to(200, -30 + k * 8 + 20 * math.sin(T * 2 + k), 300, -20 + k * 6 + 30 * math.sin(T * 1.6 + k), 380, -10 + k * 4 + 20 * math.sin(T * 1.3 + k))
        stroke(ctx, "#A8463A", 6 - k * .3)
    ell(ctx, 70, -10, 18, 18); fill(ctx, "#F2F2E8"); ell(ctx, 74, -10, 9, 9); fill(ctx, "#101010")
    ctx.restore()

def angler(ctx, x, y, s=1.0, T=0.0, flip=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    lx, ly = 150 + 10 * math.sin(T * 1.3), -120 + 8 * math.sin(T * 1.7)
    ctx.move_to(40, -60); ctx.curve_to(80, -140, 130, -150, lx, ly); stroke(ctx, "#3A2A2A", 4)
    glow(ctx, lx, ly, 90, "#9AF7FF", .7 + .2 * math.sin(T * 5)); ell(ctx, lx, ly, 9, 9); fill(ctx, "#E6FFFF")
    pts = spline_pts([(-120, 0), (-60, -70), (60, -70), (110, -10), (90, 50), (-40, 60)], 6, True)
    poly(ctx, pts); ctx.set_source(lin(0, -70, 0, 60, [(0, "#3A2E30", 1), (1, "#140E10", 1)])); ctx.fill_preserve(); stroke(ctx, "#000", 3)
    poly(ctx, [(-120, 0), (-180, -40), (-170, 40)]); fill(ctx, "#2A2022")
    ctx.move_to(110, -10); ctx.line_to(30, 20); ctx.line_to(95, 46); stroke(ctx, "#0A0606", 4)
    for k in range(6):
        tx = 40 + k * 12; ctx.move_to(tx, 18 - k * 4.5); ctx.line_to(tx + 4, 34 - k * 4.5); stroke(ctx, "#F4F4F4", 3, .75)
    ell(ctx, 60, -30, 7, 7); fill(ctx, "#DDE6E6")
    ctx.restore()

def lanternfish_school(ctx, T, cx, cy, n=24, seed=4, spread=(500, 200), flip=False):
    for i in range(n):
        x = cx + (hash1(i, seed) - .5) * spread[0] + 20 * math.sin(T * .8 + i) + (T * 40 * (-1 if flip else 1)) % 200
        y = cy + (hash1(i, seed + 1) - .5) * spread[1] + 10 * math.sin(T * 1.1 + i * 2)
        ctx.save(); ctx.translate(x, y); ctx.scale(-1 if flip else 1, 1)
        ell(ctx, 0, 0, 22, 8); fill(ctx, "#5A7A8A", .9); poly(ctx, [(-20, 0), (-34, -8), (-34, 8)]); fill(ctx, "#5A7A8A", .9)
        for k in range(3): ell(ctx, 6 - k * 8, 5, 2, 2); fill(ctx, "#9AF7FF", .9)
        ctx.restore()

def nuke_sub(ctx, x, y, s=1.0, crush=0.0, T=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    pinch = 60 * crush
    top = [(-420, 0), (-380, -50), (-100, -60 + pinch * .8), (100, -60 + pinch), (380, -50), (430, 0)]
    bot = [(430, 0), (380, 50), (100, 60 - pinch), (-100, 60 - pinch * .8), (-380, 50)]
    poly(ctx, spline_pts(top + bot, 5, True)); ctx.set_source(lin(0, -60, 0, 60, [(0, "#4A5560", 1), (.4, "#2A323A", 1), (1, "#0E1216", 1)])); ctx.fill_preserve(); stroke(ctx, "#05070A", 4)
    rrect(ctx, 40, -120 + pinch, 120, 70, 14); fs(ctx, "#2A323A", "#05070A", 4)
    poly(ctx, [(-420, 0), (-480, -60), (-470, 60)]); fill(ctx, "#1A2028")
    if crush > .2:
        for k in range(6):
            cx_ = -300 + k * 110; ctx.move_to(cx_, -40 + pinch * .7); ctx.line_to(cx_ + 20, 0); ctx.line_to(cx_ - 10, 40 - pinch * .7); stroke(ctx, "#C9D2DA", 2, crush)
    ctx.restore()

def modern_sphere_sub(ctx, x, y, s=1.0, T=0.0, lights=1.0):
    """Generic modern deep submersible with a titanium crew sphere (white frame, orange top)."""
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * .8)); ctx.scale(s, s)
    rrect(ctx, -260, -170, 520, 120, 30); fs(ctx, "#E8E8E2", "#2A2A2A", 4)
    rrect(ctx, -240, -200, 480, 40, 18); fs(ctx, "#E8803A", "#2A2A2A", 4)
    ctx.rectangle(-240, -50, 480, 120); fs(ctx, "#D8D8D2", "#2A2A2A", 4)
    ell(ctx, 0, 40, 110, 110); ctx.set_source(rad(-30, 10, 10, 120, [(0, "#E6EAEE", 1), (1, "#8A949C", 1)])); ctx.fill_preserve(); stroke(ctx, "#2A2A2A", 4)
    for vx in (-50, 0, 50): ell(ctx, vx, 70, 14, 14); fill(ctx, "#203040"); ell(ctx, vx, 70, 14, 14); stroke(ctx, "#2A2A2A", 3)
    for lx in (-200, 200):
        ell(ctx, lx, 70, 16, 10); fill(ctx, "#FFF6D8", lights)
    ctx.restore()
    return [(x - 200 * s, y + 70 * s), (x + 200 * s, y + 70 * s)]

def dsc_sub(ctx, x, y, s=1.0, T=0.0, lights=1.0, rot=0.0):
    """Generic vertical torpedo-shaped green single-pilot sub."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    poly(ctx, spline_pts([(0, -380), (60, -300), (70, 200), (40, 300), (-40, 300), (-70, 200), (-60, -300)], 6, True))
    ctx.set_source(lin(-70, 0, 70, 0, [(0, "#2E6A2A", 1), (.4, "#7ACB4A", 1), (1, "#245A22", 1)])); ctx.fill_preserve(); stroke(ctx, "#0E1E0C", 4)
    ell(ctx, 0, 230, 46, 46); fs(ctx, "#C9D2DA", "#0E1E0C", 4); ell(ctx, 0, 230, 16, 16); fill(ctx, "#203040")
    ctx.rectangle(-120, 120, 240, 16); fill(ctx, "#1A2A18")
    for lx in (-120, 120): ell(ctx, lx, 128, 12, 8); fill(ctx, "#FFF6D8", lights)
    ctx.restore()

def everest(ctx, x, y, s=1.0, flip=False, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, -s if flip else s)
    pts = [(-420, 0), (-260, -260), (-180, -200), (-60, -470), (40, -380), (120, -430), (260, -190), (420, 0)]
    poly(ctx, pts); ctx.set_source(lin(0, -470, 0, 0, [(0, "#9AA4B0", a), (1, "#4A525C", a)])); ctx.fill()
    poly(ctx, [(-120, -330), (-60, -470), (40, -380), (0, -360), (-40, -400), (-80, -320)]); fill(ctx, "#FFFFFF", a)
    poly(ctx, pts); stroke(ctx, "#1A1E24", 4, a)
    ctx.restore()

def lab(ctx, T, night=False):
    st.room(ctx, T, night, "#3C4A5A", 840, window=False)
    for i in range(4):
        sx = 120 + i * 140; rrect(ctx, sx, 300, 70, 120, 10); fs(ctx, "#2A3644", "#0E141A", 3)
        ctx.rectangle(sx + 10, 350, 50, 60); fill(ctx, ("#5AC8FA", "#7ACB4A", "#E0A938", "#E8735A")[i], .5)
    rrect(ctx, 1260, 420, 420, 300, 16); fs(ctx, "#C9D2DA", "#1A2028", 5)                        # x-ray unit
    rrect(ctx, 1300, 460, 220, 150, 8); fs(ctx, "#0A1E2E", "#1A2028", 4)

def moon_scene(ctx, T):
    stars(ctx, T, seed=33)
    ell(ctx, 1500, 260, 120, 120); ctx.set_source(rad(1460, 220, 10, 130, [(0, "#7EC4E0", 1), (1, "#1A4A7A", 1)])); ctx.fill()
    ctx.move_to(0, H)
    for x in range(0, W + 40, 40): ctx.line_to(x, 720 + 20 * math.sin(x * .004) + 12 * math.sin(x * .013))
    ctx.line_to(W, H); ctx.close_path(); ctx.set_source(lin(0, 700, 0, H, [(0, "#C9C6BC", 1), (1, "#6A6862", 1)])); ctx.fill()
    for i in range(12):
        x = hash1(i, 41) * W; y = 760 + hash1(i, 42) * 260; r = 20 + 50 * hash1(i, 43)
        ell(ctx, x, y, r, r * .3); fill(ctx, "#8A877E", .6); ell(ctx, x, y - 3, r * .8, r * .22); fill(ctx, "#5A5852", .5)

def calendar(ctx, x, y, year, flip_u=0.0):
    rrect(ctx, x - 160, y - 200, 320, 360, 18); fs(ctx, "#F4F1E8", "#1A1622", 6)
    ctx.rectangle(x - 160, y - 200, 320, 80); fill(ctx, "#C0392B")
    text(ctx, str(int(year)), x, y + 70, 120, "#1A1622", "display", align="center")
    if 0 < flip_u < 1:
        rrect(ctx, x - 160, y - 120 + 280 * flip_u, 320, 280 * (1 - flip_u), 4); fill(ctx, "#E8E2D4", .9)

def tick(ctx, x, y, s, c="#6CCB5F", a=1.0):
    ctx.move_to(x - s * .5, y); ctx.line_to(x - s * .1, y + s * .4); ctx.line_to(x + s * .6, y - s * .5); stroke(ctx, c, max(4, s * .14), a)

def seat(ctx, x, y, w_=260, c="#2A3038"):
    """Simple bench seat whose top is at y (put it at the sitting character's hip line)."""
    rrect(ctx, x - w_ / 2, y, w_, 24, 6); fs(ctx, shade(c, .3), "#0E1216", 3)
    ctx.rectangle(x - w_ / 2 + 20, y + 24, 14, 200); ctx.rectangle(x + w_ / 2 - 34, y + 24, 14, 200); fill(ctx, "#0E1216")

def cbubble(ctx, x, y, w_, h_, u, fn, tail=(-30, 70)):
    """Thought bubble whose content fn(ctx) is drawn centred on (0, 0)."""
    def inner(c): c.save(); c.translate(w_ / 2, h_ / 2); fn(c); c.restore()
    st.bubble(ctx, x, y, w_, h_, u, inner, tail=tail)

# ---------------- scuba diver: same stick rig + full dive gear (wetsuit, tank, mask, regulator, fins)
st.CHARS["diver"] = dict(head="#E9C9A6", top="#1B2630", legs="#1B2630", hair="short", haircol="#3A2A1A", eye="#1A1622")
def diver_p(ctx, x, y, s, t, char="diver", face=1, mood="neutral", hands=None, look=(0, 0), lean=0.0, a=1.0, shadow=True, **kw):
    # tank first, so it sits behind the body
    br = 2.2 * math.sin(t * 1.9 + x * .01)
    shx, shy = x + lean * s * face, y + (-148 - 108 + br * .5) * s
    hpx, hpy = x + lean * .25 * s * face, y - 148 * s
    tx = (shx + hpx) / 2 - 34 * s * face
    ctx.save(); ctx.translate(tx, (shy + hpy) / 2); ctx.rotate(math.atan2(shx - hpx, hpy - shy) * .9)
    rrect(ctx, -20 * s, -70 * s, 40 * s, 130 * s, 18 * s); ctx.set_source(lin(-20 * s, 0, 20 * s, 0, [(0, "#B8901A", a), (.4, "#F5C842", a), (1, "#9A7410", a)])); ctx.fill_preserve(); stroke(ctx, "#1A1622", 3 * s, a)
    rrect(ctx, -8 * s, -86 * s, 16 * s, 18 * s, 4 * s); fs(ctx, "#5A5E66", "#1A1622", 2 * s, a)
    ctx.restore()
    P = st.person(ctx, x, y, s, t, char, face, mood, hands, look=look, lean=lean, a=a, shadow=shadow, **kw)
    hx, hy = P["head"]
    # wetsuit stripe + harness strap
    ctx.move_to(shx - 20 * s * face, shy + 10 * s); ctx.line_to(hpx + 18 * s * face, hpy - 10 * s); stroke(ctx, "#2FA39A", 5 * s, a)
    # mask over the eyes
    ex = hx + (12 + look[0] * 7) * s * face; ey = hy + (-6 + look[1] * 6) * s
    ctx.new_path(); ctx.arc(hx, hy, 46 * s, math.pi * .9, math.pi * 2.1); stroke(ctx, "#1A1622", 5 * s, a)
    rrect(ctx, ex - 30 * s, ey - 16 * s, 60 * s, 30 * s, 10 * s); ctx.set_source(lin(0, ey - 16 * s, 0, ey + 14 * s, [(0, "#BFE8F5", .55 * a), (1, "#6FB8D8", .45 * a)])); ctx.fill_preserve(); stroke(ctx, "#1A1622", 4 * s, a)
    ctx.move_to(ex - 22 * s, ey - 8 * s); ctx.line_to(ex - 8 * s, ey - 8 * s); stroke(ctx, "#FFFFFF", 2 * s, .6 * a)
    # regulator at the mouth + hose to the tank valve
    mx, my = hx + (14 + look[0] * 7) * s * face, hy + 20 * s
    ell(ctx, mx, my, 9 * s, 9 * s); fs(ctx, "#2A2A2A", "#111", 2 * s, a)
    ctx.move_to(mx, my); ctx.curve_to(mx - 30 * s * face, my + 40 * s, tx + 10 * s * face, shy - 40 * s, tx, shy - 20 * s); stroke(ctx, "#2A2A2A", 5 * s, a)
    # fins on the feet
    for dx in (-16, 16):
        fx_ = x + (dx + 10) * s * face; fy_ = y - 6 * s
        poly(ctx, [(fx_, fy_ - 8 * s), (fx_ + 70 * s * face, fy_ - 2 * s + 6 * s * math.sin(t * 5 + dx)), (fx_ + 70 * s * face, fy_ + 14 * s + 6 * s * math.sin(t * 5 + dx)), (fx_, fy_ + 8 * s)])
        fs(ctx, "#2FA39A", "#1A1622", 3 * s, a)
    return P
