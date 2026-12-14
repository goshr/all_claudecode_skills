import os
import sys; sys.path.insert(0, '.')
from multiprocessing import Pool
import shots
from engine import FACES, UIBOX
W, H = 1080, 1920
def chk(t):
    shots.render_frame(t); out = []
    cap = shots.caption_at(t)
    for x0, y0, x1, y1, n in FACES:
        if x1 < 0 or x0 > W or y1 < 0 or y0 > H: continue  # fully off (walk-ins)
        a = (x1 - x0) * (y1 - y0)
        vis = (min(x1, W) - max(x0, 0)) * (min(y1, H) - max(y0, 0))
        if vis < 0.999 * a and (min(x1, W) - max(x0, 0)) > 0.3 * (x1 - x0): out.append(f'{t:.1f} {n} face cut')
        CY = int(os.environ.get("CAP_Y", 1560))
        if cap and y1 > CY - 80 and y0 < CY + 30: out.append(f'{t:.1f} {n} face under caption ({y0:.0f}-{y1:.0f})')
        for u0, v0, u1, v1, k in UIBOX:
            if k in ('bars', 'crack'): continue
            ov = max(0, min(x1, u1) - max(x0, u0)) * max(0, min(y1, v1) - max(y0, v0))
            if ov > 0.25 * a: out.append(f'{t:.1f} {n} covered by {k!s:.20}')
    for u0, v0, u1, v1, k in UIBOX:
        if u0 < -1 or u1 > W + 1 or v0 < -1 or v1 > H + 1:
            if k not in ('bars', 'crack', 'note_s', 'note_big'): out.append(f'{t:.1f} UI out {k!s:.20} ({u0:.0f},{v0:.0f},{u1:.0f},{v1:.0f})')
    return out
if __name__ == '__main__':
    ts = [float(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [i * 0.2 for i in range(int(shots.DUR / 0.2))]
    with Pool(4) as p: res = p.map(chk, ts)
    probs = [x for r in res for x in r]
    print('\n'.join(probs)); print('PROBLEMS', len(probs))
