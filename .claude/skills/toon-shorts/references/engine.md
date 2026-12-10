# The 3D cartoon engine (three.js + Remotion) — builder's guide

Read this fully before building a video. The engine is the "cartoon-3d-short" bridge engine: 2D bean-head character
cards drawn with Canvas2D, standing inside a code-built, ink-outlined 3D world, filmed by keyframed cameras.
`references/cartoon-3d-short-original.md` is the original skill text (look values, gotchas). This file is the
practical "how do I make a NEW story with it" guide, written after six finished shorts.

## 1. Where things are
- `PROJECT` = the Remotion project (toon-shorts.json `project`, e.g. `G:\Ricks Clips\cartoon3d`).
- Each video = one folder `PROJECT/src/videos/<slug>/` (a complete copy of the engine; edit freely, never touch other
  videos) + `PROJECT/public/<slug>/voice.wav, words.json`.
- `src/Root.tsx` is GENERATED from `PROJECT/videos.json` by `tools/new_video.py` — never hand-edit it.
- Workspace folder `WS/<slug>/`: SCRIPT.md, SHOTMAP.md, voice/, audio/, qa/, final mp4s, UPLOAD.md.
- Worked examples (full code + script + cues + sfx prompts): `ENGINE/examples/<name>/code|story`, and the same code in
  `PROJECT/src/videos/<name>/` if the project already has it.

| example | world | reuse it for |
|---|---|---|
| `windows` | old European river town, 5 hero houses on the quay, bricks laid in windows, dark interior room set | any town story, building changes, interiors |
| `pee` | town restyled as Rome: columned palace/temple with painted hall, fullery tubs, jars, Paris urinal, Colosseum ring | ancient cities, palaces, temples, close-up object gags (coin) |
| `rats` | colonial yellow town, sewer tunnel set, bounty desk, rat cards (with/without tail), chalkboard, burning row | colonial/1900s towns, underground, animals as cards, analogy gags |
| `emu` | NO town: open farmland (`farm.ts`): wheat, red dirt road, fences, gum trees, farmhouse, truck, guns, crest wall | countryside, deserts, battles in the open, vehicles, animals |
| `stink` | Victorian London, Parliament, Thames turning brown, stink FX, curtains, tunnels | rivers, smells, government buildings |
| `bridge` | the original: soldiers marching over an iron chain bridge that collapses | crowds marching, structures that break |

Pick the CLOSEST example as `--base` for `new_video.py`; then rewrite its story. Do not start from scratch.

## 2. How a frame is made
`Bridge.tsx` (composition) → builds `World` (world.ts) once → for each frame `f`:
1. `layersAt(f)` (story.ts) → which shot(s) are visible (crossfades from `XFADE`).
2. `camAt(id, f)` → camera {pos, look, fov (vertical, degrees), roll}; `kickAt` adds impact shakes.
3. `world.update(id, f, cam, scene)` poses the world for that shot: light preset (`LIGHTS`/`LOOK` in lights.ts),
   sun frozen per shot (`sunAz/sunEl` in the shot def), sky, water, per-shot toggles (props visible/hidden, growing
   piles, moving vehicles…).
4. `stage(id, t, b, cam)` (cast.ts) returns `{places, fx}`: every character card and FX card for this shot at time
   `t = f/30`. Cards always face the camera and are lit by the scene sun.
5. Post: ink outline pass → lens blur (`dofAt`) → bloom → tone map → grade. Flash at `FLASH_AT`.

Everything is a pure function of the frame number (no randomness, no time) — stills and renders always match.

## 3. Units, axes, framing math
- Metres, y up. Ground/quay level `D0 = 6.0` in the town examples (water at y≈0). An adult card is ~2.16 m tall
  (1000 design units × `SU = 0.00216`), the face sits ~1.62 m above the feet.
- Town examples: river runs along x; the near quay fronts are at `FRONT_Z = -36.5`, hero houses at x −22 … −64 (`HEROES`),
  bridge across the river near x≈0 (z ±27). Far-away "sets" (rooms, Paris street, Colosseum, sewer) are placed hundreds
  of metres away (e.g. z −600) so they never appear in other shots.
