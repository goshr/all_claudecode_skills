

# ================================================================= captions (one short line, timed to the words)
CUES = [(0.00, "That McDonald's"), (0.72, "Monopoly prize"), (1.44, "you never won?"), (2.24, "It was gone"), (2.80, "before you ever"),
        (3.28, "bought the fries."), (4.34, "Watch one man"), (5.06, "in the next ten seconds."), (6.16, "Almost everyone"),
        (6.88, "misses him."), (7.92, "The million-dollar pieces"), (9.20, "were locked"), (9.52, "in sealed envelopes."),
        (10.64, "Guarded by an ex-cop."), (12.08, "Head of security."), (13.20, "Jerry Jacobson."), (14.40, "His job?"),
        (15.04, "Stop cheaters."), (16.08, "Everyone trusted him."), (17.60, "But big winners"), (18.48, "kept popping up,"),
        (19.44, "all strangely connected."), (21.04, "Did you catch the clue?"), (22.40, "Only one man touched"),
        (23.60, "those envelopes."), (24.48, "On work trips,"), (25.28, "Jerry took them"), (25.92, "into airport bathrooms,"),
        (26.96, "and walked out"), (27.52, "with the million-dollar"), (28.32, "pieces in his pocket."), (29.68, "He sold them to friends."),
        (31.04, "Over $24 million"), (32.64, "in prizes."), (33.68, "So how do you catch"), (34.72, "the man"), (35.04, "who IS security?"),
        (36.56, "In 2000,"), (37.36, "a mystery caller"), (38.24, "told the FBI:"), (39.20, "it's rigged…"), (40.00, "by \"Uncle Jerry.\""),
        (41.36, "He got 37 months."), (42.72, "And that prize"), (43.36, "you never won?"), (44.24, "Now you know"), (44.64, "where it went.")]


def _words():
    import json, os
    return json.load(open(os.path.join(os.path.dirname(__file__), 'words.json')))


def _cue_ends():
    words = _words()
    out = []
    for i, (s, txt) in enumerate(CUES):
        nxt = CUES[i + 1][0] if i + 1 < len(CUES) else DUR
        last = max([w['e'] for w in words if s - 0.05 <= w['s'] < nxt - 0.05] or [s + 0.8])
        out.append((s, min(nxt, last + 0.45) if i + 1 < len(CUES) else DUR, txt))
    return out


def _check_wide(cues):
    from engine import cap_width
    for s, e, txt in cues: assert cap_width(txt) <= 980, txt
    return cues


CUE_T = _check_wide(_cue_ends())


def caption_at(t):
    for s, e, txt in CUE_T:
        if s <= t < e: return txt
    return None


# ================================================================= countdown (5.7 -> 15.7 s: "the next ten seconds")
def overlay(f, t):
    if 5.7 <= t < 16.2:
        n = max(0, 10 - int(t - 5.7))
        k = pop(u(t, 5.7, 0.3)) * (1 - ease(u(t, 15.9, 0.3)))
        cx, cy, r = 115, 250, int(68 * k)
        if r < 4: return
        d = ImageDraw.Draw(f)
        d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(23, 19, 25, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 40, 36, 255))
        frac = (t - 5.7) % 1
        d.arc((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * (1 - frac), fill=(250, 244, 230, 255), width=7)
        ui_text(f, str(n), cx, cy, int(70 * k) if k > 0.2 else 14, WHITE)
        UIBOX.pop()


# ================================================================= whip transitions, impact shake + flash
CUTS = [sh['t0'] for sh in SHOTS[1:]]
impact(9.68, 10); impact(39.44, 16); impact(41.45, 18); impact(30.3, 8)


def fx_post(frame, t):
    import numpy as np
    for b in CUTS:
        d = abs(t - b)
        if d < 0.09:
            k = int(70 * (1 - d / 0.09))
            a = np.asarray(frame.convert('RGB'), np.float32)
            acc = np.zeros_like(a)
            steps = range(-k, k + 1, max(1, k // 6))
            for s_ in steps: acc += np.roll(a, s_, axis=1)
            frame = Image.fromarray((acc / len(steps)).astype(np.uint8)).convert('RGBA')
            break
    for t0, k in SHAKES:
        if 0 <= t - t0 < 0.35:
            amp = k * math.exp(-(t - t0) * 10)
            dx, dy = amp * math.sin(t * 90), amp * math.cos(t * 70)
            m = 30
            frame = frame.crop((m + dx, m + dy, W - m + dx, H - m + dy)).resize((W, H), Image.BICUBIC)
    for t0 in FLASH:
        if 0 <= t - t0 < 0.15:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(150 * (1 - (t - t0) / 0.15))))
            frame = frame.copy(); frame.alpha_composite(fl)
    return frame


# ================================================================= frame
def shot_at(t):
    for sh in SHOTS:
        if sh['t0'] <= t < sh['t1']: return sh
    return SHOTS[-1]


def render_frame(t):
    sh = shot_at(t)
    cam = clamp_cam(sh['cam'].at(t), sh['world'])
    FACES.clear(); UIBOX.clear(); FC.clear()
    frame = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img, res = WORLD(sh['world'])
    blit_world(frame, img, res, cam)
    sh['draw'](frame, t, cam)
    overlay(frame, t)
    frame = fx_post(frame, t)
    txt = caption_at(t)
    frame = film_look(frame, t).convert('RGBA')
    if txt: draw_caption(frame, txt)
    return frame.convert('RGB')
