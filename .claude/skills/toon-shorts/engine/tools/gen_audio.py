"""Generate sound effects + music with ElevenLabs from <ws>/<slug>/audio/sfx.json.
python gen_audio.py --ws <ws> --slug <slug> [--force]
sfx.json:
{
  "sfx":   {"whoosh": ["soft fast whoosh transition", 0.6], "coins": ["small pile of gold coins clinking", 1.0]},
  "music": {"prompt": "playful comedic ... soft, steady tempo, no vocals", "seconds": 58}
}
Writes <name>.mp3 per effect and music.mp3. Existing files are kept unless --force. Durations are clamped to 0.5-22 s."""
import argparse, concurrent.futures as cf, json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--force", action="store_true")
a = ap.parse_args()
ws = ws_of(a.ws)
K = api_key(ws)
if not K:
    raise SystemExit("No ElevenLabs key")
ad = os.path.join(ws, a.slug, "audio")
spec = json.load(open(os.path.join(ad, "sfx.json"), encoding="utf-8"))


def post(url, body, out):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                open(out, "wb").write(r.read())
            return True
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503) and attempt < 2:
                continue
            print(f"  FAILED {os.path.basename(out)}: HTTP {e.code} {msg!r}")
            return False
        except Exception as e:  # network hiccup
            if attempt == 2:
                print(f"  FAILED {os.path.basename(out)}: {e}")
                return False


def sfx(item):
    name, (prompt, dur) = item
    out = os.path.join(ad, f"{name}.mp3")
    if os.path.exists(out) and not a.force:
        return name, "kept"
    d = max(0.5, min(22.0, float(dur)))
    return name, "ok" if post("https://api.elevenlabs.io/v1/sound-generation",
                              {"text": prompt, "duration_seconds": d, "prompt_influence": 0.5}, out) else "FAILED"


with cf.ThreadPoolExecutor(4) as ex:
    for name, st in ex.map(sfx, spec.get("sfx", {}).items()):
        print(f"  sfx {name}: {st}")
m = spec.get("music")
if m:
    out = os.path.join(ad, "music.mp3")
    if os.path.exists(out) and not a.force:
        print("  music: kept")
    else:
        ms = int(max(10, min(300, float(m.get("seconds", 60)))) * 1000)
        print("  music:", "ok" if post("https://api.elevenlabs.io/v1/music", {"prompt": m["prompt"], "music_length_ms": ms}, out) else "FAILED")
