"""Record the narration with ElevenLabs and make word timings.
python voice.py --ws <ws> --slug <slug> [--speed 1.2] [--voice <voice_id>]
reads  <ws>/<slug>/voice/narration.txt
writes <ws>/<slug>/voice/{voice_raw.mp3, voice.wav (long pauses trimmed, 48 kHz mono), scribe.json, words.json}
       and copies voice.wav + words.json to <project>/public/<slug>/ when that folder exists.
Prints duration and words/second. Target: 50-60 s and 3.5-4.1 words/s."""
import argparse, base64, json, os, shutil, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--speed", type=float, default=None)
ap.add_argument("--voice", default=None)
ap.add_argument("--no-tts", action="store_true", help="re-run only the trim + word timing on the existing voice_raw.mp3")
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
V = dict(c["voice"])
if a.speed:
    V["speed"] = a.speed
if a.voice:
    V["id"] = a.voice
K = api_key(ws)
if not K:
    raise SystemExit("No ElevenLabs key: set ELEVENLABS_API_KEY or write it to <ws>/.toon-shorts/key.txt")
vd = os.path.join(ws, a.slug, "voice")
text = open(os.path.join(vd, "narration.txt"), encoding="utf-8").read().strip()
raw, wav = os.path.join(vd, "voice_raw.mp3"), os.path.join(vd, "voice.wav")

if not a.no_tts:
    body = json.dumps({"text": text, "model_id": V["model"], "voice_settings": {"stability": V["stability"], "similarity_boost": V["similarity"],
                       "style": V["style"], "use_speaker_boost": True, "speed": V["speed"]}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V['id']}/with-timestamps?output_format=mp3_44100_192",
                                 data=body, headers={"xi-api-key": K, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        open(raw, "wb").write(base64.b64decode(json.load(r)["audio_base64"]))

ffmpeg(["-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.22:"
        "stop_silence=0.14:stop_threshold=-45dB", "-ar", "48000", "-ac", "1", wav])

hdr = os.path.join(private_dir(ws), f"xi_hdr_{os.getpid()}.txt")
open(hdr, "w", encoding="utf-8").write("xi-api-key: " + K + "\n")
try:
    out = subprocess.run(["curl", "-s", "-H", "@" + hdr, "-F", "model_id=scribe_v1", "-F", "timestamps_granularity=word",
                          "-F", f"file=@{wav}", "https://api.elevenlabs.io/v1/speech-to-text"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
finally:
    os.remove(hdr)
open(os.path.join(vd, "scribe.json"), "w", encoding="utf-8").write(out)
try:
    data = json.loads(out)
    words = [{"w": x["text"], "s": round(x["start"], 2), "e": round(x["end"], 2)} for x in data["words"] if x.get("type") == "word"]
except Exception:
    raise SystemExit("speech-to-text failed: " + out[:300])
json.dump(words, open(os.path.join(vd, "words.json"), "w", encoding="utf-8"))

pub = os.path.join(project_dir(ws, c), "public", a.slug)
if os.path.isdir(pub):
    shutil.copy(wav, pub)
    shutil.copy(os.path.join(vd, "words.json"), pub)
d = duration(wav)
rate = len(words) / d if d else 0
print(f"voice {d:.1f} s, {len(words)} words, {rate:.2f} words/s, last word ends {words[-1]['e'] if words else 0:.2f} s")
if d > 60.5:
    print("WARN: longer than 60 s -> cut 10-25 words from narration.txt and run again")
if d < 48:
    print("WARN: shorter than 48 s -> add a beat or slow down (--speed 1.1)")
if not 3.4 <= rate <= 4.2:
    print("WARN: speaking rate outside 3.4-4.2 words/s")
