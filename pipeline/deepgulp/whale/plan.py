"""MASTER SHOT PLAN - Why Nothing in the Ocean Wants to Fight a Sperm Whale (16:09).
Each shot starts on the exact spoken word of its anchor phrase (script spelling).
Fields: anchor | name | background | visual + animation | characters | camera | sound | transition"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from realism.wordalign import WordTiming

CAST = {
    "YOU":     "The viewer in the boat: stick figure, cream face, coral hoodie, life vest. Curious, then awed.",
    "WHALE":   "Adult male sperm whale: block head, wrinkled grey skin, squid scars, small eye. Calm, powerful.",
    "FAMILY":  "Female sperm whales (smaller, no scars on head) and two calves.",
    "ORCAS":   "Killer whales: black and white, tall dorsal fins.",
    "CREW":    "Essex whalemen 1820: captain (cap, dark coat), mate, sailors (striped shirts, knit caps).",
    "SCIENTIST": "Modern researcher with headphones and laptop (generic, no likeness).",
}

S = [
# ---- ACT 1: the knock (hook)
("Picture this", "boat alone", "Open Pacific, deep purple-blue sea, empty horizon", "Tiny boat alone in a vast sea; slow push-in", "YOU (calm)", "wide push", "waves, wind", "fade"),
("The water around you", "deep below", "Look over the gunwale into deep water", "Boat side, water darkening to purple below", "YOU (looks down)", "tilt down", "lapping", "cut"),
("Then, about fifty meters away", "sea breaks", "Sea at eye level", "Sea bulges, grey back rises out of the water", "-", "static then push", "deep whoosh, water", "cut"),
("A cloud of spray", "the blow", "Surface, whale back", "Bushy blow angled to the left; roar", "-", "close", "blow roar", "cut"),
("It's a sperm whale", "reveal", "Surface + underwater split", "Split view: whale under the surface, boat nearby; label SPERM WHALE", "YOU (shock)", "pull out", "boom", "cut"),
("You don't see it look at you", "feel it", "Inside the boat", "Hero sits, hand on the hull", "YOU (worried)", "close", "silence", "cut"),
("A dull knocking starts", "tock tock", "Boat floor", "Rings pulse from the floor on each 'tock'; floor shakes slightly", "YOU (shock)", "close", "3 knocks", "cut"),
("That's the whale, looking at you with sound", "sonar look", "Underwater cross-section", "Whale below the boat; sonar arcs hit the hull and echo back", "-", "slow pan", "click train", "cut"),
("Here's the thing you need to know", "three tricks", "HUD", "Title: 'THREE WAYS TO SURVIVE'", "-", "static", "data", "cut"),
("Be fast.", "fast", "HUD", "Sailfish streak icon", "-", "static", "whoosh", "cut"),
("Be armored.", "armor", "HUD", "Turtle shell icon", "-", "static", "thud", "cut"),
("Or hide.", "hide", "HUD", "Octopus fading into rock", "-", "static", "shimmer", "cut"),
("The sperm whale skipped all three", "none of them", "Abyss", "Whale glides past three crossed icons", "-", "track", "x3 glitch", "cut"),
("It doesn't need to.", "fourth trick", "Black", "'TRICK #4 = ?' card", "-", "push", "riser", "cut"),
("You'll also know why", "tease ship", "Teaser panel", "Silhouette of a ship being rammed", "-", "push", "creak", "cut"),
("You'll see the only animal", "tease orca", "Teaser panel", "Orca fins circling, flower shape of whales", "-", "push", "whoosh", "cut"),
("And you'll find out why", "tease surface", "Teaser panel", "Boat hull above a whale at the surface", "-", "push", "low boom", "cut"),
("So let's go back to that knocking", "title", "Surface at dusk", "Title builds: WHY NOTHING WANTS TO FIGHT A SPERM WHALE", "-", "slow push", "boom", "fade"),
# ---- ACT 2: the head
("Start with the head.", "the head", "Underwater, side light", "Huge block head fills frame, eye blinks", "WHALE", "slow track", "underwater bed", "cut"),
("From your boat, the front", "block from boat", "Surface POV", "Front of the head like a grey wall at the surface", "YOU", "POV", "lapping", "cut"),
("The block is the head", "one third", "Blueprint", "Head bracket = 1/3 of body", "-", "static", "ticks", "cut"),
("A full grown bull", "size", "Deep water", "Whale vs bus wireframe; 16 m, 40+ t counters", "-", "pull out", "data", "cut"),
("so you're looking at a head five meters long", "5 m head", "Blueprint", "Dimension bar 5 m over the head", "-", "static", "tick", "cut"),
("Inside it is something no other animal has", "spermaceti", "Cutaway", "Head goes translucent; oil chamber glows amber", "-", "push", "chime", "cut"),
("Whalers called it spermaceti", "the name", "Journal card", "'SPERMACETI' written; oil drop", "-", "static", "pen", "cut"),
("For a long time, nobody understood", "theories", "Blueprint", "Float? Battering ram? icons with question marks", "-", "static", "pop x2", "cut"),
("That head is a speaker.", "speaker", "Blueprint", "Speaker cone appears inside the head", "-", "push", "boom", "cut"),
("Deep inside the nose", "sound path", "Blueprint cutaway", "Lips snap, pulse travels back through oil, bounces off skull, fires forward", "-", "track the pulse", "click", "cut"),
("That's the knocking you can feel", "loudest", "Boat from below", "Click wavefronts hit the hull", "-", "static", "click", "cut"),
("Measured in water", "230 dB", "HUD", "Counter to ~230 dB", "-", "static", "data", "cut"),
("Sound in water is measured", "different scale", "HUD", "Jet engine icon with 'different scale' note", "-", "static", "tick", "cut"),
("Compare it with this", "echo squid", "Black water", "Click fires; echo returns from a squid far away", "-", "pan", "click + echo", "cut"),
("It sees with sound.", "sonar image", "Sonar view", "Echo picture of the boat and the hero inside", "YOU (outline)", "static", "ping", "cut"),
("So, fast, armor, hiding.", "recap", "HUD", "Three icons crossed; an ear-eye icon lights", "-", "static", "tick", "cut"),
("And that matters, because of where it eats.", "where it eats", "Surface", "Whale breathing, back glistening", "-", "slow push", "blow", "cut"),
# ---- ACT 3: the dive
("The whale breathes for a few more minutes", "breathing", "Surface", "Slower blows", "YOU (watching)", "wide", "blows", "cut"),
("Then its back arches", "fluke up", "Surface", "Back arches, flukes rise and slide down", "-", "static", "water pour", "cut"),
("You'll see the tail for maybe three seconds", "gone", "Surface", "Foam ring, empty sea; clock", "YOU (alone)", "pull out", "quiet", "cut"),
("Where it's going, you can't follow", "the dive", "Water column", "Whale diving head-down; depth gauge rolls", "-", "follow down", "underwater", "cut"),
("The deepest dives anyone has reliably measured", "2,000 m", "Depth column", "Marker past 2,000 m", "-", "tilt", "tick", "cut"),
("At that depth, the ocean presses", "pressure", "Abyss", "Pressure arrows around whale; x200", "-", "static", "drone", "cut"),
("Your lungs would be crushed flat.", "your lungs", "HUD", "Human lungs crushed", "-", "static", "crunch", "cut"),
("So the whale crushes them first.", "folds", "Blueprint", "Ribs fold, lungs collapse inside the whale", "-", "push", "creak", "cut"),
("Its oxygen is somewhere else.", "myoglobin", "Macro", "Blood + dark muscle cells holding O2", "-", "zoom in", "chime", "cut"),
("It's like the whale is carrying its own air tank", "air tank", "Blueprint", "Tank outline overlays the body", "-", "static", "tick", "cut"),
("And that's how it can hunt", "one breath", "Abyss", "Timer to 45 min / 1 h+", "-", "static", "ticks", "cut"),
# ---- ACT 4: squid, beaks, ambergris
("What's down there worth all that effort?", "question", "Abyss", "Dark water, faint glints", "-", "push", "air", "cut"),
("Squid. Tonnes of squid.", "squid", "Abyss", "Squid swarm; '~1 TONNE A DAY'", "-", "pan", "swish", "cut"),
("When whalers cut sperm whales open", "beaks", "Old workshop table", "Pile of squid beaks", "-", "push", "clatter", "cut"),
("Some of them came from giant squid", "giant & colossal", "Blueprint", "Giant and colossal squid silhouettes with sizes", "-", "static", "chime", "cut"),
("And the whales carry the receipts", "scars", "Close on whale head", "Sucker scars, hook marks", "-", "macro", "tick", "cut"),
("Now, you've probably seen paintings", "paintings", "Old painting frame", "Classic whale vs squid painting", "-", "push", "creak", "cut"),
("Here's the honest part.", "never filmed", "Black", "Camera icon crossed: NEVER FILMED", "-", "static", "stamp", "cut"),
("Those undigested beaks lead", "gut", "Cutaway", "Beaks stuck in the gut get wrapped in wax", "-", "macro", "squelch", "cut"),
("It's called ambergris.", "ambergris", "Beach", "Grey stone on the sand; gold bars compare", "-", "push", "waves", "cut"),
("So the whale has no speed and no armor", "recap 2", "HUD", "Voice, dive, stomach icons", "-", "static", "ticks", "cut"),
("Which raises a question.", "top?", "Split", "Bottom: whale safe; Top: '?'", "-", "tilt up", "riser", "fade"),
# ---- ACT 5: family and codas
("Twenty minutes pass.", "waiting", "Boat, calm sea", "Clock spins, sea calm", "YOU (waiting)", "static", "lapping", "cut"),
("Then you hear it again.", "blows", "Horizon", "Several small blows", "YOU (looks up)", "pan", "blows", "cut"),
("A group of sperm whales is surfacing", "family", "Surface", "Females and calves at the surface", "FAMILY", "track", "blows", "cut"),
("When the adults dive", "one stays", "Surface", "Adults fluke down, one stays with calves", "FAMILY", "static", "water", "cut"),
("A baby sperm whale can't dive deep yet", "babysitter", "Surface + below", "Rotating guard highlight", "FAMILY", "static", "tick", "cut"),
("These families can stay together for decades", "decades", "Underwater", "Family swims together, years tick", "FAMILY", "track", "warm pad", "cut"),
("Not with random clicks", "codas", "HUD", "Coda waveform click-click-click-pause-click", "-", "static", "clicks", "cut"),
("Different families use different codas", "clans", "Ocean map", "Coloured clan regions", "-", "pan", "data", "cut"),
("This is where it gets strange.", "brain", "Blueprint", "Brain 8 kg vs human 1.4 kg", "-", "static", "boom", "cut"),
("And in the last few years", "research", "Lab", "Scientist with spectrogram, building blocks", "SCIENTIST (focused)", "push", "room", "cut"),
("Nobody knows yet what a sperm whale says", "conversation", "Underwater", "Family facing each other, click glyphs", "FAMILY", "slow push", "clicks", "cut"),
("So here's the fourth trick.", "each other", "Black", "TRICK #4: EACH OTHER", "-", "push", "boom", "fade"),
# ---- ACT 6: killer whales
("And that's what they need", "danger", "Dark water", "Shadows moving", "-", "push", "heartbeat", "cut"),
("The killer whale.", "orca", "Underwater", "Orca glides out of the dark", "ORCAS", "track", "whoosh", "cut"),
("On a November day", "1997", "Map card", "California coast, date 1997", "-", "static", "pen", "cut"),
("The sperm whales couldn't outrun them", "pursuit", "Underwater", "Orcas chasing sperm whales", "ORCAS, FAMILY", "track", "whoosh", "cut"),
("They swam into a circle", "marguerite", "Top-down sea", "Whales form a flower, heads in, tails out", "FAMILY", "crane down", "swell", "cut"),
("Scientists call it the marguerite.", "label", "Top-down", "Label MARGUERITE; calves in the middle", "-", "static", "chime", "cut"),
("That day, the killer whales were relentless.", "hours", "Top-down", "Orcas circling; clock hours", "ORCAS", "static", "rumble", "cut"),
("For most killer whales", "not worth it", "Underwater", "Orcas turn away", "ORCAS", "track", "whoosh", "fade"),
# ---- ACT 7: the Essex
("Which brings us back to the ship.", "rewind", "Rewind", "Sepia rewind", "-", "rewind", "tape", "white"),
("Let's go back to the twentieth", "1820", "Date card", "NOVEMBER 20, 1820", "-", "static", "pen", "cut"),
("A whaling ship called the Essex", "Essex", "Pacific, day", "Essex sailing; label", "-", "track", "waves, wood", "cut"),
("The crew is out in the small boats", "whaleboats", "Sea", "Whaleboats rowing, harpoon raised", "CREW (tense)", "wide", "oars", "cut"),
("Then one whale, a large male", "turns", "Surface", "Whale turns, lines up with the ship", "WHALE", "static", "boom", "cut"),
("It hits the Essex head first.", "impact", "Underwater/side", "Head strikes the hull", "WHALE", "shake", "impact", "cut"),
("The ship shudders", "deck", "Deck", "Men thrown off their feet", "CREW (shock)", "shake", "crash", "cut"),
("The whale passes under", "second hit", "Underwater", "Turns, charges again", "WHALE", "track", "impact", "cut"),
("Within minutes", "sinking", "Sea", "Essex sinking", "-", "static", "creak, water", "cut"),
("Twenty men escape", "survivors", "Sea", "Three boats; counter 20 -> 8", "CREW (sad)", "pull out", "wind", "cut"),
("Their story became the seed", "Moby Dick", "Desk", "Book 'MOBY-DICK' opens", "-", "push", "page", "cut"),
("Scientists still argue", "ramming", "Underwater", "Two males head-butting", "-", "static", "thud", "cut"),
("Others think the Essex", "rival sound", "Blueprint", "Ship sound vs whale sound waves", "-", "static", "tick", "cut"),
("What nobody disputes is this", "hunted", "Sea", "Harpoon line in whale", "-", "push", "boom", "fade"),
# ---- ACT 8: the question
("So, before I tell you how this ends", "quiz", "HUD", "QUESTION card", "-", "static", "pop", "cut"),
("You're back in your small boat.", "female", "Surface", "Boat; female whale 20 m away, clicking", "YOU (frozen)", "wide", "clicks", "cut"),
("What do you do?", "what", "Boat", "Hero thinks", "YOU (think)", "close", "heartbeat", "cut"),
("A. Start the engine", "A", "Card", "Option A", "-", "static", "pop", "cut"),
("B. Cut the engine", "B", "Card", "Option B", "-", "static", "pop", "cut"),
("C. Gun the engine", "C", "Card", "Option C", "-", "static", "pop", "cut"),
("Pick one before I tell you.", "pick", "Card", "A/B/C with countdown", "-", "static", "ticks", "cut"),
("The answer is B.", "answer", "Card", "B lights green; rules list", "-", "static", "ding", "cut"),
("Racing toward her", "A wrong", "Surface", "Boat races, family splits", "-", "track", "engine", "cut"),
("And option C", "C wrong", "Surface", "Engine roar, whales dive", "-", "static", "engine roar", "cut"),
("Engine off, hands still.", "let her", "Surface", "Female's eye beside the boat", "YOU (awe)", "close", "breath", "fade"),
# ---- ACT 9: the real danger
("Because, here's the strange part.", "strange", "Abyss", "Whale deep, calm", "-", "slow", "pad", "cut"),
("And it's safest down there.", "safe", "Abyss", "Whale glides in the dark", "-", "track", "pad", "cut"),
("The real danger is right here", "surface", "Surface", "Camera rises to the surface; boats", "-", "tilt up", "waves", "cut"),
("In two thousand and eight", "sleeping", "Underwater", "Whales hanging vertical, research boat drifts", "-", "slow push", "quiet", "cut"),
("They were asleep.", "asleep", "Underwater", "Close on still whales", "-", "static", "silence", "cut"),
("The boat drifted right in", "bump", "Underwater", "Hull bumps a whale; all wake and swim away", "-", "static", "thud, whoosh", "cut"),
("Now imagine that same sleeping whale", "cargo ship", "Surface", "Cargo ship approaching", "-", "track", "engine drone", "cut"),
("That's what kills sperm whales today.", "threats", "HUD", "Ship, net, plastic icons", "-", "static", "ticks", "cut"),
("In two thousand and eighteen", "Spain", "Map", "Spain pin, 29 kg", "-", "push", "data", "cut"),
("In twenty nineteen", "Scotland", "Map", "Scotland pin, ~100 kg", "-", "push", "data", "cut"),
("In the dark, a plastic bag", "bag vs squid", "Abyss", "Bag drifts like a squid", "-", "static", "pad", "cut"),
("And for centuries before that", "whaling", "Old sea", "Whaling ship, harpoon", "-", "track", "creak", "cut"),
("In the twentieth century alone", "factory ships", "Sea", "Factory ship; counter hundreds of thousands", "-", "static", "drone", "cut"),
("Commercial whaling was finally banned", "ban", "Globe", "1980s stamp; whales return as dots", "-", "orbit", "stamp", "cut"),
# ---- ACT 10: ending
("And there's one more thing we took", "the trick", "Abyss", "Whale clicking", "-", "slow", "click", "cut"),
("And the ocean we've made is loud.", "noise", "Cross-section", "Engines, sonar, seismic rings drown the clicks", "-", "pull out", "noise", "cut"),
("Every animal in the ocean survives with speed", "callback", "HUD", "Three tricks again", "-", "static", "tick", "cut"),
("It had the deep, its voice, and its family.", "three gifts", "HUD", "Deep / voice / family icons light", "-", "static", "chime", "cut"),
("Nothing down there wants to fight it.", "descent", "Abyss", "Whale descends into the dark", "-", "follow", "pad", "cut"),
("The only thing it has ever really had to fear", "hull", "Underwater", "Boat hull silhouette from below", "-", "tilt up", "drone", "cut"),
("So if you're ever sitting in a small boat", "turn it off", "Boat", "Hero turns the engine off; tock tock tock", "YOU (smile)", "close", "knocks", "cut"),
("It's just saying hello.", "hello", "Surface", "Whale eye beside the boat; fade out", "WHALE", "slow push", "breath", "fade"),
]


def build(out="scene_plan.md"):
    WT = WordTiming.load(Path(__file__).resolve().parent / "timing.json")
    times, after = [], 0.0
    for s in S:
        t = WT.word(s[0], after=after - .01); times.append(t); after = t + .05
    times[0] = 0.0
    D = WT.d["duration"]
    m = lambda x: f"{int(x // 60)}:{x % 60:05.2f}"
    lines = ["# Sperm whale - shot plan (audio-locked)", "", f"Voiceover {D:.1f} s | {len(S)} shots", "", "## Cast", ""] + \
            [f"- **{k}** - {v}" for k, v in CAST.items()] + ["",
            "| # | Time | Starts on | Background | Visual + animation | Characters | Camera | Sound | In |", "|---|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(S):
        t0 = times[i]; t1 = times[i + 1] if i + 1 < len(S) else D
        lines.append(f"| {i + 1} | {m(t0)}-{m(t1)} ({t1 - t0:.1f}s) | \"{s[0]}\" | {s[2]} | {s[3]} | {s[4]} | {s[5]} | {s[6]} | {s[7]} |")
    Path(out).write_text("\n".join(lines))
    return times


if __name__ == "__main__":
    t = build()
    d = [b - a for a, b in zip(t, t[1:])]
    print(len(S), "shots | max", round(max(d), 1), "| min", round(min(d), 1))
