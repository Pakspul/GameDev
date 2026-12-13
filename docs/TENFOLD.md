# Tenfold

One rule, two boards: **ten pieces of one number on top of a stack become one piece of the next number.** Deals bring low numbers; you build the high ones. Every new highest number is a target, and some targets open a new column or cell. A run ends when there's no room left.

| Variant | Plays like | The board |
|---|---|---|
| **Chips** | Coin sort (the merge-sort genre) | 12 columns (7 open at the start) of up to ten chips. Tap a column, then another: its top run moves onto the same number or into an empty column, as many as fit. **Deal** puts new chips on the shortest columns. |
| **Honeycomb** | Hexa Sort | A honeycomb of 37 cells (the six corners start shut). Drag one of three offered stacks onto a free cell. Touching stacks with the same number on top pass those pieces to one of them; a merge can set off a chain. Three new stacks come when all three are placed. |

Both started as ideas in [BACKLOG.md](BACKLOG.md) (Honeycomb was #6) and became one game on 2 December 2026. The genres are references only: the name, rules details, look and numbers are our own.

**Status: playable, on the hub as New.** Not yet tested on a real phone by a person: the balance comes from the autoplayer (see below), so playtesting is the next step.

## Decisions (and why)

| Question | Decision |
|---|---|
| A variant of Sortery? | **No, a game of its own.** Sortery's levels are solvable puzzles with par and stars; Tenfold has no solved state, you survive and climb. The two share only the move rule ("the top run moves onto the same colour or into an empty container"), which is a few lines. |
| Chips and Honeycomb: one game or two? | **One game, two variants on one page.** They share the merge, the deal window, targets, unlocks, score, help, saving and the shell; only the board's rules and drawing differ (`src/chips.js`, `src/hive.js`). Unlike Sortery's variants, both are 2D canvas, so one page is simpler than two. |
| Ten merge into one of the next number, also in Honeycomb? | **Yes**, so both variants climb the same way. Hexa Sort clears ten; here the new piece stays on the cell, so cells fill up faster. That's why Honeycomb's board is bigger (radius 3) and its window narrower (below). |
| Pieces called coins? | **No: chips.** Coins are a currency in several of our games. The currency here is **sparks**. |
| Ads' "watch a video for a slot"? | Gone. Columns and cells open only by reaching targets. |
| Runs, levels or both? | **Endless runs plus a daily** (2 December). **Levels, Sprint and Past days added** (13 December), see "Beside the run". A run is saved after every move and can be resumed any time (also after closing the app). The daily is the same seed for everyone: make the goal (10, on Tuesdays 9) for three stars, one less for two, two less for one. |
| Earning sparks without giving up a run | **Every kind of game has its own save slot.** Before, a run only paid the first time each number was ever made, so after pushing one run far the daily was the only income; playing more meant throwing the run away. |

## Rules in detail

- **The deal window.** A deal draws numbers from the top few numbers up to the highest made (`config.js` `window`): four at first, widening as the run climbs (five from 9, six from 12…). A wider window is more to sort, which is what eventually ends a run. Low numbers are drawn more often than high ones.
- **Stragglers.** A number below the window that's still on the board keeps coming in deals until it's gone, then never again. Without this, a few leftover low pieces could never reach ten and would block a column forever.
- **Chips' deals go to the shortest columns** (ties from the seed), on 60% of the open columns. So a tall column you're building is spared: what you see is what the next deal will spare. A column holds ten, so only a column of one number can merge.
- **Honeycomb's gather rule.** When a stack is placed, it and its neighbours with the same top number gather onto one of them: a stack of only that number first (so mixed stacks open up), then the one with most of it on top, then the stack just placed. After that, each stack that changed is checked again, so chains run on.
- **Score:** a merge into n scores 10 × n, times the number of the merge in the chain (×2 for the second merge from one move, ×3 for the third…).
- **Help:** Hint (shows the move the autoplayer would make), Undo (one step: the last move, placement or deal; a deal undone comes back the same, so undo can't reroll) and Clear (take the top run off one stack). Priced by [ECONOMY.md](ECONOMY.md): Hint is a *peek*, Undo a *boost*, Clear *heavy*, at the tier of the highest number made (up to 6 Easy, 7–9 Medium, 10–12 Hard, then Expert; the daily and past days as Hard, a level as its own tier). Using one again in the same game costs double. **In a run the doubling starts over at each new highest number**: a run is hundreds of moves long, and without that a fourth Clear cost 2,400. Where stars are given, any help costs a star. A sprint has no help.
- **Sparks:** see the table below.

## Beside the run

The lobby has four tabs per variant. Each has its own game in progress, so none of them touches the run.

| Way to earn | How it works | Pays |
|---|---|---|
| **Run** | Endless. "New run" asks before throwing one away. | A number made for the first time ever (per variant) pays like a level of its tier |
| **Levels** | Numbered and endless: make a 6 (1–10), 7 (11–25), 8 (26–50) or 9 (from 51) on a fresh board. The same for everyone; `buildLevel` passes over any seed the autoplayer can't win, and its deals (Chips) or placements (Honeycomb) are the par | By tier, for new stars only: 3 at or under par, 2 up to 1.4 × par, else 1 |
| **Sprint** | A small board (Chips: six columns, 12 deals; Honeycomb: 19 cells, 8 sets). "Finish" after the last deal | One spark per 35 points (Honeycomb 25), at most a Medium level. Repeatable, so deliberately low |
| **Daily** | Today's seed with the weekday's twist | Twice a Hard level, with the streak bonus |
| **Past days** | Every daily since 2 December 2026 that isn't finished | Like a Hard level, once per day |
| **Orders** (runs) | "5 × 3": that many on top of one stack, handed in; they leave the board | 0.3 of a level of the run's tier |
| **Missions** | Three at a time, counted in every game (merges, chains, score, levels, orders, sprints) | 0.5, 1 or 1.5 Medium levels |

Saves from before 13 December only remember the last daily, so earlier days that were played then can be played once more under Past days.

## Extras

| Extra | Rule | Where |
|---|---|---|
| **Hold** | Chips: a pocket for up to three chips of one number (the top run of a column), put down like a move. Honeycomb: one stack, placed later or swapped. A full Chips board isn't lost while the pocket can take chips | Everywhere |
| **Wild** (★) | Takes the number of whatever it touches; on its own in a column it stays wild | New runs, Medium levels and up, Sprint, Thursday and Saturday dailies |
| **Frozen** | One stack starts frozen (four pieces of one number) until a merge right next to it | New runs, Hard levels and up, Friday and Saturday dailies |
| **Orders** | See above | Runs |

Daily twists by weekday: Sunday and Monday classic; Tuesday a tight board (six columns or a fuller honeycomb, goal 9); Wednesday no undo; Thursday wild; Friday frozen; Saturday both.

**A game keeps its own rules.** `rules` and `setup` are saved with each game, and the extras draw from their own random stream (`Board.x`), so a seed with no rules deals exactly as before. A run saved before the extras gets Hold and Orders (both only do something when you use them) but no wild or frozen pieces. `modes.test.mjs` checks that such a run goes on identically.

## Balance: the autoplayer

`src/bot.js` is a plain autoplayer: for Chips a person's sorting habits (merge, then pile onto a column of one number, then start a home for a number that has none, else deal); for Honeycomb a one-move look-ahead that values free cells. `npm run tenfold:sim` plays 40–60 runs per variant and prints how far they get.

At the time of writing (2 December 2026): Chips' autoplayer reaches a median highest number of about 17 in ~750 actions; Honeycomb's about 10 in ~150 placements. A person plays differently from the bot (worse at bookkeeping, better at planning), so these are a floor for tuning, not a promise. `tests/tenfold/rules.test.mjs` checks the median doesn't drop below 9 (Chips) and 8 (Honeycomb).

Things to check in a playtest: does Chips get long-winded past 12? Is Honeycomb too short? (Levers: `hive.radius`, `hive.window`, `hive.stack`, `chips.deal.share`, `chips.deal.runLen`, `window.span`.)

Levels, sprint and the twists were tuned with it too: at the time of writing (13 December 2026) the autoplayer needs about 70 moves (7 deals) to make a 6 in Chips and 22 placements in Honeycomb, about 200 moves and 88 placements to make a 9; a sprint scores about 650 (Chips) and 410 (Honeycomb). Not yet tested on a phone by a person.

## Code

```
games/tenfold/
  index.html, style.css, strings.js, economy.js   the page, its look, texts in English and Dutch, prices
  game.js           the shell: input for both variants, HUD with the road of targets, help, sparks, lobby, result, saving
  src/config.js     every number (also levels, sprint, twists and the extras), and tierOf
  src/rng.js        seeded randomness (a copy of Bubbleworks'); FROZEN
  src/core.js       Board: merge, the deal window and stragglers, targets and unlocks, score, undo, saving a run
  src/chips.js      Chips: moves, deals, stuck
  src/hive.js       Honeycomb: the hex layout, placing, gathering and chains, the tray
  src/bot.js        the autoplayer (hints, level pars, tuning and tests)
  src/modes.js      levels, sprint, the daily's twists, past days, missions (pure logic)
  src/render.js     both boards on one 2D canvas
  src/audio.js      WebAudio sounds, no files
  fonts/            Rubik (OFL)
  cover.webp        the hub's card (npm run tenfold:cover)
scripts/tenfold-sim.mjs     npm run tenfold:sim
scripts/tenfold-cover.mjs   npm run tenfold:cover
tests/tenfold/              rules.test.mjs and modes.test.mjs (Node), e2e.mjs (phone browser)
```

**The renderer replays events.** The game changes its state at once and lists what happened (`move`, `merge`, `deal`, `place`, `clear`, `unlock`…). `render.js` keeps its own copy of the board and plays those events onto it one after another, with flights and pops. A new move while one is still playing jumps the picture to where the last one ends, so fast play never lags. Frames run only while something moves. If, once everything has played, the picture doesn't match the game, it shows the game and counts a resync; the e2e test fails on any resync, so a bug there can't hide.

**Saving** (`tenfold.v1`): the chosen variant and lobby tab, sparks, best per variant, how far each variant has paid, the daily's stars per day, level stars, the sprint best, the missions, sound and vibration, and per variant one game in progress for each kind (`Board.toJSON`: seed, rules, setup, state, the one undo step). Only a game being played is saved; the board behind the menu never is. A finished game is paid at once (`settle`), before the result screen appears.

## The hub's card

`cover.webp` is a still from the game: a staged honeycomb drawn by the real renderer (`npm run tenfold:cover`). Rerun it when the look changes.

**Frozen:** a run is its seed plus every move, so the generator in `src/rng.js`, `core.js`'s `makeRuns` and `dealWeights`, and the order of random draws in `chips.js` and `hive.js` must not change, or saved runs and today's daily would go on differently. `rules.test.mjs` fingerprints the first deals of both variants and the daily seeds. Change them only on purpose, with a new save key.

## Tests

- `npm run test:tenfold`: moves, merges, targets and unlocks, deals to the shortest columns, the run ending, undo (and that it can't reroll a deal), a saved run carrying on exactly, Honeycomb's layout, gathering and chains, the daily's stars, the frozen fingerprints, and the autoplayer floor.
- `modes.test.mjs`: hold, wild, frozen stacks, orders, saves from before the extras, levels (winnable, same par), sprint, the twists, past days and missions.
- `tests/tenfold/e2e.mjs`, through real taps in a phone browser: the lobby, moving chips, picking up another column, Deal, a merge reaching a target and opening a column, Undo and Clear with their prices, leaving and resuming (also after a reload), dragging and tapping in Honeycomb with a gather and merge, a run ending, the daily paying three stars, hold, hint, an order, prices starting over, the New run question, a level, a sprint, a past day, the run left untouched by all of those, a mission, and no renderer resyncs.

## Ideas for later

- Shuffle for Honeycomb's tray (a *boost*).
- More variants on the same core: a grid where pieces slide, or a 3D look for Chips.
