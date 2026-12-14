import sys; sys.path.insert(0, '.')
from multiprocessing import Pool
import shots
from PIL import Image
def r(t): return shots.render_frame(t).resize((405, 720))
if __name__ == '__main__':
    ts = [float(x) for x in sys.argv[1].split(',')]
    with Pool(4) as p: ims = p.map(r, ts)
    n = min(4, len(ims)); rows = (len(ims) + n - 1) // n
    o = Image.new('RGB', (405 * n, 720 * rows))
    for i, im in enumerate(ims): o.paste(im, ((i % n) * 405, (i // n) * 720))
    o.save(sys.argv[2] if len(sys.argv) > 2 else '/tmp/claude-0/s/030230395926/scratchpad/contact.png')
