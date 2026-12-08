"""Sperm whale film. python3 film_main.py stills 10,20 | all --out sperm_whale.mp4"""
from kit2 import *
# real CC0 recordings from the stickman skill's audio library (water, slime, splashes, swishes): file="lib:<pack>/<file>"
import subprocess as _sp, numpy as _np
from techcm import audio as _AU
_LIB = HERE.parents[2] / ".claude/skills/directing-stickman-videos/assets/b-audio-library/audio"
_orig_sample = _AU.sample
def _lib_sample(name, pitch=1.0, lowpass=None):
    if not name.startswith("lib:"): return _orig_sample(name, pitch, lowpass)
    key = (name, pitch, lowpass)
    if key not in _AU._cache:
        raw = _sp.run([_AU.ffmpeg(), "-v", "error", "-i", str(_LIB / name[4:]), "-f", "f32le", "-ac", "1", "-ar", str(int(_AU.SR / pitch)), "-"], capture_output=True).stdout
        x = _np.frombuffer(raw, _np.float32).astype(float)
        _AU._cache[key] = _AU.band(x, 0, lowpass) if lowpass and len(x) else x
    return _AU._cache[key]
_AU.sample = _lib_sample
for m in ("fa", "fb", "fc", "fd"):
    try: __import__(m)
    except ModuleNotFoundError as e:
        if e.name != m: raise
import fx as _fx
_W = _fx.wd
_extra = [(_W("slime", 43), "rubberduck-water-40/slime_03.ogg", .8), (_W("slime", 43) + .5, "rubberduck-water-40/slime_07.ogg", .6),
          (_W("burrow", 43), "rubberduck-water-40/slime_11.ogg", .6), (_W("sink", 17), "rubberduck-water-40/splash_06.ogg", .5),
          (_W("sank", 84), "rubberduck-water-40/splash_03.ogg", .8), (_W("gas", 97), "rubberduck-water-40/bubble_02.ogg", .7),
          (_W("hydrogen sulfide", 98), "rubberduck-water-40/bubble_01.ogg", .5), (_W("acid", 68), "rubberduck-water-40/bubble_03.ogg", .5),
          (_W("snot flower", 90), "rubberduck-water-40/slime_14.ogg", .6), (_W("moving", 9), "rubberduck-water-40/bubble_01.ogg", .4)]
for _i in (10, 32, 55, 95, 117, 120, 27): _extra.append((ts(_i), "artisticdude-swishes/swish-7.wav", .6))

# diver / sub / real-photo sound layer
for _i in (1, 15, 17): _extra.append((ts(_i) + .6, "rubberduck-water-40/bubble_02.ogg", .35))
film.cue(_W("sink", 17) + .5, "tick", gain=.5)                                  # scuba-limit line appears
for _i in (18, 19, 25, 28): film.cue(ts(_i) + .4, "sonar", freq=660, gain=.3)    # the sub's ping
film.cue(_W("baleen whale", 36) + .2, "shutter", gain=.5)
film.cue(_W("octopuses", 38) + .4, "shutter", gain=.5)
film.cue(ts(61) + .1, "shutter", gain=.5)
film.cue(_W("white mats", 104) + .2, "shutter", gain=.5)
for _t, _f, _g in _extra: film.cue(_t, "sfx", file="lib:" + _f, gain=_g)
film.overlay(captions)
film.voice("voice.mp3")                                          # narrator track (was missing in the first mux)
BED_SCALE, FX_SCALE = 10 ** (-18 / 20), 10 ** (-10 / 20)      # narrator first (user preference from the Mariana film)
film.beds = [(n, a, b, g * BED_SCALE, kw) for n, a, b, g, kw in film.beds]
film.cues = [(t, n, dict(kw, gain=kw.get("gain", 1.0) * FX_SCALE)) for t, n, kw in film.cues]
if __name__ == "__main__":
    film._dur = END
    film.run()
