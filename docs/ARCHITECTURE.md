# Architecture

How the repository is organised, why, and how to improve it step by step without breaking four games that already work.

## Folder structure

```
.
├── index.html               Hub: the start screen of the app, links to every game
├── manifest.webmanifest     Lets the browser version be "installed" to a home screen (PWA)
├── games/                   One folder per game. Each game keeps its own look and feel.
│   ├── jade-pavilion/
│   │   ├── index.html       Markup only
│   │   ├── style.css        The game's own design (colours, layout, fonts)
│   │   ├── levels.js        Level generator (pure logic, no rendering)
│   │   ├── game.js          Rendering, input, UI, saving
│   │   ├── cover.webp       The hub's card, a still from the game (npm run jade:cover; see JADE-PAVILION.md)
│   │   └── fonts/           Self-hosted fonts + their licences
│   ├── sortery/             One game, two variants in folders of their own: nuts-and-bolts/ (three.js) and water/ (2D canvas, render.js); core.js holds the shared rules, generator and solver, variants.js the switch between them; see SORTERY.md
│   ├── outbound/
│   ├── unscrew/             kit.js holds the building blocks of a level; real/ the 3D models, made in Blender (real.js, .glb files); dev/inspector.js is the model inspector (?models, left out of builds)
│   ├── graphite/            levels/ holds one generator per puzzle type; worker.js runs them off the main thread
│   ├── wallbreaker/         src/ holds the engine, generator, modes, economy (config.js has every number), renderer and save
│   ├── coin-dozer/          src/ holds the physics board (Rapier), the machine's rules, economy, themes, renderer and save; models/ the cabinet made in Blender (.glb, from blender/coin-dozer/); config.js has every number
│   ├── starflip/            src/ holds its own pinball physics, the tables and missions as data, the rules, renderer and sounds; config.js has every number
│   ├── bubbleworks/         src/ holds the honeycomb and every power (grid.js), the modes (engine.js), levels, the autoplayer (bot.js), renderer and sounds; config.js has every number
│   ├── block-party/         src/ holds the rules (core.js: board, clears, combo, gems, fair deals, help), the pieces (shapes.js), gem levels checked by the autoplayer (levels.js), every number (config.js), the autoplayer (bot.js), the renderer (blocks and gems drawn in code) and sounds; see BLOCK-PARTY.md
│   ├── goldseam/            src/ holds the shapes (vessel.js), the breaking (fracture.js), 36 paintings in code (paint.js), the pots and the daily (pots.js), the rules (core.js), every number (config.js), the shards' and the gold's geometry (mesh.js), the three.js bench (scene.js) and sounds; art/ the room, its light, the wheel and the cloth from Blender (blender/goldseam/workshop.py), cover.webp the hub card (npm run goldseam:cover); see GOLDSEAM.md
│   ├── gates/               Working title. src/ holds the rules (core.js: sliding, gates, one-way and iced blocks), the solver (solver.js), the generator (levels.js, offline only) and the boards it made (data.js, by npm run gates:levels; boards.js reads, mirrors and recolours them), every number (config.js), the renderer and sounds; art/ the board's sprites rendered in Blender (blender/gates/art.py), cover.webp the hub card (blender/gates/cover.py); see GATES.md
│   ├── nook/                Nook & Cranny, working title. src/ holds the places as placements and their puzzles (scenes/), what each object can do (kit.js), what is visible where (scene.js), the rules (play.js), rounds and hiding places (hide.js), the map (map.js), zoom and pan (view.js), the editor for the phone (editor.js), every number (config.js), the renderer and sounds; art/ the atlases, masks, shadows and grounds made in Blender; see HIDDEN-OBJECTS.md
│   ├── freightown/          Working title. src/ holds the rules, without a browser: ways at any angle and level (net.js), the town on them (town.js: lots, stations, metro, cargo), the money game on top (city.js), traffic and trains, the land from a seed (map.js), every number and all goods and recipes (config.js), the autoplayer (bot.js) and the finished city from the menu (bigcity.js); and the 3D view (view.js, draw.js, props.js, kit.js) with the frame rate meter (perf.js). models/ from Blender (docs/FREIGHTOWN.md)
│   ├── idle-miner/          Working title. src/ holds the rules (sim.js: dig sites you choose, workers and excavators you put on them, haulers that drive on their own, wash plants you can move, dig targets and mothballing, groundwater, orders, land, the shop; no browser), the site's shape (site.js: the ground as a grid of depths with every site a cone in it, what blocks them, routes round them), every number (config.js), the autoplayer (bot.js), the renderer (three.js r128: the ground as a height map in tiles with less detail far away (terrain.js), the Blender models animated) and sounds; models/site.glb the models built in Blender (blender/idle-miner/), cover.webp the hub card (scripts/idle-miner-cover.mjs); see IDLE-MINER.md
│   ├── lie-low/             Working title. src/ holds the town from a seed (map.js), the officers' sums, walking and deeds, which only get public facts (hunters.js), the rules and a record per move (core.js), the autoplayer (bot.js), every number (config.js), the renderer (one scene for playing and watching back) and sounds; see LIE-LOW.md
│   ├── wildpost/            Working title. src/ holds the route from a seed (map.js: tiles of 19 hexes in a winding line), the rules, a move at a time (core.js), the computer players (bot.js), every number and all animals (config.js), the animals' stamps and signs drawn in code (animals.js), the tilted camera (camera.js), the 3D land with couriers, animals and weather (world.js, with the models of models/wild.glb read by models.js), the numbers on top (render.js) and sounds; see WILDPOST.md
│   ├── lasso/               Working title. src/ holds the rules (core.js: lines, loops and what they enclose, falling dots, fireflies), levels made from a seed and timed by the autoplayer (levels.js, bot.js), every number (config.js), the renderer (dots and fireflies drawn in code) and sounds; see LASSO.md
│   ├── patience-parlour/    solitaire in five variants: src/variants/ one file each (Klondike, FreeCell, Spider, Pyramid, TriPeaks: rules, finger moves, solver hooks, piles for the screen), one solver for all (solver.js), deal lists made offline by it (deals.js, npm run patience:deals), the game in progress with undo and saving (table.js), cards drawn in code (render.js) and sounds; see PATIENCE-PARLOUR.md
│   ├── tenfold/             one game, two variants on one page (Chips: columns; Honeycomb: hex stacks); src/core.js holds the shared rules (merge, deal window, targets), chips.js and hive.js each board, bot.js the autoplayer, render.js draws both; src/modes.js holds levels, sprint, daily twists and missions; see TENFOLD.md
│   ├── ironwing/            src/ holds the world (engine.js: fixed 60 Hz, pools), guns, bullet patterns, paths, the shop, levels (worlds → regions → level files, a generator built from hand-made blocks, each region's ground from a seed), the autopilot (bot.js), Intel's unit manual (intel.js) and its weapons chapter (armoury.js, with the firing range in render/range.js), render/ (sprites, Intel's moving unit picture in specimen.js, a ground painter per region in regions/ for the Sahara, Europe, the Mountains and the North Pole, army bases (with the Blender art: armybase.js), wrecks and craters, snow, all drawn in code) and ui/ (controls, hangar); sprites/ the units rendered in Blender (blender/ironwing/), sprites/ground/ the ground's textures and stamps; config.js has every number; see IRONWING.md
│   ├── scrap-circuit/       src/sim (car handling, hits, weapons, computer drivers, a race), src/season (rivals, offers, ranking, garage), src/tracks (one file each, build.js), src/render (three.js r186; models.js reads the cars made in Blender), src/ui (controls, garage, season screens); cars/ the cars made in Blender (.glb, from blender/scrap-circuit/); config.js has every number; see SCRAP-CIRCUIT.md
│   ├── emberholm/           src/world (island, places, scatter, collisions: pure maths), src/sim (walking, day and night), src/render (three.js r186), src/ui (controls, map); see EMBERHOLM.md
│   ├── skyloop/             src/ holds the rules (core.js), every number (config.js), the 30 planes as data (planes.js) drawn in code by sprites.js until Blender renders replace them (sprites/), the renderer, the autoplayer (bot.js) and sounds; see SKYLOOP.md
│   ├── driftlight/          src/ holds the rules (core.js: worlds, buildings, power, research, outposts, finds, projects, events, the Rift; expedition.js: steered runs), every number and all content (config.js), the autoplayer (bot.js), the renderer (planets drawn in code) and sounds; see DRIFTLIGHT.md
│   ├── tbd/                 Working title. src/config.js (every number: rings, grids, veins, battery, costs), src/world.js (the seeded planet in chunks and rings, no browser), src/base.js (the build grid, bases, placing, power grids, the pack and storage, goals; no browser), src/factory.js (machines, research, drone hubs and drones; no browser), src/map.js (the zoomable, filterable map), src/mobs.js (crawlers; no browser), src/styles.js (Dead and Frost: palettes and how each paints the ground), src/render.js and src/drawBase.js (things, veins, buildings, the hero, darkness and light), src/dev.js and src/scenarios.js (dev mode, ?dev); game.js holds input, battery, gathering, the HUD, building, building panels, portals and saving; see docs/games/tbd/DESIGN.md, FIRST-20-MINUTES.md, BASES-AND-FACTORY.md and SCRAP.md
│   └── loopline/            src/ holds the rules (engine.js: Critters, depot.js: Depot, lot.js: its car park), pictures, level generator, solver, renderers (renderDepot.js for Depot) and sounds; config.js has every number
├── shared/                  Things every game uses, kept in exactly one place
│   ├── js/                  platform.js, i18n.js (languages), economy.js (shared currency rules, see ECONOMY.md), gamenav.js (back button and menu), gamelobby.js (a game's own menu)
│   ├── css/                 gamenav.css, gamelobby.css: the neutral look of those, which each game restyles
│   ├── vendor/three/        three.js r128 (the 3D engine), served locally, and its GLTFLoader (Unscrew's 3D models)
│   ├── vendor/three-r186/   three.js r186 as ES modules, for new games (Scrap Circuit, Goldseam, Emberholm, Freightown, Wildpost); in release builds since Scrap Circuit went public
│   ├── vendor/rapier/       Rapier 0.19.3 (rigid-body physics, WebAssembly inside an ES module), used by Coin Dozer
│   └── icons/               App icon
├── blender/unscrew/         Blender sources of Unscrew's 3D models: helpers, build scripts, .blend files (docs/UNSCREW-BLENDER.md)
├── blender/scrap-circuit/   Scrap Circuit's cars after real ones: the kit (kit.py: the rules, a body lofted from cross sections with parts lying on it), a build script and .blend per car, exported to games/scrap-circuit/cars/ (docs/SCRAP-CIRCUIT.md)
├── blender/coin-dozer/      Coin Dozer's cabinet: cabinet.py builds it from the game's config (bevelled, light baked into vertex colours) and exports games/coin-dozer/models/cabinet.glb (docs/COIN-DOZER.md)
├── blender/goldseam/        Goldseam's art: workshop.py renders the workshop, its light as a panorama, the wheel and the cloth into games/goldseam/art/; cover.py the still of three mended pots (docs/GOLDSEAM.md)
├── blender/gates/           Gates' art: art.py renders the blocks, gates, frame, felt and stone from above into games/gates/art/atlas.webp; cover.py the 3D still of the tray (docs/GATES.md)
├── blender/nook/            Nook & Cranny's kit: kit.py the style sheet (camera, light, ink lines, snow and light masks), objects.py, more.py and places.py one function per object and the grounds, art.py renders and packs them into games/nook/art/ (docs/HIDDEN-OBJECTS.md)
├── blender/freightown/      Freightown's models: models.py builds 84 houses, skyscrapers, offices, shops, factories, vehicles, trains, metro parts and scenery (shapes.py, town.py, industry.py, transport.py), and pack.py packs them into games/freightown/models/town.glb (docs/FREIGHTOWN.md)
├── blender/idle-miner/      Idle Miner's models: models.py builds the miner, tools, excavator, trucks (site dumper, articulated hauler, rigid mining truck), loader, drill rig, the wash plant's modules, buildings and scenery (light baked into vertex colours) into games/idle-miner/models/site.glb (docs/IDLE-MINER.md)
├── blender/wildpost/        Wildpost's models: models.py builds the tiles, lighthouse and couriers (land.py) and the 20 animals (animals.py); kit.py bakes soft shading into the colours and packs all of it in one .glb (docs/WILDPOST.md)
├── blender/ironwing/        Ironwing's Blender units: the style sheet (kit.py), a build script and .blend per unit, rendered to games/ironwing/sprites/; ground.py and basedecor.py for the ground's textures and stamps (docs/IRONWING.md)
├── scripts/                 Developer tools (never shipped to players)
│   ├── serve.mjs            npm run dev: local server, also reachable from your phone
│   ├── build.mjs            npm run build: assembles dist/
│   ├── vendor-fonts.mjs     npm run fonts: downloads a game's Google Fonts into its fonts/ folder
│   ├── unscrew-models.mjs   npm run unscrew:models: screws and kept parts per Unscrew 3D model, plus screenshots
│   ├── unscrew-why.mjs      npm run unscrew:why: why a 3D model loses screws or parts (docs/UNSCREW-BLENDER.md)
│   ├── unscrew-shot.mjs     npm run unscrew:shot: screenshots of an Unscrew model as the game draws it (docs/UNSCREW-MODEL-QUALITY.md)
│   ├── ironwing-cover.mjs   npm run ironwing:cover: Ironwing's hub card, a still from a staged scene in the game (docs/IRONWING.md)
│   ├── tenfold-cover.mjs    npm run tenfold:cover: Tenfold's hub card, a still of a staged honeycomb (docs/TENFOLD.md)
│   ├── sortery-cover.mjs    npm run sortery:cover: Sortery's hub card, a still from a staged Nuts & Bolts board (docs/SORTERY.md)
│   ├── unscrew-cover.mjs    npm run unscrew:cover: Unscrew's hub card, a still of the 3D house in play (docs/UNSCREW-BLENDER.md)
│   ├── outbound-cover.mjs   npm run outbound:cover: Outbound's hub card, a still from a 3D shape level (docs/OUTBOUND.md)
│   ├── jade-cover.mjs       npm run jade:cover: Jade Pavilion's hub card, a still of a golden pair lifting off a Dragon table (docs/JADE-PAVILION.md)
│   ├── scrap-cover.mjs      npm run scrap:cover: Scrap Circuit's hub card, a still of a race on Rustyard with a car going up in flames (docs/SCRAP-CIRCUIT.md)
│   ├── bubbleworks-cover.mjs  npm run bubbleworks:cover: Bubbleworks' hub card, a still of a staged honeycomb with a group bursting (docs/BUBBLEWORKS.md)
│   ├── block-party-cover.mjs  npm run block-party:cover: Block Party's hub card, a still of a staged board with a row bursting (docs/BLOCK-PARTY.md)
│   ├── goldseam-cover.mjs   npm run goldseam:cover: builds three pots with the game's own code and has Blender photograph them (docs/GOLDSEAM.md)
│   ├── gates-levels.mjs     npm run gates:levels: Gates' 200 levels and 60 daily boards, made and solved offline into games/gates/src/data.js (docs/GATES.md)
│   ├── nook-hide.mjs        npm run nook:hide: finds good hiding places in every scene of Nook & Cranny and writes scenes/<id>.hides.js (docs/HIDDEN-OBJECTS.md)
│   ├── nook-seek.mjs        npm run nook:seek: how hard each item in a place of Nook & Cranny is to spot, and a sheet of cut-outs (docs/HIDDEN-OBJECTS.md)
│   ├── nook-cover.mjs       npm run nook:cover: Nook & Cranny's hub card, one corner by day, by night and in winter, without the things to find (docs/HIDDEN-OBJECTS.md)
│   ├── freightown-cover.mjs npm run freightown:cover: Freightown's hub card, a still of the finished city (docs/FREIGHTOWN.md)
│   ├── idle-miner-cover.mjs npm run idle-miner:cover: Idle Miner's hub card, a still of the autoplayer's site after 110 minutes (docs/IDLE-MINER.md)
│   ├── lie-low-sim.mjs      npm run lie-low:sim: how often each way of playing Lie Low gets home four nights, per level, also with other numbers (docs/LIE-LOW.md)
│   ├── lie-low-cover.mjs    npm run lie-low:cover: Lie Low's hub card, a still from a game by the autoplayer (docs/LIE-LOW.md)
│   ├── wildpost-sim.mjs     npm run wildpost:sim: how long Wildpost's races take, how close they are and who wins, per length and level (docs/WILDPOST.md)
│   ├── wildpost-cover.mjs   npm run wildpost:cover: Wildpost's hub card, a still of a race near the lighthouse (docs/WILDPOST.md)
│   └── lasso-sim.mjs        npm run lasso:sim: Lasso's levels as the autoplayer sees them, par and move limit (docs/LASSO.md)
├── tests/smoke.mjs          npm test: opens every game in a headless phone browser
├── tests/puzzles.mjs        npm test: Graphite's generators give unique puzzles, and the same ones every time
├── tests/economy.mjs        npm test: every game's prices and rewards follow docs/ECONOMY.md
├── tests/sortery/           npm test: Sortery's levels are fixed (Nuts & Bolts' exactly as before Sortery) and every Water level is solvable (rules.test.mjs in Node), e2e.mjs in a phone browser
├── tests/unscrew.mjs        npm test: every Unscrew model is in the fixed level order and named in every language, and its .glb file follows the part rules
├── tests/bubbleworks/       npm test: Bubbleworks' rules, powers, modes and levels (rules.test.mjs in Node), e2e.mjs in a phone browser
├── tests/block-party/      npm test: Block Party's rules, levels, deals, help, saving, frozen fingerprints and an autoplayer floor (rules.test.mjs in Node), e2e.mjs in a phone browser through real drags
├── tests/goldseam/          npm test: Goldseam's rules, every shape broken and 270 pots mended, geometry, texts, frozen fingerprints (rules.test.mjs in Node), e2e.mjs in a phone browser through real drags
├── tests/gates/             npm test: Gates' rules, solver, every stored level and daily board solvable in its par, mirrored levels, frozen fingerprints (rules.test.mjs in Node), e2e.mjs in a phone browser through real drags
├── tests/nook/              npm test: every round of every puzzle in Nook & Cranny is fair and can be finished (rounds.mjs, in four quarters at once), keys, wishes, hints, zoom maths (rules.test.mjs in Node), e2e.mjs in phone browsers with real fingers, five parts at once
├── tests/freightown/        npm test, in Node: Freightown's money, land, growth and saving (rules.test.mjs), the autoplayer's pace on three maps (pace-*.test.mjs), the finished city (town.test.mjs), levels, tunnels and subways (levels.test.mjs), changing roads and rails (control.test.mjs), all texts in both languages (texts.test.mjs); in a phone browser with real touches: e2e.mjs (the money game), big-e2e.mjs, levels-e2e.mjs and control-e2e.mjs
├── tests/idle-miner/        npm test: Idle Miner's rules, a pit's shape and what a step costs, blocking and moving a plant, targets, mothballing, water, orders, land, crews and haulers, the shop, saving, time away and the autoplayer's pace (rules.test.mjs in Node), e2e.mjs in a phone browser that taps, pans, zooms, moves a plant, mothballs a site and buys land
├── tests/lie-low/           npm test: Lie Low's town, walking, cabs and yards, false clues, the night with two break-ins, officers who never cheat and whose sums match every route written out, losing, saving and an autoplayer check that being sly pays (rules.test.mjs in Node), e2e.mjs in a phone browser through real taps
├── tests/wildpost/          npm test: Wildpost's routes (nobody can shut one), strength, trails, weather, camp, huts, parcels, the end of a race, saving, taking back and the computer players' levels (rules.test.mjs in Node), the tilted camera and the model file (view.test.mjs), e2e.mjs in a phone browser through real taps
├── tests/lasso/             npm test: Lasso's lines, loops, fireflies, levels won by the autoplayer, saving and frozen fingerprints (rules.test.mjs in Node), e2e.mjs in a phone browser through real drags
├── tests/patience-parlour/  npm test: Patience Parlour's rules for every variant, undo and saving, the deal lists won again by the solver, frozen fingerprints (rules.test.mjs in Node), e2e.mjs in a phone browser through real taps and drags
├── tests/tenfold/           npm test: Tenfold's rules for both variants, frozen deals and an autoplayer floor (rules.test.mjs), its modes and extras (modes.test.mjs), e2e.mjs in a phone browser
├── tests/loopline/          npm test: Loopline's rules for every mode, every level of every track solvable and pinned (rules.test.mjs in Node), e2e.mjs in a phone browser
├── tests/wallbreaker/       npm test: Wallbreaker's acceptance criteria (rules.test.mjs in Node, e2e.mjs in a phone browser)
├── tests/emberholm/         npm test: Emberholm's island and walking (rules.test.mjs in Node), e2e.mjs in a phone browser in landscape
├── tests/scrap-circuit/     npm test: Scrap Circuit's tracks, handling (also with a thumb), races, weapons, garage sums and a whole season won by the autopilot (rules.test.mjs in Node), the cars from Blender (models.test.mjs), e2e.mjs in a phone browser in landscape
├── tests/ironwing/          npm test: Ironwing's levels, weapon balance, shop sums and world rules, the autopilot clearing level 1 (rules.test.mjs in Node), ground per region (regions.test.mjs), generated levels and threat (generate.test.mjs), SAM sites (sam.test.mjs), army bases, Europe, the Mountains and the North Pole (bases/europe/mountains/northpole.test.mjs), Intel and its demo flights (intel.test.mjs), Intel's weapons and the firing range (armoury.test.mjs), Europe's zeppelin (zeppelin.test.mjs), e2e.mjs in a phone browser in portrait
├── tests/driftlight/       npm test: Driftlight's rules, expeditions, time away, saving and the pace bands (rules.test.mjs in Node), e2e.mjs in a phone browser
├── tests/skyloop/           npm test: Skyloop's rules, flying, prices, crates, airfields, time away, balloons, orders, chains, seasons and perks, and the balance bands (rules.test.mjs in Node), e2e.mjs in a phone browser
├── tests/coin-dozer/        npm test: Coin Dozer's acceptance criteria (rules and sim tests in Node on the real physics, e2e.mjs in a phone browser)
├── docs/                    Guides (this file, Android publishing, roadmap)
├── dist/                    (generated) the exact files that go into the app; not committed
└── android/                 (generated once by Capacitor, then committed) the Android project
```

