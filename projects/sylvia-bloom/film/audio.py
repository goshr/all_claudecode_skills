"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 41.5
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


# ---------------- music: gentle music-box / piano bed, 96 bpm, I-vi-IV-V, tension in the middle
mus = np.zeros(N)
beat = 60 / 96
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
mel = [72, 74, 76, 79, 76, 74, 72, 71]
b = 0
t = 0.0
while t < DUR - 1.0:
    ch = prog[(b // 4) % 4]
    if b % 4 == 0:
        for m in ch: add(mus, note(hz(m - 12), beat * 4, 0.05, 1.2, (1, .3, .1)), t)
        add(mus, note(hz(ch[0] - 24), beat * 4, 0.08, 1.0, (1, .2)), t)
    if not (24.9 < t < 27.1):  # music thins at her death
        m = mel[(b * 3 + (b // 8)) % len(mel)]
        if b % 2 == 0 or t > 41: add(mus, note(hz(m), beat, 0.045, 0.35, (1, .4, .2, .1, .05)), t)
    else:
        add(mus, note(hz(ch[0] + 12), beat * 0.5, 0.03, 0.15), t)  # pizzicato tick
    b += 1; t += beat
mus *= np.clip((np.arange(N) / SR) / 0.6, 0, 1) * np.clip((DUR - np.arange(N) / SR) / 1.2, 0, 1)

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


cuts = [3.04, 6.98, 9.76, 11.82, 12.94, 15.02, 16.76, 20.86, 22.48, 23.78, 24.92, 27.06, 30.80, 32.78, 36.20, 38.70]
for c in cuts: add(sfx, whoosh(0.3, 0.10), c - 0.15)
for p in (5.06, 7.0, 10.88, 15.56, 16.86, 17.76, 18.36, 20.02, 20.98, 21.42, 21.9, 23.12, 24.46, 25.24, 28.14, 28.39, 28.64, 31.98, 36.48, 37.04):
    add(sfx, popfx(0.18), p)
tw = 0.0
while tw < 2.9:
    add(sfx, click(0.09), tw); tw += 0.09 + 0.05 * rng.random()
for k in range(6): add(sfx, coin(0.10, 2400 + 300 * (k % 3)), 1.38 + k * 0.12)
for k in range(6): add(sfx, coin(0.10, 2400 + 300 * (k % 3)), 32.86 + k * 0.12)
add(sfx, ding(0.18), 3.16); add(sfx, ding(0.14), 39.16)
add(sfx, stamp(0.40), 14.18)
for k in range(3): add(sfx, slide(0.10), 14.18 + k * 0.12)
add(sfx, slide(0.12), 15.20)
for k in range(4): add(sfx, coin(0.07, 2800), 20.1 + k * 0.25)
for k in range(11): add(sfx, slide(0.06), 29.98 + k * 0.05)
add(sfx, stamp(0.35), 29.98)
add(sfx, stamp(0.30), 31.16)
add(sfx, sparkle(0.10), 36.48); add(sfx, whoosh(0.5, 0.14), 35.62)
t_ = 9.76
while t_ < 11.8:  # subway rumble clicks
    add(sfx, click(0.05), t_); t_ += 0.5

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
