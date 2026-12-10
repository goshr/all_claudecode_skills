import json, sys, urllib.request, concurrent.futures as cf, os
K = open(sys.argv[1]).read().strip()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = {
 "trowel": ("bricklayer trowel scraping mortar and setting bricks", 2.5),
 "whoosh": ("soft fast whoosh transition", 0.6),
 "street": ("quiet old town street ambience, birds, distant horse cart", 8.0),
 "coins": ("small pile of gold coins clinking", 1.0),
 "steps": ("slow footsteps on cobblestones", 3.0),
 "tick": ("pencil quickly ticking a mark on paper", 0.5),
 "wink": ("cartoon twinkle wink sound", 0.8),
 "room": ("dark quiet room, candle flicker, slow water drip", 6.0),
 "cough": ("person coughing twice indoors", 1.2),
 "paper": ("paper rustle", 0.8),
 "gulp": ("nervous cartoon gulp", 0.7),
 "coughs": ("several people coughing outside", 2.0),
 "cheer": ("town crowd cheering and clapping", 3.0),
 "hammer": ("hammer striking bricks", 0.6),
 "crumble": ("bricks breaking and falling onto cobbles", 1.5),
 "chatter": ("tourists chatting and laughing on a sunny street", 5.0),
 "shutter": ("camera shutter click", 0.5),
}
def go(k):
    t, d = S[k]
    r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": t, "duration_seconds": d, "prompt_influence": 0.5}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open(f"{k}.mp3", "wb").write(urllib.request.urlopen(r).read()); return k
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(go, S)))
r = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps({"prompt": "Light whimsical Georgian era chamber music, harpsichord and pizzicato strings, playful and comedic, gentle and soft, steady tempo, no vocals", "music_length_ms": 57000}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
open("music.mp3", "wb").write(urllib.request.urlopen(r).read()); print("music ok")
