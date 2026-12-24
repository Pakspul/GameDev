# Lie Low

**Working title.** Four nights, four break-ins, one hideout. Each night you break in somewhere and then slip home through the streets, while the phone plays the police. They ask in every street whether you were there. People say yes or no, never when. So your route is your lie: get home, and don't let it show where home is.

The mechanic is that of the board game *Letters from Whitechapel* (hidden movement, a fixed hideout, officers who ask for traces), which we like. A mechanic is generally free to use; its name, map, texts, art and theme are not, so nothing in the game refers to it. We play a burglar, not a murderer, in a made-up town.

This replaced the first Lie Low, a manhunt across a country, on 24 December 2026. That one is shelved until we have a better idea for it: [LIE-LOW-MANHUNT.md](LIE-LOW-MANHUNT.md).

**Status: playable prototype, on the hub as Prototype.** Not yet played by a person on a real phone; every number comes from the autoplayer (below).

## How it plays

1. **Choose a hideout**, any street. It stays the same for all four nights.
2. **Choose tonight's break-in** out of three. You see where the officers wait. One less than 5 streets from home isn't allowed (unless all three are).
3. **Get home in 11 moves.** You move from street to street; two streets are next to each other when they share a corner.
4. After four nights at home you've won. You lose when you're arrested, when it gets light, or when you can't move any more.

| Move | How far | Officers | Per night |
|---|---|---|---|
| Walk | to a street that shares a corner | you can't pass a corner where one stands | always |
| Cab | two streets on | past them | 1, never to your own door |
| Back yard | to any street round the same block | past them | 2, home too |

**The officers** stand on corners. They set off after your first move of the night. Each turn every officer walks up to two corners. If he walked one or none, he also has time to do one thing:

- **Ask** about the streets at his corner, one by one, until he finds a trace. *Yes* gives a red footprint, *no* a cross.
- **Raid** one of those streets. If you're there, it's over. If not, they know that too.

So only an officer within one corner of a street can grab you there. The button says how many can.

**The eye** ("Their view") shows what the officers think at any moment: red streets are where you could be, purple houses are where you could live. It's all worked out from public facts, so it's no cheat, and it's how you see a detour work while you're playing.

**Watching it back** shows the whole game again with their thoughts on.

## How it differs from the board game

| Board game | Here | Why |
|---|---|---|
| About 200 numbered places | 64 streets | has to fit on a phone without zooming, and be easy to tap |
| Five officers, 15 moves or more | 2, 3 or 4 officers, 11 moves | the town is smaller, and a turn should be over in two or three seconds |
| The police hear the moment you get home | they hear at dawn | see the lessons below |
| Officers walk and act | after two corners there's no time to act | makes them easier to read, and less strong |
| One side is hidden from the other | you may look at what they think | on a phone there's no face to read |

## The officers

`src/hunters.js`. They write out, in effect, every route through the town that fits the facts: the break-in, how you moved (not where), where they stood, every yes and no, every raid that missed. That gives the chance per street that you're there now, that you've been there, and that you live there.

- **They never cheat.** The code only gets those facts, never the game. Tests check that, that the truth is never ruled out, and that the sums match a plain list of every possible route.
- **One thing is a guess:** they expect you to head home the short way (`mind.home`). That's what you can lie about.
- **They're not perfect.** Per level: how sure they must be for a raid (`arrest`), how much of where they walk is chance (`blur`), and how little they trust their sums of earlier nights (`doubt`).
- **They divide the town:** what one officer covers counts less for the next. Late in the night, and in later nights, they stand closer to where they think you live.

## What the autoplayer taught us

`npm run lie-low:sim` plays whole games in three ways: *sly* (looks at what they'd think after each move), *direct* (the shortest way home that isn't shut) and *random*. Measured on 24 December 2026, 600 towns per cell that weren't used for tuning (`npm run lie-low:sim 600 all sly,direct 700000`), about ±4 points:

