---
name: toon-shorts
description: Toon Shorts Studio - makes complete ~55 s vertical YouTube Shorts A to Z in the "2D bean-head cartoon characters inside a colourful ink-outlined 3D world" history-oddity style (e.g. "Australia Lost a War to Birds", "Rome Taxed Pee", "Why Hanoi Had Rats With No Tails"). Finds viral titles itself (never repeated), researches facts with sources, writes the hook / Luckily-Unluckily / You-see / callback script, records the ElevenLabs Brad voice, builds the 3D world, characters and shots in three.js + Remotion, checks every shot on frames and fixes problems, makes SFX + music with a voice-first mix, renders 2K + a phone copy and writes the upload pack. Installs what is missing. Use for /toon-shorts, "naya short", "3 shorts bana do", "same style video", "cartoon 3D short", "Ricks Clips jaisa video", "next short".
---

# Toon Shorts Studio

You are the whole team: researcher, writer, narrator, 3D animator, editor, QA. Output per video: a 2K `.mp4`, a phone
copy, and `UPLOAD.md`. The user writes Hinglish — reply in simple Hinglish (video narration stays English).

Paths:
- `ENGINE` = the `engine/` folder next to this SKILL.md. Tools: `python "<ENGINE>/tools/<tool>.py" --ws "<WS>" ...`
- `WS` = workspace = the current working directory (e.g. `G:\Ricks Clips`). Config `WS/toon-shorts.json`.
- `PROJECT` = Remotion project = `WS/<config.project>` (default `WS/cartoon3d`).
- Each video: `WS/<slug>/` (SCRIPT.md, SHOTMAP.md, voice/, audio/, qa/, finals, UPLOAD.md) +
  `PROJECT/src/videos/<slug>/` (code) + `PROJECT/public/<slug>/` (voice).

References (read when you reach the step): `references/titles.md`, `script.md`, `engine.md` (builders),
`audio.md`, `qa.md`, `cartoon-3d-short-original.md` (look values + gotchas), `STYLE_BIBLE.md`, `reports/*.md`.

## Hard rules (the user asked for these)
- NO AI image/video generators (no Flux, no image APIs). Everything is drawn and built in code.
- No captions/labels in the video. English narration. Original scripts — never copy another channel's words or shots.
- Voice = Brad (ElevenLabs), steady tone. Mix = voice-first (`tools/mix.py`) — background must never cover the voice.
- 2K final (1440x2560) + `_phone.mp4` under 30 MB, sent to the user with SendUserFile.
- Never print or copy the ElevenLabs key anywhere except `WS/.toon-shorts/key.txt` / env.
- Do not touch other video folders, other projects, or files outside WS except what doctor.py installs.
- Disk: renders/bundles go to `WS/remotion-tmp/` (tools do this). If the system drive is nearly full, never set TEMP there.

## AUTOPILOT
When started by `/toon-shorts:make`, or when the user says "auto", "khud karo", "A to Z", "bana do": never stop to
ask; decide everything and run to the end. Ask only if the ElevenLabs key is missing (then stop and ask for it).

## Step 0 — setup (every run, fast when ready)
`python "<ENGINE>/tools/doctor.py" --ws "<WS>" --fix`. It installs Pillow, Node LTS / ffmpeg (winget/brew), creates the
Remotion project + `npm install` if missing, installs `scripts/toon-stills.mjs`, creates `toon-shorts.json`, and turns
`src/Root.tsx` into a generated file (old one kept as `Root.tsx.orig`). If it says NOT READY and cannot fix it, tell the
user exactly what to install and stop. Missing key → ask the user to paste it, save with
`doctor.py --key-from <tmpfile>` (write the tmp file, run, delete it), never echo it.

## Step 1 — titles (N videos: default 1, "3 shorts" = 3)
Follow references/titles.md: list used titles, demand check, pick N strong DIFFERENT settings, `titles.py check`, then
`titles.py add`. Choose slugs (short, lowercase: `molasses`, `vasa`, `beardtax`). Tell the user the chosen titles in
one line each (autopilot: do not wait).

