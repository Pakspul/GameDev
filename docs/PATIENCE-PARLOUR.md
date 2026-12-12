# Patience Parlour

Solitaire, five ways, on a card table in an old parlour. Every deal you get was won by a solver first, so a deal can always be won; undo and hints are free, as often as you like.

| Game | Rules in one line | Choices |
|---|---|---|
| **Klondike** | Seven columns, build down in alternating colours, kings into empty columns, aces up by suit. | Draw 1 (relaxed) or Draw 3 (classic); passes through the stock unlimited |
| **FreeCell** | All cards face up, four free cells; a run moves when there's room to move it card by card. | |
| **Spider** | Two decks' worth in ten columns; build on any card one higher, only one-suit runs move, a full king-to-ace run leaves. | 1 suit (gentle), 2 suits (tricky), 4 suits (fiendish) |
| **Pyramid** | Take away pairs that make 13 (a king alone) from a pyramid of 28; three times through the stock. | |
| **TriPeaks** | Play cards one higher or lower than the waste card (king and ace touch) off three peaks; chains score. | |

Plus a **daily deal** per game (Klondike Draw 1, FreeCell, Spider 2 suits, Pyramid, TriPeaks), the same for everyone, with a streak for days with at least one daily solved.

It is #2 on [BACKLOG.md](BACKLOG.md) ("Patience Parlour"), built on 12 December 2026 when asked for "Solitaire with some fun variants". The rules are centuries old and free; the name, look, cards and code are our own. Microsoft's collection is only a reference for what's in such a collection.

**Status: playable, on the hub as New.** Not yet tested by a person on a real phone.

## Decisions (and why)

| Question | Decision |
|---|---|
| Which games? | **The backlog's four, plus TriPeaks.** Klondike, FreeCell and Spider are what people mean by solitaire; Pyramid and TriPeaks are short and playful, a change of pace. |
| Can a deal be lost from the start? | **No.** Every deal comes from a list made offline: deal *n* is the first seed the solver could win (`scripts/patience-deals.mjs`). The solver sees the face-down cards, so a person can still lose by playing, but never because the deal was dead. |
| Lists or solving on the phone? | **Lists.** Solving can take seconds (Spider with four suits: up to a minute for a hard one), too slow for a tap on New. The lists hold only which try won per deal number (a small number each), so they cost a few KB. |
| Doesn't that make the deals easier? | **A little.** The solver has a budget, so the very hardest winnable deals are left out. For a phone game that's welcome. Shares of random deals won within the budget: Klondike 78% (Draw 1) and 72% (Draw 3), FreeCell 97%, Spider 97% / 67% / about 10% (1 / 2 / 4 suits), Pyramid 63%, TriPeaks 92%. |
| Coins, stars, a shop? | **None.** Solitaire is about the deal, not a meta game: undo and hints are free and unlimited, like at a real table. What's kept is wins, best time and fewest moves per game, and the daily streak. So no `economy.js`. |
| Tap or drag? | **Both.** A tap sends a card (or the run on it) to the best place: its foundation, then a column with cards, then an empty column (FreeCell: then a free cell). Drag for anything else. Pyramid: tap two cards (or drag one onto the other). |
| Automatic moves? | **FreeCell only**, as is usual there: a card nothing could still want goes up by itself. Klondike and FreeCell offer **Finish** once the rest can go up without thinking. |
| Dead ends? | Klondike, FreeCell, Spider: when no useful move is left, a card says so and offers a new deal (or undo). Pyramid and TriPeaks end when nothing fits and the stock is done, with Try again. |

## Rules in detail

- **Klondike:** draw 1 or 3; when the stock is empty, a tap turns the waste back over. Any face-up run moves. Cards on the foundations can come back down.
- **FreeCell:** a run of *n* cards moves when *n* ≤ (free cells + 1) × 2^(empty columns), not counting a column moved into. Safe cards go up by themselves: an ace or 2, or a card whose two opposite-colour foundations are at least one below it.
- **Spider:** a deal puts one card on every column and needs every column filled. A full run is taken off at once.
- **Pyramid:** a card is free once both cards on it are gone. The waste's top card plays too. Three passes.
- **TriPeaks:** the first card of the 24 left over starts the waste. Score: 10 per card plus 5 for each card before it in the chain; 150 for a peak top, 500 for the last.

## The solver

`src/solver.js` is one search for all five: depth first over the variant's own candidate moves (best first in order), with a set of positions seen and a budget of positions. A variant may give a score (`h`) of how far from won a position looks; then the search is best first over every open position (a heap). FreeCell and Spider use that.

