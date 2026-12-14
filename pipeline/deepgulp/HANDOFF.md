# deepgulp 2D documentary pipeline: full handoff

This package holds everything used to make two finished films for the YouTube channel @deepgulp:
the Mariana Trench film (23:42) and the sperm whale film (16:09). Give this folder to any Claude Code
session and say: "Read HANDOFF.md and make my next video the same way."

> Hinglish note for the owner: is zip ko naye Claude Code account mein upload karke bolo
> "HANDOFF.md padho aur meri agli video isi tarah banao", phir apna voiceover MP3 aur script do.

---

## 1. What is in this package

```
HANDOFF.md            this guide (read first)
CLAUDE.md             short rules Claude Code loads automatically
skill/2d-animation/   the TechCM 2D animation engine (python + pycairo), MIT licence
whale/                sperm whale film: full source, script, timing, voice, captions, thumbnails, upload text
mariana/              Mariana Trench film: full source, script, timing, voice, captions, thumbnail
```

Not included (too big, and they can be rebuilt): the rendered MP4s, `parts/`, `silent.mp4`, `audio.wav`.
The finished 4K films are in the GitHub repo `goshr/ai-video-studio`:
- branch `mariana-trench-4k`: `videos/mariana_trench_4k.mp4`
- branch `sperm-whale-4k`: `videos/sperm_whale_4k.mp4` plus captions, thumbnails and `youtube_upload.md`

## 2. Setup in a new session

```bash
apt-get install -y ffmpeg fonts-dejavu       # if ffmpeg is missing
pip install pycairo numpy scipy faster-whisper
mkdir -p ~/.claude/skills && cp -r skill/2d-animation ~/.claude/skills/
python3 ~/.claude/skills/2d-animation/scripts/doctor.py      # checks fonts, ffmpeg, cairo
```

Each project has `skill_path.txt` naming the skill folder. By default it points to `../skill/2d-animation` inside
this package, so it works as soon as the zip is unpacked. To use the installed copy instead:

```bash
echo ~/.claude/skills/2d-animation > whale/skill_path.txt
echo ~/.claude/skills/2d-animation > mariana/skill_path.txt
```

`kit.py` reads `skill_path.txt` and adds `<skill>/scripts` to the Python path, so `import techcm` works.

If huggingface.co is blocked, the Whisper model cannot download; run with `HF_HUB_OFFLINE=1`
after the model is cached once, or allow huggingface.co in the environment's network settings.

## 3. The owner's settled preferences (apply them before showing anything)

- English documentaries for a USA-only audience: pick American stories (US people, brands, places). No foreign topics. The owner talks in Hinglish; reply in Hinglish.
- They give their own voiceover MP3 and their exact script.
- Look: real 2D drawn by code (not AI images, no stock footage). Clean, sharp, bright, no haze:
  almost no grain, no chromatic aberration, light vignette. Rich detail: textured skin, real maps.
- Characters: stickman rig (techcm `stick`), every person visually distinct (clothes, hair, glasses),
  face and body acting locked to the spoken words. Real gear where it matters (a diver gets a full scuba kit).
- Animals drawn realistically (see `whale/realism/whale.py`: sperm whale, squid, beaks, orcas from above).
- Maps must be real coastlines (Natural Earth via `techcm.geo`, see `real_map()` in `whale/wlib.py`).
- Camera: smooth motion in every shot (push in, pull out, pan, tilt, diagonal), see `FilmHQ._draw_scene` in `whale/kit.py`.
- Sync: every shot, label, number, action and sound starts on the exact spoken word.
  Nothing disappears before its narration line has finished.
- Captions: small (font 24), one line, at the very bottom (y=1054) in a dark pill, never overlapping other text.
- Audio: narrator clearly on top, background beds -18 dB and effects -10 dB under the voice,
  ducked during speech, final loudness about -16 LUFS (narrator not too loud either).
- Delivery: 4K 3840x2160, 30 fps, about 500 MB. Too big for chat, so push it to GitHub `goshr/ai-video-studio`
  with Git LFS on a new branch, and give the raw download link. Send the SRT and thumbnails the same way.
- Check every element in detail before delivery (see section 6).

## 4. Pipeline, step by step (commands run inside the project folder)

1. **Copy the last project as a template**: `cp -r whale newfilm && cd newfilm`, then delete the old acts' content.
   Put the voiceover at `voice.mp3` and the exact script at `script.txt`.
2. **Transcribe with word times**: `python3 transcribe.py` writes `words.json` and `transcript.txt`.
3. **Align the exact script to the voice**: `python3 realism/wordalign.py script.txt words.json timing.json`.
   Expect 97–99 % matched. `WT.word("phrase", after=t)` then gives the start time of any phrase.
