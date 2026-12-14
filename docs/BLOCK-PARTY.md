# Block Party

Drag blocks onto an 8×8 board. A full row or column bursts. Three pieces at a time; three new ones come when all three are placed. When none of them fits anywhere, you're stuck.

Two modes on one board:

| Mode | What you play for |
|---|---|
| **Classic** | Endless, for a high score. Combos and multi-line clears score most. The deals get a little less kind as the score climbs. |
| **Gems** | Levels. Some blocks hold a gem (ruby, sapphire, emerald, topaz); clear the line a gem is in to collect it. Find every gem shown at the top to clear the level. Stars count pieces used. |

Plus a **daily**: a gem board made from the date, the same for everyone, as hard as level 30.

It started as #3 on [BACKLOG.md](BACKLOG.md) ("Block Party"), and was built on 12 December 2026 after a niece was seen playing a gem variant of the genre on her phone. The genre (Block Blast, 1010!, Woodoku) is a reference only: the name, look, gems, levels and numbers are our own.

**Status: playable, on the hub as New.** Not yet tested by a person on a real phone; balance comes from the autoplayer (below).

## Decisions (and why)

| Question | Decision |
|---|---|
| 8×8 or 9×9 with 3×3 boxes? | **8×8, rows and columns only.** That's the board people know from the gem variant; 9×9 with boxes is a different game (Woodoku-style) and could be a later mode. The backlog said 9×9; this replaces that. |
| Do pieces rotate? | **No**, as is usual in the genre. You play the shape you're given; that's the puzzle. |
| What happens when you're stuck? | **You're asked, not thrown out.** The mobile versions offer "watch an ad to continue" here. We show a card: use help (Undo, Swap, Bomb, paid with coins you earned) or End. Nothing is for sale. |
| Gems: in a mode of their own or on top of Classic? | **A mode of their own, with levels.** Classic stays pure (score only). Gem levels have a goal, so they can have stars and pay coins like other games' levels. |
| Can a level start as a trap? | **No.** The generator only keeps a board the autoplayer can win from a fresh start without help; otherwise it tries the next seed (`levels.js` `makeLevel`). |
| Are deals fair? | Mostly. A tray is redrawn until every piece fits somewhere (or one does, if none can). Classic allows fewer redraws as the score climbs (`config.js` `deal.tries`), and big pieces come less often on a crowded board. |
| Currency? | **Coins.** Gems are the thing you collect in a level, so they can't also be money. |

## Rules in detail

- **Placing** scores 1 per block.
- **Clearing** scores 10 per block cleared × the number of lines cleared at once × the combo. A row and a column at once clear together (the shared block counts once).
- **Combo:** every placement that clears adds one; it lasts as long as you clear at least once every three placements. An empty board after a clear is a bonus (300 × combo).
- **Gems** sit in pale blocks so they stand out. A level starts with about 40% of its goal on the board; the rest arrive in dealt pieces, and only kinds still needed. A gem counts when its block is cleared (by a line or a bomb).
- **Levels** grow from one kind of gem and 7 gems (level 1) to three kinds (from level 11) and up to 48; the board starts fuller as you go. Tiers: 1–10 Easy, 11–25 Medium, 26–50 Hard, then Expert.
- **Stars** (gem levels and the daily): three for par pieces or fewer (par = 6 + 1.25 per gem), two up to 1.4 × par, one for any win. Help costs a star.
- **Help** (priced by [ECONOMY.md](ECONOMY.md)): **Undo** (a *boost*: the last piece back; one step; the next deal stays the same, so it can't reroll), **Swap** (a *boost*: new pieces for the ones not yet placed; can't be undone), **Bomb** (*heavy*: blows up a 3×3 square of blocks, and its gems count). Priced at the level's tier, the daily as Hard, Classic by score (Easy below 2,500, Medium below 8,000, Hard below 20,000, then Expert). Each repeat in one game costs double.
- **Coins:** gem levels pay for new stars; the daily pays twice a Hard level plus the streak bonus; Classic pays the first time ever you reach 1,000, 2,500, 5,000, 8,000, 12,000, 20,000 points and every 10,000 after that.

## Balance: the autoplayer

`src/bot.js` looks one piece ahead: for every piece and spot it plays the move and judges the board (points, gems, holes, ragged edges, nearly full lines, whether the other pieces still fit). `npm run block-party:sim classic [runs]` and `npm run block-party:sim levels [from] [to]` print how it does.

