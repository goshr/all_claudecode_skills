# Frame QA checklist (stills sheets and the final render check)

Look at every contact sheet with the Read tool. A shot passes only if ALL are true:

## Story
1. The frame shows what the voice says at that moment (check SHOTMAP: frame → words). Named things are visible.
2. The hook frame (frame ~20) alone makes someone stop scrolling: big clear character + the absurd object.
3. Gags read without text (a coin at a nose, a tailless rat, a smashed table).

## Framing
4. Main subject fully in frame (head + hat not cut; feet may be cut in close-ups). Nobody important sliced by the edge.
5. Nothing huge and blurry near the lens (< 2 m) unless it is a designed foreground prop.
6. Subjects big enough: a named animal/object must cover > 4 % of the frame on its line.
7. No empty or near-empty frames; streets have people, wides have life.

## Look
8. No large flat dark rectangles (open doors, arches, tunnels) — paint an interior or reframe.
9. Colours: no lavender faces, no purple bricks, no crushed blacks; golden light not neon orange.
10. Sets from the base example do not leak into the background.
11. Characters stand ON the ground (contact shadow), not floating or sunk.
12. No z-fighting / flicker stripes, no missing textures (white/black slabs), no ground showing through interiors.

## Motion (needs 2+ stills per shot or the render)
13. Holds creep (no frozen span ≥ 0.6 s in render_report.txt).
14. No black frames except intentional; flash only at FLASH_AT.

## Sound (render_report.txt)
15. Loudness −14 ±1 LUFS; voice clearly on top (listen to 2 spots if possible: hook + a loud SFX moment).

## How to report problems (frame-qa agent output)
For each problem: `frame | what is wrong | likely cause | concrete fix (file + change)`. Order by severity.
End with PASS (no blocking issues) or FAIL (list blocking ones). Blocking = 1, 4, 5, 6, 8, 12, 13.
