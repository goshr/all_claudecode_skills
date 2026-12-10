---
description: Make complete Toon Shorts A to Z on autopilot - finds viral titles, writes scripts, records the Brad voice, builds the 3D cartoon video, checks and fixes frames, adds sound, renders 2K + phone copy, writes the upload pack. No questions asked.
argument-hint: "[how many, e.g. 3] [optional topic or title]"
---

Run the `toon-shorts` skill in **AUTOPILOT** mode for this request: $ARGUMENTS

Autopilot rules (they override every "ask the user" step):
- Never stop to ask questions, except when the ElevenLabs key is missing (ask once for it, then continue).
- Workspace = the current folder. Start with `doctor.py --fix` (it installs/creates what is missing).
- Count: a number in the arguments (1-5), else 1. Topic: if the arguments name a topic or title, use it (still pick the
  best title wording and check it is not already used); otherwise find the titles yourself (references/titles.md).
  Multiple videos must have different settings (town / open land / ancient / sea / interior).
- Do every step for every video: titles -> research with sources -> SCRIPT.md -> voice -> new_video.py ->
  shot-builder agents in parallel -> independent frame-qa + fixes -> render.py (background, one at a time) ->
  render check -> UPLOAD.md -> send each phone copy as soon as it is ready.
- At the end, reply in simple Hinglish: for each video the title, length, 2K file path, phone file path, one-line
  story and sources; then anything not verified or still weak.
