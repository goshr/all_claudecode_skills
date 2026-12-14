"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 45.2
N = int(SR * DUR)
rng = np.random.default_rng(7)
OUT = os.path.join(os.path.dirname(__file__), 'out')


def tt(d): return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def note(f, d, amp=0.2, r=0.5, harm=(1, .5, .25, .12)):
    t = tt(d); s = sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))
    return amp * s * env(len(t), 0.004, r)


def add(buf, x, t0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i < N: buf[i:j] += x[:j - i]


def hz(m): return 440 * 2 ** ((m - 69) / 12)


# ---------------- SFX
sfx = np.zeros(N)


def noise(d): return rng.standard_normal(int(SR * d))


def lp(x, a):  # one-pole lowpass
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y


def whoosh(d=0.35, amp=0.18):
    x = lp(noise(d), 0.08); n = len(x); e = np.sin(np.pi * np.arange(n) / n) ** 2
    return amp * x * e / (np.abs(x).max() + 1e-9)


def popfx(amp=0.25):
    t = tt(0.12); f = 500 + 900 * np.exp(-t * 40)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.04)


def stamp(amp=0.5):
    t = tt(0.35); thump = np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 30)) * t) * env(len(t), 0.001, 0.09)
    return amp * (thump + 0.4 * lp(noise(0.35), 0.3) * env(len(t), 0.001, 0.03))


def mixp(a, b):
    n = max(len(a), len(b)); o = np.zeros(n); o[:len(a)] += a; o[:len(b)] += b; return o


def coin(amp=0.15, f=2600):
    return mixp(note(f, 0.4, amp, 0.12, (1, 0, .4, 0, .2)), note(f * 1.5, 0.3, amp * 0.5, 0.08, (1,)))


def ding(amp=0.25):
    return mixp(note(1568, 1.2, amp, 0.5, (1, .2, .3)), note(2093, 1.0, amp * .6, 0.4, (1,)))


def click(amp=0.12):
    return amp * lp(noise(0.03), 0.5) * env(int(SR * 0.03), 0.0005, 0.006)


def sparkle(amp=0.08):
    out = np.zeros(int(SR * 0.8))
    for k, m in enumerate((84, 88, 91, 96)):
        x = note(hz(m), 0.5, amp, 0.2, (1, .2)); i = int(k * 0.07 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out


def puff(amp=0.25):
    x = lp(noise(0.4), 0.15); return amp * x / np.abs(x).max() * env(len(x), 0.01, 0.12)


def slide(amp=0.1):
    x = lp(noise(0.5), 0.25); n = len(x); return amp * x / np.abs(x).max() * np.sin(np.pi * np.arange(n) / n)


def boing(amp=0.3):
    t = tt(0.6); f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.25)


def murmur(d, amp=0.04):
    x = lp(noise(d), 0.05); x = x / (np.abs(x).max() + 1e-9)
    return amp * x * np.clip(np.arange(len(x)) / (0.3 * SR), 0, 1) * np.clip((len(x) - np.arange(len(x))) / (0.3 * SR), 0, 1)


def bell(amp=0.2):  # tram bell
    return mixp(note(1320, 0.9, amp, 0.35, (1, .3, .5)), note(1760, 0.7, amp * .5, 0.3, (1,)))


def flutter(d=1.4, amp=0.08):  # paper notes fluttering
    x = noise(d); m = (np.sin(2 * np.pi * 23 * tt(d)) > 0.3) * 1.0
    return amp * lp(x * m, 0.35) * np.clip(np.arange(len(x)) / (0.05 * SR), 0, 1) * np.exp(-tt(d) / (d * 0.6))


def press(amp=0.25):  # printing press clunk
    return mixp(stamp(amp * 0.6), amp * 0.4 * lp(noise(0.15), 0.6) * env(int(SR * 0.15), 0.001, 0.03))


def crack(amp=0.35):
    out = np.zeros(int(SR * 0.6))
    for k in range(7):
        x = amp * (0.6 ** (k * 0.3)) * noise(0.02) * env(int(SR * 0.02), 0.0003, 0.004); i = int(rng.uniform(0, 0.25) * SR); out[i:i + len(x)] += x
    return mixp(out, note(3200, 0.5, amp * 0.15, 0.15, (1, 0, .5)))


def clang(amp=0.35):  # cell door
    return mixp(note(220, 1.6, amp, 0.6, (1, .8, .6, .5, .4)), stamp(amp * 0.8))


