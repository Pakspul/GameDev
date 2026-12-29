# Unscrew: Blender + Claude for models

*As of 26 December 2026.* All of Unscrew's 3D models are made in Blender and go into the game as they are. (Until 25 December 2026 this was a trial called *realism*, next to 3D models built in code; how that went is in [UNSCREW-MODELS.md](UNSCREW-MODELS.md#where-the-3d-view-comes-from).) **How good a model has to be is in [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md#the-standard)**, together with how to get it there (bevels, surface detail, baked shading, its own light). They are an owl, a [medieval house](#the-medieval-house), a [corvette](#the-corvette), a spaceship that floats with screws on every side, an [alien carrier](#the-alien-carrier), the biggest one, with curved armour and craft in its hangars, a [bedroom](#the-bedroom), an [arcade cabinet](#the-arcade-cabinet), a [space shuttle](#the-space-shuttle), a [harbour crane](#the-harbour-crane), a [windmill](#the-windmill), a [water tower](#the-water-tower), a [castle](#the-castle), a [steam train](#the-steam-train), a [cottage](#the-cottage), a [villa](#the-villa), a [fire engine](#the-fire-engine), a row of [canal houses](#the-canal-houses), a [camper van](#the-camper-van), a [kitchen](#the-kitchen), a [wind turbine](#the-wind-turbine), a [pagoda](#the-pagoda), a [layer cake](#the-layer-cake), a [robot dog](#the-robot-dog), a [robot](#the-robot), a [giraffe](#the-giraffe), a [burger](#the-burger), a [Mars rover](#the-rover), a [lighthouse](#the-lighthouse), a [tortoise](#the-turtle), an [airport](#the-airport), a [pit stop](#the-pit-stop), a [funfair](#the-funfair) and a [train station](#the-station).

Claude can control Blender through MCP (Model Context Protocol) on your own computer, and it can also run Blender without a screen (the `bpy` Python module), for example in a cloud session. The owl and the house were built that way. The MCP setup was done on the laptop, but Blender is too heavy for it, so the hand work continues on the desktop PC.

## Blender models in the game

### How it works

A model is a Blender scene that follows a few rules. The game loads it as a `.glb` file and turns it into a puzzle with `finalize()` in `game.js`, which also makes the 2D levels:

| In Blender | In the game |
|---|---|
| A top-level object, one mesh with one material | A **part**: it falls off once its screws are out |
| An empty named `screw…` under a part, its arrow (local +Z) pointing out of the surface | A **screw slot**. Custom property `force = 1` makes it an anchor, always used when it's valid: put those under cover plates |
| A mesh named `…_proxy` under a part | The part's **collision shape**, which the screw rays test against. It must be closed. Without one, the part's own mesh is used |
| Any other mesh under a part | **Decoration**: it moves and falls with the part, but blocks nothing |
| Custom property `static = 1` on a part | The ground: it never falls and gets no screws |
| Custom property `minCx` (0 to 1.6) on a part, decoration or slot | Only from that difficulty on (the `cx` in `cfgFor()`), so harder levels show more detail |
| No static part at all | The model floats (the corvette): every part comes off, and the last one ends the level |
| Material names | Palette keys: `real/real.js` can recolour them per level |

A model still changes from level to level. `finalize()` picks which slots get screws and what colour each screw is, and proves the level can be solved. Spare slots are fine: it drops the ones that are blocked or too close to something. `minCx` adds parts as the difficulty goes up. A palette is picked per level: the owl comes in tawny, snowy, grey and lavender, the house with white, ochre, pink or blue plaster, red tiles or slate, and an autumn tree, the corvette in grey with red, white with blue, sand, or gunmetal with orange, the carrier in violet, bone and gold, emerald, or crimson. A palette recolours glowing materials too (their emission follows the new colour).

