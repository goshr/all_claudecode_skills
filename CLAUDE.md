# all_claudecode_skills: the deepgulp video studio

This repo holds every skill and tool the owner installed, plus the deepgulp film pipeline.
The owner runs the YouTube channel @deepgulp (English documentaries for a USA audience; topics must be American stories) and talks in
Hinglish: reply in Hinglish.

- **Main command:** `/all_claudecode_skills <idea or topic>` runs the full pipeline in
  `.claude/skills/all-claudecode-skills/SKILL.md`, from research to delivery. The owner only records the voice.
- **First time in a new session:** run `bash .claude/skills/setup.sh` (system packages, stickman runtime,
  Agent Reach, claude-seo, Manim, OpenMontage). It skips what is already installed.
- **Film engine and preferences:** `pipeline/deepgulp/HANDOFF.md`. Read it before any animation work.
- **New work** goes in `projects/<slug>/`. Finished films are delivered to `goshr/ai-video-studio` with Git LFS
  on a new branch, never committed here.
- `repos/` holds the source of each installed tool repo (see README). Do not edit them unless asked.
