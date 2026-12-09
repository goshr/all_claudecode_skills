import sys, shots
from PIL import Image, ImageDraw
from multiprocessing import Pool
ts = [float(x) for x in sys.argv[1].split(',')]
out = sys.argv[2]
def job(t): return shots.render_frame(t).resize((270, 480))
if __name__ == '__main__':
    with Pool(4) as p: ims = p.map(job, ts)
    cols = 6; sh = Image.new('RGB', (cols * 270, ((len(ims) + cols - 1) // cols) * 500), (20, 20, 20))
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * 270, (i // cols) * 500
        sh.paste(im, (x, y)); ImageDraw.Draw(sh).text((x + 6, y + 482), f'{t:.2f}', fill=(255, 255, 0))
    sh.save(out)
