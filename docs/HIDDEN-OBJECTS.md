# Hidden Objects

*Working title: Nook & Cranny.* A calm hidden-object game for phones, played in portrait. Each level is one big, richly painted scene: a harbour market, a fairy forest, a reading corner, a night bridge. A tray at the bottom shows what to find ("8 masks, 4 bowls of oranges, 2 strings of beads"). Pan and pinch around the scene, tap an item when you spot it, and it flies into the tray. No timer, no rush.

**Status: idea, nothing built yet.** This plan stores the idea so we can pick it up later. The game side is straightforward. **The open problem is the art:** the genre lives or dies by detailed painted scenes, and nothing in this repository can make those yet (everything so far is drawn in code or in Blender). How to make them is written down below, but not decided.

The genre is hidden-object games, like the store screenshots this idea came from (seen 2026-11-28). They are a reference for the genre only. The name, scenes, items and look are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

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
| **Scene** | One painted picture, roughly 3000–4000 px on its long side, bigger than the screen. Drag to pan, pinch or double-tap to zoom. Opens zoomed out, so you see it all once. |
| **Tray** | Bottom of the screen: the kinds of items still to find, each with a picture and a count (for example 8, 10, 4, 2, 3). It scrolls when there are more kinds than fit. Tapping a tray slot selects that kind (it's highlighted), but you may tap any listed item in the scene, selected or not. |
| **Progress** | "12/30" above the tray: items found out of the total. About 30 items per scene, in 5–8 kinds. |
| **Finding** | Tap an item: it glows, lifts out of the scene and flies to its tray slot; the count drops. A wrong tap does nothing (a soft shake of the spot, no penalty). |
| **Hint** | The magnifier: circles one item of the selected kind, with a brief zoom towards it. Follows the help rules in [ECONOMY.md](ECONOMY.md): a hint is a *peek*, costs that level's price and a star. |
| **Done** | When all items are found: a short celebration, the scene shown clean with every item ticked off, stars, and the next scene. |
| **Collection** | A gallery of finished scenes ("Tons of pictures"), grouped into chapters or places on a map. A finished scene can be replayed. |

### Details that make it feel good

- **Tap target bigger than the item.** The hit test uses the item's real shape (its alpha mask) plus a few pixels of slack, scaled for the zoom. Phones are imprecise.
- **Overlapping items:** the topmost item under the finger wins; if two kinds overlap, prefer the selected kind.
- **Item sizes are checked against the screen:** at the default zoom, every item is at least about 40 screen pixels across, or the scene is rejected by a test (see "How it would be built").
- **A gentle "warmer" reveal** might be nicer than a flat hint at the easy tier: the magnifier first shows the area, then the item. To be tried.
- **Sound:** a soft pop per find, a chord when a kind is done. Made in WebAudio like the other games.

## The art

### What a scene is made of

Looking closely at the screenshots, the items are **separate cut-out pictures placed on top of a background**: the three bowls of oranges in one scene are pixel-for-pixel the same. That is the key design choice, because:

- an image generator never paints the same object twice, so "find 4 of these" needs one item picture used four times;
- the game then knows exactly which pixels belong to which item, so tapping is precise;
- items could be shuffled to new spots for a replay.

So one scene is:

| Layer | What | Format |
|---|---|---|
| **Background** | The painted scene, without the items to find | one large WebP (possibly in tiles, see "Size") |
| **Items** | 5–8 item pictures with transparent backgrounds | small WebP/PNG with alpha, one per kind |
| **Foreground (optional)** | Bits of the scene that sit *in front of* items (a rope, a plant, a crate edge), so items can be partly hidden and look like they belong there | WebP with alpha |
| **Placements** | Where each copy of each item sits: position, scale, rotation, flip, layer (behind or in front of the foreground) | JSON in the level file |

### Making the pictures

The screenshots are almost certainly made with an AI image generator (a misspelled sign, "Reading Carner", and details that don't quite make sense up close give it away). That is the realistic route for us too. It needs a tool outside this repository; Claude can't paint these.

**Steps for one scene:**

| # | Step | Tools (options, none chosen yet) | Notes |
|---|---|---|---|
| 1 | **Fix the house style once** | Midjourney (style reference), ChatGPT / GPT image, Gemini image, Flux or Stable Diffusion with a style model | A fixed style prompt plus one or two reference images, reused for every scene and every item. Without it, scenes drift apart in look. Store the prompt and references in `games/<slug>/art/STYLE.md` once chosen. |
| 2 | **Generate the scene** | same | Expect 10–30 tries for one keeper. Portrait or square, cozy isometric cartoon, lots of clutter. |
| 3 | **Get the items, in the same style** | same | Two routes: **(a)** generate each item alone on a plain background, with the style reference; or **(b)** better: pick objects that already appear in the generated scene, cut them out, and fill the hole they leave (inpainting). Route (b) matches the light and style for free. |
| 4 | **Cut out the items** | remove.bg, Photopea / Photoshop, or a free background-removal model run by a script here | Clean edges matter: a halo of the old background looks pasted on. |
| 5 | **Upscale** | Real-ESRGAN (free, can run here), Topaz, Magnific | Generators give about 1–2 megapixels; a pannable scene needs about 3000–4000 px on the long side. |
| 6 | **Place the items** | our own placement editor (see "Tools") | Size by depth, a soft contact shadow, some partly behind foreground bits. |
| 7 | **Check by eye** | you, on the phone | See "Quality checklist". |

### Quality checklist (per scene)

- No garbled text or fake letters in signs and books (paint them out or replace them with real words).
- No odd hands, faces or impossible objects that pull your eye.
- Items look like they belong: same light direction, same outline thickness, a shadow where they touch the ground.
- Items are findable but not obvious: not all in the centre, not all on the edges, some partly covered.
- No item is a near-twin of something in the background that can't be tapped (frustrating "that's not it?" moments). Or, if one is on purpose, it's very clearly different up close.
- Nothing that looks like another game's characters, logos or scenes.

### Licensing

- Check the terms of the chosen tool for commercial use before a store release. Most paid plans allow it; some free tiers don't.
- Google Play allows AI-generated content; check its current policy on disclosure at release time.
- Keep the prompts, seeds and source images of every scene in the repository (or a linked folder), so the origin of each picture can be shown.

### Cost

Roughly €10–30 a month for a subscription (Midjourney, ChatGPT Plus, Gemini), or a few cents up to about €0.25 per image through an API. With 10–30 tries per scene plus items, about 20 scenes stays well within one or two months of a subscription. The real cost is **time**: maybe 1–3 hours per finished scene once the pipeline works.

### Size

- One 4000 px scene as WebP: about 1.5–3 MB. 20 scenes: roughly 40–60 MB, more than all the other games together. Fine for a Play app bundle (200 MB base), but worth knowing; a later option is Play Asset Delivery for extra chapters.
- In memory a 4000×4000 picture is 64 MB once decoded. Split big scenes into tiles (for example 1024 px) and draw only what's on screen; cap the zoomed-out picture at the screen's size.
- Items are tiny (tens of KB each).

## How it would be built

Plain 2D canvas, ES modules, the same setup as Wallbreaker and Bubbleworks. No three.js.

```
games/<slug>/
  index.html, style.css
  config.js            every number: zoom limits, tap slack, hint price, items per tier
  src/
    scene.js           loads a scene: background tiles, item images, alpha masks, placements
    view.js            pan, pinch zoom, double-tap, fling, bounds (pure maths, testable)
    hit.js             tap → item, using the alpha masks plus slack (pure, testable)
    play.js            the rules: what's left, counts, found, done, hints
    place.js           random placement for replays (seeded, see below)
    render.js          draws only on change: tiles on screen, items, glow, fly-to-tray
    tray.js, ui.js     tray, counters, magnifier, gallery
    sounds.js          WebAudio
    save.js            found items per scene, stars
  scenes/
    market/            background tiles, items/, foreground, scene.json
    ...
  art/                 STYLE.md, prompts, sources (not shipped)
```

- **Draws only on change**, like Graphite: nothing runs while you look at a still picture.
- **Alpha masks:** when an item image loads, its alpha is read once into a small bitmask; the hit test checks the mask at the tap point, grown by the slack.
- **Saving** under its own key (for example `nook.v1`): which items of each scene are found, stars, coins. A half-done scene opens where you left it.
- **Languages:** item names in English and Dutch (the tray shows pictures, but names are needed for accessibility and the hint text).
- **Offline:** every scene ships with the app; service worker like Wallbreaker.

### Fixed or random placement

| | **Fixed** (hand-placed) | **Random** (seeded per play) |
|---|---|---|
| Looks | Best: every item placed with care, behind the right rope | Risk of items looking pasted on or floating |
| Replay | Same answers every time | A finished scene can be played again with items in new spots |
| Work | Placing 30 items per scene in the editor | Marking *where items may go* once per scene: spots on surfaces, with a depth scale and an optional "behind" layer |

**Suggested:** fixed placements for the first play of a scene, and later, if it works, a "replay" with random placements drawn from hand-marked spots (spots, not free placement, so items always stand on something).

### Tools (developer only, never shipped)

- **Placement editor** (`?editor` in the game, like Unscrew's `?models` inspector): drag items into the scene, scale, flip, send behind the foreground, mark spots for random placement; writes `scene.json`.
- **`npm run hidden:art`**: turns raw images into game files: background into tiles, items trimmed and saved as WebP, sizes checked.
- **Tests** (`tests/<slug>/`): every scene loads; every item is at least the minimum tap size at the default zoom; no two placements overlap more than allowed; the counts in the tray match the placements; an end-to-end run in a phone browser that finds every item by tapping its centre.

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
| **M0** | **Prototype with placeholder art** | pan, zoom, tap with alpha masks, tray with counts, hint, done screen, saving; one scene built from free CC0 pictures or simple shapes drawn in code (not the store screenshots: that is someone else's art) | finding things on a phone feels good: zoom is smooth, taps land, the tray is clear |
| **M1** | **One real scene** | choose the image tool, write `STYLE.md`, make one scene through the whole pipeline (generate, cut out, upscale, place), the placement editor, `npm run hidden:art` | one scene looks as good as the screenshots and the items don't look pasted on |
| **M2** | **A chapter** | 5 scenes in the same style, the gallery, stars and the economy, Dutch and English | testers finish all five and want more |
| **M3** | **Polish and more** | 15–20 scenes, replay with random placement (if it works), sounds, the game's own look for menus; on the hub as **Prototype** | ready for a release with the other games |

M0 can start any time: it needs no art decision. M1 is the real test, and it is where the "future me" problem (the image tool) has to be solved.

## Risks

| Risk | What we do about it |
|---|---|
| **The art never gets good enough** | M1 is only about this, with one scene. If it doesn't work out, stop before building more. |
| **Scenes drift in style** | One fixed style prompt and reference images, written down in `STYLE.md`, used for every scene and item. |
| **Items look pasted on** | Prefer route (b): cut items out of the generated scene itself. Contact shadows, a foreground layer, size by depth. |
| **Garbled AI details** (text, hands) | The quality checklist, every scene, on a real phone. |
| **Too big for the app** | WebP, tiles, a size check in `npm run hidden:art`; Play Asset Delivery later if needed. |
| **Licence of the generated art** | Use a tool and plan that allow commercial use; keep prompts and sources with each scene. |
| **Looks like a copy** of the game in the screenshots | Our own name, scenes, items and style; never use their pictures, not even as placeholders. |
| **Few scenes = short game** | The replay with random placement, and a steady pace of new scenes after release. |

## Open questions

- **Which image tool?** ChatGPT / GPT image, Gemini, Midjourney, or an image API called from a script here (needs an API key). The main decision, for M1.
- **The name.** "Nook & Cranny" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Portrait only?** Portrait matches the screenshots and one-handed play. Landscape would show more scene per screen.
- **How many items per scene,** and does the count change with difficulty (for example 20 / 30 / 45), or is difficulty only how well things are hidden?
- **Coins and a shop?** Coins for hints only, or nothing to buy at all (free hints that cost a star, like Graphite)?
- **A map** ("Explore the map") to tie scenes together, or a plain gallery?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-29 | Idea stored from store screenshots of a hidden-object game: painted scenes with separate item pictures placed on top, a tray with counts, a magnifier hint, no timer. The art is the hard part and is left for later; M0 (prototype with placeholder art) can start without it. Nothing built. |
