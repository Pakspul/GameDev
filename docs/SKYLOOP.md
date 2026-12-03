# Skyloop

*Working title.* A merge game for phones, played in portrait. Twelve stands on an apron, a loop round them. Drag a plane onto the same plane and they become one plane of the next tier. Your best planes fly the loop by themselves, and every lap pays coins. Coins buy new planes. Thirty planes, from a wooden glider to a starliner, and seven airfields on the way.

**Status: prototype, playable (3 December 2026).** The rules, the balance, the screen and the tests are done. **The planes are cheap drawings made in code**, ready to be replaced one at a time with Blender renders (see [Models from Blender](#models-from-blender)). It is in release builds (published with the rest of the arcade since 3 December 2026, so it can be tried on a phone), with a Prototype tag on its hub card.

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
| **The end** | Tier 30, the Starliner, ends the road with a card. The game goes on, for anyone who likes to watch the loop. |

## Honest, in an idle genre

The genre on the store is built on ads: "watch to double", Turbo for a video, offline earnings you can triple with an ad, notifications that your planes are waiting. Skyloop has none of that ([MISSION.md](../MISSION.md)):

- **Turbo and crates are earned by playing** (merges, time), never by watching anything.
- **Time away:** while the game is closed or in the background, planes earn at **half speed, for at most 8 hours** (one night). On return a card says how much, with one button: Collect. No doubling, no notifications, no reminders. The cap is long on purpose: there is no reason to come back every hour.
- **While the page is open the planes always fly**, also behind the menu and the drawer, at full speed. Nothing stops you, nothing waits for a timer.
- The coins are the game's own and never leave it. They are not an arcade currency for help, so Skyloop has no `economy.js` and [ECONOMY.md](ECONOMY.md)'s rules don't apply (like Crystal Reels' play money).

## The numbers

Every number is in `src/config.js`. `npm run skyloop:sim` lets the autoplayer (`src/bot.js`: open crates, merge every pair, use turbo, buy while it can, scrap the lowest plane when stuck) play a fresh game and prints when each tier was first made:

| Tier | Looking every 2 s | Every 30 s |
|---|---|---|
| 6 (→ Coast) | 3½ min | 5 min |
| 10 (→ Canyon) | 12 min | 15 min |
| 14 (→ Tundra) | 31 min | 36 min |
| 18 (→ Islands) | 1 h 07 | 1 h 12 |
| 22 (→ City) | 2 h 11 | 2 h 20 |
| 26 (→ Orbit) | 3 h 55 | 4 h 06 |
| 30 (the end) | 6 h 28 | 6 h 40 |

So early tiers come every minute or two, and the last ones take about 40 minutes each, which is mostly time the planes fly while you do something else. Checking in only every 30 seconds costs almost nothing, so the game never punishes looking away. Real players are slower than the bot (they don't merge instantly), and time away adds at half speed.

Why these shapes:

- **A lap of tier t pays 2.25^(t−1)**, so a merged plane always earns more than the two did.
- **A new plane of tier t costs 20 × 2.8^(t−1)**: price grows faster than pay, so every tier takes a bit longer than the one before. Buying low tiers and merging them up is possible, but the 12% per plane bought stops it from paying off.
- **Buy sells the top shop tier**, not "the cheapest per tier-1 plane", so you never grind thousands of tier-1 merges.
- **Crates hold best − 7** and come every 40 s: an early tier is a real gift, and late in the game they are a small help, not the engine.
- `tests/skyloop/rules.test.mjs` holds the autoplayer to bands (first airfield in 1.5–8 min, tier 10 in 6–25 min, the last plane in 4–10 h, the last step more than 5× the tenth), so a change to a number can't quietly break the pace.

## Code

| File | What |
|---|---|
| `src/config.js` | Every number: apron, lap, pay, prices, crates, turbo, offline, airfields |
| `src/core.js` | The rules (`Sky`): stands, who flies, merge/move/swap, buy, scrap, crates, turbo, airfields, `tick(dt)` for time passing and `away(seconds)` for time away; events for the screen. Pure, runs in Node |
| `src/bot.js` | The autoplayer, for the simulation and the tests |
| `src/planes.js` | The 30 planes as data (body, wings, tail, floats, booms, engines, stripes, colours), seen from above, nose up, in a 100-unit box; `ART` lists Blender pictures |
| `src/sprites.js` | Draws a plane from its data once per size and keeps it: parked, flying (props as a blur), shadow, locked (the hangar's silhouettes); uses a Blender picture where `ART` has one |
| `src/render.js` | The screen on one 2D canvas: the scenery per airfield (painted once per size, from a seed), the loop, the apron, planes on stands and in the air (shadows, contrails, spinning props, jet flames), coin pops, bursts, crates |
| `src/audio.js` | Synthesised sounds (WebAudio) |
| `game.js` | The shell: dragging, Buy, Turbo, the hangar, the HUD, cards (welcome back, airfield, the last plane, start over), lobby, drawer, saving |
| `strings.js` | English and Dutch, including the 30 plane names and the airfields |
| `scripts/skyloop-sim.mjs` | `npm run skyloop:sim` |
| `tests/skyloop/` | `rules.test.mjs` (Node) and `e2e.mjs` (phone browser: real drags, Buy, scrap, crate, turbo, hangar, airfield card, reload, time away) |

Saves under `skyloop.v1`: the game (`Sky.toJSON()`), when it was saved (for the time away), sound switches and tips shown. Where planes are on the loop isn't saved: they spread out again on loading.

The frame loop runs at most 30 frames a second while the page is visible (planes are always moving) and stops when it's hidden.

## Models from Blender

The planes are drawn in code from `src/planes.js` so the game could be built and balanced first. A Blender render replaces a drawing without touching the game, the same way as Ironwing's units ([IRONWING.md](IRONWING.md#units-from-blender)):

1. **Seen from straight above, nose up** (towards −Y in the picture), orthographic camera, light from the top left, on a clear background, with a thin dark outline like the drawings.
2. **Square picture, the plane centred** in it, filling it like the drawing fills its 100-unit box (the drawing's `scale` says how full). Render at about 256 × 256 so it stays sharp on the biggest stands and in the cards.
3. **Propellers and rotors left out** (or as a hub only): the game spins the blades and draws the blur at the spots listed in `engines`. **Jet nozzles** are modelled; the game lights the flame behind them. If a model puts an engine somewhere else, change its `engines` entry to match.
4. Save it as `games/skyloop/sprites/t<NN>.png` (two digits: `t05.png`) and add it to `ART` in `src/planes.js`: `5: "sprites/t05.png"`. Shadows and the hangar's silhouettes are made from the picture automatically.
5. Keep each plane's main colour close to its `c.main`: the tier badges and the hangar use it.

Blender sources would go in `blender/skyloop/`, with a shared style sheet like `blender/ironwing/kit.py` (camera, light, outline, render size) and one script per plane. That can be done from a cloud session too ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)).

## Next

- **A playtest on a real phone**: is the drag comfortable, are 12 stands enough, does the pace feel right in the first ten minutes?
- **Blender planes**, starting with the ones you see longest (tiers 1–10).
- **Airfield art**: the scenery is painted in code from a seed. It could get a landmark per airfield (lighthouse, mesa, igloo, harbour, skyline, space station).
- **A collection screen** in the hangar: every plane large, with a line about it.
- Maybe a second variant later (helicopters, boats), sharing `core.js` the way Tenfold's two variants do.