The rule of thumb: **`games/<name>/` holds everything that makes a game *that* game. `shared/` holds only what is truly identical.** A game folder can be zipped up and still make sense on its own. That is also what makes a standalone single-game app possible later (`npm run build -- --game outbound`).

## Where we started (analysis of the original four files)

The four games began life as single, self-contained HTML files (built as Claude artifacts). That is a great way to prototype, but it had three problems for an app:

| Problem | Why it matters on a phone | What was done |
|---|---|---|
| three.js loaded from a CDN (`cdnjs.cloudflare.com`) | The app would show a blank screen without internet, and every launch made a network request: against the mission, and slower. | Vendored into `shared/vendor/three/`, loaded once from the app itself. |
| Fonts loaded from Google Fonts | Same offline problem. Google also sees every launch. | Self-hosted per game in `games/<name>/fonts/` (Latin subsets only, about 50–150 KB per game), with their OFL licences. |
| 3,000-line files mixing HTML, CSS and JS | Hard to edit, hard to review in git, no syntax highlighting. | Split into `index.html` / `style.css` / `levels.js` / `game.js`. The code itself is **unchanged** (verified byte for byte). |

Each game's inline `<script>` blocks became external classic `<script src>` files in the same order. Classic scripts share one global scope, so behaviour is identical.

