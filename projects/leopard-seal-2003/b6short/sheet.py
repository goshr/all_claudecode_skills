import sys, glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob('qc/t*.png')); cols = 6; w, h = 300, 533
rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * (h + 24)), 'white'); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB').resize((w, h)); x, y = i % cols * w, i // cols * (h + 24)
    S.paste(im, (x, y + 24)); d.text((x + 6, y + 4), f[4:-4], fill='black')
S.save(sys.argv[1] if len(sys.argv) > 1 else 'qc/sheet.png')
