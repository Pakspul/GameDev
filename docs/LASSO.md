# Lasso

**Working title.** Join neighbouring dots of one colour with your finger; let go and they clear, and the dots above fall down. Close the line into a loop and it becomes a **lasso**: every dot of that colour clears, **and so does everything inside the loop**, whatever its colour. Fireflies sit in the gaps between the dots; the only way to catch one is to loop round it.

A level asks for dots of one to three colours and a number of fireflies, in a fixed number of moves. Plus a **daily**: a level made from the date, the same for everyone.

It started from a question about the genre of connect-the-dots games (Two Dots is the best-known one). The rules of the genre are free to use; the name, look, fireflies, levels and numbers here are our own. Two Dots is a reference only.

**Status: playable prototype, on the hub as Prototype** (since 15 December 2026). Not yet tested by a person on a real phone; every number comes from the autoplayer (below).

## The twist: what a loop does

| | Line | Loop |
|---|---|---|
| Clears | the dots on the line | every dot of the line's colour on the board, plus every dot **inside** the loop (any colour) |
| Fireflies | none | every firefly in a gap **inside** the loop |
| New dots | any colour | never the colour just looped (so loops don't chain on their own) |

The smallest loop is a 2×2 square: no dot is inside it, but one gap is, so it catches the firefly in its middle. A 3×3 ring (eight dots) lassoes the dot in its centre and the four gaps round it. A loop can have any shape, as long as it goes up, down and sideways (never diagonally) and comes back to a dot already on the line.

**Fireflies wander.** After every move:
- a firefly in a square of four dots of one colour stays put (it likes the light);
- a firefly within two gaps of such a square (counted along rows and columns) flies into the nearest one;
- from level 14 on, any other firefly may hop to a free gap next to it (the level's *drift*, 20% rising to 40%).

So catching one is a small plan: make a square of one colour near it, watch it fly in, loop the square. The pull towards squares came from tuning. With fireflies that only sat still, the autoplayer sometimes needed 200 moves to catch the last one in a corner, and a person would have felt stuck as well.

## Decisions (and why)

| Question | Decision |
|---|---|
| Board size? | **7×7 dots, 6×6 gaps.** Big enough for loops round things; dots stay a thumb wide on a phone. |
| Colours? | **4 up to level 8, then 5.** With 5 colours squares are rare, which makes fireflies hard early on. |
| Diagonals? | **No.** Up, down, left, right, as is usual in the genre. That also makes a loop a clean polygon on the grid. |
| A loop also clears every dot of its colour? | **Yes**, as in the genre, *and* everything inside. The first is what makes loops satisfying; the second is ours and what makes their shape matter. |
| Can a person get stuck with no move? | **No.** When no two neighbours share a colour, the dots are mixed up (free, with a short message). |
| Move limit and stars? | **From the autoplayer.** It plays each level five times, each time guessing differently at the dots to come; its second-best number of moves is the **par** (three stars), and its second-worst × 1.35 (falling to 1.15) + 3 is the **move limit**. Two stars up to halfway between par and limit. A seed whose runs differ too much (more luck than play) is skipped. |
| Does the autoplayer cheat? | **No.** It doesn't look at the real new dots: every move is tried with the same made-up refill, as a person doesn't know what will drop in either. |
| Help, coins? | **None yet.** It's a prototype; if levels prove too tight on a phone, a *shuffle* (peek-priced) or *extra moves* (boost) could follow under [ECONOMY.md](ECONOMY.md). |
| Lose screen? | "Out of moves", with what was still to collect, and Try again. No continue: nothing is for sale, and levels are short. |

## Levels

From `src/config.js` `levels`:

- **Colours asked for:** one colour (levels 1–3), two (4–15), three (16+). Dots per colour: 11 + 0.75 × level (capped at 40), a little less each when more colours are asked.
- **Fireflies:** none in level 1, one in level 2, then one more every three levels up to 9.
- **Tiers** (for the lobby): 1–10 Easy, 11–25 Medium, 26–50 Hard, then Expert.
- **Daily:** a level as hard as level 24, from the date.

`npm run lasso:sim [from] [to]` prints par, limit and goals per level. On 15 December 2026 levels 1–8 have par 3–8 and limits 8–19; from level 9 (five colours) par is mostly 10–20 and limits 15–45. Making a level takes the autoplayer about 20 ms, so levels are made when they're played, not stored.

Things to check in a playtest: is a 7×7 board comfortable to draw on with a thumb? Are fireflies fun to catch, or fiddly? Does the pull to squares read (is it clear *why* a firefly moved)? Are the limits from level 9 on too generous (the autoplayer plays worse than a person who plans)?

## Code

```
games/lasso/
  index.html, style.css, strings.js   the page, its look (a meadow at dusk), texts in English and Dutch
  game.js           the shell: drawing a line with the finger, the HUD (moves left, what's still to collect, on course for how many stars), lobby, result, saving
  src/config.js     every number
  src/rng.js        seeded randomness (a copy of Block Party's); FROZEN
  src/core.js       Game: lines and loops (extendPath, loopStart), what a loop encloses (enclosed), clearing, falling and refills, fireflies wandering, shuffling, winning and losing, stars, saving
  src/levels.js     levels and the daily from a seed, checked and timed by the autoplayer; FROZEN
  src/bot.js        the autoplayer (it sets each level's par and limit); FROZEN
  src/render.js     dots and fireflies drawn in code (cached as sprites), the line and the loop's inside lit up, effects
  src/audio.js      WebAudio sounds, no files
  fonts/            Sniglet (OFL)
scripts/lasso-sim.mjs   npm run lasso:sim
tests/lasso/            rules.test.mjs (Node), e2e.mjs (phone browser)
```

The game changes its state at once and lists what happened (`clear`, `fall`, `drift`, `shuffle`, `won`, `lost`); the renderer turns those into effects: dots popping along the line, the loop flashing, caught fireflies flying to their counter, dots falling with gravity, new ones dropping in from above, fireflies hopping. Frames run while something moves, and at about 24 a second while fireflies glow on a board in play.

**Drawing a line:** a dot joins when the finger comes within 0.42 of a cell's width of its centre, so cutting a corner doesn't pick up the wrong dot. A fast swipe is filled in between pointer events, so no dot is skipped. While the line is a closed loop, its inside is tinted in its colour, and everything it would take (dots of its colour, dots inside, fireflies inside) pulses.

**Saving** (`lasso.v1`): each level's stars and the highest open, the level in progress, the daily (with today's game), the tips already shown, sound and vibration. A game in progress is stored whole (dots, fireflies, counts, the random state), so it carries on exactly.

**Frozen:** levels are made from their number, so `src/rng.js`, `src/levels.js`, `src/bot.js` and the board rules in `src/core.js` (refills, shuffles, drift) must not change once people play, or saved stars would point at different boards and the daily would differ between versions. `rules.test.mjs` fingerprints the first levels and a daily. While Lasso is a prototype these may still change: re-pin the fingerprints and say so in [HISTORY.md](../HISTORY.md).

## Tests

- `npm run test:lasso`: joining, taking back and closing a loop; a line clearing and dots falling; a loop clearing its colour, the dot inside and the fireflies inside (not the one outside); a square catching its firefly and refills never of the looped colour; fireflies flying into squares and staying; shuffling; winning, losing and stars; a saved game carrying on exactly; levels 1–40 won by the autoplayer within their limit; the daily; frozen fingerprints.
- `tests/lasso/e2e.mjs`, through real drags in a phone browser: the lobby, a pair cleared, a line through two colours doing nothing, a loop round a firefly catching it and lassoing the dot inside, leaving and resuming (also after a reload), a level won with three stars and the next one opened, running out of moves, the daily.

## Ideas for later

- **Stones:** dots that can't be joined and don't fall, cleared only by lassoing them. A reason to make big loops.
- **Jars:** a firefly that needs two loops (the jar opens, then it can be caught).
- **Bonus for big loops:** a loop that lassoes more than N dots leaves a *lantern* dot that joins any colour.
- An endless mode for a high score, and help (shuffle, extra moves) for coins.
- A hub card that is a still from the game, like Block Party's.
- A real name (see [NAMING.md](NAMING.md) for how we check one).
