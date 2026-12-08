"""Sperm whale film. python3 film_main.py stills 10,20 | all --out sperm_whale.mp4"""
from kit2 import *
for m in ("wa", "wb", "wc"):
    try: __import__(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
film.overlay(captions)
film.voice("voice.mp3")                                          # narrator track (was missing in the first mux)
BED_SCALE, FX_SCALE = 10 ** (-18 / 20), 10 ** (-10 / 20)      # narrator first (user preference from the Mariana film)
film.beds = [(n, a, b, g * BED_SCALE, kw) for n, a, b, g, kw in film.beds]
film.cues = [(t, n, dict(kw, gain=kw.get("gain", 1.0) * FX_SCALE)) for t, n, kw in film.cues]
if __name__ == "__main__":
    film._dur = END
    film.run()
