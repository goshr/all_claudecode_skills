"""Finish the 3D Short: upscale Blender frames to 1080x1920, burn Shorts captions, mix voice + SFX, encode.
Run after the Blender render: python3 compose.py"""
import os, sys, subprocess, json, glob
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJ, "../../.claude/skills/2d-animation/scripts"))
import techcm.core as C
from techcm.core import *
from techcm.audio import Mix
sys.argv = [sys.argv[0]]
import importlib.util
spec = importlib.util.spec_from_file_location("film2d", os.path.join(PROJ, "film.py")); f2 = importlib.util.module_from_spec(spec)
os.environ.pop("RES", None); spec.loader.exec_module(f2)    # reuse the caption chunks and drawing from the 2D film
W, H, FPS = 1080, 1920, 30
END = f2.END
frames = sorted(glob.glob(os.path.join(HERE, "frames", "f_*.png")))
n = int(round(END * FPS))
assert len(frames) >= n, f"only {len(frames)} of {n} frames rendered"

# ---- sound: voice on top, effects on the 3D beats
m = Mix(END)
cues = [(t, "data", dict(dur=.25, gain=.2)) for t in (0.32, 0.74, 1.22, 1.46, 6.86, 7.34, 9.14)]
cues += [(t, "stamp", dict(weight=.9)) for t in (10.92, 20.84, 29.1, 32.64, 36.06)]
cues += [(4.2, "whoosh", dict(gain=.6)), (39.3, "whoosh", dict(gain=.6)), (22.7, "whoosh", dict(gain=.5))]
cues += [(13.04, "impact", dict(weight=.9)), (24.3, "impact", dict(weight=.5)), (2.96, "swish", {})]
cues += [(t, "pop", {}) for t in (13.7, 14.46, 15.2, 25.44, 33.86, 34.62, 41.58)] + [(15.96, "paper", {})]
cues += [(8.58 + i * .07, "tick", dict(freq=1800 + i * 60, gain=.18)) for i in range(14)]
cues += [(31.96 + i * .1, "tick", dict(freq=2200 + i * 120, gain=.3)) for i in range(10)]
cues += [(37.16 + i * .22, "paper", dict(gain=.3)) for i in range(4)] + [(38.58, "ink", dict(dur=.8))]
cues += [(45.96, "blip", {}), (46.86, "blip", {}), (50.7, "ding", {})]
for t, name, kw in sorted(cues, key=lambda c: c[0]): m.play(name, t, **kw)
m.voice(os.path.join(PROJ, "voice.mp3")); wav = os.path.join(HERE, "audio.wav"); m.export(wav); print(m.report())

# ---- picture: upscale, captions, encode
silent = os.path.join(HERE, "silent.mp4")
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
for fi in range(n):
    im = Image.open(frames[fi]).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(im); bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)]).copy()
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    f2.captions(ctx, fi / FPS, fi); surf.flush()
    p.stdin.write(bgra.tobytes())
p.stdin.close(); p.wait()
out = os.path.join(PROJ, "irs_short_3d.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print("FINAL", out, os.path.getsize(out) // 1_000_000, "MB")
