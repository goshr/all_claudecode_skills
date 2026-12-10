# Script formula (viral history-oddity short, ~55 s)

Language: English narration (the video), Hinglish only when talking to the user. Original sentences only — never copy
another channel's script. Facts must be real and sourced; disputed numbers get "about", "claimed", "the story goes".

## Length
- 195–215 words → ~52–58 s with the Brad voice at speed 1.2 (3.6–4.0 words/s). Hard limit 60 s.
- 15–18 lines, one idea per line, 6–20 words per line. Short punchy lines after long ones.

## Beat order (every line has a job)
1. **Hook (line 1, < 3 s):** the absurd true fact, the WHOLE story in one sentence, with a twist word at the end.
   "In 1932, Australia went to war against birds, and lost." / "Ancient Rome had a tax on pee, and the emperor said
   the money smelled just fine." / "In 1902, the French paid people to kill rats, and ended up with even more rats."
2. **Setup (2–3 lines):** year, place, the problem — concrete nouns we can SHOW.
3. **Escalation (2–4 lines):** the plan, a number, a smug "Should be easy, right?" style beat, then it goes wrong.
4. **Deadpan pair:** "Luckily, …" / "Unluckily, …" — the second line flips the first (never skip this, it is the
   signature joke).
5. **"You see," + analogy:** the real reason in plain words + one everyday comparison ("like swatting flies with a
   hammer", "like paying a firefighter for every fire").
6. **Consequence (1–2 lines):** what happened next, one hard number.
7. **Callback ending (last 1–2 lines):** ties back to the hook with a twist that makes people replay
   ("the winner of the war is right there, on the national crest"; "remembered for pee"). No "subscribe", no question.

## Rules
- Every line must be drawable: a person doing something, an object, a place. Avoid abstract lines.
- Never describe what the viewer already sees ("as you can see").
- Keep the voice in one steady tone: no ALL CAPS, no "!!!", no SSML.
- Numbers as words where the voice reads them better ("twenty thousand"), years as digits ("1932").
- Names: max 2 named people per short.
- Sensitive topics: no gore, no mocking real victims, no modern politics; colonial/war stories told factually.

## Check before recording
- Word count 195–215 (`len(text.split())`).
- Hook works with the sound OFF? (the first frame + first line must make sense together)
- Does the "Luckily/Unluckily" pair exist? Does the last line call back to the hook?
- 2–3 sources per key fact written at the top of SCRIPT.md.

## SCRIPT.md layout
```
# "<Title>" — original script v1 (<date>), toon-shorts, voice Brad
Facts: <dated facts, numbers, names> 
Sources: <url> ; <url> ; <url>

<line 1>
<line 2>
...
```
voice/narration.txt = only the narration lines.
