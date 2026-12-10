# ElevenLabs SFX + music for "Australia Lost a War to Birds". usage: python gen.py <keyfile>
import json, sys, urllib.request, concurrent.futures as cf, os
K = open(sys.argv[1]).read().strip()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = {
 "wind": ("open outback wheat field ambience, light warm wind, distant magpies and birds", 8.0),
 "burst": ("old machine gun firing one short burst", 1.0),
 "gunlong": ("old machine gun firing rapidly, long burst", 2.0),
 "lost": ("sad trombone wah wah wah, comedic", 1.6),
 "boom": ("emu drumming low booming call", 1.0),
 "flock": ("flock of large birds scattering and running away fast, feet thumping on dirt", 2.5),
 "feet": ("fast heavy bird footsteps running on dry dirt", 2.0),
 "engine": ("old 1930s truck engine starting and revving up", 3.0),
 "drive": ("old truck driving fast on a bumpy dirt road, rattling metal", 5.0),
 "clunk": ("metal truck bouncing hard over a bump, clunk", 0.6),
 "whoosh": ("soft fast whoosh transition", 0.6),
 "knock": ("single soft wooden block knock", 0.5),
 "fly": ("housefly buzzing around close", 2.5),
 "smash": ("hammer smashing a wooden table, wood cracking and breaking", 1.2),
 "casings": ("brass bullet casings falling and tinkling onto a pile", 2.5),
 "pop": ("small cartoon pop", 0.5),
 "peck": ("birds pecking at grain, rustling wheat", 2.0),
 "gulp": ("nervous cartoon gulp", 0.7),
 "fanfare": ("short comedic triumphant brass fanfare sting", 2.5),
 "bugle": ("short military bugle call, slightly off key and comedic", 2.0),
 "depart": ("old truck driving away into the distance", 3.0),
}
def go(k):
    if os.path.exists(f"{k}.mp3"): return k
    t, d = S[k]
    r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": t, "duration_seconds": d, "prompt_influence": 0.5}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open(f"{k}.mp3", "wb").write(urllib.request.urlopen(r).read()); return k
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(go, S)))
if not os.path.exists("music.mp3"):
    r = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps({"prompt": "Playful comedic Australian outback folk tune, banjo, whistling and light percussion, quirky and bouncy, gentle and soft, steady tempo, no vocals", "music_length_ms": 57000}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open("music.mp3", "wb").write(urllib.request.urlopen(r).read()); print("music ok")
