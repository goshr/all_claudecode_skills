"""Jimmy Zhong short: original procedural suspense bed + SFX (rights-clear)."""
import numpy as np, subprocess, os, wave
SR = 48000
DUR = 59.42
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


def sting(amp=0.5):
    t_ = tt(1.6)
    low = np.sin(2 * np.pi * (55 + 40 * np.exp(-t_ * 8)) * t_) * env(len(t_), 0.002, 0.6)
    hi = mixp(note(hz(74), 1.4, 0.3, 0.6, (1, .5, .3)), note(hz(75), 1.4, 0.25, 0.6, (1, .4)))
    return amp * mixp(low, 0.5 * hi)


def ring(amp=0.12, d=0.9):
    t_ = tt(d); return amp * np.sin(2 * np.pi * 1400 * t_) * (np.sin(2 * np.pi * 18 * t_) > 0) * np.clip(1 - t_ / d, 0, 1)


def siren(amp=0.08, d=1.2):
    t_ = tt(d); f = 700 + 250 * np.sin(2 * np.pi * 1.6 * t_)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t_ / 0.2, 0, 1) * np.clip((d - t_) / 0.3, 0, 1)


def glass(amp=0.25):
    x = lp(noise(0.6), 0.7) * env(int(SR * 0.6), 0.001, 0.12)
    return amp * mixp(x, note(3200, 0.5, 0.3, 0.15, (1, .5, .3)))


# whooshes on shot changes
for c in (4.70, 8.35, 12.15, 15.75, 18.95, 22.05, 26.75, 30.95, 34.05, 36.70, 38.45, 42.30, 45.95, 48.80, 52.30, 54.50, 56.62):
    add(sfx, whoosh(0.3, 0.10), c - 0.15)
# 1-2: drape pulled, tag, lid pops, coins burst, counter
add(sfx, slide(0.12), 2.0); add(sfx, popfx(0.18), 3.0)
add(sfx, stamp(0.35), 4.78); add(sfx, sparkle(0.10), 4.85)
for k in range(10): add(sfx, coin(0.08, 2300 + 250 * (k % 4)), 4.9 + k * 0.09)
add(sfx, popfx(0.18), 6.86)
# 3: phone ring, coins drain, ?
add(sfx, ring(0.10, 0.8), 9.12)
for k in range(6): add(sfx, coin(0.06, 2000 + 200 * k), 9.8 + k * 0.08)
add(sfx, popfx(0.15), 9.8)
# 4-5: 2012 banner, glitch, clicks, +1 BTC, x2
add(sfx, ding(0.12), 12.32); add(sfx, popfx(0.16), 13.42)
for c in (16.1, 16.45, 17.82, 18.2): add(sfx, click(0.14), c)
add(sfx, coin(0.12, 2600), 17.82); add(sfx, coin(0.12, 2900), 18.2); add(sfx, stamp(0.28), 18.2)
# 6-7: x140 counter, coin pile, 600k
tc = 19.9
while tc < 21.9: add(sfx, click(0.08), tc); tc += 0.06
for k in range(12): add(sfx, coin(0.06, 2200 + 180 * (k % 5)), 22.2 + k * 0.12)
add(sfx, ding(0.14), 25.4)
# 8: chart rises
add(sfx, slide(0.10), 27.0); add(sfx, sparkle(0.10), 28.0); add(sfx, popfx(0.15), 29.4)
# 9: hide it -- board drop, lid, tags, shhh
add(sfx, puff(0.18), 31.3); add(sfx, popfx(0.18), 31.0); add(sfx, popfx(0.16), 31.84); add(sfx, puff(0.15), 33.2)
# 10: calendar flips
for k in range(6): add(sfx, slide(0.06), 34.2 + k * 0.25)
add(sfx, popfx(0.12), 35.3)
# 11: robbery
add(sfx, glass(0.22), 37.2); add(sfx, stamp(0.30), 37.58)
# 12: smart move vs 911
add(sfx, popfx(0.15), 38.6); add(sfx, ding(0.10), 39.4); add(sfx, stamp(0.30), 40.62)
for c in (40.7, 40.8, 40.9): add(sfx, click(0.12), c)
add(sfx, siren(0.07, 1.1), 41.15)
# 13: typing, circle
tc = 43.22
while tc < 43.6: add(sfx, click(0.10), tc); tc += 0.08
tc = 44.46
while tc < 45.1: add(sfx, click(0.10), tc); tc += 0.056
add(sfx, popfx(0.18), 45.06)
# 14: IRS trace
add(sfx, ding(0.12), 46.3); add(sfx, popfx(0.15), 47.0); add(sfx, slide(0.08), 47.9)
# 15: desk phone, folder
add(sfx, ring(0.10, 0.9), 48.9); add(sfx, slide(0.12), 51.0)
# 16: twist sting
add(sfx, sting(0.42), 52.38)
# 17: gavel x2
add(sfx, stamp(0.5), 55.44); add(sfx, stamp(0.4), 56.02)
# 18: tin glow
add(sfx, sparkle(0.10), 56.8); add(sfx, stamp(0.25), 58.34)


# ---------------- music: dark heist pulse in D minor, 100 bpm; drops out for the twist, sting, then drone
mus = np.zeros(N)
beat = 60 / 100
prog = [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 49, 52]]  # Dm  Bb  C  A
TWIST = 52.30
b = 0; t = 0.0
while t < TWIST - 0.2:
    ch = prog[(b // 8) % 4]
    add(mus, note(hz(ch[0] - 12), beat * 0.45, 0.10, 0.12, (1, .5, .2)), t)            # 8th-note bass pulse
    add(mus, note(hz(ch[0] - 12), beat * 0.45, 0.07, 0.10, (1, .5, .2)), t + beat / 2)
    if b % 8 == 0:
        for m in ch: add(mus, note(hz(m), beat * 8, 0.035, 2.5, (1, .3, .15)), t)        # pad
    if t > 4.7 and b % 2 == 1:
        add(mus, 0.04 * lp(noise(0.05), 0.6) * env(int(SR * 0.05), 0.001, 0.015), t)   # tick hat
    if 26.7 < t < 36.7 and b % 4 == 2:
        add(mus, note(hz(ch[2] + 12), beat, 0.03, 0.3, (1, .3)), t)                       # glassy lead (rise to billions)
    b += 1; t += beat
# drone under the reveal
d = tt(DUR - TWIST)
dr = 0.07 * (np.sin(2 * np.pi * hz(38) * d) + 0.5 * np.sin(2 * np.pi * hz(45) * d)) * np.clip(d / 0.8, 0, 1)
add(mus, dr, TWIST)
mus *= np.clip((np.arange(N) / SR) / 0.4, 0, 1) * np.clip((DUR - np.arange(N) / SR) / 1.0, 0, 1)

def save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save(mus, os.path.join(OUT, 'music.wav')); save(sfx, os.path.join(OUT, 'sfx.wav'))
    print('ok')
