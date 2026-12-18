"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 55.9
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


# ---------------- music: Old-West mystery in A minor, 92 bpm. Plucked low bass on 8ths, soft brush hat,
# a banjo-like plucked motif, a low string pad. Drops out for the rewind (34.0-35.5) and on "Nothing." (46.08-46.72).
mus = np.zeros(N)
beat = 60 / 92
tt_ = np.arange(N) / SR
bassline = [45, 45, 48, 45, 43, 43, 40, 43]
motif = [69, 72, 76, 74, 72, 0, 69, 71, 72, 76, 79, 76, 74, 0, 72, 0]
def gate(t): return not (34.0 < t < 35.5 or 46.08 < t < 46.72)
b = 0; t = 0.05
while t < DUR - 0.2:
    if gate(t):
        m = bassline[(b // 4) % 8]
        for h in (0, 0.5):
            add(mus, note(hz(m - 12), beat * 0.42, 0.075, 0.1, (1, .7, .35, .2)), t + h * beat)
        add(mus, 0.010 * lp(noise(0.05), 0.7) * env(int(SR * 0.05), 0.002, 0.02), t + beat * 0.5)
        if b % 4 == 0 and t > 10.0: add(mus, thud(0.14), t)  # heartbeat kick once the countdown starts
        mm = motif[b % 16]
        if mm: add(mus, note(hz(mm), beat * 0.5, 0.026, 0.12, (1, .8, .5, .3, .2)), t)   # plucky, banjo-ish
    b += 1; t += beat
pad = 0.018 * (np.sin(2 * np.pi * hz(57) * tt_) + 0.6 * np.sin(2 * np.pi * hz(60) * tt_ * 1.002) + 0.4 * np.sin(2 * np.pi * hz(64) * tt_))
pad *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tt_))
mus += pad
mus *= np.clip(tt_ / 0.15, 0, 1) * np.clip((DUR - tt_) / 0.3, 0, 1)

import shots as _shots
cuts = [sh['t0'] for sh in _shots.SHOTS[1:]]
for c in cuts: add(sfx, whoosh(0.28, 0.12), c - 0.14)


def step(amp=0.1): return thud(amp)[:int(SR * 0.12)]
def sting(): return mixp(note(hz(45), 1.4, 0.25, 0.7, (1, .6, .4)), note(hz(56), 1.4, 0.15, 0.7, (1, .5)))


for k in range(8): add(sfx, coin(0.06, 2400 + 300 * (k % 3)), 0.88 + k * 0.09)
for p in (2.72, 4.40, 5.52, 7.36, 7.68, 10.24, 15.12, 16.72, 21.36, 23.84, 28.56, 31.2, 33.36, 34.24, 38.72, 40.32, 42.16, 51.44, 52.88):
    add(sfx, popfx(0.13), p)
add(sfx, flutter(1.0, 0.08), 6.0)
add(sfx, ding(0.12), 8.48)
for k in range(11): add(sfx, click(0.07), 10.88 + k)  # countdown tick
add(sfx, stamp(0.5), 13.8)
for k in range(9): add(sfx, step(0.1), 14.95 + k * 0.33)
add(sfx, slide(0.1), 18.5); add(sfx, sparkle(0.1), 18.6)
for k in range(10): add(sfx, coin(0.05, 3000 + 400 * (k % 4)), 18.6 + k * 0.06)
for p in (19.04, 19.68, 20.40): add(sfx, ding(0.1), p)
add(sfx, stamp(0.45), 25.87); add(sfx, coin(0.1), 26.0)
add(sfx, sparkle(0.09), 29.3)
for k in range(6): add(sfx, thud(0.18), 30.75 + k * 0.2)  # cash stacks land
for k in range(4): add(sfx, step(0.1), 32.75 + k * 0.33)
for k in range(8): add(sfx, click(0.1), 34.0 + k * 0.1)  # rewind chatter
add(sfx, whoosh(0.7, 0.15), 34.0)
for p in (35.52, 36.0, 36.48): add(sfx, ding(0.09), p)
add(sfx, stamp(0.55), 37.12); add(sfx, sting(), 37.12)
for k in range(4): add(sfx, step(0.1), 38.75 + k * 0.33)
add(sfx, whoosh(0.4, 0.12), 39.68)
add(sfx, sparkle(0.1), 41.76)
add(sfx, stamp(0.45), 43.6)
for k in range(3): add(sfx, thud(0.3), 44.75 + k * 0.45)  # shovel bites
add(sfx, slide(0.1), 45.32); add(sfx, thud(0.5), 46.08)
for k in range(10): add(sfx, coin(0.04, 3200 + 300 * (k % 3)), 46.9 + k * 0.08)
add(sfx, stamp(0.45), 47.44)
add(sfx, stamp(0.5), 50.06)
add(sfx, sting(), 54.64); add(sfx, stamp(0.4), 54.64)
add(sfx, whoosh(0.4, 0.12), 55.5)


def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