On 12 December 2026: Classic median about 25,000 points in about 140 pieces (widely spread: some runs die early, some go past 100,000). Gem levels 1–80: all won, stars 1/2/3 roughly 25% / 50% / 25%. A person plans better and keeps worse books, so this is a floor. `rules.test.mjs` checks it still wins the first 40 levels and gets a median Classic score above 3,000.

Things to check in a playtest: is Classic too long or too kind early on (`deal.tries`)? Is par fair for three stars (`levels.par`)? Do gems arrive too slowly late on (`levels.pieceGem`, `levels.onBoard`)?

## Code

```
games/block-party/
  index.html, style.css, strings.js, economy.js   the page, its look, texts in English and Dutch, prices
  game.js           the shell: dragging, the HUD (score, or gems to find with their stars meter), help, the stuck card, coins, lobby, result, saving
  src/config.js     every number
  src/rng.js        seeded randomness (a copy of Tenfold's); FROZEN
  src/shapes.js     the pieces and their weights; FROZEN order
  src/core.js       Board: placing, clearing, combo, score, gems, fair deals, stuck, undo/swap/bomb, saving
  src/levels.js     gem levels and the daily from a seed, checked by the autoplayer; FROZEN
  src/bot.js        the autoplayer (tuning, tests, and the level check)
  src/render.js     the board, blocks and gems drawn in code (cached as sprites), drag preview, effects
  src/audio.js      WebAudio sounds, no files
  fonts/            Nunito (OFL)
  cover.webp        the hub's card (npm run block-party:cover)
scripts/block-party-sim.mjs   npm run block-party:sim
scripts/block-party-cover.mjs npm run block-party:cover
tests/block-party/            rules.test.mjs (Node), e2e.mjs (phone browser)
```

The game changes its state at once and lists what happened (`place`, `clear`, `perfect`, `deal`, `bomb`, `stuck`, `won`, `lost`, `undo`); the renderer turns those into effects (pops, bursting lines with sparks, gems flying to their counter in the HUD, score popups, "Great!"). Frames run only while something moves or a piece is held.

**Dragging:** the piece floats a little above the finger so you can see where it goes; its shadow shows on the board where it would land, and the lines it would complete light up in its colour. A drop where it doesn't fit flies back to the tray. Pieces that fit nowhere are dimmed in the tray.

**Saving** (`block-party.v1`): mode, coins, Classic's best, the run in progress and how far Classic has paid, each level's stars and the highest level open, the level in progress, the daily (with its game of today), sound and vibration. A game in progress is stored whole (board, tray, random state, the one undo step), so it carries on exactly.

**Frozen:** levels are made from their number, so `src/rng.js`, `src/shapes.js` (order and weights), `src/levels.js`, the deal code in `src/core.js` and the autoplayer (it checks levels) must not change, or saved stars would point at different boards and the daily would differ between versions. `rules.test.mjs` fingerprints the first levels, deals and the daily. Change them only on purpose, with a new save key.

## The hub's card

`cover.webp` is a still from the game: a staged board drawn by the real renderer on the game's own party lights, with a row bursting, a combo popping up and the next piece held over the line it would clear (`npm run block-party:cover`). Rerun it when the look changes.

## Tests

- `npm run test:block-party`: placing, rows and columns (also at once), score, combo and its grace, the perfect bonus, deals only after the third piece, fair deals, stuck and End, undo (and that it can't reroll), swap, bomb with gems, gems collected and a level won, gems in pieces only of kinds still needed, stars against par, a saved game carrying on exactly, levels growing without a full line at the start, the autoplayer floor, milestones and price tiers, frozen fingerprints.
- `tests/block-party/e2e.mjs`, through real drags in a phone browser: the lobby, a drag placing a piece, a drop that doesn't fit going back, clearing a row, Undo, Swap and Bomb with their prices, leaving and resuming (also after a reload), getting stuck and ending, a gem level won with three stars and coins and the next level opened, the daily paying its stars.

## Ideas for later

- A 9×9 mode with 3×3 boxes that also clear.
- More level types: blocks of ice that need two clears, locked cells, a move limit.
- A hint (a *peek*): show where the autoplayer would put a piece.
- A hub card that is a still from the game, like Ironwing's and Scrap Circuit's.
