---
name: "skill-all-2026"
description: "For Youtube channel all skils"
---

I want to build a set of reusable video-editing skills in Claude Code. A skill is a folder in .claude/skills/<name>/ with a SKILL.md that tells you exactly how to do one kind of edit, so I can run it later with /<name> and a clip.

Before we start:
1. Check that ffmpeg and Node are installed. Install them if they're missing.
2. Create a .claude/skills folder in this project.
3. For every skill I describe, write the SKILL.md with a short description line (when to use it), the step-by-step method, and the render settings. Include any helper scripts the skill needs inside its own folder.
4. After creating a skill, test it once on a short clip I give you and show me the result.

I'll send the skills one by one.

---

/anime-reel
Create a Claude Code skill named "anime-reel". Save it as .claude/skills/anime-reel/SKILL.md so I can run /anime-reel with a script and the voice MP3s for each line attached.

What it does: An anime-style episode with original characters drawn in code and lip-synced to your voice lines, like the Zero Se Freelance series.

Steps the skill should follow:
1. Read the script and split it into shots: who speaks, where it happens, and the camera move.
2. Draw each character in anime style (big eyes, thick clean outlines, flat colours with one shade) and save a character sheet, so they look the same in every shot.
3. Force-align every voice line and open and close each mouth with the loudness of that character's voice. Add blinks and small idle motion.
4. Add anime tricks on key lines: speed lines, impact frames, screen shake and chibi reactions.
5. Add 2–3 word captions with the spoken word in the speaker's colour, and sound effects on the hits. No background music unless I ask.
6. Render 9:16 for reels and a 16:9 copy for YouTube.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/madhubani-kahani
Create a Claude Code skill named "madhubani-kahani". Save it as .claude/skills/madhubani-kahani/SKILL.md so I can run /madhubani-kahani with a Hindi story voiceover MP3 attached.

What it does: A Panchatantra-style story told as a living Madhubani painting: double black outlines, patterned fills, fish-scale water and a red-yellow folk border.

Steps the skill should follow:
1. Transcribe the story in Devanagari and force-align every word to the voice.
2. Plan one painted scene per line: the place, the characters, and the one action that matters.
3. Paint everything in Madhubani style: bold black double outlines, flat red, yellow, indigo and green, every shape filled with line patterns, inside a thick decorated border.
4. Animate small things on the spoken word: the monkey jumps, the crocodile's jaw snaps, the water ripples.
5. Put dialogue in speech bubbles that pop in on the first spoken word of each line.
6. Render 1920×1080.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/katha-video
Create a Claude Code skill named "katha-video". Save it as .claude/skills/katha-video/SKILL.md so I can run /katha-video with a 60–90 second pravachan MP3 attached.

What it does: A pravachan clip turned into an animated story: the characters act out the kahani, the speaker talks from a lip-synced corner badge, and Hindi captions follow every word.

Steps the skill should follow:
1. If music or noise sits behind the voice, separate the vocals with demucs.
2. Transcribe in Devanagari with whisper (large-v3), then stop and show me the text so I can correct wrong words.
3. Force-align the corrected text and make a mouth-open curve from the voice loudness.
4. Plan 20–26 shots in 6–8 chapters with Hindi titles and show me the shot list before writing any code.
5. Draw the speaker with respect (never comic) on a golden seat with a starry backdrop, plus the story's cast, in a flat Indian cartoon style.
6. Captions in 3–5 word Hindi chunks with the spoken word in a marigold pill, a chapter chip top-left, and a 9:16 version with the speaker below the story.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/lyric-video
Create a Claude Code skill named "lyric-video". Save it as .claude/skills/lyric-video/SKILL.md so I can run /lyric-video with a song MP3 and its lyrics, one sung line per row attached.

What it does: A hand-drawn crayon lyric video on a dark chalkboard: every word writes on as it's sung, and each line gets its own little drawing.

Steps the skill should follow:
1. Separate the vocals with demucs, force-align the lyrics to them, and find the beats with librosa.
2. Write each word on letter by letter at its exact sung time, in mixed playful fonts and a pastel crayon palette on a dark navy board.
3. Mask every stroke with a crayon grain texture and re-jitter it 8 times a second, so it looks hand-drawn.
4. Draw one simple doodle per line, stroke by stroke: a moon, a globe, a lightning bolt, a heart tunnel.
5. Pop and shake on the beats, and clear the board just before the next line starts.
6. Render 16:9 with the song as AAC 256k.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/watercolor-map
Create a Claude Code skill named "watercolor-map". Save it as .claude/skills/watercolor-map/SKILL.md so I can run /watercolor-map with two places, like “Bengaluru → California” attached.

What it does: A painted watercolor world map: a pin drops on the start city, a plane flies the real great-circle route, and the destination washes in with colour.

