"""Vertical 1080x1920 Short (~57 s) cut from the Mariana Trench film: the plastic-bag reveal.
Frames are re-drawn from the film engine at 4K without the horizontal labels/captions, cropped to 9:16 with a camera
that follows the subject, then Shorts-style captions and a hook are drawn on top. Audio is cut from the final 4K mix.
Run: python3 short.py stills 1,10,30 | render"""
import os, sys, math, subprocess
os.environ["RES"] = "8k"; os.environ["NOLABEL"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import film_main
from kit2 import *
from realism.wordalign import norm_tokens
film.overlays = []                                   # no horizontal captions in the Short

FPS, OW, OH = 30, 2160, 3840          # output pixels (4K vertical)
VW, VH = 1080, 1920                    # overlay layout units
SEGS = [(1252.55, 1271.20), (1277.45, 1300.35), (1313.30, 1320.25), (1320.40, 1326.12)]
END_CARD = 2.5
OUT = []                                             # (out_start, src_start, src_end)
o = 0.0
for a, b in SEGS: OUT.append((o, a, b)); o += b - a
BODY = o; DUR = BODY + END_CARD

VIS_START = [ts(187) + .45, ts(189) + .1, ts(197) + .15, ts(198) + .1]   # picture never shows the tail of a neighbouring shot
def src_time(u):
    for i, (o0, a, b) in enumerate(OUT):
        if u < o0 + (b - a): return max(a + (u - o0), VIS_START[i])
    return SEGS[-1][1] - 1 / FPS                      # end card: hold the last frame

# ---- camera: crop centre (1080p units) that follows the subject
def sweep_x(T):
    if T < ts(190): return kf(T, [(ts(189), 200), (te(189), 900, "io")])
    return kf(T, [(ts(190), 900), (te(190), 1180, "out")])
def crop_view(T):
    """(cx, cy, zoom) in 1080p units, chosen per shot so every subject stays fully inside the 9:16 frame."""
    if ts(189) <= T < ts(191): return sweep_x(T), 540, 1.0           # follow the floodlight
    if ts(191) <= T < ts(193): return 960, 540, 0.55                 # black shots: pull back so the silhouettes fit
    if ts(194) <= T < ts(195): return 940, 540, 0.85                 # bag + wrappers close-up
    if ts(195) <= T < ts(196) or T >= ts(198): return 1288, 630, 1.2 # bag + wrappers, both whole
    if ts(197) <= T < ts(198): return 870, 540, 1.0                  # Everest with every climber
    return 960, 540, 1.0

def cap_y(T):
    """Captions sit above the bag in the shots where the bag fills the lower frame."""
    return 860 if (ts(194) <= T < ts(196) or T >= ts(198)) else 1390

def native_black(ctx, T):
    """'Not a monster' / 'not a ship' redrawn for the vertical frame (layout units), so nothing leaves the frame."""
    ctx.set_source_rgb(.01, .02, .03); ctx.paint()
    if T < ts(192):
        ctx.save(); ctx.translate(540, 900); wt.creature(ctx, "shark", 0, 0, .85, T, mode="sil", a=.5); ctx.restore()
        xmark(ctx, 540, 900, 230, seg(T, ts(191) + .4, ts(191) + .9))
    else:
        ctx.save(); ctx.translate(540, 900); ctx.rotate(.25)
        rrect(ctx, -330, -60, 660, 120, 40); fill(ctx, "#3A2E24", .7); ctx.rectangle(-60, -140, 40, 80); fill(ctx, "#3A2E24", .7); ctx.restore()
        xmark(ctx, 540, 900, 230, seg(T, ts(192) + .3, ts(192) + .8))

# ---- display words with times (same spelling as the script)
DISP = []
k = 0
for s in WT.sent:
    for dw in s["text"].split():
        n = len(norm_tokens(dw))
        if n == 0: continue
        DISP.append((dw, WT.words[k]["s"], WT.words[k + n - 1]["e"])); k += n
CHUNKS = []                                          # short chunks for vertical captions: <= 3 words, <= 18 chars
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
            x = 500 - total / 2
            cur_i = max([i for i, (_, s0, _) in enumerate(ch) if s0 <= T] or [0])
            for i_, ((w_, s0, e0), W_) in enumerate(zip(ch, words)):
                col = "#FFD45A" if i_ == cur_i else "#FFFFFF"
                pop = 1 + .08 * pulse(T, s0, .03, .18)
                ctx.save(); ctx.translate(x, cap_y(T)); ctx.scale(pop, pop)
                ww = outline_text(ctx, W_, 0, 0, size, col); ctx.restore()
                x += text_w(ctx, W_ + " ", "display", size, True)
            break

def frame_v(oi):
    u = oi / FPS; T = src_time(u)
    surf, ctx = layer(OW, OH, alpha=False)
    if ts(191) <= T < ts(193):                       # drawn natively for 9:16
        ctx.save(); ctx.scale(OW / VW, OH / VH); native_black(ctx, T); ctx.restore()
        return overlays(ctx, u, T, surf)
    Tv = ts(195) + .5 if ts(194) <= T < ts(195) else T   # wrappers beat: use the framing that fits bag + wrappers
    big = film.frame(int(round(Tv * FPS)))           # 7680x4320 master frame, no labels
    s = OH / (1080 * SCALE)                          # master pixels -> output pixels
    cx, cy, z0 = crop_view(Tv)
    half_w, half_h = 303.75 / z0, 540 / z0
    cx = clamp(cx, half_w, 1920 - half_w) if half_w < 960 else 960
    cy = clamp(cy, half_h, 1080 - half_h) if half_h < 540 else 540
    zoom = z0 + .07 * smooth(seg(T, w("It was a plastic bag", 1290) + .3, w("It was a plastic bag", 1290) + .6)) * (T < ts(194))
    ctx.save(); ctx.translate(OW / 2, OH / 2); ctx.scale(s * zoom, s * zoom); ctx.translate(-SCALE * cx, -SCALE * cy)
    ctx.set_source_surface(big, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    return overlays(ctx, u, T, surf)

def overlays(ctx, u, T, surf):
    ctx.save(); ctx.identity_matrix(); ctx.scale(OW / VW, OH / VH)
    # readability bands (top and bottom), Shorts UI-safe
    ctx.set_source(lin(0, 0, 0, 560, [(0, "#000000", .75), (1, "#000000", 0)])); ctx.rectangle(0, 0, VW, 560); ctx.fill()
    ctx.set_source(lin(0, 1200, 0, VH, [(0, "#000000", 0), (1, "#000000", .7)])); ctx.rectangle(0, 1200, VW, VH - 1200); ctx.fill()
    # hook (first 3.2 s)
    if u < 2.2:
        a = 1 - smooth(seg(u, 1.8, 2.2))
        ctx.save(); ctx.push_group()
        outline_text(ctx, "7 MILES DOWN,", VW / 2, 1080, 104, "#FFFFFF", align="center", stroke=12)
        outline_text(ctx, "THEY FOUND THIS", VW / 2, 1200, 104, "#FF3B30", align="center", stroke=12)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    # depth fact while Vescovo's number is spoken
    t0 = w("ten thousand nine hundred and twenty-seven", 1250)
    if t0 - .1 <= T <= t0 + 3.5:
        k_ = smooth(seg(T, t0 - .1, t0 + .3)) * (1 - smooth(seg(T, t0 + 3.1, t0 + 3.5)))
        ctx.save(); ctx.push_group(); outline_text(ctx, "10,927 m DOWN", VW / 2, 560, 96, "#FFD45A", align="center", stroke=12)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k_); ctx.restore()
    # red flash on the reveal
    tb = w("It was a plastic bag", 1290)
    fl = pulse(T, tb + .35, .02, .35)
    if fl > 0: ctx.set_source_rgba(1, .15, .1, .25 * fl); ctx.paint()
    if u < BODY: captions_v(ctx, T)
    # end card
    if u >= BODY - .3:
        e = smooth(seg(u, BODY - .3, BODY + .3))
        ctx.set_source_rgba(0, 0, 0, .72 * e); ctx.paint()
        ctx.save(); ctx.push_group()
        outline_text(ctx, "THE FULL STORY", VW / 2, 820, 92, "#FFFFFF", align="center")
        outline_text(ctx, "MARIANA TRENCH", VW / 2, 930, 92, "#FF3B30", align="center")
        outline_text(ctx, "Full video on my channel", VW / 2, 1040, 50, "#FFFFFF", role="sans", align="center", stroke=6)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(e); ctx.restore()
    ctx.restore()
    return surf

def render_range(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-level", "5.2", "-b:v", "24M", "-maxrate", "40M", "-bufsize", "60M", "-pix_fmt", "yuv420p", "-g", "60", path], stdin=subprocess.PIPE)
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
        N = int(round(DUR * FPS)); J = 4; step = math.ceil(N / J)
        parts = [(i, min(N, i + step), f"short/part{i // step}.mp4") for i in range(0, N, step)]
        with get_context("fork").Pool(J) as pool: done = pool.map(render_range, parts)
        open("short/list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in done))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "short/list.txt", "-c", "copy", "short/silent.mp4"], check=True)
        # audio: the same segments from the final 4K mix, short fades at every cut, silence under the end card
        fl = []; inputs = []
        for i, (a, b) in enumerate(SEGS):
            inputs += ["-ss", f"{a}", "-t", f"{b - a}", "-i", "mariana_trench_4k.mp4"]
            fl.append(f"[{i}:a]afade=t=in:d=0.03,afade=t=out:st={b - a - 0.08:.3f}:d=0.08[a{i}]")
        cat = "".join(f"[a{i}]" for i in range(len(SEGS)))
        fl.append(f"{cat}concat=n={len(SEGS)}:v=0:a=1,apad=pad_dur={END_CARD},loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-i", "short/silent.mp4", "-filter_complex", ";".join(fl),
                        "-map", f"{len(SEGS)}:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-t", f"{DUR:.3f}", "-movflags", "+faststart", "mariana_short_4k_9x16.mp4"], check=True)
        print("FINAL mariana_short_4k_9x16.mp4", round(DUR, 2), "s")
