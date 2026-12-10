"""Voice-first mix (the user's rule: "background kam, voice saaf sunai de").
python mix.py --ws <ws> --slug <slug> [--end <seconds>]
inputs : <ws>/<slug>/voice/voice.wav, <ws>/<slug>/audio/music.mp3 (optional), <ws>/<slug>/audio/cues.txt + <name>.mp3 files
cues.txt lines:  <name> <time_s> <volume 0-1, relative inside the SFX stem>      (# comments allowed)
Every stem is MEASURED and set relative to the voice, then one gain brings the mix to -14 LUFS:
  voice -16 LUFS | music 20 LU under the voice + sidechain duck while words are spoken | SFX stem 18 LU under the voice.
Never use fixed volume factors: an earlier video had music louder than the voice."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--end", type=float, default=None)
ap.add_argument("--music-under", type=float, default=20.0)
ap.add_argument("--sfx-under", type=float, default=18.0)
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
ad = os.path.join(ws, a.slug, "audio")
voice = os.path.join(ws, a.slug, "voice", "voice.wav")
END = a.end or total_frames(project_dir(ws, c), a.slug) / 30.0
P = lambda n: os.path.join(ad, n)  # noqa

ffmpeg(["-i", voice, "-af", f"apad=pad_dur=5,atrim=0:{END}", "-ar", "48000", "-ac", "2", P("v.wav")])
has_music = os.path.exists(P("music.mp3"))
if has_music:
    ffmpeg(["-stream_loop", "-1", "-i", P("music.mp3"), "-af", f"atrim=0:{END},afade=t=in:d=0.3,afade=t=out:st={END - 1.5}:d=1.5",
            "-ar", "48000", "-ac", "2", P("m.wav")])
cues = []
cf_ = P("cues.txt")
if os.path.exists(cf_):
    for line in open(cf_, encoding="utf-8"):
        p = line.split()
        if len(p) >= 2 and not p[0].startswith("#"):
            if not os.path.exists(P(p[0] + ".mp3")):
                print(f"WARN: cue '{p[0]}' has no {p[0]}.mp3 - skipped")
                continue
            cues.append((p[0], float(p[1]), float(p[2]) if len(p) > 2 else 1.0))
inp, fc, lab = [], [], []
for i, (n, st, vol) in enumerate(cues):
    inp += ["-i", P(n + ".mp3")]
    ms = int(max(0, st) * 1000)
    fc.append(f"[{i}:a]volume={vol:.3f},adelay={ms}|{ms},aformat=channel_layouts=stereo:sample_rates=48000[s{i}]")
    lab.append(f"[s{i}]")
fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{END}[z]")
lab.append("[z]")
fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=longest,atrim=0:{END}[o]")
ffmpeg([*inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", P("s.wav")])

lv = lufs(P("v.wav"))
ls = lufs(P("s.wav")) if cues else -70
gv = -16 - lv
gs = (-16 - a.sfx_under) - ls if cues else -60
if has_music:
    lm = lufs(P("m.wav"))
    gm = (-16 - a.music_under) - lm
    graph = (f"[0:a]volume={gv}dB,asplit=2[v][k];[1:a]volume={gm}dB[m0];[m0][k]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=300[m];"
             f"[2:a]volume={gs}dB[s];[v][m][s]amix=inputs=3:normalize=0:duration=first[o]")
    ins = ["-i", P("v.wav"), "-i", P("m.wav"), "-i", P("s.wav")]
else:
    lm, gm = -70, 0
    graph = f"[0:a]volume={gv}dB[v];[1:a]volume={gs}dB[s];[v][s]amix=inputs=2:normalize=0:duration=first[o]"
    ins = ["-i", P("v.wav"), "-i", P("s.wav")]
print(f"measured voice {lv:.1f} music {lm:.1f} sfx {ls:.1f} LUFS -> gains {gv:+.1f} {gm:+.1f} {gs:+.1f} dB")
ffmpeg([*ins, "-filter_complex", graph, "-map", "[o]", "-ar", "48000", P("pre.wav")])
lp = lufs(P("pre.wav"))
ffmpeg(["-i", P("pre.wav"), "-af", f"volume={-14 - lp}dB,alimiter=limit=0.89:level=false", "-ar", "48000", "-c:a", "pcm_s16le", P("mix.wav")])
print(f"mix.wav {lufs(P('mix.wav')):.1f} LUFS, {END:.2f} s  ->  {P('mix.wav')}")
