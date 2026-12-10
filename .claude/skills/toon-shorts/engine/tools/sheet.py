"""Contact sheet: python sheet.py <out.jpg> <cols> img1.jpg img2.jpg ...   (frame number from the file name is printed on each tile)"""
import os, re, sys
from PIL import Image, ImageDraw


def make_sheet(files, out, cols=8, w=270):
    files = [f for f in files if os.path.exists(f)]
    if not files:
        return None
    first = Image.open(files[0])
    h = int(w * first.height / first.width)
    rows = (len(files) + cols - 1) // cols
    S = Image.new("RGB", (w * min(cols, len(files)), h * rows), (0, 0, 0))
    d = ImageDraw.Draw(S)
    for i, f in enumerate(files):
        x, y = (i % cols) * w, (i // cols) * h
        S.paste(Image.open(f).convert("RGB").resize((w, h)), (x, y))
        m = re.findall(r"(\d+)\.jpg$", f)
        if m:
            d.rectangle([x, y, x + 46, y + 15], fill=(0, 0, 0))
            d.text((x + 3, y + 2), m[0], fill=(255, 255, 0))
    S.save(out, quality=85)
    return out


if __name__ == "__main__":
    make_sheet(sys.argv[3:], sys.argv[1], int(sys.argv[2]))