- Portrait 1080×1920: `fov` is VERTICAL. Visible half-width at distance d = `d·tan(fov/2)·0.5625`. With fov 40 at 4 m
  you see only ±0.82 m sideways — two people standing 2 m apart do NOT fit. Always compute this before placing people.
- Medium close-up of one adult: camera ~2.6–3.2 m away, y = D0+1.6–1.75, look at D0+1.35–1.45, fov 38–42.
  Two-shot: 4–5 m, fov 42–48. Wide street: 12–20 m, fov 45–55. Aerial: 40–70 m up, fov 45–50.
- Nothing closer than ~2 m to the lens (it becomes a huge cut-off blob), unless it is a deliberate foreground prop.

## 4. story.ts — the timeline (rewrite this first)
- `TOTAL` = round((last word end + 0.5) × 30). `FPS = 30`.
- `SHOTS`: `sh(id, a, b, crowd, {light, sunAz, sunEl, ...toggles})` — frames [a, b). One shot per spoken idea, cut
  0–3 frames BEFORE the word that starts the idea (use `words.json`; helper `W(t) = round(t*30)`). 14–19 shots per short;
  no shot longer than ~5 s without a camera change inside it.
- `crowd` = the key that cast.ts `stage()` switches on (name it after the beat: "hook", "tax", "coin"…).
- `light`: "day" or "golden" (sunset). Use golden for ending/emotional beats only; it tints everything orange/violet.
- `XFADE {shotId: frames}`: crossfade INTO that shot (place/time jumps). `FLASH_AT`: white flash at the end of the hook.
- `CAMS[id]`: list of keys `{f, dur?, cut?, s: (f) => Shot}`. `cut:true` jumps, otherwise glides over `dur` frames
  (smootherstep). Helpers: `dolly(pos, look, k)` (k from `pushK(f, f0, rate, punch)` = slow push-in), `zoom(...)`.
  EVERY hold must creep (push-in 0.15–0.35 %/frame; 0.6 % on punch words) or QA flags it as frozen.
- `KICKS [[t, strength]]`: flip-shake on impacts (gunshot, slam, stomp), 0.3–0.7.
- `DOF [{f, cInf, focus?}]`: lens blur px. Close-ups 12–16, medium 8–12, wides/aerials 0. Focus on the speaker's eyes.
- `FOREGROUND`: optional near props for depth (≤1/3 of shots).
- Story constants (positions of sets/props/people) live here too, so build.ts, world.ts and cast.ts share them.

## 5. build.ts / world.ts — the world
- `buildTown(root, kit, rays)` builds the town once (houses via `house(b, x, z, yaw, w, d, h, styleIndex)`, quay, river,
  bridge, trees). Restyle by changing `STYLES` colours, roofs, and `paint.ts` textures (Canvas2D painted textures with
  `ctex(key, w, h, draw)`).
- Geometry helpers: `Batch` merges many meshes per material: `b.add(geometry, material, matrix4?)`,
  `b.addObject(obj, matrix4)`, then `b.build(parentGroup)`. `boxGeo(V(x0,y0,z0), V(x1,y1,z1), tile)` makes a box,
  `quad`, `tri`, `lam(key, () => ({color}))` cached Lambert materials, `twoTone` shading (shade.ts),
  `ctex(key, w, h, (g, rnd) => {...})` painted Canvas2D texture, `rep(tex, x, y)` repeat, `rng(seed)`.
  The `M4(x,y,z, ry, sx,sy,sz)` matrix helper at the top of emu/farm.ts is handy.
- New sets: write a function returning a `THREE.Group` (see `roomGroup`, `temple`, `tunnelGroup`, `farm.ts`) and add it
  in world.ts; toggle `.visible` per shot in `world.update`. Far sets need their own ground.
- Per-frame changes (a pile growing, bricks rising, a truck driving) = set position/scale/visible in `world.update`
  from shot id + time. Keep them deterministic.
- Open-land stories: copy `emu` (farm.ts replaces the town completely).
- `kenney` GLB kit files are NOT installed: kit loads fail silently and return null — never depend on them; build props
  from boxes/cylinders/lathe shapes.