Steps the skill should follow:
1. Set up a Remotion project with d3-geo, topojson-client and world-atlas.
2. Fit a map projection around the route and paint every country as an uneven watercolor wash using SVG turbulence, displacement and edge-pooling filters, with paper grain on top.
3. Draw the great-circle route with d3's geoInterpolate and fly a small plane along it, turned to its heading, leaving a dashed red trail.
4. Camera: start close on the first city, zoom out to follow the plane, then zoom into the destination.
5. Add handwritten labels for both places, a running km counter, and an end title card.

Every time it runs:
- Build it in Remotion. Animate only with useCurrentFrame() and interpolate(), never CSS animations.
- Use real map data (world-atlas) and the real great-circle route, never a hand-drawn line.
- Show me 5 stills across the video before the full render.
- Render 1920×1080 at 30 fps, and a 1080×1920 version if I ask.

---

/news-report
Create a Claude Code skill named "news-report". Save it as .claude/skills/news-report/SKILL.md so I can run /news-report with a news topic or 2–3 article links attached.

What it does: A Hinglish tech-news report in Fireship style: flat dark background, screenshot cards with red boxes and highlights, memes, and a hard cut every two seconds, with you as the anchor.

Steps the skill should follow:
1. Read the links, fact-check every claim, and write a 60-second Hinglish script: a BREAKING cold open, 2–3 stories, and a comment-keyword CTA. Give it to me ready for ElevenLabs v3 (Hindi in Devanagari, brand names in English, [tone] tags).
2. When I send the voice MP3, force-align it and plan a hard cut every 1.5–3 seconds.
3. Recreate each source as a flat card (release notes, pricing table, leaderboard, tweet) on #242021, with a thin red box and an orange highlighter on the key line, then a zoom-in.
4. In the 9:16 version, put my face cutout at the bottom, changing expression with the tone of each line.
5. Add sound effects on the same cues (whoosh on cuts, ding on numbers, a sting on BREAKING) and credit every source on screen.
6. Render 9:16 and 16:9.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/talking-head-edit
Create a Claude Code skill named "talking-head-edit". Save it as .claude/skills/talking-head-edit/SKILL.md so I can run /talking-head-edit with a 9:16 talking-head clip attached.

What it does: Your raw clip, fully edited: captions on every word, the screen splits into two windows to show what you're talking about, and demo videos play full screen. Your face is never re-coloured.

Steps the skill should follow:
1. If it's iPhone HDR footage, convert it with Apple's avconvert. Never use an ffmpeg colour filter, and never change brightness or grade my face.
2. Start on my full face. When I name a thing, move me into the bottom window and show it in the top window (image, GIF, website scroll, PDF pages), with 20 px rounded corners and no gap at the bottom.
3. When I say “main dikhata hoon” or “dekho”, pause my clip, play the demo video full screen, then carry on.
4. Use 2–3 word captions with the spoken word in light blue, in my palette: deep green #1f3a2c and light blue #a8ecfc.
5. End with a comment-keyword CTA: a comment box typing the word, then a DM bubble.

Every time it runs:
- Transcribe my audio with word-level timings, so every graphic lands on the word I say.
- Keep text out of the top 250 px and the bottom 420 px (Instagram buttons and caption).
- Render a 1080×1920 MP4 at 30 fps with my original audio. Never re-grade or filter my face unless the skill says so.
- Show me 3 snapshots before the final render, and ask before overwriting files.

---

/podcast-explainer
Create a Claude Code skill named "podcast-explainer". Save it as .claude/skills/podcast-explainer/SKILL.md so I can run /podcast-explainer with a 45–90 second podcast clip (MP3) attached.

What it does: A podcast clip turned into an animated explainer, like the Raj Shamani “Two Winners” video: simple stick-figure metaphors for every idea, bold kinetic captions, and the host drawn as a cartoon in a live corner window.

Steps the skill should follow:
1. Transcribe the clip and force-align every word. Split it into 6–10 ideas and give each one a short chapter chip (01 NO BACKUP, 02 NO PLAN B…).
2. For each idea, design one simple visual metaphor on a warm off-white background: a tightrope with no safety net, a crossed-out word, a line chart that turns around, two figures compared side by side.
3. Draw the host as a flat cartoon (same face, beard and outfit every time), lip-synced to the voice, sitting in a small LIVE window in the top corner. Open and close on a big shot of him at his desk.
4. Captions: 3–4 words, bold condensed caps, the spoken word in yellow and key words in a red pill.
5. End on a big quote card with the main line and the podcast's credit.
6. Render 16:9, plus a 9:16 version with the visuals in the top half and the host below.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/podcast-comic
Create a Claude Code skill named "podcast-comic". Save it as .claude/skills/podcast-comic/SKILL.md so I can run /podcast-comic with the podcast clip (MP3 or MP4), the transcript in Devanagari, and 1–2 screenshots of the guest and studio attached.

What it does: A podcast clip retold as a 9:16 comic book, like the Raj Shamani “ladke ko kab jaanoge” reel: the guest drawn in the studio below (bookshelf, Break the Cage poster, mic), and a new comic panel slams in on top for every point he makes, with a burst word and Hindi speech-bubble captions.