4. **Shot plan**: edit `plan.py`. One row per shot: (anchor phrase, name, background, visual, characters,
   camera, sound, transition). `python3 plan.py` writes `scene_plan.md` for the owner to read.
5. **Set the film length**: `END` in `kit.py` = voice duration (`timing.json["duration"]`).
6. **Write the acts**: `wa.py`, `wb.py`, `wc.py` (shots 1–35, 36–77, 78–124 in the whale film).
   Each shot is `@pshot(i)`, and every visual trigger inside uses `wd(phrase, i)`, a word time searched
   from the shot's start, so it stays locked to the voice.
7. **Voice in the mix**: `film_main.py` MUST call `film.voice("voice.mp3")`.
   (The first whale render shipped with no narrator because this line was missing. `qc_final.py` now catches it.)
8. **Audit sync**: `python3 audit.py`: every trigger inside its shot window, every anchor exact. Must say 0 problems.
9. **Stills**: `python3 film_main.py stills 10,20,95.5` writes PNGs to `stills/` for a visual check.
10. **Crash test**: `python3 crash_test.py` draws 6 frames per shot, including 0.6 s past each shot's end. Must say 0 errors.
11. **Render 4K**: `RES=4k python3 film_main.py all --out film_4k.mp4 > render4k.log 2>&1` (run in background,
    about 60 min for 16 min of film on 4 cores). It renders in resumable chunks to `parts/`;
    `--redo 120-180` re-renders one time range. Encoder: `-b:v 4000k -maxrate 12M` gives about 500 MB.
12. **Remix audio only** (no re-render) when needed:
    `RES=4k python3 -c "import film_main as F; F.film._dur=F.END; F.film.audio(); F.film.mux(out='film_4k.mp4', lufs=-16)"`
13. **Captions file**: `python3 make_srt.py film_captions_en.srt` (same chunks as the burned-in captions).
14. **Final QC**: `python3 qc_final.py film_4k.mp4` (specs, loudness, voice present, 0 ms sync), then pull one frame
    per shot into contact sheets and look at every one: nothing cut off, no overlapping text, counters finished.
15. **Deliver**: GitHub LFS push (section 7).

## 5. Lessons learned (do not repeat these mistakes)

- Narrator missing from the mix: always `film.voice("voice.mp3")`, and run `qc_final.py`.
- Background sound was too loud on the first Mariana cut: keep the bed/effect scaling in `film_main.py`.
- A diver jumped into the sea without gear: always draw the right equipment.
- Labels vanished before the narrator finished the line: hold every element until its sentence ends.
- Maps drawn as blobs looked fake: use `real_map()` with real coastlines.
- Cartoon squid looked wrong: use `squid_real()`.
- Surface whales sank too deep: `surface_whale()` puts the back above the waterline.
- Mid-shot frames may show counters or typing still animating ("~3 dB" on the way to 230 dB). That is fine, but check the end of each shot.
- Bad sound names crash the mix: names use dashes, e.g. `impactplank-medium-000` (see `assets/sfx.json`).

## 5b. Retention rules (owner's AVD was 55-60%; salad-oil held 21 s of 56 s; target 80%+)

Diagnosis of salad-oil (words.json): the hook asked "how did they lose $150M?", then 7-24 s was pure setup
("New Jersey, 1963", name, banks, Amex, inspectors) with no new question; the title and cover already said
"water", so the twist at 31 s surprised nobody. The best twist (Buffett) came in the last 3 s and was never teased.

1. Length 35-42 s, not 55-60. Every line must earn its place; cut the "City, Year" line (put it in a caption).
2. Packaging asks the question, never answers it. Title/cover must not reveal the twist the video saves.
3. Hook (0-3 s) = the strangest true fact + an open loop, and tease the LAST twist ("...and one man got rich from it").
4. A new question or "but" every 6-8 s. No two lines of plain background in a row.
5. Main reveal at about 65-75% of the runtime; after it, at most 2 lines.
6. End on a line that loops into the first line, so the replay feels seamless (no goodbye, no "subscribe").
7. Comments: one concrete either/or question in the pinned comment and the caption, not in the voiceover.
8. Visual change every 1.5-2.5 s; on-screen number or word on every key fact.

## 6. QC checklist before every delivery

- [ ] `audit.py`: 0 problems
- [ ] crash test: 0 errors
- [ ] one frame per shot viewed: no clipping, no overlap, captions small and single-line
- [ ] `qc_final.py`: 3840x2160, 30 fps, duration = voice, size near 500 MB, about -16 LUFS,
      voice match above 0.99 at 3 points with 0 ms offset
