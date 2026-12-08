"""Crash test: draw 6 frames per shot (start, inside, end, and 0.6 s past the end) and report any error.
python3 crash_test.py        (1080p, nothing is written to disk)"""
import os, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import film_main as F
from kit2 import T0
film = F.film; film._dur = F.END
bad = n = 0
for i in range(len(T0) - 1):
    a, b = T0[i], T0[i + 1]
    for t in (a + .02, a + (b - a) * .25, a + (b - a) * .5, a + (b - a) * .8, b - .05, min(F.END - .05, b + .6)):
        n += 1
        try: film.frame(min(film.frames - 1, int(t * film.fps)))
        except Exception:
            bad += 1; print(f"shot {i + 1} t={t:.2f}s"); traceback.print_exc(limit=2)
print(f"crash test: {n} frames, {bad} errors")
