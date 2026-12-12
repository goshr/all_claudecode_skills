"""Original procedural music + SFX (rights-clear), mixed under the narrator."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 56.2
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


# ---------------- music: 1920s stride/ragtime in C, 116 bpm; stops dead at the serial reveal, dark drone after
mus = np.zeros(N)
beat = 60 / 116
STOP = 46.80
prog = [(48, (64, 67, 72)), (53, (65, 69, 72)), (43, (62, 65, 71)), (48, (64, 67, 72)),
        (45, (64, 69, 72)), (50, (65, 69, 74)), (43, (62, 67, 71)), (48, (64, 67, 72))]
mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 74, 72, 71, 72, 74, 79]
b = 0; t = 0.15
while t < STOP - 0.05:
    root, ch = prog[(b // 4) % len(prog)]
    if b % 2 == 0: add(mus, note(hz(root - 12 if b % 4 == 0 else root - 5), beat * 0.9, 0.07, 0.22, (1, .5, .2)), t)  # stride bass
    else:
        for m in ch: add(mus, note(hz(m - 12), beat * 0.6, 0.022, 0.12, (1, .4, .2, .1)), t)  # off-beat chord
    if b % 2 == 1: add(mus, 0.035 * lp(noise(0.05), 0.5) * env(int(SR * 0.05), 0.001, 0.015), t)  # brush
    mm = mel[b % len(mel)] + (0 if (b // 16) % 2 == 0 else -5)
    if b % 4 != 3: add(mus, note(hz(mm), beat * 0.55, 0.028, 0.16, (1, .6, .3, .2)), t + (beat * 0.12 if b % 2 else 0))  # swung melody
    b += 1; t += beat
tt_ = np.arange(N) / SR
mus *= np.clip(tt_ / 0.3, 0, 1) * np.clip((STOP - tt_) / 0.06, 0, 1)
# after the reveal: low minor drone + slow heartbeat, fading out at the end
dr = np.zeros(N); i0 = int((STOP + 0.4) * SR); td = tt_[i0:] - tt_[i0]
dr[i0:] = 0.05 * (np.sin(2 * np.pi * hz(36) * td) + 0.5 * np.sin(2 * np.pi * hz(39) * td) + 0.3 * np.sin(2 * np.pi * hz(43) * td * 1.002))
dr[i0:] *= np.clip(td / 1.5, 0, 1)
mus += dr * np.clip((DUR - tt_) / 1.2, 0, 1)
for k in range(8): add(mus, note(55, 0.4, 0.12, 0.12, (1, .3)), 48.2 + k * 1.0); add(mus, note(55, 0.4, 0.08, 0.1, (1, .3)), 48.45 + k * 1.0)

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


cuts = [1.80, 6.30, 11.62, 15.02, 18.42, 19.90, 22.00, 24.62, 27.24, 31.26, 35.32, 37.68, 42.96, 46.20, 48.10, 51.00, 53.10]
for c in cuts: add(sfx, whoosh(0.3, 0.10), c - 0.15)
for p in (0.35, 1.86, 4.84, 7.32, 11.66, 15.22, 16.32, 18.5, 19.95, 20.62, 22.26, 22.74, 23.44, 23.90, 25.36, 25.6, 27.72, 29.44,
          31.36, 33.68, 36.6, 38.42, 41.0, 43.68, 49.14, 51.94, 52.2, 53.84, 54.6):
    add(sfx, popfx(0.15), p)
add(sfx, bell(0.18), 0.1); add(sfx, bell(0.12), 0.55)
add(sfx, murmur(4.4, 0.035), 1.8)
add(sfx, flutter(2.0, 0.10), 3.42); add(sfx, whoosh(0.4, 0.12), 3.3)
add(sfx, sparkle(0.10), 8.36); add(sfx, stamp(0.4), 8.36)
add(sfx, stamp(0.45), 14.26)
for k in range(8): add(sfx, click(0.07), 15.1 + k * 0.11)  # pen scratch
add(sfx, stamp(0.55), 16.9)
for k in range(10): add(sfx, click(0.05), 18.45 + k * 0.3)  # footsteps
add(sfx, slide(0.12), 20.3)
add(sfx, ding(0.12), 22.74); add(sfx, coin(0.1), 23.44); add(sfx, coin(0.1, 2000), 23.90)
for k in range(int(2.6 / 0.26)): add(sfx, press(0.22), 24.62 + k * 0.26)
add(sfx, ding(0.16), 25.36); add(sfx, flutter(2.4, 0.06), 24.7)
for k in range(12): add(sfx, popfx(0.05), 27.3 + k * 0.1)
add(sfx, boing(0.18), 33.7)
add(sfx, click(0.25), 36.56); add(sfx, murmur(1.1, 0.06), 36.56)
for k in range(12): add(sfx, slide(0.03), 38.2 + k * 0.34)
add(sfx, flutter(1.0, 0.05), 44.3)
add(sfx, stamp(0.5), 46.84); add(sfx, whoosh(0.6, 0.14), 46.5)
add(sfx, crack(0.4), 48.72); add(sfx, slide(0.12), 49.6); add(sfx, murmur(2.8, 0.05), 48.1)
add(sfx, roll(1.0, 0.12), 50.9); add(sfx, stamp(0.45), 51.94)
for k in range(8): add(sfx, click(0.12), 51.0 + k * 0.26)  # marching
add(sfx, clang(0.35), 53.15)

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
