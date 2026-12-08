"""Composite captions + screen text onto rendered frames and encode the silent video.
Reuses the caption style of film/ (baseline 1560, never over faces)."""
import os, sys, subprocess
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'film'))
import engine  # noqa: E402
SC = int(os.environ.get('SC', '1'))
engine.W, engine.H = 1080 * SC, 1920 * SC
engine.CAP_SIZE *= SC; engine.CAP_BASELINE *= SC; engine.CAP_STROKE *= SC
from engine import W, H, FPS, draw_caption, pop, ease_out  # noqa: E402
from shots import ui_text as _ui, u, caption_at  # noqa: E402
FR = os.environ.get('FRAMES', 'frames')


def ui_text(f, text, x, y, size, *a, **k):
    _ui(f, text, x, y * SC, size * SC, *a, **k)

N = 1740
GOLD, CREAM = (244, 196, 64), (250, 244, 230)


def overlays(f, t):
    if 3.40 <= t < 5.0:
        k = ease_out(u(t, 3.48, 0.85)); val = int(7_000_000 * k / 1000) * 1000
        ui_text(f, '${:,}'.format(val), W / 2, 300, 120, s=pop(u(t, 3.40, 0.25)), alpha=1 - u(t, 4.7, 0.3))
    if 7.0 <= t < 10.2: ui_text(f, 'GRACE GRONER', W / 2, 300, 96, CREAM, s=pop(u(t, 7.0, 0.3)), alpha=1 - u(t, 9.9, 0.3))
    if 7.3 <= t < 10.2: ui_text(f, '1909 - 2010', W / 2, 410, 52, GOLD, alpha=u(t, 7.3, 0.3) * (1 - u(t, 9.9, 0.3)))
    if 22.1 <= t < 23.9: ui_text(f, 'AGE 12', W / 2, 300, 104, CREAM, s=pop(u(t, 22.1, 0.3)))
    if 27.22 <= t < 29.2: ui_text(f, '$180', W / 2, 300, 170, s=pop(u(t, 27.22, 0.3)))
    if 35.0 <= t < 35.9: ui_text(f, 'NEVER SOLD', W / 2, 300, 100, CREAM, s=pop(u(t, 35.0, 0.3)))
    if 39.95 <= t < 41.3: ui_text(f, '75 YEARS', W / 2, 300, 150, s=pop(u(t, 39.95, 0.3)))
    if 42.2 <= t < 44.1: ui_text(f, '+ DIVIDENDS', W / 2, 300, 84, CREAM, s=pop(u(t, 42.2, 0.3)))
    if t >= 56.55: ui_text(f, '$7,000,000', W / 2, 300, 130, s=pop(u(t, 56.55, 0.3)))


def job(i):
    t = i / FPS
    f = Image.open(os.path.join(HERE, FR, f'f{i:04d}.jpg')).convert('RGBA')
    overlays(f, t)
    txt = caption_at(t)
    if txt: draw_caption(f, txt)
    return f.convert('RGB').tobytes()


if __name__ == '__main__':
    out = os.path.join(HERE, 'out', f'video_silent_{SC}x.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '17' if SC == 1 else '12', '-preset', 'slow' if SC == 1 else 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    only = sys.argv[1:]
    if only:  # preview: write a few composited stills
        for a in only:
            i = int(a); Image.frombytes('RGB', (W, H), job(i)).save(os.path.join(HERE, 'stills', f'post_{i:04d}.jpg'))
        ff.stdin.close(); ff.wait(); sys.exit()
    with Pool(4) as p:
        for k, b in enumerate(p.imap(job, range(N), chunksize=4)):
            ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('done', out)
