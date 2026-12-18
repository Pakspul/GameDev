# Idle Miner

**Working title.** You run a small mining company. You don't dig yourself: you choose **where** to dig, **who** digs there and **where the wash plants stand**. A dig site starts as a ring of stakes on grass and becomes a hole that gets deeper and wider; workers with shovels start it, excavators take over the heavy work. Haulers (first wheelbarrows, later trucks) drive on their own from the holes' spoil heaps to the wash plant, and the plant washes the dirt into money. Holes that touch slowly **merge** into one pit. A hole can't grow into a wash plant: **move the plant to keep digging**. The deeper the ground, the more a tonne is worth.

It started on 18 December 2026 from the player's own concept, with "Dig Deep" (a YouTube Playables idle game) and two screenshots of a mining-sim look as references. The genre's loop is free to use; the name is a working title (an "Idle Miner Tycoon" exists in the stores, so it has to change before a release), and the site, models, numbers and twists are our own.

**Status: third concept, on the hub as Prototype.** The first concept (plots, a ladder and an inclined lift) and the second (one pit with a ramp, you walking and digging with a stick) were rebuilt in December 2026 after the player's looks at them; see *History*. Not yet tested by a person on a real phone; the pace comes from the autoplayer (below).

## The concept (the player's words, summarised)

First round:

- An idle miner: a patch of earth you mine, first by hand, then with hired people, then with machines, until it feels like a machine. Top-down with a little angle. Models from Blender, so it feels alive. Managers maybe, later.

Second round, after playing the first concept:

- Fun, with potential, but it turned into waiting fast: **the lift was the bottleneck** within minutes.
- Workers and excavators all worked in a small space, miners in a 2×4 grid: it looked stupid.
- Make it feel like **owning a mining company**: start flat and dig a hole that grows deeper and wider, with **roads**; no single elevator. Real vehicles from mine sites, like an articulated hauler (the player named the Volvo A60H), driving to the **wash plant** to dump.
- Wash plants that can be upgraded and **grow bigger**: the washing decides how much money it makes.

Third round, after playing the second concept:

- Fun, but **it becomes a waiting game fast**.
- In phase one **workers do the digging**, and they can dig **anywhere**: where they dig, a hole appears and gets deeper. Later **excavators** do the heavy work and the holes get deeper.
- **Holes that touch slowly merge**, depending on how they grow.
- **The player isn't a person any more**, but manages who builds where. **Haulers haul automatically.**
- **Wash plants can be moved**; otherwise they block a dig site's growth, and the game should say so ("move the wash plant to keep digging").

## How it plays

You pan the site with one finger, pinch (or the zoom button, or Z) to zoom, and **tap** to choose:

- **Tap grass**: a panel offers *Dig here* (free; up to 32 sites). It says why not when the spot is too close to a plant, the office, the fence or another hole.
- **Tap a site**: its depth, layer and status (*starting*, *digging*, *blocked by the wash plant / office / fence*, *full*), with − and + for workers and excavators on it. When nobody is free, + is a buy button with the price. A site has room for 2 workers at first, more as it gets wider (up to 10), and for an excavator from 3 m, a second from 15 m, a third from 40 m.
- **Tap a wash plant**: upgrade it, or **move** it. Moving shows a ghost on the ground that follows your finger, green where it fits and red where it doesn't, then *Put it here* or *Cancel*. The plant stops washing for a few seconds while it moves.

Money comes from a chain of three steps. The bar at the bottom left shows each in tonnes an hour and marks the slowest in red; tapping a step opens the shop at that section (dig, haul, wash).

| Step | Who does it | Grows with |
|---|---|---|
| **Dig** | Workers you put on a site (they walk there from the yard), excavators on deeper sites, drill and blast for hard rock | more workers, better tools, excavators, bigger excavators, blasting, more sites |
| **Haul** | Haulers, on their own: each takes the fullest spoil heap to the plant with the most room, routing round the holes. First wheelbarrows pushed by workers, then a site dumper, 12/30/60 t articulated haulers, 150/320 t rigid mining trucks | more haulers, the fleet's model (one upgrade for all), a better road (from the first truck) |
| **Wash** | The wash plants: from a sluice box to a hopper, conveyor, trommel, screen and sluice runs, more lines, a water tank, a loader | a bigger plant (tonnes an hour, and a bigger footprint), better recovery, a second and third plant |

Between the steps are two buffers: the **spoil heap** next to each site (holds 3 loads; when it's full the site's crew waits) and the **stockpile** at each plant (90 seconds of washing).

**A hole** is worked out from the tonnes dug at that site: real depth is `(tonnes / 0.12) ^ 0.4` metres. On screen it sinks to at most 6.5 m (`shownDepth`), its floor grows from 1 to 3.5 m radius, and each 1 m bench adds 1.2 m to the radius; the benches have the colour of the layer they were dug through, the floor shows the depth in metres.

**Blocked**: a hole stops widening when its rim reaches a wash plant (0.6 m gap), the office's yard or the fence. Then it stops digging altogether, its label turns red, a toast and the hint line say *move the wash plant to keep digging*, and the site's panel has a button for it. Workers and excavators on a hole blocked by the office or fence should go elsewhere: the hint says so.

