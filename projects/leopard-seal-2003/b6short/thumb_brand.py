"""DeepGulp brand cover (black, white etched creature, tiny swimmer, white + red words, red curved arrow)."""
import sys
sys.path.insert(0, '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos/scripts')
from short import *
W_, H_ = 1080, 1920

def etched(draw):
    """Render a coloured drawing, then turn it into white engraving on black (keeps the mouth red)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_); c = cairo.Context(s); draw(c); s.flush()
    a = np.ndarray((H_, W_, 4), np.uint8, s.get_data()).astype(np.float32) / 255.
    al = a[..., 3:4] + 1e-6; rgb = a[..., :3] / al                     # un-premultiply (b, g, r)
    lum = (.11 * rgb[..., 0] + .59 * rgb[..., 1] + .30 * rgb[..., 2])
    v = np.clip((lum - .18) / .55, 0, 1) ** .8                          # high-contrast engraving
    yy = np.arange(H_)[:, None] + np.arange(W_)[None, :] * .6           # fine diagonal hatching in the shadows
    hatch = ((yy % 9) < 3) & (v < .75)
    v = np.where(hatch, v * .35, v)
    red = (rgb[..., 2] > rgb[..., 1] * 1.35) & (rgb[..., 2] > .45)       # keep the mouth/gums red
    out = np.zeros((H_, W_, 4), np.float32)
    out[..., 0] = np.where(red, .16, v); out[..., 1] = np.where(red, .14, v); out[..., 2] = np.where(red, .86, v)
    out[..., :3] *= a[..., 3:4]; out[..., 3] = a[..., 3]
    o = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(o.tobytes()), cairo.FORMAT_ARGB32, W_, H_)

def word(c, s, x, y, size, fill):
    text(c, s, x, y, size, fill=fill, stroke=(0, 0, 0), sw=size * .12)

s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_); c = cairo.Context(s)
c.set_source_rgb(0, 0, 0); c.paint()
g = cairo.RadialGradient(560, 760, 40, 560, 760, 900); g.add_color_stop_rgba(0, .06, .10, .13, 1); g.add_color_stop_rgba(1, 0, 0, 0, 1)
c.set_source(g); c.paint()
# the seal, huge, rising with its jaws open
c.set_source_surface(etched(lambda k: leopard_seal(k, 600, 1180, 1.55, rot=-1.25, jaw=1.0, phase=1.0, wave=.5)), 0, 0); c.paint()
# tiny swimmer at the surface, torch-white rim, so the scale hits
SY = 250
ink(c, [(0, SY), (1080, SY + 6)], 4, seed=2, col=(.8, .85, .9), taper=0, a=.6)
silhouette(c, (0, 0, 0, 1), rim=(1, 1, 1, .95), fn=lambda: swimmer(c, 'kirsty', 330, SY + 14, .42, .4, kick=.6))
# red curved arrow from the jaws to the swimmer
c.move_to(760, 520); c.curve_to(760, 420, 690, 350, 580, 330)
c.set_source_rgb(.88, .10, .10); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
path(c, [(530, 322), (600, 290), (596, 372)]); c.set_source_rgb(.88, .10, .10); c.fill()
# 2 words (repo yt-package rule: max 3 on a cover), white + red, kept clear of the seal's head and the Shorts UI at the bottom
word(c, "NO", 540, 1560, 170, (1, 1, 1))
word(c, "ESCAPE..", 540, 1740, 170, (.9, .1, .1))
s.write_to_png('qc/thumb_brand_9x16.png'); print('ok')
