# Idle Miner

**Working title.** You start with a patch of earth and a shovel. Walk onto the ladder, climb into the pit, stand still to dig until your bag is full, climb out and tip the ore into the bin: it's sold on the spot. Then hire miners who do the same, build a lift so they can stay down and dig, and bring in excavators and dynamite. The deeper the pit, the more a load is worth, but the rock gets harder and the climb longer. Buy the next plot: its ground is worth more, and the plots you have keep working.

It started on 18 December 2026 from the player's own concept, with "Dig Deep" (a YouTube Playables idle game) and two screenshots of a mining-sim look as references. The genre's loop is free to use; the name is a working title (an "Idle Miner Tycoon" exists in the stores, so it has to change before a release), and the site, models, numbers and twists are our own.

**Status: first concept, on the hub as Prototype** (since 18 December 2026). Plays from the first shovel to the second plot and beyond. Not yet tested by a person on a real phone; the pace comes from the autoplayer (below).

## The concept (the player's words, summarised)

- An idle miner: a patch of earth you mine, first by hand, then with hired people, then with machines (excavators, dynamite, whatever is used for digging deep in the real world), until it feels like a machine.
- Top-down with a little angle. A ladder to go up and down, used by hired people too; later an elevator. Machines go deeper, and eventually depth is just a number.
- Unlock things on the site to speed it up, and buy new patches of earth where the ground is worth more (×2, for example).
- The player walks around and can join the mining; that matters less later on. Managers maybe, later.
- Models from Blender, so the game feels alive.

## How it plays

| Stage | What you do | What changes |
|---|---|---|
| **By hand** | Walk to the ladder, climb down, stand still to dig (a load at a time), climb up, tip into the bin. | Depth goes up with every load: 20 loads a metre. |
| **Miners** | Hire them in the shop (up to 8 a plot). They walk the same loop. Better tools for all of them. | The climb is their bottleneck: 70 m at 1.1 m/s is a minute each way. |
| **The lift** | Build it once you have two miners. A headframe on the rim and a cage on inclined rails. | Automation is a promotion: miners stop climbing, dig and tip onto a heap at the lift's foot. The lift carries the heap up and it's sold at the top. You can ride it too. |
| **Machines** | Excavators (from 12 m, up to 3) dig straight onto the heap. Dynamite (from 30 m, in the stone) blows loose a big heap every so often. | The heap has room for 3 lift loads; when it's full, diggers and machines wait. So the lift's speed and load are the thing to upgrade: the shop shows both. |
| **Plots** | Buy the next plot (north of the last one): ground worth ×3, ×9, ×27. | Expand instead of reset: every plot keeps working, also while the game is closed. Prices on a plot scale with its ground. |

**Layers** (`CONFIG.layers`): topsoil, clay (5 m), gravel (15), stone (30), copper (60), iron (100), silver (160), gold (250), gems (400), crystal (650). Each is worth more a load and is harder to dig (`hard` multiplies dig time), but always pays more per second of digging than the one above. The HUD shows the layer you're in and the next one, so there's always a goal that isn't a number.

**You**: your own tool (shovel, pick, jackhammer, drill), a bigger bag and boots, in the shop's "You" section.

**Time away**: the site runs on while the game is closed, up to 12 hours (`CONFIG.away.cap`, in line with [IDLE-IDEAS.md](IDLE-IDEAS.md): no 2-hour cap). The simulation runs the same steps it runs on screen, a second at a time, so time away earns what watching would have.

**First steps** are guided: a line at the top says what to do next and a yellow arrow points at the spot (ladder, ladder foot, bin), until the first sale; then "hire a miner", then "save up for a lift".

## Decisions (and why)

| Question | Decision |
|---|---|
| How does depth show when it's "just a number"? | The pit is drawn as four terraces that never get deeper than 4.6 m on screen (`shownDepth`: grows with the square root of the depth). Each terrace has the colour of the layer dug there; the floor shows the current layer and the depth in metres. The ladder and the lift's rails grow with it. |
| What stops the pit from running away from the lift? | The heap at the lift's foot is limited. Without a limit, excavators dug hundreds of metres the lift couldn't carry, which made every trip longer and income fall (found by the autoplayer). |
| Why harder rock? | Without it the pit went 46 m deep in 11 minutes and layers flew by. Hardness makes tools and machines matter, and dynamite (fixed loads per blast) is the answer to hard rock. |
| Inclined lift, not vertical? | The pit's walls slope, so a vertical cage would run through them. An inclined skip on rails along the north wall is how many real open pits do it. |
| Buying: walk onto pads or a shop? | A shop (bottom sheet) for now: there are a dozen upgrades per plot. Walking onto pads to buy is a candidate for later, for the big things (plots). |
| One currency? | For this concept, yes. [IDLE-IDEAS.md](IDLE-IDEAS.md) asks for more than one resource so spending is a choice; see *Next*. |
| Where's the economy rule from ECONOMY.md? | Idle Miner has its own economy, like Wallbreaker and Coin Dozer: no levels, stars or help to buy. Dollars can't be bought (rule 9). |

