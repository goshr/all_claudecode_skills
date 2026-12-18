
from PIL import ImageChops


# ================================================================= Diamond Hoax helpers
GOLD, RED, GREEN, WHITE, BLUE = (244, 196, 64), (236, 80, 70), (120, 220, 120), (250, 244, 230), (110, 180, 240)
NAVY = (40, 60, 110)
SHAKES, FLASH = [], []
FIST = lambda sides: dict(fn=lambda *a: None, sides=sides)
FC = {}   # face centre per actor name this frame (screen px): filled by actor()


def impact(t0, k=18):
    SHAKES.append((t0, k)); FLASH.append(t0)


def actor(f, name, pose, wx, wy, cam, U, alpha=1.0):
    h = put_actor(f, A(name), pose, wx, wy, cam, U, alpha)
    x0, y0, x1, y1, _ = FACES[-1]
    FC[name] = ((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2)
    return h


def ring(f, sx, sy, r, alpha=1.0, lw=20):
    """Red search circle (the 'watch one man' game)."""
    if alpha <= 0.02: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * alpha)
    d.ellipse((sx - r - 4, sy - r - 4, sx + r + 4, sy + r + 4), outline=(20, 10, 10, a), width=lw + 8)
    d.ellipse((sx - r, sy - r, sx + r, sy + r), outline=(236, 50, 44, a), width=lw)
    f.alpha_composite(lay)


def spotlight(f, sx, sy, r, k):
    """Darken everything except a circle (k = 0..1 strength)."""
    if k <= 0: return
    m = Image.new('L', (W, H), int(190 * k)); ImageDraw.Draw(m).ellipse((sx - r, sy - r, sx + r, sy + r), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(30))
    lay = Image.new('RGBA', (W, H), (8, 6, 12, 255)); lay.putalpha(m)
    f.alpha_composite(lay)


def tint(f, col, a):
    if a > 0: f.alpha_composite(Image.new('RGBA', (W, H), col + (int(a),)))


def path_at(keys, t):
    """keys [(t, x, y)] piecewise ease between stops."""
    if t <= keys[0][0]: return keys[0][1:]
    for (ta, xa, ya), (tb, xb, yb) in zip(keys, keys[1:]):
        if t <= tb:
            k = ease((t - ta) / (tb - ta)); return xa + (xb - xa) * k, ya + (yb - ya) * k
    return keys[-1][1:]

