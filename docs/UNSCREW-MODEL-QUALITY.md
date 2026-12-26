# Unscrew model quality

This page sets the bar for Unscrew's 3D models and explains how to reach it. **[The standard](#the-standard)** says what a finished model is. **[The method](#the-method)** says how to make it look that way, and **[Checking it](#checking-it)** how to see whether you got there. The rules that make a model a good puzzle are in [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md#what-makes-a-model-play-well).

The aim isn't photo-realism. It's a small, complete, believable world that you'd want to look at even without the puzzle, that the bright screws stand out on, and that still runs on a phone.

## The standard

*Set on 26 December 2026.* Every new model has to be as good as these five: the [harbour crane](UNSCREW-BLENDER.md#the-harbour-crane), the [airport](UNSCREW-BLENDER.md#the-airport), the [pit stop](UNSCREW-BLENDER.md#the-pit-stop), the [funfair](UNSCREW-BLENDER.md#the-funfair) and the [train station](UNSCREW-BLENDER.md#the-station). They are the **reference models**. Before you start one, look at them in the inspector and read the script of the one closest to your subject; `station.py` uses the whole kit. For a room, look at the [bedroom](UNSCREW-BLENDER.md#the-bedroom) and the [living room](UNSCREW-BLENDER.md#the-living-room), the first two made to this standard, and start from `unscrew_rooms.py`.

![The harbour crane, the airport, the pit stop and the funfair](images/unscrew-standard-family.webp)

### What every model has

1. **A world, not an object.** A slice of a place, cut out like a piece of cake: the subject, the ground it stands on, what's under that ground, and who is there. Not a crane, but a quay with a ship being unloaded. A subject that floats (a spaceship) is its own world: then the inside does this work.
2. **One subject that you recognise at once,** by its outline alone: the crane, the plane, the Ferris wheel, the shed with its clock tower. It takes up the most room and the view to it is clear. Two or three smaller things of different heights stand round it.
3. **A story in one sentence.** Something is going on, and it's a little absurd: *nothing leaves, because of badgers*; *a race car lies third, behind a snail and a bath tub*; *the lighthouse went out because a mouse pulled out the plug*. The story decides who is there and what they're doing. If you can't write the sentence, don't start.
4. **People and animals who are doing something.** The airport has about thirty, the station about forty. Each has a pose, an outfit and a reason to be there: running late, asleep on a suitcase, holding the drill. Nobody just stands. Several of them are small jokes that you only get when you come closer.
5. **Every side is finished.** Front, back, left, right and underneath. The back is a different view with things of its own (the station's garden and signal box, the airport's fuel truck), not a blank wall. The cut faces of the ground show layers, stones and somebody's burrow. The underside has ribs, pipes or shells, and screws.
6. **The inside is as good as the outside.** Whatever can open is furnished: seats with passengers, machines in the nacelle, a hold with a cello in it. Taking the model apart is the game, so every layer you remove has to show something worth finding.
7. **Something to find, all the way down.** At least one surprise in each of these: behind a cover, inside the subject, in the cellar, in the soil. The best one is deep, so that the end is as good as the start.
8. **Lettering.** Names, signs and numbers in raised letters, in Dutch, short enough to read on a phone (KAAS, STILTE, GATE 7). The words carry half the jokes. Nobody has to read them to play.
9. **It belongs to the family.** Names, numbers and characters come back from one model to the next (below).
10. **Its own light, backdrop and four palettes.** A `look` that fits the story (time of day, weather, what's on the horizon), and the colours from Blender plus three others that each make a different mood, not just another tint.

### Three distances

The level of detail means that the model holds up at every distance the player can reach. Check all three.

| Distance | What you see | What has to be there |
|---|---|---|
| **The whole model** on a phone | Outline, colour, the subject | A clear silhouette, three to five large areas of colour, calm surfaces between the busy spots |
| **Halfway,** a third of the model on the screen | Who's there and what's happening | Figures with a pose, readable signs, furniture, vehicles with doors, wheels and lamps, joints in the paving, courses of brick |
| **Close,** one figure or window | How it's made | Rounded edges, straps on a suitcase, a handrail with posts, bolts, window frames with depth, no part that turns out to be a bare box |

![The station from the front, from the back and from below; its platform, the badgers in its soil, and the airport's cabin when it's opened](images/unscrew-standard-closer.webp)

*The station from the front, the back and below; its platform; the badgers in its soil; and the cabin of the airport's plane, opened.*

**How much detail is enough?** On the reference models a part carries about three meshes of decoration (`deco`) on average, often with many small things in one mesh (counted before `mix_colours()` merges them). If a part is a plain box with a colour, it isn't finished: a wall has windows, a skirting and something on it; a crate has battens and a label; a floor has joints. Detail still gathers in clusters, with calm areas between them ([Design before modelling](#1-design-before-modelling)).

### In numbers

What the five reference models have, measured on 26 December 2026. A new model of a whole place lands in or near these ranges. A smaller subject may have fewer parts (the arcade cabinet has 42), never less finish.

| | Reference models |
|---|---|
| Size, in game units (wide × deep × high) | about 9 to 10 × 7 × 7 to 9 |
| Parts | 129 to 179, none of them static |
| Screws on easy / normal / hard / expert | 138 to 180 / 174 to 201 / 210 to 228 / 240 to 261 |
| Parts left out | none, at every difficulty |
| Screw slots facing down | 18 to 26 |
| Materials | 50 to 72 |
| Palettes | 4 |
| Triangles, meshes, file | see [Budgets](#budgets) |

### The family

The models share one world, and noticing that is part of the fun. Keep it going:

- **Vehicles are named after birds:** the ship *Zwaluw* (swallow), the plane *Gierzwaluw* (swift), the train *IJsvogel* (kingfisher), the race car *Slechtvalk* (peregrine falcon). The windmill is *De Ekster* (magpie), the campsite *De Kraai* (crow).
- **The number is 7:** HAVEN 7, gate 7, platform 7, SEINHUIS 7, car number 7.
- **There's a rubber duck somewhere.** It started in a container marked BADEEND on the harbour crane and has since been through the airport's scanner, the pits and the funfair.
- **Characters travel.** The captain of the *Zwaluw* flies on the *Gierzwaluw*, whose own captain takes the train. The cat from the airport's basement sits on the platform.
- **Animals live under the ground** and run a small version of what's above it: moles with an airport, mice with a metro, hares with bumper cars.
- **The humour is kind.** Nobody is hurt or laughed at. Everything is our own design: no real brands or logos, and no characters that belong to somebody. Old stories are fine (Little Red Riding Hood, Don Quixote).

### What isn't good enough

- A subject on an empty tile, or one that's only interesting from the starting view.
- Rooms that turn out to be empty when the roof comes off, or a core that's a solid block.
- Figures in a row with their arms down; the same prop three times without a reason.
- Decoration without a subject: a lot to see, and nothing you'd remember. The story comes first.
- Detail that costs the puzzle: a part left out, so many hidden screws that the outside is bare, a view full of things in front of the subject.

The older models are not all at this level. The owl, the corvette and the house are from before the baked shading. They stay as they are until somebody remakes them: take the references as the example, not the older models. And when you find a weak spot in a reference, mend it. On 26 December 2026 the back of the funfair's ghost train was one large plain wall; it's the staff's side now, with a story of its own.

### Other games

Other games make models in Blender too, some with this kit (the coin dozer, for example). What travels is the look: the story, the three distances, rounded edges, baked shading, the palette of soft, slightly muted colours. The numbers don't: a part count or a file of 6 MB makes sense only when one model is the whole level. Give each game its own budget in its own doc.

## Why a model looks amateur

The method below was worked out on the alien carrier on 29 November 2026 (before and after are under [The carrier as an example](#the-carrier-as-an-example)). The tools are in `blender/unscrew/unscrew_kit.py` (`bevel`, `Details`, `bake_shading`), `games/unscrew/game.js` (`LOOKS`) and `scripts/unscrew-shot.mjs`.

What gave the carrier its "made by an intern" feel, roughly in order of how much each one counted:

1. **No scale.** One smooth body with a few big windows: nothing small tells the eye how big the thing is, so a warship reads as a bath toy. Size comes from many small, repeated details: rows of tiny windows, hatches, vents.
2. **Detail at one size, spread evenly.** A line on every seam, panels all the same size. Good hard-surface design has calm areas, medium shapes and a few spots of dense detail.
3. **Detail stuck on instead of built in.** Glowing strips lying on the hull where real armour has grooves.
4. **Razor-sharp edges.** No edge catches a highlight. The strongest "made by a computer" signal.
5. **One flat colour per part.** No darkening where parts meet, no worn edges, no dirt.
6. **Light that doesn't suit it.** A glossy spaceship in a bright photo studio over a pale background looks like plastic, however good the mesh.

## The method

Do the steps in this order: each makes the next easier to judge. Take screenshots after every step (see [Checking it](#checking-it)).

### 1. Design before modelling

- **Write a short brief** in the model's section of [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md): the story in one sentence, what it is, how big it is in real life, what makes it look the way it does, who is there, what's on each side and underneath, and what there is to find on the way down. Hold it against [The standard](#what-every-model-has) before you build. Look at real references (aircraft carriers, submarines, industrial machinery, concept art) for how panels, hatches and lights are laid out.
- **Silhouette first.** The outline alone, as a black shape, should say what it is. Get the big shapes right before any detail.
- **Plan where detail goes:** roughly 60% calm surface, 30% medium shapes, 10% dense detail, in places that make sense (around engines, hatches, the bridge, along the decks). Detail spread evenly reads as camouflage.
- **Plan the scale cues:** what's small and repeated (windows, hatches, rungs, rivets) and how big a person would be next to it.

### 2. Rounded edges: `K.bevel(obj, width)`

A Bevel modifier that rounds every edge sharper than 35° (applied at export). The carrier's panels use 0.035. Keep the width below a third of the thinnest wall, and leave proxies alone. `Shape.box()` already chamfers its edges (`bev`), and `Shape.cyl()` can (`bev=`).

Screws are checked against the bevelled mesh, so run the screw report afterwards (`npm run unscrew:models -- <name> --drops`). On the carrier nothing changed.

### 3. Grooves, not glowing lines

Leave a real gap between panels (the carrier: 0.5° around the hull, 0.008 along it). With the bevel and the baked shading, each seam becomes a dark groove, as on real armour. Glow goes where light would be (windows, engines, weapons, a few accents), not on every seam.

### 4. Surface detail: `K.Details`

A collector for small decoration on any curved surface, given as `surf(a, b) -> (point, normal)` (a hull at length and angle, a wing at span and chord):

| Call | What it makes |
|---|---|
| `scatter(host, surf, a0, a1, b0, b1, count, mats, avoid=..., keep=..., vent_mats=..., clusters=1)` | Access hatches (and a share of vents) gathered around one or two random spots per panel, sized in steps of 0.1 like standard parts, clear of screws and of whatever `keep()` rules out |
| `window_row(host, lit, dark, surf, a0, a1, b)` | A row of small windows, about 30% of them dark. A ship that's lit everywhere looks fake |
| `vent(host, frame, slat, surf, a, b, la, lb)` | A grille: a dark frame with slats |
| `patch(host, mat, surf, a0, a1, b0, b1)` | One thin plate lying on the surface (a flap line, a stripe) |
| `flush()` | Builds the meshes: everything of one material on one part is one mesh |

What makes it work:
- **Batching.** Hundreds of details cost one draw call per part and material, not one each. The carrier's 550 or so detail pieces are 111 meshes, and it ended up with only 27 more meshes than before, because the glowing seams it lost were meshes too.
- **Keep clear of screws.** Pass `avoid=K.screw_points()` and call it after the screws are placed: a hatch under a screw head looks wrong. Decoration blocks no screw rays, so the puzzle doesn't change.
- **Mostly the panel's own colour.** A hatch shows by its relief and the shading baked around it. Contrasting hatches everywhere look like camouflage. Use palette keys only, so palettes keep working.
- **Seeded.** `Details(seed=...)` places the same details every build.

### 5. Materials

- **Painted metal is rough:** roughness about 0.45 to 0.55, metalness about 0.3. Below 0.4 it looks like glossy plastic.
- **Glow sparingly.** It reads much better on a dark backdrop, and less is more.
- **Material names are palette keys.** Add a new one only if every palette in `real.js` gives it a colour, or it keeps its Blender colour in every palette.

### 6. Baked shading: `K.bake_shading()`

Bakes light and wear into every mesh's vertex colours, which the game multiplies with the material colour (so palettes still work):
- **Ambient occlusion over a short distance** (0.32): darker where pieces meet and in grooves. It's short on purpose: a room inside a hull would otherwise be pitch dark when the hull comes off.
- **Lighter convex edges:** worn paint catching the light.
- **Blotchy grime** from noise, so no surface is one flat colour.

Three things it can do for you:
- **Grain.** `grain={'oak': ((9, 0.9, 1), 0.22)}` adds streaks to a material, noise stretched along the object's own axes: wood, wicker, woven cloth. Every board gets its own pattern.
- **Paint without a smudge.** Flat art a hair above a surface (the arcade's side art) would darken the surface around it. Set `obj['decal'] = 1` on it and it casts nothing.
- **No shadows of things that aren't there.** Pieces with `minCx` are missing on easy levels, so they darken only each other, never the floor or the bed under them.

Call it last, just before saving and exporting: it applies every modifier first. Glowing materials are left alone. It takes about 10 seconds for the carrier.

**It needs vertices to work with.** Shading is stored per vertex, so a big face gets only its corners' values. The carrier's panels went from a vertex every 0.3 along the hull to every 0.2 (and every 4° around it instead of 6°). Make large curved surfaces about that fine. Small flat boxes are fine as they are.

### 7. Soft things and rooms

Rooms need shapes that boxes can't give. These are in `unscrew_kit.py` since the first bedroom (24 December 2026). What only rooms need (walls with openings, windows, floors, animals that stand up) is in `unscrew_rooms.py`, under [The living room](UNSCREW-BLENDER.md#the-living-room):

| Helper | What it makes |
|---|---|
| `Fine` | A `Shape` that keeps a second, simple shape for the screw rays (`px`). `box(..., step=0.3)` cuts the visible box into a grid so the baked shading has vertices to work with; `look(fn)` draws something that only the eye sees, so a teddy or a quilt can stand on a plain box |
| `sheet` | Cloth from a grid of points: a duvet, a throw, a curtain |
| `pillow`, `torus`, `blend` | A cushion, a ring, and round lumps melted into one body (animals) |
| `letters` | Raised text in Blender's own font |
| `Curve`, `shell`, `hoop`, `turned` | For hulls and round machines: a smooth line through a few measurements, a curved slab between two surfaces, a hollow ring (nozzle, tyre) and a solid turned shape, in any direction |
| `skin` | Paint: a sheet of two triangles per cell just above a surface, for tiles, stripes and markings. Much cheaper than `Details.patch` |
| `Build` | The bookkeeping of a build script: materials, names, `part`, `deco`, `scr`, `anchor` and `save` |

Cloth looks right when its normals follow the fall of the cloth: over a corner, a duvet is one round skirt, not two sides that meet in a crumpled point.

### Building materials

Since the windmill the kit has helpers for old buildings (the section "building materials" in `unscrew_kit.py`). They make geometry, not textures, so they catch light and shadow:

- `slates(...)`: separate bricks, shingles or slates on any surface, in several colours, each a little crooked;
- `thatch(...)`: overlapping courses of straw or reed with a ragged edge;
- `bar(...)` and `bolts(...)`: beams between two points, rows of bolt heads;
- `spokes(...)`: the spokes of a wheel; `figure(...)`: a little person to dress up;
- `bend(...)`: wraps lettering or a panel round a tank;
- `round_slates(...)`: tiles for a cone or a round tower, fewer in each course towards the top;
- `crag(...)`: a rough rock face from a box; `horse(...)`: a horse, with or without a saddle.

`figure(..., half=0.17)` makes the person's collision shape wide enough to hide a screw under the feet. `B.join()`, called before `bake_shading`, merges decorations of one part that share a material, to save draw calls.

### Houses, gardens and glass

Since the cottage and the villa the kit also has (the section "houses and gardens" in `unscrew_kit.py`):

- `bx(...)`, `solid(...)`: parts with a plain box for the screws; `solid` takes functions that draw what you see. `sb` is a plain box for decoration, `decal(o)` marks paint;
- `person(...)`: `figure()` with a screw on the head, turned any way, and a function that adds hair, hats and clothes;
- `leaf`, `foliage`, `climber`, `tufts`: a leaf, a tree's crown, a climbing plant with blooms, and grass;
- `slab`, `strata`, `hollow`: a piece of land with any outline, layers in its cut face, and a burrow in it;
- `flat(o, ex)`: an upright wall as a surface for `slates` and `climber`.

### Streets, vehicles and people

Since the fire engine and the canal houses the kit also has (the section "streets, vehicles and who's in them" in `unscrew_kit.py`):

- `folk(...)`: a passer-by in one line: coat, trousers, height, hair (`'short'`, `'long'`, `'tails'` or `'bun'`) and where the hands are; `human(...)` is a figure as decoration, for a driver or somebody in the bath;
- `cat(...)` and `bicycle(...)`: a cat in several poses, and a bicycle with a crate;
- `text(...)`: lettering on any surface; `stripes(...)`: slanted warning stripes; `joints(...)`: the joints between paving stones;
- `at_`, `facing`, `place`: put a shape somewhere, turned or facing a direction.

`figure()` draws a forearm by itself when a hand is far from the shoulder, so hands don't float.

Since the camper van and the kitchen there's also a section "things that stand around, and bodywork":

- `thing(...)`: a loose object in one call: it stands on its host, covers a screw there, has a screw on top (`at=False`: only what stands on it hides screws) and holds up others with `more`;
- `strip(...)` and `ringed(...)`: curved bodywork panels on one shared surface, whole or with a round-cornered opening for a window or a wheel;
- `soil_face(...)`: layers and stones on the cut side of the ground; `fir_tree(...)`: a fir of drooping skirts;
- `apron(...)`: an apron that follows the belly of a figure.

Since the robot and the giraffe there's also a section "limbs, coats and small machinery":

- `Limb(rows, side)`: the surface round a bent line, for a neck, a leg or an arm. `limb(u, t, d)` gives a point and its normal, `.shell(...)` a panel of it;
- `cells(...)` and `spots(...)`: the pattern of a giraffe's coat, laid over any curved surface;
- `loft(...)` and `looped(...)`: a closed body, or a closed ring, through a series of outlines;
- `gear(...)`, `heart(...)` and `span(...)`: a cog wheel, a heart, and evenly spaced numbers.

Since the burger and the rover:

- `sweep(...)`: a slice of something round, its cross-section swept between two angles, for buns, patties and domes;
- `tint(obj, fn)`: colour on top of the baked shading, by place and direction: a crust that browns towards the top, dust on a wheel. Call it after `bake_shading()`.

**Glass:** a fifth number in a material's entry is its opacity: `'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24)`. The game sees through it, it casts no shadow, and it darkens nothing in the bake. Use it as decoration on a part with a frame. Windows with nothing behind them stay solid, in a dark blue-grey.

### 8. The light: `look` in `real.js`

A model can bring its own light and backdrop: `look:'space'` (the carrier and the corvette) gives a starry sky without a ground, darker reflections, a stronger warm key light, a cool rim light from behind, and more light from below when the camera is underneath. Without `look`, a model gets the studio of the 2D view. The looks are in `LOOKS` in `game.js`. `look:'arcade'` is a dim games hall with neon in the background, where a screen and a sign can glow; `look:'orbit'` (the shuttle) has the stars with the curve of the earth below; `look:'harbour'` (the crane) is a hazy afternoon sky over water; `look:'polder'` (the windmill) is a wide Dutch sky over green land, `look:'desert'` (the water tower) a warm evening over sand, `look:'valley'` (the castle) a misty morning between wooded hills, `look:'alps'` (the steam train) a clear day with snowy mountains, `look:'woodland'` (the cottage) a misty wood of firs, `look:'riviera'` (the villa) late sun over the sea, `look:'city'` (the fire engine) a clear morning in town, `look:'canal'` (the canal houses) a row of gables across the water, `look:'lakeside'` (the camper van) late light over a mountain lake, `look:'home'` (the kitchen) a wall indoors with the sun on it, `look:'offshore'` (the wind turbine) a clear day at sea with a wind farm on the horizon, `look:'temple'` (the pagoda) a pink evening with a snowy mountain, `look:'patisserie'` (the layer cake) a pastry shop with striped wallpaper, `look:'suburb'` (the robot dog) a street of houses behind a hedge, `look:'workshop'` (the robot) a brick workshop with tall windows, `look:'savanna'` (the giraffe) a plain with umbrella trees and a snowy mountain, `look:'picnic'` (the burger) a park in summer, `look:'mars'` (the rover) a butterscotch sky over a crater, `look:'nightcoast'` (the lighthouse) a clear night at sea with a moon, `look:'derby'` (the turtle) race day in the hills with bunting, and `look:'airport'` (the airport) a clear afternoon by a runway, `look:'circuit'` (the pit stop) race day with full grandstands, `look:'funfair'` (the funfair) dusk over a fair, with bulbs overhead, and `look:'station'` (the train station) early morning over a town with a viaduct. A new one (a forest floor, a cave) is a new entry there and, for its backdrop, a `body.look-<name>` rule in `style.css`. Text that sits on the backdrop itself (level, score, progress) must stay readable on it: give a dark look `dark:true` and that text turns light (`body.look-dark`).

Not done yet: tone mapping (three.js r128 doesn't recompile shared materials when it changes, so switching it per level needs care) and bloom (a glow that spills).

## Budgets

Per model, loaded the first time a level needs it:

| | Aim | Ceiling: the heaviest reference model |
|---|---|---|
| File | about 5.5 MB | 7.4 MB (the station) |
| Triangles | about 120,000 | 178,000 (the pit stop and the station) |
| Meshes (draw calls before screws) | about 400 | 592 (the pit stop), but see below |

The aims date from the carrier, and most models since then are over one or more of them. The ceiling is what the standard costs at most today: **don't go over it, and stay as close to the aims as the model allows**. No test of the heavy ones on a slow phone has been written down yet; do that before raising the ceiling.

**Every new model uses the two steps that came with the station:** `K.cull_hidden()` after `B.join()`, and `K.mix_colours(ROOT, '<name>')` after `K.bake_shading()` ([how](UNSCREW-BLENDER.md#the-station)). They took the station from 773 meshes to 435, and the funfair from 646 to 422 and from 189,000 triangles to 168,000. With them a new model should stay under about 450 meshes. The older models could use both too.

Where the weight comes from: many small things in many colours cost meshes (the canal houses, the pit stop); everything round, soft or leafy costs triangles (the cake, the giraffe, the burger); separate stones and tiles cost both (the castle, the pagoda). Smooth, modern surfaces are light (the villa).

<details>
<summary>All models, heaviest first (measured from the <code>.glb</code> files on 26 December 2026, collision shapes left out; reference models in bold)</summary>

| Model | Parts | Triangles | Meshes | File |
|---|---|---|---|---|
| **pit stop** | 146 | 178,000 | 592 | 6.0 MB |
| **train station** | 179 | 178,000 | 435 | 7.4 MB |
| bedroom | 144 | 178,000 | 300 | 6.9 MB |
| lighthouse | 117 | 170,000 | 449 | 6.5 MB |
| burger | 120 | 168,000 | 394 | 5.5 MB |
| **funfair** | 158 | 168,000 | 422 | 6.2 MB |
| giraffe | 95 | 168,000 | 320 | 5.6 MB |
| layer cake | 132 | 160,000 | 417 | 5.4 MB |
| pagoda | 114 | 151,000 | 545 | 6.4 MB |
| living room | 148 | 151,000 | 346 | 6.1 MB |
| **airport** | 153 | 150,000 | 581 | 5.3 MB |
| Mars rover | 99 | 148,000 | 376 | 5.0 MB |
| tortoise | 99 | 147,000 | 413 | 5.4 MB |
| space shuttle | 122 | 145,000 | 376 | 5.2 MB |
| wind turbine | 109 | 144,000 | 388 | 5.2 MB |
| kitchen | 114 | 141,000 | 474 | 5.7 MB |
| canal houses | 124 | 140,000 | 541 | 6.4 MB |
| robot dog | 126 | 140,000 | 398 | 5.4 MB |
| cottage | 136 | 138,000 | 518 | 5.9 MB |
| castle | 136 | 132,000 | 539 | 6.2 MB |
| robot | 107 | 130,000 | 364 | 5.2 MB |
| camper van | 96 | 126,000 | 375 | 4.7 MB |
| steam train | 110 | 119,000 | 386 | 5.0 MB |
| water tower | 113 | 119,000 | 317 | 5.2 MB |
| alien carrier | 123 | 117,000 | 398 | 5.1 MB |
| **harbour crane** | 129 | 116,000 | 516 | 4.8 MB |
| fire engine | 117 | 115,000 | 423 | 4.5 MB |
| windmill | 130 | 111,000 | 373 | 5.1 MB |
| villa | 121 | 96,000 | 429 | 3.9 MB |
| arcade cabinet | 42 | 86,000 | 151 | 3.4 MB |
| medieval house | 223 | 74,000 | 503 | 3.7 MB |
| owl | 72 | 66,000 | 129 | 1.3 MB |
| corvette | 110 | 20,000 | 235 | 1.0 MB |

</details>

On the carrier, the vertex colours and the finer panels took the file from 2.4 to 5.1 MB and the triangles from 70,000 to 117,000. Mesh compression (meshopt, with its decoder in the game) would shrink files a lot; `bpy` doesn't include it, so it would be a separate step after export.

## Checking it

1. **Screenshots as the game draws it:** `npm run unscrew:shot -- <name>` saves levels 1 to 4 (different palettes) without screws into `shots/` (not committed). `--screws` adds the screws, `--zoom` closer shots, `--phone` one level as a phone shows it, HUD and all, `--levels 1,7` other levels. It starts its own server.
2. **Look from every side:** the inspector (`npm run dev`, then `games/unscrew/index.html?models=<name>`) and the flip button for the underside.
3. **Compare with the step before**, and with references, against the list below.
4. **Run the checks:** `node tests/unscrew.mjs` and `npm run unscrew:models -- <name> --drops` (the share of parts kept should stay the same).

The checklist. First the standard:
- [ ] The story fits in one sentence, and you can see it from the starting view.
- [ ] Put next to a reference model in the inspector, it doesn't look emptier or simpler.
- [ ] Front, back, both sides and the underside each have something of their own.
- [ ] Everybody is doing something.
- [ ] Taken apart (*Take apart* in the inspector), every layer shows something new, down to the soil.
- [ ] It holds up at [all three distances](#three-distances), also on a phone (`--phone`).
- [ ] The lettering can be read in every palette, and things that must keep their colour do (a flag, a black box): give those a material that no palette names.
- [ ] No part is left out at any difficulty.

Then the look:
- [ ] The silhouette reads as what it is.
- [ ] There are small, repeated details for scale.
- [ ] Detail is clustered; there are calm areas.
- [ ] Edges are rounded and catch the light.
- [ ] Seams are grooves; glow only where light would be.
- [ ] No surface is one flat colour (baked shading on, fine enough meshes).
- [ ] Materials aren't glossy plastic.
- [ ] It works in every palette.
- [ ] Screws stand out against it and nothing sits under a screw head.
- [ ] Under the ceiling in [Budgets](#budgets), with `cull_hidden()` and `mix_colours()` on; screw report unchanged by the finishing steps.

## The carrier as an example

What changed in `carrier.py`:
- The panels are bevelled (`BEV`), finer (`dy=0.2, dt=4`) and further apart. The glowing seam on every panel, the gold trim band across every section, the glowing dots on the blisters and the glowing strips on the wings are gone.
- `details()`: hatches and vents on every panel and wing plate, a flap line along each wing's trailing edge, and two rows of small windows along each side of the four middle sections.
- The turret platforms got a mount and a hatch, so they aren't bare boxes on the levels without guns.
- The hull materials are rougher (0.5) and less metallic (0.3).
- `K.bake_shading()` before export, and `look:'space'` in `real.js`.

Next ideas: the same steps for the corvette (it already has the space look), the house and the owl (they need their own look, not space); textures (a shared hard-surface texture sheet with normal and roughness maps; export now leaves out texture coordinates); tone mapping and bloom for the space look; mesh compression; detail inside the carrier.
