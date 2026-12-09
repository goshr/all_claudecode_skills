"""Audio mix: owner's voice + repo b-audio-library SFX + 'Decisions' (Kevin MacLeod, CC-BY 4.0) ducked under the voice."""
import subprocess, numpy as np
from scipy.ndimage import uniform_filter1d
LIB = '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos/assets/b-audio-library/audio/'
SR = 48000; END = 54.7
def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
N = int(END * SR); out = np.zeros(N, np.float32)
voice = load('voice.wav')[:N]; voice *= .89 / (np.abs(voice).max() + 1e-9)
out[:len(voice)] += voice
env = uniform_filter1d((np.abs(np.pad(voice, (0, N - len(voice)))) > .03).astype(np.float32), int(.3 * SR))
mus = load(LIB + 'music/bgm-decisions.mp3')[:N]; mus = np.pad(mus, (0, N - len(mus)))
gain = .16 - .08 * np.clip(env * 3, 0, 1)
fade = np.ones(N); fi = int(.6 * SR); fo = int(2.0 * SR); fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
out += mus * gain * fade
def sfx(t, f, g=.4):
    s = load(LIB + f) * g; i = int(t * SR); s = s[:N - i]; out[i:i + len(s)] += s
def loop(t0, t1, f, g=.15):
    s = load(LIB + f); n = int((t1 - t0) * SR); s = np.tile(s, n // len(s) + 1)[:n] * g
    r = int(.3 * SR); s[:r] *= np.linspace(0, 1, r); s[-r:] *= np.linspace(1, 0, r)
    out[int(t0 * SR):int(t0 * SR) + n] += s
W = 'rubberduck-water-40/'; K = 'kenney-impact/'; A = 'kresiek-amb-outside/amb_outdoor1_loop.ogg'; S = 'artisticdude-swishes/'
loop(0, 3.5, A, .10); loop(0, 3.5, W + 'loop_water_01.ogg', .08)          # cold wind + lapping water
loop(3.5, 6.4, W + 'loop_bubbles_1.ogg', .14); sfx(5.68, K + 'impactBell_heavy_002.ogg', .22)
sfx(7.35, W + 'slime_04.ogg', .35)                                          # wet jaw open
sfx(8.6, S + 'swish-7.wav', .35)
for k in range(12): sfx(9.0 + k * .28, K + 'footstep_snow_00%d.ogg' % (k % 5), .2)
sfx(12.98, K + 'impactMetal_heavy_002.ogg', .6)                             # rifle shot
sfx(14.25, S + 'swish-4.wav', .3)
sfx(14.86, W + 'splash_09.ogg', .5); sfx(14.95, K + 'impactGeneric_light_002.ogg', .4)
for k in range(5): sfx(16.4 + k * .3, K + 'footstep_snow_00%d.ogg' % k, .25)
sfx(18.45, W + 'splash_04.ogg', .35)
for tc in (19.34, 20.14): sfx(tc, K + 'impactBell_heavy_000.ogg', .2)
sfx(21.48, K + 'impactMetal_heavy_004.ogg', .4)
sfx(23.35, S + 'swish-9.wav', .3)
loop(26.1, 31.55, W + 'loop_water_02.ogg', .07); loop(26.1, 31.55, A, .05)
sfx(29.6, S + 'swish-2.wav', .25)
sfx(33.08, W + 'splash_12.ogg', .6); sfx(33.1, K + 'impactMetal_heavy_000.ogg', .35)
loop(33.3, 42.45, W + 'loop_bubbles_02.ogg', .12)
sfx(40.78, W + 'bubble_03.ogg', .4)
sfx(42.45, 'looneybits-engine-start/generic_car_startengine.wav', .3); loop(42.9, 44.0, W + 'loop_water_03.ogg', .14)
sfx(44.72, K + 'impactBell_heavy_004.ogg', .18)
loop(45.85, 52.45, W + 'loop_bubbles_1.ogg', .06)
sfx(50.92, K + 'impactBell_heavy_001.ogg', .25)
sfx(52.5, S + 'swish-5.wav', .3)
pk = np.abs(out).max()
if pk > .97: out *= .97 / pk
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', 'qc/mix.wav'], input=out.tobytes(), check=True)
print('mix ok', pk)
