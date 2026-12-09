# v2: The Man the Divers Came to Bury (Harrison Okene, 2013)

Channel @deepgulp. English, US/worldwide. Long video, about 8 minutes, plus a Short (at the end of this file).
Style: stickman B6 Meme Story Animation, with art painted in code by `b6/kit.py`.

## How this was made, and what it was checked with

| Step | Repo tool | Result |
|---|---|---|
| Topic demand | youtube-agent-skill `yt-viral/swipe.py`, run on 433 videos from 8 survival and ocean channels | Ocean and true-survival stories beat their channel's median again and again. **This exact story** ("How A Man Survived 3 Days Trapped Inside A Sunken Ship", Atlas One) got **6.9x** its channel median. "69 Hours Trapped Underwater" (Recreated) got 14.4x and "133 Days Alone in the Atlantic" got 15.2x. The Infographics Show's version has 13.2M views. |
| Competitor scripts | yt-dlp captions of The Infographics Show (13.2M views) and Brew (3.5M views) versions | Both open as a news summary ("a man on board a boat woke up..."). Their middles slow down with diffusion science, and neither uses the divers' point of view as the hook. That is the gap this script fills. |
| Hook | youtube-agent-skill `yt-script/hookscore.py` (21 formulas), 4 rounds and 19 hooks | Winner **84 STRONG** (The Question). The old opening scored 78. |
| Voice | `~/.claude/youtube/voice.md` (deepgulp voice) | Second person, real scene first, short lines, numbers in words, none of the banned phrases |

## The core hook (scored)

| Hook | Score |
|---|---|
| **You dive 30 meters down to collect 12 dead bodies. Then one dead man grabs your hand. But how is he alive?** | **84 STRONG** |
| Nobody survives 60 hours at the bottom of the Atlantic. Almost nobody. But before you die, the air turns on you. | 78 STRONG |

The script runs on **two open questions**, and each one is answered as late as possible:
1. **How is he alive?** Answered piece by piece, with the full answer at 7:45.
2. **"The air that kept him alive was also killing him."** It is set up at 0:15, comes back four times, and is answered at 7:00.

Every paragraph ends on something unfinished: a sound, a door, a number, a choice. The viewer has to hear the next line to close it.

---

## SCRIPT (read the plain lines; [ON SCREEN] is for the animation)