Steps the skill should follow:
1. Split the transcript into one row per point, and force-align every word (torchaudio MMS_FA). If a line looks squeezed, re-align it inside its own time window.
2. Draw the guest as a comic character that looks like the screenshot: hair, beard, outfit, and the studio behind him (bookshelf, poster, framed wall, mic). Lip-sync him to the audio and switch his mood per line: calm, smile, angry, sad.
3. Top panel: a new comic panel for every point (TEST #1, TEST #2 … then FINAL VERDICT), each with its own halftone colour, a drawing for that point and a burst word that pops on the key word with a sound effect.
4. Captions: a white speech bubble on the seam between the two panels, 2–3 words, only the spoken word in red, the tail pointing at the guest.
5. Keep everything inside the Instagram safe zone. Render 1080×1920 at 30 fps.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/hindi-lyric-video
Create a Claude Code skill named "hindi-lyric-video". Save it as .claude/skills/hindi-lyric-video/SKILL.md so I can run /hindi-lyric-video with a Hindi song MP3 and its lyrics in Devanagari, one line per row attached.

What it does: A calm Hindi lyric video like Banjaare's “Barsaat”: Devanagari lines write on over old paper while rain falls and footprints walk across the page with the song.

Steps the skill should follow:
1. Separate the vocals with demucs and force-align the Devanagari lyrics to them (romanise each word for the aligner, keep Devanagari on screen).
2. Background: aged paper texture with soft vignette and light rain streaks that never stop.
3. Write each line on letter by letter at its sung time in a clean Devanagari font, in ink, slightly offset from the line before, like handwriting on a diary page.
4. Footprints walk across the page in time with the beat, and every new verse moves the camera slowly along the path.
5. Add small story moments on key words (an umbrella, a train, a lamp), drawn in the same ink style.
6. Render 16:9 with the song as AAC 256k.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/pusho-reel
Create a Claude Code skill named "pusho-reel". Save it as .claude/skills/pusho-reel/SKILL.md so I can run /pusho-reel with a Puneet Superstar audio clip (MP3) attached.

What it does: A Puneet Superstar “Baba Pusho” cartoon reel with the full class: Baba Pusho teaching, his students reacting, Hindi captions on every word, a new scene for every line.

Steps the skill should follow:
1. Transcribe the Hindi in Devanagari with whisper (large-v3), stop and let me fix wrong words, then force-align the corrected text.
2. Use one fixed cast and keep it identical in every episode: Baba Pusho (long white beard, dark cap, saffron shawl) and his students (a footballer in a #7 jersey, a young man in a kurta, an old bearded baba, a Greek marble bust).
3. Plan one scene per line: the classroom with a chalkboard titled “पुशो ज्ञान केंद्र”, temples, a sunset lake, a bridge, a living room. Pusho's mouth moves with the voice, and the students react (laugh, shock, nod).
4. Add a small “पुशो वाणी” badge top-left and pop stickers on key words (RED FLAG, अभागा, 100% STEEL).
5. Captions: Hindi, 3–5 words, spoken word in yellow, on a dark band at the bottom.
6. Render 16:9 and a 9:16 version.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/titan-anime
Create a Claude Code skill named "titan-anime". Save it as .claude/skills/titan-anime/SKILL.md so I can run /titan-anime with a script and the voice MP3s for each line attached.

What it does: An anime episode set in an Attack on Titan-style world: giant walls, green capes, horses, flags and titans, with your own original characters telling the story.

Steps the skill should follow:
1. Read the script and plan shots in a walled-city world: wall tops at sunset, a gate, a training ground, a castle in the clouds, titans peeking over the wall.
2. Design original characters (never copy real anime characters): anime faces, green capes with a wing emblem, brown harness straps. Save a character sheet so they look the same in every shot.
3. Use the world as metaphors for the lesson: the wall is the limit you break, the gate opens when you succeed, the Survey Corps flag is your mission.
4. Lip-sync every voice line, add speed lines, impact frames and shake on the big moments, and a horse ride for the “mission” beat.
5. Captions: 2–3 words with the spoken word in the speaker's colour, plus a small episode badge (ZERO SE FREELANCE · EP 3).
6. Render 9:16 for reels and a 16:9 copy.

Every time it runs:
- Draw everything in code (an HTML canvas rendered frame by frame in headless Chrome, encoded with ffmpeg). No stock footage or image generators, so the look is the same every time.
- Time every word with forced alignment (torchaudio MMS_FA). Never guess timings.
- Show me a contact sheet of stills before the full render, and ask before overwriting files.
- Render the MP4 with the original audio, plus a 720p copy under 20 MB for WhatsApp.

---

/personal-explainer
Create a Claude Code skill named "personal-explainer". Save it as .claude/skills/personal-explainer/SKILL.md so I can run /personal-explainer with your voiceover MP3, the topic, and any source links attached.

What it does: An explainer in your own voice, like “How will the Tesla