def roll(d=1.6, amp=0.12):  # snare roll
    out = np.zeros(int(SR * d))
    for k in range(int(d / 0.045)):
        x = click(amp * (0.5 + 0.5 * k / (d / 0.045))); i = int(k * 0.045 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out


def glug(amp=0.15):  # liquid blob
    t_ = tt(0.25); f_ = 220 + 300 * t_ / 0.25
    return amp * np.sin(2 * np.pi * np.cumsum(f_) / SR) * env(len(t_), 0.005, 0.08)


def gush(d=1.6, amp=0.3):  # water bursting out
    x = lp(noise(d), 0.3); x = x / np.abs(x).max()
    return amp * x * np.clip(np.arange(len(x)) / (0.03 * SR), 0, 1) * np.exp(-tt(d) / (d * 0.7))


def squeak(amp=0.12, f0=700):  # valve wheel turning
    t_ = tt(0.18); return amp * np.sign(np.sin(2 * np.pi * (f0 + 200 * np.sin(t_ * 40)) * t_)) * env(len(t_), 0.01, 0.06) * 0.5


def thud(amp=0.5):
    t_ = tt(0.5); return amp * np.sin(2 * np.pi * (60 + 50 * np.exp(-t_ * 20)) * t_) * env(len(t_), 0.001, 0.15)


# ---------------- music: 90s TV-mystery pulse in D minor, 100 bpm. Synth bass on 8ths, ticking hat, a plinky piano motif.
# Drops out for the rewind (20.9-21.6), heavy hits from the clue to the arrest, a sting on "Uncle Jerry", soft loop at the end.
mus = np.zeros(N)
beat = 60 / 100
tt_ = np.arange(N) / SR
bassline = [38, 38, 41, 38, 36, 36, 34, 36]
motif = [74, 77, 76, 74, 69, 0, 72, 74, 77, 81, 79, 77, 76, 0, 74, 0]
def gate(t): return not (20.9 < t < 21.6 or 40.24 < t < 40.9)
b = 0; t = 0.05
while t < DUR - 0.2:
    if gate(t):
        m = bassline[(b // 4) % 8]
        for h in (0, 0.5):
            add(mus, note(hz(m - 12), beat * 0.45, 0.07, 0.12, (1, .6, .3, .15)), t + h * beat)
        add(mus, 0.012 * lp(noise(0.04), 0.8) * env(int(SR * 0.04), 0.001, 0.012), t + beat * 0.5)  # hat on the off-beat
        if b % 4 == 0 and t > 4.3: add(mus, thud(0.16), t)  # kick on 1 once the hunt starts
        mm = motif[b % 16]
        if mm and (t < 17.4 or t > 21.6): add(mus, note(hz(mm), beat * 0.9, 0.022, 0.35, (1, .3, .15)), t)
    b += 1; t += beat
# string pad (low minor chord) under the suspense
pad = 0.02 * (np.sin(2 * np.pi * hz(50) * tt_) + 0.6 * np.sin(2 * np.pi * hz(53) * tt_ * 1.002) + 0.4 * np.sin(2 * np.pi * hz(57) * tt_))
pad *= np.clip((tt_ - 4.3) / 1.5, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tt_))
mus += pad
mus *= np.clip(tt_ / 0.15, 0, 1) * np.clip((DUR - tt_) / 0.3, 0, 1)

import shots as _shots
cuts = [sh['t0'] for sh in _shots.SHOTS[1:]]
for c in cuts: add(sfx, whoosh(0.28, 0.12), c - 0.14)


def ringtone(d=0.9, amp=0.12):  # old desk phone bell
    t_ = tt(d); return amp * np.sign(np.sin(2 * np.pi * 1200 * t_)) * (np.sin(2 * np.pi * 20 * t_) > 0) * 0.4 * env(len(t_), 0.005, 2)


def lockclick(amp=0.3): return mixp(click(amp), note(2800, 0.08, amp * 0.3, 0.02, (1,)))


def step(amp=0.1): return thud(amp)[:int(SR * 0.12)]


for t0 in (0.25, 42.75):  # customer peels the sticker, sad "try again"
    add(sfx, slide(0.1), t0 + 0.4); add(sfx, popfx(0.15), t0 + 0.6); add(sfx, boing(0.12), t0 + 0.9)
for p in (2.5, 3.28, 9.3, 9.52, 11.28, 12.08, 13.2, 14.4, 15.04, 16.4, 16.56, 17.84, 17.84, 18.08, 18.48, 18.72, 20.1,
          22.4, 24.5, 26.1, 27.76, 28.9, 31.36, 32.8, 33.9, 36.72, 37.44, 38.95, 41.68):
    add(sfx, popfx(0.13), p)
add(sfx, ding(0.1), 4.34)
for k in range(13): add(sfx, click(0.06), 5.7 + k * 0.8)  # countdown tick
add(sfx, lockclick(0.35), 9.28); add(sfx, stamp(0.5), 9.68)
for k in range(5): add(sfx, step(0.12), 10.6 + k * 0.32)
add(sfx, ding(0.08), 12.08)
add(sfx, stamp(0.3), 15.04); add(sfx, slide(0.1), 15.95); add(sfx, coin(0.1), 16.56)
add(sfx, roll(0.8, 0.06), 19.44)
for k in range(6): add(sfx, click(0.1), 20.95 + k * 0.1)  # tape rewind chatter
add(sfx, whoosh(0.7, 0.15), 20.92); add(sfx, thud(0.45), 21.6); add(sfx, thud(0.35), 22.4)
for k in range(6): add(sfx, step(0.1), 24.45 + k * 0.33)
add(sfx, puff(0.1), 26.4); add(sfx, puff(0.1), 27.05)
add(sfx, sparkle(0.1), 27.8); add(sfx, thud(0.4), 28.72)
add(sfx, slide(0.1), 29.5); add(sfx, coin(0.12), 29.95); add(sfx, stamp(0.5), 30.3)
add(sfx, flutter(2.4, 0.08), 31.0)
for k in range(12): add(sfx, coin(0.07, 2400 + 300 * (k % 3)), 31.36 + k * 0.11)
add(sfx, ringtone(0.8), 35.5)
add(sfx, murmur(2.4, 0.05), 36.4)  # rain
add(sfx, stamp(0.6), 39.44)
for k in range(11): add(sfx, click(0.12), 40.24 + k * 0.05)  # typing
add(sfx, mixp(note(hz(38), 1.4, 0.25, 0.7, (1, .6, .4)), note(hz(49), 1.4, 0.15, 0.7, (1, .5))), 40.24)  # sting
add(sfx, clang(0.4), 41.45)
add(sfx, whoosh(0.4, 0.12), 44.24); add(sfx, sparkle(0.08), 44.5)

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
