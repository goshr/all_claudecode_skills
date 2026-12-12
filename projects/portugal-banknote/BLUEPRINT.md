# Portugal Banknote Heist (1925): video blueprint

Voice: `film/voice_src.wav`, 55.8 s, the owner's final recording. Format: 1080x1920 (9:16), 30 fps, -14 LUFS.

---

## A. The owner's requests, analysed: what was going wrong and how we fix it

| # | Request (owner's words) | What was really wrong in the old engine | Fix in this film |
|---|---|---|---|
| 1 | "character jo hath me pakde sahi se nahi pakad pata" | The hand is a round dot. The prop was pasted *behind* the dot, so it looks like the prop is floating or stuck to the dot, with no fingers holding it. | **Real grip:** after the hand is drawn, fingers (3 small curled pads plus a thumb) are drawn *on top* of the prop, along the forearm direction, so the prop sits *inside* a closed fist. For two-handed holds (two notes, the contract) each hand gets its own fist. |
| 2 | "character ka size thoda bada" | Unit 0.75-0.85; the robe/body looked short and heads were small on screen. | Main characters at unit **1.0-1.15**, close-ups up to 1.3; all bodies 10-15% taller (leg_len, body_h). |
| 3 | "her character ka face or body ki banawat alag alag" | Every character used the same egg head, the same skin and the same eyes; only hair and clothes changed. | New body/face options: **head shape** (egg / round / long / square), **nose** (button / long / hook / none), **skin tone**, eye size, ears, body width and height, belly. Every character gets its own mix (cast table below). |
| 4 | "script ke hisab se background" | Some backgrounds were generic or reused. | **11 new worlds**, one per story beat: Lisbon 1925 street with a tram, a dark basement, Reis's office, London street, Waterlow printing hall, a London boardroom, a Bank of Portugal hall, his own bank's facade, a teller counter, a Lisbon square 1926 with soldiers, a prison cell. |
| 5 | "itna real ki lage real cartoon film" | Flat frames: no light, no shadow, no depth. | **Film look pass on every frame:** soft contact shadow under every character, a slightly softened background (depth of field), warm 1920s colour grade, gentle vignette, fine moving film grain, and a soft light glow from windows and lamps. Characters breathe, blink and talk (mouth moves on their lines), and props react (paper flutters, notes flip). |
| 6 | "her animation / pop-up 9:16 me adjust" | Big titles could be wider than the frame, and pop-up sprites could sit half off-screen. | Every pop-up text **auto-shrinks** to fit 960 px; every pop-up sprite is **clamped inside a 50 px safe margin**; all text stays out of the caption band (y 1480-1580) and above the Shorts UI. |
| 7 | "zoom in/out me kuch hisse video ke bahar nikal jaate hai" | Camera zoom moves the world, but characters, props and pop-ups placed near the edge get cut. | **Automatic QA:** while rendering, the engine records each face's box and each pop-up's box; a check script lists every frame where a face is cut by the frame edge or covered by a caption or pop-up. The film is not delivered until that list is empty. |
| 8 | "camera angle ek dam smooth" | The spline could overshoot between uneven keys, and actor positions were truncated to whole pixels, which causes a 1-px jitter against the background. | **Monotone smooth camera** (no overshoot, eased start and end), positions rounded rather than truncated, and push-in / pull-out / pan / tilt moves chosen per beat (shot list below). |

---

## B. Script analysis (the owner's recording)

**Transcript** (the name is fixed for captions: Whisper heard "Alvesto's race", the real name is **Artur Alves dos Reis**):

> In 1925, a 28-year-old con man flooded Portugal with fake cash. Except every single bill was 100% real.
> Artur Alves dos Reis didn't print money in a basement. He forged a government contract and hired the actual London firm that printed Portugal's official currency.
> Using the real plates, paper, and ink, they printed him 200,000 notes, nearly 1% of Portugal's entire economy.
> Bank inspectors couldn't spot a fake because there wasn't one.
> Instead of running, Reis opened his own bank and started buying Portugal's central bank to make his heist legal.
> Then one teller spotted two real bills with the exact same serial number.
> That single slip shattered trust in the currency, helped spark a military coup, and ended history's boldest heist.

