# Idle Miner

**Working title.** You own a small mining company. It starts with a field, a few stakes, a shovel and a little sluice box. Stand still inside the stakes to dig, carry your bag to the sluice box and the dirt is washed into money. Hire miners, put trucks on a haul road, bring in excavators and blasting, and grow the wash plant. The pit gets deeper **and wider**: benches, a ramp for the trucks, a haul road to the plant. The deeper the ground, the more a tonne is worth.

It started on 18 December 2026 from the player's own concept, with "Dig Deep" (a YouTube Playables idle game) and two screenshots of a mining-sim look as references. The genre's loop is free to use; the name is a working title (an "Idle Miner Tycoon" exists in the stores, so it has to change before a release), and the site, models, numbers and twists are our own.

**Status: second concept, on the hub as Prototype.** The first concept (plots, a ladder and an inclined lift, 18 December 2026) was rebuilt the same month after the player's first look; see *History*. Not yet tested by a person on a real phone; the pace comes from the autoplayer (below).

## The concept (the player's words, summarised)

First round:

- An idle miner: a patch of earth you mine, first by hand, then with hired people, then with machines, until it feels like a machine. Top-down with a little angle. Models from Blender, so it feels alive. Managers maybe, later.

Second round, after playing the first concept:

- Fun, with potential, but it turned into waiting fast: **the lift was the bottleneck** within minutes.
- Workers and excavators all worked in a small space, miners in a 2×4 grid: it looked stupid. The animations of miners and excavators were lame.
- Make it feel like **owning a mining company**: start flat and dig a hole that grows deeper and wider, with **roads**; no single elevator. Real vehicles from mine sites, like an articulated hauler (the player named the Volvo A60H), driving from the pit to the **wash plant** to dump.
- Wash plants that can be upgraded and **grow bigger**, making the dirt more valuable: the washing decides how much money it makes.

## How it plays

Money comes from a chain of three steps. The bar at the bottom left shows each in tonnes an hour and marks the slowest in red; tapping a step opens the shop at that section.

