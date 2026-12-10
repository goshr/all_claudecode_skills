# all_claudecode_skills

Every Claude Code skill and tool used for the YouTube channel **@deepgulp**, in one repo, plus one command that
runs them all in order.

## Use it

1. Start a Claude Code session with this repo (web, mobile or desktop).
2. First time in that session: say **"skills setup"** (Claude runs `bash .claude/skills/setup.sh`).
3. Type:

```
/all_claudecode_skills why the ocean's deepest fish has no eyes
```

Leave the topic empty to get 10 ranked ideas first.

## What happens (Hinglish: kya kya hoga)

| # | Stage | Kaun karta hai | Aap kab bolte hain |
|---|---|---|---|
| 1 | Topic research: competitor, search volume, viewer questions | Claude (vidIQ, yt-viral, last30days, agent-reach) | Angle pasand? |
| 2 | Title + thumbnail idea pehle | Claude (yt-package, vidIQ title score) | Title OK? |
| 3 | Script 8–10 min, hook 20–30 s, twist har 60–90 s | Claude (yt-script, content-research-writer) | Script OK? |
| — | **Voiceover record karna** | **Aap** | voice.mp3 bhejiye |
| 4 | Shot plan + stills | Claude (2d-animation, Manim, Remotion, HyperFrames) | Look OK? |
| 5 | 4K render + QC | Claude | — |
| 6 | Captions SRT + chapters | Claude (yt-chapters) | — |
| 7 | Thumbnail | Claude (vidIQ generate) | Thumbnail chuniye |
| 8 | Description, tags, publish time | Claude (yt-seo) | — |
| 9 | 2–3 Shorts aapki hi awaaz se | Claude (yt-shorts) | — |
| 10 | GitHub par download links | Claude | — |
| 11 | Publish ke baad retention aur comments | Claude (yt-retention, yt-comment) | Screenshot bhejiye |

## Layout

```
.claude/commands/all_claudecode_skills.md   the /all_claudecode_skills command
.claude/skills/all-claudecode-skills/        the master pipeline (all stages and rules)
.claude/skills/                              168 skills, loaded automatically
.claude/agents/                              6 TubeLab research agents
.claude/skills/setup.sh                      one-time setup per session
pipeline/deepgulp/                           TechCM film engine, the whale and Mariana films, HANDOFF.md
repos/                                       source of each tool repo
projects/                                    new videos are made here
```

## Sources (each keeps its own licence)

| What | From | Where here |
|---|---|---|
| YouTube skills (yt-*) | github.com/Jakeschincariol/youtube-agent-skill | skills + repos/youtube-agent-skill |
| Agent Reach | github.com/Panniantong/agent-reach | skill + repos/Agent-Reach |
| Ponytail | github.com/DietrichGebert/ponytail | skills + repos/ponytail |
| Cartoon shorts | owner's upload | skill cartoon-audio-short + repos/cartoon-audio-short |
| Stickman Video Director | github.com/kaomei/stickman-video-director | skill directing-stickman-videos (README showcase media left out, 374 MB) |
| Awesome Claude Skills | github.com/ComposioHQ/awesome-claude-skills | 26 skills + repos/awesome-claude-skills (832 Composio app skills kept in the repo, not loaded) |
| last30days | github.com/mvanhorn/last30days-skill | skill + repos/last30days-skill |
| Marketing skills | github.com/coreyhaines31/marketingskills | 53 skills (seo-audit renamed marketing-seo-audit) + repos/marketingskills |
| Claude SEO | github.com/AgriciDaniel/claude-seo | repos/claude-seo, installed by setup.sh |
| HyperFrames | github.com/heygen-com/hyperframes | 9 core skills (full repo 351 MB, CLI comes from npx) |
| Remotion | github.com/remotion-dev/remotion | 14 official skills (full source repo left out) |
| ManimGL | github.com/3b1b/manim | repos/manim, installed by setup.sh |
| OpenMontage | github.com/OpenMontageInc/OpenMontage | repos/OpenMontage, set up by setup.sh |
| TechCM 2D animation, skill-all-2026 | owner's own skills | skills 2d-animation, skill-all-2026 |
| YouTube research skills | github.com/Mohcen56/ytb-research-skills | 11 skills (research, analyse, about-me, script ...; paths point to repos/ytb-research-skills) + repos/ytb-research-skills |
| TubeLab YouTube research | github.com/TubeLabHQ/youtube-research-skills | 18 skills + 6 agents (need the paid TubeLab connector) + repos/tubelab-youtube-research-skills |
| yt-dlp | github.com/yt-dlp/yt-dlp | repos/yt-dlp, installed by setup.sh |
| MarkItDown | github.com/microsoft/markitdown | repos/markitdown, installed by setup.sh |
| OpenMotion | github.com/nexu-io/openmotion | skill openmotion (needs its cloud MCP; full repo 280 MB left out) |
| video-shotcraft | github.com/Vincentwei1021/video-shotcraft | skill video-shotcraft (link to repos/video-shotcraft) |
| Claude animation skills | github.com/artemnovitckii/claude-animation-skills | 11 skills (/graph, /map-route, /stick-figure ...; links to repos/claude-animation-skills), kit set up by setup.sh |
| Manim Community | github.com/ManimCommunity/manim | repos/manim-community, installed by setup.sh (command `manim`) |
| Blender | github.com/blender/blender | Ubuntu package installed by setup.sh (source not kept, several GB) |
| FFmpeg | github.com/FFmpeg/FFmpeg | release n9.1 built by `bash .claude/skills/setup.sh --ffmpeg` (source not kept, 1 GB) |
