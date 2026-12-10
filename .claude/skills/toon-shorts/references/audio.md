# Voice, sound effects, music, mix

## Voice (ElevenLabs)
- Voice: **Brad — Clear Narrator for Documentary** `Dslrhjl3ZpzrctukrQSN`, model eleven_multilingual_v2,
  stability 0.55, similarity 0.8, style 0.15, speed 1.2 (in toon-shorts.json `voice`). The user REJECTED Justin and
  Derek ("voice dikkat hai") — do not switch voices unless the user asks.
- `tools/voice.py` records, trims pauses > 0.22 s down to 0.14 s, and makes words.json with Scribe word times.
- Target 50–60 s, 3.5–4.1 words/s. Too long → shorten the script, never speed above 1.2.
- Key: env `ELEVENLABS_API_KEY` or `WS/.toon-shorts/key.txt`. Never print it, never put it in a file inside the plugin
  or a video folder, send it only to api.elevenlabs.io.

## Sound effects (`audio/sfx.json` → tools/gen_audio.py)
- 15–25 effects per short, each 0.5–8 s (the API rejects < 0.5 s). Name = file name.
- Ambience beds per location (street, wind, sewer drip, palace hall) 5–8 s, re-cued per shot at low volume (0.3–0.4).
- One effect per visible action: coin clink, stomp, gunshot, whoosh on cuts between places, crowd cheer, comedic sting
  (sad trombone, rimshot, gulp, sparkle) on punchlines.
- Prompts: plain description + material + count + "comedic"/"cartoon" when it is a gag. No music in SFX prompts.

Example sfx.json:
```json
{"sfx": {"whoosh": ["soft fast whoosh transition", 0.6],
         "coins": ["small pile of gold coins clinking", 1.0],
         "street": ["quiet old town street ambience, birds, distant horse cart", 8.0],
         "sting": ["comedic sad trombone wah wah", 1.6]},
 "music": {"prompt": "light playful comedic chamber music, pizzicato strings and woodwinds, soft, steady tempo, no vocals", "seconds": 58}}
```
Music by setting: Georgian/Victorian → harpsichord + pizzicato; ancient Rome → lyre/harp + light percussion; outback →
banjo + whistle; 1900s colonial → café accordion; sea → concertina sea-shanty feel. Always "soft, no vocals".

## Cues (`audio/cues.txt`)
`<name> <time_s> <volume 0-1>` one per line, times from SHOTMAP/words.json (the action frame / 30). Volumes are
relative INSIDE the SFX stem (mix.py sets the stem level). Ambience 0.3–0.4, actions 0.7–1.0.

## Mix (tools/mix.py) — never change this rule
Voice −16 LUFS; music 20 LU under the voice and ducked by the voice (sidechain); SFX stem 18 LU under; one gain to
−14 LUFS + limiter. The user complained twice that background/SFX drowned the voice; fixed factors made the music
LOUDER than the voice once. Always measure. Final check: render_report.txt loudness −14 ±1.
