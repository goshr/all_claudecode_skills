# Video blueprint: "THE RECEIPT" (IRS tax Short, 9:16, 51.3 s)

## Big idea (why nobody has made it this way)
Tax Shorts on YouTube right now are talking heads, stock footage, AI slideshows or brand ads (Credit Karma, TurboTax).
This one is a single continuous world: **your whole tax year prints as one endless thermal receipt**.
Every fact the narrator says prints as a receipt line on its exact word. The paper piles up on the floor.
- 0:04 twist 1: camera pulls back, the printer is the **IRS's** machine ("Here's what the IRS already sees").
- 0:40 twist 2: the receipt turns into a **phone screen**: it was your Wage & Income Transcript all along.
- Last frame = first frame (receipt under the slot), so the Short loops.

## Look
Code-drawn 2D (TechCM engine), dark navy room, glowing cream receipt in a mono receipt font, one stickman (Sam,
orange hoodie). Colours mean something: blue = what others report to the IRS, red = what you lose, green = safe/money back.
Captions: big 1-3 word pop captions, key words gold, words grey until spoken.

## Beat sheet (times = spoken word)
| Time | Voice | Receipt prints | Stage below |
|---|---|---|---|
| 0.0 | Think you made too little... | PAYCHECK, SIDE GIGS, APP SALES, TOTAL $15,900 | Sam smirks, shrugs |
| 2.4 | Skip it... lose your refund | - | Sam shocked; REFUND coin falls away, circled red |
| 4.2 | Here's what the IRS already sees | - | **Pull-back: giant IRS machine** |
| 6.2 | single, under 65, under $16,100 | [x] SINGLE, [x] UNDER 65, [x] UNDER $16,100 | Bar fills to $15,900 under the $16,100 line |
| 10.9 | usually don't have to file | - | Stamp DON'T HAVE TO FILE* |
| 13.0 | But here's the trap | - | Asterisk grows red, screen shake |
| 13.7 | employer, bank, payment apps | EMPLOYER->IRS W-2, BANK->IRS 1099-INT, APPS->IRS 1099-K | Three boxes shoot slips up into the machine |
| 18.5 | just $400 side-hustle profit | SIDE-HUSTLE PROFIT $400 | Counter $0->$400, stamp MUST FILE |
| 22.1 | next letter in your mailbox | - | Envelope IRS NOTICE slides into mailbox, flag snaps up |
| 25.0 | Even if you owe zero | TAX OWED $0.00, BUT YOU LOSE: | Giant $0, "COSTS YOU" |
| 27.2 | tax taken from your paycheck | WITHHELD TAX REFUND | Bite out of paycheck, coin flies back, FILE = GET IT BACK |
| 30.3 | Earned Income Tax Credit | EARNED INCOME CREDIT CASH | Coins rain into jar, ONLY IF YOU FILE |
| 33.6 | apartment or car loan | PROOF OF INCOME NONE | Landlord asks PROOF?, Sam shows 1040, APPROVED |
| 36.9 | after three years... gone | - | Calendar 2026->2029, coin turns to dust, GONE |
| 39.4 | check what the IRS has | - | **Receipt becomes a phone: IRS ONLINE ACCOUNT** |
| 44.5 | wage and income transcript | WAGE & INCOME TRANSCRIPT, FORM W-2 FOUND, FORM 1099 FOUND | Sam holds phone, rows highlighted |
| 49.1 | Don't guess... Check it first | - | "?" crossed out, big green check, back to first frame |

## Sound
Owner's voice on top (-16 LUFS master). Printer "data" chirp on every line, stamps on every stamp, whoosh on both
pull-backs, impact on the trap and the mailbox, coin ticks, ding on the final check. No music (stickman style default).

## Files
`film.py` (the whole film), `words.json` (word times), `voice.mp3`.
Rebuild: `RES=4k python3 film.py render` then mux, or `python3 film.py all --out x.mp4` for 1080x1920.
