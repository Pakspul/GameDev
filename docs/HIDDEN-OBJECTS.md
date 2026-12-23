# Hidden Objects

*Working title: Nook & Cranny.* A calm hidden-object game for phones, played in portrait. Each level is one big, busy scene full of things: a harbour market, a fairy forest, a reading corner, a night bridge. A tray at the bottom shows what to find ("8 masks, 4 bowls of oranges, 2 strings of beads"). Pan and pinch around the scene, tap an item when you spot it, and it flies into the tray. No timer, no rush.

**Status: 21 puzzles in seven places (2026-12-23).** In `games/nook/`: Canal corner, The harbour, Canal by night, The windmill, Harbour after dark, Canal in winter and The windmill by night, each with three puzzles of 43 to 49 things to find. Boxes, doors and shutters open, some need a key; people miss something and thank you for it; Nook the gnome and Cranny the mouse hide everywhere. A finished place can be hidden again, with everything somewhere else, and there is a short round every day. All of it is made of about 230 objects rendered in Blender: **not as paintings, but as a kit** (see [The art](#the-art-a-kit-not-a-painting)). On the hub as New and Prototype. The next step is a playtest: [what to look at](#what-to-look-at-in-the-next-playtest).

The genre is hidden-object games, like the store screenshots this idea came from (seen 2026-11-28), and a second one, a film studio seen from above (2026-12-22). They are a reference for the genre only. The name, scenes, items and look are all our own (see [ROADMAP.md](ROADMAP.md#game-ideas)).

## The pitch in one paragraph

The map is a pencil drawing of a little Dutch neighbourhood. Tap the canal and you are in it: a square full of stalls, bicycles and cats, bigger than your screen. The tray says 7 ducks, 8 cats, 5 keys. You drag, zoom in on a stall, and there, between the yellow tulips: a duck. A barrel wobbles; tap it, there's a clog in it. The baker has no rolling pin and says so. A key opens the blue front door. When everything is found, the whole scene hops for joy, and on the map the canal has got its colours, with people walking about. Then the harbour opens. It's a relaxing "look closer" game, the kind you play on the sofa for ten minutes.

## Pillars

1. **The pictures are the game.** Every scene must be a pleasure to look at, full of detail, all in one consistent style. A bland scene can't be saved by code.
2. **Fair, not frustrating.** Every item can be found by looking: not hidden behind pixels you can't see on a phone, not in a corner nobody could think of. An item may have the colour of what's around it and stand half behind something; that's the game. But enough of it always shows, and up close you can't doubt it.
3. **No time, no rush.** No timer, no penalty for tapping wrong (at most a small shake). Play in short bursts; a scene remembers what you already found.
4. **Made for a phone.** Smooth pan and pinch zoom, items big enough to tap at a sensible zoom, one hand.
5. **Honest.** No ads, no purchases, no energy (see [MISSION.md](../MISSION.md)).

## How it plays

| Part | What happens |
|---|---|
| **The map** | The menu. A pencil sketch of the whole neighbourhood; each place gets its colours as you find things there, and its people when it's done. A pin per place: a lock, a play sign, how far you are, or your stars (of 9). The next place opens after 20 finds in the first puzzle of the one before. |
| **Three puzzles** | Every place has three, each with its own things to find, its own people who miss something (they also stand somewhere else), its own stars and its own Nook and Cranny. Finishing one opens the next, right from the result card. |
| **Scene** | One picture, bigger than the screen. Drag to pan, pinch or double-tap to zoom. Opens zoomed out, so you see it all once. |
| **Tray** | A card per kind with how many are left, and one for what people here have lost. Tap a card to choose it for the hint; the last one brings you to the next person who misses something. |
| **Finding** | Tap an item: it lifts out and flies to its card. A wrong tap costs nothing. |
| **Opening** | Barrels, crates, cases, boxes, baskets, parasols, shutters and the van open with a tap, and shut again. If there is something in it, it wobbles now and then. |
| **Keys** | Chests, front doors and the letterbox are locked. Every key you find opens one lock, whichever you like. There are always exactly as many keys as locks. |
| **Wishes** | A speech bubble over someone's head shows what they've lost. Tap them to hear about it. Find it and it flies back to them; some give you a key. |
| **Nook and Cranny** | A gnome and a mouse, once in every puzzle. Extra: they don't count for being done, and the map remembers them. |
| **Everything answers** | Trees rustle, gulls fly up, bells ring, cows moo, people say something. Just for fun. |
| **Hint** | The magnifier rings one item of the chosen kind. If that is in something, it rings what to open; if that's locked and you have no key, it rings a key. Costs a star, never the last, and nothing else. |
| **Done** | Everybody hops, stars, and the next place. |
| **Hide again** | A finished puzzle again, with everything somewhere else. Endless. |
| **Today's round** | Twelve things from one of your open puzzles, another one every day. No streak, nothing to lose by skipping a day. |

### Details that make it feel good

- **Tap target bigger than the item.** The hit test uses the item's real shape (its alpha mask) plus a few pixels of slack, scaled for the zoom. Phones are imprecise.
- **Items close together:** the nearest one that shows wins. The tests keep items apart, so it hardly comes up.
- **Item sizes are checked against the screen:** at the closest zoom, every item is at least 30 CSS pixels across, or a test rejects the scene (see "How it is built").
- **Only what you can see counts.** A tap on an item that is hidden behind a crate does nothing, and a test rejects a scene where less than 33% of an item shows.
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
| **Ground** | Streets, paving, grass, water, quay walls, the bridge: everything flat, one picture for a kind of scene | `art/ground-*.webp` |
| **Shadows** | Every object's shadow on the ground, painted first, so a shadow never falls *over* the thing behind it | `art/shadows.webp` |
| **Objects** | Houses, trees, stalls, people, clutter, and the things to find | `art/atlas.webp` (town) and `art/atlas2.webp` (harbour, mill, winter), with anchors and shapes in `art/atlas.js` |
| **Masks** | Per pixel of an object: how much snow lies on it, and how much light it gives in the dark | `art/mask.webp`, `art/mask2.webp` |
| **Placements** | Which object stands where; what is lower in the picture is drawn later, so in front | `src/scenes/` |

### The kit in Blender

All in [blender/nook/](../blender/nook/), made without a screen, in a cloud session, with no image generator and no licence questions.

- **[kit.py](../blender/nook/kit.py)** is the style sheet. One orthographic camera from the front, 42° down, so any two objects fit together. Light from the upper left, violet-blue shade.
- **The ink lines are what makes it look drawn.** After the render, two more pictures are made of the same view: which part is where, and which way each surface faces. A line goes round the shape (thicker), where two parts meet, and where a surface bends sharply (thinner). The ink is a dark version of the colour next to it, not black.
- **[objects.py](../blender/nook/objects.py)** has one function per object, built from simple parts (`box`, `cyl`, `tube`, `prism`, `leaves`) or sculpted (below). Most are 5–20 lines. With other colours one function gives several objects: four houses, seven people.
- **Living things are sculpted, not stacked.** `sculpt()` takes egg shapes (`E`) and bendy limbs (`T`), melts them into one skin, cuts holes in it, and paints on it: feathers, stripes, buttons, a smile (`S` is a brush stroke on the front). Before this, a swan was a ball, a tube and a cone, each with its own outline, and it looked like exactly that.
- **Something to see up close:** leaves are little folded blades (`leaves()`), wood has a grain (any `box` in a wood colour), walls have bricks, roofs have tiles. It looks richer, and it gives things a place to hide.
- **[more.py](../blender/nook/more.py)** and **[places.py](../blender/nook/places.py)**: what opens (each has an open picture of its own), what people lose, and everything for the harbour, the mill and winter.
- **Snow and light are masks, not new objects.** Next to its picture every object gets one of where snow would lie (what faces up) and one of what glows (windows, lamps). So the canal by night and in winter cost almost nothing: the same corner, another look.
- **[art.py](../blender/nook/art.py)** renders them next to each other, one per core, only what changed, and packs them. The grounds go one at a time, in strips: four at once ran out of memory.

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow numpy scikit-image   # once, about 400 MB
npm run nook:art -- --draft     # half size: about 5 minutes for everything, to judge shapes and scenes
npm run nook:art                # for real: about an hour for everything, on 4 cores; later only what changed
npm run nook:hide               # look for good hiding places in every scene, after the art or a scene changes
npm run nook:seek -- harbour    # how hard is each item to spot? a table, and a sheet with a cut-out of each
npm run nook:cover              # the hub card: the same corner by day, by night and in winter
```

A draft must not be committed: the tests check that the art is the full render.

**A new object:** write a function in `objects.py`, add a line to `KIT` (or `KIT2`, the second atlas) in `art.py`, run a draft, place it in the scene. If it is deep (a house, a stall), give it a number in [depth.js](../games/nook/src/depth.js): how far its front stands before its middle. If it opens, makes a sound or gives light, say so in [kit.js](../games/nook/src/kit.js).

### What we learned about the look

- **Easy, and it looks right at once:** buildings, stalls, crates, furniture, boats, vehicles, flowers in pots. Straight parts and clear seams give good lines.
- **Fine since sculpting:** animals, people (still toys: a big head, but with a face, hair and hands), fruit, teapots. An eye needs a glint, or it looks dead.
- **Hard:** thin things. Grass turns into black scratches with normal lines, so it gets thinner ones (`fine`).
- **The ground must be calm.** A brick red street fought with everything on it; a pale one lets the objects stand out.
- **An outline round every part gives away how it was made.** One outline round the whole, and thin or painted lines inside.
- **Clutter makes it.** The same scene with 145 placements looked like a toy town; with 230 it looked like the genre.

### An image generator, later?

Still possible for objects that Blender does badly (less of them, since sculpting), one object at a time on a plain background, with our own renders as the style reference. It has to match the camera (42° down), the light (upper left) and the ink, and it needs a paid tool or an API key. Nothing in the test needed it.

If we do: check the tool's terms for commercial use, keep prompts and sources in the repository, and check Google Play's rules on AI content at release time.

### Hiding well

What makes a thing hard to spot, in the order that it helps:

1. **Company in its colour:** a yellow duck among yellow tulips or on a crate of lemons, a grey cat on a slate roof, a red clog on the apples, a white letter on a white table.
2. **Company in its shape:** a rack of Delft vases round a teapot, a watering can, loaves the size of a clog. Kit objects that are only there for this: `vases`, `lemons`, `pumpkins`, `parcels`, `breadcrate`, `can`.
3. **Other colours and poses of itself:** `cat-grey`, `key-iron`, `letter-kraft`, `clog-up`, `duck-back` (the part before the dash is what it counts as). The how-to says so, or it would be unfair.
4. **Half behind something**, never less than a third showing.
5. **Smaller**, but at least 30 pixels at the closest zoom.

`npm run nook:seek` measures it: for each item how much shows, and how far its colours are from the nearest colours around it. Above 25 it calls out to you, under 10 it's well hidden. Keep a mix: a few easy ones to start with, most between 8 and 20. Its sheet (`test-results/nook-seek-<place>.png`) shows a cut-out of each, which tells more than the number.

When the hiding places of a scene change, raise its `rev`: a half-played scene then starts again, and the stars stay.

**`npm run nook:hide` finds the places.** Hiding things by hand works for one scene, not for six that you can play again and again. The tool draws a scene, tries thousands of spots (on the ground, and on every surface it knows: a bench, a roof, a crate of lemons), and keeps the ones where part of the item shows, the rest is behind something, and the colours around it are close to its own. (After dark it keeps more distance: colours that differ by day are nearly the same at night. Brown things, like robins, don't belong in dark tulips at all.) About 250 per scene, in `scenes/<id>.hides.js`. A round draws from those, checks itself for fairness (enough shows, nothing too close together, with everything shut and with everything open), and draws again if it isn't fair. The first time in a scene is always the same; Canal corner's is hidden by hand.

### Quality checklist (per scene)

- Nothing floats: what stands on something has the right `lift`, and what stands on the ground has its shadow.
- No object is cut in two by one that should be behind it (its `key` or its number in `depth.js` is off).
- The same object isn't twice in one screenful, unless it's meant as a pair or a row.
- Items are findable but not obvious: not all in the centre, not all on the edges, some partly covered.
- Every item has company in its own colour or shape (see [Hiding well](#hiding-well)), and lookalikes are very clearly something else up close: a vase is no teapot.
- Nothing that looks like another game's characters, logos or scenes.

### Size

- All the art together is **2.5 MB**: two atlases (1.7 MB, every object at 160 pixels per unit), five grounds, the masks and shadows. Six paintings of the same sharpness would be 10 to 18 MB.
- The next place costs its ground and its new objects: 100–400 KB. The same place in another light or season: nothing but its list of placements.
- Both sides of an atlas stay under 4096 pixels (some phones can't go bigger).

## How it is built

WebGL without a library, ES modules. While nothing happens it draws about 25 times a second, for the trees, the boats and the mill; after a minute and a half without a touch, or with *Living picture* off in the menu, only when something changes.

When something covers part of a WebGL canvas (the tray), Chrome can cut that part off the wrong side: a strip at the top stays empty. So the canvas covers only the window on the scene (`place()` in `render.js`), and the browser test looks at real screenshots.

| File | What |
|---|---|
| `games/nook/game.js` | The shell: the map, fingers, picking up, opening, wishes, the tray, the hint, saving (`nook.v1`), `window.Nook` for the tests |
| `src/scenes/` | A file per place: `put()` for what stands there, `hide()` for what to find. `puzzles.js` has the second and third puzzle of every place in one table; `town.js` is the canal corner that three of them share, `port.js` the harbour of the other two; `<id>.hides.js` the hiding places |
| `src/kit.js` | What the objects can do: open, need a key, sway, make a sound, give light |
| `src/scene.js` | Drawing order, what is open, and **the map of what is visible where**: every object is stamped with its own shape, back to front, on a grid of 20 cells per unit. So the game knows what the finger really touched, and how much of an item shows |
| `src/play.js` | The rules: found, opened, keys, wishes, hints, stars |
| `src/hide.js` | A round: the first time, hidden again, today's; the fairness check; the pencil scenes are written with; the editor's lines |
| `src/map.js` | The neighbourhood in the menu, and which part of it has its colours |
| `src/view.js` | Zoom and pan maths: what the fingers hold stays under them, soft limits, gliding in a straight line |
| `src/render.js` | Everything as one list of corners on the graphics chip, which also does the swaying, the snow, the night with its lamps, and the pencil |
| `src/audio.js` | Every sound and the background of each place, made on the spot |
| `src/editor.js` | The editor |
| `src/config.js` | Every number |
| `tests/nook/rounds.mjs` | **Fairness,** for every puzzle and nine rounds of each: every item shows enough, is big enough and lies apart; as many keys as locks; every round can be played to the end with taps alone. `rounds-1` to `rounds-4.test.mjs` each run a quarter, at the same time |
| `tests/nook/rules.test.mjs` | Everything else without a browser: boxes, keys, wishes, hints, saving, the zoom; and that a place never repeats a thing to find or a wish in its three puzzles |
| `tests/nook/e2e.mjs` | A phone browser with real fingers, in five parts at once: a whole scene played, the next puzzle, hidden again, today's round, every puzzle, the editor, other sizes of phone |

**`?dev`** after `index.html` opens every puzzle and adds two things to the menu: *Show everything* (a ring round everything still hidden, red when less than 33% shows) and *Edit this place*. Works on the phone.

### The editor: changing a place on your phone

Open `index.html?editor` (or `?editor&scene=mill-2`, or *Edit this place* with `?dev`).

- **Drag** a thing to move it. Drag the ground to look around, pinch to zoom.
- The buttons work on what you touched last: behind or in front, higher or lower, flip, double, remove. *Add* shows the whole kit. *Try it* plays the place as it is now.
- Red rings: things to find that don't show enough.
- Your changes stay on that phone. **Copy** puts them on the clipboard, a line each: paste them in a chat with Claude, who puts them in the scene.

```
barrel 3.9 9.95 > 4.2 10.1        moved
- gull 5.6 8.95                   taken away
+ pot-pink 4 5.2 lift 0.3         added
```

In the code: `edits: \`…\`` in the scene's definition applies such lines as they are; or work them into its `put()` lines. Raise `rev`, run `npm run nook:hide` and the tests.

### A new puzzle

The cheapest way to more game: no art, about 8 KB. A line in `scenes/puzzles.js`:

1. Five kinds to find and how many of each (some 38 together). Not one that is in another puzzle of that place, and nothing that already stands there. At most two that come in only one colour (book, mug, fish, carrot, can, football). A small story helps: a crate from the harbour fell open in town.
2. Who misses what: three or four people, of whom one or two give a key.
3. Some clutter that goes with it, and on which stretch of the ground.
4. An empty `scenes/<id>.hides.js` (`export const FIRST = []; export const SPOTS = [];`), then `npm run nook:hide -- <id> --first`. If it says there is no place for something, try `--seed 2`.
5. The texts: `about.<id>`, and `wish.<what>.<who>` when the general one doesn't fit.

The menu has room for three in a place, and the tests expect three.

### A new place

1. New objects in `places.py`, in `KIT2` in `art.py`; a ground if it needs one. Draft.
2. `scenes/<id>.js` with its things, its kinds and how many of each, where one can stand (`land`, `water`); a line in `scenes/index.js`, and a pin with a few buildings in `map.js`. Its second and third puzzle: above.
3. `npm run nook:hide -- <id> --first`, look at `npm run nook:seek -- <id>`, texts in `strings.js` (a test says which are missing).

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
| **M1** | **Easier scenes** ✅ 2026-12-22 | the placement editor, the clutter filler, a tool that finds hiding places | a scene takes an evening, not days |
| **M2** | **A chapter** ✅ built 2026-12-22 | six places, a map, things that open, keys, wishes, hidden again, a round a day, a living picture | testers finish all six and want more |
| **M2½** | **More puzzles** ✅ built 2026-12-23 | 21 puzzles in seven places, without new art | the third puzzle in a place is still fun |
| **M3** | **Polish and more** | what the playtest asks; a second map with its own objects; a name | ready for a release with the other games |

### What to look at in the next playtest

- **Smooth?** It moves all the time now. On an older phone too? Does it eat the battery? (*Living picture* in the menu turns it off.)
- **Is the third puzzle in the same street still fun,** or do you know the place by then? That decides between more puzzles and more places.
- **Do you find the other two puzzles,** and is it right that you have to finish one to open the next?
- **Is 45 things a nice round, or too long?** Do you play a puzzle in one go?
- **Do you get it without explaining:** that boxes open, what a wobble means, whose bubble it is, what the keys are for?
- **Is the night too dark?** Outside, in daylight, with the screen dimmed.
- **Which place is the nicest, which the dullest?** That decides what comes next.
- Hidden again: as good as the first time, or do things lie in silly places? A screenshot helps.
- The sounds: which one annoys?

### The first playtest

2026-12-22, on two Android phones, one of them a very experienced player's.

| What was said | What it was | What changed |
|---|---|---|
| "The first look is quite good" | | The kit stays |
| The swan looks like a collection of objects that resemble a swan | Every part had its own outline | Animals, people and items are sculpted in one piece; leaves, grain and bricks; finer lines |
| Zooming sometimes shocks | The art switched between three sizes: at one point the sharpness jumped 50% in one step. Also: a hard stop at the limits, each finger moved the picture by itself, and the last finger of a pinch could fling it | WebGL blends between sizes; all fingers together, once per frame; limits that give way; no fling after a pinch |
| Too easy, the objects don't blend in | 87% of an item showed on average, 11 of 23 lay completely in the open, and most had a colour of their own there | See [Hiding well](#hiding-well): 30 items; measured against their surroundings they stand out 15 instead of 24, and 84% shows |
| (seen on the screenshot) the sixth card fell off the tray | The cards couldn't get narrower than 54 pixels | They shrink to fit |

## Risks

| Risk | What we do about it |
|---|---|
| **It looks like clean toys, not like a drawing** | The playtest decides. Room to move: thicker or rougher lines, more texture, more clutter. |
| **Too much work per scene** | A kit is shared by many scenes; the editor and the filler (M1) before more scenes. |
| **Scenes start to look alike** | Every chapter gets its own ground, light and 20–30 objects of its own; the same corner by night is cheap. |
| **Hidden badly:** too easy, or unfair | The tests reject unfair ones; too easy is for the playtest. |
| **Slow, or warm phones** | The graphics chip does the moving; about 25 pictures a second at rest, none after 90 seconds without a touch, and a switch to turn it off. To be measured on real phones. |
| **Looks like a copy** of the game in the screenshots | Our own name, scenes, items and style; never use their pictures, not even as placeholders. |

## Open questions

- **The name.** "Nook & Cranny" is a working title; check it like any name ([NAMING.md](NAMING.md)) before a store release.
- **Portrait only?** Portrait matches the screenshots and one-handed play. Landscape would show more scene per screen.
- **How many items per puzzle:** about 45 now. A choice of short and long?
- **Coins and a shop?** Coins for hints only, or nothing to buy at all (free hints that cost a star, like Graphite)?

## Decision log

| Date | Decision |
|---|---|
| 2026-11-29 | Idea stored from store screenshots of a hidden-object game: painted scenes with separate item pictures placed on top, a tray with counts, a magnifier hint, no timer. The art is the hard part and is left for later; M0 (prototype with placeholder art) can start without it. Nothing built. |
| 2026-12-22 | **A kit instead of a painting.** A second screenshot (a film studio) turned out to be built from repeated objects. So scenes are put together from separate objects, not generated whole. |
| 2026-12-22 | **Blender for the kit**, with ink lines added after the render: no image tool, no licence questions, one camera and light for everything. An image generator stays possible for single objects. |
| 2026-12-22 | **After the first playtest:** sculpted animals and people, WebGL instead of a 2D canvas (for zooming without jumps), 30 items instead of 23, in several colours and poses, hidden among lookalikes. |
| 2026-12-22 | M0 built with real art instead of placeholders: *Canal corner*, our own Dutch theme. Hints cost a star and no coins, for now. |
| 2026-12-22 | **"Implement everything, go wild":** things that open, keys, wishes, two mascots, six places on a map that gets its colours, day, night and winter, hidden again, today's round, a living picture, sounds, an editor for the phone. |
| 2026-12-22 | **Night and winter are looks, not new art:** masks for snow and light. Hiding places are found by a tool and checked by the game; only the first canal is done by hand. |
| 2026-12-22 | **No streaks and no coins.** Today's round is there when you want it. Hints still cost a star and nothing else. |
| 2026-12-23 | **Three puzzles per place, and the windmill by night: 21 instead of 6.** A puzzle is a picture plus a list, and the list costs next to nothing. No new art. The first puzzles are as they were, so nobody loses stars; the places keep opening after 20 finds, the next puzzle in a place after finishing the one before. Really new places wait for the playtest. |
