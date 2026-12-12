"""Level-locked mix: music at 50 % of the voice's gated RMS (-6 dB), SFX at <= 50 % with peaks
capped at 0.7x the voice peak. The voice itself is untouched. Writes mix_raw.wav (48 kHz stereo).
usage: python3 mix.py voice.wav out/music.wav out/sfx.wav"""
import sys, subprocess, numpy as np, wave
SR = 48000


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def gated_rms(x, gate_db=-40):
    hop = SR // 20; n = len(x) // hop
    if n == 0: return 0.0
    r = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    g = r[r > r.max() * 10 ** (gate_db / 20)]
    return float(np.sqrt((g ** 2).mean())) if len(g) else 0.0


db = lambda a: 20 * np.log10(max(a, 1e-12))
v, m, s = (load(p) for p in sys.argv[1:4])
N = max(len(v), len(m), len(s)); pad = lambda x: np.pad(x, (0, N - len(x)))
v, m, s = pad(v), pad(m), pad(s)
rv, pv = gated_rms(v), np.abs(v).max()
m *= 0.5 * rv / gated_rms(m)
s *= 0.5 * rv / gated_rms(s, gate_db=-30)
if np.abs(s).max() > 0.7 * pv: s *= 0.7 * pv / np.abs(s).max()
print(f'voice  gated RMS {db(rv):6.1f} dBFS  peak {db(pv):6.1f}')
print(f'music  vs voice  {db(gated_rms(m)) - db(rv):+5.1f} dB')
print(f'sfx    vs voice  {db(gated_rms(s, -30)) - db(rv):+5.1f} dB  (peak {db(np.abs(s).max()) - db(pv):+5.1f} dB vs voice peak)')
mix = v + m + s
mix /= max(1.0, np.abs(mix).max() / 0.98)  # one linear gain only if it would clip
st = np.repeat(mix[:, None], 2, 1)
with wave.open('mix_raw.wav', 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype('<i2').tobytes())
print('mix_raw.wav', N / SR, 's')
