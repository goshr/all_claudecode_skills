"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 56.4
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


# ---------------- music: 1960s lounge jazz (walking bass + vibraphone) in F, 112 bpm; cuts to silence before the reveal,
# a low mystery pulse while the trick is explained, a bright major lift for Buffett
mus = np.zeros(N)
beat = 60 / 112
STOP = 32.0
walk = [41, 45, 48, 50, 46, 50, 53, 51, 43, 46, 50, 48, 41, 45, 48, 45]
vib = [77, 81, 84, 81, 79, 77, 74, 77, 79, 82, 86, 84, 81, 79, 77, 72]
b = 0; t = 0.1
while t < STOP - 0.05:
    add(mus, note(hz(walk[b % 16] - 12), beat * 0.85, 0.075, 0.22, (1, .45, .15)), t)  # walking bass
    if b % 2 == 1: add(mus, 0.03 * lp(noise(0.05), 0.55) * env(int(SR * 0.05), 0.001, 0.015), t)  # brush on 2 and 4
    add(mus, 0.012 * lp(noise(0.12), 0.7) * env(int(SR * 0.12), 0.002, 0.05), t + beat * 0.66)  # ride swing
    if b % 2 == 0: add(mus, note(hz(vib[(b // 2) % 16]), beat * 1.6, 0.03, 0.5, (1, 0, .3, 0, .1)), t)  # vibraphone
    b += 1; t += beat
tt_ = np.arange(N) / SR
mus *= np.clip(tt_ / 0.3, 0, 1) * np.clip((STOP - tt_) / 0.08, 0, 1)
# mystery pulse (35.0 - 51.0): low minor heartbeat + suspended pad
for k in range(int((51.0 - 35.0) / 0.8)):
    t0 = 35.0 + k * 0.8
    add(mus, note(hz(29), 0.35, 0.10, 0.12, (1, .3)), t0); add(mus, note(hz(29), 0.3, 0.06, 0.1, (1, .3)), t0 + 0.26)
pad = np.zeros(N); i0, i1 = int(35.0 * SR), int(51.0 * SR); tp = tt_[i0:i1] - 35.0
pad[i0:i1] = 0.025 * (np.sin(2 * np.pi * hz(53) * tp) + 0.6 * np.sin(2 * np.pi * hz(56) * tp) + 0.4 * np.sin(2 * np.pi * hz(60) * tp * 1.003))
pad[i0:i1] *= np.clip(tp / 1.0, 0, 1) * np.clip((16.0 - tp) / 0.5, 0, 1)
mus += pad
# Buffett lift (51.1 -> end): bright major vibes, fades out into the loop
for k, m in enumerate([72, 76, 79, 84, 79, 76, 77, 81, 84, 89]):
    add(mus, note(hz(m), 0.6, 0.035, 0.5, (1, 0, .3)), 51.15 + k * 0.5)
    if k % 2 == 0: add(mus, note(hz(m - 24), 1.0, 0.06, 0.4, (1, .4)), 51.15 + k * 0.5)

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


import shots as _shots
cuts = [sh['t0'] for sh in _shots.SHOTS[1:]]
for c in cuts: add(sfx, whoosh(0.28, 0.12), c - 0.14)
for p in (1.72, 1.95, 2.2, 3.5, 6.7, 8.5, 9.2, 10.7, 12.3, 12.42, 12.54, 12.66, 12.78, 14.3, 15.4, 16.84, 22.6, 23.0, 23.44, 26.0,
          33.36, 35.14, 35.7, 36.6, 37.62, 38.44, 41.26, 42.4, 44.74, 46.7, 48.5, 48.7, 52.2, 53.7, 55.0):
    add(sfx, popfx(0.15), p)
for k in range(8): add(sfx, coin(0.09, 2400 + 300 * (k % 3)), 5.6 + k * 0.1)  # counter ticking up
add(sfx, ding(0.12), 3.5)
add(sfx, slide(0.12), 14.2); add(sfx, coin(0.12), 14.6)
add(sfx, stamp(0.55), 18.74)
for k in range(5): add(sfx, click(0.08), 19.7 + k * 0.17)  # footsteps on the roof
add(sfx, glug(0.16), 21.0); add(sfx, glug(0.12), 21.7)
for k in range(10): add(sfx, popfx(0.05), 24.3 + k * 0.14)
add(sfx, whoosh(0.5, 0.16), 26.85); add(sfx, boing(0.22), 26.94)
add(sfx, slide(0.1), 28.3)
for k in range(10): add(sfx, click(0.07), 29.4 + k * 0.25)  # lenders marching in
for k in range(8): add(sfx, squeak(0.1, 650 + 40 * k), 31.3 + k * 0.2)
add(sfx, roll(0.9, 0.08), 32.1)
add(sfx, gush(1.8, 0.35), 33.12); add(sfx, stamp(0.4), 33.12)
add(sfx, glug(0.14), 35.2); add(sfx, glug(0.1), 36.8); add(sfx, slide(0.08), 40.5)
add(sfx, crack(0.35), 45.12)
add(sfx, thud(0.5), 47.55); add(sfx, crack(0.2), 47.6); add(sfx, murmur(1.8, 0.05), 46.5)
add(sfx, whoosh(0.6, 0.12), 49.9); add(sfx, stamp(0.3), 50.1)
add(sfx, click(0.15), 51.8); add(sfx, sparkle(0.1), 53.7)

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
