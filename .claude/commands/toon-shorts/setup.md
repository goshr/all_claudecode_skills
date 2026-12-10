---
description: First-time setup / health check for Toon Shorts - installs Node, ffmpeg, Pillow and the Remotion project if missing, saves the ElevenLabs key, and reports READY.
argument-hint: "[optional: paste nothing; you will be asked for the ElevenLabs key if it is missing]"
---

Run Step 0 of the `toon-shorts` skill only, in the current folder (the workspace):
1. `python "<ENGINE>/tools/doctor.py" --ws "<current folder>" --fix` (ENGINE = the toon-shorts skill's engine folder).
2. If the ElevenLabs key is missing, ask the user to paste it, save it with `--key-from` through a temporary file
   (delete the file after), never echo the key.
3. Run doctor once more and tell the user in simple Hinglish what was installed and whether it is READY, and that the
   video command is `/toon-shorts:make` (e.g. `/toon-shorts:make 3`).
