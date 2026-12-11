"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 47.3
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


# ---------------- music: Hijaz-flavoured pulse (D Eb F# G A Bb C), 104 bpm; drops out for the bounce, darker after
mus = np.zeros(N)
beat = 60 / 104
hijaz = [62, 63, 66, 67, 69, 70, 72, 74]
mel = [0, 1, 2, 3, 4, 3, 2, 1, 2, 1, 0, 1]
b = 0
t = 0.0
while t < DUR - 0.8:
    dark = t > 31.3
    root = 50 if not dark else 46
    if not (29.65 < t < 31.3):
        add(mus, note(hz(root - 12), beat * 0.9, 0.09, 0.25, (1, .3)), t)  # drum-like bass pulse
        if b % 2 == 1: add(mus, 0.05 * lp(noise(0.06), 0.4) * env(int(SR * 0.06), 0.001, 0.02), t)  # shaker
        if b % 4 == 0: add(mus, note(hz(root), beat * 4, 0.035, 1.4, (1, .4, .2)), t)  # drone
        if b % 2 == 0 and not (dark and b % 4 == 2):
            m = hijaz[mel[(b // 2) % len(mel)]] - (2 if dark else 0)
            add(mus, note(hz(m), beat, 0.04, 0.3, (1, .5, .3, .15)), t)
    b += 1; t += beat
mus *= np.clip((np.arange(N) / SR) / 0.4, 0, 1) * np.clip((DUR - np.arange(N) / SR) / 1.0, 0, 1)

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


cuts = [1.70, 5.98, 7.26, 11.26, 14.16, 16.74, 18.76, 21.94, 24.08, 26.74, 29.70, 31.44, 33.54, 35.38, 36.98, 40.02, 42.84, 46.40]
for c in cuts: add(sfx, whoosh(0.3, 0.10), c - 0.15)
for p in (0.14, 2.12, 3.2, 6.18, 7.26, 8.3, 9.34, 13.02, 14.36, 17.72, 20.14, 20.52, 22.42, 22.98, 23.3, 25.28, 27.78, 31.52, 31.77, 32.02,
          32.27, 32.52, 34.44, 36.1, 38.3, 39.04, 41.42, 44.24, 44.76, 46.4):
    add(sfx, popfx(0.16), p)
for k in range(6): add(sfx, coin(0.10, 2400 + 300 * (k % 3)), 3.76 + k * 0.12)
for k in range(6): add(sfx, coin(0.10, 2400 + 300 * (k % 3)), 35.38 + k * 0.12)
add(sfx, stamp(0.35), 7.5); add(sfx, stamp(0.35), 8.4); add(sfx, stamp(0.30), 17.8)
add(sfx, sparkle(0.10), 9.5); add(sfx, ding(0.14), 13.02)
for k in range(6): add(sfx, click(0.10), 15.7 + k * 0.17)  # chalk taps
add(sfx, slide(0.12), 17.2); add(sfx, slide(0.12), 18.8); add(sfx, slide(0.10), 28.3)
for k in range(10): add(sfx, click(0.06), 24.2 + k * 0.24)
add(sfx, stamp(0.55), 29.94); add(sfx, boing(0.28), 29.98)
for k in range(9): add(sfx, click(0.14), 34.04 + k * 0.07)
add(sfx, stamp(0.30), 34.7)
for k in range(26): add(sfx, slide(0.03), 35.38 + k * 0.03)
add(sfx, whoosh(0.8, 0.12), 40.4); add(sfx, stamp(0.35), 41.42)
add(sfx, ding(0.16), 46.45)
for t0, d in ((1.7, 4.28), (11.26, 2.9), (16.74, 2.0)): add(sfx, murmur(d), t0)

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
