"""Mariana Trench - full film. python3 film_main.py stills 10,20 | all --out mariana_trench.mp4"""
import sys
from kit2 import *
import act01
for m in ("act02", "act03", "act04", "act05", "act06", "act07", "act08", "act09", "act10", "act11", "act12"):
    try: __import__(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
film.overlay(captions)
BED_SCALE, FX_SCALE = 10 ** (-18 / 20), 10 ** (-10 / 20)      # narrator first: ambience -18 dB, effects -10 dB
film.beds = [(n, a, b, g * BED_SCALE, kw) for n, a, b, g, kw in film.beds]
film.cues = [(t, n, dict(kw, gain=kw.get("gain", 1.0) * FX_SCALE)) for t, n, kw in film.cues]
if __name__ == "__main__":
    film._dur = END
    film.run()
