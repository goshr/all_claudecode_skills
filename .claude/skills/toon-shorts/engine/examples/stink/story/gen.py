import json, sys, urllib.request, concurrent.futures as cf, os
K = open(sys.argv[1]).read().strip()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = {
 "sludge": ("thick sewage river bubbling and gurgling slowly, flies buzzing, summer heat", 10.0),
 "whoosh": ("fast cartoon whoosh transition", 0.6),
 "gush": ("sewage gushing out of a brick pipe and splashing into a river", 3.0),
 "pop": ("single wet mud bubble popping", 0.5),
 "cicada": ("hot summer afternoon, cicadas and distant city, heat haze", 6.0),
 "gust": ("warm wind gust whoosh carrying a smell", 1.5),
 "groan": ("small crowd of people groaning in disgust, ewww", 2.0),
 "steps": ("several people walking on a wooden bridge, footsteps", 4.0),
 "paper": ("papers rustling on a desk, quill writing", 2.0),
 "bucket": ("wet cloth dunked in a bucket and wrung out, dripping", 2.0),
 "door": ("heavy wooden door bursting open", 1.0),
 "run": ("several men running out on stone, coughing and gagging", 3.0),
 "sniff": ("person sniffing deeply through the nose", 0.8),
 "gasp": ("group of men gasping in panic", 1.5),
 "gavel": ("gavel bang then men cheering hear hear", 2.0),
 "dig": ("workers digging with shovels, pickaxe hitting stone, bricks clinking", 4.0),
 "scratch": ("comedic record scratch", 0.8),
 "clank": ("iron pump handle pulled off with a metal clank", 1.0),
 "swish": ("butterfly nets swishing through the air, running footsteps on cobbles", 2.5),
 "river": ("clean calm river flowing gently, birds singing", 6.0),
 "chime": ("soft magical sparkle chime", 1.5),
 "crowd": ("happy town crowd chatter on a sunny day, distant laughter", 5.0),
}
def go(k):
    t, d = S[k]
    r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": t, "duration_seconds": d, "prompt_influence": 0.5}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    open(f"{k}.mp3", "wb").write(urllib.request.urlopen(r).read()); return k
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(go, S)))
r = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps({"prompt": "Victorian comedic storybook orchestral underscore, pizzicato strings, bassoon and clarinet, playful and sneaky at first, a bit frantic in the middle, then warm and triumphant at the end, no vocals", "music_length_ms": 67000}).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
open("music.mp3", "wb").write(urllib.request.urlopen(r).read()); print("music ok")
