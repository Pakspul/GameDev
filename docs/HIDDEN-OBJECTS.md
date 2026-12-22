# Hidden Objects

*Working title: Nook & Cranny.* A calm hidden-object game for phones, played in portrait. Each level is one big, richly painted scene: a harbour market, a fairy forest, a reading corner, a night bridge. A tray at the bottom shows what to find ("8 masks, 4 bowls of oranges, 2 strings of beads"). Pan and pinch around the scene, tap an item when you spot it, and it flies into the tray. No timer, no rush.

**Status: first test playable (2026-12-22).** One scene, *Canal corner*, in `games/nook/`: a street corner by a Dutch canal, made of 65 objects rendered in Blender and placed about 240 times, with 23 things to find. It answers the question that held this idea up, "how do we ever make such pictures?": **not as one painting, but as a kit of separate objects** (see [The art](#the-art-a-kit-not-a-painting)). On the hub as New and Prototype. The next step is a playtest on a real phone: is it good enough to look at, and is finding things fun?

The genre is hidden-object games, like the store screenshots this idea came from (seen 2026-11-28), and a second one, a film studio seen from above (2026-12-22). They are a reference for the genre only. The name, scenes, items and look are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

You open a scene that is bigger than your screen: a crowded market square on a canal, every crate and shelf full of things. The tray says: find 8 jester masks, 10 blue jugs, 4 bowls of oranges. You drag around, zoom in on a stall, and there, behind the rope, half under a rug: a mask. Tap it and it lifts out of the picture with a little sparkle and flies to the tray, and the counter drops to 7. When a kind is done its slot clears and the next kind slides in. 30 items later the scene is done, and the next one unlocks. It is a relaxing "look closer" game, the kind you play on the sofa for ten minutes.

## Pillars

1. **The pictures are the game.** Every scene must be a pleasure to look at, full of detail, all in one consistent style. A bland scene can't be saved by code.
2. **Fair, not frustrating.** Every item can be found by looking: not hidden behind pixels you can't see on a phone, not the same colour as its background on purpose. Items can be tucked away, but never cheated away.
3. **No time, no rush.** No timer, no penalty for tapping wrong (at most a small shake). Play in short bursts; a scene remembers what you already found.
4. **Made for a phone.** Smooth pan and pinch zoom, items big enough to tap at a sensible zoom, one hand.
5. **Honest.** No ads, no purchases, no energy (see [MISSION.md](../MISSION.md)).

## How a scene plays

| Part | What happens |
|---|---|
| **Scene** | One picture, bigger than the screen, put together from the kit. Drag to pan, pinch or double-tap to zoom. Opens zoomed out, so you see it all once. |
| **Tray** | Bottom of the screen: the kinds of items still to find, each with a picture and a count (for example 8, 10, 4, 2, 3). It scrolls when there are more kinds than fit. Tapping a tray slot selects that kind (it's highlighted), but you may tap any listed item in the scene, selected or not. |
| **Progress** | "12/30" above the tray: items found out of the total. About 30 items per scene, in 5–8 kinds. |
| **Finding** | Tap an item: it glows, lifts out of the scene and flies to its tray slot; the count drops. A wrong tap does nothing (a soft shake of the spot, no penalty). |
| **Hint** | The magnifier: circles one item of the selected kind, with a brief zoom towards it. In the test it costs a star and nothing else (never the last star). With coins later, it follows the help rules in [ECONOMY.md](ECONOMY.md): a *peek*, at that level's price. |
| **Done** | When all items are found: a short celebration, the scene shown clean with every item ticked off, stars, and the next scene. |
| **Collection** | A gallery of finished scenes ("Tons of pictures"), grouped into chapters or places on a map. A finished scene can be replayed. |

### Details that make it feel good

- **Tap target bigger than the item.** The hit test uses the item's real shape (its alpha mask) plus a few pixels of slack, scaled for the zoom. Phones are imprecise.
- **Overlapping items:** the topmost item under the finger wins; if two kinds overlap, prefer the selected kind.
- **Item sizes are checked against the screen:** at the closest zoom, every item is at least 34 CSS pixels across, or a test rejects the scene (see "How it is built").
- **Only what you can see counts.** A tap on an item that is hidden behind a crate does nothing, and a test rejects a scene where less than 42% of an item shows.
- **A gentle "warmer" reveal** might be nicer than a flat hint at the easy tier: the magnifier first shows the area, then the item. To be tried.
- **Sound:** a soft pop per find, a chord when a kind is done. Made in WebAudio like the other games.

## The art: a kit, not a painting

### What a scene is made of

Look closely at the film studio screenshot and the trick shows: the same red pickup stands there three times, the same camper twice, the same parasol table four times (with a coffee cup added), and the lamps, crates, cables and plants come back everywhere. It isn't one picture. It is **a kit of objects, placed by hand, many times over**. (The first plan here assumed one big AI painting per scene with items pasted on top. This replaces it.)

| | One big painting (the old plan) | A kit of objects (now) |
|---|---|---|
| **Sharpness** | 1–2 megapixels, upscaled, mushy up close | Every object has its own pixels: sharp at 3× zoom |
| **A mistake** | One wrong hand or sign can sink the whole scene | Redo that one object |
| **Hiding things** | Pasted on top; a separate foreground layer to go behind | Everything has a depth: a cat simply stands behind the crate |
| **The next scene** | Start over | Rearrange the kit, add 20–30 new objects |
| **Download** | 1.5–3 MB per scene | One atlas for many scenes |
| **Style** | Drifts from picture to picture | One camera, one light, one set of rules |

A scene is then:

| Layer | What | Where |
|---|---|---|
| **Ground** | Streets, paving, grass, water, quay walls, the bridge: everything flat, one picture per scene | `art/ground.webp` |
| **Shadows** | Every object's shadow on the ground, painted first, so a shadow never falls *over* the thing behind it | `art/shadows.webp` |
| **Objects** | Houses, trees, stalls, people, clutter, and the things to find | `art/atlas.webp`, with anchors and shapes in `art/atlas.js` |
| **Placements** | Which object stands where; what is lower in the picture is drawn later, so in front | `src/scenes/canal.js` |

### The kit in Blender

All in [blender/nook/](../blender/nook/), made without a screen, in a cloud session, with no image generator and no licence questions.

- **[kit.py](../blender/nook/kit.py)** is the style sheet. One orthographic camera from the front, 42° down, so any two objects fit together. Light from the upper left, violet-blue shade.
- **The ink lines are what makes it look drawn.** After the render, two more pictures are made of the same view: which part is where, and which way each surface faces. A line goes round the shape (thicker), where two parts meet, and where a surface bends sharply (thinner). The ink is a dark version of the colour next to it, not black.
- **[objects.py](../blender/nook/objects.py)** has one function per object, built from simple parts (`box`, `cyl`, `ball`, `lump` for leaves, `tube`, `prism`). Most are 5–20 lines. With other colours one function gives several objects: four houses, seven people.
- **[art.py](../blender/nook/art.py)** renders them next to each other, one per core, only what changed, and packs them.

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow numpy   # once, about 400 MB
npm run nook:art -- --draft     # half size: under a minute, to judge shapes and the scene
npm run nook:art                # for real: about 5 minutes on 4 cores; later only what changed
npm run nook:cover              # the hub card and the menu's picture, a still from the scene
```

A draft must not be committed: the tests check that the art is the full render.

**A new object:** write a function in `objects.py`, add a line to `KIT` in `art.py`, run a draft, place it in the scene. If it is deep (a house, a stall), give it a number in [depth.js](../games/nook/src/depth.js): how far its front stands before its middle.

### What we learned about the look

- **Easy, and it looks right at once:** buildings, stalls, crates, furniture, boats, vehicles, flowers in pots. Straight parts and clear seams give good lines.
- **Fine with a trick:** trees and bushes (balls of puffs with creases between them); people, as long as they stay toys: big head, dots for eyes, no hands.
- **Hard:** thin things. Grass turns into black scratches with normal lines, so it gets thinner ones (`fine`).
- **The ground must be calm.** A brick red street fought with everything on it; a pale one lets the objects stand out.
- **Clutter makes it.** The same scene with 145 placements looked like a toy town; with 230 it looked like the genre.

### An image generator, later?

Still possible for objects that Blender does badly (animals, faces, food up close), one object at a time on a plain background, with our own renders as the style reference. It has to match the camera (42° down), the light (upper left) and the ink, and it needs a paid tool or an API key. Nothing in the test needed it.

If we do: check the tool's terms for commercial use, keep prompts and sources in the repository, and check Google Play's rules on AI content at release time.

### Quality checklist (per scene)

- Nothing floats: what stands on something has the right `lift`, and what stands on the ground has its shadow.
- No object is cut in two by one that should be behind it (its `key` or its number in `depth.js` is off).
- The same object isn't twice in one screenful, unless it's meant as a pair or a row.
- Items are findable but not obvious: not all in the centre, not all on the edges, some partly covered.
- No item is a near-twin of something in the background that can't be tapped (frustrating "that's not it?" moments). Or, if one is on purpose, it's very clearly different up close.
- Nothing that looks like another game's characters, logos or scenes.

### Size

- All the art of Canal corner is **about 720 KB**: the atlas 590 KB (3072 × 3226, every object at 160 pixels per unit), the ground 100 KB, the shadows 30 KB. A painting of the same sharpness would be 1.5–3 MB, for one scene only.
- The next scene from the same kit costs its ground and its new objects: 100–400 KB. Twenty scenes would stay under 10 MB.
- In memory the atlas is about 40 MB, plus two smaller copies. Keep both sides of an atlas under 4096 pixels (some phones can't go bigger): a second theme gets an atlas of its own.

## How it is built

Plain 2D canvas, ES modules, no three.js. Draws only when something changes.

| File | What |
|---|---|
| `games/nook/game.js` | The shell: drag, pinch, double tap, flick, picking up, the tray, the hint, the menu, saving (`nook.v1`), `window.Nook` for the tests |
| `src/scenes/canal.js` | The scene: `put()` for what stands there, `hide()` for what to find, `scatter()` for grass and flowers |
| `src/scene.js` | Drawing order, and **the map of what is visible where**: every object is stamped with its own shape, back to front, on a grid of 20 cells per unit. So the game knows what the finger really touched, and how much of an item shows |
| `src/play.js` | The rules: found, left, hints, stars |
| `src/view.js` | Zoom and pan maths |
| `src/render.js` | Ground, shadows, objects; the atlas at three sizes so a zoomed-out picture stays clean |
| `src/config.js` | Every number |
| `tests/nook/rules.test.mjs` | **Fairness:** every item shows enough, is big enough at the closest zoom and lies apart from the others; no scenery looks like an item; tapping, hints, saving, zoom maths |
| `tests/nook/e2e.mjs` | A phone browser with real fingers: pinch, drag, double tap, hint, reload, and the whole scene found |

**`?dev`** after `index.html` adds *Show everything* to the menu: a ring round everything still hidden (red when less than 42% shows). Works on the phone.

### Fixed or random placement

| | **Fixed** (hand-placed) | **Random** (seeded per play) |
|---|---|---|
| Looks | Best: every item placed with care, behind the right rope | Risk of items looking pasted on or floating |
| Replay | Same answers every time | A finished scene can be played again with items in new spots |
| Work | Placing 30 items per scene in the editor | Marking *where items may go* once per scene: spots on surfaces, with a depth scale and an optional "behind" layer |

**The test** has fixed placements. **Suggested:** keep those for the first play of a scene, and later, if it works, a "replay" with random placements drawn from hand-marked spots (spots, not free placement, so items always stand on something).

### Tools still to make

- **A placement editor that works on the phone** (`?editor`): drag objects around, send them behind each other, copy the result as text for the scene file. Now the coordinates are typed by hand and checked on a picture, which works for Claude but not for you. This is the tool that makes more scenes affordable.
- **A clutter filler:** `scatter()` for more than grass: "fill this pavement with things from this list, don't overlap, keep a path free".

## How it fits the mission

| Rule | How |
|---|---|
| No ads | None. |
| No dark patterns | No timer, no energy, no lives. A wrong tap costs nothing. |
| Help is honest | Hints follow [ECONOMY.md](ECONOMY.md): paid when used, at that level's price, one star off. |
| Works offline | All scenes ship with the app. |
| Age rating | Everyday objects and cozy scenes only: should be the lowest rating. |

## Milestones

Each milestone ends with something to play on the phone and a clear question.

| # | Milestone | What gets built | Done when |
|---|---|---|---|
| **M0** | **The street corner test** ✅ built 2026-12-22 | the kit in Blender, one scene, pan, pinch, tap, tray, hint, stars, saving | you played it on a phone and said: the look is good enough, and finding things feels good |
| **M1** | **Easier scenes** | the placement editor, the clutter filler; Canal corner twice as big and fuller, with 30–40 things to find | a scene takes an evening, not days |
| **M2** | **A chapter** | 5 scenes from one kit (market, harbour, park, station, the same corner at night or in snow), a gallery, stars and maybe coins | testers finish all five and want more |
| **M3** | **Polish and more** | a second theme with its own objects, 15–20 scenes, replay with items in other spots (if it works), small life in the scene (a flag, water, a swan that turns its head) | ready for a release with the other games |

### What to look at in the playtest

- Does the look hold up on a real screen, zoomed in and zoomed out? Which object looks wrong?
- Are things too easy to spot, or too hard? Is 23 enough for one scene?
- Do pinch, flick and double tap feel right? Do taps land?
- Does it stay smooth while you drag, on an older phone too?

## Risks

| Risk | What we do about it |
|---|---|
| **It looks like clean toys, not like a drawing** | The playtest decides. Room to move: thicker or rougher lines, more texture, more clutter. |
| **Too much work per scene** | A kit is shared by many scenes; the editor and the filler (M1) before more scenes. |
| **Scenes start to look alike** | Every chapter gets its own ground, light and 20–30 objects of its own; the same corner by night is cheap. |
| **Hidden badly:** too easy, or unfair | The tests reject unfair ones; too easy is for the playtest. |
| **Slow while dragging** | About 240 small pictures per frame, only while something moves. If a phone can't keep up: draw the still parts once into tiles. |
| **Looks like a copy** of the game in the screenshots | Our own name, scenes, items and style; never use their pictures, not even as placeholders. |

## Open questions

- **Is the look good enough?** The question of the test. If not: rougher lines first, an image generator for single objects second.
- **The name.** "Nook & Cranny" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Portrait only?** Portrait matches the screenshots and one-handed play. Landscape would show more scene per screen.
- **How many items per scene,** and does the count change with difficulty (for example 20 / 30 / 45), or is difficulty only how well things are hidden?
- **Coins and a shop?** Coins for hints only, or nothing to buy at all (free hints that cost a star, like Graphite)?
- **A map** ("Explore the map") to tie scenes together, or a plain gallery?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-29 | Idea stored from store screenshots of a hidden-object game: painted scenes with separate item pictures placed on top, a tray with counts, a magnifier hint, no timer. The art is the hard part and is left for later; M0 (prototype with placeholder art) can start without it. Nothing built. |
| 2026-12-22 | **A kit instead of a painting.** A second screenshot (a film studio) turned out to be built from repeated objects. So scenes are put together from separate objects, not generated whole. |
| 2026-12-22 | **Blender for the kit**, with ink lines added after the render: no image tool, no licence questions, one camera and light for everything. An image generator stays possible for single objects. |
| 2026-12-22 | M0 built with real art instead of placeholders: *Canal corner*, our own Dutch theme. Hints cost a star and no coins, for now. |
