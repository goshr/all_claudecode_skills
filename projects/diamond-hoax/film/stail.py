

# ================================================================= captions (one short line, timed to the words)
CUES = [(0.00, "You'd never lose"), (0.88, "$500,000"), (2.48, "to 2 cousins,"), (3.68, "would you?"), (4.24, "In 1872,"),
        (5.52, "top bankers did."), (6.96, "Almost nobody"), (7.68, "sees why."), (8.48, "Can you,"), (9.04, "before the end?"),
        (10.00, "The lie is in"), (10.88, "the next ten seconds."), (11.84, "Almost everyone"), (12.72, "misses it."), (13.76, "1872."),
        (14.96, "Two Kentucky cousins"), (16.00, "walk into"), (16.48, "a San Francisco bank"), (17.44, "with a leather bag."),
        (18.40, "Inside:"), (19.04, "diamonds,"), (19.68, "rubies"), (20.24, "and sapphires"), (21.12, "from one secret field"),
        (22.56, "out West."), (23.44, "Charles Tiffany"), (24.40, "himself checks them."), (25.50, "A hundred and fifty"),
        (27.01, "thousand dollars."), (27.76, "The bankers' own expert"), (28.88, "calls the field"), (29.60, "\"wonderfully rich.\""),
        (30.72, "Generals and bankers"), (31.92, "pile in."), (32.72, "The cousins"), (33.36, "cash out."), (34.00, "Did you catch the lie?"),
        (35.52, "Diamonds, rubies"), (36.40, "and sapphires"), (37.12, "never grow"), (37.60, "in the same ground."), (38.72, "Who saw it?"),
        (39.52, "A young"), (39.92, "government geologist."), (41.28, "He found a diamond"), (42.16, "balanced"), (42.64, "on a thin rock."),
        (43.60, "Nature can't do that."), (44.64, "He dug"), (45.04, "a ten-foot trench."), (46.08, "Nothing."), (46.72, "The field was"),
        (47.44, "sprinkled by hand."), (48.80, "The stones' real cost?"), (50.06, "Twenty thousand"), (50.98, "dollars…"), (51.44, "from England."),
        (52.32, "And the man"), (52.88, "everyone trusted"), (53.60, "to spot a fake"), (54.64, "never saw the lie.")]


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


# ================================================================= countdown (10.88 -> 20.88 s: "the next ten seconds"; the clue lands inside it)
def overlay(f, t):
    if 10.88 <= t < 21.4:
        n = max(0, 10 - int(t - 10.88))
        k = pop(u(t, 10.88, 0.3)) * (1 - ease(u(t, 21.1, 0.3)))
        cx, cy, r = 115, 250, int(68 * k)
        if r < 4: return
        d = ImageDraw.Draw(f)
        d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(23, 19, 25, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 40, 36, 255))
        frac = (t - 10.88) % 1
        d.arc((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * (1 - frac), fill=(250, 244, 230, 255), width=7)
        ui_text(f, str(n), cx, cy, int(70 * k) if k > 0.2 else 14, WHITE)
        UIBOX.pop()


# ================================================================= whip transitions, impact shake + flash
CUTS = [sh['t0'] for sh in SHOTS[1:]]
impact(13.8, 14); impact(25.87, 10); impact(37.12, 14); impact(46.08, 12); impact(50.06, 14); impact(54.64, 10)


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


import os as _os
IG_LIFT = max(0, 1560 - int(_os.environ.get('CAP_Y', 1560)))


def render_frame(t):
    sh = shot_at(t)
    cx_, cy_, z_ = sh['cam'].at(t)
    cam = clamp_cam((cx_, cy_ + IG_LIFT / z_, z_), sh['world'])  # IG cut: picture moves up with the higher captions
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
