# Jimmy Zhong short: packaging (youtube-agent-skill / yt-package)

Scored with `repos/youtube-agent-skill/skills/yt-package/title.py` (title + thumbnail as one pair).

| Score | Chars | Title | Thumbnail text |
|---|---|---|---|
| 100 | 37 | **One Phone Call Cost Him $3.36 Billion** | POPCORN TIN?! |
| 100 | 36 | He Called 911 and Lost $3.36 Billion | POPCORN TIN?! |
| 100 | 29 | The $3.36 Billion Popcorn Tin | HE CALLED 911 |
| 100 | 45 | He Robbed a Dark Web Market. Then Called 911? | $3.36B TIN |
| 98 | 45 | He Stole 50,000 Bitcoin, Then Called the Cops | POPCORN TIN?! |
| 98 | 48 | He Reported a Robbery. It Cost Him $3.36 Billion | POPCORN TIN?! |

Winner: **One Phone Call Cost Him $3.36 Billion** + thumbnail **POPCORN TIN?!**
(the title is the "why", the thumbnail is the "what": no shared words, both under the 40-char mobile cut).
A/B test: "He Called 911 and Lost $3.36 Billion" with the same thumbnail.

Thumbnail brief (out/thumb_shorts.jpg, 1080x1920): the two shocked IRS agents, the glowing tin in the middle,
coins flying, a red arrow to the tin, "POPCORN / TIN?!" at the top, "$3,360,000,000" at the bottom on a dark band.

Description (first line shows in the feed):
> He hid $3.36 billion in stolen Bitcoin in a popcorn tin, then called the police on himself. 🍿
> In 2012 Jimmy Zhong exploited a withdrawal glitch on Silk Road and took 50,000 BTC. In 2019 he was robbed and
> reported it. In 2021 IRS-CI agents found the Bitcoin in his bathroom closet. Sentence: 1 year and 1 day.
> #bitcoin #truecrime #silkroad #crypto #shorts

Pinned comment: 1 year and 1 day for $3.36 BILLION. Fair or not?

## Sharper titles (round 2, "jhatka")

| Score | Chars | Title (thumbnail: POPCORN TIN?!) |
|---|---|---|
| 98 | 45 | **He Snitched on Himself and Lost $3.36 Billion** (pick) |
| 100 | 40 | Never Call 911 With $3.36 Billion Hidden (A/B test) |
| 100 | 40 | The 911 Call That Cost Him $3.36 Billion |
| 100 | 40 | His 911 Call Led Agents to $3.36 Billion |
| 100 | 37 | One Phone Call Cost Him $3.36 Billion (round 1 pick) |

## Round 3: all repo tools together (yt-package title.py + yt-script hookscore.py + formula classifier)

`title.py` 100 = no format mistakes only. `hookscore.py` showed the earlier titles answer themselves
(curiosity 24/100, WEAK). Re-written with a curiosity gap:

| pkg | hook | curiosity | formula | Title |
|---|---|---|---|---|
| 100 | 58 WORKABLE | 59 | The Question | **Why Would You Call 911 With $3.36 Billion Hidden?** (pick) |
| 98 | 48 | 58 | - | Nobody Knew About His $3.36 Billion. Until He Called 911 |
| 98 | 46 | 41 | The Question | How One 911 Call Exposed $3.36 Billion in Bitcoin |
| 98 | 43 | 24 | - | He Snitched on Himself and Lost $3.36 Billion |
| 100 | 41 | 24 | - | One Phone Call Cost Him $3.36 Billion |

vidIQ score_title (5 credits) not run: balance 3 credits (resets 9 Jan 2027).

## Instagram Reel (marketingskills/social: max 5 hashtags since Dec 2025, caption hook in first ~125 chars)

Caption:
> Why would you call 911 with $3.36 billion in stolen Bitcoin hidden in a popcorn tin? 🍿
> He did. 1 year and 1 day. Fair or not? 👇

Hashtags (5): #bitcoin #truecrime #silkroad #darkweb #crypto
