"""Vertical 1080x1920 Short (~55 s) cut from the sperm whale film: the knocking under your boat.
Frames are re-drawn from the film engine at 4K without the horizontal captions, cropped to 9:16 with a camera
that follows the subject, then Shorts-style captions, a hook and an end card pointing to the long video are drawn on top.
Audio is cut from the final 4K mix. Run: python3 short.py stills 1,10,30 | render"""
import os, sys, math, subprocess
os.environ["RES"] = "4k"; os.environ["NOLABEL"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import film_main
from kit2 import *
from realism.wordalign import norm_tokens
film.overlays = []                                   # no horizontal captions in the Short

FPS, OW, OH = 30, 1080, 1920
VW, VH = 1080, 1920
SRC = "sperm_whale_4k.mp4"
SEGS = [(17.70, 27.50),     # the sea breaks open, a back the size of a bus
        (38.20, 59.45),     # it's a sperm whale ... looking at you with sound
        (173.80, 175.75),   # that head is a speaker
        (199.00, 210.40),   # loudest sound on Earth, 230 dB
        (229.60, 237.75)]   # it already knows ... you're sitting in it
END_CARD = 3.0
OUT = []
o = 0.0
for a, b in SEGS: OUT.append((o, a, b)); o += b - a
BODY = o; DUR = BODY + END_CARD

def src_time(u):
    for o0, a, b in OUT:
        if u < o0 + (b - a): return a + (u - o0)
    return SEGS[-1][1] - 1 / FPS

def crop_view(T):
    """(cx, cy, zoom) in 1080p units per shot; zoom < .5625 shows the whole height with a blurred fill above and below."""
    if T < ts(4): return 980, 540, .55                       # the sea breaks open, the back rises
    if ts(5) <= T < ts(6): return 780, 540, .50              # boat + whale, label
    if ts(6) <= T < ts(8): return 900, 540, 1.0              # the man on the bench, knocking
    if ts(8) <= T < ts(9): return 860, 540, .50              # whale looking at the boat with sound
    if ts(27) <= T < ts(28): return 1150, 540, .55           # the head is a speaker
    if ts(29) <= T < ts(30): return 960, 540, .50            # loudest animal, boat and whale
    if ts(30) <= T < ts(31): return 760, 540, .42            # ~230 dB card
    return 960, 540, .50                                     # sonar outline of your boat

# ---- display words with times
DISP = []
k = 0
for s in WT.sent:
    for dw in s["text"].split():
        n = len(norm_tokens(dw))
        if n == 0: continue
        DISP.append((dw, WT.words[k]["s"], WT.words[k + n - 1]["e"])); k += n
CHUNKS = []
for a, b in SEGS:
    cur = []
    for w_, s0, e0 in DISP:
        if s0 < a or s0 > b: continue
        if cur and (len(cur) >= 3 or len(" ".join(x[0] for x in cur + [(w_,)])) > 18 or cur[-1][0][-1] in ".,?!:"):
            CHUNKS.append(cur); cur = []
        cur.append((w_, s0, e0))
    if cur: CHUNKS.append(cur)

def outline_text(ctx, s, x, y, size, col, role="display", align="left", stroke=10):
    w_ = text_w(ctx, s, role, size, True)
    x0 = x - w_ / 2 if align == "center" else x
    ctx.save(); font(ctx, role, size, True); ctx.move_to(x0, y); ctx.text_path(s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(stroke); ctx.stroke_preserve()
    src(ctx, col); ctx.fill(); ctx.restore()
    return w_

def captions_v(ctx, T):
    for ch in CHUNKS:
        if ch[0][1] - .05 <= T <= ch[-1][2] + .25:
            nxt = [c for c in CHUNKS if c[0][1] > ch[0][1]]
            if nxt and T >= nxt[0][0][1] - .05: continue
            size = 84; words = [w_.upper() for w_, _, _ in ch]
            total = sum(text_w(ctx, w_ + " ", "display", size, True) for w_ in words)
            if total > 860: size *= 860 / total; total = 860
            x = 540 - total / 2
            cur_i = max([i for i, (_, s0, _) in enumerate(ch) if s0 <= T] or [0])
            for i_, ((w_, s0, e0), W_) in enumerate(zip(ch, words)):
                col = "#FFD45A" if i_ == cur_i else "#FFFFFF"
                pop = 1 + .08 * pulse(T, s0, .03, .18)
                ctx.save(); ctx.translate(x, 1640 if crop_view(T)[2] < 1080 / 1920 else 1400); ctx.scale(pop, pop)
                outline_text(ctx, W_, 0, 0, size, col); ctx.restore()
                x += text_w(ctx, W_ + " ", "display", size, True)
            break

def frame_v(oi):
    u = oi / FPS; T = src_time(u)
    surf, ctx = layer(OW, OH, alpha=False)
    big = film.frame(int(round(T * FPS)))            # 3840x2160 master frame, no captions
    s = OH / (1080 * SCALE)
    cx, cy, z0 = crop_view(T)
    half_w, half_h = 303.75 / z0, 540 / z0
    cx = clamp(cx, half_w, 1920 - half_w) if half_w < 960 else 960
    cy = clamp(cy, half_h, 1080 - half_h) if half_h < 540 else 540
    if z0 < 1080 / 1920:                                     # frame shorter than 9:16: blurred copy fills the bands
        small = cairo.ImageSurface(cairo.FORMAT_RGB24, 64, 36); sc = cairo.Context(small)
        sc.scale(64 / big.get_width(), 36 / big.get_height()); sc.set_source_surface(big, 0, 0); sc.paint()
        ctx.save(); k2 = OH / 36; ctx.translate(OW / 2 - 32 * k2, 0); ctx.scale(k2, k2)
        ctx.set_source_surface(small, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint(); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, .45); ctx.paint()
    ctx.save(); ctx.translate(OW / 2, OH / 2); ctx.scale(s * z0, s * z0); ctx.translate(-SCALE * cx, -SCALE * cy)
    ctx.set_source_surface(big, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    return overlays(ctx, u, T, surf)

def overlays(ctx, u, T, surf):
    ctx.save(); ctx.identity_matrix()
    ctx.set_source(lin(0, 0, 0, 520, [(0, "#000000", .7), (1, "#000000", 0)])); ctx.rectangle(0, 0, VW, 520); ctx.fill()
    ctx.set_source(lin(0, 1150, 0, VH, [(0, "#000000", 0), (1, "#000000", .7)])); ctx.rectangle(0, 1150, VW, VH - 1150); ctx.fill()
    if u < 2.4:                                      # hook
        a = 1 - smooth(seg(u, 2.0, 2.4))
        ctx.save(); ctx.push_group()
        outline_text(ctx, "A WHALE IS UNDER", VW / 2, 380, 96, "#FFFFFF", align="center", stroke=12)
        outline_text(ctx, "YOUR BOAT..", VW / 2, 490, 110, "#FF3B30", align="center", stroke=12)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    t0 = w("the loudest sound any animal")             # loudness fact (the film's own card shows ~230 dB next)
    if t0 - .1 <= T <= ts(30):
        k_ = smooth(seg(T, t0 - .1, t0 + .3)) * (1 - smooth(seg(T, ts(30) - .4, ts(30))))
        ctx.save(); ctx.push_group()
        outline_text(ctx, "LOUDEST ANIMAL", VW / 2, 400, 104, "#FFFFFF", align="center", stroke=12)
        outline_text(ctx, "ON EARTH", VW / 2, 510, 104, "#FF3B30", align="center", stroke=12)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k_); ctx.restore()
    t2 = w("two hundred and thirty decibels")          # the film's ~230 dB number is a label, hidden here: draw it
    if ts(30) <= T < ts(31) and T >= t2 - .1:
        k_ = smooth(seg(T, t2 - .1, t2 + .3)); pop = 1 + .12 * pulse(T, t2, .03, .25)
        ctx.save(); ctx.push_group(); ctx.translate(VW / 2, 1000); ctx.scale(pop, pop)
        outline_text(ctx, "~230 dB", 0, 0, 190, "#FFD45A", align="center", stroke=14)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k_); ctx.restore()
    tk = w("tock, tock, tock")                        # a red pulse on each knock
    for i_ in range(3):
        fl = pulse(T, tk + i_ * .55, .02, .3)
        if fl > 0: ctx.set_source_rgba(1, .15, .1, .14 * fl); ctx.paint()
    if u < BODY: captions_v(ctx, T)
    if u >= BODY - .3:                               # end card -> long video
        e = smooth(seg(u, BODY - .3, BODY + .3))
        ctx.set_source_rgba(0, 0, 0, .72 * e); ctx.paint()
        ctx.save(); ctx.push_group()
        outline_text(ctx, "WHAT WOULD", VW / 2, 800, 96, "#FFFFFF", align="center")
        outline_text(ctx, "YOU DO?", VW / 2, 910, 110, "#FF3B30", align="center")
        outline_text(ctx, "Full video on my channel", VW / 2, 1030, 52, "#FFFFFF", role="sans", align="center", stroke=6)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(e); ctx.restore()
    ctx.restore()
    return surf

def render_range(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "60", path], stdin=subprocess.PIPE)
    for oi in range(a, b): p.stdin.write(bytes(frame_v(oi).get_data()))
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "render"
    os.makedirs("short", exist_ok=True)
    if cmd == "stills":
        for t in sys.argv[2].split(","):
            frame_v(int(float(t) * FPS)).write_to_png(f"short/still_{float(t):05.1f}.png")
        print("stills ok, duration", round(DUR, 2))
    else:
        from multiprocessing import get_context
        N = int(round(DUR * FPS)); J = int(os.environ.get("JOBS", 4)); step = math.ceil(N / J)
        parts = [(i, min(N, i + step), f"short/part{i // step}.mp4") for i in range(0, N, step)]
        with get_context("fork").Pool(J) as pool: done = pool.map(render_range, parts)
        open("short/list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in done))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "short/list.txt", "-c", "copy", "short/silent.mp4"], check=True)
        fl = []; inputs = []
        for i, (a, b) in enumerate(SEGS):
            inputs += ["-ss", f"{a}", "-t", f"{b - a}", "-i", SRC]
            fl.append(f"[{i}:a]afade=t=in:d=0.03,afade=t=out:st={b - a - 0.08:.3f}:d=0.08[a{i}]")
        cat = "".join(f"[a{i}]" for i in range(len(SEGS)))
        fl.append(f"{cat}concat=n={len(SEGS)}:v=0:a=1,apad=pad_dur={END_CARD},loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-i", "short/silent.mp4", "-filter_complex", ";".join(fl),
                        "-map", f"{len(SEGS)}:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-t", f"{DUR:.3f}", "-movflags", "+faststart", "sperm_whale_short_9x16.mp4"], check=True)
        print("FINAL sperm_whale_short_9x16.mp4", round(DUR, 2), "s")
