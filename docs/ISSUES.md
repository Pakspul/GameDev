# Issues

Problems and feedback, **per game**: things players noticed, bugs, and weak spots in a game's design. For concrete next steps across the whole project, see [TODO.md](../TODO.md); for new games, see [BACKLOG.md](BACKLOG.md).

## How to use this file

- One entry per issue, under its game. Give it the next free ID for that game (`U-2`, `J-1`, …) and never reuse an ID, so commits and the [history](../HISTORY.md) can refer to it.
- Say **where it came from** (a player, a playtest, a test, a review) and **when**, and describe what was noticed before proposing a fix.
- **Status:** `open` → `in progress` → `done` (or `won't fix`, with the reason). Keep done issues in the list, so the reasoning stays findable.
- An issue that turns into a big job gets its own doc (like [UNSCREW-MODELS.md](UNSCREW-MODELS.md)); the entry here then links to it.

| Prefix | Game |
|---|---|
| `J-` | Jade Pavilion |
| `N-` | Nuts & Bolts |
| `O-` | Outbound |
| `U-` | Unscrew |
| `G-` | Graphite |
| `S-` | Crystal Reels (slots) |
| `C-` | Camper Crew |
| `W-` | Wallbreaker |
| `H-` | The hub and anything shared |

## Jade Pavilion

_No issues yet._

## Nuts & Bolts

### N-1: Bolts that only take one colour

- **Status:** in progress (built, needs a playtest)
- **Source:** player idea, November 2026: "you know what is fun, if certain bolts only accept a certain colour."
- **What was noticed:** the rules never change within a level: any nut fits any bolt with room on top of its own colour. Level types vary the shape of the board (bolt lengths, hidden nuts), but not the rules, so a new rule adds a kind of thinking the game doesn't have yet.
- **Done (6 November 2026):** a new level type, **Keyed bolts** (Dutch: *Kleurbouten*). Some bolts have a base in one colour and a tag with that colour's icon, so the rule reads without colour too. Such a bolt only takes nuts of its colour. Other colours may start on it and have to be moved off; it can never be used as a parking spot.
  - The generator keys 2 bolts on Easy and 3 on the other tiers. A keyed bolt is always the bolt that was sized for its colour, so that colour fits on it. Boards where taking nuts off a keyed bolt would leave another colour complete on it are thrown away.
  - The solver knows about keys, so every keyed level is proven solvable and hints work. Dropping a nut on a keyed bolt of the wrong colour shakes the nut, wiggles the tag and says why in a toast.
  - Keyed levels take the second Mixed slot of the level cycle (levels 4, 9, 14, … in every tier) and are the fifth daily type.
- **Side effects:** levels 4, 9, 14, … are new puzzles; stars already earned there stay. All other levels are unchanged (96 sample levels of the other types came out identical before and after). A level in progress resumes as it was. The daily rotation went from four types to five, so today's daily can change type for players who haven't started it.
- **Watch:** an Expert keyed level takes about 0.4 s to build on a desktop (median, worst 1.4 s), against 0.03 s for Mixed, because many Expert candidates with keys turn out to have no solution. Four keys on Expert was twice as slow and no harder, so it's three. Check on a slow phone.
- **Ideas for later:** a keyed empty bolt, and keys combined with Mystery nuts on Expert.

## Outbound

_No issues yet._

## Unscrew

### U-1: Too few 3D models, so the levels feel the same

