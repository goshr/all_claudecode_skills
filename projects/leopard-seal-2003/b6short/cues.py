"""Semantic caption cues, timed from the owner's voice (whisper word stamps in words.json).
Each chunk is (number of words, caption text). Captions stop before the CTA end card."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [
    (3, "You are snorkeling"), (4, "20 meters from shore"), (2, "in Antarctica."),
    (4, "You will never see"), (3, "what grabs you"), (2, "or why."),
    (2, "This animal"), (4, "has done it before."),
    (3, "A leopard seal"), (3, "chases a man"), (2, "from Shackleton's"), (1, "expedition"), (3, "across the ice."),
    (5, "A rifle shot stops it."),
    (3, "Another one bites"), (3, "an explorer's leg"), (4, "and tries to drag him"), (4, "into the sea."), (2, "He escapes."),
    (2, "Two attacks,"), (3, "two men alive."), (3, "The third time"), (2, "is different."),
    (2, "Kirsty Brown,"), (4, "a 28-year-old"), (2, "marine biologist"), (2, "is snorkeling"), (3, "near her research"), (1, "station."),
    (5, "Her partner is close by."), (4, "The water looks empty."),
    (4, "Then Kirsty cries out"), (2, "and disappears."),
    (5, "A leopard seal has her,"), (3, "and it is"), (2, "swimming down."),
    (4, "Her partner sees her"), (3, "one last time,"), (4, "about five meters under."), (3, "The seal still"), (3, "won't let go."),
    (4, "A boat races out."), (3, "They reach her,"), (4, "but it's too late."),
    (5, "She is the only person"), (3, "a leopard seal"), (5, "is known to have killed,"),
    (5, "and no one can say"), (3, "for sure why"), (3, "it chose her."),
]
WORDS = [x for seg in json.load(open(os.path.join(HERE, 'words.json'))) for x in seg['words']]
assert sum(n for n, _ in CHUNKS) == len(WORDS), (sum(n for n, _ in CHUNKS), len(WORDS))
CUES = []
i = 0
for n, s in CHUNKS:
    a = WORDS[i]['s']; e = WORDS[i + n - 1]['e']
    nxt = WORDS[i + n]['s'] if i + n < len(WORDS) else e + .4
    CUES.append((round(a, 2), round(min(nxt, e + .45), 2), s)); i += n
