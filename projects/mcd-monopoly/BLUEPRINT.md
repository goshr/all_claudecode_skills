# McDonald's Monopoly film: analysis + blueprint

## 1. Audio analysis (owner's final voice, 45.2 s)
- Word timings from Parakeet (`film/words.json`); "Watch one man in the next ten seconds" was dropped by the recogniser and re-timed by hand (4.34-6.10 s).
- Two deliberate pauses: "Did you catch the clue?…" (~20.9 s) and "it's rigged…" (~39.4 s). The music drops out on both.
- Hook in 0-4.3 s, viewer task 4.3-7.9 s (red ring + 10-second countdown), callback "Did you catch the clue?" 20.9 s, re-hook "mystery caller" 36.4 s, loop ending back to the first frame.

## 2. Shot list (17 shots)
| # | Time | Place | What you see |
|---|---|---|---|
| 1 | 0-2.2 | Restaurant | Customer peels the cup sticker: TRY AGAIN |
| 2 | 2.2-4.3 | Restaurant poster | Million-dollar piece vanishes: GONE, fries slide in |
| 3 | 4.3-7.85 | Restaurant crowd (7 people) | Red ring hops face to face, passes Jerry; countdown starts |
| 4 | 7.85-10.55 | Secure room | Clerk holds the envelope, padlock, wax seal: SEALED |
| 5 | 10.55-14.35 | Secure room | Jerry walks in: EX-COP badge, HEAD OF SECURITY, name banner |
| 6 | 14.35-17.45 | HQ office | STOP CHEATERS, handshake with the exec, TRUSTED |
| 7 | 17.45-20.9 | US map | 4 winners pop up ($1,000,000 tags), red strings join at a "?" |
| 8 | 20.9-24.4 | Rewind to shot 5 | Ring locks on Jerry, spotlight: THE CLUE? / ONLY ONE MAN |
| 9 | 24.4-26.95 | Airport | Jerry with suitcase into the restroom: WORK TRIPS |
| 10 | 26.95-29.4 | Airport | Walks out, gold piece in his pocket, x-ray: $1,000,000 IN HIS POCKET |
| 11 | 29.4-30.9 | Parking lot | Piece-for-cash swap with a friend: SOLD |
| 12 | 30.9-33.55 | Prize stage | Winners with big checks, car, counter to $24,000,000 |
| 13 | 33.55-36.35 | HQ | Jerry at his desk, "?", phone rings |
| 14 | 36.35-38.85 | Phone booth, rain | Mystery caller silhouette: 2000 / MYSTERY CALLER |
| 15 | 38.85-41.15 | FBI | Agent on the phone: RIGGED! stamp, UNCLE JERRY typed |
| 16 | 41.15-42.65 | Prison | Bars slam: 37 MONTHS |
| 17 | 42.65-45.2 | Restaurant | Customer peels again, piece flies into an inset of smug Jerry, loops to shot 1 |

## 3. Owner's complaints and the fix for each
- **Props not held properly:** every prop is drawn in the fist with `grip()` and the arm aimed at an exact point (`arm_to`): envelope, suitcase, handset, big checks, cash, sticker.
- **Characters bigger:** most shots at 1.0-1.15 scale plus camera push-ins; the crowd stands in two rows so every face is visible.
- **Every character looks different:** Jerry (square head, walrus mustache, navy blazer with badge), exec (glasses, yellow tie), FBI agent (aviators), buddy (ginger beard, Hawaiian shirt), caller (silhouette), customer (red cap).
- **Nothing outside 9:16:** QA script checks every 0.2 s for faces cut by the frame, faces under captions, and pop-ups covering faces or leaving the frame. Only 4 frames are flagged, all intentional walk-ins and walk-outs.
- **Text collisions fixed:** STOP CHEATERS and TRUSTED moved off the wall sign; $1,000,000 in shot 10 got a dark plate over the RESTROOMS sign; BIG WINNERS raised above the NY tag; RIGGED/UNCLE JERRY raised off the agent's head; 2000 banner moved below the PHONE sign; the end inset moved off TRY AGAIN; falling bills go behind the faces.
- **Red ring unclear (owner screenshot):** the ring now jumps face to face and sits centred on each face at 1.2x the face size with a thicker line, instead of gliding between heads.
- **Smooth camera:** eased keyframes per shot, whip blur only on cuts.

## 4. Sound
The music is an original 90s TV-mystery pulse (D minor, 100 bpm), with a drop-out at both pauses and a sting on "Uncle Jerry". SFX: peel, pops, lock click, stamp, footsteps, rewind, sparkle, cash, phone bell, rain, typing, cell-door clang. Music sits at −6 dB under the voice and SFX at about −9 dB. The final mix is −14 LUFS.
