# ElevenLabs SFX + music for "Why Hanoi Had Rats With No Tails" (key file path as argv[1]; never printed)
import json, sys, urllib.request, concurrent.futures as cf, os
K = open(sys.argv[1]).read().strip()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = {
 "squeak": ("single cartoon rat squeak", 0.6),
 "squeaks": ("many rats squeaking together, cartoon", 1.5),
 "scurry": ("lots of small rat feet scurrying fast on stone", 2.5),
 "coin": ("single gold coin clink on a wooden table", 0.6),
 "sparkle": ("cartoon sparkle twinkle", 0.6),
 "whoosh": ("soft fast whoosh transition", 0.6),
 "street": ("old 1900s Asian market street ambience, distant chatter, a bicycle bell, birds", 8.0),
 "dig": ("shovel digging into earth and bricks clinking, construction", 2.0),
 "sewer": ("dark brick tunnel ambience, slow water drips and echo", 6.0),
 "sneeze": ("tiny cartoon squeaky sneeze", 0.6),
 "gasp": ("woman gasps in shock", 0.7),
 "manhole": ("heavy iron manhole cover scraping on stone", 1.2),
 "thwack": ("wooden stick hitting stone floor, cartoon thwack", 0.5),
 "cheer": ("small town crowd cheering and clapping", 2.5),
 "eww": ("man says eww in disgust, comedic", 0.8),
 "snip": ("scissors snip, single sharp cut", 0.5),
 "pop": ("cartoon bubble pop", 0.5),
 "whistle": ("man whistling a short happy tune", 1.6),
 "stamp": ("rubber stamp thump on paper on a desk", 0.5),
 "chatter": ("crowd of people chatting while queueing", 3.0),
 "match": ("match strike and ignite", 0.8),
 "fire": ("house fire crackling flames", 3.5),
 "slam": ("heavy book slammed shut on a wooden desk", 0.6),
 "chalk": ("chalk writing on a blackboard", 1.5),
}
def go(k):
    if os.path.exists(f"{k}.mp3"): return k
    t, d = S[k]
    r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": t, "duration_seconds": d, "prompt_influence": 0.5}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open(f"{k}.mp3", "wb").write(urllib.request.urlopen(r).read()); return k
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(go, S)))
if not os.path.exists("music.mp3"):
    r = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps({"prompt": "Light comedic early 1900s French cafe music, accordion and plucked strings with a sneaky pizzicato feel, playful, soft and gentle, steady tempo, no vocals", "music_length_ms": 59000}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open("music.mp3", "wb").write(urllib.request.urlopen(r).read()); print("music ok")