**Strengths**
- The hook is a paradox: "fake cash" at 0-5 s, then "100% real" at 6-10 s. That second twist is exactly what the Sylvia reel was missing.
- A new surprise roughly every 4-5 s: the real printer → 200,000 notes → 1% of the economy → no fake to find → his own bank → buying the central bank → the same serial number → a coup.
- The ending raises the stakes (a coup) instead of fading out.

**Retention risks and how the visuals cover them**
- 11.6-22 s is "process" talk (name, contract, London firm). Each sentence gets its own scene and an action (stamp slam, handover, London) so the screen changes every 2-3 s.
- 27-31 s, "1% of the economy", is abstract. We show the whole Portugal map filling with notes plus a "≈1%" pie slice popping.
- The last line is long (51-55.8 s). We cut three times: crack, coup, prison.

**Fact check** (from what is known about the case; numbers to re-confirm before posting)
- Scheme 1924-25, exposed December 1925; Reis was born 1896, so 28-29. OK.
- Forged contract in the Bank of Portugal's name; Waterlow & Sons of London printed the notes. OK.
- Same plates as the genuine 500-escudo "Vasco da Gama" note. OK.
- 200,000 notes × 500 escudos = 100 million escudos, often quoted as about 0.9% of GDP ("nearly 1%"). OK.
- He founded Banco Angola e Metrópole and bought Bank of Portugal shares to take control of it. OK.
- Discovery through duplicate serial numbers: the popular version is "a teller"; historically the duplicates came to light through Bank of Portugal checks and a newspaper investigation (*O Século*). Close enough for a Short, but say "one teller" only in the voice and don't name anyone.
- Linked to the 28 May 1926 military coup. Widely cited ("helped spark").
- Reis was sentenced to 20 years. To confirm; shown as a small end tag only.

---

## C. Cast: every face and body different

| Character | Head / face | Body / clothes | Used in |
|---|---|---|---|
| **Artur Alves dos Reis** (28, the con man) | Long head, thin pencil mustache, slick black side-part, sly eyes, button nose, light olive skin | Tall and slim, pinstripe navy suit, red tie, fedora | Almost every beat |
| **Sir Waterlow** (London printer boss) | Square head, bald top, big white side whiskers, monocle, long nose | Wide, short, grey three-piece suit with watch chain | London office, printing hall |
| **Press foreman** (London) | Round head, ginger beard, flat cap, big ears | Stocky, brown apron over a striped shirt, rolled sleeves | Printing hall |
| **Bank inspector** | Egg head, round glasses, tiny mustache, hook nose, pale skin | Thin, beige suit, bow tie, magnifying glass | Inspectors beat |
| **Teller Rosa** (Porto bank teller) | Round head, dark bob with a hair pin, big eyes, lipstick, tan skin | Cream blouse, green sleeve garters, visor | Serial-number beat |
| **General** (1926 coup) | Square head, grey walrus mustache, kepi cap | Army green uniform, medals, sash | Coup beat |
| **Citizens** (crowd) | Mixed heads, skin tones and hair | Cloche hats, flat caps, dresses, waistcoats | Street, bank run |

---

## D. Shot list (times from the voice, 9:16 framing, camera move, props, pop-ups)