**Merging**: when two holes overlap, a channel opens between their centres. 30% of what either digs goes into the ridge until it's gone (how much that takes depends on how big the holes were when they met); then they show as one pit, with benches round both. A merge stops if the channel would run into a plant or the office.

**Layers** (`CONFIG.layers`, $ a tonne before washing): topsoil, clay (5 m), gravel (15), stone (30), copper (60), iron (100), silver (160), gold (250), gems (400), crystal (650). Deeper is worth more and harder to dig (`hard` multiplies dig time; blasting takes a share off). Each site digs its own layer; a deep site pays more for each tonne.

**Time away**: the site runs on while the game is closed, up to 12 hours (`CONFIG.away.cap`), in steps of a second through the same rules, so time away earns what watching would have.

**First steps** are guided by a line at the top and a yellow arrow: *tap the ground to choose where to dig*, then *your worker digs; the wheelbarrow takes the dirt to the sluice box*, *hire a worker*, and later *your sites are full: start another*, *no room to grow the wash plant: move it*, and a pointer to the bar of three steps. A blocked site always comes first.

## Decisions (and why)

| Question | Decision |
|---|---|
| Why no player character? | The player asked for it, and walking and digging by hand made the first minutes about walking rather than deciding. Now every tap is a decision: where, who, which plant where. |
| Why can holes be anywhere? | So the site is the player's: where you start a hole decides where the haul roads go and which plant gets in the way later. The site is 180 × 124 m inside the fence, room for 32 holes (it was 90 × 62 m with 8; the player asked for four times the land, and the fence moved out round the same office and plant, so old saves still fit). |
| How do holes merge? | Each touching pair gets a link with a progress `m` from 0 to 1. The channel between them is a capsule whose radius grows with `m`, and the height at a point is the lowest of the holes and channels there. A link is one number in the save, and the same function draws the ground and answers where crews and haulers can stand. |
| Why do plants block holes? | It's the player's request, and it makes moving a plant a regular decision. A plant upgrade also needs room: a bigger plant doesn't fit when a hole is close, so the shop says *no room* until you move it. |
| How do haulers find their way? | A straight line from heap to plant, bent round any hole in the way (a detour along a circle past the rim). Each trip is a list of legs with durations, so the result doesn't depend on the frame rate (`rules.test.mjs` checks 1/60 s against 1 s). One hauler at a time loads at a heap and one at a time tips at a plant. |
| Real truck names? | No brands in the models or the game: the haulers are generic articulated dump trucks "in the class of" the A60H, and the rigid trucks generic mining trucks. |
| Where does the money come from? | Only from the plants. Dirt is worth `layer value × recovery` a tonne. |
| One currency? | For now, yes. [IDLE-IDEAS.md](IDLE-IDEAS.md) asks for more than one resource so spending is a choice; see *Next*. |
| Where's the economy rule from ECONOMY.md? | Idle Miner has its own economy, like Wallbreaker and Coin Dozer: no levels, stars or help to buy. Dollars can't be bought (rule 9). |
| Old saves? | The second concept saved under `idle-miner.v2`; this one uses `idle-miner.v3` and starts over. |

## Pace

The autoplayer (`src/bot.js`) plays like a manager: it starts sites on open ground (away from plants and other holes), puts free workers and excavators where there's room, moves a plant when it blocks a hole or when the plant upgrade needs room, and buys what costs least, weighting the slowest step. `tests/idle-miner/rules.test.mjs` holds it to bands:

| First… | Now | Band |
|---|---|---|
| worker hired | 1.0 min | 0–3 min |
| hauler | 3.5 min | 1–8 min |
| plant upgrade | 17 min | 8–25 min |
| dumper (fleet) | 21 min | 12–35 min |
| excavator | 26 min | 15–45 min |
| second plant | 72 min | 45–110 min |

Longest wait between purchases: about 5 minutes in the first hour and 7 in the second (the test allows 7 and 10). In 110 minutes it starts at least 3 sites, moves a plant at least once and merges holes; the deepest is about 45 m (band 30–120).

**Known**: after about 100 minutes the money grows fast, and the content runs out around 2.5–3 hours (320 t trucks, the biggest plants). That's the part to work on next.

Run `npm run test:idle-miner` after changing a number in `src/config.js`.

## Models from Blender

`blender/idle-miner/models.py` builds every model and exports one file, `games/idle-miner/models/site.glb` (about 2.2 MB), with Unscrew's kit (`blender/unscrew/unscrew_kit.py`): rounded edges and light baked into vertex colours, which the game multiplies with each material's colour.