### The games at a glance

| Game | Language | JS lines | Rendering | Saves under (localStorage) | Notable |
|---|---|---|---|---|---|
| Jade Pavilion | English + Dutch | ~610 | three.js 3D table | `jade-pavilion-v1` | Seeded generator, daily challenge, table themes |
| Sortery | English + Dutch | ~2,900 (core ~300, Nuts & Bolts ~1,160, Water ~1,350) | Nuts & Bolts: three.js + 2D canvas particles; Water: 2D canvas, frame loop only while something moves | `nutsbolts:*` (Nuts & Bolts, unchanged), `sortery.water:*`, `sortery.variant` | Two variants on one set of rules (`core.js`); generator and solver in a Web Worker (built from a Blob); washers and drops. See [SORTERY.md](SORTERY.md) |
| Outbound | English + Dutch | ~2,650 | 2D canvas, three.js loaded on demand for 3D modes | `outbound.*` | Three level generators (flat, box, shapes), light/dark theme, haptics, shop. See [OUTBOUND.md](OUTBOUND.md) |
| Unscrew | English + Dutch | ~1,010 | three.js 3D objects | `unscrew.v2` | 2D plates + 3D models made in Blender (catalogue in [UNSCREW-MODELS.md](UNSCREW-MODELS.md); how to make one in [UNSCREW-BLENDER.md](UNSCREW-BLENDER.md), and [UNSCREW-MODEL-QUALITY.md](UNSCREW-MODEL-QUALITY.md) for how to make them look good), free play (any model on any difficulty, outside the run), coins and shop |
| Graphite | English + Dutch | ~2,200 | 2D canvas, redraws only on change | `graphite.v1` | Five logic puzzle types, generators in a Web Worker, logic-based hints, five dailies |
| Wallbreaker | English + Dutch | ~3,300 (ES modules) | 2D canvas, frame loop only while a level is played | `wallbreaker.save` | Brick breaker, seven modes on one engine (`src/engine.js`, fixed 120 Hz, swept collision); seeded levels; its own economy in `src/config.js`; service worker for offline install. See [WALLBREAKER.md](WALLBREAKER.md) |
| Coin Dozer | English + Dutch | ~2,900 (ES modules) | three.js r128 + Rapier physics, instanced coins, a cabinet made in Blender; nothing runs while paused or hidden | `coin-dozer.save` | Coin pusher: fixed 60 Hz physics, seeded board, prizes and bonus events; its own economy in `src/config.js`; service worker for offline install. See [COIN-DOZER.md](COIN-DOZER.md) |
| Crystal Reels | English + Dutch | ~6,000 (ES modules) | DOM + SVG, no canvas except particles; frame loop only while something moves | `honest-arcade.slots.save.0/1` | Slot machines with play money; maths engine + simulator in `games/crystal-reels/src/engine`, see [SLOTS.md](SLOTS.md) |
| Starflip | English + Dutch | ~2,200 (ES modules) | 2D canvas, a cached layer per table; frame loop only while playing | `starflip.v1` | Pinball with missions and bonus tables; its own physics in `src/physics.js` (fixed 600 Hz), rules in `src/rules.js`. See [STARFLIP.md](STARFLIP.md) |
| Loopline | English + Dutch | ~5,400 (ES modules) | 2D canvas, pixel sprites (Orbit: three.js); frame loop only while something moves (Depot: while a level is played, at most 30 fps) | `loopline.v3` | Colour-matching puzzle in three modes (Depot: a crowd and a jammed car park; Critters; Orbit in 3D) × three difficulty tracks; rules in `src/engine.js` and `src/depot.js` (ticks), seeded levels built from a solution in `src/levels.js`, hint solver in `src/solver.js`. See [LOOPLINE.md](LOOPLINE.md) |
| Bubbleworks | English + Dutch | ~2,400 (ES modules) | 2D canvas, cached bubble sprites; frame loop only while something moves | `bubbleworks.v1` | Bubble shooter in space: Classic, Levels, Endless and a daily level on one engine; powers collected on the board; seeded levels checked by an autoplayer (`src/bot.js`), results stored by `npm run bubbleworks:levels`. See [BUBBLEWORKS.md](BUBBLEWORKS.md) |
| Tenfold | English + Dutch | ~1,900 (ES modules) | 2D canvas, the renderer replays the game's events; frame loop only while something moves | `tenfold.v1` | Ten of a kind merge into the next number, in two variants: Chips (columns, Deal) and Honeycomb (hex stacks); endless runs saved after every move, a daily with a weekday twist, levels, sprint and past days (each with its own save slot), hold, orders, wild and frozen pieces, missions, Hint, Undo and Clear; deals from a seed, tuned by an autoplayer (`npm run tenfold:sim`). See [TENFOLD.md](TENFOLD.md) |
| Block Party | English + Dutch | ~1,850 (ES modules) | 2D canvas, blocks and gems drawn in code and cached as sprites; frame loop only while something moves or a piece is held | `block-party.v1` | Block puzzle on an 8×8 board: drag three pieces at a time, full rows and columns burst. Classic (endless, combos, kinder deals early on) and Gems (levels with rubies, sapphires, emeralds and topazes to collect, stars by pieces used) plus a daily gem board; help (Undo, Swap, Bomb) for coins, also when stuck; levels from a seed, each checked winnable by the autoplayer (`npm run block-party:sim`). See [BLOCK-PARTY.md](BLOCK-PARTY.md) |
| Goldseam | English + Dutch | ~2,500 (ES modules) | three.js r186 (ES modules) on a see-through canvas over two Blender pictures; paintings drawn in 2D canvas and used as textures; frame loop only while something moves, fewer pixels when a phone can't keep up | `goldseam.v1` | A jigsaw in the round: put a broken pot back together shard by shard, the cracks fill with gold. Turned, lost and borrowed shards; 36 pots with a story, then endless ones, a daily, and a shelf with everything you mended. See [GOLDSEAM.md](GOLDSEAM.md) |
| Nook & Cranny (working title) | English + Dutch | ~1500 (ES modules) | WebGL without a library: ground, shadows, then some 350 sprites from two Blender atlases, back to front; swaying, snow, night with lamps and a pencil look in the shaders; about 25 frames a second at rest, none after 90 seconds | `nook.v1` | Hidden objects: 21 puzzles in seven places on a map, built from a kit of about 230 objects; things that open, keys, wishes, hidden again from a seed, a round a day; a grid of what is visible where decides what a tap hits. Prototype. See [HIDDEN-OBJECTS.md](HIDDEN-OBJECTS.md) |
| Freightown (working title) | English + Dutch | ~3,600 (ES modules) | three.js r186 (ES modules), instanced Blender models, roads and land built in code | `freightown.v1` | City builder on freight: free roads, rail and metro on eight levels, zones, an airport; fifteen goods in nine recipes, skyscrapers and land for sale, driven by trucks and trains that find their own way. A finished city to try everything for free. See [FREIGHTOWN.md](FREIGHTOWN.md). |
| Gates (working title) | English + Dutch | ~2,000 (ES modules) | 2D canvas with sprites rendered in Blender (one 38 KB atlas); each block put together once from quarter cells and coloured with `hard-light`; frame loop only while something moves | `gates.v1` | Sliding-block puzzle: drag blocks out of a wooden tray through the gate of their colour; one-way blocks, iced blocks, stones. 200 levels and 60 daily boards built backwards from an empty board and solved offline (`npm run gates:levels`), par from the solver, free undo and hints. Prototype. See [GATES.md](GATES.md) |
| Wildpost (working title) | English + Dutch | ~1,500 (ES modules) | three.js r186 (ES modules), instanced Blender tiles, with a 2D canvas on top for the numbers; background movement at 30 frames a second, less on slow phones; flat 2D map without WebGL | `wildpost.v1` | Deck-building race over a hex route from a seed; a race is saved as its moves ([WILDPOST.md](WILDPOST.md)) |
| Lie Low (working title) | English + Dutch | ~1,600 (ES modules) | 2D canvas with zoom; the town is drawn once whole and once for where you look, and those pictures move along; about 24 fps while you think, still with "reduce motion" | `lie-low.v2` | Hidden movement: four nights of a break-in and getting home, past officers who only learn where you've been. An eye shows what they think; afterwards you watch it back. A town per seed, and a daily. Prototype. See [LIE-LOW.md](LIE-LOW.md) |
| Lasso (working title) | English + Dutch | ~1,500 (ES modules) | 2D canvas, dots and fireflies drawn in code and cached as sprites; frame loop while something moves, about 24 fps while fireflies glow | `lasso.v1` | Connect-the-dots puzzle: join dots of one colour; a closed loop clears its colour and lassoes everything inside, fireflies too. Levels and a daily from a seed, par and move limit set by the autoplayer (`npm run lasso:sim`). Prototype. See [LASSO.md](LASSO.md) |
| Patience Parlour | English + Dutch | ~2,200 (ES modules) | 2D canvas, cards drawn in code and cached as sprites per size, animated by card; frame loop only while something moves | `patience-parlour.v1` | Solitaire: Klondike (draw 1 or 3), FreeCell, Spider (1, 2 or 4 suits), Pyramid and TriPeaks, a daily deal for each; tap or drag, free undo and hints, Finish; every deal from a list the solver made offline (`npm run patience:deals`), so each can be won. See [PATIENCE-PARLOUR.md](PATIENCE-PARLOUR.md) |
| Inkfield | English + Dutch | ~1,500 (ES modules) | three.js r128, top-down; land smoothed on the GPU only where it changed | `inkfield.v1` | Territory game against computer players; rules in `src/sim.js` (fixed 60 Hz, grids), bots in `src/bots.js`. Prototype. See [INKFIELD.md](INKFIELD.md) |
| Camper Crew | English + Dutch | ~1,250 | three.js 3D (r128), renders only while playing | `camper-crew.v1` | Grey-box action prototype; seeded roads in `levels.js`; touch stick, keyboard and gamepad |
| Ironwing | English + Dutch | ~3,700 (ES modules) | 2D canvas, sprites and ground drawn in code once and cached; frame loop only while flying | `ironwing.v1` | Vertical shooter in portrait with a ship shop: fixed 60 Hz world in `src/engine.js` with pools and a hit grid, every part and number in `src/config.js`, Earth's four regions: the Sahara's first levels as files and endless generated levels in every region, hand-made missions in levels/missions/, army bases (levels/bases.js), blueprints, threat per level against the ship's power (`THREAT` in config.js, `shipPower` in shop.js), a level selector for test flights, Intel (a unit manual with each unit moving, at real size, and in a demo flight). In release builds as a prototype since 2026-12-03. See [IRONWING.md](IRONWING.md) |
| Scrap Circuit | English + Dutch | ~3,900 (ES modules) | three.js r186 (ES modules), landscape; frame loop only while racing, a still frame behind the menus | `scrap-circuit.v1` | Top-down combat racer with a season: own 2D physics at a fixed 120 Hz in `src/sim`, six tracks built from splines, fifteen rivals and a champion, the garage; cars made in code, the Tin Can made in Blender (after a Peugeot 208). In release builds as a prototype since 2026-12-10. See [SCRAP-CIRCUIT.md](SCRAP-CIRCUIT.md) |
| Emberholm | English + Dutch | ~2,000 (ES modules) | three.js r186 (ES modules), landscape; capped at 30 fps; the start screen stops drawing once the island is built | `emberholm.v1` | Open-world RPG, milestone M0 (walk): a seeded island in chunks, instanced trees, day and night, map. Experimental (not in release builds). See [EMBERHOLM.md](EMBERHOLM.md) |
| Skyloop | English + Dutch | ~2,300 (ES modules) | 2D canvas, the scenery painted once per size, planes drawn in code once per size; at most 30 fps while visible | `skyloop.v1` | Merge game: drag planes together, the best ones fly a loop and earn coins; 30 tiers, seven airfields, gift crates, turbo, balloons, flight orders, merge chains, and seasons: the apron's best planes become stars for perks in the Flight School, each season with its own weather; time away at half speed (no ads, no notifications); rules in `src/core.js`, every number in `src/config.js`, balance checked by an autoplayer (`npm run skyloop:sim`). Prototype, in release builds. See [SKYLOOP.md](SKYLOOP.md) |
| Driftlight | English + Dutch | ~3,700 (ES modules) | 2D canvas, planets drawn in code once per size; at most 30 fps while visible | `driftlight.v1` | Idle game about expansion in space: worlds with buildings that grow in place (no slots, no logistics), power as a budget, research, a scout you steer on expeditions (rocks, beams, drones, derelicts, deeper legs) that brings back exotic matter, relics, crew and blueprints; specialisations, foremen, projects and events; outposts in new systems, then part two across the Rift into generated sectors; the story unfolds tab by tab. Time away at half speed for up to a day. Rules in `src/core.js` and `src/expedition.js`, every number and all content in `src/config.js`, pace checked by an autoplayer (`npm run driftlight:sim`). Prototype, in release builds. See [DRIFTLIGHT.md](DRIFTLIGHT.md) |
| TBD (working title) | English + Dutch | ~4,000 (ES modules) | 2D canvas, ground painted once per chunk and style and cached; frame loop only while visible | `tbd.v1` | Automation RPG, milestone M2 (bases and the first factory): a seeded dark, dead planet with no edge, laid out in rings (crash site, veins, open land, the Deep Dark); battery and hull, gathering scrap and ore, crawlers with an auto-firing zapper and missiles, a square build grid, bases around charging docks with storage, nameable portals and a quantum fabricator, power grids (solar, a thermal tap on the vent, pylons), miners, smelters, presses, an assembler, a research center with endless research, drone hubs whose drones move items, a goal card, scan, a map that zooms and filters, two styles (Dead, the default, and Frost), and a dev mode with scenarios (`?dev`). Prototype, in release builds since 2026-12-11. See [games/tbd/DESIGN.md](games/tbd/DESIGN.md), [FIRST-20-MINUTES.md](games/tbd/FIRST-20-MINUTES.md) and [BASES-AND-FACTORY.md](games/tbd/BASES-AND-FACTORY.md) |