## Pace

The autoplayer (`src/bot.js`) digs by hand like a player and buys the cheapest useful thing. `tests/idle-miner/rules.test.mjs` holds its first two hours to bands:

| First… | Now | Band |
|---|---|---|
| miner | 0.7 min | 0–2 min |
| lift | 17 min | 8–25 min |
| excavator | 34 min | 20–50 min |
| second plot | 95 min | 60–115 min |

Run `node --test tests/idle-miner/rules.test.mjs` after changing a number in `src/config.js`.

## Models from Blender

`blender/idle-miner/models.py` builds every model and exports one file, `games/idle-miner/models/site.glb` (about 580 KB), with Unscrew's kit (`blender/unscrew/unscrew_kit.py`): rounded edges and light baked into vertex colours, which the game multiplies with each material's colour.

| Model | Parts the game moves |
|---|---|
| `miner` | legs (hips), arms (shoulders), the sack on the back (shown when carrying); "paint" (the vest) and "hat" are tinted per miner (you: blue) |
| `tool_shovel`, `tool_pick`, `tool_jackhammer`, `tool_drill` | held in the right hand, swapped as tools improve |
| `excavator` | the house turns, the boom, stick and bucket pitch: a dig, swing, tip, swing back cycle per bucket |
| `headframe`, `lift_cage`, `lift_rail` | the wheel spins while the cage runs; rails are tiled down the wall |
| `ladder_seg` | tiled down the wall |
| `bin`, `tnt` (the plunger goes down on a blast), `office`, `tree_round`, `tree_pine`, `bush`, `rock`, `fence_seg`, `sign`, `ore` (one lump, tinted per layer) | |

Built in code: the ground, the pits, the rope, labels.

```
python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
npm run idle-miner:models      # about 10 s
npm run idle-miner:cover       # the hub card, a still from the game (games/idle-miner/cover.webp)
```

If the models can't load, the game still runs (and says so in the console), but without people or machines.

## Developer switch on the phone

`?dev` after `index.html` shows three buttons in play: **+$** (at least $1,000, or double your cash), **×1 / ×5 / ×20** speed, and **+1h** (an hour of time away at once). `?dev=0` hides them.

## Files

| File | What |
|---|---|
| `games/idle-miner/game.js` | The shell: frame loop, the stick (wherever the thumb lands; WASD and arrows too), HUD, shop, hints, labels, toasts, time away, saving (`idle-miner.v1`), dev mode, `window.IdleMiner` for the tests |
| `src/config.js` | Every number: the plot's layout, plots, layers, you, miners, tools, lift, excavators, dynamite, time away |
| `src/sim.js` | The rules, without a browser: plots, digging, miners' legs, lift, heap, machines, you (walking, zones, climbing, digging), the shop's offers, rates |
| `src/bot.js` | The autoplayer for the pace tests |
| `src/render.js` | three.js r128: ground, pits, the Blender models and their animation, ore flying, blasts, camera |
| `src/audio.js` | Synthesised sounds: digging, a full bag, cash, buying, a blast |
| `models/site.glb` | The Blender models (`blender/idle-miner/models.py`) |
| `cover.webp` | The hub card (`scripts/idle-miner-cover.mjs`) |
| `tests/idle-miner/rules.test.mjs` | Rules, digging by hand, collisions, workers, lift and heap, the shop, time steps, saving and time away, pace |
| `tests/idle-miner/e2e.mjs` | A phone browser with a thumb on the stick: the menu, the models, a whole trip by hand, hiring in the shop, a reload, time away |

## Next

- **Playtest on a phone**: is the camera close enough, does the stick feel right, is the first hour paced well, is the lift's bottleneck clear?
- **More than one resource**, so spending is a choice: for example ore you sell, and gems (from the gem layer, or found while digging) that pay for big things (plots, machines, managers).
- **Managers** (the player's idea): one per plot who buys its upgrades, or who keeps the lift running faster while you're elsewhere.
- **Deeper machines**: a drill rig and a conveyor or a shaft hoist for the crystal layers, and a dump truck driving the ore away.
- **Something to discover**: a find now and then (a fossil, a cave, a vein) that opens something new, so the game keeps unfolding ([IDLE-IDEAS.md](IDLE-IDEAS.md)).
- **Walk-on pads** for big purchases, like Dig Deep's.
- A name of our own.