## 6. toon.ts / cast.ts — characters and FX
- `Outfit` = `{jacket, pants, boots, hat?, hair?, moustache?, skin?, build?: "adult"|"stout"|"kid", toga?, wreath?, stripes?...}`.
  Make one constant per role (e.g. `VESPASIAN`, `TAXMAN`, `FRENCH`). Hats are drawn in `bodyFront`/`bodySide` by
  name — add a new hat by adding a branch there (copy an existing hat's code).
- `Expr`: neutral, stern, grin, laugh, whistle, nervous, shock, relief, relief_open, dazed, pained, smile,
  smile_closed, lick, gag, sniff, worried. Add new ones in the face library if needed.
- `Prop` (held items): hammer, shovel, coin, coinNose, jar, tablet, paper, net, bucket, hanky… add new ones in the
  prop switch of `bodyFront`.
- `FrontOpts`: `{mode: "stand"|"stroll"|"march"|"sit"|"fall", expr, prop, wave, look, tilt, headTilt, facing, phase}`.
- In cast.ts `stage()`: `switch (shot.crowd)`; place people with
  `put(out, cam, t, uniqueId, who, x, y, z, {mode, expr, prop, phase: walkPhase(t, speed, i)}, {side?, mirror?})`.
  Unique id per person per shot (blinks/seeds come from it). Expressions change `LEAD` (2 frames) before the word.
- Animals/objects as cards: write a `fxSomething(p: Pen, ...)` drawing in toon.ts (see `fxCoins`, rats in rats/toon.ts,
  emus in emu/toon.ts, `fxFly`, `fxStink`) and push `{key, cw, ch, draw, x, y, z, w, h, flat?, rot?}` into `out.fx`.
  The `key` must change whenever the drawing changes (it is the texture cache key; quantise animation with `q()`).
- Crowds: loops with deterministic jitter `hh(i, seed)`; 6–20 people make a street look alive.
- Contact shadows: `blob()` under every standing card (put() does it by default).

## 7. Build loop (what the shot-builder agent does)
1. Copy base (`new_video.py`), read SCRIPT.md + words.json, write `WS/<slug>/SHOTMAP.md`: table of shots with frames,
   the spoken words, location, who/what is on screen, camera, gag. Every spoken noun that can be shown IS shown.
2. Rewrite story.ts (TOTAL, constants, SHOTS, CAMS, KICKS, DOF), then world/build additions, then toon.ts (outfits,
   FX drawings), then cast.ts `stage()` cases. Delete or leave unused old cases — but the old story's sets must not
   appear on screen.
3. `npx tsc --noEmit -p .` in PROJECT — fix errors in YOUR folder (ignore other folders' old errors, and the known
   harmless `Bridge.tsx ... Element | null` errors that every copy has; stills/renders work with them).
4. `python tools/stills.py --ws WS --slug <slug> --tag r1 --every 45` → Read the sheet → fix → `--tag r2` (only the
   frames you changed via `--frames`) … until the QA checklist (`references/qa.md`) passes.
5. Audio: `audio/sfx.json` + `audio/cues.txt` (references/audio.md) → `gen_audio.py` → `mix.py`.

## 8. Pitfalls seen in real builds (check every one)
- Camera framing in portrait (section 3): people cut off at the frame edge, coins out of frame, two-shots too wide.
- A prop or character < 2 m from the lens = huge blob. Re-check after every camera change.
- Big flat dark rectangles (open doorways, arches, tunnel mouths) read as empty voids: paint an interior behind them
  (pee `hallTex`) or reframe.
- Purple/violet shading on bricks and golden shots too saturated: lighten shade colours in lights.ts for that set.
- Subjects too small in wides (rats, emus) — on the line that names them, cut to a closer shot.
- Leftover sets from the base example appearing in the background (old houses, old props): hide them.
- Ground planes showing through underground/interior sets: cut a hole or move the set far away.
- Each still takes 5–15 s (more when other renders run). Bundling copies `public/` into the temp folder each run —
  the tools put temp on the workspace drive and delete bundles; never point TEMP at a nearly full C: drive.
- In JS strings use forward slashes for Windows paths (`\r` in "G:\remotion" becomes a carriage return).
- Remotion writes a voice-only audio track; `render.py` replaces it with mix.wav.
