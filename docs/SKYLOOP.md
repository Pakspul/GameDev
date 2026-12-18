# Skyloop

*Working title.* A merge game for phones, played in portrait. Twelve stands on an apron, a loop round them. Drag a plane onto the same plane and they become one plane of the next tier. Your best planes fly the loop by themselves, and every lap pays coins. Coins buy new planes. Thirty planes, from a wooden glider to a starliner, and seven airfields on the way. Then a new season: your best planes become stars, stars buy perks that last, and the road goes faster each time.

**Status: prototype, playable (3 December 2026); seasons, perks, balloons, orders and merge chains added 18 December 2026** (see [The second pass](#the-second-pass-18-december-2026)). The rules, the balance, the screen and the tests are done. **The planes are cheap drawings made in code**, ready to be replaced one at a time with Blender renders (see [Models from Blender](#models-from-blender)). It is in release builds (published with the rest of the arcade since 3 December 2026, so it can be tried on a phone), with a Prototype tag on its hub card.

The genre is merge idle games, like the store screenshot this idea came from (Merge Planes, seen 3 December 2026). That game is a reference for the genre only. The name, planes, airfields, look and numbers are our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## How it plays

| Part | What happens |
|---|---|
| **Apron** | 12 stands, 3 × 4. A stand holds nothing, a plane (tier 1–30) or a gift crate. |
| **Merge** | Drag a plane onto a plane of the same tier: one plane of the next tier. Onto a free stand: it moves. Onto another tier: they swap. Two tier-30 planes don't merge. |
| **The loop** | The best planes on the apron fly the loop by themselves, as many as the airfield allows (4 at the start, 10 at the end). Their stands show a faint outline and a little "in the air" arrow. A lap takes 6 seconds and pays the plane's value when it passes the race gate (the two orange pylons on the left). Nobody has to send planes up or call them back: the game always flies the best ones. |
| **Buy** | The big button buys the highest tier the shop sells: the best tier made minus 3. The hangar (right button) lists all 30 planes and sells every tier up to that one. Each plane of a tier bought makes the next one of that tier 12% dearer. |
| **Scrap** | While a plane is dragged, Buy turns red: drop it there to scrap it for 30% of its tier's first price. That's the way out of a full apron with nothing to merge. |
| **Gift crates** | Every 40 seconds a crate lands on a free stand (at most two waiting), holding a plane 7 tiers below the best. Tap to open. |
| **Turbo** | Every merge charges it; ten merges fill it, and so does every new best plane. Tap: the loop flies 2.5× as fast for 20 seconds. |
| **New plane** | Making a tier for the first time pays one lap of it at once and fills the turbo. |
| **Airfields** | Meadow → Coast → Canyon → Tundra → Islands → City → Orbit. Making the goal plane (tier 6, 10, 14, 18, 22, 26) moves you to the next: one more plane in the air, and every lap pays 20% more. **Nothing is reset**: the apron comes along, only the scenery changes. |
| **The end of a season** | Tier 30, the Starliner, ends the road with a card. The game goes on: fill the apron with Starliners for stars, then start a new season. |
| **Merge chain** | Merges less than 3 s apart build a chain. From the third merge on, each pays ½, 1, 1½, at most 2 laps of the plane it made ("×4 +…" pops up on the stand). |
| **Balloons** | From tier 3 on, a hot-air balloon drifts across the screen every 45–80 s, for 12 s (it blinks before it's gone). Tap it: coins (15 s of income), a full turbo, or a gift crate 6 tiers below the best. Painted by what's inside: red/gold coins, orange bolt turbo, teal crate. |
| **Flight orders** | From tier 3 on, three chips under the airfield bar: small goals that count as you play (merge 15–30 times, make two planes of tier best − 1, fly laps, open 3 crates, use turbo twice, pop balloons, buy 10–18 planes). Done: 40 s of income, or (one in three, a red dot on the chip) a crate 5 tiers below the best. A different order takes its place at once. Tap a chip for what it asks and pays. |
| **Flight School** | Opens in the hangar (a second tab) once a tier-22 plane was made. Every plane on the apron of tier 16 or higher is worth stars: tier − 15, so a Starliner is ★15 and a full apron of them ★180. **Start season N** banks them and resets the apron, coins, airfields and orders. Stars, perks, the hangar's planes (`seen`) and the record stay. When a season is over, the airfield bar offers it ("★174 · new season ›"). |
| **Perks** | Bought with stars, for good. Level n+1 costs round(cost × grow^n). Tailwind (+25% per lap per level, 12 levels), Head start (start with two planes 3 tiers better per level; bought before the season's first merge or buy it counts at once), Ground crew (opens a crate or merges the best pair every 10 / 6 / 3 s, no chain), Crate drop (crates 6 s sooner), Afterburner (turbo +10 s), Wingman (+1 plane in the air, 2 levels), Lucky rivets (3% per level that a merge skips a tier), Night shift (time away +10%), Haggler (planes ×0.9). |
| **Weather** | From season 2 on, each season gets one at random, never the same twice in a row: Crate season (crates twice as often), Balloon festival (twice the balloons, coin balloons pay double), Gusty skies (turbo twice as long), Bargain season (planes 20% cheaper), Lucky skies (+10% lucky merges), Jet stream (laps +25%). |

## Honest, in an idle genre

The genre on the store is built on ads: "watch to double", Turbo for a video, offline earnings you can triple with an ad, notifications that your planes are waiting. Skyloop has none of that ([MISSION.md](../MISSION.md)):

- **Turbo, crates, balloons, orders and stars are earned by playing** (merges, time, taps), never by watching anything. A balloon is a thing in the sky to tap, not an offer.
- **Time away:** while the game is closed or in the background, planes earn at **half speed (up to 90% with Night shift), for at most 8 hours** (one night). On return a card says how much, with one button: Collect. No doubling, no notifications, no reminders. The cap is long on purpose: there is no reason to come back every hour.
- **While the page is open the planes always fly**, also behind the menu and the drawer, at full speed. Nothing stops you, nothing waits for a timer.
- The coins are the game's own and never leave it. They are not an arcade currency for help, so Skyloop has no `economy.js` and [ECONOMY.md](ECONOMY.md)'s rules don't apply (like Crystal Reels' play money).

## The numbers

Every number is in `src/config.js`. `npm run skyloop:sim` lets the autoplayer (`src/bot.js`: tap a balloon if one is up, open crates, merge every pair, use turbo, buy while it can, scrap the lowest plane when stuck) play a fresh game and prints when each tier was first made. Season 1, no perks (before the second pass in brackets):

| Tier | Looking every 2 s | Every 30 s |
|---|---|---|
| 6 (→ Coast) | 2 min (3½) | 4 min (5) |
| 10 (→ Canyon) | 6 min (12) | 11 min (15) |
| 14 (→ Tundra) | 18 min (31) | 27 min (36) |
| 18 (→ Islands) | 39 min (1 h 07) | 55 min (1 h 12) |
| 22 (→ City) | 1 h 20 (2 h 11) | 1 h 43 (2 h 20) |
| 26 (→ Orbit) | 2 h 28 (3 h 55) | 3 h 06 (4 h 06) |
| 30 (the end) | 4 h 16 (6 h 28) | 5 h 12 (6 h 40) |

So early tiers come every minute or two, and the last ones take about half an hour each, which is mostly time the planes fly while you do something else. Checking in every 30 seconds instead of every 2 costs about a fifth (balloons are missed, chains are rarer): being there pays, but looking away is never punished.

`npm run skyloop:sim -- --seasons 8` plays seasons in a row (half an hour more after each Starliner, then a new season, stars spent on the cheapest perk first):

| Season | Every 2 s | Every 30 s | Stars |
|---|---|---|---|
| 1 | 4 h 16 | 5 h 12 | 66–81 |
| 2 | 2 h 12 | 2 h 33 | 70–100 |
| 3 | 1 h 38 | 2 h 30 | ~100 |
| 4 | 1 h 32 | 1 h 40 | ~100 |
| 5–8 | 1 h 16 → 1 h 05 | 1 h 36 | ~110 |

The first new season halves the road; after that it gets faster slowly, because a season pays about 100 stars while each perk level costs more than the last. Where the extra speed comes from (season 1, every 2 s): without orders 5 h 06, without balloons 5 h 30, without chains 4 h 20, without all three 6 h 28. Real players are slower than the bot (they don't merge instantly), and time away adds at half speed.

Why these shapes:

- **A lap of tier t pays 2.25^(t−1)**, so a merged plane always earns more than the two did.
- **A new plane of tier t costs 20 × 2.8^(t−1)**: price grows faster than pay, so every tier takes a bit longer than the one before. Buying low tiers and merging them up is possible, but the 12% per plane bought stops it from paying off.
- **Buy sells the top shop tier**, not "the cheapest per tier-1 plane", so you never grind thousands of tier-1 merges.
- **Crates hold best − 7** and come every 40 s: an early tier is a real gift, and late in the game they are a small help, not the engine.
- **Balloon and order rewards are seconds of income**, with a small floor in coins (30 and 60) for the first minutes. A floor tied to the plane prices ran away: prices grow 2.8× a tier and pay only 2.25×, so late in the game "a quarter of a plane's price" was minutes of income. Their crates are best − 6 and best − 5: best − 3 made orders the engine of the whole game.
- **Chains are capped at 2 laps a merge**: uncapped, a fast merger (and the bot) kept one chain going for dozens of merges and it paid more than the loop.
- **Perks add up, they don't multiply** (Tailwind 4 is ×2, not ×5) and start at 8–60 stars, so the first season's ~80 stars buy five or six cheap levels. Stronger versions made season 2 take 23 minutes.
- `tests/skyloop/rules.test.mjs` holds the autoplayer to bands (first airfield in 1.5–8 min, tier 10 in 4–25 min, the last plane in 4–10 h, the last step more than 5× the tenth; season 1 gives at least 40 stars, season 2 is at least a fifth faster, and no season of the first four is under half an hour), so a change to a number can't quietly break the pace.

## Code

| File | What |
|---|---|
| `src/config.js` | Every number: apron, lap, pay, prices, crates, turbo, offline, airfields, chains, balloons, orders, seasons, perks, weather |
| `src/core.js` | The rules (`Sky`): stands, who flies, merge/move/swap, buy, scrap, crates, turbo, airfields, chains, lucky merges, balloons (`pop()`), orders, the ground crew, seasons (`starsPending`, `newSeason()`), perks (`buyPerk()`), weather, `tick(dt)` for time passing and `away(seconds)` for time away; events for the screen. Pure, runs in Node |
| `src/bot.js` | The autoplayer, for the simulation and the tests; `seasons()` plays season after season and spends stars |
| `src/planes.js` | The 30 planes as data (body, wings, tail, floats, booms, engines, stripes, colours), seen from above, nose up, in a 100-unit box; `ART` lists Blender pictures |
| `src/sprites.js` | Draws a plane from its data once per size and keeps it: parked, flying (props as a blur), shadow, locked (the hangar's silhouettes); uses a Blender picture where `ART` has one |
| `src/render.js` | The screen on one 2D canvas: the scenery per airfield (painted once per size, from a seed), the loop, the apron, planes on stands and in the air (shadows, contrails, spinning props, jet flames), coin pops, bursts, crates, the balloon (and where it is, for taps), chain and lucky pops |
| `src/audio.js` | Synthesised sounds (WebAudio) |
| `game.js` | The shell: dragging, tapping balloons, Buy, Turbo, the hangar and its Flight School tab, the HUD with the orders, cards (welcome back, airfield, the last plane, the school opens, a new season, start over), lobby, drawer, saving, the `?dev` switch |
| `strings.js` | English and Dutch, including the 30 plane names and the airfields |
| `scripts/skyloop-sim.mjs` | `npm run skyloop:sim` |
| `tests/skyloop/` | `rules.test.mjs` (Node) and `e2e.mjs` (phone browser: real drags, Buy, scrap, crate, turbo, hangar, airfield card, reload, time away, a balloon tap, orders, a new season and a perk) |

Saves under `skyloop.v1`: the game (`Sky.toJSON()`), when it was saved (for the time away), sound switches and tips shown. Where planes are on the loop, the balloon in the air and a running merge chain aren't saved. A save from before seasons loads as season 1 with no stars: its best plane becomes `seen`, and orders appear.

**Developer switch:** `?dev` after `index.html` (`?dev=0` off) shows pink buttons in play: +$ (×10 coins, at least 1,000), ×1 / ×5 / ×20 time, +★50 (also opens the school), +tier (a plane one tier above the best on a free stand), +1h of time away.

The frame loop runs at most 30 frames a second while the page is visible (planes are always moving) and stops when it's hidden.

## Models from Blender

The planes are drawn in code from `src/planes.js` so the game could be built and balanced first. A Blender render replaces a drawing without touching the game, the same way as Ironwing's units ([IRONWING.md](IRONWING.md#units-from-blender)):

1. **Seen from straight above, nose up** (towards −Y in the picture), orthographic camera, light from the top left, on a clear background, with a thin dark outline like the drawings.
2. **Square picture, the plane centred** in it, filling it like the drawing fills its 100-unit box (the drawing's `scale` says how full). Render at about 256 × 256 so it stays sharp on the biggest stands and in the cards.
3. **Propellers and rotors left out** (or as a hub only): the game spins the blades and draws the blur at the spots listed in `engines`. **Jet nozzles** are modelled; the game lights the flame behind them. If a model puts an engine somewhere else, change its `engines` entry to match.
4. Save it as `games/skyloop/sprites/t<NN>.png` (two digits: `t05.png`) and add it to `ART` in `src/planes.js`: `5: "sprites/t05.png"`. Shadows and the hangar's silhouettes are made from the picture automatically.
5. Keep each plane's main colour close to its `c.main`: the tier badges and the hangar use it.

Blender sources would go in `blender/skyloop/`, with a shared style sheet like `blender/ironwing/kit.py` (camera, light, outline, render size) and one script per plane. That can be done from a cloud session too ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)).

## The second pass (18 December 2026)

After playing it to the end on a phone: "fun, boring but ok. I like the merge, but now I'm stuck." The screenshot showed nine Starliners, a 29, 28 and 27, "Every plane made", and nothing left to do. Two problems:

1. **No end game.** Two Starliners don't merge, so a finished apron is a dead end. → **Seasons and the Flight School**: the Starliners become the currency of the next road. The apron-based star count makes finishing the apron worth something, and a new season is always a choice, never forced.
2. **Long stretches of only waiting.** → Three small things to do while the planes fly, all optional: **balloons** to tap, **flight orders** as short goals, **merge chains** for quick hands. Plus **weather** so the second and later seasons don't feel identical, and the **ground crew** perk so later seasons need less dragging.

Ideas not done (yet): a formation bonus for equal planes in the air (it fights merging, maybe good, maybe annoying), daily skies, landmarks per airfield, a season log in the hangar.

## Next

- **A playtest on a real phone** of the second pass: are balloons easy to hit while they move, do the order chips read at a glance, does season 2 feel fast enough to be fun?
- **Blender planes**, starting with the ones you see longest (tiers 1–10).
- **Airfield art**: the scenery is painted in code from a seed. It could get a landmark per airfield (lighthouse, mesa, igloo, harbour, skyline, space station).
- **A collection screen** in the hangar: every plane large, with a line about it.
- Maybe a second variant later (helicopters, boats), sharing `core.js` the way Tenfold's two variants do.