| Four nights home | sly | direct |
|---|---|---|
| Easy (2 officers) | 75% | 35% |
| Normal (3) | 42% | 11% |
| Hard (4) | 15% | 6% |

*Random* never wins (0% of 600, just before the last small change). A game is about 25 moves.

What it took, in order:

1. **Perfect officers win everything** (0% for every way of playing). Fewer of them, and no time to act after two corners.
2. **Then running straight home was the best plan** (59% against 33% for sly), so lying was pointless. They now expect a straight run, break-ins are at least 5 streets away, and the head start is one move.
3. **Knowing the move you got home on gave the hideout away**: about 3 streets left after three nights, whatever you did. Now they hear at dawn, and there are 14 to 19 left. Only the traces count, and those are up to you.
4. **Cabs and yards per night, not per game.** With a stock for the whole game the sly player ran out in night 3 and got surrounded.
5. **Does the hideout matter?** Yes: against officers who forget earlier nights sly won 60 to 67%, against officers who remember 37 to 43%. That is what ties the four nights together.

**An open question:** a sly player who cares extra about hiding the hideout during the night did no better than one who only avoids being where they look. So what's proven to pay is being unpredictable; whether a long detour just to mislead them pays, a person has to find out.

Try other numbers without editing: `npm run lie-low:sim 200 normal sly,direct 1000 '{"moves":12,"levels":{"normal":{"officers":4}}}'`. Differences below 8 points need 600 games or more.

A person won't play like the autoplayer. Expect lower numbers in a first game; the game starts on Easy.

## What to find out by playing

- **Is a detour fun?** Do you walk away from home on purpose, and do you notice that it works?
- Do you use the eye? All the time (then the game may be too much arithmetic), or never (then they feel unfair)?
- Is it clear why you were caught?
- Is the officers' turn too slow? A tap on the map skips it.
- Are the streets easy to hit with a thumb on a small phone?
- Is choosing a hideout interesting, or do you tap "Choose one for me"?
- Is one lost night too harsh when it comes in night 4?

## Ideas for later

1. **Play the police.** The autoplayer runs, you walk the officers and ask. The code already keeps both sides apart. On a phone it needs a quick way to move three officers.
2. **Loot:** harder break-ins worth more, so there's a score besides winning.
3. **An officer with a character:** one who always guards bridges, one who raids on a hunch, told before you start.
4. **Two players on one phone**, with a "pass the phone" screen.
5. A real name ([NAMING.md](NAMING.md)).

Not planned: online play, location, anything that needs an account.

## Code

```
games/lie-low/
  index.html, style.css, strings.js   the page, its look (a town at night), texts in English and Dutch
  game.js          the shell: tapping the town, the panel, a move acted out, result, watching back, lobby, saving
  cover.webp       the hub's card (npm run lie-low:cover)
  src/config.js    every number
  src/map.js       the town from a seed: corners, streets, river, bridges, blocks, break-ins
  src/hunters.js   what the officers believe, where they walk and what they do
  src/core.js      Game: moves, the officers' turn, the facts, saving, a record per move
  src/bot.js       the autoplayer
  src/render.js    the town and everything on it (2D canvas), from one scene for playing and watching back
  src/audio.js     WebAudio sounds, no files
  src/rng.js       seeded randomness (a copy of Lasso's)
  fonts/           Barlow Semi Condensed (OFL), the same files as Freightown's
scripts/lie-low-sim.mjs     npm run lie-low:sim [games] [level|all] [styles|all] [first seed] [other numbers as JSON]
scripts/lie-low-cover.mjs   npm run lie-low:cover
tests/lie-low/              rules.test.mjs (Node), e2e.mjs (phone browser)
```

**Saving** (`lie-low.v2`): a game is its seed, level and list of moves, and is played again on loading. So **raise `version` in `config.js` whenever rules, numbers or maps change**: older games in progress are then dropped instead of ending up somewhere strange. Nothing is frozen yet; that comes when people play the daily.
