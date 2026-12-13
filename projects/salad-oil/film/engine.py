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


def _mono(a, b, c, d):
    """Fritsch-Carlson tangent at b: zero at a turning point and capped, so the camera never overshoots a key."""
    s0 = (b[d] - a[d]) / (b[0] - a[0]); s1 = (c[d] - b[d]) / (c[0] - b[0])
    if s0 * s1 <= 0: return 0.0
    m = (s0 + s1) / 2
    return math.copysign(min(abs(m), 3 * abs(s0), 3 * abs(s1)), m)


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
        m0 = 0 if i == 0 else _mono(keys[i - 1], k0, k1, d) * dt
        m1 = 0 if i + 1 == len(keys) - 1 else _mono(k0, k1, keys[i + 2], d) * dt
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
    frame.alpha_composite(img, (round(sx - img.width * anchor[0]), round(sy - img.height * anchor[1]))) if \
        -img.width < sx < W + img.width and -img.height < sy < H + img.height * 2 else None


FACES, UIBOX = [], []  # per-frame QA records (screen boxes), cleared by render_frame
_shadow = {}


def put_shadow(frame, sx, sy, rx, ry, a=0.4):
    """Soft contact shadow on the floor under a character."""
    key = (int(rx), int(ry))
    if key not in _shadow:
        w, h = int(rx * 2.6) + 4, int(ry * 2.6) + 4
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).ellipse((w / 2 - rx, h / 2 - ry, w / 2 + rx, h / 2 + ry), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(max(2, ry * 0.45)))
        im = Image.new('RGBA', (w, h), (20, 14, 18, 0)); im.putalpha(m)
        _shadow[key] = im
    im = _shadow[key]
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    frame.alpha_composite(im, (round(sx - im.width / 2), round(sy - im.height / 2))) if 0 < sx < W and 0 < sy < H + 50 else None


def put_actor(frame, actor, pose, wx, wy, cam, unit=0.55, alpha=1.0):
    """Feet at world (wx,wy). unit = world px per character unit at zoom 1."""
    cx, cy, z = cam
    sx, sy = world_to_screen(cam, wx, wy)
    img, foot, hands = actor.render(pose, unit * z)
    if alpha < 1:
        a = img.getchannel('A').point(lambda v: int(v * alpha)); img.putalpha(a)
    if pose.get('shadow', True) and pose.get('legs') != 'sit':
        sw = 150 * unit * z
        put_shadow(frame, sx, sy, sw, sw * 0.16, 0.42 * alpha)
    ox, oy = round(sx - foot[0]), round(sy - foot[1])
    fx, fy, frx, fry = actor.last_face
    FACES.append((ox + fx - frx, oy + fy - fry, ox + fx + frx, oy + fy + fry, actor.spec.get('name', '?')))
    frame.alpha_composite(img, (ox, oy)) if -img.width < ox < W and -img.height < oy < H else None
    return {k: tuple((p[0] + ox, p[1] + oy) for p in v) for k, v in hands.items()}


_sprite_cache = {}


def sprite(key, builder):
    """Cached RGBA prop sprite built at high res; builder() -> Image at 1 world px = 2 sprite px."""
    if key not in _sprite_cache:
        p = os.path.join(ART, 'sp_' + key + '.png')
        if os.path.exists(p): _sprite_cache[key] = Image.open(p).convert('RGBA')
        else:
            im = builder if isinstance(builder, Image.Image) else builder()
            tmp = p + f'.{os.getpid()}.tmp.png'; im.save(tmp); os.replace(tmp, p)  # atomic: parallel workers share the cache
            _sprite_cache[key] = im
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
CAP_SIZE = 70  # 47px @720 -> 70.5 @1080
CAP_BASELINE = int(os.environ.get("CAP_Y", 1560))  # Instagram cut: CAP_Y=1430 keeps captions above the Reels UI (y>1500); lowered (owner request) so captions never sit on faces; still above Shorts UI
CAP_STROKE = 7


def caption_img(text):
    if text in _cap_cache: return _cap_cache[text]
    ss = 3
    f = font('ArchivoBlack.ttf', CAP_SIZE * ss)
    tmp = Image.new('RGBA', (W * ss, CAP_SIZE * ss * 3), (0, 0, 0, 0))
    sh = Image.new('RGBA', tmp.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((W * ss / 2 + 5 * ss, CAP_SIZE * ss * 2 + 7 * ss), text, font=f, fill=(10, 8, 12, 170), anchor='ms',
                            stroke_width=CAP_STROKE * ss, stroke_fill=(10, 8, 12, 170))
    tmp.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * ss)))
    d = ImageDraw.Draw(tmp)
    d.text((W * ss / 2, CAP_SIZE * ss * 2), text, font=f, fill=(255, 255, 255, 255), anchor='ms',
           stroke_width=CAP_STROKE * ss, stroke_fill=(23, 19, 25, 255))
    im = tmp.resize((W, CAP_SIZE * 3), Image.LANCZOS)
    _cap_cache[text] = im
    return im


def draw_caption(frame, text):
    im = caption_img(text)
    frame.alpha_composite(im, (0, CAP_BASELINE - CAP_SIZE * 2))


def cap_width(text):
    f = font('ArchivoBlack.ttf', CAP_SIZE)
    return f.getlength(text) + 2 * CAP_STROKE


# ---------------------------------------------------------------------------
# Film look: warm 1920s grade + vignette + moving grain (applied to every final frame)
# ---------------------------------------------------------------------------
import numpy as _np
_yy, _xx = _np.mgrid[0:H, 0:W].astype(_np.float32)
_VIG = (1 - 0.36 * _np.clip(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H * 0.47) / (H * 0.62)) ** 2, 0, 1.4) ** 1.6)[..., None]
_GRADE = _np.array([1.035, 1.0, 0.94], _np.float32)
_GRAIN = [_np.random.default_rng(i).normal(0, 4.2, (H // 2, W // 2, 1)).astype(_np.float32).repeat(2, 0).repeat(2, 1) for i in range(6)]


def film_look(img, t):
    a = _np.asarray(img.convert('RGB'), _np.float32)
    a = a * _GRADE
    a = 128 + (a - 128) * 1.04  # a touch of contrast
    a = a * _VIG + _GRAIN[int(t * 12) % 6]  # grain changes 12x a second, like film
    return Image.fromarray(_np.clip(a, 0, 255).astype(_np.uint8), 'RGB')