### 0:00 HOOK
[ON SCREEN: dark green water. A diver's torch beam. Floating debris in an upside-down corridor.]
You dive thirty meters down to collect twelve dead bodies.

[ON SCREEN: the torch finds a hand floating at the edge of the beam. The diver reaches for it.]
You reach for one of them.

[ON SCREEN: the hand closes around the diver's glove. Freeze.]
And the dead man grabs your hand.

[ON SCREEN: black. A small silver bubble inside a huge upside-down hull.]
He's been down here for almost three days. In the dark. With no food, and no way out.
And the strangest part? The one thing keeping him alive down there was also slowly killing him.

[ON SCREEN: title card: "THE MAN THE DIVERS CAME TO BURY"]
This is how a cook named Harrison Okene ended up breathing one bubble of air at the bottom of the Atlantic. And why, by the time that hand reached him, he had almost no time left.

### 0:35 THE RULE THAT KILLED THEM
[ON SCREEN: night, rough sea off Nigeria. A small tugboat, JASCON-4, beside a huge oil tanker.]
May 2013. About twenty miles off the coast of Nigeria, a tugboat called the Jascon-4 is holding an oil tanker steady in rough water.

[ON SCREEN: below deck, men locking their cabin doors one by one. A small "PIRATES" warning poster.]
There are twelve men on board. And there's a rule on this boat. Pirates work these waters, so at night, every man locks himself inside his cabin.
That rule is about to decide who lives.

[ON SCREEN: a clock: 4:30 AM. One door opens. Harrison, half asleep, in his boxers, walks to the toilet.]
At around four thirty in the morning, one man is awake. The cook. Harrison Okene, twenty-nine years old. **[VERIFY: time reported 4:30 to just before 5 a.m.]**
He gets up, unlocks his door, and walks to the toilet.
He'll be in there for less than a minute. **[my wording; keep as storytelling]**
It's the only reason he's alive.

### 1:15 UPSIDE DOWN
[ON SCREEN: the toilet tilts. Water bursts under the door. Everything rolls.]
A huge wave hits the side of the tug. It rolls. And it keeps rolling, until the floor is the ceiling.

[ON SCREEN: black. Water roaring. Muffled banging on locked doors.]
The lights go out. Sea water pours in. And behind those locked doors, the crew are waking up in the dark.

[ON SCREEN: Harrison shoving a metal door against a wall of water.]
Harrison has to fight the door open against the water. He's thrown along a corridor he can't see, grabbing at anything.
Every door he finds is locked. **[VERIFY: competitor scripts say so; most reports agree the cabins were locked]**

[ON SCREEN: one door swings open: an officer's cabin, flooding. A small washroom beyond it.]
Then one isn't.

### 2:00 THE BUBBLE
[ON SCREEN: he pushes into a tiny washroom. His head breaks into air at the top.]
He pushes into a tiny washroom off an officer's cabin. The water is up to his neck.
And above the water, there's air.

[ON SCREEN: outside view. The hull sinking, then hitting the sand upside down, a cloud of silt.]
The tug hits the bottom of the sea upside down, about thirty meters down. **[VERIFY: 30 m is the figure most reports give]**
And a pocket of air, about four feet high, is trapped against the steel above his head. **[VERIFY: size varies by report]**

[ON SCREEN: cut-away drawing: a glass pushed upside down into a sink, air trapped inside. Then the hull, same idea.]
Push a glass upside down into a sink and the air stays inside. That's what his little room is now.
And at this depth, the sea is squeezing that air with about four times the pressure you're breathing right now.
Remember that number. It's going to matter twice.

### 2:45 COLD
[ON SCREEN: Harrison in the dark water, only his face lit by a faint glow, teeth chattering.]
He's in his underwear. The water is cold. Up to his chest, he can't stay in it.

[ON SCREEN: he gropes in the black, finds a mattress, drags it, then another. He stacks them on a shelf.]
So he goes searching, in total darkness, holding his breath, feeling his way through flooded rooms.
He finds a mattress. Then another one. He stacks them on a shelf, climbs on, and gets most of his body out of the water. **[VERIFY: reported as two mattresses]**

[ON SCREEN: a bottle bumps his hand. He holds it up: a bottle of Coca-Cola.]
He finds one bottle of Coke.
That's it. That's all the food and water he's going to have.
Now he just has to wait. But for what? Nobody up there knows he's alive.

### 3:35 NOBODY IS COMING
[ON SCREEN: split screen. Left: the surface at dawn, ships, men shaking their heads. Right: Harrison in the dark bubble.]
Up on the surface, the story is simple. The tug went down with its doors locked. Twelve men are dead.
Harrison's family is told he's one of them. **[VERIFY: reported in competitor scripts]**

[ON SCREEN: Harrison praying, eyes shut, hands together.]
And down in the bubble, Harrison has no idea what anyone knows.
He doesn't know if it's day or night. He prays. He thinks about his wife. **[VERIFY: reports say their anniversary was days away]**

[ON SCREEN: total black. A small sound effect. Something moving in the water below him.]
Then he hears something in the water below him.
He later said it sounded like fish. Eating. In the rooms where his crewmates were. **[VERIFY: his own account]**
He covers his ears. And it gets worse, because something else is happening to the air.

### 4:25 THE AIR TURNS ON HIM
[ON SCREEN: the bubble diagram. Every breath out adds a little grey haze to the air.]
Every time he breathes out, he puts carbon dioxide into the bubble.
In an open room, it would drift away. Down here, it has nowhere to go.

[ON SCREEN: his breathing speeds up. A throbbing headache symbol.]
So it builds. Slowly. Hour after hour.
First you breathe faster. Then your head pounds. Then you get confused, and sleepy.
And if you fall asleep in air like that, you don't wake up.

[ON SCREEN: a counter: 20 HOURS... 40 HOURS... 50 HOURS. The grey haze thicker each time.]
Twenty hours. Forty. Fifty.
The air that's keeping Harrison alive is slowly turning on him.
And then, after more than two days, he hears it. An engine.

### 5:15 SO CLOSE
[ON SCREEN: the surface. A diving support vessel. A team of South African divers suiting up.]
A team of commercial divers has arrived. **[VERIFY: company reported as DCN]**
But they haven't been sent to rescue anyone. They've been sent to bring up the bodies.
Four have already been recovered. **[VERIFY: from competitor script]**

[ON SCREEN: Harrison grabs a piece of metal and bangs on the steel hull. CLANG. CLANG.]
Harrison hears them on the hull. He grabs something hard and bangs on the steel as loud as he can.

[ON SCREEN: the divers move away. The sounds fade.]
But the wreck is big. And the divers are on the other side of it.
The sounds move away from him.
Then they stop.

### 6:00 THE HAND
[ON SCREEN: a diver, Nico van Heerden, swimming into the flooded officer's cabin, torch beam sweeping.]
A diver named Nico van Heerden swims into the officer's cabin. Looking for bodies.

[ON SCREEN: Harrison, on his mattress, sees the light moving under the water.]
Harrison sees a light moving under the water.
He has one chance. If the diver turns around, he might not come back.

[ON SCREEN: Harrison slides into the water, reaches down. His hand appears in the torch beam.]
So he slides into the water, and reaches out.

[ON SCREEN: the diver grabs the hand to pull the "body". The hand squeezes back. The diver jerks in shock.]
Nico takes the hand, the way he'd take any body.
And the hand squeezes back.
The diver's helmet camera caught the moment. Later, that footage went around the world. **[VERIFY: released December 2013]**

### 6:40 HE CAN'T GO UP
[ON SCREEN: Harrison's face in the torchlight, crying. Then an arrow straight up to the surface, crossed out in red.]
Harrison is found. The surface is thirty meters away.
And they can't take him up.

[ON SCREEN: his body, blood vessels with tiny bubbles, a soda bottle opening.]
Remember the pressure? For about sixty hours, Harrison has been breathing air at about four times normal pressure. His body has soaked up gas, like a sealed bottle of soda.
Bring him straight up, and that gas comes out of his blood as bubbles. Like opening the bottle. It can kill him.

[ON SCREEN: divers fitting a helmet and suit on him in the bubble. Then a steel decompression chamber on the ship.]
So the divers put a helmet and a diving suit on him, and bring him up slowly.
Then he's sealed inside a decompression chamber on deck, for about sixty more hours, while the pressure comes down bit by bit. **[VERIFY: some reports say about two and a half days]**

### 7:20 HOW HE WAS ALIVE
[ON SCREEN: back to the bubble diagram, the grey haze, the counter at 60 HOURS, a red zone close.]
So how was he still alive?
Experts who looked at his case later said the carbon dioxide in that bubble was close to the danger line. He probably didn't have much longer. **[VERIFY: National Geographic, December 2013]**

[ON SCREEN: three icons drawn one by one: mattress platform, a still figure, the cold water surface soaking up haze.]
Three things bought him time. He got out of the cold water, so his body didn't burn through its strength. He stayed still, so he breathed less. And the cold sea under his bubble was slowly soaking some of the carbon dioxide out of the air. **[VERIFY: the absorption point is from the Nat Geo explanation; keep it simple]**
The same sea that trapped him was cleaning his air. Just slowly enough.

### 8:05 THE ENDING NOBODY EXPECTED
[ON SCREEN: daylight. Harrison at home, awake at night, his bed rocking like a boat.]
Harrison was the only one of the twelve to come home.
For a long time, he had nightmares. He'd wake up feeling his bed sinking. He said he'd never go near the sea again. **[VERIFY: from interviews]**

[ON SCREEN: years later. Harrison in a diving helmet on a deck, facing the water. Nico beside him.]
And then, a few years later, he did something nobody expected.
He trained as a commercial diver. **[VERIFY: reported from about 2016]**
The man who spent sixty hours waiting at the bottom of the sea went back down into it. On purpose. **[VERIFY: competitor script says Nico presented his diploma; confirm before using]**

### 8:40 CLOSE
[ON SCREEN: the tiny bubble one last time, inside the huge black ocean.]
One toilet break. One unlocked door. One bubble. One bottle of Coke. And one hand, reaching out at the last possible moment.

[ON SCREEN: "WHAT WOULD YOU HAVE DONE?"]
If you woke up in that bubble tonight, would you wait in the dark... or swim for it?
Tell me in the comments.

---

## Why each section keeps people watching (open loop, then where it closes)

| Time | Question opened | Closed at |
|---|---|---|
| 0:00 | A dead man grabs your hand. How is he alive? | Bit by bit; fully at 7:20 |
| 0:15 | The thing keeping him alive was killing him | 4:25, then 7:20 |
| 0:35 | "That rule is about to decide who lives" | 1:15 (locked doors) |
| 1:15 | Every door is locked... "then one isn't" | 2:00 |
| 2:00 | "Remember that number. It's going to matter twice" | 4:25 and 6:40 |
| 2:45 | "Wait for what? Nobody knows he's alive" | 3:35 |
| 3:35 | Sounds in the water, "something else is happening to the air" | 4:25 |
| 4:25 | "He hears it. An engine" | 5:15 |
| 5:15 | Sounds move away, then stop | 6:00 |
| 6:00 | The hand squeezes back | 6:40 (can't go up) |
| 6:40 | Sealed in a chamber | 7:20 (how he survived) |
| 8:05 | "He did something nobody expected" | 8:20 |

About 1,115 spoken words: about 7.5 minutes at 150 words per minute, about 8 minutes with natural pauses.

---

## SHORT VERSION for B6 (record this, about 70 seconds)

You dive thirty meters down to collect twelve dead bodies.

Then one dead man grabs your hand.

His name was Harrison Okene. Sixty hours earlier, he was the cook on a tugboat off Nigeria.

At night, every man on that boat locked his cabin door, because of pirates.

At four thirty in the morning, Harrison got up to use the toilet.

That's when the boat flipped, and sank.

Every door was locked. Except one.

Behind it, at the top of a tiny washroom, was a bubble of air. Thirty meters down.

He climbed onto a mattress, held one bottle of Coke... and waited.

But every breath he let out was poisoning that bubble.

Forty hours. Fifty. Sixty.

Up top, his family was told he was dead.

Then a diver's light came through the water.

And Harrison reached out... and grabbed it.

The full story's on my channel. Would you have waited... or swum for it?

---

## Sources
ABC News (June and December 2013); National Geographic, "The Science Behind Man Surviving Underwater for Three Days"
(December 2013); SCMP; PBS NewsHour; All That's Interesting; LADbible. Competitor scripts were read only to find the gap
(The Infographics Show, Brew). No lines were copied from them.
