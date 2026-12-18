# Great Diamond Hoax (1872): film blueprint

**Audio:** owner's final recording, `film/voice_v2_src.wav`, 59.3 s, 24 kHz mono. Script = v2 hook + v1 story (`voice.txt`).
Silences over 0.3 s were cut to 0.3 s, giving `film/voice.wav` at 55.6 s. The video is 55.9 s.
Three pauses are kept longer on purpose:
- 0.75 s after "Did you catch the lie?…"
- 0.5 s after "Nothing."
- 0.55 s after "1872."

The "dollars…" pause (0.37 s) was already under the cap.

Word timings: `film/voice.words.json`. Every beat below is locked to it.

## Cast (each face, body, hat and colour is different)
| Who | Look |
|---|---|
| Philip Arnold | Tall and lean, long face, thick dark beard, brown slouch hat, long tan duster |
| John Slack | Short and stocky, round head, grey goatee, black bowler, dark brown coat |
| William Ralston (banker) | Square head, black side part, big walrus mustache, black frock coat, gold chain |
| Charles Tiffany | Bald, white side hair, long white beard, gold round glasses, grey suit, bow tie |
| Henry Janin (expert) | Egg head, sandy hair, pencil mustache, wire glasses, tan field jacket |
| General | Square head, grey walrus mustache, blue kepi and uniform, medals, gold sash |
| NY financier | Long head, red mutton chops, top hat, plum frock coat |
| Clarence King | Round young face, light-brown beard, grey field hat, blue field shirt, rock hammer |
| London dealer | Bald, black side hair, glasses, green apron |

## Worlds
1. **Bank of California, SF:** brass teller cages, clock, gas lamps, wood counter.
2. **SF street 1872:** false-front buildings, boardwalk, dirt road.
3. **Bank desk top:** green felt, ledger, ink pot.
4. **Tiffany & Co., New York:** dark wood, glass cases.
5. **Western mesa:** red rock, sagebrush, tent.
6. **Trench cutaway:** soil layers, 10 ft pole.
7. **London gem dealer:** brick, foggy clock tower, scales.

## Shots
| Time | Line | Picture | Pop-up |
|---|---|---|---|
| 0.0-4.2 | You'd never lose $500,000 to 2 cousins | Arnold holds the cash stack in both fists, Slack grins | $500,000 / 2 COUSINS |
| 4.2-7.0 | In 1872, top bankers did | Financier, Ralston, General; bills fly out at "did" | 1872 / TOP BANKERS |
| 7.0-10.0 | Almost nobody sees why. Can you? | Spotlight on the closed bag, a magnifier circles it | ? ? / CAN YOU? |
| 10.0-13.8 | The lie is in the next ten seconds | Street crowd looks around, then shrugs | SPOT THE LIE + **10-s countdown (10.88-20.88)** |
| 13.8-18.4 | 1872. Two Kentucky cousins walk into a SF bank with a leather bag | Cousins walk across the street; Arnold carries the bag in his fist; camera tracks them | 1872 stamp / KENTUCKY COUSINS / SAN FRANCISCO |
| 18.4-23.4 | Inside: diamonds, rubies, sapphires… out West | The bag opens and gems pour onto the felt | **Clue:** DIAMONDS / RUBIES / SAPPHIRES, each on its word; then the map with ??? |
| 23.4-27.8 | Charles Tiffany checks them. $150,000 | Tiffany with a loupe in one hand and a ruby in the other | CHARLES TIFFANY / $150,000 stamp |
| 27.8-30.7 | The expert calls the field "wonderfully rich" | Janin on the mesa lifts a diamond; Arnold smirks behind him | THE EXPERT / speech bubble |
| 30.7-32.7 | Generals and bankers pile in | General, financier and Ralston push cash; stacks pile up on the counter | EVERYONE INVESTS |
| 32.7-34.0 | The cousins cash out | Cousins walk off with money sacks | CASHED OUT |
| 34.0-38.7 | Did you catch the lie?… never in the same ground | Rewind, then back to the 3 gems; a red box locks them together | CATCH IT? / NEVER TOGETHER |
| 38.7-41.3 | Who saw it? A young government geologist | King walks in with his rock hammer | WHO SAW IT? / CLARENCE KING, 30 / U.S. GEOLOGIST |
| 41.3-44.6 | Diamond balanced on a thin rock | Rock spire with a diamond on top; King points a magnifier at it; red ring on the diamond | BALANCED? / NATURE CAN'T DO THAT |
| 44.6-48.8 | Ten-foot trench. Nothing. Sprinkled by hand | King digs inside the trench beside the 10-FT pole; then the bag tips and gems rain down | NOTHING. / SPRINKLED BY HAND |
| 48.8-52.3 | Real cost? $20,000… from England | London: Arnold with the bag, the dealer, the scales | REAL COST? / $20,000 tag / FROM ENGLAND |
| 52.3-55.9 | The man everyone trusted never saw the lie | Slow push in on Tiffany, smug then shocked | THE EXPERT / NEVER SAW IT. The loop goes back to the hook |

## Fixes for the owner's checklist
- **Props held right.** `arm_to` aims the fist at the exact world point, and `grip` draws the prop in that fist:
  - Arnold's bag and cash;
  - Tiffany's loupe and gem;
  - Janin's diamond;
  - King's hammer, magnifier and shovel;
  - the money sacks.
  
  Hands stay at chest height or lower. A raised hand slips behind the big head, so none are raised.
- **Bigger characters.** U is 1.25-1.45 (McDonald's used 1.05-1.25). The camera sits low, so the feet are near the frame bottom with no empty floor.
- **9:16 safety.**
  - Every pop-up goes through `put_ui`/`ui_text` (50 px safe margin, auto-shrink).
  - Titles move to y ≥ 430 while the countdown (top-left) is on.
  - Gem labels hide before the map appears.
- **QA (`qa.py`).** It checks for cut faces, faces under captions, faces covered by pop-ups and pop-ups outside the frame.
  - Final result: **2**. Both are Clarence King's intentional walk-in at 38.8-39.0 s.
- **Smooth camera.** Spline camera keys with slow push-ins. The walk shot tracks the cousins. Whip-blur on cuts, and a small shake on stamps.
- **Sound.**
  - Old-West mystery music: A minor, 92 bpm, plucked motif. It drops out for the rewind and on "Nothing."
  - SFX are timed to the words.
  - Mix is −14 LUFS.
