"""Frame engine: world backgrounds + smooth camera + actors + props + captions -> 1080x1920 frames."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
from kit import *

W, H, FPS = 1080, 1920, 30
ART = os.path.join(os.path.dirname(__file__), 'art')
os.makedirs(ART, exist_ok=True)


def ease(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def ease_in(x):
    x = max(0, min(1, x)); return x ** 3


def pop(x):  # overshoot pop-in 0->1
    x = max(0, min(1, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1


def lerp(a, b, t):
    return a + (b - a) * t


def spline(keys, t):
    """keys: [(t, v...)] -> smooth monotone-ish cubic (Catmull-Rom on time with zero end velocity)."""
    if t <= keys[0][0]: return keys[0][1:]
    if t >= keys[-1][0]: return keys[-1][1:]
    i = max(j for j in range(len(keys) - 1) if keys[j][0] <= t)
    k0, k1 = keys[i], keys[i + 1]
    u = (t - k0[0]) / (k1[0] - k0[0])
    out = []
    for d in range(1, len(k0)):
        p0, p1 = k0[d], k1[d]
        dt = k1[0] - k0[0]
        m0 = 0 if i == 0 else (k1[d] - keys[i - 1][d]) / (k1[0] - keys[i - 1][0]) * dt
        m1 = 0 if i + 1 == len(keys) - 1 else (keys[i + 2][d] - k0[d]) / (keys[i + 2][0] - k0[0]) * dt
        u2, u3 = u * u, u * u * u
        out.append((2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m1)
    return tuple(out)


class Cam:
    def __init__(self, keys):
        self.keys = keys  # (t, cx, cy, zoom)

    def at(self, t):
        return spline(self.keys, t)


def world_to_screen(cam, x, y, par=1.0):
    cx, cy, z = cam
    return (x - cx) * z * par + W / 2, (y - cy) * z * par + H / 2


def cached_world(name, builder):
    """Build world art once; cache PNG. builder() -> (Image, res)."""
    path = os.path.join(ART, name + '.png')
    meta = path + '.res'
    if os.path.exists(path) and os.path.exists(meta):
        return Image.open(path).convert('RGBA'), float(open(meta).read())
    img, res = builder()
    img.save(path); open(meta, 'w').write(str(res))
    return img, res


def blit_world(frame, img, res, cam, par=1.0, origin=(0, 0)):
    """Draw a world-space layer (RGB/RGBA) through the camera."""
    cx, cy, z = cam
    zz = z * par
    x0 = (cx - W / 2 / zz) - origin[0]
    y0 = (cy - H / 2 / zz) - origin[1]
    x1 = x0 + W / zz
    y1 = y0 + H / zz
    layer = img.transform((W, H), Image.EXTENT, (x0 * res, y0 * res, x1 * res, y1 * res), resample=Image.BICUBIC)
    if layer.mode == 'RGBA' and frame.mode == 'RGBA':
        frame.alpha_composite(layer)
    else:
        frame.paste(layer, (0, 0), layer if layer.mode == 'RGBA' else None)


def place(frame, img, sx, sy, anchor=(0.5, 1.0), alpha=1.0, angle=0):
    if angle:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = img.getchannel('A').point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    frame.alpha_composite(img, (int(sx - img.width * anchor[0]), int(sy - img.height * anchor[1]))) if \
        -img.width < sx < W + img.width and -img.height < sy < H + img.height * 2 else None


def put_actor(frame, actor, pose, wx, wy, cam, unit=0.55, alpha=1.0):
    """Feet at world (wx,wy). unit = world px per character unit at zoom 1."""
    cx, cy, z = cam
    sx, sy = world_to_screen(cam, wx, wy)
    img, foot, hands = actor.render(pose, unit * z)
    if alpha < 1:
        a = img.getchannel('A').point(lambda v: int(v * alpha)); img.putalpha(a)
    ox, oy = int(sx - foot[0]), int(sy - foot[1])
    frame.alpha_composite(img, (ox, oy)) if -img.width < ox < W and -img.height < oy < H else None
    return {k: tuple((p[0] + ox, p[1] + oy) for p in v) for k, v in hands.items()}


_sprite_cache = {}


def sprite(key, builder):
    """Cached RGBA prop sprite built at high res; builder() -> Image at 1 world px = 2 sprite px."""
    if key not in _sprite_cache:
        p = os.path.join(ART, 'sp_' + key + '.png')
        if os.path.exists(p): _sprite_cache[key] = Image.open(p).convert('RGBA')
        else:
            im = builder if isinstance(builder, Image.Image) else builder(); tmp = p + f'.{os.getpid()}.png'; im.save(tmp); os.replace(tmp, p); _sprite_cache[key] = im
    return _sprite_cache[key]


def put_sprite(frame, key, builder, wx, wy, cam, scale=1.0, anchor=(0.5, 0.5), alpha=1.0, angle=0, par=1.0):
    """Sprite drawn at 2 px per world px; placed at world (wx,wy)."""
    im = sprite(key, builder)
    cx, cy, z = cam
    s = z * par * scale / 2
    if s <= 0 or alpha <= 0.01: return
    sx, sy = world_to_screen(cam, wx, wy, par)
    w2, h2 = max(1, int(im.width * s)), max(1, int(im.height * s))
    if sx + w2 < -50 or sx - w2 > W + 50 or sy + h2 < -50 or sy - h2 > H + 50: return
    img = im.resize((w2, h2), Image.LANCZOS)
    place(frame, img, sx, sy, anchor, alpha, angle)


# ---------------------------------------------------------------------------
# Captions (B6 Sample-1 portrait profile: Archivo Black, white, dark outline)
# ---------------------------------------------------------------------------
_cap_cache = {}
CAP_SIZE = 58  # medium, readable on phones without covering the action
CAP_BASELINE = 1585  # band ~1500-1610: below faces, above Shorts UI
CAP_STROKE = 5
CAP_HOT = ('BILLION', 'BILLIONS', 'BITCOIN', 'POLICE', 'IRS', 'TWICE', 'GLITCH', 'CLOSET', 'TIN', 'ROBS', 'NAME', 'COPS',
           'FILE', 'REPORT', 'QUIET', 'EVERYTHING', 'POPCORN', 'STOLEN', 'HIDE', 'EXPLODES', 'SENTENCE', 'DAY', 'YEAR', 'CLUE', 'PROVE')


def _hot(w):
    k = ''.join(ch for ch in w.upper() if ch.isalnum())
    return k in CAP_HOT or any(ch.isdigit() for ch in w) or '$' in w


def caption_img(text):
    if text in _cap_cache: return _cap_cache[text]
    ss = 3
    f = font('ArchivoBlack.ttf', CAP_SIZE * ss)
    words = text.upper().split()
    sp = f.getlength(' ')
    ws = [f.getlength(w) for w in words]
    tw = sum(ws) + sp * (len(words) - 1)
    padx, pady = 34 * ss, 20 * ss
    Hh = CAP_SIZE * 3 * ss
    tmp = Image.new('RGBA', (W * ss, Hh), (0, 0, 0, 0))
    base = CAP_SIZE * ss * 2
    asc = CAP_SIZE * ss * 0.74
    x0, x1 = W * ss / 2 - tw / 2 - padx, W * ss / 2 + tw / 2 + padx
    y0, y1 = base - asc - pady, base + pady * 0.75
    sh = Image.new('RGBA', tmp.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 4 * ss, y0 + 8 * ss, x1 + 4 * ss, y1 + 8 * ss), radius=26 * ss, fill=(0, 0, 0, 120))
    tmp.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * ss)))
    d = ImageDraw.Draw(tmp)
    d.rounded_rectangle((x0, y0, x1, y1), radius=26 * ss, fill=(14, 14, 22, 200), outline=(255, 255, 255, 60), width=2 * ss)
    x = W * ss / 2 - tw / 2
    for w, wl in zip(words, ws):
        col = (255, 214, 64, 255) if _hot(w) else (255, 255, 255, 255)
        d.text((x, base), w, font=f, fill=col, anchor='ls', stroke_width=CAP_STROKE * ss, stroke_fill=(12, 10, 16, 255))
        x += wl + sp
    im = tmp.resize((W, CAP_SIZE * 3), Image.LANCZOS)
    _cap_cache[text] = im
    return im


def draw_caption(frame, text, s=1.0):
    im = caption_img(text)
    if abs(s - 1) > 0.01:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    frame.alpha_composite(im, (int(W / 2 - im.width / 2), int(CAP_BASELINE - CAP_SIZE * 2 * s)))


def cap_width(text):
    f = font('ArchivoBlack.ttf', CAP_SIZE)
    return f.getlength(text.upper()) + 2 * CAP_STROKE + 68
