---
name: all-claudecode-skills
description: Master pipeline for the deepgulp YouTube channel. From one idea or topic it runs every installed skill in order (research, packaging, script, then after the owner records the voice: animation, QC, captions, thumbnail, SEO, Shorts, delivery and the post-publish review). Use for /all_claudecode_skills, "make my next video", "video banao", "topic se video", or any request to make a full YouTube video from an idea.
---

# All Claude Code skills: idea to published video

The owner gives an idea or a topic (or nothing: then you pick). You do every step. The **only** thing the owner
does is record the voiceover. Work step by step, stop only at the marked GATES, and between gates keep going
without asking.

## Ground rules (always)

- Reply in **Hinglish**, short. The video itself is in **English** for a US/worldwide audience.
- Make a task list (TaskCreate) with the 11 stages below at the start, and keep it updated.
- Read `pipeline/deepgulp/HANDOFF.md` once at the start: it holds the owner's settled visual, audio, sync,
  caption and delivery preferences. Apply them without being asked.
- Never invent numbers (views, search volume, CTR, facts). Quote tools and sources. If a tool or key is missing,
  say so in one line and use the next route.
- Original script and visuals always. Learn from competitors, never copy their script, title or art.
- First run in a new session: if `~/.claude/skills/seo` or
  `.claude/skills/directing-stickman-videos/node_modules` is missing, run `bash .claude/skills/setup.sh` first.
- vidIQ costs credits: call `vidiq_balance` before paid calls (title score 5, thumbnail 22). Free calls first.
- The owner never names skills. Pick the right skill for each step yourself from the stages and the quick map below.
- TubeLab skills (`trend-report`, `title-formulas`, `thumbnail-concepts`, `video-ideation`, ...) and `openmotion`
  need their connectors. Use them only when those tools are connected; otherwise use the vidIQ route.

## Why these rules (the channel's problem)

The last films got about **1 % CTR** and viewers left after **about 2 minutes** of 10. So packaging comes
before the script, the hook is short, the promise is paid off early, and the thumbnail must match the video's look.

---

## Stage 1. Topic research
Input: the owner's idea, or none.
1. If there is no topic: give **10 ranked ideas** (`vidiq:vidiq-next-video-planner`, `vidiq:vidiq-video-ideas`,
   `/yt-viral`), each with one line on why it can win. Ocean, deep sea, animals, nature mysteries fit the channel.
2. For the chosen topic, gather (in parallel where possible):
   - competitor videos and outliers: `vidiq_youtube_search`, `vidiq_outliers`, `vidiq_get_videos_by_ids`, `/yt-viral`
   - search demand: `vidiq_keyword_research` in `research`, `questions` and `matching_terms` modes
   - what viewers ask: `vidiq_comment_insights` on the top competitor videos, `/last30days <topic>` (Reddit, HN, web),
     `customer-research`
   - competitor transcript for structure only: `vidiq_video_transcript`
   - why the top competitor video worked (hook, pacing, b-roll): `video-breakdown`; outliers beating their
     channel: `outlier-pulse`; with TubeLab connected, `trend-report` and `script-breakdown`
3. Write `projects/<slug>/research.md`: the best competitor video to beat (views, length, outlier score), the top
   search phrase (monthly volume, competition), the 10 strongest viewer questions, and **the angle** in one sentence.

**GATE 1:** show the angle, the competitor it beats and the search phrase. Wait for the owner's OK.

## Stage 2. Packaging first (title + thumbnail idea)
1. Write 5 titles with `/yt-package` and `marketing-psychology` (curiosity, stakes, a clear promise; with TubeLab
   connected, also `title-formulas` and `thumbnail-concepts`). The main
   search phrase goes in, but not the competitor's exact title. Under 60 characters where possible.
2. Score the best 3 with `vidiq_score_title`. Pick one.
3. Thumbnail **concept** (the image is made in Stage 7): 2–3 big words in white + red, one clear subject, a tiny
   human for scale, the same drawn look as the film (never photoreal on a drawn video).

**GATE 2:** one final title and the thumbnail concept. Wait for OK.

## Stage 3. Script (then the owner records)
Use `/yt-script` (hook formulas + `hookscore.py`) and `content-research-writer` for facts with sources.
Rules:
- Length **8–10 minutes**, about 1,250–1,500 words (about 150 words a minute).
- **Hook 20–30 seconds**, no setup, the title's promise stated at once. The **title card before 0:30**.
- The biggest payoff is **teased in the first 60 seconds**.
- A new question, twist or open loop **every 60–90 seconds**. Mark these beats in the margin.
- Every fact checked against a source; list the sources at the end (they go in the description).
- End on the payoff, then one question viewers answer in the comments.
- Score 5 hooks with `.claude/skills/yt-script/hookscore.py` and keep the best; grade them again with
  `hook-machine` against hooks from real winning videos in the niche.
- Make the lines sound human with the `script` skill, then check length, timings and AI-sounding phrases with
  `python3 repos/ytb-research-skills/tools/script_check.py`.
Write `projects/<slug>/script.txt` (spoken words only) and `projects/<slug>/script_beats.md` (beats + sources).

**GATE 3:** the owner approves the script. Then ask for the voiceover:
"Ye script record karke `voice.mp3` bhejiye. Script ke shabd hubahu padhiye, wakyon ke beech halki si ruk, ek hi mic,
music ke bina." **Stop until the MP3 arrives.**

## Stage 4. Production plan (after voice.mp3 arrives)
Follow `pipeline/deepgulp/HANDOFF.md` section 4 exactly:
1. `cp -r pipeline/deepgulp/whale projects/<slug>/film`, clear the old acts, put `voice.mp3` and `script.txt` in.
   Point `skill_path.txt` at `.claude/skills/2d-animation`.