| Model | Parts the game moves |
|---|---|
| `miner` | hips, then legs with knees (shins) and boots; body, head, arms with elbows (fore) and hands; the sack (shown when carrying); "paint" (the vest) and "hat" are tinted per miner. Workers wear orange vests; the first haulers (barrows) are miners in green vests carrying a sack. Walking swings and bends the legs; digging is keyframed per tool (shovel: push, lift, toss; pick and jackhammer their own) |
| `tool_shovel`, `tool_pick`, `tool_jackhammer`, `tool_drill` | held in the right hand |
| `excavator` | the house turns toward the site's spoil heap; boom, stick and bucket are keyframed: dig, curl, lift, swing, dump, swing back |
| `tipper` (site dumper), `hauler_front` + `hauler_rear` (articulated, origins at the joint), `rigid` | wheels spin, the body tilts to dump, the load (`*_dirt`) fills and is tinted by layer; the hauler's rear follows the front through the joint |
| `loader` | shuttles between the stockpile and the hopper, arm and bucket raise |
| `drill_rig` | in the deepest hole once there's blasting; the head goes up and down, the rod turns |
| plant: `sluice_box`, `hopper`, `conveyor`, `post`, `trommel` (drum turns), `screen` (deck shakes), `sluice_run`, `water_tank`, `pump`, `gold_room` | placed by the plant's level: lines added, the whole plant scaled up; one group per wash plant, which can stand anywhere |
| `office`, `workshop`, `fuel_tank`, `light_tower`, `portaloo`, `stake`, `cone`, `barrier`, trees, bushes, rocks, fence | |

Built in code: the ground (a 0.4 m height grid with the holes, their benches, the channels where holes merge, roads and yard painted in, repainted only where a hole changed; when roads or plants change the whole grid is repainted in 8 bands, one a frame, so a phone doesn't stall: about 25 ms a band at 4× CPU throttle), spoil heaps and stockpiles, the selection ring, the ghost of a plant being moved, dust and flying dirt, labels.

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
npm run idle-miner:models      # about 15 s
npm run idle-miner:cover       # the hub card, a still from the game (games/idle-miner/cover.webp)
```

If the models can't load, the game still runs (and says so in the console), but without people or machines.

## Developer switch on the phone

`?dev` after `index.html` shows three buttons in play: **+$** (at least $1,000, or double your cash), **×1 / ×5 / ×20** speed, and **+1h** (an hour of time away at once). `?dev=0` hides them.

## Files

| File | What |
|---|---|
| `games/idle-miner/game.js` | The shell: frame loop, touch (pan, tap, pinch), the panel (ground, site, plant, moving a plant), HUD (cash, deepest hole and layer, the three steps), shop (dig, haul, wash), hints, site labels, toasts, zoom, time away, saving (`idle-miner.v3`), dev mode, `window.IdleMiner` for the tests |
| `src/config.js` | Every number: the site's layout, holes, merging, layers, workers, tools, excavators, blasting, heaps, haulers, road, plants, time away |
| `src/site.js` | The site's shape, without a browser: a hole at any size, merged holes (`world`, `probe`, `heightAt`), the plant's footprint at each level, what blocks a hole (`limit`), spots for crews, spoil heaps, routes round holes |
| `src/sim.js` | The rules, without a browser: sites and links, digging and merging, crews walking to sites, haulers' legs, the plants and moving them, the shop's offers, rates |
| `src/bot.js` | The autoplayer for the pace tests |
| `src/render.js` | three.js r128: the ground (repainted where holes change), the Blender models and their animation, plants as they grow and move, picking and the move preview, camera |
| `src/audio.js` | Synthesised sounds |
| `models/site.glb` | The Blender models (`blender/idle-miner/models.py`) |
| `cover.webp` | The hub card (`scripts/idle-miner-cover.mjs`: the autoplayer's site after 110 minutes) |
| `tests/idle-miner/rules.test.mjs` | Layers and prices, a hole's shape, merging, blocking by a plant and moving it, crews, haulers and their routes, the shop, time steps, saving and time away, pace |
| `tests/idle-miner/e2e.mjs` | A phone browser: the menu, the models, tapping grass to start a site, getting paid, hiring from the site's panel, moving a plant, panning and zoom, a reload, time away |

## History

- **First concept** (18 December 2026): a plot with a ladder, a bin that paid on the spot, miners walking the same loop, an inclined lift with a heap at its foot, excavators and dynamite, and further plots worth ×3, ×9, ×27. The lift became the one bottleneck within minutes, and the pit stayed a small square hole.
- **Second concept** (December 2026): one open pit that deepened and widened with benches and a ramp; you walked with a stick and dug by hand, carried bags to the sluice box, then bought miners, trucks on a haul road, excavators and a growing wash plant. It became a waiting game fast.
- **Third concept** (December 2026): this page. On 18 December 2026 the land grew four times (180 × 124 m, up to 32 sites) at the player's request.

## Next

- **Playtest on a phone**: is tapping and panning clear, is the panel big enough, is moving a plant obvious when a hole is blocked, does the first hour feel like running a company?
- **The late game**: more to do after two hours (bigger sites, more plants, deeper layers that need something new), so it doesn't run out at 2.5–3 hours.
- **More than one resource**, so spending is a choice: for example gold from the gold room next to the dollars, or gems found in the deep layers.
- **Managers** (the player's idea): a site boss who puts crews where there's room, a fleet manager, a plant manager who moves plants out of the way.
- **Something to discover**: a find now and then when a hole reaches a new layer (a fossil, a cave, a rich vein) ([IDLE-IDEAS.md](IDLE-IDEAS.md)).
- A name of our own.
