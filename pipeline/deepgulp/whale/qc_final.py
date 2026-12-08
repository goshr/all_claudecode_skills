"""Final QC of a finished film. python3 qc_final.py final.mp4 [voice.mp3]
Checks: specs, loudness, that the narrator is really in the mix, and voice-to-video sync at 3 points."""
import sys, subprocess, json, numpy as np
f = sys.argv[1]; v = sys.argv[2] if len(sys.argv) > 2 else "voice.mp3"
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration,size",
                               "-of", "json", f], capture_output=True, text=True).stdout)
print("streams", [(s["codec_type"], s.get("width"), s.get("height"), s.get("r_frame_rate")) for s in p["streams"]])
print("duration %.1fs  size %.0f MB" % (float(p["format"]["duration"]), int(p["format"]["size"]) / 1e6))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
print("loudness", [l.strip() for l in r.splitlines() if l.strip().startswith("I:")][-1])
def load(x, ss, d=30, sr=8000):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", x, "-ss", str(ss), "-t", str(d), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.abs(np.frombuffer(b, np.float32))
env = lambda x: np.convolve(x, np.ones(80) / 80, "same")[::80]          # 10 ms envelope
dur = float(p["format"]["duration"])
for ss in (30, dur / 2, dur - 60):
    a = env(load(v, ss)); b = env(load(f, ss)); n = min(len(a), len(b)); a = a[:n] - a[:n].mean(); b = b[:n] - b[:n].mean()
    c = [np.dot(a[max(0, l):n + min(0, l)], b[max(0, -l):n - max(0, l)]) for l in range(-30, 31)]
    corr = max(c) / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9)
    print("at %4.0fs: offset %+d ms, voice match %.3f %s" % (ss, (int(np.argmax(c)) - 30) * 10, corr, "OK" if corr > .8 else "VOICE MISSING OR WRONG"))