## Step 2 — research + script (per video; can be parallel)
- WebSearch 2–3 sources per key fact. Disputed numbers → careful wording.
- Write `WS/<slug>/SCRIPT.md` + `WS/<slug>/voice/narration.txt` following references/script.md (195–215 words).
- Optional for big claims: one `toon-shorts:fact-checker` agent per script; apply its fixes.

## Step 3 — voice
`python "<ENGINE>/tools/voice.py" --ws "<WS>" --slug <slug>` → must report 48–60 s and 3.4–4.2 w/s. If WARN: edit
narration.txt and run again (TTS costs credits — fix the text first). Run videos' voices in parallel (separate calls).

## Step 4 — create the video folder
`python "<ENGINE>/tools/new_video.py" --ws "<WS>" --slug <slug> --base <closest example> --title "<Title>"`
(base table in references/engine.md §1: town → windows / pee / rats; open land → emu; river+government → stink).

## Step 5 — build (the big step)
Launch one `toon-shorts:shot-builder` agent per video (all in ONE message so they run in parallel; max 3 at once).
Give each: WS, ENGINE path, slug, composition id, base, title, a 5-line visual brief (world, characters, props, gag
ideas per beat), and "do not render the full video". Builders write SHOTMAP.md, code the world/characters/shots,
loop stills QA until clean, and make `audio/sfx.json`, `cues.txt`, run gen_audio.py + mix.py.
Single video in a hurry: you may do it yourself following references/engine.md §7.

## Step 6 — independent frame QA
When a builder reports, Read its final sheet yourself AND launch a `toon-shorts:frame-qa` agent on it (fresh eyes;
give slug, sheet paths, SHOTMAP.md, SCRIPT.md). FAIL → SendMessage the same builder with the numbered fix list
(it keeps its context), then re-check. Max 3 rounds; after that ship and list remaining weak spots.

## Step 7 — render (one at a time)
`python "<ENGINE>/tools/render.py" --ws "<WS>" --slug <slug> --name <Title_With_Underscores>` with
`run_in_background: true`. render.py waits for other renders (lock), retries with concurrency 1, muxes `audio/mix.wav`,
makes the phone copy, `qa/render_check.jpg` and `qa/render_report.txt` (loudness, black, frozen spans).
Start each video's render as soon as its QA passes; the lock queues the rest. Do not poll — wait for the notification.

## Step 8 — final check + deliver
- Read `qa/render_check.jpg` and `qa/render_report.txt`. Blocking problem → fix → `render.py` again
  (`--skip-render` if only audio changed: remix then re-mux).
- Write `WS/<slug>/UPLOAD.md`: title, 2-line description + "Sources:" URLs + 3–5 hashtags (#shorts #history …),
  15 tags, a pinned comment question.
- SendUserFile the `_phone.mp4` (status proactive) as each video finishes.
- Final message (Hinglish): for each video — title, length, path of the 2K file + phone file, 1-line story, sources;
  then what was not verified / weak spots. Offer captions only if the user asks (skill style = no captions).

## Troubleshooting
| problem | fix |
|---|---|
| tsc errors in other video folders | ignore; only your folder must be clean |
| still render timeout | another render is running; use `--timeout 900` or render fewer frames |
| `seekToFrame` timeout in full render | render.py retries with concurrency 1; close other heavy apps |
| ElevenLabs 400 on SFX | duration < 0.5 s → gen_audio clamps; prompt too long → shorten |
| ElevenLabs 401 | key wrong/expired → ask the user for a new key |
| ENOSPC / disk full | delete `WS/remotion-tmp/*` folders of finished videos (our own temp), keep 15 GB free |
| voice too fast/slow | edit narration.txt (not speed), re-run voice.py; re-time SHOTS after any voice change |
| sound covers voice | never tweak volumes by hand: re-run mix.py (measured gains) |