What makes it fast enough:

- **Safe moves are played at once** (aces up, kings in Pyramid), so they don't branch.
- **Pointless moves are left out**: moving a run from one card to another of the same rank, a whole column into an empty one, a king from the bottom of a column.
- **Klondike's stock is a shortcut:** every card the stock can bring up without anything else changing is one move (with the number of draws it takes), so the solver never walks the stock card by card.
- **FreeCell moves whole runs** like a player, not card by card: that took it from 1 in 40 deals to all 40.
- **Positions that play the same are seen as one** (columns sorted, Spider's identical cards by suit and rank only).

The game uses the same solver for **hints**, with a small budget (6,000 positions, a few dozen milliseconds): if it finds a win from here, the hint is its first move; otherwise the best candidate move. Klondike's shortcut becomes "try the stock".

`npm run patience:deals` remakes the lists (`-- --jobs 4` uses four processes, each working on a chunk of 25 deals at a time; `-- spider-4` only one list). Spider with four suits takes the longest: only about one random deal in ten is won within its budget, at about 5 seconds a try, so its 100 deals take about 1½ hours on one process and 25 minutes with `--jobs 4`.

## Code

```
games/patience-parlour/
  index.html, style.css, strings.js   the page, its look, texts in English and Dutch
  game.js            the shell: taps and drags, the HUD, undo, hints, Finish, the stuck card, lobby, result, the clock, saving
  src/cards.js       cards as integers (copy × 52 + suit × 13 + rank − 1), decks, shuffling; FROZEN
  src/rng.js         seeded randomness (a copy of Block Party's); FROZEN
  src/variants/      one file per game: deal, legal, apply; grab, drop, tap (for fingers); next, safe, key, h (for the solver); view (piles for the screen)
  src/solver.js      the search; FROZEN for the lists
  src/deals.js       the deal lists (generated); FROZEN
  src/table.js       the variants, deal seeds, the daily, and Table: a game in progress with undo and saving
  src/render.js      felt, cards drawn in code (suits as paths), layout per game, animation by card, the win
  src/audio.js       WebAudio sounds, no files
  fonts/             Fraunces and Atkinson Hyperlegible (OFL), copies of Graphite's
scripts/patience-deals.mjs   npm run patience:deals
tests/patience-parlour/      rules.test.mjs (Node), e2e.mjs (phone browser)
```

**Screen:** each variant's `view()` lists its piles in card widths and heights (Pyramid and TriPeaks: one pile per card), and the renderer lays them out to fit the phone. Cards are animated by id: when a card's place changes it glides there, turning over if its face changed. Frames are drawn only while something moves.

**Saving** (`patience-parlour.v1`): the game and rules last chosen, the next deal number per game and rules, the deal in progress per game and rules (as its moves, replayed from the deal on load), wins, best time and fewest moves, today's dailies and the streak, sound, vibration, table colour and card backs. The clock runs from the first move while the page is in view.

**Frozen:** a deal number points at a seed through `rng.js`, `cards.js`, the variant's `deal()`, the solver and `deals.js`. Change any of them and saved games and dailies would point at other cards; `rules.test.mjs` fingerprints the first deal of every list and replays the solver's win for the first ones. Change them only on purpose, with a new save key.

## Tests

- `npm run test:patience-parlour`: the decks, every deal's layout, Klondike's columns, foundations, draw 1 and 3 and passes, tapping; FreeCell's run sizes and safe moves; Spider's runs, a full run leaving, no deal onto an empty column; Pyramid's pairs, kings, covering and passes; TriPeaks' wrap, turning up, chains and score; undo and saved games replaying exactly for every variant; every list as long as asked, its first deals won again by the solver and replayed as player moves; the daily; frozen fingerprints.
- `tests/patience-parlour/e2e.mjs`, through real taps and drags in a phone browser: the lobby, drawing, a drag that fits and one that doesn't, an ace tapped home and undone, a hint, leaving and resuming after a reload, the stuck card, Finish and a win with stats, a move in each other game, a Pyramid lost, the daily marked done, the table colour.

## Ideas for later

- More games: Golf, Yukon, Scorpion, Forty Thieves, Canfield (each a variant file plus solver hooks).
- Klondike scoring (Vegas style, with play money only) as a choice.
- A statistics page per game: wins in a row, a histogram of times.
- Left-handed layout (stock on the right).
- A hub card that is a still from the game.
