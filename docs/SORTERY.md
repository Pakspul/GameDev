# Sortery

One game, several variants of the same puzzle: containers hold stacks of colours, you move the top colour, and you win when every colour has a container of its own. Today there are two variants:

| Variant | Folder | Look | Currency | Saves under |
|---|---|---|---|---|
| **Nuts & Bolts** | `games/sortery/nuts-and-bolts/` | three.js: hex nuts screwed onto bolts | washers | `nutsbolts:*` (unchanged) |
| **Water** | `games/sortery/water/` | 2D canvas: coloured water poured between glass bottles | drops | `sortery.water:*` |

Nuts & Bolts was a game of its own until 1 December 2026. It moved into Sortery without changing how it plays: same levels, same saves, same look. Its board was compared before and after the move and is pixel-identical.

## The rules (the same in every variant)

- Only the top group of one colour moves: nuts that travel together, or a layer of water.
- It goes onto the same colour or into an empty container, and only as much as fits. The rest stays behind.
- A container that is full of one colour is finished: Water puts a cork on it, Nuts & Bolts an acorn nut. Nothing moves in or out of it after that.
- Labelled bottles (Water) and keyed bolts (Nuts & Bolts) take only their own colour.
- Murky layers (Water) and mystery nuts (Nuts & Bolts) stay hidden until they reach the top.

Stars: within par 3, help (a hint or a spare) −1, more than 1.5× par another −1. Rewards and prices follow [ECONOMY.md](ECONOMY.md).

## How the code is split

```
games/sortery/
├── index.html        the hub card's way in: opens the variant played last (Nuts & Bolts for a new player)
├── core.js           SortCore(): rules, level generator and solver. Pure logic, shared by every variant
├── variants.js       the variant switch in each lobby (GameLobby.choice), and remembering the last variant
├── nuts-and-bolts/   index.html, game.js (shell + three.js scene), strings.js, economy.js, style.css, fonts/
└── water/            index.html, game.js (shell), render.js (2D canvas), strings.js, economy.js, style.css, fonts/
```

**The variants share only `core.js` and `variants.js`.** Each variant has its own page, its own shell (moves, undo, hints, stars, lobby, shop, saving) and its own renderer. Water never loads three.js or any Nuts & Bolts file, and Nuts & Bolts never loads Water's. A change to one variant's look or feel cannot break the other.

What Nuts & Bolts' own code got when it moved: its generator was cut out of `game.js` into `core.js` (function renamed from `NBCore` to `SortCore`, body unchanged), its page loads shared files from one folder deeper, and its workshop shows the variant switch (one line in `game.js`, one script tag in `index.html`).

### core.js

`SortCore()` returns `generate(diff, level, type, seed)`, `solve(...)`, `canMove(...)`, `isComplete(...)` and `topGroup(...)`. Each page also turns `SortCore.toString()` into a Web Worker, so the function must stay self-contained.

Level shapes are data in `SHAPES`: how many colours per difficulty, the sizes of the containers, how many start empty. Nuts & Bolts uses `mixed`, `tall`, `short`, `keyed` and `mystery`. Water uses `classic`, `deep`, `flasks`, `labels` and `murky`.

**Every level is computed from its seed, so seeds and the code that uses them are frozen:**

- Nuts & Bolts: `nuts-bolts:<diff>:<level>` (the default), dailies `daily:<day>`.
- Water: `water:<diff>:<level>`, dailies `water-daily:<day>`, and the type order in `water/game.js` (`typeFor`).

`tests/sortery/rules.test.mjs` holds fingerprints of both variants' levels. The Nuts & Bolts fingerprints were taken from the old `games/nuts-and-bolts/game.js` before the move. If one changes, every level of that difficulty changed under players who are halfway through. Only accept that on purpose, with a new save key.

### Water's renderer (render.js)

The shell owns the level and changes it at once when a move is made, then tells the renderer what happened (`pour`, `select`, `hint`, `shake`). While a pour runs, the renderer draws the poured layers back on top of the source and leaves them off the target, so the game never waits for an animation. Tapping a bottle that is still pouring finishes that pour first.

