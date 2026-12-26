# Unscrew: the 3D models

Unscrew's 3D mode lives on the variety of its objects. This page is the **catalogue**: which models exist, sorted into categories, and which ones we could add. It also says what makes a model a good puzzle. How a model is made is in [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md#adding-a-model), how good it has to be, and how to get there, in [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md#the-standard). Background: issue [U-1](ISSUES.md#u-1-too-few-3d-models-so-the-levels-feel-the-same).

## The catalogue

Every model is made in Blender and loaded as a `.glb` file from [`games/unscrew/real/`](../games/unscrew/real/); [`real.js`](../games/unscrew/real/real.js) lists them. There are 33. A model changes from level to level: which slots get screws and in what colour, its palette, and how much detail there is (`minCx`).

**Free play.** Next to the run, the menu has *Free play*: pick any 3D model and a difficulty, and play just that model, as often as you like. It shows the whole model (complexity at its top, `freeCfg()` in `game.js`) with the boxes, holes and colours of that difficulty's first level, and a fresh layout of screws every time. There are no lives, and nothing is saved: no stars, no coins, no run (tools still cost coins). A new model shows up there by itself, under its `obj.<name>` label.

✅ = in the game. The other entries are ideas: pick one, build it, tick it here.

### At a glance

*26 December 2026.* "Older" models are from before [the standard](UNSCREW-MODEL-QUALITY.md#the-standard) took shape: no baked shading, or a ground that never comes apart.

| Category | In the game | Of which older | Ideas left in the list |
|---|---|---|---|
| 1. Houses | 4: medieval house, cottage, villa, canal houses | medieval house | farmhouse, log cabin, houseboat, beach hut, treehouse |
| 2. Rooms | 3: bedroom, kitchen, living room | | workshop, classroom, bathroom |
| 3. Animals | 3: owl, giraffe, tortoise | owl | elephant, dinosaur, cow, penguin, crab |
| 4. Vehicles | 4: steam train, fire engine, camper van, pit stop | | tractor, sailboat, propeller plane, helicopter, hot-air balloon |
| 5. Machines and robots | 3: arcade cabinet, robot dog, robot | arcade cabinet | jukebox, excavator |
| 6. Industry | 5: harbour crane, water tower, wind turbine, airport, train station | | factory, oil rig |
| 7. Landmarks and history | 5: windmill, castle, pagoda, lighthouse, funfair | | pyramid, Greek temple, clock tower |
| 8. Space | 4: corvette, alien carrier, space shuttle, Mars rover | corvette | space station, lunar lander, UFO |
| 9. Everyday objects and food | **2**: layer cake, burger | | ice-cream cart, piano, cuckoo clock |

**Thinnest: everyday objects**, then animals (only two that aren't older), machines and rooms. Still older: the medieval house, the owl, the arcade cabinet and the corvette. The bedroom was made again on 26 December 2026.

### 1. Houses

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Cottage | ✅ | Made in Blender ([the cottage](UNSCREW-BLENDER.md#the-cottage)): Little Red Riding Hood's grandmother's house in a clearing, with the wolf in the bed and Granny in the wardrobe. It replaced a code-built one with planked walls on 25 December 2026 |
| Villa | ✅ | Made in Blender ([the villa](UNSCREW-BLENDER.md#the-villa)): a white modern house above the sea with a pool, a hot tub on the roof terrace, a roadster in the garage and a submarine in a cave under the living room. It replaced a code-built one on 25 December 2026 |
| Dutch canal houses | ✅ | Made in Blender ([the canal houses](UNSCREW-BLENDER.md#the-canal-houses)): three old houses on an Amsterdam canal on moving day, with a piano on the hoisting beam, a cheese shop, a painter and a removal barge. They replaced a code-built row on 25 December 2026 |
| Medieval house | ✅ | Made in Blender ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md#the-medieval-house)): a timber-framed house of three storeys and an attic, every room furnished (kitchen with hearth, living room, bedroom, a bathroom with a bucket shower, a children's room, a study, a loft), in a garden with a tree, a well and a vegetable bed. About 300 parts and 400 to 500 screws |
| Farmhouse with barn | | House plus a barn with big doors, a silo (cylinder plus cladding), hay bales (boxes) |
| Log cabin | | Walls of horizontal round logs (cylinders lying down), a stone chimney, a porch |
| Houseboat | | A hull on blue water, a cabin on deck, plant pots, a gangway |
| Beach hut on stilts | | A small hut on posts, a ladder, a striped awning |
| Treehouse | | A trunk and blob canopy holding a planked hut, a rope ladder, a slide |

### 2. Rooms

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Bedroom | ✅ | [The bedroom](UNSCREW-BLENDER.md#the-bedroom): the Sandman put Dad to sleep, so the bed has put out to sea as a pirate ship; monsters read bedtime stories under the floor. Remade on 26 December 2026 |
| Kitchen | ✅ | [The kitchen](UNSCREW-BLENDER.md#the-kitchen): a corner of a house round a large cooking island, with a cook at work, a family, a full fridge, and a cellar where the mice have a kitchen of their own |
| Living room | ✅ | [The living room](UNSCREW-BLENDER.md#the-living-room): the pets throw a party, and hold up a painting of a tidy room when the family calls; mice run a hotel in the sofa |
| Workshop | | Workbench, a tool wall with screwed-on tools, shelves with boxes |
| Classroom | | Desks and chairs in rows, a blackboard, a globe |
| Bathroom | | A full tub, pipes behind the tiles, a washing machine, a mirror cabinet |

### 3. Animals

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Giraffe | ✅ | [The giraffe](UNSCREW-BLENDER.md#the-giraffe): surgery on the savanna, with a vet on a tall ladder, a frog in the throat on the X-ray, a sheep still knitting the scarf, and a skeleton under the coat |
| Turtle | ✅ | [The tortoise](UNSCREW-BLENDER.md#the-turtle): it beats the hare again, with a home in its shell and the hare's alarm clock on the table there |
| Elephant | | Big ears as plates, a trunk of stacked cylinders, a saddle blanket |
| Dinosaur (stegosaurus) | | A row of back plates and a spiked tail |
| Owl | ✅ | Made in Blender ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md)): on a tree stump with feather plates, wings, ear tufts, facial discs, mushrooms, ivy and acorns |
| Cow | | Patches like the giraffe's spots, a bell, in a little meadow with a fence |
| Penguin | | On an ice floe, with a fish |
| Crab | | A wide shell, claws and legs on both sides |

### 4. Vehicles

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Camper van | ✅ | [The camper van](UNSCREW-BLENDER.md#the-camper-van): an old van with a pop-up roof on a campsite by a mountain lake, with a family, a fox after the sausages and a badger camping under the grass |
| Tractor | | Big rear wheels, a cab, a trailer with hay bales |
| Fire engine | ✅ | [The fire engine](UNSCREW-BLENDER.md#the-fire-engine): a Dutch ladder truck that has come out for a cat in a tree, with a crew, lockers full of gear and a crocodile in the sewer |
| Steam train | ✅ | [The steam train](UNSCREW-BLENDER.md#the-steam-train): a mountain engine with its tender and a first-class carriage on a viaduct in the Alps, with fire tubes in the boiler, travellers and a sleeping bear |
| Pit stop | ✅ | [The pit stop](UNSCREW-BLENDER.md#the-pit-stop): a race car with a hamster for an engine, its crew, two garages with a storey over them, a timing tower, and a basement full of spare engines |
| Sailboat | | A hull, a mast, sails as plates, on water |
| Propeller plane | | Wings, a tail, a propeller, on a small runway |
| Helicopter | | Rotor blades, skids, a helipad |
| Hot-air balloon | | An envelope of panels, a basket, ropes |

### 5. Machines and robots

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Robot | ✅ | [The robot](UNSCREW-BLENDER.md#the-robot): a tin giant in love in its inventor's workshop, with butterflies in its belly and the earlier models in the cellar |
| Robot dog | ✅ | [The robot dog](UNSCREW-BLENDER.md#the-robot-dog): a tin dog as high as a house, with a crew of cats inside, in the front garden of a real dog who has fallen for it |
| Arcade cabinet | ✅ | [The arcade cabinet](UNSCREW-BLENDER.md#the-arcade-cabinet): an upright machine from the early eighties with an original game on its screen |
| Jukebox or retro radio | | Rounded top, grille, buttons |
| Excavator | | Tracks, a cab, an arm and a bucket |

### 6. Industry

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Water tower | ✅ | [The water tower](UNSCREW-BLENDER.md#the-water-tower): a wooden tank on steel legs beside a desert railway, with a swimmer in the tank, an engine in the pump house and bones in the clay |
| Factory | | Sheds with saw-tooth roofs, chimneys, pipes, a loading dock |
| Harbour crane with containers | ✅ | [The harbour crane](UNSCREW-BLENDER.md#the-harbour-crane): a container crane unloading a small ship, with winches, a captain, a full hold and a lorry with a surprise |
| Airport | ✅ | [The airport](UNSCREW-BLENDER.md#the-airport): an airliner at the gate with its passengers, a terminal, a control tower, a baggage basement, and moles with an airport of their own |
| Train station | ✅ | [The station](UNSCREW-BLENDER.md#the-station): two trains under a glass shed, a hall with an attic, a clock tower, a bicycle garage, and badgers who are the reason nothing leaves |
| Wind turbine | ✅ | [The wind turbine](UNSCREW-BLENDER.md#the-wind-turbine): at sea, with ribs in its blades, machines in the nacelle, three floors in the tower, a crew boat, and a wreck and a diver on the sea bed |
| Oil rig | | A platform on legs in the sea, a derrick, a helipad |

### 7. Landmarks and history

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Castle | ✅ | [The castle](UNSCREW-BLENDER.md#the-castle): on a crag in its moat, with a drawbridge, three towers, a furnished keep and hall, and a dragon under the courtyard |
| Windmill | ✅ | [The windmill](UNSCREW-BLENDER.md#the-windmill): a thatched Dutch corn mill in the polder, with its wheels, millstones and miller inside |
| Lighthouse | ✅ | [The lighthouse](UNSCREW-BLENDER.md#the-lighthouse): the night its lamp went out, with a keeper catching fireflies, a ship aground, smugglers, and a mouse that pulled out the plug |
| Pagoda | ✅ | [The pagoda](UNSCREW-BLENDER.md#the-pagoda): five storeys in a temple garden, with a room on every floor, a pond with koi and a red bridge, and a dragon under the garden |
| Funfair | ✅ | [The funfair](UNSCREW-BLENDER.md#the-funfair): a kermis at dusk, with a Ferris wheel, a carousel, a ghost train and stalls, and the ghosts' canteen underneath |
| Pyramid | | Layers of stone blocks, a sphinx-like statue optional |
| Greek temple | | Columns (cylinders with cladding), steps, a pediment |
| Clock tower | | Four clock faces, a spire, a bell |

### 8. Space

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Space shuttle | ✅ | [The space shuttle](UNSCREW-BLENDER.md#the-space-shuttle), on its tank and boosters, with astronauts, a telescope and an engine room inside. It took the place of the rocket |
| Space station | | Modules (cylinders), solar panel wings, a docking port |
| Lunar lander | | Legs with pads, a gold-foil body, an antenna |
| Mars rover | ✅ | [The rover](UNSCREW-BLENDER.md#the-rover): it reports an empty planet, because the Martians hold a painted desert in front of its camera. A hen and a hitchhiker on board, four homes under the ground |
| UFO | | A saucer of panels, a dome, legs, lights |

### 9. Everyday objects and food

| Model | Status | Idea / what to unscrew |
|---|---|---|
| Layer cake | ✅ | [The layer cake](UNSCREW-BLENDER.md#the-layer-cake): a wedding cake of four tiers that finger-sized bakers are still building, with somebody waiting inside and the night shift asleep in the drawers |
| Burger | ✅ | [The burger](UNSCREW-BLENDER.md#the-burger): a double cheeseburger on a picnic rug, robbed by ants, with a mine in one patty, a safe in the other, and their nest under the lawn |
| Ice-cream cart | | A cart with wheels, a parasol, tubs |
| Piano | | Keys as plates, a lid, a stool |
| Cuckoo clock | | A little house with a clock face, pine-cone weights |

### What to build next

**Planned:** twenty models in ten sessions at the same time, with who makes what: [UNSCREW-MODEL-ROUND.md](UNSCREW-MODEL-ROUND.md).

1. **A new subject** from the tables above, in a category that's thin ([At a glance](#at-a-glance)): first an everyday object, then an animal or a machine. Or make one of the four older models again, like the bedroom. Industry and landmarks have the most and can wait.
2. **Make the level picker aware of categories** (issue U-1, step 3): each entry of `GENS_REAL` carries its category (`[name, generator, category]`), so `pickReal` can avoid two models of one category in a row. This reshuffles the levels once, like adding a model.
3. **Smaller files.** *Partly done (26 December 2026):* the build packs the models with gzip, so a player downloads about a third (the station 2.3 MB instead of 7.4). It needs a browser with `DecompressionStream` (Chrome 80, Safari 16.4 or newer). Mesh compression would help a little more, but needs a decoder in the game ([UNSCREW-BLENDER.md](UNSCREW-BLENDER.md#known-limits-and-next-steps)).

## The rules of the screws

`finalize()` in `game.js` turns the slots into screws and makes sure the level can be solved. Parts that end up with **no screw are silently dropped**, which shows up as a hole in the model. The basics, with more under [What makes a model play well](UNSCREW-BLENDER.md#what-makes-a-model-play-well):

- **A screw is blocked** while the line straight out of its head hits another part. Removing the blocking part frees it.
- **Two parts must never block each other** (A's screw points at B, B's screw points at A). `finalize()` breaks such a deadlock by deleting screws at random, and often a whole part goes with them. Make outer parts (fences, railings, trees) face their screws *away* from the model, and keep big props out of the line of the model's screws.
- **A cover plate must be at least 0.14 thick** to hide the screw under it (the check sits at 0.125 above the surface). It must also extend at least **0.15 beyond the screw in every direction**.
- **Screws on one face stay 0.52 apart.** Planks or plates stacked closer than that crowd each other out, and some end up without a screw.
- **Each screw needs a footprint of 0.15 around it** that is all air or all one cover part. A slot too close to the ground, an edge or a neighbouring part is rejected.
- **Parts that touch block each other's screws.** Anything within 0.13 in front of a screw rejects it. A head pressed against a shell plate, or a bumper right under the lowest panel screw, costs that plate or panel its screws. Leave a gap and bridge it with decoration.
- **Screws that point different ways must stay 0.42 apart**, even on different parts: a screw on top of a part next to the side screws of the part beside it crowds them out.

## Depth: make it a puzzle, not a pile

A model is a puzzle when the order in which you take it apart is not obvious. Use at least two or three of these per model:

- **Chains of covers.** A plate hides the screw of the part under it, and has screws of its own that a smaller part hides again.
- **Layers that sit on each other's screws.** A cake's board under the first tier, that tier under the next: a long chain with one possible order.
- **Parts that block a neighbour's screws.** Wheels in front of a chassis: a part has to come off before the one behind it, without the two ever pointing at each other.
- **One cover for many screws.** A hub that hides the root screws of all three blades. Taking the cover off frees a whole group at once.
- **A part whose only screws are hidden** (anchors, `force = 1`), under the part that sits on it. This is what turns a pile into a chain.
- **Hidden screws are what the solver prefers on harder levels** (`hidPref` in `cfgFor`), so every slot you hide under a cover makes the harder levels deeper.

## The inspector

While building, keep the **model inspector** open: run `npm run dev` and open `http://localhost:8787/games/unscrew/index.html?models` (or `?models=turtle` to start on one model). It shows one model at a time, at any difficulty, level and variant (variant 0 is exactly what that level shows in a run), and refreshing the page keeps your choice, so edit, refresh and look. It shows:

- **Dropped parts** as red ghosts: the parts `finalize()` gave no screw. Tap one for its name and position.
- **Unused slots** as grey stubs, and **anchors lost** in red: slots that didn't become a screw (an anchor is the hidden slot under a cover that should hold it).
- **X-ray** for the screws hidden under covers, and an **Explode** slider to pull the parts apart.
- **Tap a part** to see what holds it: in red the parts that must come off first, in blue the parts whose screws it blocks.
- **Step** and **Take apart** remove the screws in the order `finalize()` proved solvable, so you see the model come apart layer by layer.
- **Play this level** plays that model for real. Nothing is saved while the inspector is open.

The inspector lives in `games/unscrew/dev/` and is development-only: `npm run build` removes that folder and the `// <debug>` block in `game.js` that loads it, and fails if it can't.

Screens and numbers from the command line: `npm run unscrew:shot`, `unscrew:models` and `unscrew:why`, under [Files](UNSCREW-BLENDER.md#files) and [Adding a model](UNSCREW-BLENDER.md#adding-a-model).

## Where the 3D view comes from

Until December 2026 the models were built in code: a generator function per model in `games/unscrew/models/`, out of boxes, cylinders and cladding. From 27 November there was a third view beside it, "realism", with models made in Blender. From 24 to 25 December 2026 every code-built model was made again in Blender, and the old one went. The lighthouse and the turtle were the last. Then the code-built view was removed and realism took its name: players now choose between 2D and 3D.

- In the code and in saves the mode is still called `real`, so everybody's stars, runs and best scores of that view stayed.
- A save that had the old view selected (`3d`) opens on the new one. What was earned in the old view (`3d-normal` and so on, under `stars`, `runs` and `best`) stays in the save, unused, because those levels don't exist any more. Coins and tools are shared by all views and didn't change.
- The old generators and their recipe are in git, up to the commit "the lighthouse and the turtle remade in Blender".
