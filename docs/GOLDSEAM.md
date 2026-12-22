# Goldseam

A 3D puzzle about mending. A pot fell and broke. Its foot still stands on the wheel; the rest lies in shards on a cloth. Turn the pot, look at the painting and at the shape of the edges, and drag every shard back to its place. Each crack that closes fills with flowing gold, so the mended pot is prettier than it was before it fell: *kintsugi*, the Japanese way of repairing pottery.

36 pots with a name and a story each (six parcels of six: Kyoto, Delft, the Aegean, Jingdezhen, Fez, your own kitchen), then parcels that keep coming, and a **daily pot** that is the same for everyone. Every mended pot goes on **the shelf**, where you can take it off and turn it round.

It was asked for as a surprise ("a game that I would never expect"), on 21 December 2026. Why this one: the collection sorts, slides, clears and solves, but nothing in it gets *made*; there was no jigsaw of any kind; and a jigsaw in the round, where a finished piece is an object to keep, is rare anywhere.

**Status: complete and playable, on the hub as New** (since 21 December 2026). Tested in a browser on a computer only: not yet played by a person on a real phone. The name is a working title like the others.

## Rules

1. The **foot** of the pot stands on the wheel. Every shard lies on the cloth, face up.
2. **Drag** a shard to the pot. Over the pot it lies against the wall where you point, turned the way it would sit there. (On a touch screen it floats above the finger, so you can see it.) Held near the side of the screen, it makes the pot turn.
3. A shard goes in when its middle is over its own place (or within 0.55 of its radius) **and it touches something that already stands**: the foot or another shard. Where it belongs but nothing holds it yet, the game says so; that costs nothing.
4. On another shard's place it doesn't fit: a **slip**. It goes back to the cloth.
5. **Turned** shards (from pot 13): tap one on the cloth for a quarter turn, or tap with a second finger while you hold it (mouse: the wheel, or R).
6. **Lost** shards (from pot 7): one is gone for good. A lump of **gold** on the cloth fills its gap once all the shards round it stand.
7. **Borrowed** shards (from pot 11): cut from another pot. They fit, but their painting is a different one. (A real technique: *yobitsugi*.)
8. **Stars**: three for hardly any slips (at most a tenth of the shards) and no hints; two for up to a third and two hints; one otherwise. No clock, no lives, no coins. A pot is always finished in the end.
9. **Hint**: turns the pot to the gap, lights up the shard and its place, and puts the shard the right way round.

A pot in progress is kept when you leave, also after a reload.

| From pot | Shards | New |
|---|---|---|
| 1 | 4 | The cracks are drawn on the ghost of the pot |
| 2 | 5–6 | |
| 4 | 6–7 | No more drawn cracks |
| 7 | 7–9 | 1 lost |
| 11 | 8–10 | 1 borrowed |
| 13 | 8–9 | Turned shards |
| 16, 20, 25, 31 | 10–17 | Turned, up to 2 lost and 3 borrowed |
| 37 on | 13–20 | Any painting on any shape it suits, in other colours |

The numbers are in `CONFIG.bands` (`src/config.js`).

## Decisions (and why)

| Question | Decision |
|---|---|
| Does a shard have to be put in exactly? | **No.** It snaps when it's about right. The puzzle is *where*, not steady hands. |
| Why does it need something to hold on to? | It gives an order (from the foot up), so you compare edges with edges instead of guessing in the air, and every shard you set closes a crack, so gold flows every time. |
| Free rotation? | **Quarter turns.** Free rotation in 3D on a phone is fiddly. |
| What does the ghost of the pot show? | Its shape, never the cracks (after pot 3). |
| Can a pot be impossible? | **No.** Every shard can be reached from the foot without the gold; the tests mend 150 pots and 120 dailies. |
| Coins? | None. It doesn't touch the collection's economy ([ECONOMY.md](ECONOMY.md)). |

## How it works

`games/goldseam/`, ES modules, three.js r186 from `shared/vendor/three-r186`. Everything about a pot follows from its number (or the date), so a save holds only which shards are in.

- **`src/vessel.js`**: 23 shapes as profiles, and a map from flat coordinates to the wall. `u` is the angle, `q` the height measured so that the map is *conformal*: a circle in (u, q) is a circle on the pot. Everything else (cracks, paintings, a finger's position) is worked out flat.
- **`src/fracture.js`**: breaks a pot. Seeds are spread evenly, their Voronoi cells become the shards, and a warp bends the straight edges into the way clay breaks. Shards know their neighbours and how long each shared edge is.
- **`src/paint.js`**: 36 paintings in 2D canvas, drawn in the same flat coordinates, each in three palettes. No image files: a painting is a page of code.
- **`src/pots.js`**: which pot is which level, the difficulty, the daily, what comes after 36. **`src/core.js`**: the rules above, no drawing; a hint is `next()`.
- **`src/mesh.js`**: the shard (painted side, inside, broken edges in bare clay), the foot, the ghost, and the gold: a slightly irregular bead along each crack whose triangles are in order, so the gold *flows* by drawing more of them each frame.
- **`src/scene.js`**: the bench. The canvas is see-through and lies over two pictures (room and cloth). Draws only while something moves, and draws fewer pixels when a phone can't keep up. `src/audio.js`: clinks, and one plucked note per shard in a scale per parcel; a finished pot plays its own tune back.
- **`game.js`**: fingers, lobby, shelf, saving (`goldseam.v1`). `window.Goldseam` is there for the tests.

**Changing the shapes, the fracture, `pots.js` or the bands changes everybody's pots**: the last rules test has fingerprints that fail when that happens. After release: only add.

### Art from Blender

| Command | Makes |
|---|---|
| `npm run goldseam:art` | `art/room.webp` (the workshop at dusk; the pots on its shelves are the game's own shapes), `art/light.webp` (the same room as a panorama: what the glaze and the gold reflect), `art/wheel.webp`, `art/cloth.webp`. About ten minutes; `room`, `light`, `wheel` or `cloth` as an argument for one, `--preview` for a quick look in `test-results/` |
| `npm run goldseam:cover` | `cover.webp`: the game builds three pots in a headless browser, Blender puts them on the bench of the same workshop. The hub card and the top of the menu |

Both need `.blender-venv` (Python 3.13 with `bpy`, `pillow` and `numpy`): the same as for Gates, see [GATES.md](GATES.md).

### Tests

- `npm run test:goldseam`: the rules, every shape broken, 270 pots mended, the geometry, texts in both languages, fingerprints.
- `node tests/goldseam/e2e.mjs [--src]`: a phone browser with real drags: mending, slips, turning, hint, gold, resume, daily, shelf, landscape.

## To playtest

- On a phone: is the shard high enough above the finger, and does it stay smooth with 17 shards?
- Is 0.55 of a radius forgiving enough, or too forgiving with small shards?
- Are quarter turns from pot 13 a welcome twist or a chore?
- Do people find the inside and the far side of a pot (dragging beside it)?

## Ideas

- Two pots in one parcel, their shards mixed.
- Handles, spouts and lids as shards of their own.
- Share a picture of a mended pot.
- Minify three.js r186 (2.1 MB, 0.4 MB compressed; shared with Scrap Circuit).
