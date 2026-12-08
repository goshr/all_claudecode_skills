import math
import os
"""Shared kit for the Sperm Whale film: film object, cast, worlds, helpers."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
SKILL = (HERE / open(HERE / "skill_path.txt").read().strip()).resolve()   # absolute, or relative to this folder
sys.path.insert(0, str(SKILL / "scripts")); sys.path.insert(0, str(HERE))
from techcm import *
from techcm import water as wt
from techcm import stick as st
from realism import tex as X
from realism.props import trieste
from realism.wordalign import WordTiming

WT = WordTiming.load(HERE / "timing.json")
w = lambda p, after=0: WT.word(p, after)            # film time a phrase starts
END = 585.2
import os
SCALE = {"4k": 2, "8k": 4}.get(os.environ.get("RES", ""), 1)   # RES=4k -> 3840x2160, RES=8k -> 7680x4320 master
from techcm import film as _FM
from techcm import core as _C
if SCALE != 1: _FM.W, _FM.H = 1920 * SCALE, 1080 * SCALE

def reset(ctx):
    """Back to screen space (keeps the 4K base scale)."""
    ctx.set_matrix(cairo.Matrix(SCALE, 0, 0, SCALE, 0, 0))

def _bloom(ctx, surface, amount=.12, thr=.62):
    import numpy as np
    W0, H0 = 1920, 1080
    q, c = _C.layer(W0 // 4, H0 // 4, alpha=False); c.scale(.25 / SCALE, .25 / SCALE); c.set_source_surface(surface, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint()
    h = _C.halve(q, 1); hw, hh = h.get_width(), h.get_height()
    a = np.ndarray((hh, hw, 4), np.uint8, h.get_data()).astype(np.float32) / 255
    al = np.clip((a[..., :3].max(-1) - thr) / (1 - thr), 0, 1) ** 1.4 * min(1.0, amount * 3.2)
    out = np.empty((hh, hw, 4), np.float32); out[..., :3] = a[..., :3] * al[..., None]; out[..., 3] = al
    g = cairo.ImageSurface.create_for_data(bytearray((out * 255).astype(np.uint8).tobytes()), cairo.FORMAT_ARGB32, hw, hh, hw * 4)
    g2 = _C.halve(_C.halve(g, 1), 1); m, mc = _C.layer(hw, hh); _C.paint(mc, g, a=.55); _C.paint(mc, g2, 0, 0, .9, hw / g2.get_width())
    ctx.save(); ctx.identity_matrix(); _C.paint(ctx, m, 0, 0, 1, W0 * SCALE / hw); ctx.restore()

class FilmHQ(Film):
    """Film that draws every scene in 1920x1080 units onto a SCALE-times larger canvas."""
    def _draw_scene(self, ctx, s, T, fi):
        """Draw the scene off-screen, then place it with a smooth per-shot camera move (push, pull, pan, tilt, diagonal)."""
        idx = self.scenes.index(s)
        W4, H4 = _FM.W, _FM.H
        buf, b = _C.layer(W4, H4, alpha=False); _C.src(b, self.bg); b.paint()
        b.save(); b.set_matrix(cairo.Matrix(SCALE, 0, 0, SCALE, 0, 0)); Film._draw_scene(self, b, s, T, fi); b.restore()
        u = _C.ease_io(_C.clamp((T - s.t0) / max(.5, s.t1 - s.t0 + .6)), 2)
        mode = idx % 6
        # gentle moves only: max 3.5% zoom, so nothing inside the 5% safe margin is ever cropped
        if mode == 0: z, dx, dy = 1.0 + .035 * u, 0, 0                      # push in
        elif mode == 1: z, dx, dy = 1.035 - .035 * u, 0, 0                  # pull out
        elif mode == 2: z, dx, dy = 1.03, (u - .5) * 2, 0                   # pan right
        elif mode == 3: z, dx, dy = 1.03, (.5 - u) * 2, 0                   # pan left
        elif mode == 4: z, dx, dy = 1.03, 0, (u - .5) * 2                   # tilt down
        else: z, dx, dy = 1.01 + .025 * u, (u - .5) * 1.4, (u - .5) * -1.0  # diagonal push
        mx, my = (z - 1) * W4 / 2 * .95, (z - 1) * H4 / 2 * .95
        ox, oy = -dx * mx * .5, -dy * my * .5
        ctx.save(); ctx.identity_matrix(); ctx.translate(W4 / 2 + ox, H4 / 2 + oy); ctx.scale(z, z); ctx.translate(-W4 / 2, -H4 / 2)
        ctx.set_source_surface(buf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    def _transition(self, ctx, kind, u, B, A):
        """Same transitions as Film, but sized to the real 4K canvas (Film's version uses 1920x1080 constants)."""
        W4, H4 = _FM.W, _FM.H
        e = _C.ease_io(u, 3)
        if kind == "fade":
            _C.paint(ctx, B); _C.paint(ctx, A, a=_C.smooth(u))
        elif kind in ("dip", "white"):
            col = "#000000" if kind == "dip" else "#ffffff"
            _C.paint(ctx, B if u < .5 else A)
            a = 1 - abs(2 * u - 1) ** 1.5
            if a > 0: _C.src(ctx, col, _C.clamp(a)); ctx.rectangle(0, 0, W4, H4); ctx.fill()
        elif kind in ("whip", "whipr", "push"):
            d = -1 if kind == "whipr" else 1; off = e * W4 * d
            for k in range(1 if kind == "push" else 5):
                sm = (k - 2) * 26 * SCALE * math.sin(math.pi * u) if kind != "push" else 0
                al = 1 if k == 0 else .32
                _C.paint(ctx, B, -off + sm, 0, al); _C.paint(ctx, A, (W4 * d) - off + sm, 0, al)
        else:
            Film._transition(self, ctx, kind, u, B, A)
    def frame(self, fi):
        W4, H4 = _FM.W, _FM.H
        T = fi / self.fps
        surf, ctx = _C.layer(W4, H4, alpha=False)
        _C.src(ctx, self.bg); ctx.paint()
        idx = max((i for i, s in enumerate(self.scenes) if s.t0 <= T), default=0)
        s = self.scenes[idx]; lt = T - s.t0
        if idx > 0 and s.trans != "cut" and lt < s.td:
            p = self.scenes[idx - 1]; u = lt / s.td
            a_s, a = _C.layer(W4, H4, alpha=False); _C.src(a, self.bg); a.paint(); self._draw_scene(a, s, T, fi)
            b_s, b = _C.layer(W4, H4, alpha=False); _C.src(b, self.bg); b.paint(); self._draw_scene(b, p, T, fi)
            self._transition(ctx, s.trans, u, b_s, a_s)
        else:
            self._draw_scene(ctx, s, T, fi)
        f = self.finish
        if f.get("bloom"): _bloom(ctx, surf, f["bloom"])
        ctx.save(); reset(ctx)
        for o in self.overlays:
            ctx.save(); o(ctx, T, fi); ctx.restore()
        if f.get("vignette"): _C.vignette(ctx, f["vignette"])
        if f.get("grain"): _C.grain(ctx, fi, f["grain"])
        k = min(_C.seg(T, 0, self.fade_in) if self.fade_in else 1, _C.seg(self.dur - T, 0, self.fade_out) if self.fade_out else 1)
        if k < 1: _C.flash(ctx, 1 - _C.smooth(k), "#000000")
        ctx.restore()
        return surf

    def _render_range(self, a, b, path):
        """4K: average bitrate sized so the whole film lands near 500 MB (video ~2.6 Mbps + 192 kbps audio)."""
        import subprocess
        if SCALE == 1: return Film._render_range(self, a, b, path)
        tmp = str(path) + ".tmp.mp4"
        p = subprocess.Popen([_FM.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{_FM.W}x{_FM.H}",
                              "-r", str(self.fps), "-i", "-", "-c:v", "libx264", "-preset", "faster", "-profile:v", "high", "-level", "5.1",
                              "-b:v", "4000k", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-g", str(self.fps * 2), tmp], stdin=subprocess.PIPE)
        for fi in range(a, b):
            p.stdin.write(bytes(self.frame(fi).get_data()))
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, path)

film = FilmHQ(finish=dict(grain=.012, vignette=.22, bloom=.12), fade_in=.6, fade_out=.5)

# ---------------- cast: different heads, hair, clothes so nobody looks alike
st.CHARS["walsh"] = dict(head="#F3DEC2", top="#2D4A7A", legs="#1F2433", hair="short", haircol="#2A1E14", eye="#1A1622")
st.CHARS["piccard"] = dict(head="#E2BE98", top="#6B7A45", legs="#3A3428", hair="short", haircol="#8A8478", eye="#1A1622")
st.CHARS["engineer"] = dict(head="#C98E62", top="#E0A938", legs="#2B2D42", hair="short", haircol="#111111", eye="#1A1622")
RIM = "#FFC27A"

def glasses(ctx, P, s, face=1, look=(0, 0)):
    hx, hy = P["head"]
    for dx in (-13, 15):
        ex = hx + (12 + look[0] * 7 + dx) * s * face; ey = hy + (-6 + look[1] * 6) * s
        ctx.new_path(); ctx.arc(ex, ey, 11 * s, 0, TAU); stroke(ctx, "#1A1622", 3 * s)
    ctx.move_to(hx + (12 + look[0] * 7 - 2) * s * face, hy + (-6 + look[1] * 6) * s); ctx.line_to(hx + (12 + look[0] * 7 + 4) * s * face, hy + (-6 + look[1] * 6) * s); stroke(ctx, "#1A1622", 3 * s)

def label(ctx, s, x, y, u, size=34, c="#FFFFFF", sub=None, align="center", role="cond"):
    """Clean on-screen label with a soft dark plate so it always reads."""
    if u <= 0 or os.environ.get("NOLABEL"): return
    y = min(y, 925)                                   # bottom band is reserved for captions
    a = smooth(u); wdt = text_w(ctx, s, role, size, True, track=.12) + 36
    y = max(y, size + 110)
    if align == "center": x = min(max(x, 100 + wdt / 2), 1820 - wdt / 2)
    x0 = x - wdt / 2 if align == "center" else x - 18
    rrect(ctx, x0, y - size - 10, wdt, size + 24, 8); fill(ctx, "#05101A", .55 * a)
    text(ctx, s, x, y, size, c, role, bold=True, track=.12, align=align, a=a)
    if sub: text(ctx, sub, x, y + size * .95, size * .62, "#BFE3EE", "mono", align=align, a=a * smooth(seg(u, .4, 1)))

ABYSS = ("#1A6A8C", "#0A2E48", "#03101C")
def abyss(ctx, t, seed=3, depth=.55):
    X.abyss_bg(ctx, t, depth=depth, seed=seed, tint=ABYSS)
    X.snow(ctx, t, 120, seed=seed + 1, layer_z=.45, a=.45, fall=-28)

def sub_scene(ctx, t, cam, x, y, s, lamps=1, crack=0, interior=1, near_snow=True):
    abyss(ctx, t)
    cam.apply(ctx, t)
    info = trieste(ctx, x, y, s, t, lamps=lamps, crack=crack, interior=interior)
    reset(ctx)
    for i, (lx, ly) in enumerate(info["lamps"]):
        X.beam(ctx, lx, ly, 95 + 18 * (1 if i else -1), 16, 900 * s / .8, a=.55 * lamps, t=t, seed=i)
        glow(ctx, lx, ly, 60, "#fff2cf", .6 * lamps)
    lx, ly = info["lamps"][0]
    X.snow(ctx, t, 170, seed=2, layer_z=1.0, a=.55, fall=-40, light=(lx, ly, .2, 1, 22, 900))
    if near_snow: X.snow(ctx, t, 18, seed=5, layer_z=2.0, a=.25, fall=-60)
    return info

# ---------------- the cabin world (one set, fixed positions; shots are cameras on it)
WIN = (1500, 420)
def cabin(ctx, t, T, walsh=None, piccard=None, shake=0.0, cam=None):
    """Inside the Trieste sphere. walsh/piccard = dict(mood, look, lean, hands, x)."""
    if cam: cam.apply(ctx, t, .35)
    ctx.set_source(rad(1150, 430, 60, 1400, [(0, "#6E6352", 1), (.45, "#3A342B", 1), (1, "#16130F", 1)])); ctx.paint()
    for k in range(4):                                  # curved weld rings of the sphere
        ctx.new_path(); ctx.arc(1500, 1700, 1500 - k * 230, 3.35, 4.75); stroke(ctx, "#1C1813", 9, .7)
        ctx.new_path(); ctx.arc(1500, 1700, 1494 - k * 230, 3.35, 4.75); stroke(ctx, "#C9A777", 2.5, .25)
        for j in range(14):
            a = 3.4 + j * .1; r = 1500 - k * 230 - 14
            ell(ctx, 1500 + r * math.cos(a), 1700 + r * math.sin(a), 4, 4); fill(ctx, "#C9A777", .22)
    # gauge cluster (left)
    for i, (gx, gy) in enumerate([(230, 280), (400, 230), (290, 450)]):
        ell(ctx, gx, gy, 66, 66); fill(ctx, "#1A1510")
        ell(ctx, gx, gy, 58, 58); ctx.set_source(rad(gx - 10, gy - 12, 4, 62, [(0, "#FFF7E2", 1), (1, "#D8C59A", 1)])); ctx.fill()
        for k in range(11):
            aa = -2.3 + k * .46; ctx.move_to(gx + 44 * math.cos(aa), gy + 44 * math.sin(aa)); ctx.line_to(gx + 53 * math.cos(aa), gy + 53 * math.sin(aa))
        stroke(ctx, "#2A2018", 2.4)
        a = -2.3 + 3.2 * (.5 + .2 * i) + .06 * noise1(T * 2.2, i) + .25 * shake * math.sin(T * 40 + i)
        ctx.move_to(gx, gy); ctx.line_to(gx + 44 * math.cos(a), gy + 44 * math.sin(a)); stroke(ctx, "#C0392B", 3.5)
        ell(ctx, gx, gy, 6, 6); fill(ctx, "#222")
        text(ctx, ("DEPTH", "PRESS", "O2")[i], gx, gy + 30, 15, "#3A2E22", "mono", align="center")
    # ballast panel + abort switch (right of gauges)
    rrect(ctx, 380, 560, 220, 150, 10); fs(ctx, "#2A2620", "#0E0C0A", 4)
    text(ctx, "BALLAST", 490, 600, 20, "#E8D9B8", "cond", bold=True, align="center", track=.1)
    rrect(ctx, 460, 620, 60, 70, 8); fs(ctx, "#B03A2E", "#0E0C0A", 3)
    text(ctx, "ABORT", 490, 720, 15, "#E06A5A", "mono", align="center")
    if cam: reset(ctx); cam.apply(ctx, t, .7)
    # viewport
    wx, wy = WIN
    for r_, c_ in ((118, "#0F0E0C"), (96, "#4A443A"), (74, "#1B1A18")):
        ell(ctx, wx, wy, r_, r_); fill(ctx, c_)
    ell(ctx, wx, wy, 56, 56); ctx.set_source(rad(wx, wy, 0, 56, [(0, "#2A7FA5", 1), (1, "#04131F", 1)])); ctx.fill()
    for i in range(18):
        sx = wx + (hash1(i, 3) - .5) * 96; sy = wy - 50 + ((hash1(i, 4) * 100 - T * 12) % 100)
        if (sx - wx) ** 2 + (sy - wy) ** 2 < 52 ** 2: ell(ctx, sx, sy, 1.6, 1.6); fill(ctx, "#E6FAFF", .8)
    if T >= w("jagged white fracture") + .8:
        ctx.move_to(wx - 55, wy - 6); ctx.line_to(wx - 16, wy + 5); ctx.line_to(wx + 3, wy - 11); ctx.line_to(wx + 26, wy + 7); ctx.line_to(wx + 55, wy - 2)
        stroke(ctx, "#FFFFFF", 2.2, .9)
    glow(ctx, wx, wy, 190, "#58B8E0", .22)
    if cam: reset(ctx); cam.apply(ctx, t, 1.0)
    # seats
    for bx, by, bw in ((1080, 880 - 84, 240), (740, 980 - 108, 300)):
        rrect(ctx, bx - bw / 2, by - 6, bw, 26, 6); ctx.set_source(lin(0, by - 6, 0, by + 20, [(0, "#8A7E68", 1), (1, "#2A241B", 1)])); ctx.fill()
        ctx.rectangle(bx - bw / 2 + 22, by + 20, 14, 160); ctx.rectangle(bx + bw / 2 - 36, by + 20, 14, 160); fill(ctx, "#15120E")
    jx = shake * 10 * math.sin(T * 47); jy = shake * 6 * math.sin(T * 39 + 1)
    P = W_ = None
    if piccard is not None:
        p = piccard; s = 1.05
        P = st.person(ctx, p.get("x", 1080) + jx, 880 + jy, s, T, "piccard", p.get("face", 1), p["mood"], p.get("hands"), look=p.get("look", (1, -.1)),
                      lean=p.get("lean", 0), sit=True, rim=RIM, blink_at=p.get("blink"), talk=p.get("talk", False))
        glasses(ctx, P, s, p.get("face", 1), p.get("look", (1, -.1)))
    if walsh is not None:
        q = walsh; s = 1.35
        W_ = st.person(ctx, q.get("x", 760) - jx, 980 - jy, s, T, "walsh", q.get("face", 1), q["mood"], q.get("hands"), look=q.get("look", (1, -.1)),
                       lean=q.get("lean", 0), sit=True, rim=RIM, blink_at=q.get("blink"), talk=q.get("talk", False))
    if cam: reset(ctx)
    return P, W_

def shot(t0, t1, name, trans="cut", td=.35):
    def deco(fn):
        film.scene(t0, t1, name=name, trans=trans, td=td)(lambda ctx, t, S: fn(ctx, t, S.T))
        return fn
    return deco


def stars(ctx, T, n=220, seed=7, drift=0.0):
    ctx.set_source(rad(960, 540, 100, 1300, [(0, "#0B1330", 1), (1, "#02030A", 1)])); ctx.paint()
    for i in range(n):
        x = (hash1(i, seed) * W - drift * (0.3 + hash1(i, seed + 2))) % W; y = hash1(i, seed + 1) * H
        r = .6 + 1.6 * hash1(i, seed + 3) ** 3; ell(ctx, x, y, r, r); fill(ctx, "#FFFFFF", .35 + .6 * hash1(i, seed + 4) * (.7 + .3 * math.sin(T * 2 + i)))


COL_TOP, COL_H = 0, 6400                                 # world: 0 = surface, 6400 = abyss
def column(ctx, T, cam_y, sub_y):
    """Vertical cross-section world drawn for a camera centred at cam_y (world px)."""
    top = H / 2 - cam_y
    ctx.set_source(lin(0, top - 600, 0, top + COL_H, [(0, "#BFE6F5", 1), (.06, "#4FB3D9", 1), (.10, "#1C6F9C", 1), (.3, "#0B3550", 1), (.6, "#04182A", 1), (1, "#01060C", 1)])); ctx.paint()
    if top > -400:                                       # sky + sun + waves at the surface
        ctx.rectangle(0, top - 2000, W, 2000); ctx.set_source(lin(0, top - 600, 0, top, [(0, "#7EC4E0", 1), (1, "#E8F6FA", 1)])); ctx.fill()
        glow(ctx, 1450, top - 330, 160, "#FFF6D8", .9); ell(ctx, 1450, top - 330, 60, 60); fill(ctx, "#FFF8E0")
        ctx.move_to(0, top)
        for x in range(0, W + 40, 40): ctx.line_to(x, top + 8 * math.sin(x * .012 + T * 2))
        ctx.line_to(W, top + 60); ctx.line_to(0, top + 60); ctx.close_path(); fill(ctx, "#3FA2CF", .9)
        for i in range(6):
            X.beam(ctx, 300 + i * 260, top, 90 + (i - 3) * 4, 5, 1400, c="#E8FBFF", a=.35, t=T, seed=i)
    X.snow(ctx, T, 90, seed=41, layer_z=.8, a=.4, fall=-10, cam=(0, cam_y * .2))
    sy = sub_y - cam_y + H / 2
    if -200 < sy < H + 200:
        trieste(ctx, 960, sy, .22, T, lamps=1 if sub_y > 1500 else .3)
        glow(ctx, 960, sy + 40, 90, "#FFF2CF", .35)
    return top



# ---------------- acting helpers: reactions locked to spoken words
def nod(T, times, depth=.7, dur=.45):
    """Head-nod offset for look[1]: a quick down-up at each time in `times`."""
    return sum(depth * there_and_back(seg(T, t0, t0 + dur)) for t0 in times)

def talking(T, spans):
    """True while T is inside any (t0, t1) span: drives the mouth (talk=True)."""
    return any(a <= T <= b for a, b in spans)

def paddle(T, k=0, amp=40):
    """Swimming arm stroke target (x, y) offset from the shoulder."""
    return (70 + amp * math.cos(T * 3 + k * math.pi), -10 + amp * math.sin(T * 3 + k * math.pi))