Graphite came later and was written for this repository directly, not as an artifact. It already uses `Platform.home()` and `Platform.haptic()`, draws nothing while the board is idle, and has no three.js at all.

All five save under different keys, so they can safely share one app (one "origin") without overwriting each other's progress.

### What's duplicated (and what to do about it)

Every game re-implements the same small building blocks:

| Building block | Where | Same code? |
|---|---|---|
| Seeded random (`hashStr`, `mulberry32`, `shuffle`) | all four, **three copies inside Outbound's `levels.js` alone** | **No.** Different hash functions per game. |
| localStorage load/save wrapper with try/catch | all four | Same idea, different shape |
| Sound effects synthesised with WebAudio (no audio files) | all four | Different sounds per game (that's look and feel) |
| WebGL renderer setup, pixel-ratio cap (`min(dpr, 2)`), resize | the 3D games | Nearly identical |
| Touch input: tap vs. drag, pinch-zoom, orbit camera | Jade, Unscrew, Outbound 3D | Similar |
| Tweens / easing, toast messages, overlays | all four | Similar |
| `window.claude.hot` hooks | all four | Leftovers from the artifact environment. Harmless no-ops in a browser or app. |

**Important: do not "deduplicate" the level generators' random functions.** For Graphite this is enforced: `tests/puzzles.mjs` stores a fingerprint of the first levels of every type and tier, and fails if they change. Every level and every daily puzzle is computed from a seed. Swap one hash function for another and every level changes: players' saved progress ("level 37, 3 stars") would then point at a different puzzle. Treat each game's generator as frozen unless you bump its save version on purpose.

## How to improve it from here

### 1. A small shared *platform* layer (do this first)

What really should be shared are the things that talk to the **device**, because those change when you go from browser to Android to iOS:

```
shared/js/platform.js
  Platform.storage    get/set progress (localStorage today; Capacitor Preferences later, see the Android guide)
  Platform.haptics    vibrate on supported devices (Outbound already does this; others could too)
  Platform.onPause    app goes to background → pause music/timers, save
  Platform.home()     back to the hub (needed on iOS, which has no back button)
  Platform.isApp      true inside the Android/iOS app, false in the browser
```

Each game then calls `Platform.home()` from **its own** menu, styled in its own way. The look stays separate; only the plumbing is shared.

### Navigation: the same in every game, in each game's style

Every game has the same two corner buttons, from `shared/js/gamenav.js` (`GameNav.create`):

- **Top left, back.** In a level it goes to the game's own menu, on that menu to the arcade. The game says where with `nav.setBack(fn, label)` whenever its screen changes; `nav.setBack()` means "to the arcade". The Android back button does the same (`Platform.onBack`).
- **Top right, ☰.** A drawer from the right, like the hub's menu. The game lists its items (actions, switches, choices, folding "how to play" text) in a function that runs on every open; "Keep screen on" and "Back to arcade" are always added at the bottom. `onOpen`/`onClose` let a game pause while it's open.

**Keep screen on** is automatic and needs nothing from a game: `shared/js/platform.js` asks the browser for a Screen Wake Lock in every game (not on the hub), so the phone doesn't sleep mid-round. It is on by default; the switch in the drawer (added by `gamenav.js`, hidden where the browser has no Wake Lock) turns it off, and the choice is remembered for all games (`localStorage` key `arcade.keepAwake`). The browser drops the lock when the page is hidden, so it is requested again on return and on the first tap. Code that wants to read or set it uses `Platform.keepAwake` (`supported`, `enabled()`, `set(on)`).

The game decides where the two buttons go: into its own top bar (Graphite, Outbound, both Sortery variants, Crystal Reels, the head of each Wallbreaker menu screen, and the HUD of Unscrew, Camper Crew and Wallbreaker) or into a bar of their own fixed to the top corners (`GameNav.bar(nav)`, for screens without a header). The look comes from `--gn-*` variables that each game sets in its `style.css` (listed at the top of `shared/css/gamenav.css`); a game may restyle `.gnav-btn` further, as Nuts & Bolts does with its hex buttons. `npm test` fails for a game without both buttons.

### A game's own menu: the same layout in every game

Between the arcade and a level sits the game's own menu, its lobby. `shared/js/gamelobby.js` (`GameLobby`) gives the parts, each a plain element the game puts in its own markup, top to bottom:

| Part | What it is | Who has it |
|---|---|---|
| `GameLobby.wallet` | the balance, next to ☰; a tap opens the shop | every game with a shop |
| `GameLobby.daily` | today's puzzle, with Play | games with a daily |
| `GameLobby.choice` | variants side by side (2D/3D, flat/boxes/shapes) | games with variants |
| `GameLobby.tabs` | difficulties (or modes) as tabs that scroll sideways | games with more than one |
| `GameLobby.play` | where you are, with one big Play (and Resume or New run beside it) | every game |
| `GameLobby.levels` | every level as a tile with its stars, a page at a time; the next one ringed, later ones locked | every game with levels |

A game leaves out what it doesn't have and rebuilds the parts when something changes (a tab chosen, a level won). The look comes from the same `--gn-*` variables as the drawer, plus a few of its own (listed at the top of `shared/css/gamelobby.css`). Games with runs pass `playable(n)` so the grid shows the stars of every level but only starts the ones the rules allow. Outbound, Graphite and Crystal Reels have their own code for this layout, from before the kit; move them onto it when they're next touched.

### 2. Extract when you touch, not in one big refactor

The games work. A big-bang refactor of ~6,900 lines would mostly create bugs. Instead:

- When you fix or extend something in a game, and it's identical in another game, move it to `shared/js/` and make both use it.
- New games start from the shared pieces (renderer setup, input, tweens, sfx helpers).
- Keep `npm test` green after every step: it catches JS errors and missing files in every game.

### 3. three.js version: stay on r128 for now

r128 is from 2021; current three.js is far newer. Upgrading is **not** a drop-in change:

- The global `THREE` script build was removed (r160). Newer versions are ES modules only, so the games would need `import` statements and, realistically, a bundler.
- Colour management changed (r152): `outputEncoding` / `sRGBEncoding` became `outputColorSpace`, and the defaults shifted. Jade and Unscrew would look subtly different.
- Several APIs used here were renamed.

So: keep r128 for these four games. When you start a **new** game, or decide to modernise one, move that one game to ES modules + [Vite](https://vitejs.dev) + current three.js, and compare screenshots (`npm test` saves them) before and after. Both versions can live side by side in `shared/vendor/` during the transition.

### 4. When to add a bundler

Not yet. Plain files keep the setup simple: edit, refresh, done. Add Vite when one of these becomes true: you want ES modules or npm packages in the games, you want minification (the whole app is only ~1.4 MB, so this matters little), or you upgrade three.js.

### 5. Languages

Every page is in English (the default) and Dutch. The player picks the language on the hub (Graphite's Settings has the same switch), and every game follows it.

- `shared/js/i18n.js` is the shared part: `I18n.t(key, vars)`, the `data-i18n` attributes for markup, and the stored choice (`honest-arcade.lang` in localStorage). Switching reloads the page, so nothing stays behind in the old language.
- Each game keeps its text in `games/<name>/strings.js`, with `en` and `nl` side by side. Game code uses a local alias, `const _t = I18n.t`. Plurals and word order that differ per language are small functions in the dictionary.
- Never translate anything that feeds a seed. Jade Pavilion's level names, for example, are stored as word indices (`"3.5.2"`), and `strings.js` turns those into "Floating Pavilion of Quiet Rain" or "Het Zwevende Paviljoen van Stille Regen".
- To add a language: add it to `LANGS` in `i18n.js`, then add a block to every `strings.js`. `npm test` opens every page in every language and fails on a missing key.


## Why links say `index.html` explicitly

The hub links to `games/outbound/index.html`, not `games/outbound/`. Inside the Android/iOS app, Capacitor answers requests for paths without a file extension with the *root* `index.html` (that's how single-page apps get routed), so a link to a folder would land back on the hub. Always link to the file.