- [ ] SRT made with `make_srt.py`

## 7. Delivery through GitHub (Git LFS)

The session needs network access to github.com and the LFS host. In the cloud the owner made an environment
named `ai-video-studio` for this.

```bash
git clone https://github.com/goshr/ai-video-studio && cd ai-video-studio
git checkout -b <film>-4k
git lfs track "videos/*.mp4"
cp ../film/film_4k.mp4 ../film/film_captions_en.srt videos/
git add .gitattributes videos/ && git commit -m "Add <film> 4K documentary and captions"
git push -u origin <film>-4k
```

Download link to give the owner: `https://github.com/goshr/ai-video-studio/raw/<branch>/videos/<file>`.
GitHub Releases are blocked for cloud sessions; LFS on a branch works.

## 8. Title, thumbnail, description, keywords and publish time

What worked for the sperm whale film (all of it is in `whale/youtube_upload.md`):

1. **Find the competitor video the script matches**, with vidIQ: `vidiq_youtube_search`, `vidiq_get_videos_by_ids`,
   `vidiq_get_images`. The whale script matched Depth Theory's "Why You'd Never Want To Meet A Sperm Whale"
   (10.4M views, no tags; the description is a hook paragraph, chapters and a question for comments).
2. **Keywords**: `vidiq_keyword_research` in `research`, `questions` and `matching_terms` modes. The top phrase was
   "never want to meet a sperm whale" (1.17M searches a month, competition 36).
3. **Title**: use the top search phrase, but do not copy the competitor's title word for word (channels that copied
   it exactly got under 400 views). Score options with `vidiq_score_title`. Final whale title:
   "Why You'd Never Want to Meet a Sperm Whale in a Small Boat" (score 96).
4. **Thumbnail**: the winning style is a black background, ultra-detailed scratchboard/engraving animals,
   2 big words in white + red ("DON'T MOVE.."), a long red arrow to a tiny human, and white sound-wave rings.
   Code-drawn thumbnails could not reach that realism; `vidiq_generate_thumbnail` with the competitor's thumbnail
   in `referenceImages` did (score 95). It costs 22 credits per image; the free plan gives 150 credits a month.
   Ask for one change at a time and pass the last result as the reference.
5. **Description**: the main search phrase goes in the first line, then a bullet list of what the viewer learns,
   chapters written as questions (Google shows them as "key moments"), sources, and 3 hashtags.
6. **Tags**: about 20 tags under 500 characters, starting with the top search phrases.
7. **Publish time**: the audience is in the US. Schedule for **9:30 PM India time** (11:00 AM New York, 8:00 AM
   Los Angeles, 4:00 PM London). Depth Theory publishes 8–10 PM India time. Schedule a day ahead so YouTube finishes
   processing the 4K version.
8. **After publishing**: pin a comment that asks a question from the video (for example "Which answer did you pick: A, B or C?").

## 9. File map: whale project

| File | What it is |
|---|---|
| `script.txt`, `voice.mp3` | the exact script and the owner's voiceover |
| `transcribe.py`, `words.json`, `transcript.txt` | Whisper word timings |
| `timing.json` | script aligned to the voice (`realism/wordalign.py`) |
| `plan.py`, `scene_plan.md` | 124-shot plan |
| `kit.py` | engine setup: 4K FilmHQ, smooth camera system, END, encoder settings |
| `kit2.py` | shared helpers: pshot/ts/te, captions, icons, seascape, ships, globe |
| `lib.py`, `wlib.py` | boats, water, real maps, whale-at-surface, sonar, knocks |
| `realism/whale.py` | realistic sperm whale, blow, fluke, squid, beaks, ambergris, cargo ship, orca |
| `realism/people.py`, `props.py`, `tex.py` | people, props, textures |
| `wa.py`, `wb.py`, `wc.py` | the three acts (all 124 shots) |
| `film_main.py` | assembles acts, captions, voice and mix levels, runs the render |
| `audit.py`, `crash_test.py` | sync audit, crash test |
| `make_srt.py`, `qc_final.py` | captions file, final QC |
| `thumb.py`, `thumb2.py`, `thumb3.py` | code-drawn thumbnail attempts |
| `thumbnail_real_move_v3.jpg` | final thumbnail (vidIQ) |
| `youtube_upload.md` | final title, description, tags, settings |
| `sperm_whale_captions_en.srt` | captions uploaded to YouTube |

The Mariana project (`mariana/`) has the same layout with acts `act01.py`–`act11.py`, plus `short.py`
for the 59-second 9:16 Short.
