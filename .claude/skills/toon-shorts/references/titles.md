# Finding viral titles (never repeat a topic)

## What works in this format
A TRUE history/science oddity with:
1. an absurd one-line hook (contradiction: army loses to birds, tax on pee, reward makes more rats);
2. physical, drawable cause and effect (things, people, places — not ideas);
3. a deadpan twist in the middle (Luckily/Unluckily) and a callback ending;
4. a setting that looks different from the last 3 videos (rotate: town, open land, ancient, colonial, sea, interior).

Title: 3–8 words, plain English, curiosity gap, no clickbait lies. Patterns that worked:
- "<Country/Place> <did absurd thing>" → "Australia Lost a War to Birds", "Britain Taxed Sunlight", "Rome Taxed Pee"
- "Why <odd visible thing>" → "Why Hanoi Had Rats With No Tails", "Why Sailors Carried Storm Oil"
- "The <thing> That <twist>" → "The Smell That Saved London", "The Bridge That Fell for a Song"

## Procedure
1. `python tools/titles.py --ws WS list` — never reuse these topics.
2. Demand check (whichever tools exist in the session):
   - YouTube data tools (names containing `youtube_channel_shorts`, `youtube_search`, `search_videos`): look at the top
     shorts of story-cartoon history channels (e.g. resolve the channel `@RicksClips3000` and list its shorts by views)
     to see WHICH KINDS of topics get views. Use them only as demand signals — never copy their story, lines or shots.
   - Otherwise WebSearch "<topic> history short" to make sure the story is known and searchable.
3. Pick candidates from the idea bank below or new ones; check each with `titles.py check "<title>"`.
4. Fact-check the chosen topic (2–3 sources) before writing. If the core claim is a legend, either frame it honestly
   ("the story goes") or drop it.
5. Score candidates 1–5 on: hook absurdity, visual potential, fact solidity, setting variety. Take the top N.
6. After choosing: `titles.py add "<Title>" --topic "<3-6 topic words>"`.

## Idea bank (verify every fact before use; ✔ = well documented, ~ = partly legend, phrase carefully)
- ✔ Boston Molasses Flood 1919 — a wave of syrup flooded a city street.
- ✔ London Beer Flood 1814 — a brewery vat burst and beer flooded St Giles.
- ✔ Dancing Plague of 1518, Strasbourg — people danced for days; officials hired musicians (made it worse).
- ✔ War of the Bucket 1325 — Modena vs Bologna fought over a stolen oak bucket; the bucket is still kept in Modena.
- ✔ Pig War 1859, San Juan Island — US and Britain almost went to war over a shot pig; the only casualty was the pig.
- ✔ War of Jenkins' Ear 1739 — a war named after a captain's cut-off ear shown to Parliament.
- ✔ Defenestration of Prague 1618 — officials thrown out of a castle window survived (a dung heap story is debated ~).
- ✔ Peter the Great's beard tax 1698 — bearded men paid and carried a beard token.
- ✔ Britain's brick tax 1784 — taxed per brick, so builders made bigger bricks.
- ✔ Britain's hat tax 1784 — hats needed a tax stamp inside.
- ✔ Salt tax & the 1930 Salt March — Gandhi walked 240 miles to make salt from the sea (India audience link).
- ✔ The ice trade — Frederic Tudor shipped New England ice to Calcutta (1833) and sold it in the heat.
- ✔ Chicago raised its buildings (1850s–60s) — whole blocks jacked up several feet with screw jacks while people kept working inside.
- ✔ Chicago River reversed 1900 — engineers made the river flow backwards to stop sewage reaching the lake.
- ✔ Vasa ship 1628 — Sweden's warship sank 20 minutes into its maiden voyage (too top-heavy, extra gun deck).
- ✔ Eiffel Tower was meant to be temporary — 20-year permit, saved because it was useful as a radio antenna.
- ✔ Leaning Tower of Pisa — started leaning during construction; wars paused building for decades, letting the soil settle.
- ✔ Big Ben is adjusted with old pennies — coins on the pendulum change its speed.
- ✔ Tower of London ravens — legend says the kingdom falls if they leave, so there is a Ravenmaster.
- ✔ Knocker-uppers — people paid to wake workers by tapping windows with poles or shooting peas.
- ✔ Children sent by parcel post (US, 1913–1915) — parents mailed kids with stamps on their coats.
- ✔ Pyramid builders' beer rations — workers received daily beer (and bread) as pay.
- ✔ Medieval animal trials — pigs and rats were put on trial with lawyers.
- ✔ Year Without a Summer 1816 (Tambora eruption) — crops failed; horse feed costs rose; the draisine (early bicycle) appeared 1817 (~ link debated).
- ✔ Arsenic green wallpaper (Victorian) — the popular green dye was poisonous.
- ✔ Ketchup sold as medicine (1830s, Dr John Cook Bennett "tomato pills").
- ✔ Napoleon wasn't short — about average; British cartoons made him "Little Boney".
- ✔ The Great Stink? (DONE: The Smell That Saved London) — do not repeat.
- ✔ Ship cats — navies kept cats against rats; some got medals (Simon of HMS Amethyst, 1949).
- ✔ Lighthouse keepers / Flannan Isles 1900 — three keepers vanished (mystery; keep factual).
- ✔ Tulip mania 1637 — bulbs traded for huge prices (the "crash ruined everyone" part is exaggerated ~).
- ✔ Gin Craze 1720s London — gin so cheap Parliament passed Gin Acts; "drunk for a penny" signs (~).
- ✔ Paris rebuilt by Haussmann — whole medieval streets demolished for boulevards (1853–70).
- ✔ The man who sold the Eiffel Tower — Victor Lustig "sold" it for scrap twice (1925).
- ✔ Montgolfier balloon 1783 — first passengers were a sheep, a duck and a rooster.
- ✔ Panama Canal mosquitoes — the canal succeeded only after fighting mosquitoes (yellow fever).
- ✔ Cleopatra's needle in London — the obelisk was shipped in a floating cylinder that was nearly lost at sea (1877).
- ✔ Spite houses — houses built narrow just to annoy neighbours (e.g. Boston's Skinny House).
- ~ Napoleon attacked by rabbits (1807 rabbit hunt, from a general's memoir) — "the story goes".

DONE (never repeat): see `titles.py list` (Bridge That Fell for a Song, Smell That Saved London, Britain Taxed Sunlight,
Australia Lost a War to Birds, Why Hanoi Had Rats With No Tails, Rome Taxed Pee, Why Sailors Carried Storm Oil, …).
