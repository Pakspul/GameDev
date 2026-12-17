# Gates

**Working title.** A wooden toy tray full of plastic blocks. Drag a block and it slides up, down and sideways, as far as the cells around it are free. Parts of the tray's frame are **gates**, each in a colour: a block that reaches a gate of its own colour, fits inside it and has nothing between it and the gate slides out. Clear the tray. Some blocks are in the way of others, so the puzzle is the order, and sometimes moving a block aside first.

Levels, plus a **daily**: a board picked by the date, the same for everyone.

It started from a screenshot of a game in this genre (sliding blocks out through coloured gates; "Color Block Jam" in the stores) on 17 December 2026. The genre's rules are free to use; the name, the wooden tray, the art, the twists and the levels are our own. It sits close to #5 on [BACKLOG.md](BACKLOG.md) (*Double Parked*, Rush Hour style): both are sliding-block puzzles, and Double Parked could become a second mode of this game later, the way Sortery has two variants.

**Status: playable prototype, on the hub as Prototype** (since 17 December 2026). Not yet tested by a person on a real phone; every par comes from the solver (below).

## Rules

1. A level is a board of 4×5 up to 7×9 cells in a wooden frame. **Gates** are coloured inserts in the frame, 2 to 4 cells long, with an arrow pointing out.
2. **Drag** a block: it follows the finger a cell at a time, the longer way first, and slides along a wall when one way is blocked. It stops where it can't go on.
3. A block **leaves** the moment it stands against a gate of its colour, its width (or height, on the sides) fits inside the gate, and no other block or stone stands between it and the gate in any of its columns (an L can't leave with a block tucked under its arm).
4. **One-way blocks** (a double arrow on every button) only slide along their arrows, so they can only leave through a gate in that direction.
5. **Iced blocks** carry a number: they can't move until that many other blocks have left. Touching one before that shakes it and says how many are still to go.
6. **Stones** never move.
7. Every drag that moves a block is a **move** (one that ends in a gate too). **Par** is the fewest moves the level can be cleared in: three stars at par, two for a few more (`CONFIG.stars.two`: a third of par, at least 2), one otherwise.
8. **Undo** (free, unlimited) puts the board back one move but keeps counting the move. **Hint** (free) lights the block to move next and shows a ghost where it should go, from the solver. **Restart** starts over.

A level in progress is kept when you leave, also after a reload.

## Decisions (and why)

| Question | Decision |
|---|---|
| Timer, as in the genre? | **No.** A calm puzzle with par and stars, like Lasso and Loopline. A time mode could follow. |
| Does a block leave by itself? | **Yes, on arrival**, mid-drag. Taking a block out as soon as it can go is never a mistake (it only frees cells), so asking for a confirmation would only slow you down. |
| Free drag or step by step? | **Cell by cell, following the finger.** The piece's cell is the finger's cell (minus where you took it); the drawing glides after it. Simple to predict on a small screen. |
| Undo and hints? | **Free.** Undo keeps the move on the count, so stars still mean something; there are no coins in Gates (yet). |
| Can a level start unsolvable? | **No.** Every level is built backwards from an empty board (below), and solved again in the tests. |
| Can a block start at its gate? | **No.** The generator skips such boards (touching it would take it out, which is no puzzle). |
| Colours? | **Eight**, a different set per level (two to six on a board). Gates also have an arrow; a colour-blind-friendly mark per colour could follow. |

## How the levels are made

Rules in `src/core.js`; the generator in `src/levels.js`, the solver in `src/solver.js`.

**The solver.** Taking a block out as soon as it can reach its gate is never wrong: it only frees cells, and every block costs one move to take out anyway. So the solver takes out whatever can leave, counts those as one move each, and searches breadth first over the other moves only: a block slid somewhere else to make room (a *relocation*). Fewest moves = blocks + fewest relocations. It stops at a cap of states (40,000 for a hint, 200,000 in the tests).

**Built backwards.** For each seed (`hash32("gates", n, attempt)`):
1. Gates in the frame: one per colour, a cell of wall between two gates on one side.
2. Stones inside the frame, and the blocks: shapes from one to six cells (`src/shapes.js`), each in an orientation that fits a gate of its colour, filling about half the board.
3. The blocks come in **through their gates**, biggest first: each picks a door (a place at its gate where it would leave), then slides to a reachable spot where the most blocks can't reach their gates, without shutting the door on a block still to come. Now and then a block already in slides over to block the newcomer. Played forwards, that sequence clears the board.
4. **Harder**: a block slides somewhere else it can reach, where the solver says more relocations are needed. A slide can always be slid back, so the board stays solvable whatever is moved where. Rounds go on until the board needs a random target within its band.
5. **Ice** on a few blocks, each kept only if the board can still be cleared.
6. The solver counts the par. A seed whose board needs more or fewer relocations than its band asks for is skipped.

**Bands** (`CONFIG.levels.bands`, from the level on):

| From | Board | Blocks (made) | Relocations | Stones | One-way | Ice |
|---|---|---|---|---|---|---|
| 1 | 4×5 | 2 | 0 | | | |
| 3 | 5×5 | 3 | 0–1 | | | |
| 6 | 5×6 | 4–6 | 1 | | | |
| 11 | 6×7 | 5–7 | 1–2 | 1 | 1 | |
| 18 | 6×7 | 6–8 | 1–2 | 2 | 1–2 | |
| 26 | 6×8 | 6–9 | 2–3 | 2 | 1–2 | 1 |
| 40 | 7×8 | 7–10 | 2–3 | 2 | 1–3 | 2 |
| 51 | 7×9 | 8–11 | 2–4 | 3 | 1–3 | 2 |

**Made offline.** Hard boards take up to seconds to make (the hardening calls the solver hundreds of times), too slow for a phone. `npm run gates:levels` (`scripts/gates-levels.mjs`, in parallel processes, about a minute) makes **200 levels** and a pool of **60 daily boards** into `src/data.js` (62 KB), and solves every one again. The game reads them through `src/boards.js`:
- **Past level 200**, levels come round again from level 101 on, **mirrored and in other colours** (from a hash of the level number): a mirror image of a board is the same puzzle with the same par, but doesn't look it.
- **The daily** is one of the 60 boards, picked, mirrored and recoloured by a hash of the date.

`data.js` is **frozen** once players have it (saved stars point at level numbers); `tests/gates/rules.test.mjs` fingerprints it. `levels.js` can change freely until the list is made again; then raise the save key.

## The art, from Blender

Everything on the board comes from Blender, rendered from straight above with the light from the top left (as Ironwing's style sheet). `blender/gates/art.py` (`npm run gates:art`, about 40 s) renders the sprites and packs them into one picture, `games/gates/art/atlas.webp` (38 KB), with a map of where each is (`art/atlas.js`):

| Sprite | What |
|---|---|
| `block`, `ring` | a 3×3 block and a 3×3 ring of glossy grey plastic with a raised square button on every cell |
| `gateT`, `gateB`, `gateL`, `gateR` | a gate insert three cells long, grey, one per side (so the light stays right) |
| `frameT/B/L/R`, `cornerTL/TR/BL/BR` | the honey-wood rails, a cell long, and the darker corner posts |
| `felt` | one cell of dark green felt with a stitched seam |
| `stone` | a granite block |

**Any block shape from two pictures.** The game puts each block together from **quarter cells** (`pieceSprite()` in `src/render.js`): each quarter is an outer corner, a top or bottom edge, a side edge, the full middle or an inner corner, depending on the cell's two neighbours on that side and the one diagonally between them. The 3×3 block has the first four; the ring's middle hole gives the inner corners. Each block is drawn once into its own sprite per board and size.

**Colouring.** Blocks and gates are rendered grey and coloured in the game with the canvas's `hard-light` blend: mid-grey (128) becomes the colour itself, lighter greys highlights, darker greys shade. `art.py` brightens or darkens each grey sprite until its flat top is 128. So eight colours (or any number) cost nothing extra.

**Layers**: the felt and stones (painted once), the blocks, then the frame and gates (painted once) on top, so a leaving block slides *under* its gate and out of sight.

**The cover.** `blender/gates/cover.py` (`npm run gates:cover`, about 30 s; `--preview` for a quick look) builds the tray in 3D with the same shapes, wood and felt (a 6×5 board, a blue block halfway out of its gate) and renders `games/gates/cover.webp` (1080×540, 33 KB). It is the hub's card (text over the left, the tray on the right) and the picture at the top of the game's menu (`.hero` in `style.css`).

**Rerun** `gates:art` when the look of blocks, gates or frame changes, `gates:cover` when the look changes or a better shot is wanted. Blender runs without a screen, also in a cloud session:

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow   # once, about 400 MB
npm run gates:art
npm run gates:cover
```

If the atlas can't load, the game draws plain grey cells (coloured), so it still plays.

## Files

| File | What |
|---|---|
| `games/gates/game.js` | The shell: dragging, the HUD, undo, hint, restart, lobby, result, saving (`gates.v1`), `window.Gates` for the tests |
| `src/core.js` | The rules: `Game`, `reach()` (where a block can slide in one go), `exitAt()`, `pathTo()` |
| `src/solver.js` | Fewest moves and the next move (the hint) |
| `src/levels.js` | The generator (offline only) |
| `src/boards.js` | Levels and dailies as the game gets them: unpack, mirror, recolour |
| `src/data.js` | The boards, made by `npm run gates:levels` (frozen) |
| `src/shapes.js` | The block shapes and their orientations (frozen with the generator) |
| `src/render.js` | Drawing with the Blender atlas |
| `src/config.js` | Every number |
| `src/audio.js` | Synthesised sounds: a wooden tick per cell, a whoosh and a chime per block out |
| `art/atlas.webp`, `art/atlas.js` | The Blender sprites (`blender/gates/art.py`) |
| `cover.webp` | The hub card and menu picture (`blender/gates/cover.py`) |
| `tests/gates/rules.test.mjs` | Rules, solver, every level and daily solvable in par, mirrored levels, fingerprints |
| `tests/gates/e2e.mjs` | A phone browser, real drags: level 1 cleared in par, undo, hint, ice, resume after a reload, the daily |

## Next

- **Playtest on a phone**: does the drag feel right (cell by cell), are 7×9 boards big enough to hit, are the one-way arrows and ice clear?
- A mark per colour on gates and blocks, for colour-blind players.
- More twists, one at a time: blocks in two layers (the outer colour leaves first, then the inner), a gate that switches colour after each block, keys and locks.
- A time mode for those who want the genre's rush.
- Double Parked (BACKLOG #5) as a second mode on the same rules and solver.
