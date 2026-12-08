"""MASTER SHOT PLAN - What Eats a Dead Whale? (whale fall, 9:45).
Each shot starts on the exact spoken word of its anchor phrase (script spelling).
Fields: anchor | name | background | visual + animation | characters | camera | sound | transition"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from realism.wordalign import WordTiming

CAST = {
    "WHALE":   "Dead baleen whale (rorqual): grey back, pale grooved throat, lying on its side on dark mud.",
    "SKELETON":"The same whale as bones: long arched skull, two jaw bones, spine, ribs; later red fuzz, white mats, clams.",
    "OSEDAX":  "Bone-eating worm: red feathery plumes on a pale trunk, green roots inside the bone.",
    "ROV":     "Robot sub: yellow float block, open frame, lamps, camera, arm, tether.",
    "SCIENTISTS": "Three stick researchers, each distinct (teal top + long hair; yellow top; purple top + bun).",
    "SWEDES":  "Two Swedish researchers in a small boat (red jacket + cap; yellow jacket, fair hair).",
}

def R(anchor, name, bg, vis, sound="", trans="cut"):
    return (anchor, name, bg, vis, "-", "smooth move", sound, trans)

S = [
# ---- HOOK + COLD OPEN
R("You'd think sharks", "sharks circle", "Mid water", "Sharks circle a sinking whale, then fade", "underwater", "fade"),
R("But the last thing that eats it", "3 km down", "Water column", "Depth counter spins to 3,000 m, carcass dropping", "whoosh"),
R("has no mouth", "no mouth", "Black", "Mystery silhouette of a plume; big X over a mouth icon", "boom"),
R("And until 2002", "nobody saw", "Black", "2002 types on, question mark", "tick"),
R("That February", "ROV dives", "Abyss", "ROV descends with lamps, Monterey Canyon map inset", "sonar"),
R("Its lights swept across the mud", "skeleton found", "Floor", "Lamp pool sweeps and lands on gray whale skeleton", "drone"),
R("The bones looked furry", "furry bones", "Floor close", "Close on bones with fuzz", ""),
R("Red.", "red", "Floor close", "Fuzz turns red", "pop"),
R("And the fur was moving", "moving", "Floor macro", "Plumes sway", "riser"),
R("That fur was an animal", "title card", "Black", "TITLE: WHAT EATS A DEAD WHALE?", "boom"),
R("By the end of this video", "promise 1", "HUD", "Promise card 1: worm eating bone, no mouth", "pop"),
R("Why its males live inside", "promise 2", "HUD", "Promise card 2: tiny males in a tube", "pop"),
R("Why a team in Sweden", "promise 3", "HUD", "Promise card 3: boat sinking a whale", "pop"),
R("And why some of the animals", "promise 4", "HUD", "Promise card 4: silhouettes fading away", "pop"),
R("To get there", "follow down", "Surface", "Dead whale floating at the surface", "surface"),
# ---- THE FALL
R("Most whales don't wash up", "not the beach", "Beach vs sea", "Beach with a cross, open sea with a check", ""),
R("They die out at sea", "sinking", "Water column", "Carcass tilts and sinks, depth counter", "whoosh"),
R("And when one hits the bottom", "lands", "Floor", "Carcass lands, silt cloud", "impact"),
R("Picture the deep sea floor", "deep floor", "Floor dark", "Empty dark mud floor", "drone"),
R("No sunlight, ever", "no sun", "Column", "Sun icon fades with depth", ""),
R("Nothing grows", "nothing grows", "Floor", "Plant icon crossed out", ""),
R("Almost all the food down here", "marine snow", "Column", "Marine snow drifting down", ""),
R("It's slow, it's poor", "never enough", "Floor", "Thin snow on mud, meter near empty", ""),
R("Animals down here can wait weeks", "waiting", "Floor", "Grenadier waiting, calendar pages", ""),
R("Now drop a forty ton whale", "drop it", "Column", "Huge whale falls into frame, 40 TONS", "boom"),
R("A whale that size holds", "2 tonnes carbon", "HUD", "Whale outline filling with carbon dots, 2 TONNES", "data"),
R("Scientists worked out", "2000 years", "Manim chart", "Bar chart: one year vs the day it lands (Manim insert)", "riser"),
R("Two thousand years of dinner", "dinner", "Floor", "Carcass glowing, food pulse ring", ""),
R("And down here, that doesn't go unnoticed", "noticed", "Floor dark", "Eyes open in the dark around the carcass", "heartbeat"),
R("From this point on", "three shifts", "HUD", "Three shift cards", "pop"),
R("And every shift is stranger", "stranger", "HUD", "Cards flicker, question marks", ""),
# ---- SHIFT 1
R("Shift one starts fast", "shift 1 card", "Black", "SHIFT 1 card: THE SCAVENGERS", "boom"),
R("In October 2019", "Nautilus", "Surface", "Research ship Nautilus on the sea, map pin off California", "surface"),
R("It was the last dive", "last dive", "Ship deck control room", "Screens, LAST DIVE label", ""),
R("More than three thousand two hundred", "ROV finds", "Abyss", "ROV descends, depth 3,200 m, lamp finds something pale", "sonar"),
R("A dead baleen whale", "5 m whale", "Floor", "Small baleen whale carcass, 5 m scale bar", ""),
R("The scientists on the stream", "lost it", "Control room", "Three scientists jump, shocked", ""),
R("There were octopuses", "octopuses", "Floor", "Octopuses crawl over ribs", ""),
R("Eelpouts, long pale fish", "eelpouts", "Floor", "Eelpouts pull at flesh", ""),
R("And anyone online", "live", "Screen", "LIVE stream frame with REC dot and viewers", ""),
R("This first shift belongs", "everything comes", "Floor", "Animals converge from the dark", ""),
R("Hagfish turn up", "hagfish", "Floor", "Hagfish swarm", ""),
R("They don't bite so much as burrow", "burrow", "Floor close", "Hagfish burrow in, slime clouds", ""),
R("Crabs pick at the edges", "crabs", "Floor", "Crabs at the edge of the body", ""),
R("Grenadier fish circle in", "grenadiers", "Floor", "Grenadiers circle", ""),
R("And sometimes, something much bigger", "bigger", "Dark", "Huge shadow rising", "tense"),
R("Cameras on sunken whales", "sleeper shark", "Floor", "Sleeper shark bites the carcass", "impact"),
R("Together, this crew", "tens of kg", "Floor", "Carcass shrinking, counter KG PER DAY", "data"),
R("In a few months", "months", "Floor", "Time-lapse: flesh disappears, calendar", ""),
R("All that's left is bone", "bone", "Floor", "Clean skeleton", ""),
R("Which sounds like the end", "the end?", "Floor", "THE END? title flickers", ""),
R("But the whale is barely a third", "a third", "HUD", "Progress bar 1/3", ""),
R("Because those bones are packed", "packed", "X-ray", "Bone cross-section glowing", ""),
R("Fat.", "fat", "X-ray", "FAT droplets, big word", "boom"),
# ---- SHIFT 2
R("And that's where shift two", "shift 2 card", "Black", "SHIFT 2 card: THE BONE EATERS", "boom"),
R("Go back to that red fur", "back to Monterey", "Floor", "Skeleton with red fuzz, Monterey label", ""),
R("When the scientists brought those bones up", "bones up", "Ship lab", "Bone in a tray, scientists lean in, magnifier shows worms", ""),
R("Each red plume was a female", "female worm", "Macro", "One worm, plumes, size bar few cm", ""),
R("And under the surface of the bone", "roots", "Cutaway", "Green roots grow into bone", ""),
R("They named it Osedax", "Osedax", "Macro", "OSEDAX title", "pop"),
R("Latin for bone devourer", "bone devourer", "Macro", "BONE DEVOURER subtitle", ""),
R("Here's the strange part", "strange", "Macro", "Camera pushes in on the worm", ""),
R("Osedax has no mouth", "no mouth", "Diagram", "Worm diagram, X mouth", "glitch"),
R("No stomach.", "no stomach", "Diagram", "X stomach", "glitch"),
R("No gut at all", "no gut", "Diagram", "X gut", "glitch"),
R("So how do you eat bone", "how?", "Macro", "Question mark over bone", ""),
R("You let something else", "partner", "Cutaway", "Roots light up", ""),
R("The worm releases acid", "acid", "Cutaway", "Acid dots dissolve bone", "bubbles"),
R("Inside its roots live bacteria", "bacteria", "Cutaway", "Bacteria in roots break fat", ""),
R("The worm lives on what", "food", "Cutaway", "Arrows bacteria to worm", ""),
R("Neither one could do this alone", "partnership", "Cutaway", "Worm + bacteria icons linked", ""),
R("And then the scientists ran into", "problem 2", "Lab", "Scientist frowns at microscope", ""),
R("Every worm they looked at was female", "all female", "Lab", "Row of worms all labelled FEMALE", ""),
R("Where were the males", "where males", "Lab", "Question mark", ""),
R("They were inside her", "inside", "Macro", "Magnifier into the tube", ""),
R("Tucked into the tube", "dozens", "Macro", "Dozens of tiny males", ""),
R("Microscopic.", "microscopic", "Macro", "Scale bar: under 1 mm", ""),
R("They never grow up", "never leave", "Macro", "Males stay, MAKE SPERM label", ""),
R("So now the scientists had a bigger question", "bigger q", "Map", "California map, one pin", ""),
R("Was this one weird worm", "one canyon", "Map", "Pin pulses", ""),
R("Or were they everywhere", "everywhere?", "World map", "World map with question marks", ""),
R("There was only one way", "one way", "Black", "ONE WAY TO FIND OUT", "riser"),
R("In October 2003", "Sweden", "Map + fjord", "Sweden map, stranded minke on the shore", ""),
R("They towed it out into a fjord", "tow + sink", "Fjord", "Boat tows whale, it sinks to 125 m", "splash"),
R("Ten months later", "10 months", "Fjord", "Calendar flips 10 months, boat returns", ""),
R("The bones were covered in Osedax", "covered", "Fjord floor", "Bones covered in pale fuzz", ""),
R("A brand new species", "first atlantic", "Map", "Atlantic highlighted, NEW SPECIES stamp", "impact"),
R("The scientists named it", "named", "Macro", "Snot-flower worm close", ""),
R("Osedax mucofloris", "mucofloris", "Macro", "Name card", "pop"),
R("The bone eating snot flower", "snot flower", "Macro", "Subtitle THE BONE-EATING SNOT FLOWER", ""),
R("So these worms aren't a fluke", "not a fluke", "Map", "Two pins Pacific + Atlantic", ""),
R("Somehow, across whole oceans", "find the bones", "World map", "Pins light up across oceans", ""),
R("But even the snot flower", "not done", "Floor", "Skeleton in the dark", ""),
R("Because there's still a third shift", "outlast", "HUD", "Clock spinning faster", "tense"),
# ---- SHIFT 3
R("Shift three is the night shift", "shift 3 card", "Black", "SHIFT 3 card: THE NIGHT SHIFT", "boom"),
R("Once the scavengers and the worms", "bacteria bones", "Cutaway", "Bacteria inside bones", ""),
R("And as they do, they give off a gas", "gas", "Floor", "Yellow-green haze rising from bones", ""),
R("Hydrogen sulfide", "H2S", "Floor", "H2S label", "pop"),
R("The rotten egg gas", "vents", "Vent", "Volcanic vent smoking, comparison", ""),
R("To most animals, that gas is poison", "poison", "Floor", "Fish swims away, skull icon", ""),
R("But some deep sea life runs on it", "runs on it", "Floor", "Bacteria glow", ""),
R("Bacteria use it for energy", "like sunlight", "Split", "Plant + sun vs bacteria + gas", ""),
R("So around the skeleton", "community", "Floor", "Life gathers on skeleton", "warm"),
R("White mats of bacteria", "mats", "Floor", "White mats spread", "pop"),
R("Clams.", "clams", "Floor", "Clams appear", "pop"),
R("Mussels.", "mussels", "Floor", "Mussels appear", "pop"),
R("Snails.", "snails", "Floor", "Snails appear", "pop"),
R("A little reef", "reef", "Floor", "Full reef on the skeleton", ""),
R("And that reef can keep going", "50 years", "Floor", "Year counter to 50+", "data"),
R("So a whale that died before you were born", "before you were born", "Split", "Baby in a crib then vs reef today", ""),
R("Scientists have counted nearly five hundred", "500 species", "HUD", "Counter to ~500 species icons", "data"),
R("At least a hundred of them", "100 only here", "HUD", "100 icons glow", ""),
R("Their entire world is dead whales", "entire world", "Floor", "Reef on skeleton, wide", ""),
R("And this has been going on", "long time", "Column", "Time rewinds", "whoosh"),
R("Scientists have found Osedax boreholes", "fossils", "Prehistoric", "Plesiosaur + turtle, fossil bone with holes, 100 MYA", ""),
R("Long before there were any whales", "before whales", "Prehistoric floor", "Plesiosaur carcass on floor, worms", ""),
# ---- THE TWIST
R("Which raises a pretty uncomfortable", "question", "Black", "Question builds", "tense"),
R("If a hundred species can only live", "what if", "Floor", "Reef fades", ""),
R("Because for a while, they did", "they did", "Surface", "Whaling ship", ""),
R("Commercial whaling cut", "whaling cut", "HUD", "Whale icons drop to a third / 10%", "impact"),
R("Fewer living whales", "fewer dying", "HUD", "Arrows: fewer living -> fewer dying", ""),
R("And fewer bodies reaching", "fewer falls", "Floor", "Empty floor, no carcass", ""),
R("Scientists have modeled", "model", "Lab", "Scientist at a computer, model graph", ""),
R("Their models suggest", "extinct", "HUD", "Silhouettes fading, PROBABLY EXTINCT", ""),
R("Especially in the North Atlantic", "north atlantic", "Map", "North Atlantic darkens", ""),
R("And we'll never know", "never know", "Dark", "Unknown silhouettes dissolve", "sad"),
R("The deep sea is so unexplored", "unexplored", "Column", "Small lamp pool in vast dark", ""),
R("Remember how we found Osedax", "remember", "Abyss", "ROV from the opening", ""),
R("A robot looking for clams", "by accident", "Abyss", "ROV lamp finds skeleton again", ""),
R("By accident", "accident", "Abyss", "BY ACCIDENT label", ""),
R("How many more did we miss", "miss", "Abyss", "Dark floor with faint unseen skeletons", ""),
# ---- PAYOFF
R("The good news", "coming back", "Surface", "Whales surfacing, population arrow up", "hopeful"),
R("And every whale that lives out its life", "all three again", "Column", "Whale sinks, three shift cards relight", ""),
R("The scavengers.", "r scavengers", "Floor", "Shift 1 recap", "pop"),
R("The bone eaters", "r bone eaters", "Floor", "Shift 2 recap", "pop"),
R("And the night shift", "r night", "Floor", "Shift 3 recap, 50 years", "pop"),
R("So that's what eats a dead whale", "answer", "Floor", "Full reef skeleton wide", ""),
R("Almost everything", "almost everything", "Floor", "All creatures together", ""),
R("And the very last thing to touch it", "no mouth", "Macro", "Single Osedax worm, plumes", ""),
R("Now, if you could drop one camera", "comment q", "Floor", "Camera rig on the floor, WHICH SHIFT? 1 2 3", "", "fade"),
]


def build(out="scene_plan.md"):
    WT = WordTiming.load(Path(__file__).resolve().parent / "timing.json")
    times, after = [], 0.0
    for s in S:
        t = WT.word(s[0], after=after - .01); times.append(t); after = t + .05
    times[0] = 0.0
    D = WT.d["duration"]
    m = lambda x: f"{int(x // 60)}:{x % 60:05.2f}"
    lines = ["# Whale fall - shot plan (audio-locked)", "", f"Voiceover {D:.1f} s | {len(S)} shots", "", "## Cast", ""] + \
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
