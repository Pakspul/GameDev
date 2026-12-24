# Lie Low, the first version: a manhunt across a country

> **Shelved on 24 December 2026, the day it was made, and replaced by [another game with the same name](LIE-LOW.md).** Nobody has played it on a phone yet. It needs more thought: you couldn't see what the hunters believed, so you only found out in the replay whether a trick had worked, and energy, cash, food, trains and friends were a lot of rules around one idea.
>
> The code is in git at commit `33e119f`. To look at it or bring it back under a new name: `git show 33e119f:games/lie-low/src/hunters.js`, or `git archive 33e119f games/lie-low tests/lie-low scripts/lie-low-sim.mjs scripts/lie-low-cover.mjs | tar -x -C <somewhere else>`.
>
> Worth taking along if we pick it up again: show the player what the hunters think while they play (the new game's eye does), and the lessons of the simulator below. The rest of this page is as it was.

**Working title.** You're on the run for eight days; the phone plays the hunters. Everything you need also gives you away: a cash machine, a train, a friend. So you leave traces, and the trick is to leave the wrong ones. Reach the boat before they reach you, and then watch the hunt back from their side.

It started from a question: could a game like the television series *Hunted* work, and how could it be fun? The idea of a manhunt is free to use; the name and branding of the show are not, so nothing here refers to it. The country is made up, and so are its towns (`map.js` skips real place names it would make by accident).

**Status: playable prototype, on the hub as Prototype** (since 24 December 2026). Not yet played by a person on a real phone; every number comes from the autoplayer (below).

## Why this shape

- **Single player, offline.** The mission rules out servers, accounts and tracking, so no live multiplayer and no GPS game in the real world. The phone is the opponent.
- **A map, not stealth in 3D.** The fun of a manhunt is thinking ahead ("they'll know about that cash machine by tonight; where can I be by then?"), not sneaking past a guard. It's also far less work.
- **You're the fugitive first.** Lying is more fun than searching. Playing the hunters is an idea for later.

## How it plays

A day has four parts (slots): morning, afternoon, evening, night. In each you may do quick things first, then one thing that takes the slot. The hunters drive in the same slot, on what they knew at its start.

| Move | Takes | Costs | Gives | What the hunters learn (the next slot) |
|---|---|---|---|---|
| Cycle | a slot | 2 energy, 3 at night | one road further | nothing |
| Train | a slot | €10 per station on the ticket, 1 energy | up to four stations; not at night | where you got on, and **your ticket**. You may get off early |
| Lie low | a slot | | 3 energy, 5 at night | nothing, but staying longer gives a growing chance of a tip-off (20%, 40%, 60%) |
| Visit a friend | a slot | each friend once | full energy, €20, and where every car is | everything, if the friend is watched (15% on day 1, 5% more each day) |
| Cash machine | no time | once a day | €60 | you were there |
| **False trail** | no time | €10 | your spare card is used in another town with a cash machine, up to six roads away | *you were there*: exactly like the real thing |

- **By day, from day 2, somebody may recognise you** in any town: 12% with a station, 10% elsewhere.
- **Food** costs €10 every morning. Can't pay: −3 energy.
- **The boat:** on the morning of day 6 you hear which of the three harbours. Be there on day 8 in the afternoon or evening.
- **Cars:** you see them from two roads away. A faded car is where you last saw one.

**Cornered:** a car ends its slot in your town. Three ways out, each with a price:

| | Works | Price |
|---|---|---|
| Hide | depends on how sure they are: 85% on a hunch, 40% when they're half sure, 10% when they're certain | if it fails, it's over |
| Back door | always, with 4 energy and a free road | they know you were here; you're one town further, tired, with cars around |
| Pay someone to lie | always, once per escape | €30 |

So being cornered isn't a dice roll out of nowhere: the chance to hide *is* how well you misled them.

**The replay** shows the same escape in the hunters' control room: red where they thought you were, when your trick worked, and how narrowly they missed you.

## The hunters

`src/hunters.js`. They keep a chance for every town. Each slot it spreads along the roads; each clue sharpens it. Clues arrive a slot late, so they think the whole story through again every slot, with each clue at its own moment.

- **They never cheat.** The hunters' code only gets the list of clues, never the game, and a false trail looks exactly like a real one. A test guards that.
- **They weigh a card.** If you could have been in that town, they believe it. If you can't have got there, they see through it, and after each trick they see through they trust your card less. That also makes a *real* withdrawal less dangerous.
- **They commit.** A team with a lead (a town they're at least 10% sure of) drives there, two roads per slot, and searches for two more, unless something new comes in. Without a lead a team drives one road per slot.
- **On the last days** they expect you to head for the coast, but they don't know which harbour.

## What the autoplayer taught us

`npm run lie-low:sim` plays whole escapes in a few ways: *careful* (uses everything), *honest* (careful, but no false trails), *bike* (only cycles) and *random*. It only knows what a player can know. Measured on 24 December 2026 on 700 countries per cell that weren't used for tuning (`npm run lie-low:sim 700 all careful,honest,bike 500000`), about ±3 points per difference; *random* gets away 1% of the time (600 countries, before the last tuning).

| | careful | honest | only cycling |
|---|---|---|---|
| Easy (2 cars) | 91% | 85% | 87% |
| Normal (3 cars) | 86% | 78% | 80% |
| Hard (4 cars) | 77% | 68% | 72% |

The first version failed on the one thing that matters: **lying to the hunters made no difference** (59% with tricks, 60% without). What fixed it, in order:

1. **Clues arrive the next slot.** With a longer delay a trick came too late to matter.
2. **Teams commit to a lead.** At first they made a new, perfect plan every slot, which made them too rational to fool. An opponent you can read is more fun than a perfect one.
3. **Somebody recognises you now and then**, so cycling from village to village without a trace is no longer the best plan.
4. **A lead costs them time** (a search of two slots) and a card counts for more, so a trick really buys you something.

Lesson for next time: with 150 games per cell the result looked good twice when it wasn't. Differences below 5 points need 600 games or more, and a check on countries that weren't used for tuning.

A person won't play like the autoplayer, which works out the hunters' beliefs exactly. Expect lower numbers in a first game.

## What to find out by playing

- **Is lying fun?** Do you lay false trails because you *want* to, and do you notice when one works while you play, or only in the replay?
- Is it clear why you got cornered? If not, the news line has to say more.
- Is a slot-by-slot choice tense enough, or do you just keep cycling?
- 31 slots: is that 10 minutes, and does the middle (days 3–5) drag?
- Is the replay worth watching to the end, or should it be cut to the highlights?
- Are the towns easy to hit with a thumb, and is the map readable at night?

## Plan

1. **Prototype** (done): rules, hunters, autoplayer, map, replay, daily, three levels, English and Dutch.
2. **Playtest on a phone**, with the questions above. Only go on if fooling them is fun.
3. **Make the tricks richer**, one at a time, each measured with the simulator: leave your phone on a lorry, a disguise that lowers recognition, a friend who tells the hunters a story, borrowing a car (fast, but the number plate is known a day later).
4. **Characters:** a head of the hunt with a way of working (trusts cards, watches friends, guards stations), told before you start, so you adapt your lies.
5. **Replay as an episode:** cut to the best moments, with a map of the whole route at the end to share as a picture.
6. **Play the hunters:** the autoplayer runs, you get the clues. The code already keeps both sides apart.
7. **Two players on one phone**, taking turns behind a "pass the phone" screen.
8. A real name ([NAMING.md](NAMING.md)), art and sounds.

Not planned: online play, location, anything that needs an account.

## Code

```
games/lie-low/
  index.html, style.css, strings.js   the page, its look (a paper road map; a dark control room for the replay), texts in English and Dutch
  game.js          the shell: tapping the map, the panel, cornered, result, replay, lobby, saving
  cover.webp       the hub's card (npm run lie-low:cover)
  src/config.js    every number
  src/map.js       the country from a seed: towns, roads (never crossing), railway, harbours, friends
  src/hunters.js   what the hunters believe, and where they drive
  src/core.js      Game: moves, traces, being cornered, the boat, saving, a record per slot for the replay
  src/bot.js       the autoplayer
  src/render.js    the map and everything on it (2D canvas)
  src/audio.js     WebAudio sounds, no files
  src/rng.js       seeded randomness (a copy of Lasso's)
  fonts/           Barlow Semi Condensed (OFL), the same files as Freightown's
scripts/lie-low-sim.mjs     npm run lie-low:sim [games] [level|all] [styles|all] [first seed]
scripts/lie-low-cover.mjs   npm run lie-low:cover
tests/lie-low/              rules.test.mjs (Node), e2e.mjs (phone browser)
```

**Saving** (`lie-low.v1`): an escape is its seed, level and list of moves, and is played again on loading. So **raise `version` in `config.js` whenever rules, numbers or maps change**: older escapes in progress are then dropped instead of ending up somewhere strange. Nothing is frozen yet; that comes when people play the daily.

**Developer switch:** `?dev` after `index.html` shows what the hunters believe (red) and every car while you play.
