import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
src, font, out = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert("RGB")
im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.1)
def text(d, xy, s, size, fill, anchor="mm", stroke=14):
    f = ImageFont.truetype(font, size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill="#000")
def badge(d, cx, cy, s, size):
    f = ImageFont.truetype(font, size); x0, y0, x1, y1 = d.textbbox((cx, cy), s, font=f, anchor="mm")
    d.rounded_rectangle((x0-40, y0-28, x1+40, y1+28), 30, fill="#e2231a", outline="#000", width=10)
    d.text((cx, cy), s, font=f, fill="#fff", anchor="mm")
# 9:16 Shorts cover: dark band on top hides the burned caption and holds the words
W, H = im.size
tall = im.copy(); d = ImageDraw.Draw(tall, "RGBA")
d.rectangle((0, 0, W, 470), fill=(10, 10, 10, 235))
text(d, (W/2, 160), "IRS", 230, "#ffd400")
text(d, (W/2, 365), "SEES IT", 190, "#ffffff")
badge(d, W*0.73, 1180, "$400", 150)
tall.save(out + "_9x16.jpg", quality=92)
# 16:9: crop the face/phone, words on the left
crop = im.crop((0, 380, W, 380 + W*9//16*1)).resize((1280*1080//1280, 1080*9//16))
wide = Image.new("RGB", (1280, 720), "#0a0a0a"); face = im.crop((60, 420, 1020, 1500)).resize((640, 720))
wide.paste(face, (640, 0)); d = ImageDraw.Draw(wide)
text(d, (330, 210), "IRS", 210, "#ffd400", stroke=12)
text(d, (330, 400), "SEES IT", 150, "#ffffff", stroke=12)
badge(d, 330, 590, "$400", 110)
wide.save(out + "_16x9.jpg", quality=92)