**Every side counts, the bottom too.** Screws may face down. The camera goes all the way round and under a model, the first level with a screw underneath says so once, and a button flips the view to the underside (see [Looking around](#looking-around-a-model)). Put screws on the bottom of every new model where nothing is below: a floating model's belly, overhangs, a vehicle's underside. Over a static ground they're blocked and dropped anyway.

**About 200 screws.** The house had 400 to 500 screws, which made a level a chore. A model now sets its own number of screws per difficulty with `screws:[easy, normal, hard, expert]` in `real.js` (the house, the corvette and the carrier aim at about 170, 200, 230 and 260). It's a cap: `finalize()` removes screws down to it, but every part keeps at least one, so **keep a model below about 200 parts**, and use `minCx` so easy levels have fewer parts than expert ones. Fewer, bigger parts read better too: a strip of roof tiles instead of single tiles, shutters as part of their window.

Units are game units, and Blender's −Y is the front the camera starts at. Keep a model within about 10 × 10 units of ground and 8 high.

### Files

| File | What it is |
|---|---|
| `blender/unscrew/unscrew_kit.py` | Helpers for building models in Blender's Python: parts, screws, proxies, cover plates that follow a curved body, `Shape` (boxes, cylinders, prisms and blobs merged into one mesh, for hard-surface models like the house), and for the look: `bevel`, `Details` (hatches, vents, windows) and `bake_shading` ([UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md)), export. The rules above are in its header too. |
| `blender/unscrew/owl.py` | Builds the owl from scratch, saves `owl.blend` and exports `owl.glb`. |
| `blender/unscrew/owl.blend` | The owl as a Blender file: open it to shape it by hand. |
| `blender/unscrew/house.py`, `house.blend` | The medieval house: the build script and its Blender file. |
| `blender/unscrew/corvette.py`, `corvette.blend` | The corvette: the build script and its Blender file. |
| `blender/unscrew/carrier.py`, `carrier.blend` | The alien carrier: the build script and its Blender file. Its helpers for curved hulls (`hull_slab`, `hull_saddle`, `ring_mesh`, `grid_mesh`) could move to `unscrew_kit.py` when a second curved model needs them. |
| `blender/unscrew/room.py`, `room.blend` | The bedroom: the build script and its Blender file. |
| `blender/unscrew/livingroom.py`, `livingroom.blend` | The living room: the build script and its Blender file. |
| `blender/unscrew/unscrew_rooms.py` | What the two rooms share: a corner of a house with the ground under it, windows, floors, and animals that stand up straight ([below](#the-living-room)). |
| `blender/unscrew/arcade.py`, `arcade.blend` | The arcade cabinet: the build script and its Blender file. |
| `blender/unscrew/shuttle.py`, `shuttle.blend` | The space shuttle: the build script and its Blender file. |
| `blender/unscrew/harbourcrane.py`, `harbourcrane.blend` | The harbour crane: the build script and its Blender file. |
| `blender/unscrew/mill.py`, `mill.blend` | The windmill: the build script and its Blender file. |
| `blender/unscrew/watertower.py`, `watertower.blend` | The water tower: the build script and its Blender file. |
| `blender/unscrew/castle.py`, `castle.blend` | The castle: the build script and its Blender file. |
| `blender/unscrew/steamtrain.py`, `steamtrain.blend` | The steam train: the build script and its Blender file. |
| `blender/unscrew/cottage.py`, `cottage.blend` | The cottage: the build script and its Blender file. |
| `blender/unscrew/villa.py`, `villa.blend` | The villa: the build script and its Blender file. |
| `blender/unscrew/fireengine.py`, `fireengine.blend` | The fire engine: the build script and its Blender file. |
| `blender/unscrew/canalhouse.py`, `canalhouse.blend` | The canal houses: the build script and their Blender file. |
| `blender/unscrew/camper.py`, `camper.blend` | The camper van: the build script and its Blender file. |
| `blender/unscrew/kitchen.py`, `kitchen.blend` | The kitchen: the build script and its Blender file. |
| `blender/unscrew/windturbine.py`, `windturbine.blend` | The wind turbine: the build script and its Blender file. |
| `blender/unscrew/pagoda.py`, `pagoda.blend` | The pagoda: the build script and its Blender file. |
| `blender/unscrew/cake.py`, `cake.blend` | The layer cake: the build script and its Blender file. |
| `blender/unscrew/robotdog.py`, `robotdog.blend` | The robot dog: the build script and its Blender file. |
| `blender/unscrew/robot.py`, `robot.blend` | The robot: the build script and its Blender file. |
| `blender/unscrew/giraffe.py`, `giraffe.blend` | The giraffe: the build script and its Blender file. |
| `blender/unscrew/burger.py`, `burger.blend` | The burger: the build script and its Blender file. |
| `blender/unscrew/rover.py`, `rover.blend` | The Mars rover: the build script and its Blender file. |
| `blender/unscrew/lighthouse.py`, `lighthouse.blend` | The lighthouse: the build script and its Blender file. |
| `blender/unscrew/turtle.py`, `turtle.blend` | The tortoise and the hare: the build script and its Blender file. |
| `blender/unscrew/airport.py`, `airport.blend` | The airport: the build script and its Blender file. |
| `blender/unscrew/pitstop.py`, `pitstop.blend` | The pit stop: the build script and its Blender file. |
| `blender/unscrew/funfair.py`, `funfair.blend` | The funfair: the build script and its Blender file. |
| `blender/unscrew/station.py`, `station.blend` | The train station: the build script and its Blender file. |
| `blender/unscrew/export.py` | Exports a `.blend` to `games/unscrew/real/<name>.glb`, with a few checks first. |
| `blender/unscrew/render.py` | Renders a preview from the game's starting camera angle, without opening Blender. |
| `games/unscrew/real/real.js` | The list of models (`REAL_MODELS`, with their palettes and look), loading, and the generator that turns a `.glb` into parts. |
| `scripts/unscrew-shot.mjs` | `npm run unscrew:shot -- <name>`: screenshots of a model as the game draws it, into `shots/`. |
| `scripts/unscrew-why.mjs` | `npm run unscrew:why -- <name>`: which parts and screws a model loses and what is in the way, and which parts wait for each other (a knot that never comes apart). |
| `games/unscrew/real/owl.glb`, `house.glb`, `corvette.glb`, `carrier.glb`, `room.glb`, `arcade.glb`, `shuttle.glb`, `harbourcrane.glb`, `mill.glb`, `watertower.glb`, `castle.glb`, `steamtrain.glb`, `cottage.glb`, `villa.glb`, `fireengine.glb`, `canalhouse.glb`, `camper.glb`, `kitchen.glb`, `windturbine.glb`, `pagoda.glb`, `cake.glb`, `robotdog.glb`, `robot.glb`, `giraffe.glb`, `burger.glb`, `rover.glb`, `lighthouse.glb`, `turtle.glb`, `airport.glb`, `pitstop.glb`, `funfair.glb`, `station.glb`, `livingroom.glb` | The models as the game loads them. |
| `shared/vendor/three/GLTFLoader.js` | three.js r128's glTF loader, unchanged. |

A `.glb` loads the first time a level needs that model (`REAL.load(name)`, called by `whenReady()` in `game.js`), so nobody waits for models they aren't playing, and 2D players download none. Behind the menu turns the owl, because its file is small (1.3 MB).

### Working on the owl by hand (desktop, with Blender MCP)

1. Open `blender/unscrew/owl.blend` in Blender and start the MCP server (see [Desktop setup](#desktop-setup)).
2. Shape it by hand, or ask Claude: *"Make the owl's wings bigger and give the stump more bark plates. Follow the rules in blender/unscrew/unscrew_kit.py."* Claude can import `unscrew_kit` over MCP and use its helpers (`plate`, `screw_on`, `anchor_under`, `scatter_screws`).
3. Save, then run `blender/unscrew/export.py` (Scripting tab, Run). From then on, `owl.blend` is the source. Running `owl.py` again would overwrite your hand work.
4. Check it: `node tests/unscrew.mjs`, then the inspector at `games/unscrew/index.html?models=owl` (`npm run dev`). Turn on *Unused slots* and *Dropped parts* to see which screws didn't count and which parts got no screw.

### Building with Blender's Python, without a screen

Blender also runs as a Python module, the way the owl was built in a cloud session:

```
python3 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # needs Python 3.13, about 400 MB
.blender-venv/bin/python blender/unscrew/owl.py                             # owl.blend + games/unscrew/real/owl.glb
.blender-venv/bin/python blender/unscrew/render.py blender/unscrew/owl.blend owl.png 0
```

The last argument of `render.py` turns the camera around the model in degrees. Renders take about 5 seconds. `UNSCREW_DRAFT=1` in front of a build bakes the shading with few rays: faster and grainier, for trying things. `NOBAKE=1` skips the shading (the shuttle and the crane), for when you only move screws. Build without either before you commit. Draco and meshopt compression aren't in the `bpy` package, so files from it are uncompressed.

### Adding a model

Start with [the standard](UNSCREW-MODEL-QUALITY.md#the-standard): it says what every model has, and which five to hold yours against.

1. Build it with the helpers, as `owl.py` does, or by hand in Blender. Save it as `blender/unscrew/<name>.blend` and export it.
2. Add it at the end of `REAL_MODELS` in `games/unscrew/real/real.js`, with its category and palettes. Never reorder that list: the position decides which model each level shows. A big model sets `screws:[easy, normal, hard, expert]`, its most screws per difficulty (otherwise the difficulty's cap in `cfgFor()` applies: 80, 140, 190 and 240). A long model can set `view:{az, pol}`, the camera's starting angle in radians (the default is `{az:0.75, pol:1.02}`).
3. Name it in `games/unscrew/strings.js` (`obj.<name>`, in every language).
4. Run `node tests/unscrew.mjs` and look at it in the inspector, at every difficulty. Go through the checklist in [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md#checking-it), with `npm run unscrew:shot -- <name>`. A model in space gets `look:'space'`. Tick it in the catalogue in [UNSCREW-MODELS.md](UNSCREW-MODELS.md#the-catalogue).
5. Run `npm run unscrew:models -- <name> --drops`: screws per level, the share of parts kept (aim for 97% or more), the slowest build, and every dropped part. While you build, `npm run unscrew:why -- <name>` says in a few seconds why a slot doesn't count: which part is in the way, and how far off. It also lists *parts that wait for each other*: a circle of parts that each block the next, which `finalize()` can only break by dropping some.

### What makes a model play well

These come from the owl and from the checks in `finalize()`:

- **Cover plates hide screws only when they're thick enough.** A plate over a hidden screw must reach at least 0.125 above the surface, sit less than 0.02 below it, and stay that thick 0.15 to every side of the screw. `plate()` makes 0.16 thick plates with a full-thickness middle. Thin chevrons and the edges of rounded shapes don't count.
- **Screws facing down are fine**, as long as nothing is below them. Screws within 0.13 of another part are dropped.
- **Stacked pieces over a hidden screw: overlap them, and above the cover only from 0.125 up.** A cover counts as thick enough when a ray from the hidden screw crosses its surface an odd number of times, both from the start and beyond 0.125. Two pieces of one part that touch face to face (a cab on a body) count as one crossing, and a piece nested inside another near the screw (a seat's post in its base, a stalk sunk into a mast's foot) makes the count even: the screw is dropped. Let pieces overlap a little, start whatever stands on a cover at least 0.125 above the hidden screw, and make a cover that's a single box where the screw is.
- **A hidden screw needs its cover 0.15 to every side.** A cover only 0.3 deep can't sit exactly over it: make it a little bigger, or the rays on the edge start outside it. The same goes for open screws: keep them 0.15 from the edge of anything standing next to them (a locker beside a bench, a pilot seat in front of a console).
- **One material per part.** Eyes, dots and stems are child objects (decoration).
- **More parts mean more screws.** The owl has about 50 on normal and 85 on expert, from 72 parts. The house has about 220 parts and 180 to 250 screws; the corvette 110 parts and 170 to 250 screws; the carrier 123 parts and 170 to 260 screws.
- **Screws need room from each other.** `finalize()` skips a screw within 0.52 of a chosen one on the same plane (0.42 when they face different ways, so two screws back to back on a thin wall clash). A part whose every slot clashes gets no screw and is dropped. Space a part's own screws 0.55 apart, and keep them 0.55 from the neighbours' screws.
- **Leave 0.15 around a screw clear of overhangs.** The check casts five rays: from the screw and from 0.15 to each side. A ray that starts inside an overhang (a floor that juts out, the eaves, a window sill) or within 0.13 of one drops the slot. On the house that meant moving the beam screws down and raising the eaves.
- **Don't let two parts wait for each other.** A screw is free when nothing is in front of it, however far away. If a garden part's screws face the house and the house's screws face it, neither comes off first and `finalize()` drops one. Point screws away from what's beside them: the tree's crown has no screws on the side facing the house.
- **Parts made of several pieces:** let the pieces overlap a little rather than touch face to face, so the screw rays count crossings right (see `Shape` in `unscrew_kit.py`).
- **One simple piece over a hidden screw.** The rays from a hidden screw count crossings per part, so the cover must be a single closed piece where the five rays pass (a box, a slab), not two pieces of one part nested at the bottom (a pod sunk into a pad, a blade sunk into its footing start within 0.125 of the screw: the count turns even and the screw is dropped). Put pieces that don't need to block anything (prongs, fins, arches) in decoration instead: decoration blocks nothing.
- **On a curved, tapering hull, use the hull's real normal.** The rays at 0.15 to the side start in the plane square to the screw's normal; if that normal ignores the taper along the ship, those rays start outside the cover plate and the hidden screw is dropped. `cnorm()` in `carrier.py` leans with the taper. Where the hull tapers fast (the carrier's neck), leave hidden screws out.
- **Footings at least 0.15 thick.** A turret base, a crest's foot or a pod's saddle hides the screw under it only if it reaches 0.125 above it (plus the 0.012 that the ray starts above the surface): make footings 0.15 or more, and start whatever stands on them at least 0.138 up, or exactly at the footing's top.
- **Check proxies are closed.** The screw rays count how often they cross a surface to know whether they start inside something. `tests/unscrew.mjs` checks every part's collision shape.

### The medieval house

`house.py`: it's bath day, once a year. The whole street is queueing with towels, and the first one has been in for three hours. A remake (29 December 2026) of the first house, which had 223 parts. No hand work, so running it again is safe. It has 165 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 426 meshes, 169,642 triangles, 7.3 MB.

- **The house**, De Ooievaar (the stork), is crooked from the pavement to its sagging ridge. BADHUIS, ÉÉN KEER PER JAAR (once a year) says the sign. In the open bay a knight sits in the tub with his helmet on, a book and a giant duck, and the foam runs down the front. A stork has a foam bath on the chimney, a cat keeps dry on the ridge, and a child looks out of the dormer.
- **The queue** goes round three sides: a doorman with a list, a baker, a nun, somebody who wears only a barrel, the king in disguise, a plague doctor with a swim ring, two sheep in bath caps, a musician. At the end, five people stand in a ring round the tree, each behind the other, under the sign EINDE VAN DE RIJ (end of the queue). A frog hands out numbers: 1347, and it's the turn of number 1.
- **Round about** the dragon of the castle heats the water in a copper boiler, the knight's horse has a fine for parking (MAX 1 UUR), a stall sells soap, hens don't want to get wet, and somebody has given up and uses the rain barrel.
- **Inside** the hall has a stove, a shoe rack and a pig in a footbath. Behind the bathroom door (BEZET, occupied) one knocks with a hammer, one stands with crossed legs and one has cobwebs. In the attic a child hides under the bed from a mother with a brush, and a ghost waits with a towel; the barrel of water is from 1346. In the cellar the night watch sleeps between the soap, next to a drain marked WAARHEEN? (where to?).
- **In the soil** moles queue too (NOG 3 UUR), and there's a scrubber, a barber, stokers, herbal tea, a swimming lesson, a washday, and somebody who had their bath in May.
- **The last ones:** under the cellar the shrews have a bathhouse of thimbles, with stamps for towels, a matchbox for a sauna and an attendant with a cotton bud. The sign on their desk: PLAATS VRIJ (places free). Underneath it all it says NIET DRINKEN (don't drink).
- **How it comes apart:** the queue and the street, the ridge and the tiles, the roof boards, the attic, the bathroom, the hall, the pavement, the cellar, the banks with their burrows, and the shrews.
- **The look:** `look:'oldtown'`, a morning between crooked gables. The palettes are the seasons: golden autumn, blossom with teal and lilac, snow with blue shutters, and the red roof from Blender. That one is last in the list because the hub's card draws the last one.

What it taught:

- **Build straight, bend at the end.** `bend()` leans and sags every part named in `HOUSE`, its screws and its proxy with it, so nothing in the script has to know about the angle. Meshes are cut at the same heights first, or walls and beams bend apart. A new part of the house has to be added to `HOUSE`; what stands beside the house must not have a name that matches.
- **Loose inner walls have to face the room.** A quad that faces the wrong way shades itself in dots. `INNER` lists the ones to turn.
- **Split a big cover.** With one strip of tiles per row and side, the roof had two free screws in view and the hub's card needs four. Front and back halves gave more to do up there.
- **Not every hidden screw should be compulsory.** Everything on a floor hides a screw there. With all of those forced, no screws were left for the underside; `loosen()` forces one in three.
- **Lettering underneath** goes between the screw slots, a little below the ribs and as a `decal`, or it's dark and half covered.
- **For the kit:** the bend with its cuts, gables whose cells are clipped by the roof line (`cap`), `loosen()`, and `decal` lettering underneath.

### The corvette

`corvette.py` was made again on 29 December 2026; the first one was a grey warship with 110 parts and nobody on board. **The story:** the *Kolibrie* (hummingbird), the fastest ship in the galaxy, is on holiday, with a caravan behind it. It has a ruby throat, a beak with a beach ball stuck on it, sleepy eyes and a forked tail, and it does 80, because that's what the caravan is allowed. No hand work yet, so running it again is safe. It has 189 parts, and with `screws:[189,213,237,261]` no part is left out at any level. It floats: nothing is static.

- **The left wing is a beach:** STRAND, ZEE VOLGT (beach, sea to follow). The lifeguard peers over a sign that says GEEN ZEE (no sea), somebody paints a big back with sun cream and a roller, a child builds the ship out of sand, and somebody is buried so deep that his feet stick out under the wing.
- **The right wing is a campsite:** a tent with four feet, a guitar, the washing-up, a cook who holds a fire extinguisher, and a queue for the only toilet (BEZET, taken).
- **On the roof:** suitcases, a crocodile, and grandpa in his own armchair with his own standard lamp.
- **Around it:** the Martians from the rover on a flying saucer, on safari (MENSENSAFARI, people safari), a policeman asleep behind his speed camera on an asteroid, somebody in a hurry who can't get past the caravan, and a snail with number 7 who can.
- **The bridge:** the captain in a flowered shirt, a navigator behind a huge map, and a frog in the ship's throat (*een kikker in de keel*, being hoarse).
- **Upstairs:** three children on the back seat ask ZIJN, WE ER, AL? (are we there yet) and the ship's robot has said NEE 7777 times. In the sickbay lie the ones who have been outside. One of them has cucumber on their eyes, the other is a lobster, and the doctor hasn't noticed.
- **Downstairs:** the fighters stayed at home, so there's a paddling pool in the hangar with a pilot and the rubber duck, who has a snorkel. In front of it the hold: potatoes, toilet paper and peanut butter, because you never know whether they have those there.
- **The engine room** is two floors high. The engine is TURBO 7: seven hummingbirds. They're on holiday too (DICHT T/M 31 AUGUSTUS, closed until 31 August), in deckchairs and in a bath, so only the pilot light is on (WAAKVLAM).
- **Under the floor:** a stowaway from Mars in a sleeping bag, more potatoes, and beach balls in the bomb bay. In the wings a box of wing nuts (VLEUGELMOEREN) and a flatfish.
- **The caravan, 't Nestje** (the little nest): grandma made meatballs for everybody, a Martian in a false nose and moustache drinks tea there and hopes nobody notices, and the dog sleeps on the chest of drawers. Socks in the top drawer, liquorice in the middle one (AFBLIJVEN, hands off), and **in the bottom drawer a campsite:** mice, tents, and a tiny Kolibrie with a tiny caravan. The sign says VOL (full).
- **How it comes apart:** people and things hide the screws of what they stand on, the hull plates hide the bulkheads, and the bulkheads and floors keep the rooms closed. The upper floor goes before the lower one, and the bilge comes last. In the caravan the roof goes first, then the walls, then the dog, the chest and the drawers from the top down.
- **The look:** `look:'milkyway'`, a dark sky with the Milky Way as a bright band from corner to corner and a small ringed planet. The palettes repaint the bird, the caravan and the grass: emerald with a ruby throat, coral, violet, and white with a red throat.

What it taught:

- **A plate is only a cover if its collision shape is as thick as you think.** Between two cuts a curved plate runs straight, so where the hull tapers the coarse shape was 0.03 further in, and the screw under it no longer counted as hidden. The plates near the tail have more cuts (`un=5`).
- **Low things and the screw under them get in each other's way.** Something lower than half a unit has its own screw too close to the hidden one in the floor. Give it no hidden screw (`host` None), or put its own screw on a far corner.
- **Drawers above each other are too close for screws in a column.** The knobs are staggered, and the top drawer is held by the chest itself.
- **Two beds that face each other wait for each other.** Turn one round.

*For the kit:* `curved()`, a hull plate from any surface `f(u, angle, lift)` with holes for windows and its own collision shape, and what lies on it: `rim()`, `pane()`, `scales()` (feathers or roof tiles) and `sheet_text()`; `half_at()`, how wide a hull is inside; `sitter()`, somebody on a seat; `sign_in_hands()`; `lying()`; `parasol()`; `trunk()`; and `walls()`, which dresses bulkheads with a wainscot and signs.

### The alien carrier

`carrier.py` builds a big warship of an alien fleet, an original design: a long hull with a bulbous head, a pinched neck and a rounded stern, swept crescent wings and a dorsal crest, in violet with cyan and purple light. It's the pilot of [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md) (29 November 2026): bevelled armour panels with grooves between them, hatches, vents and rows of small windows, baked shading, and the space look. At about 14 by 11 units it's the biggest of the ships (the corvette is about 10 long), so there's room for more detail, inside and out. It floats like the corvette: every one of its 123 parts comes off. No hand work yet, so running it again is safe. With `screws:[170,200,230,260]`, the same as the corvette, a level has 168, 198, 228 and 258 screws from easy to expert, with every part kept.

- **The hull** is a superellipse in cross-section whose width and height change along the ship (`PROF`, a smooth curve through a dozen points, rounder on top than underneath). It's split into six sections along the ship and each section into six curved armour panels: the top, two upper sides, two lower sides and the bottom (four on the engine). A rib ring sits under the back of every section and the panels hide its screws. The panels have rounded rims and a gap between them, so every seam is a groove. Armour blisters, rows of window slits, two long glowing viewports on the head (its eyes), and the details from `details()` (clustered hatches and vents, two rows of small windows per side, a flap line on each wing) are decoration on the panels, kept clear of the screws.
- **On the hull:** a thick nose cap with a glowing lens over the front of the head; a dorsal crest with glowing slits along the middle; a plasma turret on a level platform with a mount and a hatch on the fore and the stern sections; a spray of sensor spines; a keel lance with a glowing edge under the head; the gravity lift's emitter under the hangar; two belly cannons; two tail fins on the engine; and the engine's back plate with three thrusters. Each sits on its panel and hides some of its screws.
- **The wings:** each is an inner and an outer segment, and each segment a dark core between a top and a bottom plate that hide the core's screws. The wings droop a little towards their tips, and the plates are thickest in the middle of the chord. A plasma cannon on each tip and an engine pod under each inner wing.
- **Inside, from the bow:** the bridge in the head (a commander's seat on a dais, two consoles with holo screens, a holo projector with a planet). The fore section: barracks upstairs (four sleeping pods, an energy basin) and the armoury downstairs (two weapon racks, power cells, a shield pylon). The hangar decks in the middle two sections: two blade fighters on launch cradles and two attack skimmers on racks with a maintenance arm upstairs, and a twin-hull dropship in each section downstairs, one over the gravity lift, with crates and fuel cells. The reactor hall: a glowing crystal in a clamp between walkways, with two coolant tanks. The engine core with its glowing rings behind it.
- **The craft are original designs:** a blade fighter is a teardrop pod inside a crescent wing whose horns point forward; an attack skimmer a slim pod with a dorsal fin and a ring wing round its tail; a dropship two long pods on sled pads with a cabin and a cockpit bridging them.
- **How it comes apart:** the add-ons on the hull come off first and free the panel screws under them; the panels free the ribs; the top panels open the upper decks, which empty from the top down (a fighter before its cradle, a cabin before its dropship), then the middle decks, then the lower decks. The bottom panels can go early, from below. The decks follow the hull's curve (`deck()`), so the rooms narrow towards the head.
- **The view** starts from the front and a little above (`view:{az:0.5, pol:0.9}`), in the space look (`look:'space'`).
- **minCx** keeps the turrets' guns, the tip cannons, the wing pods, the belly cannons, the tail fins, the sensor spines, the holo projector, the shield pylon, the maintenance arm, the front sleeping pods and some crates for the harder levels.

Ideas for later: crew figures, a bigger hangar opening in the belly, a damaged variant, more screws if the size plays well on a phone.

### The bedroom

`room.py` was made again from scratch on 26 December 2026, to [the standard](UNSCREW-MODEL-QUALITY.md#the-standard). The one before it (24 December) was a tidy room on an empty tile, with nobody in it. **The story:** Klaas Vaak, the Dutch Sandman, missed. His sand put Dad to sleep in the middle of the bedtime story, so the bed has put out to sea as a pirate ship. No hand work yet, so running it again is safe. It has 144 parts, and with `screws:[150,180,215,245]` no part is left out at any level. Nothing is static.

- **The ship *De Uil*** (owl) is a bed with hull boards of cardboard, a sheet for a mainsail with a teddy's skull over two toothbrushes, a bath towel for a jib and a broom for a bowsprit. The captain has a newspaper hat; the first mate a colander and a wooden spoon; a baby keeps watch from the laundry basket on the mast. A cannon fires socks. A teddy, blindfolded, walks the plank, which is a ruler of 30 CM.
- **At sea,** on the rug: two shark slippers, the cat rowing a laundry basket with badminton rackets, a mouse in a paper boat, a rubber duck with an eye patch, and a penguin stranded on a beanbag (HELP). On the shore a bear is king of a fort of blocks.
- **The grown-ups:** Dad asleep and tied to his chair with a skipping rope, the book open on page 7. Mum came to say that it was bedtime, and has an eye patch and a rolling pin now. The rules of the house hang on the wall (BEDTIJD 7 UUR, GEEN SCHIP).
- **The wardrobe** has a note on its door, IK HEB OPGERUIMD (I've tidied up), and everything that was in it lies in front.
- **Behind the house** Klaas Vaak stands on his steps at the window, with his sand still in the air. Everything there did fall asleep: a gnome, a snail, six of the seven pigeons. His cargo bike is the *Nachtzwaluw* (nightjar). An owl has the night shift.
- **The hall,** on the left: portraits of a pirate's grandparents, Dad's tea (ZO TERUG, back in a minute), the tooth mouse on her way to work, and a clock.
- **Under the floor:** the monsters' own bedroom, where a mother reads *Mensen bestaan niet* (people don't exist) to a little monster with a cuddly human; the tooth mouse's bank KIES EN CO; sheep 97 and 98 playing cards on their break; and moles who dig the sleeping sand. Right under the ship, below a red cross, lies the treasure.
- **How it comes apart:** the crew hide the screws of the duvet, the duvet the mattress, the mattress the bed, the bed the dust bunnies, the bunnies the rug, the rug the floor, and the floor the treasure. The walls come off from the outside in.
- **The look:** `look:'bedtime'`, a dark blue room with stars and moonlight through a window. The palettes are blue, teal, purple and orange walls, each with a sea, a duvet and a hall of its own.

### The living room

`livingroom.py` is a new model (26 December 2026), and the first room built to the standard. **The story:** the family is on holiday and the pets are throwing a party. The family is calling right now, so a cat and a dog hold a painting of a tidy living room in front of the camera. No hand work yet, so running it again is safe. It has 148 parts, and with `screws:[155,185,220,250]` no part is left out at any level. Nothing is static.

- **The party:** the family waves from the television; a dog plays records on an ironing board (DJ BOBBIE); guinea pigs dance a polonaise; a dachshund wears the lampshade; a tortoise serves the drinks; a rabbit has won the pillow fight, another toasts marshmallows; and an old cat isn't having any of it.
- **In the seat of the sofa** mice run the HOTEL ZITVLAK, next to everything that ever fell behind the cushions.
- **Outside:** a raccoon brings pizza to the back, and on the left the guests (a hedgehog with flowers, a frog with a guitar, a duck with a present) queue for the cat flap behind a bouncer. The last in line is a mole with a complaint. A stork lives on the chimney.
- **Under the floor:** the downstairs neighbours are moles. One has a pillow over its head, another bangs on the ceiling with a broom. A hedgehog tries to hibernate, ants carry off a slice of pizza, glow-worms have a party of their own, and the dog keeps a vault with the car keys in it, which is why the family went by train.
- **How it comes apart:** cushions, then what's lost in the sofa, then the sofa, the rug, the floor, the vault, the soil. The bricks outside hide the screws of the walls inside.
- **The look:** `look:'party'`, a warm evening with party lights. The palettes are teal, raspberry, yellow and blue walls with other sofas, rugs and bricks.

What the two rooms taught:

- **A room needs a subject too.** A room is a collection of furniture, and furniture has no outline. What makes these two readable on a phone is one big thing in the middle that doesn't belong there: a ship, a painting on legs.
- **Two walls with two layers each.** The outside of a wall (`Wall.slab` at another depth) hides the screws of the inside, so the back and the left are a view of their own as well as a cover. The rooms share this in `unscrew_rooms.py`: `Wall`, `window`, `casing`, `planks`, `herringbone`, `masonry`, `slabs` (the foundation) and `critter`, `pet` and `in_den` (animals that stand up, in eleven kinds).
- **The top of a wall is covered whole or not at all.** A screw in it that lies half under the ledge and half free is left out. The same goes for a screw behind a curtain with a doll's house in front.
- **Paint on cloth has to know how thick the cloth is.** `K.sheet` grows to one side, so what's painted on the other side of a sail needs that thickness added, or it ends up inside.
- **A wide burrow needs a fine grid.** `K.hollow(step=0.05)` left small teeth along the mouth; 0.045 doesn't.

### The arcade cabinet

`arcade.py` was remade on 29 December 2026. The first version was the cabinet on its own, with 42 parts; now it stands in a cut-out piece of the arcade. **The story:** a game costs one coin, so its characters have walked off the screen for a tea break. No hand work yet, so running it again is safe. It has 143 parts, and with `screws:[165,192,225,258]` no part is left out at any level. Nothing is static.

- **The cabinet** kept its outline (`SIDE`; every sloped panel is placed from it with `plane()`) and its own game, Nova Run. On the glass only the dotted outlines of the characters are left, with the trainee, who minds the shop, and a card: *Theepauze, zo terug* (tea break, back soon). The high score is OMA's (granny's).
- **In front** a rope ladder comes down from the screen, with a 2 and a 4 from the score still on it. The coin that they earned is the tea table. Round it sit two invaders and Snelle Henk, who came over from the racing game in his pit stop overalls and knows all about breaks. The hero of the game has its feet in a tub. Two asteroids play rock, paper, scissors (STEEN, STEEN), and the explosion does yoga. It was the mice's coin: one hangs on the joystick, one jumps on the buttons, one stands on the stool with a megaphone (MIJN MUNT!).
- **On the left** the queue (WACHTTIJD VANAF HIER: 2 KOPJES THEE). Granny is first in line, since 1982, and holds all the high scores. Behind her is a piece of the building with a neon sign and the rules of the house.
- **On the right** a gumball machine with a duck in charge, an invader with a coin on a string and what it won with it, one in a deckchair, the nought of the score with its straw, and the bullets, who use the popcorn as a ball pit.
- **At the back** the reason that the screen stands still: three sockets, SPEL, THEE and LICHT, and SPEL is empty. The engineer's sign says 1. UIT, 2. AAN (off, on). There's a green door (NIVEAU 2), the hall of fame, dust bunnies, and a poster: VERMIST, EINDBAAS, LAATST GEZIEN: NOOIT (missing: final boss, last seen: never).
- **Inside** a mouse winds the stars past by hand, with the understudy asleep behind it. A frog says PIEUW into a microphone and a pig does BOEM. The score is kept on an abacus, a magpie sits on the takings, and two moths have booked a week in the light box.
- **In the soil** the woodlice play pinball, and are the ball. There's a queue (VOLGENDE BAL), and first aid for who has been. Behind them somebody bathes in all the coins that ever rolled under a machine (NIET DUIKEN), and two trilobites play the first game there ever was. On the left the earthworm holds the earth wire.
- **In the deepest room**, level 99, the final boss has been waiting with a cake. It knits. Its round of the floor has worn a track in it.
- **Underneath** it says HIER ZITTEN GEEN SCHROEVEN (no screws here), between twenty screws.
- **How it comes apart:** what stands on something hides a screw under it: people, then furniture, carpet, boards, soil. The front of the cabinet is still a chain of covers: the coin plates hide the coin door's screws, the door the front panel's, the glass the bezel's, the bezel those of the roll of stars, and the joystick and the buttons the control panel's. The sides and the back hide the frame's, the game board its bulkhead's.
- **The look:** `look:'arcade'`, a dim games hall where the marquee, the screen and the neon glow. The palettes repaint the cabinet and the wall, the marquee, the carpet, the stool, the boards and the soil.

What it taught:

- **An old model can go into a new world in its own units.** `cpart()`, `cdeco()`, `cscr()` and `canchor()` put everything that was there through one matrix. Only what depends on real sizes needs another look: a cover has to stay 0.125 thick and screws 0.52 apart after scaling, so at 0.9 the plates had to become thicker.
- **A row of boxes isn't a pixel character.** Every box gets its own rounded edges, and it looks like a stack of planks. `sprite()` makes one body of all the pixels, so only the outline is rounded, and with fewer triangles.
- **A ray has to leave from inside its cover.** The cover's near face must lie less than 0.012 from the screw. A floor that hung 0.018 above the carpet, or a rope's length of air between the ladder and who hangs on it, and the hidden screw is gone.
- **One big thing in the middle needs a second one beside it.** Next to the jukebox the cabinet looked lonely, with everything else knee-high. The wall with the neon sign was enough.

*For the kit:* `sprite()` and `alien()` (a pixel character with eyes, arms, legs or a seat), `louse()` and `rolled()` (the same woodlouse as a ball), `cup()` and `steam()`, all in `arcade.py`.

### The space shuttle

`shuttle.py` takes the place of the 3D view's rocket: the whole launch stack in flight, with the shuttle *Horizon* on a big orange tank between two boosters. Our own ship, a bit chunkier than the real ones so that screws fit on it. No hand work yet, so running it again is safe. It has 122 parts, and with `screws:[140,170,200,230]` a level has 138, 168, 198 and 228 screws, with every part kept. Nothing is static: it floats, and there are screws all the way round, underneath too.

- **The orbiter:** a round-topped hull from one function (`hull(u, t)`), so every panel, tile and stripe follows it. Heat tiles on the belly, grey leading edges, a cockpit window, thrusters, flags and lettering; wings with elevons, a tail with two rudders, three engines.
- **Inside it:** two astronauts at an instrument panel, with lockers under their floor; under the four payload doors a space telescope with solar panels, a robot arm and an airlock with a hatch; behind the aft panels the engine room with its turbopumps; the nose wheel behind the nose.
- **The tank and the boosters:** foam panels over a hydrogen and an oxygen tank with a ring between them; each booster is a stack of four casings over its fuel, with a nozzle, a skirt and a nose.
- **How it comes apart:** the boosters block the tank, and the tank blocks the orbiter's belly. The top and the sides of the orbiter are free from the start. No screw on the tank or the boosters points at the orbiter, so nothing waits for each other.
- **The look:** `look:'orbit'`, stars with the curve of the earth below.

What it taught: a skin 0.16 thick on a tapering hull covers a hidden screw only just, so ribs under it need the hull's real shape. And whatever stands under a door (the arm, the telescope) needs 0.15 to the door on every side of its screw, so leave more room in a bay than looks right.

### The harbour crane

`harbourcrane.py` takes the place of the 3D view's harbour crane: a slice of harbour in which a ship-to-shore crane unloads a small ship, the *Zwaluw*. No hand work yet, so running it again is safe. It has 129 parts, and with `screws:[140,175,210,240]` a level has 138, 174, 210 and 240 screws, with every part kept. Here too nothing is static: the quay, the water and the sea bed come apart as well, so the bottom has about 25 screws.

- **The crane:** rails, bogies, sill beams, legs, portal beams with walkways, twin girders and a boom, a mast with stays, a cable reel, stairs and ladders, floodlights; a trolley with a spreader and a container on its ropes, and an operator in a glass cab.
- **The ship:** containers on the foredeck, two hatches with more containers in the hold, a wheelhouse with a captain and a helm under its roof, a funnel, a lifeboat, mooring ropes.
- **On the quay:** stacks of containers, a lorry, a forklift with a crate, a signalman, tyres to moor against, gulls.
- **To find inside:** the winches in the machinery house, the hold, the captain, and rubber ducks in the container on the lorry (BADEEND).
- **How it comes apart:** from the top down and from the outside in. What stands on something hides its screws, so crane, rails, deck and quay blocks go in that order, and ship, water, sea bed.
- **The look:** `look:'harbour'`, a hazy late afternoon with the other side of the harbour on the horizon.

What it taught: a model on a base gets its 360 degrees by making the base part of the puzzle. Without a static ground, the underside can have screws. To avoid deadlocks, fix one rule for where screws may point before placing any (here: up, outwards, or down where nothing is below, and to the left between the legs), and write it at the top of the script. Too many anchors (`force`) push the visible screws out of the cap: one per part is enough, and force a few screws on the sides and the bottom instead.

### The windmill

`mill.py` takes the place of the 3D view's windmill: a Dutch corn mill, *De Ekster* (the magpie, 1783), on a slice of polder. No hand work yet, so running it again is safe. It has 130 parts, and with `screws:[140,175,210,240]` no part is left out at any level. Nothing is static: turf, clay and ditch come apart too, with 12 screws underneath.

- **The mill:** a base of separate bricks, a gallery on braces, an eight-sided thatched body, a cap that turns on rollers, four sails with cloths, laths and wind boards, a hub with a star, a carved board with the name, and a tail pole with a winch.
- **On the ground:** tulip beds, a bicycle, a cart and a boat with sacks, sheep, a pollard willow, reeds, ducks, and a magpie on the fence.
- **To find inside:** the brake wheel and the wallower that turn the great spur wheel, the millstones with their hopper, sacks, the miller, a cat, and an owl up in the cap.
- **How it comes apart:** sails and cap first, then the thatch, then the works floor by floor, then the gallery and the bricks, and the ground last. The thatch hides the screws of the frame, the bricks those of the ground floor.
- **The look:** `look:'polder'`, a wide Dutch sky with mills and trees on the horizon.

What it taught: straw and bricks don't need textures. `thatch` lays overlapping courses with a ragged edge, `slates` lays separate bricks and shingles with a little lean and colour difference, and baked shading does the rest.

### The water tower

`watertower.py` takes the place of the 3D view's water tower: a wooden tank on steel legs beside a desert railway, *Silver Creek*, where steam engines stopped for water. No hand work yet, so running it again is safe. It has 113 parts, and with `screws:[140,175,210,240]` no part is left out at any level. Nothing is static: sand, clay and rock come apart too, with 8 screws underneath.

- **The tower:** concrete footings, riveted legs that lean in, lattice girders with crossed rods, a riser pipe with a valve wheel, a ladder with a cage, a platform with a railing, a tank of staves in iron bands, a curved sign, a shingled roof and a weather vane with a little steam engine.
- **Around it:** a spout that swings over the track, a handcar, a stationmaster with a red flag, a saddled horse at a trough, cacti, barrels, a tumbleweed.
- **To find inside:** somebody having a swim in the drinking water, with goldfish; a petrol engine, a pump and a tool chest in the pump house; the water main under the sand; and the bones of a dinosaur in the clay.
- **How it comes apart:** from the top down: roof, rafters, swimmer, water, tank, platform, legs, footings, sand, clay, rock. The bands hide the staves' screws, the girders the legs'. The pump house has no screws towards the tower, so the two never hold each other.
- **The look:** `look:'desert'`, a warm evening with table mountains on the horizon.

What it taught:

- **A cover needs room at an angle too.** The screw under the pump house's ridge failed because the ridge ended just past it: the line out of a sloping roof leaves the cover at its end, not at its top. Make covers on slopes half a unit wide on each side.
- **Two crossing beams at the same height** make faces that coincide, and those confuse the inside test (`unscrew:why` then names a part far above the screw). Shift one by 0.002.
- **Loose stones** cost a fifth of the file as flat-shaded lumps. Smooth, and without their undersides, twice as many take half the space.
- **Bent lettering** has to be welded first, or some letters end up inside out and look dark. `bend` does that.

### The castle

`castle.py` takes the place of the 3D view's castle: *Drakenstein*, a small medieval castle on a crag in its moat. No hand work yet, so running it again is safe. It has 136 parts, and with `screws:[145,175,210,240]` no part is left out at any level. Nothing is static: rock, moat and bank come apart too, with 12 screws underneath.

- **The castle:** a drawbridge on chains, a gatehouse with two turrets, a portcullis and a coat of arms, three round towers (one with a timber room on top), curtain walls, a square keep and a great hall, stone by stone.
- **Around it:** a knight on horseback on the bridge, a striped tent, an oak, swans, water lilies and reeds; a smithy, a stable and a well in the courtyard.
- **To find inside:** a kitchen and a four-poster bed in the keep, with a ghost in its attic; the king and queen at table in the hall; an armoury, a prisoner and a wizard in the towers; the winch of the portcullis; and in a cave under the courtyard the dragon, asleep on its gold.
- **How it comes apart:** roofs first, then towers, hall and keep from the top down, then the courtyard, the dragon and its treasure, and the crag last. Walls only point outwards. The keep and the hall face the gate across the yard, so they wait for it.
- **The look:** `look:'valley'`, a misty morning between wooded hills.

What it taught:

- **Stones are expensive.** At first the file was 8 MB with 150,000 triangles. Bigger stones and roof tiles, no bevels on small repeated blocks, and fewer coins and chain links brought it to 6.2 MB and 132,000, still over the aim. From the game's distance it looks the same, so choose the size of the stones first.
- **Join the decorations.** Details with the same material on the same part each cost a draw call. `B.join()`, called before the bake, merges them. The castle still has 539 meshes, the most of all.

### The steam train

`steamtrain.py` takes the place of the 3D view's steam train: the *Edelweiss*, number 27, a small mountain engine with a tender (*Alpenbahn*) and a first-class carriage (*Gletscher Express*), on a stone viaduct in the Alps. No hand work yet, so running it again is safe. It has 110 parts, and with `screws:[145,175,210,240]` no part is left out at any level (expert stops at about 185 screws: that's all there is room for). Nothing is static: track, viaduct, rock and stream come apart too, with 8 screws underneath.

- **The train:** driving wheels with rods and cylinders, a boiler in brass bands with a dome and a sand box, a smokebox with a door and a cloud of steam, a cab, a tender heaped with coal, and a carriage with a raised roof.
- **Around it:** a viaduct of three arches over a stream, rocks with snow, firs, a signal, a chamois and somebody fishing.
- **To find inside:** the fire tubes, a burning firebox, the driver and the fireman; the water under the coal; four travellers among velvet seats; and a bear asleep in a cave under the line.
- **How it comes apart:** the train from its roofs down to its frames and wheels, then track, deck, arches, piers and rock. Nothing points from one vehicle to the next.
- **The look:** `look:'alps'`, a clear day with snowy mountains.

What it taught:

- **Floors hide the frames' screws, so they must be thick.** At 0.084 they left those screws neither free nor covered. The floors now have a skirt of 0.14 deep that reaches down to the frame, which looks like a proper sole bar too.
- **No screws at a joint.** An anchor under the seam between two arches is covered by two parts at once, and screws on either side of a seam crowd each other. Keep them 0.26 or more from the end of a piece.
- **Lettering needs a straight plate.** The name on the curved splasher couldn't be read; on a flat plate in front of it, it can.

### The cottage

`cottage.py` takes the place of the 3D view's cottage: the house of Little Red Riding Hood's grandmother, in a clearing in the woods. No hand work yet, so running it again is safe. It has 136 parts, and with `screws:[150,180,210,240]` no part is left out at any level. Nothing is static: garden and soil come apart too, with 9 screws underneath.

- **The cottage:** stone walls, a thatched roof that curls over the bedroom windows, a chimney, a round-topped door and windows with shutters and flower boxes.
- **Around it:** Little Red Riding Hood at the rose arch, vegetables with a scarecrow, a tea table under a blossom tree, a greenhouse, a well, beehives, a washing line, a dog in its kennel, and the woodcutter at his block.
- **To find inside:** a kitchen and a parlour; upstairs the wolf in Granny's bed, and Granny in the wardrobe; a cellar full of jam; and rabbits and a mole in their burrows.
- **How it comes apart:** the thatch first, then the bedroom, the walls, the rooms downstairs, the cellar, and the soil last. Nothing in the garden points at the house.
- **The look:** `look:'woodland'`, misty firs. The palettes are honey stone, grey stone with blue, a white house in autumn, and brick with purple.

What it taught:

- **Give whatever hides a screw 0.16 on every side of it.** Nearly every part that went missing stood on a screw it covered only in part. Legs, wheels and pots are thinner than that, so they get a wider collision box.
- **Look out for ceilings.** A screw on top of a cupboard needs 0.13 of air up to the floor above.

### The villa

`villa.py` takes the place of the 3D view's villa: a white modern house above the sea, whose owner used to be a secret agent. No hand work yet, so running it again is safe. It has 121 parts, and with `screws:[130,160,190,220]` no part is left out at any level (one screw under each number: that's all there is room for). Nothing is static: terraces, pool and rock come apart too, with 9 screws underneath.

- **The villa:** a glass ground floor, a box of wooden boards on top that sticks out over the terrace on two steel columns, solar panels, and a roof terrace with a hot tub.
- **Around it:** a pool with a glass wall, a swimmer and a flamingo; loungers, a fire pit, palms, a lemon tree, a dog, a barbecue, a robot mower, and a scooter on the drive.
- **To find inside:** somebody at the grand piano and a cook in the open kitchen; a bath full of foam and a wardrobe of dinner jackets upstairs; a red roadster in the garage; and in a sea cave under the living room a yellow submarine, a diver, a control desk and a crate of gold.
- **How it comes apart:** the roof, upstairs, the floor slab, downstairs, the terraces, the cave, and the rock last. Glass and walls only point outwards.
- **The look:** `look:'riviera'`, late sun over the sea. The palettes are white with teal, terracotta, white with blue, and dark grey with yellow.

What it taught:

- **Glass shows the rooms from the start.** `alpha` in a material makes it see-through: you see furniture and people before you unscrew anything. A screw can't sit on thin air, so every pane has a steel plate for each screw.
- **Modern is light.** Smooth walls instead of stones and thatch: 96,000 triangles and 3.9 MB, the lightest of the big models.
- **Water is a part like any other.** It hides the screws of the pool floor, and whoever floats in it hides the screws of the water.

### The fire engine

`fireengine.py` takes the place of the 3D view's fire engine: a Dutch ladder truck, number 112, that has come out for a cat in a tree. No hand work yet, so running it again is safe. It has 117 parts, and with `screws:[145,170,200,230]` no part is left out at any level; expert has about 200 screws. Nothing is static: the road, the soil and the sewer come apart too, with screws underneath.

- **The truck:** a red cab with see-through windows, roller shutters, blue lights, outriggers on their pads, and a ladder on a turntable that reaches into the tree, with a firefighter in the cage and the cat just out of reach.
- **Around it:** a hydrant with its hose, a bench, an ice cream, a bicycle, and neighbours who came to look.
- **To find inside:** the driver, a colleague and a Dalmatian in the cab, with the diesel under its floor; behind every shutter a locker full of gear, one with a cat asleep on the hoses and one with tins of cat food; the water tank, pump and hose reel; and a crocodile in the sewer.
- **How it comes apart:** the ladder, turntable and roofs come off upwards; doors, shutters, wheels and what's in the lockers come off sideways; the road, the sewer and the bedrock go last.
- **The look:** `look:'city'`, a clear morning in town. The palettes are red, yellow, lime with a tree in blossom, and blue.

What it taught:

- **A collision shape must be one closed shape without overlaps where it covers a screw.** The rays count how often they go in and out. A wheel made of two overlapping cylinders came out as "outside" in the middle, so its screw underneath wasn't hidden. One prism with a flat foot fixed it.
- **A ladder needs only a few parts.** Rungs, rails and trusses are decoration on one part per section; the screws go on small plates.

### The canal houses

`canalhouse.py` takes the place of the 3D view's canal house: three narrow houses on an Amsterdam canal, on moving day. A piano hangs from the hoisting beam, because it doesn't go up the stairs. No hand work yet, so running it again is safe. It has 124 parts, and with `screws:[160,185,215,240]` no part is left out at any level; expert has about 215 screws. Nothing is static.

- **The houses:** a stepped gable, a neck gable and a bell gable, brick by brick, with sash windows you can look through, stoops, painted adverts on the side walls and gardens behind.
- **On the quay and the water:** the movers pulling the rope, a tourist, a heron, an elm, a removal barge with a wardrobe and an armchair, a swan with her young, and bicycles and a pike under water.
- **To find inside:** on the left a cheese shop, a painter with a model who wears a pearl earring, and cheese ripening under the roof; in the middle boxes, a sofa, a cat in a box, and somebody waiting for the piano; on the right a kitchen with pancakes, a bath in use, and somebody reading in bed. In the soil the wooden piles, and rats with a piece of cheese.
- **How it comes apart:** fronts come off towards the canal, backs towards the garden; indoors everything points up, so a house empties from the roof down. The middle roof goes first, because the walls between the houses have their screws under it.
- **The look:** `look:'canal'`, the other side of the canal in soft light. The palettes are red and brown brick, yellow with grey, white with red in autumn, and blue with orange and blossom.

What it taught:

- **Something that stands on a screw may float at most 0.012 above its host.** Every room stood 0.014 up, which left the screws under the furniture neither free nor covered, and the plinths under all three houses were left out. 0.007 is a good distance: it covers, and nothing flickers.
- **Bricks are cheap when they're flat.** Five faces per brick, no bevel and no back, and larger bricks at the back of the house than at the front.
- **`pillow()` takes its place from `center` only;** its frame just turns it. Two cushions sat at the origin, and one stuck out of the underside: always look at a new model from below.
- **Lettering takes the colour of its sign into account.** Gold letters vanished on a yellow sign in one of the palettes: look at the text in every palette.

### The camper van

`camper.py` takes the place of the 3D view's camper van: an old Dutch van, KR-19-67, on campsite *De Kraai* by a mountain lake. No hand work yet, so running it again is safe. It has 96 parts, and with `screws:[140,155,170,180]` no part is left out at any level; expert has about 180 screws. Nothing is static: the meadow, the soil and the lake bed come apart too, with screws underneath.

- **The van:** two colours with a chrome line, whitewall tyres, a V-shaped nose with the spare wheel on it, windows you can look through, an open side door with a step, a luggage rack, and a pop-up roof with striped canvas, a solar panel and a crow.
- **Around it:** Mum at breakfast under the awning, a guitar on a chair, Dad at the campfire, a girl with a marshmallow, a dog, a tent with somebody's feet sticking out, a canoe, a boy fishing from the jetty, a duck with her young, and a fox behind the van that has just taken the sausages.
- **To find inside:** Granny with coffee at a game of draughts, a small kitchen, the bed with a cat on it, a child with a torch in the bed under the roof, and the boxer engine under the bed. In the soil a badger is camping too, with a lantern and worms on a stick.
- **How it comes apart:** from the top down: solar panel, lid, canvas and bed, then the roof; the panels, doors and wheels come off outwards, to their own side; what's indoors comes off upwards, then the floor, the chassis, and the ground last. Nothing on the pitch has a screw that points at the van.
- **The look:** `look:'lakeside'`, low sun over the water. The palettes are the teal from Blender, red, mustard in autumn, and blue with pink.

What it taught:

- **Bodywork is a surface with a thickness.** The van's panels come from one function that says where the outside is at each length and height, so doors, windows and the nose line up by themselves (`strip`, `ringed`). Their collision shapes are plain boxes at the screws.
- **A screw on a curved panel needs a flat patch.** The box's outer face has to match the visible surface at the screw, not on average over the panel.

### The kitchen

`kitchen.py` takes the place of the 3D view's kitchen: a corner of a house with a large cooking island (*kookeiland*) in the middle, and a cellar under the floor. No hand work yet, so running it again is safe. It has 114 parts, and with `screws:[150,175,205,235]` no part is left out at any level; expert has about 225 screws. Nothing is static.

- **The cooking island:** a marble top in two slabs over cupboards, with a bookshelf, slats and a wine rack on the side of the stools; a range with a soup pan and a pan in flames; a chopping board, fruit, a cook book, bread, a cake and wine; and over it a brass rack with copper pans, ladles, lamps and herbs. The cook stands behind it, a girl watches from a stool.
- **Around it:** a run of cupboards with a sink, a toaster and a mixer under glazed wall cupboards; ovens with a chicken in them; an open fridge with a cat that got the fish; a dresser full of porcelain, an espresso machine, a pantry; Grandma peeling potatoes, Granddad behind his newspaper, Dad with a pie, a baby drumming on the pans, and a mouse riding the robot hoover. Outside: brick, a flower box, a nesting box and a climbing rose.
- **To find below:** a wine cellar, and next to it the kitchen of the mice, with a cooking island of cotton reels.
- **How it comes apart:** what stands on something goes before it, so the island empties from the rack down: pans and food, the range, the marble, the cupboards, the plinth, the floor, the cellar.
- **The look:** `look:'home'`, a light wall with the sun through a window. The palettes are sage green with a red fridge, dark blue with orange, terracotta with mint, and yellow with a black and white floor.

What it taught:

- **Put the subject in the middle and keep the view to it clear.** The first rack hung so full of pans that you couldn't see the cook. The pans moved to the ends and the rack went up.
- **Shelves above each other: put their screws side by side.** Shelves 0.41 apart crowd each other when every label sits in the middle, and jars get lost at some levels. Labels that take turns left and right fix it.
- **A part that carries two others needs no screw of its own in between.** The range had one between the pans, half under one of them, which counts as neither free nor covered. `thing(..., at=False)` leaves it out.

### The wind turbine

`windturbine.py` takes the place of the 3D view's wind turbine: W07, a turbine in the North Sea, with the water cut open like an aquarium. No hand work yet, so running it again is safe. It has 109 parts, and with `screws:[155,180,205,230]` no part is left out at any level; expert has about 195 screws. Nothing is static.

- **The turbine:** three blades, each a spar with ribs inside four shells; a hub with pitch motors under a spinner; a nacelle lettered WIND KRACHT 12, with a hatch, a wind vane and a hoist deck on top; a tower of three rings on a yellow foundation, with a platform, a small crane and a door.
- **Around it:** the crew boat *Zeebenen* with a skipper, a deckhand and a dog; Don Quixote in a rowing boat, lance ready, with Sancho at the oars; a buoy with a seal on it; a technician taking a picture of himself while a gull goes for his sandwich.
- **To find inside:** a main bearing, a gearbox, a generator and an engineer in the nacelle; switchgear, a service lift and a hammock in the tower; a mermaid with a book in the foundation. Under water a wreck in two halves, a treasure chest, an octopus posing for a diver with a camera, an anchor, a crab and a porpoise.
- **How it comes apart:** the spinner first, then the blades and the hub; the nacelle's skin comes off outwards and upwards; then what's inside from the top down, the tower ring by ring, the platform, the foundation, the water, and the sea bed last.
- **The look:** `look:'offshore'`, a clear day with the rest of the wind farm on the horizon. The palettes are yellow with an orange boat, red with a blue one in a green sea, blue with a yellow one in tropical water, and orange with a green one in a grey sea.

What it taught:

- **A narrow tower crowds quickly.** Within a radius of 0.5, the screws of a floor, of what stands on it and of the wall round it are all closer than 0.42. Give each wall its own heights and angles, away from the tallest thing inside.
- **A flag has its own colours.** It borrowed the red and blue of other things and turned into another country's with every palette. Things that must keep their colour need a material no palette mentions.

### The pagoda

`pagoda.py` takes the place of the 3D view's pagoda: a Japanese pagoda of five storeys in a temple garden. No hand work yet, so running it again is safe. It has 114 parts, and with `screws:[150,180,205,230]` no part is left out at any level; expert has about 228 screws. Nothing is static.

- **The pagoda:** every storey is a floor with a balustrade, four walls with columns, brackets, doors and paper screens, and the four sides of a roof with round tiles, rafters, gilded edges and wind bells. On top the spire: a bowl, nine rings and a jewel.
- **Around it:** a torii with a straw rope, a pond with koi and water lilies, a red bridge with a lady under a parasol, an island with a crane, stone lanterns, raked gravel with a monk at work, a cherry tree, a trained pine, bamboo, a fox shrine, a tea lady with a bench under a red umbrella, a tanuki, a tourist, a child feeding the fish, and a ninja on the third roof.
- **To find inside:** from the bottom up a great Buddha with an altar and a drum, a tea ceremony, a calligrapher with his scrolls, a monk who overslept with a cat beside him, and the bell. In a cave under the garden a dragon, asleep beside its pearl.
- **How it comes apart:** from the spire down. A roof hides its anchors under the floor above, a floor waits for what stands on it, and that waits for the floor above it. Walls and balustrades come off outwards.
- **The look:** `look:'temple'`, a pink evening with a snowy mountain. The palettes are the four seasons: vermilion with blossom, dark wood under green copper in autumn, all gold in summer, and dark red under snow.

What it taught:

- **One function for a whole roof.** `roof_z(k, x, r)` gives the height of roof k anywhere, and the slabs, tiles, rafters, ridges, bells and screws all ask it. So the curve and the turned-up corners fit everywhere, and a roof can be made wider or flatter with one number.
- **What covers an anchor has to be 0.14 thick there.** The rays start 0.012 above the surface and look again from 0.125. The roofs are 0.05 thick, so each got a ledge under the floor above, where its hidden screw sits, and the floors are 0.18.
- **Give a screw room from the slope below it.** Its rays also start 0.15 lower, and there a roof that begins at the floor's edge already counts as a cover. The roofs start to slope a little inside the floor's edge.
- **Seasons are palettes.** Snow is white grass, white tiles and white blossom: no extra parts needed.

### The layer cake

`cake.py` takes the place of the 3D view's layer cake: a wedding cake of four tiers on a marble worktop, still being built by bakers as big as your finger. No hand work yet, so running it again is safe. It has 132 parts, and with `screws:[150,180,205,230]` no part is left out at any level; expert has 228 screws. Nothing is static.

- **The cake:** vanilla with raspberry, chocolate, red velvet and lemon, each tier with sponge in layers, icing in panels, a glaze that drips, and piped shells, swags, dots or pearls. Pillars with a chocolate fountain between them carry the top half, with the bride and groom under an arch of roses. One slice is out already, so you can see the layers.
- **Around it:** a scaffold of breadsticks and wafers, a crane made of a candy cane with a strawberry on its hook, a ladder of pretzel sticks, the foreman with his drawing, two bakers carrying a macaron, a sign *TAART IN UITVOERING*, a sledge on a heap of sugar, a line of ants, and a cup of cocoa with somebody afloat on a marshmallow.
- **To find inside:** somebody in the lowest tier who is waiting to jump out, a mouse asleep in the chocolate one, the ring in the red one. In the drawers the night shift sleeps in matchboxes, next to the tools and the stores.
- **How it comes apart:** from the top down, tier by tier: what stands on a lid, the lid, the icing (outwards), the sponge, the plate. The worktop, the drawers and the plinth go last.
- **The look:** `look:'patisserie'`, a pastry shop with striped wallpaper and a shelf of cakes and jars. The palettes are cream and pink with raspberry on a mint cupboard, pistachio with chocolate, blue with lemon, and chocolate with orange.

What it taught:

- **Too many hidden screws leave the outside bare.** The cap keeps hidden screws and removes visible ones first. With an anchor under everything that stood on the worktop, 116 of the 180 screws on normal were out of sight, and the underside had none at all. Give an anchor only to what has to wait (about 75 here), and count the screws per side at *every* difficulty, not only expert.
- **Take seams from one list.** Icing, sponge and lid are each cut at their own angles, and `spot()` picks the angle for a screw that lies furthest from the seams of what covers it.
- **Small round things cost the most triangles.** Drips with one skin, and fewer rings in rosettes and roses, save thousands without a visible difference.

### The robot dog

`robotdog.py` takes the place of the 3D view's robot dog: a tin dog as high as a house that gives a paw in somebody's front garden. It's a Trojan dog: the cats of the street built it, and they're inside. No hand work yet, so running it again is safe. It has 126 parts, and with `screws:[150,180,205,230]` no part is left out at any level; hard and expert both have about 200 screws, because that's all there is room for. Nothing is static.

- **The dog:** riveted panels over ribs, legs with cogs and pistons, a tail in joints, a collar with a name tag, a head with a glass dome, and eyes in which the screw is the iris. One ear listens, the other has dozed off.
- **Around it:** the kennel of FIKKIE, a real dog who is in love; a postman with his hands up; a letterbox, a hydrant, a bowl, a bone and a ball; a cat on a stepladder who is still painting, and a mechanic with a toolbox. Behind the dog a gnome, a lawnmower and somebody asleep in a deckchair.
- **To find inside:** a mouse running in a wheel beside the boiler, with a stoker and the lever for the tail; two cats at cards, one asleep in a basket, tins of food; and the captain in the dome. A lookout sits in the crow's nest and one more cat climbs the rope ladder. Under the lawn the room where they thought of it, with a drawing of *PLAN B* and a model; what the real dog buried; and a mole with its jars of worms.
- **How it comes apart:** the outside in any order you like: leg covers, legs, panels and the head from the dome down. Then the crew, the ribs, the deck, the lawn, and the soil last.
- **The look:** `look:'suburb'`, a street of houses with red roofs behind a hedge. The palettes are orange with a teal collar, mint with a red one, steel blue with a yellow one, and pink with a purple one.

What it taught:

- **A body on legs can lock itself to the ground.** The lawn's hidden screws wait for the paws, and a belly screw that points down waits for the lawn. So the belly's screws sit far enough up its sides (52° from straight down) to aim past the edge of the lawn, the legs point outwards, and nothing with a screw on top stands under the body.
- **A screw can be part of the face.** The eyes are dark discs with one screw in the middle: the iris. They look good with the screw in and still make sense without it.
- **A glass dome needs a hollow collision shape.** As a solid one it swallows the screws of who sits in it.
- **A burrow much wider than it is high needs `hollow(..., even=True)`.** Without it the mouth gets a toothed edge. It's off by default, so the older models stay the same when they're built again.
- **Look at burrows and undersides from close by.** The thorns on the rims didn't show from the starting view.

### The robot

`robot.py` takes the place of the 3D view's robot: a tin giant in its inventor's workshop, switched on this morning and in love by noon. No hand work yet, so running it again is safe. It has 107 parts, and with `screws:[150,180,205,230]` no part is left out at any level; hard and expert come to about 190 screws, because that's all there is room for. Nothing is static.

- **The robot:** riveted plates, bellows for sleeves, a round-cornered door that stands open, hearts in its eyes, a butterfly on one finger and a bunch of flowers in the other hand, for a small samovar on one wheel.
- **Around it:** a blackboard with 1 + 1 = ♥, the first head on a pedestal with a parrot in a captain's cap on it, and a box of spare hands.
- **To find inside:** a bell jar of butterflies in its belly, a stove and the works, and above them the heart, a gramophone for its voice and the bellows. In the head a typewriter, on which it's writing a letter, and drawers of index cards. In the cellar the earlier models, one of them retired in an armchair with a pipe, and mice who are building a robot of cheese.
- **How it comes apart:** the outside in any order you like: arms, plates, legs, the head from the top down. Then the works, from the top down, and the boards and the cellar last.
- **The look:** `look:'workshop'`, a brick workshop with tall windows. The palettes are petrol and cream with a red bow tie, tomato red with a teal one, mustard with a blue one, and lilac with a mint one.

What it taught:

- **A soft sleeve needs a straight box.** Bellows and hollow cuffs look right with one shape and hold screws with another: give the part a plain closed proxy and only decorate with the folds.
- **A hidden screw under a small figure goes to the back.** In the middle it's within 0.42 of the screw on the front of what the figure stands on, and one of the two is lost.
- **Boards have a back.** A blackboard and a cupboard are seen from behind as often as from the front: hang something there.

### The giraffe

`giraffe.py` takes the place of the 3D view's giraffe: surgery on the savanna, and the first patient has a sore throat. The X-ray shows why: there's a frog in it. No hand work yet, so running it again is safe. It has 95 parts, and with `screws:[150,175,195,215]` no part is left out at any level; hard and expert both have about 170 screws, all there is room for. Nothing is static.

- **The giraffe:** a coat in panels with the spots of a real one, a scarf that a sheep is still knitting from its own wool, one leg warmer and a plaster on its knee.
- **Around it:** the vet on a very tall ladder, a nurse with a spoon and a jar of honey, a zebra with red spots, a hippo in a tub with a thermometer, and a log for a waiting room, with a meerkat, a snake in a knot and a flamingo with its leg in plaster. A calf with a paper crown, an umbrella acacia with a height gauge, a termite mound.
- **To find inside:** seven vertebrae in the neck, as many as you have, and a backbone with ribs; the heart, the lungs, and a stomach with a safari hat among the leaves. In the ground meerkats playing doctor, an aardvark asleep beside its alarm clock, and the fossil of the ancestor from before the neck.
- **How it comes apart:** the visitors and the coat in any order you like, but the thighs hold the flanks, the scarf holds the top of the neck and the cheeks hold the skull. Then the skeleton and what's in it, and the plain and the soil last.
- **The look:** `look:'savanna'`, a plain with umbrella trees and a mountain with snow on it. The palettes are straw with a red scarf, cream and chestnut with a blue one after the rains, gold and dark brown with a purple one on red earth, and lilac spots with a yellow one.

What it taught:

- **A bent line can carry a whole animal.** `Limb` in the kit is the surface round a neck or a leg: panels, spots, mane and screws all take their place from it, so changing the bend moves everything along.
- **Spots are cells, not circles.** `cells()` divides the coat between seed points, and `spots()` lays the pieces over the curve. Circles look like a ladybird.
- **Put the seams of the skin where the bones meet.** With a seam in the middle of a vertebra, two panels each covered half of its screw, and it was lost.
- **A part that is dropped without a reason is a crowded screw.** `unscrew:why` tests a slot against the slots it lists, but two vertebrae with one screw each still went missing in half the levels: the frog's screw was just within 0.52 of theirs, nearly in the same plane. The order in which `finalize()` picks parts decides who loses. Moving the frog 0.055 to the side solved it. Look at parts with only one screw first.

### The burger

`burger.py` takes the place of the 3D view's burger: a double cheeseburger on a picnic rug, in the hands of ants. No hand work yet, so running it again is safe. It has 120 parts, and with `screws:[150,180,205,230]` no part is left out at any level; expert has about 210 screws, all there is room for. Nothing is static.

- **The burger:** a board, a bun in greaseproof paper, lettuce, two patties with cheese that melts over the edge, tomato, onion and pickles, bacon, toast, and a sesame bun with an olive on a stick, where the first ant at the top has planted the flag ("VAN ONS", ours).
- **Around it:** an ant on a rope halfway down the bun, a snail as the getaway car (number plate SL-4K, the loot tied on), ants running off with a slice of tomato, a foreman, one fishing in the sauce, a field guide with a critic on it, fries with a lookout, and a cola with a deckchair under a cocktail parasol on the lid.
- **To find inside:** a mine in the lower patty, with props of matchsticks and a tub on rails; a safe in the upper one, with somebody who knows about safes; a banquet on a cracker under the bun. In the ground a nest with the plan of the robbery, a larder, the queen with the next generation, and the evening concert.
- **How it comes apart:** the burger goes from the top down, layer by layer: a layer's hidden screws are under the next one. What stands on the rug goes in any order, then the rug, the lawn and the soil.
- **The look:** `look:'picnic'`, a park on a summer afternoon. The palettes are the classic on red gingham, a black bun on blue, a pink one with red cabbage on green, and rye with cheddar on yellow in autumn.

What it taught:

- **Round food is one outline, swept.** `sweep()` in the kit turns a cross-section between two angles, with a `warp` for the look only: buns, patties and domes in slices, with a clean collision shape.
- **Colour that changes across a surface belongs in the vertex colours.** `tint()` browns the top of the bun and the edge of the patty in every palette, because the game multiplies it with the material.
- **In a stack, plan the angles first.** A hidden screw needs one whole piece of the next layer over it, so the seams of the layers must not line up with the screws below. A table of seams and screw angles at the top of the script beats moving screws afterwards.

### The rover

`rover.py` takes the place of the 3D view's Mars rover: SPEURNEUS reports an empty planet, because the Martians would rather not be found. No hand work yet, so running it again is safe. It has 99 parts, and with `screws:[150,180,205,230]` no part is left out at any level; expert has about 185 screws, all there is room for. Nothing is static.

- **The rover:** six wheels with tread on rocker arms, panels in crumpled gold foil, a camera head that looks a bit sad, a dish, a generator with fins, a sundial and an arm with a drill. One wheel is in a clamp, and the aerial carries the washing.
- **Around it:** two stagehands hold a painted desert in front of the camera ("DECOR 7, LEEGTE", emptiness), and a sweeper wipes out the tracks. A rock with feet, a sign ("NIEMAND THUIS", nobody home), a letterbox, the little helicopter ZOEM and somebody with a net after it, a tent made of the landing parachute with a tailor beside it, and marshmallows over the generator.
- **To find inside:** batteries, a computer that wonders whether it's empty here ("LEEG?"), samples, one of them in flower, a gyroscope, a hen on her eggs, and a hitchhiker with coffee. In the ground four homes: a family watching the rover on television, a kitchen where the drill comes through the ceiling into the soup, a garage with a saucer, and a museum of things that fell from the sky, with a football and a garden gnome.
- **How it comes apart:** hubcap, wheel, rocker arm, side panel; the arm from the drill back to the shoulder; what stands on the deck, the deck, what's inside, the belly. The Martians go in any order, then the crust and the soil.
- **The look:** `look:'mars'`, a butterscotch sky over the rim of a crater, with a small sun and two moons. The palettes are gold foil on red with green Martians, blue foil on pale ochre with blue and orange ones, copper on dark red with pink and lilac ones, and silver on purple rock with yellow and mint ones.

What it taught:

- **Draw a vehicle straight, then turn it.** The rover is built driving to +x round the origin, and `settle()` puts everything in its place at the end, screws and collision shapes too. `W()` gives a spot next to it for what comes after.
- **Collision pieces inside one part must not overlap over a hidden screw.** The checks count how often a ray goes in and out. The dish's foot ran into the bowl, so its stand counted as uncovered and was dropped at every level; a foot 0.03 shorter solved it.
- **`frame_at()` only turns.** It has no place in it: put `Matrix.Translation(p) @` in front, or the thing ends up at the origin, out of sight inside the model.
- **A figure in a burrow needs something round in front for its screw**: a belly, an apron, a shield. Keep it under the mouth, or the face is gone.

### The lighthouse

`lighthouse.py` takes the place of the last code-built landmark: the night its lamp went out. No hand work yet, so running it again is safe. It has 117 parts, and with `screws:[150,175,198,215]` no part is left out at any level. Nothing is static.

- **The tower:** striped walls of separate stones, brass portholes, a door with stone round it, a gallery with a railing, a glass lantern room with a Fresnel lens under a dome, and a weather vane with a ship. The old bulb, which is sad about it, hangs from the hoist.
- **Who does something about it:** the keeper catches fireflies in a net for the jar in the lens, and the new bulb waits on a hand truck in the workshop. Moths with sunglasses and signs want the light back. Below, a ship full of bulbs has run aground and its skipper holds up a candle.
- **To find inside:** a bunk room with a radio, the workshop, and a kitchen lit by candles; in the house beside it somebody sleeps through it all. Under water a crab interviews candidates for the job: an anglerfish with its CV, a jellyfish and an electric eel. In the rock are smugglers with their barrels, two bats upside down, and at the back the reason for it all: a mouse has pulled out the plug, for its television and its Christmas tree.
- **How it comes apart:** dome, lens, gallery, then the walls ring by ring with a room in each; the roof of the house, then its walls; the ship, the water, what's on the sea bed, the sand. The caves go in any order, then the turf, the rock and the bed under it.
- **The look:** `look:'nightcoast'`, a clear night with a moon and stars, a sleeping village and another lighthouse that does work. The palettes are red and white with a dark blue ship, blue and white with a yellow one, black and white with brass, and green and white under a copper dome.

What it taught:

- **An anchor that points down over the land makes a knot.** The hoist's first anchor faced down, and the ray from a screw has no end: the turf far below was in its way, and the turf waited for the tower. Now a pulley covers an anchor that points sideways. `unscrew:why` finds these knots since then.
- **Somebody in a cave** is a `den()` in the kit: the screw in front in something round, at least 0.17 above the cave's floor, the hidden one at the back, and 0.55 between neighbours.

### The turtle

`turtle.py` takes the place of the last code-built animal, and with it of the whole old 3D view: the tortoise and the hare, the rematch. No hand work yet, so running it again is safe. It has 99 parts, and with `screws:[125,140,152,162]` no part is left out at any level. Nothing is static.

- **The tortoise** walks through the finish with number 1 on its side and the ribbon round its neck. Its shell is made of 25 scutes and rim plates, each with its growth rings and a star, over three ribs. Under it are four belly plates, two bridges, legs with scales and claws, and a tail.
- **To find inside:** its home. A reading chair, a stove, a bookcase of diaries, two dormice in bed, and on a table the answer to how it won: the hare's alarm clock, with the hare on its label.
- **Around it:** the hare asleep in a deck chair with number 2, beside a table with only a note (a clock and a question mark); a sloth that keeps the time, a hedgehog that takes the picture, a snail that comes third and one that rode along, ladybirds on toadstools, grandchildren with a sign, a lettuce for a prize and the score board.
- **Under the ground:** a mole takes bets (one mouse is rich now), two others dig a short cut in the wrong direction, the hare's family sleeps as well, and two worms run a race of their own.
- **How it comes apart:** the snail, the scutes, the ribs, the furniture, the floor; the legs from the hip down; the arch from the top. The belly plates point down and wait for the turf under them, and the turf waits for what stands on it.
- **The look:** `look:'derby'`, race day in the hills, with bunting, a white fence and the public behind it. The palettes are brown and yellow with red, green with orange and a grey hare, slate blue with violet and a white hare, and red-brown with teal.

What it taught:

- **Draw a dome's plates on a flat map.** `S()` turns a point on a disc into a place on the shell with its normal; the scutes are polygons on that disc, and `scute()` makes a closed slab of each, with joints of the same width everywhere.
- **Nothing may point up at a plate that points down.** The belly plates wait for the ground, so the ground's own anchors under the soil's turf had to move out from below them.
- **`flowing()`** in the kit bends a tube softly through a few points (tails, cables, ears); with only the points it has a kink at each.

### The airport

`airport.py` is the harbour crane's sister: a slice of airport with an airliner at the gate, where the crane has a ship at the quay. It's the first model that doesn't replace an older one. No hand work yet, so running it again is safe. It has 153 parts, and with `screws:[150,185,220,255]` no part is left out at any level. Nothing is static.

- **The plane** is the *Gierzwaluw* (swift; the crane's ship is the *Zwaluw*, swallow), at gate 7. The nose, crown, side panels, wings, engine cowls, tail and fin all come off.
- **To find in the plane:** two pilots, a steward, a galley and a toilet that's engaged. Among the passengers are a rubber duck in a seat belt, a potted plant, and the captain of the *Zwaluw* with a life ring. In the hold are suitcases, a cello and a crate of bath ducks, and in the tail is the black box, which is orange.
- **The terminal** has a baggage carousel with one lost duck, a check-in desk with a surfer, and upstairs a lounge with a coffee bar, somebody asleep on a bench and a board on which everything is VERTRAAGD (delayed). A jet bridge leads to the plane, and behind it stands a control tower with a controller and a radar.
- **On the apron:** a baggage train, a belt loader, a fuel truck, a catering truck on a scissor lift (BROODJES, sandwiches), a pushback tug, a marshaller, a windsock and gulls.
- **Under the apron:** the baggage basement, with a scanner that has found a duck, a sniffer dog, lost property and the night shift asleep on two suitcases. In the soil next to it moles with ear defenders run an airport of their own, and rabbits wait for a flight.
- **How it comes apart:** three stacks beside each other. The plane goes from the crown down: side panels, seats, cabin floor, hold, belly, and the wings before the gear. The terminal goes from the roof down, and the basement waits for what stands on the apron. Screws point up, outwards, or down from the foundation only. Nothing on the terminal or the jet bridge points at the plane, so the three never wait for each other.
- **The look:** `look:'airport'`, a clear afternoon with a runway, hangars and a plane that has just left. The palettes are blue and orange, green and yellow, red and grey-blue, and violet and teal.

What it taught:

- **A wing that rises towards its tip isn't flat to a screw.** An anchor in a pylon or a leg has to start a hair inside the wing (`under + 0.012`), or the slot sees a gap and the part is left out.
- **The cover rule bites on top of walls.** A screw in the top of a wall is hidden only when the roof reaches 0.15 past it, so roofs over thin walls need an overhang.
- **Paint on a double curve needs as many rows as the panel under it.** A stripe with five steps along the nose let the panel through as little diamonds; sixteen steps cured it.
- **Near-equal shades cost draw calls.** `fewer_shades()` gives the small things on one part one black, one steel and one white before `B.join()`. That took 34 of the 615 meshes away, and you can't see it.

### The pit stop

`pitstop.py` is a slice of race track, at the same scale and in the same build as the airport: a race car on its jacks in front of two garages. No hand work yet, so running it again is safe. It has 146 parts, and with `screws:[150,185,220,255]` no part is left out at any level. Nothing is static.

- **The car** is the *Slechtvalk* (peregrine falcon, the fastest bird there is), number 7. Nose, wings, side pods, halo, cockpit, engine cover, fin, gearbox and wheels all come off. The engine is a hamster in a wheel, the fuel is sunflower seeds, and the driver, Snelle Henk (Quick Henk), has time for a cup of tea.
- **The race:** the car lies third, behind a snail and a bath tub with a duck in it. It has all the time in the world: a mother duck and her ducklings are crossing the pit exit.
- **The pits:** two garages, SLECHTVALK and BADEEND (bath duck), the second with a shower and a basket of ducks. Upstairs are commentators and a buffet, on the roof is the podium, and next to it stands a timing tower (number 4 is OMA, granny).
- **Under the track:** racks of spare engines asleep on straw, a test bench, a seed bin marked BENZINE (petrol), a machine that sells nuts, and mechanics having tea. In the soil mice change a wheel on a roller skate, and at the back two snails race while a third waves the flag.
- **How it comes apart:** the car from its fin to the engine cover to the hamster, and from the halo to the driver to the tub; then the floor, then the jacks. The pits open from the roof. The far side of the car has its screws on top, because the garages point at it.
- **The look:** `look:'circuit'`, race day with full grandstands across the track. The palettes are red and white, green and yellow, blue and orange, and black and gold.

### The funfair

`funfair.py` is a Dutch *kermis* at dusk, built the same way. No hand work yet, so running it again is safe. It has 158 parts, and with `screws:[160,190,225,260]` no part is left out at any level. Nothing is static.

- **The Ferris wheel** (REUZENRAD) is the biggest thing on it: two rims in quarters with their spokes, an axle, legs, hub caps, and eight gondolas under parasols. In them ride ghosts with their arms up, a skeleton, mice, a cat with its owner, and one very large duck.
- **The carousel** has six animals (one is a snail) under a striped canvas. The drum in the middle hides an octopus that plays the organ, because nobody else has enough arms.
- **The ghost train** (SPOOKHUIS) has two mouths to go in and out of. Inside are a skeleton brushing its teeth, a spider that knits, a ghost at the desk with the BOE! button, and the biggest ghost of all on a stool, afraid of a mouse. At the back, where the public doesn't come, is the staff's side: a ghost waters its window box, the brooms have a parking place (BEZEMS), the meter cabinet says SPANNING (voltage, and suspense), and bats sleep under the eaves, all but one.
- **The stalls:** hook-a-duck, where one duck is real and one is a submarine; oliebollen (oil balls); candy floss; a high striker with a mouse behind the slider; a box office and a balloon seller. One of the ghosts is out to get a snack.
- **Under the fair:** the ghosts' canteen (PAUZE, tea break). They have tea, play cards with a skeleton, do the washing and iron a colleague, and another skeleton on a bicycle makes the electricity. In the soil the mice have a Ferris wheel of thimbles, and two hares drive bumper cars made of clogs.
- **How it comes apart:** the wheel from its hub caps to its legs, then the rims, then the axle, with the gondolas in between; the carousel from its crown to the canvas, the animals and the drum; the ghost train from its sign to the roof to the walls. The front half of the wheel points to the front and the back half to the back. The low gondolas on the ghost train's side have their screws on the inside, because that wall points at them.
- **The look:** `look:'funfair'` (`dark:true`), the last light of the evening with the rest of the fair on the horizon. The palettes are red and cream with violet, blue with green, pink and mint with wine red, and orange and turquoise with blue.

What the two taught:

- **A plain wall is a place to tell something.** The back of the ghost train was one large blue wall until 26 December 2026. The window box and the meter cabinet are parts of 0.17 deep that each hide a screw of the wall, so the back became part of the puzzle as well.
- **What must keep its colour needs a material that no palette names.** The airport's black box is meant to be orange, but it had the airline's second colour and turned green-blue in one palette. It uses `vest` now.
- **A slab world is a kit now.** `K.Site` makes foundation, soil and ground out of slabs that are parts, and `stand()` and `folk()` put things down with their hidden screw in the right slab. `K.glazed()` (a wall of windows), `K.tyre()`, `K.duck()` and `K.snail()` came along.
- **A small thing takes its screw on top.** A screw in the side of a base crowds the hidden one under it unless it's 0.42 away; on top it's in another plane, and 0.1 between those is enough.
- **Something in a cellar needs 0.13 above it.** Anything higher than 0.74 on the floor of these basements loses the screw on its top.
- **Bare metal mirrors the sky.** The flat gold top of the carousel's crown came out pure white in the game. A velvet lid cured it; so would a curve.
- **Look from the side that shows the most.** The carousel hides the ghost train from the usual side, so `view` starts this model on the left (`az:-0.36`).

### The station

`station.py` is the third of the family, after the harbour crane and the airport: a slice of a Dutch terminus with two trains under a glass shed. No hand work yet, so running it again is safe. It has 179 parts, the most of all, and with `screws:[180,201,228,261]` no part is left out at any level. Nothing is static.

- **The train** at the front platform is the *IJsvogel* (kingfisher; the ship is the *Zwaluw*, the plane the *Gierzwaluw*). Its nose, roofs, sides, floors and bogies all come off. In the silent coach (STILTE) a brass band is practising next to somebody with a book. In the motor coach sit the captain of the *Gierzwaluw*, who prefers the train, a heron with its catch, a girl with a rubber duck and somebody with a cactus.
- **The goods train:** a container ZEE with a smaller one ZEETJE in it, and a smaller one again on top; a wagon of cheese, with a mouse that got there first; and a shunter. The Dutch call that little engine a *sik*, a goat, so it has one.
- **On the platforms:** a flower stall, a long goodbye, somebody running two minutes late for a train that is an hour late, a player with a double bass who missed the band, a train spotter, and the cat from the airport's basement, on its suitcase. The board says why nothing leaves: DASSEN, badgers.
- **The hall:** a piano (SPEEL MIJ, play me), coffee and tickets downstairs; the first-class restaurant and traffic control upstairs; in the attic lost umbrellas, an owl, and somebody building this same station as a model railway.
- **The clock tower:** the works behind four faces, and the stationmaster, who keeps every train on time by holding on to the hand. Above it a bell and a spire with a kingfisher for a weather vane.
- **Under the tracks:** a bicycle garage with full racks, a wall of croquettes, somebody who has lost their bike, and a cargo bike with the children in it. In the soil at the back, badgers in helmets build their sett (HIER BOUWT DAS), and mice run a metro of cheese and a matchbox.
- **Behind it:** a signal box (SEINHUIS 7), a vegetable garden and a chicken coop.
- **How it comes apart:** from the top down and from the outside in: the glass of the shed, its arches, then the trains; the hall from its slates, the tower from its spire. Screws point up, outwards, or down from the foundation only. The two trains never point at each other, and nothing on the hall points at a train.
- **The look:** `look:'station'`, early morning over a town, with a train on a viaduct. The palettes are teal and orange in red brick, red in sandstone, green in dark brick, and plum and yellow in yellow brick.

What it taught:

- **Two new steps make a heavy model lighter without showing it.** `K.cull_hidden()`, after `B.join()`, takes away the faces that lie inside another closed piece: 25,800 of the station's 193,600 triangles (before baking). `K.mix_colours(ROOT, 'station')`, after `bake_shading()`, puts the colours that no palette repaints into the vertices, so that the small things on one part become one mesh: 773 meshes became 435. It reads the palettes in `real.js`, so **export again after giving a palette a new key**. Its price is about 0.2 MB, because whole colours need 16 bits a channel. In `station.blend` those small things share the material `mix` too, so change their colours in the script, not in Blender.
- **Compare pictures before trusting a step like that.** The first `cull_hidden()` took the clock faces and some glass, and the second the long beams of the shed, whose ends and middle are covered while the rest shows. It now tests every closed piece on its own (pieces that share a plane spoil a count over all of them) and looks every 0.05 along a face. Build with and without it, and compare from all sides: only stray pixels on edges may differ. One other difference is fine: where a hidden face shared a smooth edge with a visible one, the shine near that edge moves a little (the funfair's gondolas, whose rims lie under a band).
- **Lettering between ribs and a dial in a deep rim bake to grey,** because all their corners lie in the shade. `bake_shading(decal_ao=0.25)` spares decals.
- **The easy cap has to be at least the number of parts, and a multiple of 3.** Every part keeps at least one screw, so with a lower cap the total can end up not divisible by 3, and a part or two goes at random.
- **A screw on a thing stays 0.42 away from the hidden one under it,** and a screw on a side at least 0.17 above the ground, or it's left out.

<!-- slot: snowglobe -->

<!-- slot: elephant -->

<!-- slot: washingmachine -->

### The washing machine

`washingmachine.py` is the utility room of a house where the odd socks were never lost: they live in the washing machine. Today the other half of a pair comes looking. No hand work yet, so running it again is safe. It has 179 parts, and with `screws:[180,204,228,258]` no part is left out at any level. Nothing is static.

- **The way in:** a street behind the wall, where three socks queue under a street lamp (GEEN KOUSEN, no stockings) and one is halfway through the cat flap (INGANG). At LOKET 7 a clerk checks a newcomer's length, next to a notice board of missing halves (VERMIST, links, rechts). The FUUT 7, a steam iron, takes them over the ironing board to a red carpet up to the porthole. The striped one with a suitcase and half a photo is the guest; the mayor, a trumpeter and a drummer are waiting inside, and so is the other half.
- **The machine** is the WASBEER 7 (raccoon). Its programmes are WOL, WIT, BONT and KWIJT (wool, whites, colours, lost), and it's on the last one, with 0:07 to go. The soap drawer is the swimming pool (BAD), with a rubber duck and a diving board.
- **In the drum:** a village on three terraces with knitted houses and a tower, a street lamp and strings of lights.
- **On both sides:** flats with neighbours at round windows, balconies, a fire escape and a darning shop under an awning. Behind the lowest windows a shepherd in the plinth looks after sheep of lint.
- **Under the lid** is the attic: a pair that found each other in one bed, a granny who knits, one sock who turns the dial from the inside, a bank of buttons (KNOPENBANK) and the counterweight, ZWAAR (heavy).
- **At the back:** somebody on a bicycle drives the drum, another dusts on a rope, and dust bunnies are bunnies.
- **On the floor:** two shark slippers with a present, a flag waver, a sock on stilts made of clothes pegs, and two who fold a towel.
- **In the soil:** water voles are the plumbers, with a launderette in a tin, a boat in the sewer, a bath and a water meter to read. Under it all, in a vault, a pair of mittens on one string celebrates 50 years together.
- **How it comes apart:** the lid and what's on it, then the attic; the door and the porthole ring, the front, the side panels; the drum in four shells, and last the village. The hidden screws are in the big pieces only.
- **The look:** `look:'laundry'`, a bright utility room with a line of socks. The palettes are white with mint and orange, pink with navy, yellow with blue, and a seventies green and orange.

What it taught:

- **A hidden screw under every little thing uses up the most difficult levels.** With one under each sock there were none left for the screws that face down (0 or 1 on expert). `LOOSE` in the script lists the things that hide none; that gave 8 back.
- **A thing that stands behind another one, seen along a screw, has to be higher.** The houses at the back of the drum and the ones in front differ 0.1 to 0.2 in height, or their buttons end up in each other's way.
- **Things on a street of cobbles need to be recognisable by their outline.** A sock with eyes on the side of its heel reads as a snake; with both eyes on top and a mouth on the toe it's a puppet, and everybody knows what that is.

*For the kit:*

- **`Shape.tube()` twists where a line bends,** because it picks a new direction for every ring. Hoses and round window frames looked broken. `rope()` in this script carries the direction along, and can close a loop.
- **`link_parent()` updates the whole scene for each small piece,** which was two thirds of the build. `quick_parent()` in this script skips that for things that stand loose and have no parent yet.
- **`fewer_faces()`, `fewer_sides()`, `fewer_turns()` and `fewer_rings()`** give small round things no more faces than their size needs. That took 40,000 triangles away without a difference you can see.

<!-- slot: dinosaur -->

### The dinosaur

`dinosaur.py` is a museum hall. The skeleton has been put together, the doors open in an hour, and there's one bone left over. She's called OMA (granny), and the sign says 66 000 007 JAAR: the caretaker started seven years ago. No hand work yet, so running it again is safe. It has 178 parts, and with `screws:[180,204,228,258]` no part is left out at any level. Nothing is static.

- **In front:** an assistant holds the bone up (`?`), the professor goes through a manual that runs over the floor, and a dog in its basket (BOT, bone) looks very innocent. Her nearest living family, a hen in a hat with three chicks, came to see her. The dodo's case says BEN ZO TERUG (back soon); the dodo itself is having coffee. The guest is the cat from the station, an hour early on its suitcase. The rubber duck sits in the caretaker's mop bucket.
- **On her:** reading glasses and a handbag. Somebody on a tall stepladder brushes her teeth, somebody else has lunch on her tongue, and a painter finishes the landscape behind her.
- **In her:** the night watchman sleeps in a hammock between her ribs, with his boots and lantern below. Under the lid of her skull a mouse works the levers.
- **On both sides:** scaffolding, with a duster, a surveyor and a coffee break behind her head, and a fitter at the end of her tail.
- **At the back** is the front of the museum, still closed (OPEN 10 UUR), with a banner, KASSA and two stone hens. In the queue: a tent that has been there since yesterday, somebody on a folding chair, a grandpa with a child on his shoulders, a tourist, and a tortoise who remembers her.
- **Underneath** is the depot (STIL, quiet): a mammoth that doesn't fit its crate, something with three horns under a sheet, jars that look back, a mummy having breakfast, and a second box of bones, OMA DOOS 2, that nobody mentions.
- **In the soil:** beetles have a museum of their own round one chicken bone (KIP), with a scaffold of matches. Moles dig up a garden gnome. In a vault behind it all is a nest with an egg, and somebody who has just come out of it.
- **How it comes apart:** the people and the scaffolding, then her bones from both ends; the gable, columns and wall; the rock, the floor, the depot, and the nest last. The hidden screws are in the big pieces only (`LOOSE`).
- **The look:** `look:'museum'`, a tall green hall with light from above. The palettes are cream bones on green, ivory with a night-blue landscape, brown fossil with sand, and honey with plum.

What it taught:

- **A skeleton is its outline.** Head, ribs and tail came first, with nothing else, and were looked at from four sides. After that it could carry a lot of small things without getting lost.
- **Bones need a flat place for their screw.** A round pad in the colour of the bone itself, no wider than the screw's head, reads as a joint. In another colour it looked like a row of mushrooms.
- **Bones close together take turns:** one rib has its screw high and the next one low, one vertebra on top and the next one on its side, or half of them have no screw left.
- **A screw in something that stands on a floor has to be 0.165 or more above it,** because the rays beside it start 0.15 lower.
- **Look at the lettering with the screws in, on the phone.** Without them every sign was readable; with them DODO, MAMMOET and half of the 66 000 007 were gone.

*For the kit:*

- **`hollow()` gives a wide burrow steps in its walls and nicks in its rim.** The `ground()` in this script puts the walls on one smooth curve afterwards, and splits the faces on the rim along it instead of across it.


<!-- slot: cuckooclock -->

### The cuckoo clock

`cuckooclock.py` is a carved Black Forest clock on a piece of farmhouse wall. The cuckoo is on holiday, and everybody in the clock auditions for the job. No hand work yet, so running it again is safe. It has 169 parts and `screws:[180,204,228,258]`. It hangs, so it has no ground, and nothing is static.

- **On stage:** a cow is stuck in the cuckoo's little door, with a cardboard beak and paper wings. She says KOE KOE (*koe* is a cow, and a Dutch cuckoo says *koekoek*). Two mice in the attic push from behind.
- **The dial:** it's ten to seven, and it stays ten to seven, because the stationmaster hangs from the minute hand. He's the guest.
- **The balcony** has the jury (an owl, a mole with an ear trumpet and a mouse: 4, 7, 6). A beaver drives the water wheel with a watering can, a raccoon is the stage manager, and behind the door marked STER is the dressing room.
- **On the shelf** the others queue, each on something from a drawer: a hen in a hat with red bobbles, a singing pig, an alarm clock, a cat dressed as a bird, the rubber duck on wheels, a frog with a trumpet, and a snail with a suitcase who left home last year. Behind them are a Black Forest gateau with a stolen cherry, a beer mug and a forgotten screwdriver.
- **Under the clock:** one of the pine cones is a hedgehog that wanted a quiet winter. Under the shelf a bat has learnt the song upside down.
- **On the wall:** the advertisement (KOEKOEK GEVRAAGD), the cuckoo's postcards from AFRIKA, and the cuckoos of 1777, 1877 and 1977. Two pigeons watch from the top for free. The rooster was TE VROEG (too early).
- **At the back, outside:** the cuckoo itself. It got no further than its own balcony, with a bed sheet for Africa, cardboard palms, a sun lamp and a hot-water bottle. It's 7 degrees. A mouse takes the photos and says nothing. The farmer's wife looks out of her window, the bee hotel is full (VOL), a woodpecker listens to the wall with a stethoscope, and the swallows, who have really been to Africa, can't stop laughing.
- **Inside the clock:** the movement with a dachshund and an oil can, the two pipes that make the sound (KOE is the low one, KOEK the high one) with a rabbit at the bellows, a rack of costumes and a hen in curlers. The attic is the cuckoo's flat: BEN OP VAKANTIE.
- **In the wall** live the woodworms, in ten burrows. At the ends you can look in from the start: a church whose tower is a wrist-watch, restaurant De Spaander (chips, of wood), a bed in a matchbox and a sculptor. Behind the boards are their own auditions with their own jury, a bookworm, lost property, a doctor with a worm that has a knot in it, and metro line 7. Behind it all is the bird they need: a wren brings up an enormous cuckoo chick, and it sings KOEKOEK!
- **How it comes apart:** the clock from the front (hands, dial, front, movement), the roof from the ridge down, the balcony and the shelf; then the wall in three layers: the painted boards, the logs outside, and the beams with the burrows last.
- **The look:** `look:'blackforest'`, a farmhouse room with striped curtains and a view of firs. The palettes are teal with a red roof, blue with a cream clock and red carving, plum with a teal roof, and mustard with a dark clock and a green roof.

What it taught:

- **A screw in front of a thing and the hidden one below it are in each other's way** when the thing is small (0.42 apart is the least). For what queues on a shelf, leave the hidden one out: `LOOSE` in the script lists them.
- **A thing behind a front has to keep 0.15 free before it,** or the screw in it can never turn. The burrows are 0.72 deep for that reason: 0.4 for the thing, the rest is air.
- **A hidden screw exactly on the line where two parts meet is lost,** even far below them: the ray runs along both edges and counts both. Move it 0.15 aside.
- **Somebody's outline has to say what they want to be.** A cardboard beak on a string and paper wings do more for the joke than any sign.

*For the kit:*

- **`lighter()`** in this script runs Blender's decimate over animals and burrows after `cull_hidden()`. It took 13,000 faces away and nobody can see where. Don't use it on lettering: that frays.
- **`bird()` and `birdie()`** are `R.critter()` and `R.pet()` for hens, owls, cuckoos, pigeons and wrens; `worm()` draws a woodworm along a line.
- **`plaque()`** hangs something flat on an upright face, with its screws where the lettering isn't.

<!-- slot: excavator -->

### The excavator

`excavator.py` is the crawler excavator *Grutto 7* (a *grutto* is a godwit). A lapwing is sitting on her eggs in its bucket, so the whole building site works on tiptoe. No hand work yet, so running it again is safe. It has 175 parts and `screws:[180,207,234,270]`. Nothing is static.

- **In the bucket:** the lapwing on her nest, with eggs and the rubber duck, which she counts as one of hers. The bucket's teeth have corks on them, and there's a mattress underneath. The father keeps watch from the ridge of the house.
- **On the Grutto 7:** the driver hasn't breathed out since Tuesday. The engine is a hamster wheel, and the hamsters have the day off: two asleep, two at cards. The exhaust wears a hat, somebody on the hood knits five small ones, a mouse goes round with the oil can, and a real godwit with a suitcase sits on the roof.
- **At the front:** STIL! ER WORDT GEBROED (quiet, somebody is sitting on eggs), the foreman with a finger to the lips, a barrow in slippers pushed by one of the station's badgers, the pneumatic drill in bed with its teddy, and a bear that turns the mixer by hand. The cones wear hats.
- **In the ditch** the frogs rehearse without a sound: a sock in the tuba, a pillow on the drum. A mouse rows by with wrapped oars.
- **The house, number 7,** is half built and already lived in. The front door stands finished in a wall that isn't there. A hedgehog reads behind it, a bear has a bath on the first floor, and the highest point has its branch with ribbons. On the left the hoarding says HIER KOMT NR 7, with LATER stuck over it.
- **At the back:** a raccoon lays bricks from a pillow, somebody sleeps in a barrow under the scaffold, and a lady and a badger whisper through tin cans. The site hut (BOUWKEET) has birdwatchers on its roof and a sign with twelve days MUISSTIL (quiet as a mouse). The cat has to stay in. The toilet is BEZET, and a rabbit is in a hurry.
- **In the clay,** eight burrows with lamps: the badgers dig round it (HIER BOUWT DAS, OMLEIDING), moles catch what leaks from the ditch, a whispering bar, rusks MET MUISJES (what you eat in the Netherlands when a baby is born), a cellar that was finished before its house, a lesson OP JE TENEN (on tiptoe), and a letter to the upstairs neighbours under the toilet. **Deepest are the earthworms with a building site of their own** (HIER BOUWT WORM): they can't use their digger, because a ladybird is sitting on her eggs in the teaspoon. In the plain faces are an ammonite, a bone, a toy car, a boot, a teapot and a frog in a pipe.
- **Under the middle,** once everything is off: a bird that sat here before, on her stone eggs. And underneath it all somebody has walked on tiptoe: SSST.
- **How it comes apart:** the excavator from the top down (hoods, cab, arm, engine, platform, slew ring, tracks), the house from the ridge down, the hut from its roof; then the ground in slabs, the clay with the burrows, and the foundation.
- **The look:** `look:'buildsite'`, a grey morning over half-built houses that clears up. The palettes are orange with yellow brick, sea green with grey brick, and blue with a red hut.

What it taught:

- **A turned machine gets a frame of its own.** Everything on the excavator is drawn in `U`, straight and with z counted from the ground, by `up()`, `us()` (a screw), `ua()` (a hidden one) and `uwords()`. So it could be turned 14 degrees towards the bucket without touching a number.
- **Two walls that face each other can wait for each other,** even two units apart: a screw's way out has no end. Turn one of the screws to a side where nothing stands.
- **A slab must have a free place for its screw.** `FREE` in the script lists one or two on each slab of ground where nothing stands. Guessed places were half under something, and those screws are lost.
- **When there are more screws than the model may have, the parts with the most lose them first.** That's the foundation, so force all of its screws if enough of them have to face down.
- **Lettering on a sign shouldn't use a colour that a palette repaints.** Black stays black; `stripe` turns cream in the blue palette, on cream.

*For the kit:*

- **`smooth_burrow()`** also smoothed the flat triangles just outside the mouth, which gave dark nicks at its corners. This script has the repair: a face that lies in the front stays flat.
- **`badger()`** draws the station's badger as a part, with a helmet and a vest.
- **`bricks()`** draws mortar between bricks on a wall with openings and a stepped top.

<!-- slot: piano -->

### The grand piano

`piano.py`: the concert starts in seven minutes, and the pianist has stage fright and is hiding in the piano. No hand work, so running it again is safe. It has 179 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 387 meshes, 165,874 triangles, 7.0 MB.

- **The piano** is the biggest thing on it: a black concert grand of the make NACHTEGAAL (nightingale), with its lid open, a gilded iron frame with round holes, steel and copper strings, hammers, 22 white keys and a lyre with pedals. A cat walks on the keys, and the music on the desk is the VLOOIENMARS (march of the fleas).
- **On the left** the spotlight shines on an empty stool. The page turner has a very long hook.
- **In front** half an orchestra kills time. The violins play table tennis, the soprano has a frog in her throat (*een kikker in de keel*) and the doctor has a look, the flautist plays a baguette, the trombone lifts her hat, a real nightingale nests in the tuba, the cellist sleeps, the timpani are full of pea soup, the harp slices eggs, and the triangle player has until MAAT 412 (bar 412). One chair is empty: BAS ???
- **On the right** is LOGE 7, where one critic has written SAAI! (boring) before the start, over a cloakroom that has lost number 7.
- **Behind the curtain** the manager knocks (NOG 7 MIN!) on a dressing room whose window has a rope of knotted sheets in it. A stagehand turns out to be lighter than his sandbag, the pantomime horse has a tea break, the lighting man fries an egg on a lamp, and there comes the missing double bass player, from the train station.
- **In the piano:** a marching band of fleas under the keys, woodworms in hard hats, moths who dine on felt, and the pianist under a blanket with a torch, a cocoa, his rubber duck and a mouse who is good at this.
- **Under the stage:** a flooded cellar with a choir of frogs (KIKKERKOOR), who still need a SOLIST?, a heron with a bib in the audience and a mouse who bails with a spoon; a trap lift with a ghost who learns his text (BOE); the machines for thunder and wind. In the soil a children's choir reads tadpoles in jars on a stave, two mice dance, and a bear with ear muffs wants no noise. Behind a bricked-up wall a mole in half a mask plays the organ for his only fan.
- **How it comes apart:** the lid from its flap to the stick, then the strings and frame in thirds, the rim in five pieces that come off outwards, the keys, the soundboard, and the legs last, because each hides its screw under the keybed or the soundboard. Nothing on the curtain points at the piano: its screws are at the back and on top of the truss.
- **The look:** `look:'concert'` (`dark:true`), the hall as you see it from the stage: three balconies with lamps and the seats below. The palettes are a black piano with red velvet, white with blue, wine red with green, and blue with orange.

What it taught:

- **Look through an arch from above.** The camera looks down, so through an arch 1 high you see the first 1.5 of a cellar's floor and nothing behind it. The cellar looked empty until everything stood at the front.
- **The front of a stage is a sign.** VANAVOND, VLOOIENMARS, OM 7 UUR on the edge of the floor is the largest lettering on the model and cost no part.
- **A curtain needs a lining.** One colour on both sides made the back as loud as the front. A second sheet of its own colour made it a backstage.
- **A lid that leans is not a box.** The music desk's collision shape was an upright box round a slanted board, and the sheet music lay inside it. `px.box(..., fr)` in the board's own frame fixed that.
- **For the kit:** `lighter()` halves the triangles of small smooth loose pieces (heads, frogs, tubes) after `cull_hidden()` and before the bake: 34,000 fewer here, and you can't see where. `fewer_bevels()` leaves the bevel off small boxes. `burrow(..., side)` cuts a smooth den in any of three faces. `arch_wall()` is a brick wall with an arch. `fiddle()` draws a violin, a cello or a bass.

<!-- slot: whale -->

### The whale

`whale.py`: the whale has the hiccups, and that's bad news for the café in its belly. No hand work, so running it again is safe. It has 165 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 330 meshes, 132,382 triangles, 5.4 MB.

- **The whale** lies half in a block of sea, mouth open, tail up and eyebrows worried. HIK! From its blowhole comes a fountain with a guest of the café on top, chair and all. On its back a lookout keeps count in a crow's nest, and a sunbather lies on one of the flukes.
- **In front** is the terrace of CAFÉ DE HIK, under an awning over the hole in its side, at the moment of HIK NR 777: every cup is in the air, the regular wears a safety belt and somebody drinks upside down. The tug MEERKOET (coot) brings a spoon of sugar, the doctor's boat KIEVIT (lapwing) a very long stethoscope, and the captain of the *Zwaluw*, from the harbour and the airport, shouts BOE! from his life ring.
- **On the right** two bath ducks, one of them number 7, tow a glass of water for 20 SLOKJES (twenty sips).
- **Behind** are the other cures: the SCHRIKPLOEG (scare brigade) with a ghost, cymbals and a paper bag, and a boat where you may NIET ADEMEN (not breathe). Gulls run a TOTO on the next hiccup, and one guest leaves by the NOODUITGANG (emergency exit).
- **In its mouth** a dentist found out that this whale has no teeth (GEEN WERK), and somebody brushes the baleen.
- **In its belly** is WALVISDORP, 7 inhabitants: a harbour with a fish stall and its only customer, the café with an accordion and a barkeeper with five cups on one arm, a lighthouse, and a lady on a spring mattress who sleeps through it all. Under the floor, in the stomach, is what causes the hiccups: a walrus on a trampoline (HOP! HOP!), with a jury.
- **On the sea bed**, behind clear water: the ZEEPAARDENRENNEN (sea horse races) with shrimps as jockeys, a snail on lane 4, a stand and an octopus who takes the bets (INZET 1 SCHELP, stake 1 shell). A turtle sees the school across, a diver asks for KOFFIE?, a shark practises "boe?" in front of a mirror and an anglerfish reads by her own light.
- **The last one:** right under the whale lies her calf, trying very hard not to laugh.
- **How it comes apart:** the crowd and the cures first, then the skin in curved panels (head, back, tail), the ribs and the village. The clear sides of the sea come off outwards, the surface goes up, and after that the sea bed is open.
- **The look:** `look:'ocean'`, open sea with a low sun and its path on the water. The palettes are a blue whale, a purple one with an orange boat, a white one in green water and a green one in violet water.

What it taught:

- **Nothing under water may point down.** A screw square to a round belly points at the sea bed, and so at the foundation, which waits for the belly: a deadlock. `bolt()` puts a barnacle on the panel that sticks out level.
- **Clear water is nearly invisible.** At an alpha of 0.26 the sea bed looked like milk. At 0.13, with a darker blue, it reads as water and you can see the race.
- **Paint on a curved panel needs the panel's own grid.** `skin()` with other steps than the shell under it goes in and out of the surface and gets jagged edges.
- **A raft of 0.1 hides no screw.** 0.15 does.
- **Watch out for functions made in a loop.** The gull's nest landed on the wrong fluke, because `G` used the last `g`. `lambda ..., g=g:` keeps the right one.
- **For the kit:** `hull()` with `gunwale()` draws a boat with its bow at -x, `balloon()` a speech balloon, `cup(..., splash)` a cup with its coffee in the air, `raft()` a raft that hides a screw, and `gull()`, `fish()` and `coral()` speak for themselves.

<!-- slot: icecream -->

### The ice-cream cart

`icecream.py`: it's 37 degrees, and the penguins only took the job on the ice-cream cart for its freezer. No hand work, so running it again is safe. It has 179 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 379 meshes, 162,897 triangles, 6.9 MB.

- **The *Meeuw 7*** (gull) is a cargo tricycle with oranges and a lime for wheel hubs, a striped canopy and a giant cone that drips on it. A gull is the figurehead. On the counter ZELF OPGEGETEN (ate it ourselves) stands on the tubs, and of the four flavours only VIS (fish) is left. The father cycles, his children turn the pedals.
- **In the box**, over two floors, the penguins live: bunk beds, a sofa, an ice bath, a reader, a slide.
- **In front** is the queue: the surfer from the airport with his dog, a snowman who hasn't much time, a father with a child whose cone is taller than she is, a man who went red next to a lobster who already was. Under the cart SCHADUW (shade) is for rent, 1,- per hour.
- **On the left** a dune with a thermometer that stops at 37 and has run over, and a rabbit by the sea (KONIJN IS AAN ZEE).
- **On the right** the sea: a bath duck with sunglasses, a shark who asks for one scoop, 1 BOL A.U.B., an ice floe with a TE KOOP (for sale) sign, and fish that have left, because it's cooler in a washing-up bowl.
- **Behind** is the PERSONEEL (staff) entrance: a queue for the freezer with a man in a penguin suit in it, an ice bear who delivers, a curling match on what is left of the rink, a bathing hut and a lifeguard's tower.
- **In the sand** crabs run HOTEL ZANDZICHT (sand view), with the sandcastle as its front: a porter, five real stars on the wall, a hermit crab who only needs a parking place, KAMER 7 with ten slippers beside the bed, a hairdresser with a sea urchin in the chair, and WELLNESS. Lugworms serve spaghetti in DA WADPIER. A pirate lies on a towel beside his treasure, which is ice. Sardines sleep in a tin (VOL, full), two moles with snorkels dig NAAR ZEE (to the sea), and an octopus behind glass has eight arms and so eight cones.
- **The last one:** in a vault of ice in the middle sits DIRECTIE (management): an emperor penguin with a lolly for a sceptre, at -37 degrees.
- **How it comes apart:** the crowd first, then the cone, the canopy and the panels of the box, floor by floor. The burrows open outwards at any time, the sand comes off after what stands on it, and the walls of ice need their blocks of sand gone.
- **The look:** `look:'beach'`, noon with a horizon, sails and a plane that says HET IS WARM. The palettes are a yellow cart with violet, a red one with navy, the same red on a turquoise sea, and a pink one with mint.

What it taught:

- **Two proxy boxes that touch are one box too many.** With exactly the same face, the game counts one crossing where there are two, and everything under them reads as inside. Let them overlap by 0.04.
- **A hidden screw needs a thick cover.** Floors, platforms and rafts of 0.135 hide a screw, those of 0.1 don't, and the cover has to reach 0.15 past the screw on every side.
- **The way in is the way to be seen.** The penguins inside only show because the counter is open on all sides and the canopy sits high. From the start view a face under a canopy is still half hidden, so the loud things (cones, bottles, tubs) stand on the edge.
- **Lettering at the back of a burrow stands forward.** At 0.06 from the wall the rounded roof swallowed the first letters; at 0.17 it's free.
- **For the kit:** `penguin()`, `crab()`, `gull_()` and `worm()` return a body and its details, to put in a room, on a bench or on a bicycle. `up()` with `us()` and `ua()` builds a whole vehicle in a turned frame of its own. `nook()` and `nook_being()` place a thing in burrow (i, j) with its screw in front. `fine()` is a box for a look with a grid for the shading.

<!-- slot: ufo -->

### The UFO

`ufo.py`: the aliens are bringing the cow back, because she was too much work. No hand work, so running it again is safe. It has 163 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 444 meshes, 175,026 triangles, 7.3 MB.

- **VILLA KLARA 7** is a saucer on three legs, and Klara the cow has redecorated it: cow patches, lace along the ring, curtains and geraniums, a stove pipe, a cow for a weathervane, and leg warmers and clogs on its feet. Round the ring it says PAS OP: KOE (beware of the cow), MELK ERIN (milk goes in here), LEERLING (learner), NIET ALLEEN (not alone) and OP BEZOEK (visiting). One alien scrubs a patch off, another has grown fond of the geraniums. On the washing line hang trousers with four legs and with three.
- **In front** Klara won't go a step further, RETOUR on her flank. Two aliens push, one has the form (HIER TEKENEN, sign here), the farmer is in his pyjamas and his wife in curlers. Behind her stand her suitcases, one of them SCHOENEN (shoes). In the wheat everything lies flat, but for the word SORRY.
- **On the left** the UFO club has been waiting since 1987: GEZIEN: 0 (seen: 0), says the sign, and the telescope looks the other way. Only the girl in yellow has noticed.
- **On the right** is the road: the hitchhiker from the Mars rover at the stop of line 7 to MARS (once every 7 years), the neighbours' cow with her suitcase (IK OOK, me too), a snail for a TAXI and a hedgehog who writes a ticket, which already hangs on the leg.
- **Behind**, a sheep has a free trial flight in the beam and NR 8 is next. An alien fills up with milk, a duck wears an antenna, and Klara's old STAL 7 was let within the hour: B&B DE EGEL, VOL (full).
- **Inside**, under the glass, is her living room, with an alien on the sofa, one at the wheel with its crocheted cover, one who hoovers and one who will miss her. Under the hull are the cabins: an engine that runs on milk, wallpaper and portraits of Klara, her dresses and pumps, REGELS (rules, 77 of them), a kitchen with grass, a bed of hay and a bath of milk. Under that floor a mouse lives between the cheeses.
- **In the soil** two rabbits play the final of SCHOTELWERPEN (throwing saucers) for an audience with cups. A mole sells the cups that are left over, fireflies are charged for 7 cent, a treasure hunter digs, the moles watch DE KOE part 7, and two mice in tinfoil hats have known it all along: ZIJ ZIJN ER (they are here).
- **The last one:** in a shaft in the middle an alien has sat beside his crashed saucer since 1937, with tea and a mole to play cards with, waiting for the breakdown service. DIE KOMEN ZO (they won't be long).
- **From below:** a star map with the Great Cow, U BENT HIER (you are here).
- **How it comes apart:** the visitors and what is on the roof, the lid, the glass, the living room, the hull, the cabins, the ring and the bowl, then the meadow and what lives in it. The bowl hangs on screws in its upright rim, so nothing under it has to wait for a screw that points down.
- **The look:** `look:'meadow'`, a green night (`dark:true`) with fireflies, the Great Cow in the stars and the next saucer already on its way with a cow. The palettes are the brown and white cow herself with a pink ring, a yellow saucer with teal, a lilac one with orange, and a red one with navy.

What it taught:

- **Letters in a field stand up.** SORRY pressed into standing wheat was gone from the start view: the stalks in front hide what lies behind them. The other way round, letters that stand in a field that lies flat, it reads from everywhere. Keep them lower than the gaps between their strokes.
- **Round things in one frame around the axis.** All of the saucer is drawn in its own frame `U` with angles: `sector()` cuts a profile into slices with proxies, `HF()` and `BF()` give a point and a normal on the hull and the bowl, and patches, portholes and screws only need an angle and a radius.
- **Slices share a screw row.** Two neighbours that each have a screw near their seam crowd each other: at radius 3 the screws have to be 0.1 radians away from the seam.
- **Thin things on a floor hide nothing.** A partition wall only covers a screw because it stands on a foot of 0.34 wide and 0.14 high. The wall has to overlap that foot from above, and not lower than 0.12 over the floor.
- **`lighter()` is for heads and tubes.** With a higher limit it saved 6,000 triangles, and every porthole became an octagon. Cut what lies flat instead: patches, dots and small lettering.
- **For the kit:** `alien()` with one, two or three eyes, and `ali()` for one as a part; `cow()` and `cowly()`; `sector()`; `suitcase()` with `case_bits()`; `label()`, a card with lettering on anything; `wallsign()` for the back wall of a burrow.

<!-- slot: jukebox -->

### The jukebox

`jukebox.py` is a jukebox as big as a house in the wall of a night café. No hand work yet, so running it again is safe. It has 166 parts, and with `screws:[168,192,228,258]` no part is left out at any level. Nothing is static.

- **The story:** there are no records in it. A band of crickets plays everything live, and a girl on a tower of crates has just picked number 7, *Alle eendjes*, for the hundredth time (100 × on the display).
- **The jukebox, from top to bottom:** a gold cricket on a crown; the lighting, which is fireflies in tins, with the next shift asleep in a crate (LAMPEN); the band before a painted pond, with the singer in a duck suit, a violinist that plays its own leg and a drummer, a pianist and a bass player who are asleep; the dressing room, with the hundred songs scratched into its back wall; and the ground floor, where the coins land and two crickets blow the bubbles for the glass tubes by hand.
- **In the café:** nobody is having a good evening. A barman in ear defenders, a couple still in their first dance, a man under every cushion of the house, somebody writing a complaint, a cleaner asleep on her mop (SLAAPGEVAAR, a slip warning that became a sleep warning), and seven ducklings in party hats. DJ Bobbie from the living room has come with a crate and a sign: IK HEB PLATEN! (I have records).
- **Behind it** is the alley with the artists' entrance, a fire escape, and the van *Nachtegaal* (nightingale) that brought the band. One cricket is on strike (NU EENS ANDERS!), one hopes for its job (INVALLER, stand-in), and the biggest fan is a firefly.
- **Under the floor** are the records after all: the mice use one as a roundabout, throw them, and sleep in the gramophone. Right under the jukebox is the find for whoever gets that far: a ballroom where the snails shuffle (SCHUIFELAVOND), still in the first dance, with a salad bar. In the soil a beetle band (DE TORREN) that nobody asks, and the queue for the ball.
- **How it comes apart:** the crown, then the arches; the front, back and sides can go early and show who is in there; then the attic, the stage, the dressing room and the plinth, and the café floor above the cellar and the snails. The front points to the front, the back to the back, the sides sideways, and everything in the café has its screws on top.
- **The look:** `look:'diner'` (`dark:true`), the window of a night café with the neon of the street in it. The palettes are red with amber and pink light, turquoise with pink, walnut with lime, and violet with cyan and magenta.

What it taught:

- **Glow can carry a whole outline.** Two bubble tubes and an arch in emissive material say *jukebox* from any distance, in all four palettes.
- **Two things that look at each other wait for each other.** A screw on the end of the bar pointed at the jukebox's side, whose screws pointed back over the bar. `unscrew:why` finds a knot only when every slot is in use, so also look at `unscrew:models -- jukebox --drops`, which plays all levels.
- **Soft bodies have twice the triangles they need.** `lighter()` puts a decimate modifier (0.52 to 0.7) on the smooth pieces before `cull_hidden()`: 194,000 triangles became 174,000 and nothing changes at the distance of a phone. Piles of coins and foam can't take it.

*For the kit:* `cricket()` (an insect on its hind legs, with lids for how tired it is), `sit()` (a person on a seat as one part, with the screw on the head), `lighter()`, and `deco()` that skips an empty shape.

<!-- slot: farm -->

### The farm

`farm.py` is a farm on an autumn afternoon where one thing has got out of hand. No hand work yet, so running it again is safe. It has 167 parts, and with `screws:[168,192,228,258]` no part is left out at any level. Nothing is static.

- **The story:** the pumpkin won't stop growing. It has burst out of the barn and is wearing the roof, with NOOIT GEDACHT ("never thought it", a real name for a farm) in the tiles, for a hat. Its own stalk sticks through the ridge like a feather, next to a weathercock that is a pheasant.
- **In the pumpkin** live the animals of the barn, who have simply moved: a front door with number 7, a kitchen where the menu is soup until Sunday (tart), a goose who eats the wall, and upstairs the sheep, one of whom can't sleep and counts farmers over a fence (1 007 so far). The lamps are its seeds.
- **In the hat** nobody has noticed anything yet: an owl in a sleep mask, and a swallow with a map and a suitcase for Africa.
- **The tractor *Fazant*** (pheasant, 7) pulls at a rope with a plunger on the end, and is digging itself in. A hen sits on its roof. All of it comes apart, down to the axles.
- **Round the pumpkin:** the jury, whose tape measure is too short because the goat from the station is eating the other end; numbers 2 and 3 on what was the barn door; somebody who was so sure this year; TE KOOP, ZELF AFHALEN (for sale, collect it yourself); and a girl who gives it tea from a crate of GROEITHEE (growing tea). On the right SOEP, ALWEER (soup, again), an apple tree with a hedgehog in the basket, and a dog that is hidden in the leaves but for both ends.
- **Behind it** a cow looks in at the window of the empty barn (VERHUISD, ZIE POMPOEN: moved, see pumpkin). There is a rooster on the dung heap, a scarecrow with two friends, and a queue for the smallest house (BEZET).
- **Under the ground** is the voles' market hall, with the stock hanging from the ceiling. A mole pulls the carrots down from below, one lives under the tractor (ZACHTJES!), and a hedgehog has asked to be called in April. Right under the pumpkin is the reason it has to keep growing: the voles saw slices off its bottom, two to a saw, with a bookkeeper. On the wall: NIET ALLES TEGELIJK, ANDERS VALT HET OP (not all at once, or they'll notice).
- **How it comes apart:** the hat from its ridge to its loft, then the cap of the pumpkin, upstairs, downstairs and the ground. The sixteen slices of the skin point away from its middle, so you can look in from any side early on. The walls of the barn and the tractor don't wait for anything.
- **The look:** `look:'harvest'`, a low sun over stubble fields with poplars and geese. The palettes are an orange pumpkin with a red barn, a white one with a blue barn, a yellow one with a green barn and a purple hat, and a blue-green one with a black barn.

What it taught:

- **Tilt a finished thing, not its parts.** The whole hat is built straight, and then every new part in it is turned at once around the top of the pumpkin. Screws and hidden anchors come along, because they are children of the parts.
- **Lettering on a slope needs its own up.** `K.facing()` is for upright walls: on a roof the bottom half of the letters went through the tiles, and on a doormat or the underside of the crate they folded up to nothing, without an error. `text()` in this script handles slopes and flat faces.
- **One shape can carry a scene.** The pumpkin is only two formulas (`skin_at()`, `skin_n()`), but the skin, the inside, windows, door, plunger and the bite marks all sit on them, so its size could change until the end.
- **Look at a slot next to a seam.** A pit prop at 0.05 from a seam in the ground above it had a screw that was under two slabs, and was left out everywhere. `unscrew:why` calls that *mixed*.

*For the kit:* `sheep()`, `hen()`, `goose()` and `goat()` (each drawn in a frame, so they fit in a bed or on a roof), `plank_wall()` (upright planks with a torn top and a hole for a window), `leaf_big()`, `small_pumpkin()` and `bale()`.

<!-- slot: duckfactory -->
### The duck factory

`duckfactory.py`: BADEEND, where all the rubber ducks come from. One in ten thousand comes out real, and number 70.000 has just come off the belt. No hand work, so running it again is safe. It has 189 parts, none static, and with `screws:[189,210,231,264]` no part is left out at any level. After the bake: 432 meshes, 177,257 triangles, 6.6 MB.

- **In front** the belt comes out through the flaps under the counter (70000), with a mallard between the rubber ducks. The inspector's form only knows GOED and FOUT (right and wrong), the lady from personnel already has a contract and somebody blows a party horn. A school class follows its guide, and real ducklings have joined the end of the line. The truck *EIDER* loads, with a rubber duck in the passenger seat and a real eider on the boxes. GEEN EGELS (no hedgehogs): the one who came has put corks on its spines.
- **On the right** is the GARANTIE counter in the boiler house. The driver of the bath tub from the pit stop is there with a patch on his side, and is being pumped up. Inside, the stoker makes SOP (suds), and the chimneys blow bubbles, one with a duck in it.
- **Behind** is the pond for the staff: huts for number 40.000, 50.000 and 60.000, a carpenter on the fourth, a drake with his newspaper on his day off, and a lady who feeds the wrong duck.
- **On the left** a window cleaner looks into the drawing office from his cradle.
- **On the roof** sits a duck of 2.5 high, and somebody has to be its voice: he lives inside, with a horn and a clock that says 8.00 KWAK.
- **In the tower** the porter sleeps next to the very first duck (wood, on wheels) while an applicant with a tie waits. Above that the sculptor, whose real model has stood still since this morning and whose clay duck is square, and on top the director, in a meeting, in the bath.
- **In the hall** the EENDENPERS (duck press) with a hen nesting in its hopper, a painter for the beaks, a granny with a jar of OGEN (eyes), somebody who tests every PIEP and ducks drying on a rack.
- **In the cellar** the shop FOUTJES (little mistakes) sells what went wrong: square ducks, ducks with two heads or a moustache, a flamingo marked BIJNA (almost), and one customer in love. TWEEDE KEUS, EERSTE LIEFDE: second choice, first love.
- **In the drain** the DRIJFTEST (floating test) by frogs: a jury with a 9, a stopwatch, a diver, one who has fallen for the job, and a duck that ZINKT (sinks).
- **In the burrows** a mole with a magnifying glass has been called in about a rubber duckling that came out of an egg, and mice share a sardine tin with a duck of their own.
- **How it comes apart:** the duck in two halves before the tower under it, floor by floor; the saw-tooth roof before the hall; the chimneys from the top down. The truck's far side hangs from its roof, because its screws and those of the office would point at each other.
- **The look:** `look:'factory'`, a clear day over a factory town where every chimney blows bubbles. The palettes are aqua tiles with a coral roof, pink with teal, cream with navy, and bottle green with plum. The ducks stay yellow in all four.

What it taught:

- **A slope hides the screw in front of it.** A screw at the low end of a saw tooth points at the glass of the next one. At the upper end it passes over it.
- **Two boxes of one collision shape may not share a face.** Then a ray sometimes counts one wall and sometimes two, and what lies above or below looks covered. Let them overlap, or nest one well inside the other.
- **Updating the scene for every piece adds up.** The kit's `link_parent()` updates the whole scene for every small piece. With 2,000 pieces that is two minutes; this script skips it for what has never been moved (`quick_link()`), and builds in 35 seconds.
- **Small round things eat the budget.** `light_blob()`, `light_torus()` and `light_letters()` cut them by size, and letters under 0.09 keep only their fronts: 260,000 triangles became 177,000, with no difference to see.
- **For the kit:** those four, and a `Shape.finish()` that leaves open sheets the front they were drawn with (flat paint otherwise gets a random one, and shadows speckle on half of it). `wall()` makes a tiled or bricked wall with windows, doors and holes as one part, `ducky()` a rubber duck for 200 to 500 triangles, `real_duck()` a living one, `misfit()` the rest, and `belt()` a conveyor belt.

<!-- slot: treehouse -->
### The treehouse

`treehouse.py`: GEEN KINDEREN (no children). The parents have locked themselves in the treehouse, and the children are calling them down to dinner. It's sprouts. No hand work, so running it again is safe. It has 152 parts, none static, and with `screws:[180,204,228,261]` no part is left out at any level. After the bake: 305 meshes, 141,772 triangles, 5.6 MB.

- **In front** the table has been laid for a while: a pan of sprouts, empty chairs marked PAPA, MAMA and OMA, a gong, a banner (ETEN!) and a toddler who has started. A girl shouts through a megaphone, a boy has found out that his ladder is too short, and the captain with the newspaper hat, on loan from the bedroom, directs the siege with a catapult made of a wooden spoon.
- **On the platform** a lookout with a colander on her head, a father who fishes for something better and has caught a sprout, and a queue of one for the slide, with arm bands. The rope ladder has been pulled up. Another father is on the phone with the enemy: two tins and a string. Their flag says NEE.
- **On the right** the pizza courier with the scooter *Merel* (blackbird), a bucket on a hoist, and grandma, who has chosen a side and is knitting it a ladder.
- **Behind** the vegetable garden has a choice of sprouts, to the regret of a rabbit (MEER WORTEL, more carrot). A father escapes down a rope of sheets, and a small guard with a torch has been waiting for exactly this.
- **On the left** are the peace talks, between a girl with a briefcase and a father with a white flag, a cat asleep in the tyre swing, and headquarters in a tent.
- **In the red hut** two parents have to finish a level first, one sleeps in a child's bed that ends at the knees, and the train set is running. They have taken the pudding with them (TOETJE).
- **In the blue hut** there's a vote on their own bedtime: 20.00 has been crossed out for 23.00. Under it is the wellness: a paddling pool, with slices of cucumber, and a fridge marked VAN ONS, AFBLIJVEN (ours, hands off).
- **In the trunk** the squirrels have a flat, NR. 7: a kitchen with nut soup below, and above it a bed in a nutshell and somebody who reads a story.
- **In the soil** moles run the cellar where the sprouts go that children say they have eaten (1987 was a good year), mice call to dinner too, a hedgehog doesn't want to be woken TOT MAART (until March), and rabbits dig a way in: LIJN 7.
- **The last one:** in a hollow between the soil and the roots, next to a winter store, lies what the squirrels hid and forgot: the key of the treehouse.
- **How it comes apart:** the crown first, ball by ball, then the roofs, the walls and who is behind them, the platforms, the trunk in six panels round the squirrels' flat, and the garden.
- **The look:** `look:'treetops'`, sunbeams through the leaves and a wood on the horizon. The palettes are the seasons: a summer oak, autumn orange, a pink blossom in spring and a blue-green fir colour, each with huts, roofs and a slide of its own.

What it taught:

- **Leaves need a heart.** `foliage()` with a `core` in the darkest leaf colour gives a full crown for about 5,000 triangles a ball. The collision shape is a box of two thirds of its size, with the screw in front of it.
- **A shell hides no screw on its top edge** unless the cover lies 0.15 past it on both sides. The upper trunk panels, under the platform, can do it; the lower ones, under a rim of 0.2, can't.
- **Holes in a ring count.** The cat in the tyre only got its screw when the tyre's collision shape was four bars round a hole, not a block.
- **A room under the ground needs no burrow.** `K.hollow()` takes any outline, so two blocks of soil with a corner cut out leave a chamber in the middle that nobody sees until the end.
- **What `folk()` draws moves afterwards.** Its extra() works at the origin; a string to somebody else has to be brought back with the inverse of where the person will stand.
- **For the kit:** a `squirrel` (a line in `R.KINDS` and `tail()`), `hut_roof()` for shingles on any slope, `wall()` with a gable or a sloping top, `rail()`, `sprout()` and `heap()`, and the slide, a `loft()` along a curve that is cut in two with the curve's own directions, so that the halves meet.

<!-- slot: submarine -->
### The submarine

`submarine.py`: the *Aalscholver* (cormorant) is looking for the ocean, and has been lost in the village pond for a week. The crew hasn't noticed, because nobody has the heart to tell them, so the whole village plays the ocean. No hand work, so running it again is safe. It has 175 parts, none static, and with `screws:[180,204,228,258]` no part is left out at any level. After the bake: 408 meshes, 170,416 triangles, 6.7 MB.

- **The submarine** is far too big for its pond: its yellow beak is stuck in one bank, with a plaster on it, and its tail hangs over the other. On top the captain searches the horizon, the lookout waves, somebody sunbathes, mops, fishes up a boot or eats an ice cream, the washing hangs on the aerial and a cormorant dries its wings on the periscope.
- **In front** a sign says VIJVER (pond), crossed out, and OCEAAN; the painter is still at it. Somebody salts the pond, a cardboard whale swims past with a pair of legs under it, two people in tyres make waves with a sheet, and a frog holds up the ducks.
- **On the right** a director with a megaphone (REGIE), a palm marked AFRIKA, a cow that takes the propeller for a brush, and somebody drying their hair behind it.
- **Behind** a herring cart, an angler who has hooked the propeller, a gramophone with sea sounds (GOLVEN), a gull on duty, two ladies who wouldn't miss it, and a child who holds up the sun. Its other side is the moon, for the evening.
- **On the left** a nurse for the beak, a tourist, and a snail that overtakes the ship.
- **Inside** the sonar says KWAK, the chart hangs upside down (WAAR?), the watcher at the periscope has seen a MONSTER! (the cormorant), the depth gauge stands at 1 M, there's pea soup, and the engine is somebody on a bicycle. In the bilge a mouse sleeps with a magnet: that's why the compass spins.
- **Under water** the diver of the wind turbine knocks on the hull. The sticklebacks have a navy of their own: a tin with a periscope (BLIK 7), a clog under sail and a ship in a bottle. A snail lets rooms, and under the hull lies the notice that would have saved a lot of trouble: no ships.
- **In the soil** frogs make the foam and mice the waves, Mole & Son come to jack up the beak, a rabbit types out what the submarine says (BLUB), a hedgehog bottles sea air, a mole sells souvenirs (IK WAS OP ZEE), a class learns that a pond is no ocean, a snail brings the post, and two mice watch a goldfish.
- **The last ones:** under the bed of the pond is the travel agency of the eels, who swim to the Sargasso Sea every year. It has a tram to the ocean (LIJN 7, 7 minutes) and a model that proves the submarine would fit (PAST WEL). Nobody has ever asked them. Underneath it all, eels follow the signs: OCEAAN, 82 KM.
- **How it comes apart:** the crew and the village first, then the tower and the decks, the hull in panels round the rooms, the water, the banks with their burrows, the pond bed, and the eels.
- **The look:** `look:'pond'`, a misty summer morning with poplars, a steeple and a mill. The palettes are the seasons: a red submarine in summer, yellow in autumn, blue-green among pink blossom, and dark blue in the snow.

What it taught:

- **A big calm shape carries a crowd.** The hull is one colour with one word on it, so forty small jokes round it stay readable, on a phone too.
- **A tilted thing needs its own frame.** Everything on board is placed in one matrix (`U`, turned 7 degrees), with its own helpers for screws and proxies, so no line of the build script has to know about the angle.
- **A cover needs height over every screw it hides.** The decks lie on small pads of the hull that lift the screws to one level; without them the curve buried half of the pad's edge and the ribs lost their screws.
- **Low things under a floor** are easiest when they reach to 0.02 under it: a screw there counts as hidden, one a bit lower is neither free nor hidden.
- **Water plants need a colour of their own.** With the willow's leaves in the same material, autumn turned the pond bed orange and blossom made it pink.
- **Signs in low burrows** go behind an empty spot, not behind an animal, and no higher than two thirds: the rim hides the top from the start view.
- **For the kit:** `dweller()` and `nook()` for burrows with a frame of their own, `cosy()` for roots and a shelf, `wallboard()` for a sign that catches the light, `eel()`, `fish()` for a stickleback, and `being()` with a sailor's hat and shirt.

<!-- slot: classroom -->
### The classroom

`classroom.py` is a new model (29 December 2026), a room with a corridor on its left and a school yard behind it. **The story:** the papier-mâché volcano for the science fair turns out to work. No hand work yet, so running it again is safe. It has 157 parts, and with `screws:[168,192,225,258]` no part is left out at any level. Nothing is static.

- **The volcano** (PROEF 7: VULKAAN) stands on four tables pushed together, higher than the walls. Where the paint didn't reach you see newspaper and tape. Pencils and a shoe fly along in the smoke, and a pigeon sits on top of it.
- **In the volcano** live fire salamanders. Downstairs a stoker feeds the boiler (its gauge goes from DRUK to DRUK to DRUK: pressure, and busy), one lies in a bath of lava, and one on the sofa reads TE HUUR (to let). Upstairs is the kitchen, with a cauldron, baking soda and vinegar.
- **The class:** the maker holds up HET WERKT!, the jury gives a 10, a 10 and BRAND! (fire), and the teacher on her desk a 10-. On the board stands *Wat kan er misgaan? 1. Niets* (what can go wrong? nothing). Two row a desk over the lava with rulers, one toasts marshmallows, one sleeps through it, one has had a hand up for an hour (may I go to the toilet?), and one sits under the table with the fire extinguisher (OP, empty). The boy with the potato battery had first prize until just now.
- **In the corridor** the caretaker has just mopped, and the lava comes out of the door with a hamster in its ball. The tortoise that beat the hare, still with its laurels and its number 1, was sent for water because it's the fastest. The boy on the chair has written *Ik mag niet overdrijven* (I must not exaggerate) eight times.
- **In the yard** the head counts the class and has one too many: the skeleton from the biology cupboard. Toddlers bake cakes of the lava that comes out of the window. The wall says ROOKVRIJ SCHOOLPLEIN (smoke-free). The school is called De Papegaai, and the parrot is out: VRIJ!
- **In the soil** the ants have a school under the floor. The teacher calls the register: MIER, MIER, MIER. Their lunch is somebody's sandwich, and a sign forbids magnifying glasses. There's a library for bookworms, a lunchbox from 1997 with a mayor, and last year's volcano (PROEF 6, *niet doorvertellen*: tell nobody). In the deepest room it's parents' evening: 4000 children, 1 mother, and all the reports.
- **Underneath** is what's underneath every school table: chewing gum, and a sign against it.
- **How it comes apart:** pigeon, smoke and fountain, then the lava streams that hide the screws of the twelve panels, then the lodgers and their floor, the board, the tables, and the linoleum below them. The pools of lava, the raft and the people hide the floor's screws; the bricks and tiles outside hide those of the walls.
- **The look:** `look:'school'`, a light morning with an alphabet, a window and a map of the world's volcanoes. The palettes repaint the volcano, the lava (orange, lime, pink, gold), the walls and the floor.

What it taught:

- **Something round in the middle of a room points at every wall.** The panels of the volcano waited for the map, the window and the wall, and those for the panels. What hangs on the walls now has its screws where the ray misses the cone, and a panel that faces the wall has its screws low or to the side.
- **A cover on a curved surface can be wider than it looks.** The streams are narrow, and their edges run thin, so a hidden screw needs more than there is to see. The collision shape is a plain curved slab, at least 0.19 to each side and a bit into the panel under it.
- **Two boxes in one collision shape shouldn't share a face.** The game counts the surfaces that a ray crosses and leaves out the second of two at the same distance, so the count is off by one. Let them overlap with faces that don't line up, or stack them.
- **Lettering outgrows its sign.** `words(..., fit=w)` makes a line as much smaller as it takes to fit.

*For the kit:* `words()` with `fit`, `salamander()` and `ant()` (both 0.5 high, with arms where you want them), and `skeleton()`, all in `classroom.py`.

<!-- slot: balloon -->
### The hot-air balloon

`balloon.py` is a new model (29 December 2026), a slice of a village square with its church. **The story:** the *Leeuwerik* (skylark) got stuck on the church spire in the middle of the mayor's speech. It leaks, and only the hot air of that speech keeps it up, so nobody dares to interrupt him. The bell-ringer hands them tea. No hand work yet, so running it again is safe. It has 172 parts, and with `screws:[180,204,228,258]` no part is left out at any level. Nothing is static.

- **The mayor** speaks into a horn marked GEBAKKEN LUCHT ("fried air", Dutch for hot air), and a hose takes it up to the balloon. The balloon's anchor has fished his hat off. The speech runs down the stand, across the square and over the edge: PAGINA 7 VAN 77. All of this is for a new bench (NIEUW BANKJE), with its ribbon still on. The village stands with aching feet, and only a cat sleeps on it.
- **In the square** everybody waits: a couple asleep against each other, a knitter whose scarf has grown metres long, a child on somebody's shoulders, a boy in the linden with binoculars, a photographer with a cobweb between the legs of the camera, an ice cart that sells soup by now (IJS is crossed out, SOEP), a dog that ate pages 2 to 5, and the fire brigade with a jumping sheet, in which the rubber duck has landed. The painter from the canal houses paints the balloon while the girl with the pearl earring poses, and children build the church out of the ballast sand.
- **In the basket** are the balloonists of 1783, a sheep and a duck. The third, a rooster, is why they're stuck: he's inside the envelope with flowers, next to the golden weathercock. Around him floats everything the mayor has said so far, as speech balloons (BLA, NOG ÉÉN DING, TOT SLOT (DEEL 7)).
- **The tower:** at the bottom a boy hangs on the bell rope to end the speech, but the bell wears a knitted tea cosy. In between lives the bell-ringer, with a bed, a stove and a baker's peel long enough to reach the basket.
- **The church** has an organist asleep on the keys, three pews of people who came in to sit down, a vicar with a crossword and a goldfish in the font. Under the roof live barn owls (*kerkuilen*, church owls) in nightcaps, with the balloons that children lost, and the notice the bats left: VERHUISD, TE VEEL LAWAAI (moved, too noisy).
- **Behind the church** wait the couple the mayor was going to marry at eleven: a snail on the cake, a tandem that has grown over (NET NIET GETROUWD, just not married), and a gravestone that says *hier rust niemand bij dit lawaai* (nobody rests here with this noise).
- **In the soil:** a church mouse on a heap of gold with the sign ARM (as poor as a church mouse), seven dormice (*zevenslapers*) who never slept so well, a hedgehog with a tea bag in the ground water under the village pump, and the mayor of the moles, who opens a matchbox bench and is done in one sentence: KLAAR.
- **In the crypt** the bats have their balloon club (LES 1: OP = NEER, up is down). There's a skeleton in the cupboard, a mouse that tastes the altar wine, and a stone knight with his fingers in his ears. He lies on DE VORIGE SPREEKT NOG: under him the previous mayor is still speaking.
- **Underneath** hang the balloons of the bats. For them that's up.
- **How it comes apart:** the band round the balloon hides the screws of its sixteen panels, and the balloon comes off before the spire, the bells and the tower. The roof hides nothing but keeps everything under it waiting, then the floor of the owls, then the pews and the walls. The people hide the screws of the square, and the square those of the soil and the crypt.
- **The look:** `look:'village'`, a spring day over the tulip fields, with other balloons far away that did not get stuck. The palettes repaint the balloon, the church and its roof, and the season: summer with red roof tiles, blossom, and a golden autumn.

What it taught:

- **A screw exactly under the ridge of a roof has two roofs over it,** and one under two covers is neither hidden nor free. Everything in the church and under its roof stands 0.04 off the middle.
- **A leaning thing needs a look at every sideways screw.** The balloon leans 14 degrees, so a screw at the back of its ring looked down at the roof and waited for it, while the roof waited for the balloon. The game then drops parts all over the model, so look for one screw, not for ten.
- **The start view belongs to the story.** From the right, the balloon hid the spire it was stuck on. From the left you see both, and the tea.
- **Thin rooms need low things.** In a cellar of 0.9 a thing can't be higher than 0.74, or its screw has less than the 0.13 it needs.
- **`Shape.tube()` twists** where a line turns past the vertical: a hose looks pinched there. `pipe()` in this script carries its frame along.

*For the kit:* `body()` (somebody with a nod, a tilt, shut eyes and a mouth, standing or sitting, drawn on any part) with `nightcap()`, `brim()` and `cap()`; `pipe()`; `bubble()` for speech balloons; `hang()` for things under the foundation, drawn upside down; the lip round a burrow in `soils()`; `wall()` with church windows; and the small animals `mouse()`, `mole()`, `batty()` and `owl()`.

### Looking around a model

Big and long models made the camera the problem: the house's fence and plants were hard to get into focus, and a long ship's ends are far from the point the view turns around. Since 29 November 2026 (in `game.js`):

- **Double-tap** the model: the view turns around that spot and comes closer (`focusAt`). Double-tap beside the model to see all of it again. A tap on a screw still just unscrews it.
- **Pinch and the mouse wheel zoom towards** the fingers or the pointer (`zoomAt`), not the middle, and you can zoom in closer than before (to about 4 units).
- **Two fingers** (or the right mouse button, or shift and drag) move the view; the turning point stays inside the model's box (`clampTarget`), so either end of a long model can be the middle.
- **The view button** goes back to the starting view and frames what's left of the model (`resetView`), so the last parts aren't small in a corner. **The flip button** above it looks from below, and back.
- **The starting view** frames the boxes of the parts instead of one sphere around everything (`frameDist`), so long models fill more of the screen; a model can set its own starting angle (`view` in `real.js`).

### The screws

The 3D view has its own screw (`SGR` in `game.js`): a domed head with a deep Phillips recess, and a threaded steel shank that shows while it turns out. Head and recess are one mesh. Its vertex colours darken the recess towards the bottom and dim the reflections there too (`dimSpecular`), standing in for the shadow inside. The 2D view keeps its flat, cartoon screw.

How to move around a model is under [Looking around a model](#looking-around-a-model).

### The hub's card

*Built 2026-12-05, new house 2026-12-29.* Unscrew's card in the hub is a still from the 3D view, because the house is what sells the game: `games/unscrew/cover.webp` (1080 × 540, 61 KB), the medieval house big on the right with a piece of its ridge just flying off, under two light gradients so the card's dark text stays readable (`.g-uns` in the hub's `index.html`; it shows the picture from `right 25%`, so a wide card crops the street rather than the chimney).

`npm run unscrew:cover` (`scripts/unscrew-cover.mjs`) loads the real game in a headless browser and plays the house in free play (normal, salt `cover`, which gives Blender's own colours), with the HUD hidden and the game's `availRect()` pointed at the right 64% of a 540 × 270 page at 2×. The camera is turned a little from the start view, brought in to 0.62 of the game's fit and aimed 0.7 above the model's middle, so the front of the street runs off the bottom. It then taps four free screws on the roof, in four colours, 90 ms apart; the first strip they held lifts off. The page's clock is Playwright's (paused, stepped frame by frame) and Math.random is seeded (it turns the screws), so a run gives the same 36 candidates, 16 ms apart, into `test-results/unscrew-cover/` with a `sheet.html`; `--pick <n>` makes candidate n the cover (now 24).

**Rerun it** when the house, the screws or the studio light change, and look whether 24 is still the best. A change to `finalize()` or free play's settings moves the screws: then look through the sheet again.

### Known limits and next steps

- **File size.** `owl.glb` is 1.3 MB and about 70,000 triangles; `house.glb` is 3.7 MB and about 74,000 triangles, mostly because flat-shaded boxes need their own vertices per face; `corvette.glb` is 1.0 MB and 20,000 triangles; `carrier.glb` is 5.1 MB and 117,000 triangles, mostly the finer curved panels, their bevels and the baked vertex colours (budgets in [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md#budgets)). Mesh compression (meshopt or Draco, and a decoder in the game) would shrink both a lot. `room.glb` is 6.9 MB and 178,000 triangles, `arcade.glb` 3.4 MB and 86,000, `shuttle.glb` 5.2 MB and 145,000, `harbourcrane.glb` 4.8 MB and 116,000, `mill.glb` 5.1 MB and 111,000, `watertower.glb` 5.2 MB and 119,000, `castle.glb` 6.2 MB and 132,000, `steamtrain.glb` 5.0 MB and 119,000, `cottage.glb` 5.9 MB and 138,000, `villa.glb` 3.9 MB and 96,000, `fireengine.glb` 4.5 MB and 111,000, `canalhouse.glb` 6.4 MB and 137,000, `camper.glb` 4.7 MB and 126,000, `kitchen.glb` 5.7 MB and 141,000, `windturbine.glb` 5.2 MB and 144,000, `pagoda.glb` 6.4 MB and 151,000, `cake.glb` 5.4 MB and 160,000, `robotdog.glb` 5.4 MB and 140,000, `robot.glb` 5.2 MB and 130,000, `giraffe.glb` 5.6 MB and 168,000, `burger.glb` 5.5 MB and 168,000, `rover.glb` 5.0 MB and 148,000, `lighthouse.glb` 6.5 MB and 170,000, `turtle.glb` 5.4 MB and 147,000, `airport.glb` 5.3 MB and 150,000, `pitstop.glb` 6.0 MB and 178,000, `funfair.glb` 6.2 MB and 168,000, `station.glb` 7.4 MB and 178,000, `livingroom.glb` 6.1 MB and 151,000. Since the castle, `export_glb` stores the baked shading in 8 bits instead of 16 (`slim`), which saves 4 bytes per vertex: about 0.7 MB for the castle. The older models get it the next time they're exported. Each loads the first time a level needs it.
- **Drawing the house is heavy.** With every screw in place it was about 1,950 draw calls (fewer now, with fewer parts and screws) and 700,000 triangles a frame (shadows included), against about 400 for the owl. Untested on a slow phone. Helpers if it stutters: draw only when something changes (the game draws every frame now), drop the screws' shadows, or merge each part's decoration into fewer meshes.
- **Progress within a level isn't saved.** A house level takes a while; leaving the game halfway starts the level over.
- **Look.** The game lights models with its own light (`LOOKS` in `game.js`: the studio, `look:'space'` for ships, `'arcade'`, `'orbit'`, `'harbour'`, `'polder'`, `'desert'`, `'valley'`, `'alps'`, `'woodland'`, `'riviera'`, `'city'`, `'canal'`, `'lakeside'`, `'home'`, `'offshore'`, `'temple'`, `'patisserie'`, `'suburb'`, `'workshop'`, `'savanna'`, `'picnic'`, `'mars'`, `'nightcoast'`, `'derby'`, `'airport'`, `'circuit'`, `'funfair'`, `'station'`, `'party'` or `'bedtime'`) and plain materials, with baked shading in the vertex colours where a model has it (`bake_shading`), so a model can look flatter in the game than in a Blender render. Textures aren't used yet: export leaves out texture coordinates.

## Blender MCP setup

Done on the laptop on 23 November 2026:

- Blender 5.3.0 installed with winget.
- uv installed. It runs the MCP server.
- The community add-on [MCP for Blender](https://github.com/ahujasid/blender-mcp) installed and enabled in Blender.
- A `blender` MCP server added to Claude Code's user settings.
- Blender switched from Vulkan to OpenGL, because the Intel Iris Xe driver (March 2023) gave a black window.

Not tested yet: Claude actually controlling Blender. Laptop settings don't carry over, so the desktop needs the full setup below.

## Desktop setup

The quickest route is to install Blender yourself, then open Claude Code in this repo and say: *"Set up the Blender MCP connection from docs/UNSCREW-BLENDER.md."* Claude can do steps 2 to 5 for you. These are the steps if you do it yourself, in PowerShell:

1. Install Blender: `winget install --id BlenderFoundation.Blender -e`. Open it once and close it again, so it creates its settings folder.
2. Install uv: `winget install --id astral-sh.uv -e`. Then open a new terminal so `uvx` is on your PATH.
3. Install the add-on into Blender: `uvx mcp-for-blender install-addon`.
4. Register the server with Claude Code: `claude mcp add --scope user blender -- uvx mcp-for-blender`. Check it with `claude mcp get blender`.
5. In Blender, go to Edit > Preferences > Add-ons, search for *MCP*, and tick **Interface: MCP for Blender**.
6. In the 3D viewport, press **N**, open the **MCP for Blender** tab and click **Start MCP Server**. It listens on `localhost:9876`.
7. Restart VS Code, so Claude Code picks up the new server and the new PATH. In a new conversation, run `/mcp`. Blender should be listed with its tools.
8. First test: ask Claude to *"add a red cube to the Blender scene"*. If the cube appears, it works.

Save your Blender file before each session. The add-on runs any Python that Claude sends.

## Troubleshooting

| Problem | Fix |
|---|---|
| Blender's window stays black | It's usually the Vulkan backend on an old GPU driver. Start Blender with `--gpu-backend opengl`, or set Preferences > System > Backend to OpenGL. Updating the GPU driver is the better fix. |
| `uvx` not found | Open a new terminal or restart VS Code after installing uv. Or use the full path from `where uvx` in `claude mcp add`. |
| install-addon can't find the add-ons folder | Open Blender once first. Or set `BLENDERMCP_ADDONS_DIR` to `%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons`. |
| `/mcp` shows Blender, but every tool call fails | Blender isn't running, or its server isn't started. Click **Start MCP Server** in the N panel (port 9876). |
| No Blender tools in Claude Code | MCP servers load when a session starts. Restart VS Code and start a new conversation. |
| `pip install bpy` finds no version | `bpy` only exists for one Python version per Blender release: 5.3 needs Python 3.13. |
| A model shows no screws on some parts | Open the inspector (`?models=<name>`) and turn on *Unused slots*. Usually the slots face down, sit too close to another part, or the cover over them is too thin. |
| You want to check scripts before they run | Add `BLENDER_MCP_SAFE_MODE=1` to the server: `claude mcp add --scope user blender -e BLENDER_MCP_SAFE_MODE=1 -- uvx mcp-for-blender` (remove the old one first with `claude mcp remove blender -s user`). |

There's also an official Blender Lab add-on, the one behind Anthropic's Blender connector. It installs from [blender.org/lab/mcp-server](https://www.blender.org/lab/mcp-server/), but there are no documented setup steps for it in Claude Code, so this doc uses the community add-on.

## Sources

- [MCP for Blender README](https://github.com/ahujasid/blender-mcp)
- [Using the Blender connector in Claude](https://academy.claude.com/tutorials/using-the-blender-connector-in-claude)
- [Claude Code MCP docs](https://code.claude.com/docs/en/mcp)