| Step | Who does it | Grows with |
|---|---|---|
| **Dig** | You (a bag at a time), miners on spots spread round the pit floor, excavators in the corners (they load the trucks, or the muck pile when no truck waits), drill and blast to soften hard rock | more miners, better tools, excavators, bigger excavators, blasting |
| **Haul** | First carried by hand up the ramp and along the footpath to the sluice box; then trucks: down the ramp, load at the excavator or the muck pile, up the ramp, along the haul road, back up to the tip and dump on the plant's stockpile | more trucks, bigger trucks (site dumper → 12/30/60 t articulated haulers → 150/320 t rigid mining trucks), a better haul road |
| **Wash** | The plant: from a sluice box to a hopper, conveyor, trommel, screen and sluice runs, then second, third and fourth lines, a water tank, a front loader feeding the hopper, gold rooms | a bigger plant (tonnes an hour), better recovery (how much of the dirt's value it gets out) |

There are two buffers between the steps, so nobody waits on every load: the **muck pile** on the pit floor (miners and excavators tip on it when no truck is there; it holds 3 truckloads) and the **stockpile** at the plant (trucks dump on it; the plant draws from it). When a buffer is full, the step before it waits: that's what the red mark in the bar shows.

**The pit** grows from the tonnes dug: real depth is `(tonnes / 0.12) ^ 0.4` metres, so deeper metres take more digging, as a widening pit does. On screen it starts as a flat patch inside the stakes, sinks, and opens out in benches (1 m high, 1.6 m apart) with a ramp from the north-east rim to the floor. It never gets more than 6.5 m deep on screen (`shownDepth`); the floor shows the depth in metres, and each bench has the colour of the layer it was dug through.

**Layers** (`CONFIG.layers`, $ a tonne before washing): topsoil, clay (5 m), gravel (15), stone (30), copper (60), iron (100), silver (160), gold (250), gems (400), crystal (650). Deeper is worth more and harder to dig (`hard` multiplies dig time; blasting takes a share off).

**You**: walk with a thumb anywhere on the screen (WASD and arrows too). Stand still in the pit to dig; walk down any slope, but up only where it isn't too steep (the ramp, or the benches early on). Your own tool, bag and boots are in the shop's "You" section. The zoom button (top right, or Z) switches between close to you and the whole site.

**Time away**: the site runs on while the game is closed, up to 12 hours (`CONFIG.away.cap`), in steps of a second through the same rules, so time away earns what watching would have.

**First steps** are guided: a line at the top says what to do next and a yellow arrow points at the spot (the stakes, the ramp, the sluice box) until the first money; then "hire a miner", "save up for a truck", and a pointer to the bar of three steps.

## Decisions (and why)

| Question | Decision |
|---|---|
| What replaced the lift? | A ramp and trucks, as in a real open pit. The lift was one machine everything waited for; now hauling is one of three steps you grow side by side, with buffers between them, and a truck more is always for sale. |
| Why does the pit widen? | Each bench needs a ledge, so a deeper pit is wider at the top. The floor also grows (from a hole to about 9 × 7 m at 3 m shown), so miners and machines have room. Miners get their own spots along the walls, spread out (not in rows); excavators take the corners. |
| How do trucks move? | Each trip is a list of legs with durations (down the ramp, load, up, along the road, back up to the tip, dump, out), worked out from path lengths and speeds. The same legs run on screen and while away, so the result doesn't depend on the frame rate (`rules.test.mjs` checks 1/60 s against 1 s). One truck at a time loads and one at a time tips; the others queue. |
| Real truck names? | No brands in the models or the game: the haulers are generic articulated dump trucks "in the class of" the A60H, and the rigid trucks generic mining trucks. |
| Where does the money come from? | Only from the plant. Dirt is worth `layer value × recovery` a tonne, and the plant washes so many tonnes an hour. Selling at the plant (not at the pit) makes hauling and washing matter. |
| How do you know what to buy? | The bar of three steps, in tonnes an hour, with the slowest marked. `sim.rates()` works them out from the same numbers the rules use. |
| One currency? | For now, yes. [IDLE-IDEAS.md](IDLE-IDEAS.md) asks for more than one resource so spending is a choice; see *Next*. |
| Where's the economy rule from ECONOMY.md? | Idle Miner has its own economy, like Wallbreaker and Coin Dozer: no levels, stars or help to buy. Dollars can't be bought (rule 9). |
| Old saves? | The first concept saved under `idle-miner.v1`; the new one uses `idle-miner.v2` and starts over. |

## Pace

The autoplayer (`src/bot.js`) digs by hand like a player (walking the real paths), then buys what costs least, weighting the step that's slowest. `tests/idle-miner/rules.test.mjs` holds it to bands:

| First… | Now | Band |
|---|---|---|
| miner | 1.7 min | 0–3 min |
| truck | 19.5 min | 5–25 min |
| excavator | 27 min | 10–35 min |
| bigger trucks (12 t haulers) | 60 min | 35–90 min |
| third plant upgrade | 57 min | 25–60 min |

Longest wait between purchases: under 6 minutes in the first hour, under 12 in the second (the test allows 7 and 14). Depth after two hours: about 70 m (band 40–120).

**Known**: after about two hours the waits grow (11–20 minutes between the big upgrades), and the content runs out around three hours (320 t trucks, the biggest plant). That's the part to work on next.

Run `npm run test:idle-miner` after changing a number in `src/config.js`.

## Models from Blender

`blender/idle-miner/models.py` builds every model and exports one file, `games/idle-miner/models/site.glb` (about 2.2 MB), with Unscrew's kit (`blender/unscrew/unscrew_kit.py`): rounded edges and light baked into vertex colours, which the game multiplies with each material's colour.

| Model | Parts the game moves |
|---|---|
| `miner` | hips, then legs with knees (shins) and boots; body, head, arms with elbows (fore) and hands; the sack (shown when carrying); "paint" (the vest) and "hat" are tinted per miner (you: blue). Walking swings and bends the legs; digging is keyframed per tool (shovel: push, lift, toss; pick and jackhammer their own) |
| `tool_shovel`, `tool_pick`, `tool_jackhammer`, `tool_drill` | held in the right hand |
| `excavator` | the house turns toward the truck or the muck pile; boom, stick and bucket are keyframed: dig, curl, lift, swing, dump, swing back |
| `tipper` (site dumper), `hauler_front` + `hauler_rear` (articulated, origins at the joint), `rigid` | wheels spin, the body tilts to dump, the load (`*_dirt`) fills and is tinted by layer; the hauler's rear follows the front through the joint |
| `loader` | shuttles between the stockpile and the hopper, arm and bucket raise |
| `drill_rig` | on a bench once there's blasting; the head goes up and down, the rod turns |
| plant: `sluice_box`, `hopper`, `conveyor`, `post`, `trommel` (drum turns), `screen` (deck shakes), `sluice_run`, `water_tank`, `pump`, `gold_room` | placed by the plant's level: lines added, the whole plant scaled up |
| `office`, `workshop`, `fuel_tank`, `light_tower`, `portaloo`, `stake`, `cone`, `barrier`, trees, bushes, rocks, fence | |

Built in code: the ground (a height map with the pit, ramp, roads and yard painted in), piles, dust and flying dirt, labels.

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
| `games/idle-miner/game.js` | The shell: frame loop, the stick, HUD (cash, depth and layer, the three steps), shop (sections dig, haul, wash, you), hints, labels, toasts, zoom, time away, saving (`idle-miner.v2`), dev mode, `window.IdleMiner` for the tests |
| `src/config.js` | Every number: the site's layout, depth, layers, you, miners, tools, trucks, road, excavators, blasting, the plant, time away |
| `src/site.js` | The site's shape, without a browser: the pit at any depth (height, floor, ramp, rim), spots for miners and excavators, walking paths round the pit, truck paths |
| `src/sim.js` | The rules, without a browser: digging, miners' and trucks' legs, excavators, the muck pile and stockpile, the plant, you (walking, slopes, zones, digging), the shop's offers, rates |
| `src/bot.js` | The autoplayer for the pace tests |
| `src/render.js` | three.js r128: the ground, the Blender models and their animation, the plant as it grows, dust and dirt, camera |
| `src/audio.js` | Synthesised sounds |
| `models/site.glb` | The Blender models (`blender/idle-miner/models.py`) |
| `cover.webp` | The hub card (`scripts/idle-miner-cover.mjs`) |
| `tests/idle-miner/rules.test.mjs` | Layers and prices, the pit's shape, a trip by hand, bounds, miners, trucks and excavators with their queues and buffers, the shop, time steps, saving and time away, paths, pace |
| `tests/idle-miner/e2e.mjs` | A phone browser with a thumb on the stick: the menu, the models, digging, carrying to the sluice box and getting paid, hiring, the bar of steps, zoom, a reload, time away |

## History

- **First concept** (18 December 2026): a plot with a ladder, a bin that paid on the spot, miners walking the same loop, an inclined lift with a heap at its foot, excavators and dynamite, and further plots worth ×3, ×9, ×27. The lift became the one bottleneck within minutes, and the pit stayed a small square hole.
- **Second concept** (December 2026): this page.

## Next

- **Playtest on a phone**: is the camera close enough, is the bar of three steps clear, does the first hour feel like growing a company?
- **The late game**: more to buy after two hours (a second pit, a bigger plant site, more lines), so the waits stay short.
- **More than one resource**, so spending is a choice: for example gold from the plant's gold room next to the dollars, or gems found in the deep layers, paying for the big things.
- **Managers** (the player's idea): a pit boss, a fleet manager and a plant manager who buy that step's upgrades.
- **Something to discover**: a find now and then (a fossil, a cave, a rich vein) that opens something new ([IDLE-IDEAS.md](IDLE-IDEAS.md)).
- A name of our own.
