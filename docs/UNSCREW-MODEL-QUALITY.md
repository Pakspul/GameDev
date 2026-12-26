# Unscrew model quality

How to make a model look like a believable object instead of something built from primitives, and how to check it. Worked out on the alien carrier on 29 November 2026 (before and after are under [The carrier as an example](#the-carrier-as-an-example)). The aim isn't AAA or photo-realism: it's a convincing model that the bright screws stand out on, and that still runs on a phone.

The tools are in `blender/unscrew/unscrew_kit.py` (`bevel`, `Details`, `bake_shading`), `games/unscrew/game.js` (`LOOKS`) and `scripts/unscrew-shot.mjs`. The rules a model has to follow to play well are in [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md#what-makes-a-model-play-well); this doc is only about how it looks.

## Why a model looks amateur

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

- **Write a short brief** in the model's section of [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md): what it is, how big it is in real life, what makes it look the way it does. Look at real references (aircraft carriers, submarines, industrial machinery, concept art) for how panels, hatches and lights are laid out.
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

Rooms need shapes that boxes can't give. These are in `unscrew_kit.py` since the bedroom (24 December 2026):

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

| | Aim | The carrier, before | The carrier, after |
|---|---|---|---|
| File | at most about 5.5 MB | 2.4 MB | 5.1 MB |
| Triangles | at most about 120,000 | 70,000 | 117,000 |
| Meshes (draw calls before screws) | at most about 400 | 371 | 398 |

The bedroom is over the triangle aim, with 145,000 in 233 meshes and 4.8 MB: cloth, wicker and leaves cost triangles, but it has far fewer meshes than the carrier. The arcade cabinet has 86,000 in 151 meshes, 3.4 MB. The shuttle has 145,000 in 377 meshes, 5.2 MB; the harbour crane 116,000 in 516 meshes, 4.8 MB, so it's over on draw calls: many small details in many colours. The windmill has 111,000 in 373 meshes, 5.1 MB, and the water tower 119,000 in 317 meshes, 5.2 MB: both within the aims. The steam train has 119,000 in 386 meshes, 5.0 MB, also within them. The canal houses are among the heaviest: 137,000 in 541 meshes, 6.4 MB, over all three, because three houses full of furniture come in many colours. The castle is next, with 132,000 in 539 meshes, 6.2 MB, then the cottage, with 138,000 in 518 meshes, 5.9 MB, both also over all three; the villa has 96,000 in 429 meshes, 3.9 MB, and the fire engine 111,000 in 423 meshes, 4.5 MB, both only just over on meshes. The camper van has 126,000 in 375 meshes, 4.7 MB, just over on triangles; the kitchen 141,000 in 474 meshes, 5.7 MB, over all three, like the canal houses and for the same reason: many small things in many colours. The wind turbine has 144,000 in 388 meshes, 5.2 MB, over on triangles only. The pagoda is now the heaviest, with 151,000 in 545 meshes, 6.4 MB: twenty roof sides with separate tiles and twenty walls. The layer cake has 160,000 in 417 meshes, 5.4 MB, because everything on it is round; the robot dog has 140,000 in 398 meshes, also 5.4 MB, over on triangles only. The robot has 130,000 in 364 meshes, 5.2 MB, just over on triangles. The giraffe has the most triangles, 168,000, but only 320 meshes, 5.6 MB: its spots follow the curve of the coat, and there is a crowd of round animals about it. The burger has as many, 168,000 in 394 meshes, 5.5 MB, for the same reason: buns, ants and lettuce. The rover has 148,000 in 376 meshes, 5.0 MB, over on triangles only. The lighthouse is now the heaviest, with 170,000 in 449 meshes, 6.5 MB, over all three: a tower, a house, a ship, a sea and three caves. The turtle has 147,000 in 413 meshes, 5.4 MB. The airport has 150,000 in 581 meshes, 5.3 MB: the most meshes of all, because a plane, a terminal, a tower, seven vehicles and some thirty people and animals come in many colours. The pit stop has 178,000 in 592 meshes, 6.0 MB, and the funfair 181,000 in 610 meshes, 6.2 MB: these two are now the heaviest to draw, for the same reason, and over all three aims. The station is the biggest file, 7.4 MB, with 178,000 triangles: it has 179 parts, two trains, a glass shed and some forty people and animals. It has only 435 meshes, thanks to `mix_colours()`; without that and `cull_hidden()` it would be about 200,000 triangles in 773 ([how](UNSCREW-BLENDER.md#the-station)). The older models could use both too. Look at these on a slow phone before making the aim higher.

The vertex colours and the finer panels are most of the carrier's growth. Mesh compression (meshopt, with its decoder in the game) would shrink files a lot; `bpy` doesn't include it, so it would be a separate step after export.

## Checking it

1. **Screenshots as the game draws it:** `npm run unscrew:shot -- <name>` saves levels 1 to 4 (different palettes) without screws into `shots/` (not committed). `--screws` adds the screws, `--zoom` closer shots, `--phone` one level as a phone shows it, HUD and all, `--levels 1,7` other levels. It starts its own server.
2. **Look from every side:** the inspector (`npm run dev`, then `games/unscrew/index.html?models=<name>`) and the flip button for the underside.
3. **Compare with the step before**, and with references, against the list below.
4. **Run the checks:** `node tests/unscrew.mjs` and `npm run unscrew:models -- <name> --drops` (the share of parts kept should stay the same).

The checklist:
- [ ] The silhouette reads as what it is.
- [ ] There are small, repeated details for scale.
- [ ] Detail is clustered; there are calm areas.
- [ ] Edges are rounded and catch the light.
- [ ] Seams are grooves; glow only where light would be.
- [ ] No surface is one flat colour (baked shading on, fine enough meshes).
- [ ] Materials aren't glossy plastic.
- [ ] It works in every palette.
- [ ] Screws stand out against it and nothing sits under a screw head.
- [ ] Budgets kept; screw report unchanged.

## The carrier as an example

What changed in `carrier.py`:
- The panels are bevelled (`BEV`), finer (`dy=0.2, dt=4`) and further apart. The glowing seam on every panel, the gold trim band across every section, the glowing dots on the blisters and the glowing strips on the wings are gone.
- `details()`: hatches and vents on every panel and wing plate, a flap line along each wing's trailing edge, and two rows of small windows along each side of the four middle sections.
- The turret platforms got a mount and a hatch, so they aren't bare boxes on the levels without guns.
- The hull materials are rougher (0.5) and less metallic (0.3).
- `K.bake_shading()` before export, and `look:'space'` in `real.js`.

Next ideas: the same steps for the corvette (it already has the space look), the house and the owl (they need their own look, not space); textures (a shared hard-surface texture sheet with normal and roughness maps; export now leaves out texture coordinates); tone mapping and bloom for the space look; mesh compression; detail inside the carrier.