2. Transcribe (`transcribe.py`), align (`realism/wordalign.py`), set `END`.
3. Shot plan in `plan.py`, one shot per phrase, every visual starting on its word. Main engine: **TechCM 2D**
   (`2d-animation` skill). Inserts where they explain better:
   - diagrams, graphs, waves, scale comparisons: **Manim** (`repos/manim`, render with
     `xvfb-run -a manimgl scene.py Name -w --uhd`)
   - charts, counters, maps: **Remotion** skills (`remotion-maps`, `remotion-markup`) or OpenMontage's composer
   - ready effects (film grain, glitch, kinetic type): **HyperFrames** (`hyperframes-registry`)
   - also Manim Community (`repos/manim-community`, `manim -qk scene.py Name`) when its API fits better
   - ready short animations: `graph` (a number counting up with a line), `map-route` (journeys),
     `kurzgesagt` (flat space and scale shots), `breakdown` (labelled exploded views), `low-poly` (retro 3D)
   - real 3D (a creature or object turning): **Blender** headless (`blender -b`, Cycles with `use_denoising=False`)
   Inserts are rendered to MP4 and placed in the film at their word times.
4. Render stills of each act and a contact sheet.

**GATE 4:** show the contact sheet and a one-line summary per act. Wait for OK (fix what the owner flags).

## Stage 5. Render and QC
`audit.py` (0 problems) → `crash_test.py` (0 errors) → 4K render in the background → `qc_final.py`
(3840x2160, 30 fps, about -16 LUFS, voice present, 0 ms sync) → one frame per shot reviewed.
Fix problems yourself and re-render only the affected range (`--redo`). Do not hand QC to the owner.

## Stage 6. Captions and chapters
`make_srt.py` → `film_captions_en.srt`. Chapters with `/yt-chapters`, written as questions (Google key moments).

## Stage 7. Thumbnail
`vidiq_generate_thumbnail` with the best competitor thumbnail as `referenceImages`, the concept from Stage 2,
and **one change per round** (pass the last result as the next reference). The art must match the film's look.
Optionally a code-drawn version from the film's own assets (`thumb*.py` in the template). Score with
`vidiq_score_thumbnail` when available.

**GATE 5:** the owner picks the thumbnail.

## Stage 8. SEO and upload package
- Description with `/yt-seo`: the search phrase in the first line, a bullet list of what viewers learn, chapters,
  sources, 3 hashtags, one comment question.
- About 20 tags under 500 characters, top search phrases first.
- Publish **9:30 PM India time** (11:00 AM New York), scheduled a day ahead so 4K finishes processing.
- A pinned comment that asks a question from the video.
Write all of it to `projects/<slug>/youtube_upload.md`.

## Stage 9. Shorts (no new recording)
`/yt-shorts` picks 2–3 self-contained 30–60 s moments from the script. Cut the owner's own voice for those lines,
reframe the film to 9:16 (OpenMontage `auto_reframe`, or re-render the shots at 1080x1920), add big captions
(`remotion-captions` or HyperFrames). Cartoon (`cartoon-audio-short`), stickman (`directing-stickman-videos`,
styles B3/B9 need no paid API; or `stick-figure`) or 3D cartoon "what if" (`zach-d-films`) only when the owner asks
for a different look.

## Stage 10. Deliver
Push to `goshr/ai-video-studio` on a new branch `<slug>-4k` with Git LFS: the 4K MP4, SRT, thumbnail,
`youtube_upload.md`, and the Shorts. Give the raw download links
(`https://github.com/goshr/ai-video-studio/raw/<branch>/videos/<file>`). Summarise in Hinglish: what was made,
the title, the publish time.

## Stage 11. After publishing (when the owner comes back)
- Retention screenshot or CSV → `/yt-retention` and `vidiq:vidiq-retention-analysis`: where viewers leave and why.
- First 48 hours → `vidiq:vidiq-new-upload-review`.
- Comments → `/yt-comment` for replies.
- Every few videos: `channel-analysis` on the channel (which topics, hooks and formats win), and
  `breakout-detector` on a competitor that grew fast.
- Save what was learned (what worked, what to change) to memory so the next video starts better.

---

## Which skill does what (quick map)
| Need | Skills and tools |
|---|---|
| Ideas, trends | vidIQ, `/yt-viral`, `/last30days`, `agent-reach`, `content-strategy`, `outlier-pulse`, TubeLab `video-ideation`, `trend-report` |
| Competitor study | `video-breakdown`, `study`, `channel-analysis`, `breakout-detector`, TubeLab `reverse-engineer-channel` |
| Viewer questions | `vidiq_comment_insights`, `customer-research`, `last30days`, TubeLab `comment-mining` |
| Title, thumbnail | `/yt-package`, `marketing-psychology`, `vidiq_score_title`, `vidiq_generate_thumbnail`, TubeLab `title-formulas`, `thumbnail-concepts` |
| Script | `/yt-script`, `hook-machine`, `script`, `content-research-writer`, `copy-editing` |
| Main animation | `2d-animation` (TechCM) + `pipeline/deepgulp` |
| Inserts | Manim (GL and Community), Remotion skills, HyperFrames, OpenMontage, `graph`, `map-route`, `kurzgesagt`, `breakdown`, `low-poly`, Blender |
| Shorts | `/yt-shorts`, `cartoon-audio-short`, `directing-stickman-videos`, `stick-figure`, `zach-d-films` |
| SEO | `/yt-seo`, `/yt-chapters`, `vidiq_keyword_research` |
| After publish | `/yt-retention`, `/yt-comment`, `vidiq:vidiq-new-upload-review`, `channel-analysis` |
| Files, downloads | `markitdown` (PDF/Word to text for research), `yt-dlp` |
| Code checks | `ponytail-review` on big engine changes |
