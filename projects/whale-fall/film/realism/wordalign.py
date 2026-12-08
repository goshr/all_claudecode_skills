"""Word-level alignment of the exact script to the voiceover, using Whisper word timings as anchors.
Writes timing.json in the engine's format (sentences) plus a 'words' list, and gives exact word times:
    WT = WordTiming.load("timing.json"); WT.word("gunshot") -> seconds the word starts."""
import json, re, difflib, sys

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def n2w(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], "hundred"] + (["and"] + n2w(n % 100) if n % 100 else [])
    for v, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= v: return n2w(n // v) + [name] + (n2w(n % v) if n % v else [])


def norm_tokens(text):
    """Lowercase word tokens; digits spelled out; hyphens split. Returns list of tokens."""
    out = []
    for w in re.findall(r"[A-Za-z']+|\d[\d,]*(?:\.\d+)?", text.replace("-", " ")):
        if w[0].isdigit():
            w = w.replace(",", "")
            if "." in w:
                a, b = w.split("."); out += n2w(int(a)) + ["point"] + [ONES[int(c)] for c in b]
            else:
                n = int(w)
                if 1100 <= n <= 2099 and n % 100 and len(w) == 4 and n // 100 in (18, 19, 20):   # years said as pairs
                    out += n2w(n // 100) + n2w(n % 100)
                else: out += n2w(n)
        else: out.append(w.lower().replace("'", ""))
    return out


def sentences(text):
    parts = re.split(r"(?<=[.!?:])\s+|\n+|(?<=\.\.\.)\s+", text)
    return [p.strip() for p in parts if re.search(r"\w", p)]


def align(script_text, words_json):
    segs = json.load(open(words_json))
    W = []   # whisper tokens with times
    for s in segs:
        for w in s["words"]:
            toks = norm_tokens(w["w"])
            if not toks: continue
            d = (w["e"] - w["s"]) / len(toks)
            for k, tk in enumerate(toks): W.append((tk, w["s"] + k * d, w["s"] + (k + 1) * d))
    S = sentences(script_text)
    T = []   # script tokens: (token, sentence index, display word)
    for i, s in enumerate(S):
        for tk in norm_tokens(s): T.append((tk, i))
    sm = difflib.SequenceMatcher(None, [t[0] for t in T], [w[0] for w in W], autojunk=False)
    times = [None] * len(T)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): times[a + k] = (W[b + k][1], W[b + k][2])
    # interpolate unmatched tokens between neighbours
    known = [i for i, x in enumerate(times) if x]
    for i in range(len(T)):
        if times[i]: continue
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        if lo is None: times[i] = times[hi]; continue
        if hi is None: times[i] = times[lo]; continue
        f = (i - lo) / (hi - lo); t = times[lo][1] + f * (times[hi][0] - times[lo][1]); times[i] = (t, t + .2)
    matched = len(known) / max(1, len(T))
    sent = []
    for i, s in enumerate(S):
        idx = [k for k, t in enumerate(T) if t[1] == i]
        sent.append(dict(i=i, text=s, start=round(times[idx[0]][0], 2), end=round(times[idx[-1]][1], 2)))
    dur = segs[-1]["end"] + 1.0
    for i in range(len(sent) - 1): sent[i]["pause_after"] = round(max(0, sent[i + 1]["start"] - sent[i]["end"]), 2)
    sent[-1]["pause_after"] = 0
    words = [dict(w=T[k][0], s=round(times[k][0], 3), e=round(times[k][1], 3), i=T[k][1]) for k in range(len(T))]
    return dict(duration=round(dur, 2), sentences=sent, words=words, match=round(matched, 3))


class WordTiming:
    def __init__(self, d): self.d = d; self.words = d["words"]; self.sent = d["sentences"]
    @classmethod
    def load(cls, p): return cls(json.load(open(p)))

    def word(self, phrase, after=0.0, nth=0):
        """Start time of a spoken phrase (script spelling, numbers as written in the script)."""
        toks = norm_tokens(phrase); n = len(toks); hits = []
        for k in range(len(self.words) - n + 1):
            if all(self.words[k + j]["w"] == toks[j] for j in range(n)) and self.words[k]["s"] >= after: hits.append(self.words[k]["s"])
        if not hits: raise KeyError(phrase)
        return hits[min(nth, len(hits) - 1)]

    def end(self, phrase, after=0.0, nth=0):
        toks = norm_tokens(phrase); n = len(toks)
        s = self.word(phrase, after, nth)
        k = next(i for i, w in enumerate(self.words) if w["s"] == s and w["w"] == toks[0])
        return self.words[k + n - 1]["e"]


if __name__ == "__main__":
    r = align(open(sys.argv[1]).read(), sys.argv[2])
    json.dump(r, open(sys.argv[3], "w"), indent=1)
    print("sentences", len(r["sentences"]), "words", len(r["words"]), "matched", r["match"], "duration", r["duration"])