Liquid sits level, as it really does. The inside of each bottle is a polygon. Upright, one unit of liquid is a band of one unit's height. When a bottle tilts, the renderer finds by bisection where the same amount (the area of that band) comes up to, so the layers stay horizontal and run towards the mouth. A pour:

1. moves the bottle until its lip is above the target, tilting until the liquid reaches the lip;
2. turns further while the top layer runs out in a stream;
3. returns home.

The bottle comes from the side with more room, so it stays on screen. Undo pours back the same way.

Drawing only happens while something moves: a pour, a lift, a cork dropping in, bubbles or sparkles. Glass styles (`tube`, `vial`, `bottle`, `flask`) are just other polygons. A new style needs a shape in `shape()` and an entry in `GLASS` in `game.js`.

Every colour has the same symbol as in Nuts & Bolts (`ICONS`, copied, not shared), so colour is never the only clue.

## Adding a variant

1. A folder `games/sortery/<variant>/` with its own `index.html`, shell, renderer, `strings.js` and, if it has a currency, `economy.js` registering `"<variant>"`.
2. Its page loads `../core.js` and `<script src="../variants.js" data-variant="<variant>">`, and its lobby shows `Sortery.choice()` after the daily.
3. Add it to `VARIANTS` and `ICON` in `variants.js`, with a name and note in both languages, and to the allowed list in `games/sortery/index.html`.
4. Level shapes go in `SHAPES` in `core.js`, under new names. Never change an existing shape.
5. Add its fingerprints to `tests/sortery/rules.test.mjs`. `tests/smoke.mjs` and `tests/economy.mjs` find variant folders by themselves.

Ideas: Ball Sort (one ball moves at a time, a small change to `solve`), and Honeycomb from [BACKLOG.md](BACKLOG.md) if its rules fit.

## The hub's card

*Built 2026-12-05.* Sortery's card in the hub is a still from Nuts & Bolts: `games/sortery/cover.webp` (1080 × 540, 33 KB), under two dark gradients so the card's text stays readable (`.g-nuts` in the hub's `index.html`). The board sits in the right 60% of the picture, so the title starts on plain pegboard; the blurb runs over the bottom row on a phone, darkened.

`npm run sortery:cover` (`scripts/sortery-cover.mjs`) loads the real game in a headless browser with a staged board in its save: ten bolts in two rows of five (the last one the bought spare, so no empty pad shows), red and cyan already capped. It then taps through a move that finishes pink, and picks up the next orange nut while the sparks are still in the air. The stage is the right 60% of a 540 × 270 page at 2×, about 1.2 : 1, which keeps two rows (narrower and the game makes three) and lets the board fill the height. The page's clock is Playwright's and Math.random is seeded for the sparks, so a run gives the same 40 candidates, 20 ms apart, into `test-results/sortery-cover/` with a `sheet.html`; `--pick <n>` makes candidate n the cover (now 10: pink just capped with sparks round it, an orange nut picked up, two more acorns).

The taps go where the script works out the bolts are, with a copy of the game's `layout()` and camera. If that changes and a tap misses, the run stops and says so. **Rerun it** when the art changes (nuts, bolts, the board), and look whether 10 is still the best.

## Tests

- `npm run test:sortery` (`tests/sortery/rules.test.mjs`): the fingerprints above; every Water type and difficulty generates levels whose counts add up and whose solution replays legally under `canMove`.
- `tests/sortery/e2e.mjs`, in a phone browser through real taps:
  - the hub card opens the last variant;
  - the switch works both ways;
  - a Water level is won and pays 24 drops;
  - undo pours back;
  - a hint costs drops and picks a bottle up;
  - a vial is added once;
  - murky layers clear at the top;
  - back from the lab goes to the hub.
- `tests/smoke.mjs` opens `games/sortery/index.html` and each variant page in both languages.