| # | Time (s) | Voice | World | Action / props held | Camera | Pop-up (inside the safe area) |
|---|---|---|---|---|---|---|
| 1 | 0.00-1.80 | "In 1925," | Lisbon street 1925, yellow tram | Tram rolls by, citizens walk | Slow push-in | Banner "LISBON, 1925" |
| 2 | 1.80-6.30 | "a 28-year-old con man flooded Portugal with fake cash" | Lisbon street | Reis steps out with a **suitcase held by the handle**, opens it, notes **flood** the street, citizens catch them | Tilt down to Reis, then pull back as notes fly | "AGE 28" at 1.86, "FAKE CASH?" at 4.84 |
| 3 | 6.30-11.62 | "Except every single bill was 100% real." | Inspector's desk (top view) | A big 500-escudo note; a **magnifier held** sweeps over it | Slow push-in on the note | "100% REAL" stamp at 8.36 |
| 4 | 11.62-15.02 | "Artur Alves dos Reis didn't print money in a basement." | Dark basement | Reis next to a small hand press; red X slams on it at 14.26 | Pan across | Name card "ARTUR ALVES DOS REIS" |
| 5 | 15.02-18.42 | "He forged a government contract and hired the actual London" | Reis's office, lamp light | Reis **holds a pen** and signs, then **slams a seal stamp** "BANCO DE PORTUGAL" | Push-in to the paper | "FORGED" at 15.22 |
| 6 | 18.42-22.00 | "firm that printed Portugal's official currency." | London street → Waterlow office | **Handover:** Reis passes the contract, Waterlow takes it in both hands and reads | Gentle pan right | "WATERLOW & SONS, LONDON" |
| 7 | 22.00-24.62 | "Using the real plates, paper, and ink," | Printing hall | Foreman shows the plate, paper and ink | Three quick push-ins | "PLATES" 22.74, "PAPER" 23.44, "INK" 23.90 |
| 8 | 24.62-27.24 | "they printed him 200,000 notes," | Printing hall | The press runs, a stack of notes grows | Pull back | Counter 0 → 200,000 at 25.36 |
| 9 | 27.24-31.26 | "nearly 1% of Portugal's entire economy." | Map of Portugal | The map fills with notes; a pie slice pops | Slow zoom out | "≈1% OF THE ECONOMY" |
| 10 | 31.26-35.32 | "Bank inspectors couldn't spot a fake because there wasn't one." | Bank of Portugal hall | Inspector **holds two notes**, compares them, shrugs | Push-in on his face | "NO FAKE TO FIND" at 33.68 |
| 11 | 35.32-37.68 | "Instead of running, Reis opened his own bank" | His bank's facade | Reis cuts a ribbon with **scissors held** | Tilt up to the sign | Sign "BANCO ANGOLA E METRÓPOLE" |
| 12 | 37.68-42.96 | "and started buying Portugal's central bank to make his heist legal." | Bank of Portugal facade | Reis stacks **share certificates**; an ownership bar fills | Pull back | "BUYING THE CENTRAL BANK" → "TO MAKE IT LEGAL" at 41.0 |
| 13 | 42.96-48.10 | "Then one teller spotted two real bills with the exact same serial number." | Teller counter (Porto) | Teller Rosa **holds two notes, one per hand**, eyes go wide | Push-in, then insert of both serials | Serial numbers flash and match at 46.84 |
| 14 | 48.10-51.00 | "That single slip shattered trust in the currency," | Bank hall | The note **cracks like glass**; people rush the counter | Quick push | "TRUST: SHATTERED" |
| 15 | 51.00-53.10 | "helped spark a military coup," | Lisbon square 1926 | General and soldiers march, flags | Slow pan | "MILITARY COUP, 1926" |
| 16 | 53.10-55.83 | "and ended history's boldest heist." | Prison cell | Reis behind bars, a sly half-smile | Slow push-in | "HISTORY'S BOLDEST HEIST" + small tag "20 YEARS IN PRISON" |

Sound: original 1920s swing/ragtime bed (piano + walking bass + brushes), duck under the voice, a music stop at the serial-number reveal, then a dark low drone for the crash. SFX: tram bell, money flutter, stamp slams, printing-press rhythm, cash ding at 200,000, glass crack at 48.4, a drum roll for the coup, a cell door clang at the end.

---

## E. Quality gates before delivery

1. Contact sheet of every shot: faces visible, props inside fists, no text overlap.
2. Automatic face/pop-up check: 0 frames with a face cut off or covered.
3. Freeze/black detect: none. Loudness -14 LUFS (±0.5).
4. Final MP4 plus a ~15 MB faststart mobile copy.
5. Cover and title paired with `title.py`; at most 5 IG hashtags.