- **Status:** in progress
- **Source:** player feedback, November 2026
- **What was noticed:** 3D mode had only six models: cottage, bedroom, windmill, castle, rocket and robot. Each one is generated with random sizes, colours and details, but after six levels you have seen every kind of object, and from then on it is "another cottage". Players called it a lack of diversity.
- **Why it matters:** in a take-apart game the object *is* the reward. A new thing to take apart keeps people playing more than a slightly different version of an old one.
- **Plan:**
  1. *Done (6 November 2026):* two new models, from two new categories: a **villa** (a modern house: two floors, flat roofs, a balcony, a pool) and a **giraffe** (the first animal: screwed-on spots, a neck, a mane and an acacia tree). That makes eight.
  2. *In progress:* grow the collection category by category: houses, animals, vehicles, industry and more. The catalogue of categories and model ideas is in [UNSCREW-MODELS.md](UNSCREW-MODELS.md).
     - *6 November 2026:* the models moved out of `game.js` into `games/unscrew/models/` (one file per category), so the collection can grow without one file blowing up. Four new models: a **camper van** (vehicles), a **water tower** (industry), a **turtle** (animals) and a **Dutch canal house** (houses). That makes twelve, in eight categories; all four new ones keep 98–100% of their parts.
     - *6 November 2026, later:* six more models, each built as a puzzle with layers of covers rather than a pile of panels (see "Depth" in [UNSCREW-MODELS.md](UNSCREW-MODELS.md#depth-make-it-a-puzzle-not-a-pile)): a **lighthouse** (landmarks), a **Mars rover** (space), a **steam train** (vehicles), a **wind turbine** (industry), an **arcade cabinet** (machines) and a **layer cake**, the first model of a ninth category, everyday objects. That makes eighteen; the new ones keep 92–100% of their parts.
     - *6 November 2026, evening:* six more, again built as puzzles: a **burger** (objects), a **pagoda** (landmarks), a **harbour crane with containers** (industry), a **fire engine** (vehicles), a **robot dog** (machines) and a **kitchen**, the second model of rooms. That makes twenty-four; the new ones keep 95-100% of their parts.
  3. *Next, now that there are twenty-four:* make the level picker aware of categories, so two houses don't come up in a row. Each entry in `GENS_REAL` (was `GENS3D`) already carries its category.
- **Tool:** `npm run unscrew:models` reports screws and kept parts per model and difficulty; `npm run unscrew:shot` takes screenshots.
- **Note:** adding a model reshuffles which model each 3D level number shows (the order is a seeded shuffle of all models). Saves only hold level numbers, scores, stars and coins, never the object itself, so nothing breaks. A run in progress just continues on a different object. The save key `unscrew.v2` stays the same on purpose. Apart from adding models, the shuffle never changes: it follows the fixed list `REAL_MODELS` in `real/real.js`, and `tests/unscrew.mjs` fails if that list is reordered instead of appended to.

### U-2: Older models silently lose parts

- **Status:** done (25 December 2026)
- **Source:** found while building the villa and the giraffe (U-1), 6 November 2026
- **What was noticed:** `finalize()` drops every part that ends up without a screw. The new report (`npm run unscrew:models`) shows the older models keep only 55–96% of the parts they build: the castle about 55–73%, the cottage and the robot about 68–72%. Some of that is harmless (a hidden core under cladding), but some is visible: the cottage's front wall shows a gap where a plank went missing. (The castle and the cottage have since been made again for realism, where they keep every part.)
- **Likely causes** (see the rules in [UNSCREW-MODELS.md](UNSCREW-MODELS.md#the-rules-of-the-screws)): planks closer together than the 0.52 minimum screw spacing (the old cottage used 0.36–0.46 planks), fence rails whose screws are only valid where a picket covers them, and parts that block each other so the solver breaks the deadlock by deleting screws.
- **Proposal:** go through the models one by one with `npm run unscrew:models -- <name> --shots`, fix the visible drops, and aim for 90% kept. This changes the levels (fine, see the note under U-1).
- *25 December 2026:* the robot, the last one that lost visible parts, is a realism model now. The models left in the 3D view keep every part, so nothing is left to fix here. (Later that day the last two went as well.)
- *20 November 2026:* the bedroom was rebuilt for U-3 and now keeps 96–98% of its parts (it was 70–81%). The two parts it still drops are hidden behind the walls.

### U-3: The 3D models look plain next to commercial screw games

- **Status:** done (25 December 2026)
- **Source:** feedback with two screenshots of a commercial screw-puzzle game (a pastel bedroom), 20 November 2026
- **What was noticed:** our models are clean but plain: blocky shapes, random colours, few props with character. The reference looks polished because of (1) soft light from every side with reflections, (2) soft, puffy shapes (a quilted duvet, pleated curtains, a bent pipe), (3) one colour theme per room and (4) props with character (a computer with bunny ears, a cat, bead garlands). One room type could also come in many variants, so no two bedrooms look the same.
- **Plan:**
  1. *Done (20 November 2026):* **lighting.** A studio environment built in code (`studioScene()` in `game.js`, after three.js's RoomEnvironment) gives soft light from every side and reflections; the lights are balanced in one place (`LOOK`). Parts are a bit glossier and rounder. Filmic (ACES) tone mapping was tried and dropped: it made the colours grey. The effect is real but modest; the gap is mostly shapes and props.
  2. *Done (20 November 2026):* **a pastel test bedroom** replaced the old one (same slot in `MODEL_ORDER`, so the levels don't reshuffle). New look helpers in `kit.js` (`reskin`, `deco`, `puffGeo`, `quiltGeo`, `pleatGeo`, `beads`, `boxSet`, `canvasTex`, see [UNSCREW-MODELS.md](UNSCREW-MODELS.md)): a part keeps a plain box or cylinder for its screws, so its look can be anything. Props snap to the wall-panel grid. It keeps 96–98% of its parts, where the old bedroom kept 70–81% (U-2). (Gone since 25 December 2026, with those helpers: the bedroom is a realism model now.)
  3. *Next:* **variants.** More themes for the bedroom (gamer, beach, space, cosy cabin) and a random choice of prop per spot in the room (bed, desk, wall, floor, pet), so every bedroom looks different. Then reuse the props for the living room and the classroom on the model list, and give the other models the same treatment where it pays off.
  4. *Started (24 December 2026):* **the 3D models move to realism mode,** made again in Blender one by one, starting with the bedroom and the arcade cabinet. That replaces step 3 for the code-built models: variants of a room are palettes and `minCx` pieces of its Blender model. The list and the rules are in [UNSCREW-MODELS.md](UNSCREW-MODELS.md#where-the-3d-view-comes-from).
     - *24 December 2026, later:* the rocket (now a space shuttle) and the harbour crane, both gone from the 3D view at once. That leaves 22 models there, and 8 in realism.
     - *25 December 2026:* the windmill and the water tower, both gone from the 3D view at once. That leaves 20 models there, and 10 in realism. When none are left, realism is renamed "3D".
     - *25 December 2026, later:* the castle and the steam train, both gone from the 3D view at once. That leaves 18 models there, and 12 in realism.
     - *25 December 2026, evening:* the cottage and the villa, both gone from the 3D view at once. That leaves 16 models there, and 14 in realism.
     - *25 December 2026, late:* the fire engine and the canal houses, both gone from the 3D view at once. That leaves 14 models there, and 16 in realism, so realism is the bigger collection now.
     - *25 December 2026, at night:* the camper van and the kitchen, both gone from the 3D view at once. That leaves 12 models there, and 18 in realism.
     - *25 December 2026, later that night:* the wind turbine and the pagoda, both gone from the 3D view at once. That leaves 10 models there, and 20 in realism.
     - *25 December 2026, last of the day:* the layer cake and the robot dog, both gone from the 3D view at once, together with the old bedroom and arcade cabinet. That leaves 6 models there (robot, giraffe, turtle, lighthouse, Mars rover, burger), and 22 in realism.
     - *25 December 2026, after that:* the robot and the giraffe, both gone from the 3D view at once. That leaves 4 models there (turtle, lighthouse, Mars rover, burger), and 24 in realism.
     - *25 December 2026, evening:* the burger and the Mars rover, both gone from the 3D view at once. That leaves 2 models there (turtle, lighthouse), and 26 in realism.
     - *25 December 2026, the end of it:* the lighthouse and the turtle, the last two. The code-built view is gone and realism is called 3D now, with 28 models.
     - *25 December 2026, late:* an **airport** (industry), asked for as an airport version of the harbour crane. That makes 29, and the first that doesn't replace an older model.
     - *26 December 2026:* a **pit stop** (vehicles) and a **funfair** (landmarks), asked for as two more like the airport and the harbour crane. That makes 31.
     - *26 December 2026:* a **train station** (industry), asked for at the level of detail of the airport and the harbour crane. That makes 32.
  5. *To decide:* **Blender for some props** (below).
- **Option: Blender.** Code gets us far, but some things are much easier to model by hand: faces and animals (the cat), sculpted soft shapes, and baked ambient occlusion (the soft darkening in corners that makes the reference look so smooth). The idea: model a handful of "hero" props in Blender, export them as glTF (`.glb`), and keep everything else (walls, floor, furniture, layout, colours) in code.
  - *How it would fit:* three.js r128 ships a non-module `GLTFLoader` (`examples/js/loaders/GLTFLoader.js`) that can be vendored next to `three.min.js`. Each asset still needs a simple proxy (box or cylinder) and slot positions for the screw rules: for example empty objects named `slot` in the Blender file, or a small JSON file next to it. Material slots stay recolourable, so themes still work.
  - *Against it, or at least to watch:* the download must stay small and everything ships inside the app (MISSION.md: offline, no network), so set a size budget per prop (about 20–50 KB per `.glb`). Hand-made assets don't vary by themselves the way generated ones do. Only self-made or CC0 assets, and never copied from the commercial game. It adds a tool and a skill to the project: `.blend` sources need a place in the repo and an export step, and an AI agent can script Blender (`bpy`) but can hardly judge the result without renders.
  - *Suggested test before deciding:* make one prop (the cat) in Blender, load it in the bedroom, and compare the look, the file size and the effort with the code-built cat. Also try the cheaper code alternatives for the soft corners first (contact shadows or ambient occlusion baked into vertex colours).
- **Tools:** `npm run unscrew:models -- real:room --shots` for screenshots and kept parts; the model inspector (`?models=real:room`).

## Graphite

_No issues yet._

## Crystal Reels (slots)

### S-1: End-to-end test: the pick feature screen doesn't appear

- **Status:** open
- **Source:** `npm test`, 6 November 2026 (also fails on the code before that day's changes, so it is older)
- **What was noticed:** in `tests/slots/e2e.mjs`, *Feature: pick on machine 2* reports "✗ the pick feature screen appeared". The pick still ends back in Idle with nothing pending, so the feature runs, but the test doesn't see its screen. Everything else in `npm test` passes, but `npm test` as a whole fails on this one check.
- **Next:** find out whether the screen is skipped or the test looks too late or for the wrong element.

## Camper Crew

_No issues yet._

## Hub and shared

### H-1: No way back from a game to the main menu

- **Status:** done (6 November 2026)
- **Source:** player feedback, November 2026: going from the main menu into a game, there is no button to go back to the main menu.
- **What was noticed:** every game had its own idea of navigation. Graphite and Camper Crew had an "Arcade" link on their start screen, Crystal Reels a back arrow; Jade Pavilion, Nuts & Bolts, Outbound and Unscrew had no way back at all (on an iPhone a player was stuck in the game). Back, pause, settings and restart sat in a different corner in every game.
- **Done:** one pattern for every game, in each game's own style ([shared/js/gamenav.js](../shared/js/gamenav.js) and [shared/css/gamenav.css](../shared/css/gamenav.css)):
  - **Top left, back.** In a level it goes to the game's own menu; on that menu it goes to the arcade. The Android back button does the same.
  - **Top right, ☰.** A drawer from the right, like the hub's menu, with what fits the game: restart, rules, shop, settings, sound, the language (on the game's menu), and always **Back to arcade** at the bottom. Opening it pauses timed games; in Camper Crew and Wallbreaker it is the pause menu.
  - The shapes and colours come from each game (`--gn-*` variables in its `style.css`): Jade's lacquer, Nuts & Bolts' hex buttons, Unscrew's steel-lipped cards, Graphite's graph paper, and so on.
  - The smoke test fails for a game without both buttons, or whose menu doesn't open.
- **Side effects:** settings that lived on a game's start screen moved into the drawer (Jade's table, sound and dim switches; Outbound's appearance, smart tap and lane trace; Graphite's settings sheet), as did buttons that crowded the top bars (restart, full screen, mute, rules, profile). The pause dialogs of Unscrew, Camper Crew and Wallbreaker became the drawer; Wallbreaker's help, stats and settings moved from its home screen into the drawer, and its balance became the way into the shop.

### H-2: Every game's own menu works differently

- **Status:** done (6 November 2026)
- **Source:** player feedback, November 2026: after H-1 the way in and out was the same everywhere, but each game's own menu was not. Outbound's was the example to follow: variants, difficulty, then every level with where you are and the stars per level, back top left, ☰ top right, and the shop at the entrance.
- **What was noticed:** Jade Pavilion picked a level with ‹ ›, Nuts & Bolts with a number box in a pop-up, Camper Crew with ‹ › per road, Unscrew had no levels at all on its menu, and Wallbreaker had a screen per mode with a drop-down for earlier levels. Where the shop was differed per game.
- **Done:** one layout for a game's own menu ([shared/js/gamelobby.js](../shared/js/gamelobby.js), [shared/css/gamelobby.css](../shared/css/gamelobby.css)), in each game's style: the balance next to ☰ (a tap opens the shop), the daily, the variants, the difficulties as tabs, a card with where you are and Play, and a grid of levels with their stars. Wallbreaker, Jade Pavilion, Nuts & Bolts, Unscrew and Camper Crew use it; Outbound, Graphite and Crystal Reels already worked this way.
- **Side effects:** Nuts & Bolts opens on its workshop now (before, it dropped you straight into a puzzle). Unscrew shows its grid once you have progress, so a new player still sees the model turning behind the menu. Wallbreaker's Daily is a card on top instead of a mode.

## Wallbreaker

_No issues yet._ Built on 6 November 2026; the feel gate (a real phone) is still to come, see [WALLBREAKER.md](WALLBREAKER.md#not-verified-here-needs-a-person-and-a-phone).
