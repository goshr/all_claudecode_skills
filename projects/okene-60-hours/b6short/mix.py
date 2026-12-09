"""Audio mix: owner's voice + repo b-audio-library SFX + 'Investigations' (Kevin MacLeod, CC-BY 4.0) low under voice."""
import subprocess, numpy as np
LIB = '/home/user/all_claudecode_skills/.claude/skills/directing-stickman-videos/assets/b-audio-library/audio/'
SR = 48000; END = 53.0
def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
N = int(END * SR); out = np.zeros(N, np.float32)
voice = load('voice.wav'); voice *= .89 / (np.abs(voice).max() + 1e-9)
# remove the line "The full story's on my channel." (48.25-49.80, cut in silence), short crossfade
a, b = int(48.25 * SR), int(49.80 * SR); xf = int(.03 * SR)
fade_ = np.linspace(1, 0, xf)
voice = np.concatenate([voice[:a - xf], voice[a - xf:a] * fade_ + voice[b - xf:b] * (1 - fade_), voice[b:]])
out[:len(voice)] += voice
from scipy.ndimage import uniform_filter1d
env = uniform_filter1d((np.abs(np.pad(voice, (0, N - len(voice)))) > .03).astype(np.float32), int(.3 * SR))
mus = load(LIB + 'music/bgm-investigations.mp3')[:N]; mus = np.pad(mus, (0, N - len(mus)))
gain = .16 - .08 * np.clip(env * 3, 0, 1)
fade = np.ones(N); fi = int(.6 * SR); fo = int(2.5 * SR); fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
out += mus * gain * fade
def sfx(t, f, g=.4):
    s = load(LIB + f) * g; i = int(t * SR); s = s[:N - i]; out[i:i + len(s)] += s
def loop(t0, t1, f, g=.15):
    s = load(LIB + f); n = int((t1 - t0) * SR); s = np.tile(s, n // len(s) + 1)[:n] * g
    r = int(.3 * SR); s[:r] *= np.linspace(0, 1, r); s[-r:] *= np.linspace(1, 0, r)
    out[int(t0 * SR):int(t0 * SR) + n] += s
W = 'rubberduck-water-40/'; K = 'kenney-impact/'
loop(0, 3.3, W + 'loop_bubbles_1.ogg', .18)
sfx(4.92, K + 'impactMetal_heavy_001.ogg', .55); sfx(4.95, W + 'splash_03.ogg', .35)
sfx(5.70, W + 'bubble_02.ogg', .4)
sfx(8.45, 'artisticdude-swishes/swish-7.wav', .4)
for tc in (12.40, 13.36, 14.20):
    sfx(tc - .1, 'kenney-rpg/doorClose_2.ogg', .35); sfx(tc + .05, 'owlish-home-202/Keys, Locks, Door/Key_Lock_Door_04.wav', .3)
for k in range(9): sfx(16.7 + k * .26, 'kenney-impact/footstep_wood_00%d.ogg' % (k % 5), .18)
sfx(19.85, 'kenney-rpg/creak1.ogg', .45); sfx(20.05, K + 'impactMetal_heavy_000.ogg', .5); sfx(20.4, W + 'splash_07.ogg', .45)
loop(20.8, 21.95, W + 'loop_bubbles_02.ogg', .2)
loop(21.95, 30.3, W + 'loop_water_02.ogg', .07)
for k in range(3): sfx(22.6 + k * .28, 'kenney-interface/click_002.ogg', .35)
sfx(23.65, 'kenney-rpg/doorOpen_1.ogg', .35)
sfx(27.15, 'artisticdude-swishes/swish-9.wav', .35)
sfx(30.5, W + 'splash_02.ogg', .25); sfx(31.76, K + 'impactGlass_light_001.ogg', .4)
loop(34.3, 37.7, W + 'loop_bubbles_1.ogg', .06)
for tc in (37.86, 38.76, 39.38): sfx(tc, K + 'impactBell_heavy_000.ogg', .22)
sfx(43.1, 'artisticdude-swishes/swish-3.wav', .3); sfx(43.3, W + 'bubble_01.ogg', .35)
sfx(47.26, K + 'impactMetal_heavy_003.ogg', .5); sfx(47.28, W + 'splash_05.ogg', .35)
sfx(48.37, 'artisticdude-swishes/swish-1.wav', .35); sfx(50.70, 'artisticdude-swishes/swish-5.wav', .35)
pk = np.abs(out).max()
if pk > .97: out *= .97 / pk
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', 'qc/mix.wav'], input=out.tobytes(), check=True)
print('mix ok', pk)
