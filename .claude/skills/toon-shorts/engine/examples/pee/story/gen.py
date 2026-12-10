import json, sys, urllib.request, concurrent.futures as cf, os
K = open(sys.argv[1]).read().strip()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = {
 "sniff": ("cartoon long sniff, inhaling deeply through the nose", 1.0),
 "sparkle": ("magic twinkle sparkle chime", 0.7),
 "whoosh": ("soft fast whoosh transition", 0.6),
 "street": ("ancient market street ambience, crowd murmur, distant birds, footsteps on stone", 8.0),
 "clay": ("clay pot set down on a stone floor", 0.6),
 "slosh": ("liquid sloshing in a big stone tub, bubbling", 3.0),
 "splash": ("bare feet stomping into a tub of liquid, wet slosh splash", 0.8),
 "squelch": ("wet leather slapped and squeezed, squishy", 1.0),
 "cart": ("wooden cart wheels rolling on cobblestones and stopping", 2.0),
 "gag": ("man gagging, comic retch", 0.8),
 "cheer": ("small crowd cheering and clapping outdoors", 2.5),
 "creak": ("old wooden chest lid creaking open", 1.0),
 "flies": ("flies buzzing around", 2.5),
 "clink": ("a few coins dropped and clinking", 0.8),
 "pour": ("pouring lots of gold coins into a wooden chest", 2.0),
 "ew": ("cartoon man disgusted groan", 0.8),
 "shake": ("quick cartoon head shake whoosh", 0.5),
 "ding": ("single bright gold coin ting with shimmer", 0.8),
 "paris": ("Paris street ambience, faint accordion, cafe chatter", 4.0),
 "question": ("cartoon confused boing", 0.7),
 "italy": ("Italian street ambience, scooter passing by, chatter", 2.0),
 "masons": ("stone masons chiseling and hammering at a construction site", 3.0),
 "rimshot": ("comedy drum rimshot", 1.0),
}
def go(k):
    t, d = S[k]
    r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": t, "duration_seconds": d, "prompt_influence": 0.5}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open(f"{k}.mp3", "wb").write(urllib.request.urlopen(r).read()); return k
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(go, S)))
r = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps({"prompt": "Playful comedic ancient Roman music, plucked lyre and harp, light hand percussion and frame drum, sneaky pizzicato, soft and gentle, steady tempo, no vocals", "music_length_ms": 55000}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
open("music.mp3", "wb").write(urllib.request.urlopen(r).read()); print("music ok")
