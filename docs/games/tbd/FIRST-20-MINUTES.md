# TBD: the first 20 minutes (milestone M1)

*Worked out and built on 2026-12-12.* What comes after (more bases, portals, the power grid, the first factory and drone hubs, and fewer veins) is in [BASES-AND-FACTORY.md](BASES-AND-FACTORY.md); where it changed a rule below (power, how many docks), that page wins. The first 20 minutes of TBD: hunting and gathering, and the first steps of building a base. It follows **Early (0 to 20 minutes)** in [DESIGN.md](DESIGN.md#pacing-inside-stage-1), and it is in `games/tbd/` (M1). All numbers are in `games/tbd/src/config.js`. Everything here is a first version to play and tune, not a final decision.

## What changed before M1

Three things came out of playing M0 on the phone:

1. **Dead is the start of the game.** Dead is now the default look and comes first on the start screen. Frost stays as a second choice to compare. A thought for later: Frost (or something warmer) could be how *lit* land looks, so the world gets less dead as you build.
2. **The Deep Dark was too close:** 1 minute 8 seconds from the pod. That left too little room to build. The rings are scaled up:

   | Ring | Was | Now | At full speed |
   |---|---|---|---|
   | Crash site | 0 to 700 wu | 0 to 800 wu | 6 s |
   | Veins | to 2000 wu | to 3200 wu | 26 s |
   | The Deep Dark | from 7000 wu | from 24000 wu | about 3 min 10 s |

   Darkness now rises quickly at first and then slower, so the land already feels darker past the vein ring even though the Deep Dark is far away. The zone level goes up one step every 2500 wu, up to 10 at the Deep Dark. There are fewer veins in the bigger vein ring (about a dozen), and the two starter veins are always long (440 wu or more), so each has room for 9 to 11 miners.
3. **A square build grid.** We didn't have a good feeling for how factories get built, so building now happens on a grid. See [The build grid](#the-build-grid).

## The 20 minutes, step by step

The goal card at the top left always shows the next step, what is still missing (chips such as *scrap 4/10*), and a hint: a direction, not a quest marker ("Your scanner picks up crawlers to the south-east"). Tapping the card opens the build panel.

| # | Goal | What you do | What it teaches |
|---|---|---|---|
| 1 | **Build a charging dock** | Wake up at 15% battery. Pick up scrap along the skid mark and around the crash site. Scan to find the **solar cell** your pod lost on landing, and pick it up. Build the dock (cell + 10 scrap) near the pod. | Battery, gathering, scanning, building |
| 2 | **Make a hand drill** | 8 scrap, made at your camp (the pod or the dock). | Crafting at camp |
| 3 | **Mine iron and copper** | Drive out to the starter veins (about 10 to 15 s from the pod) and mine 8 iron and 4 copper by hand. | Veins are seams, the pack |
| 4 | **Get a crawler core** | Just past the vein ring lies a crawler nest (level 2). Your zapper fires by itself; the crawlers bite back; each one drops a core. | Fighting, the hull, shutdown |
| 5 | **Build a miner on a vein** | Iron 8, copper 4, a core. Only on a vein's squares. | The grid: vein squares are for miners |
| 6 | **Power your miner** | A solar panel (6 iron, 4 copper) within 4 squares. A blinking red light means no power. | Power |
| 7 | **Collect ore from your miners** | Drive past the miner to empty its hopper into your pack (20 ore in total). | Automation does the hand work now |
| 8 | **Make a battery module** | 12 scrap, 8 copper, 2 cores: +50% battery. | Upgrades push the range out |
| 9 | **Find a cold vent** | The first vent is just past the vein ring, on every planet. "The factory will start there." | The pull into the next stage |

Steps 1 to 7 are the hunter-gatherer part and the first base. Steps 8 and 9 are the bridge to the middle of stage 1 (20 to 60 minutes: the first full camp, the vent, the factory).

## Battery and hull

- **Battery:** you wake up at 15%. Driving costs 0.25% a second at full speed, and up to 2.5× that in the dark. Scanning costs 2%, a zap 0.35%, gathering a little. A full battery is about 6½ minutes of driving.
- **Charging:** the pod's emergency cell charges you slowly, and **only to 50%**. The charging dock charges you fully and fast, and repairs your hull. That makes the dock the first real goal.
- **Hull:** crawlers bite it. The dock repairs it.
- **Shutdown:** an empty battery or hull shuts you down. You reboot at your dock (40% battery), or at the pod if you have no dock yet (15%). **Nothing is lost** for now (open question 5 in DESIGN.md).
- The battery bar pulses while charging and blinks red when low. Below 8% the headlamp flickers.

## Gathering

- Stand next to scrap, the solar cell or a vein, and tap the button at the bottom (*Pick up ×4*, *Mine iron*). Driving off stops it, and so does a second tap.
- A scrap pile goes on the map when you drive past it or scan it, and comes off when you pick it up. It is picked up whole (3 to 5 scrap) and is then gone for good (saved). The crash site has 10 piles: the 3 along the skid mark and 7 seeded ones, about 40 scrap in all.
- A vein never runs out (resources are infinite: the limit is the rate). By hand you mine about one ore a second, until your pack is full.
- **The pack** holds up to 60 each of scrap, iron and copper, 20 cores and one cell. There is no storage yet: what you have is what you carry.

## Crawlers

The one kind of mob in the first 20 minutes. They live in nests (the "camp" places of M0). Near a nest they wander, as before. When you come within 230 wu of the nest they chase you, on a leash of 170 wu around the nest, so you can always back off. They bite when close. The **zapper** fires by itself at the nearest crawler within 130 wu, twice a second. Combat on touch was an open question, and auto-fire avoids a second thumb. A dead crawler drops a **core** and comes back after 90 seconds. Back home, crawlers heal.

The starter nest at level 2 has 4 crawlers: clearing it standing still takes about 5½ seconds and costs about 45 hull (measured). Two nests at once would shut you down.

## The build grid

The world has a square grid, fixed to the world: **squares of 64 wu** (4 m, the same as the map cells). Every square has a kind, worked out from the planet:

| Square | What can go there |
|---|---|
| **Ore**: a vein runs through it | Miners only (iron or copper, from the vein). A longer vein has more squares, so more miners. |
| **Free** | Everything except miners: the dock, solar panels, later factories. |
| **Frozen lake** | Nothing (unless a vein runs through: then it is ore). Gives sites character. |
| **Vent** | Nothing yet: kept for geothermal in the middle of stage 1. |
| **Blocked** | Under something solid: the pod, wrecks, nests, ruins. |

**Placing:** open the build panel (the house button, or tap the goal card), pick a building, and you are in build mode. The squares around you show up: free ones outlined, vein squares in the colour of their ore, the rest in red. A ghost starts on the best square near you (for a miner, the nearest vein square). Tap any square to move it. Green means it fits; red says why not ("A vein runs here: miners only", "Too far from you: drive closer"). Then press Place. You build around the hero: within 380 wu. Building over scenery clears it, as before.

### Buildings in M1

| Building | Size | Goes on | Cost | Does |
|---|---|---|---|---|
| Charging dock | 2×2 | free | solar cell, 10 scrap | Charges fully, repairs, lights the camp (a big lit circle), spawn point, crafting. Gives power to 1 machine. Only one. |
| Solar panel | 1×1 | free | 6 iron, 4 copper | Power for 2 machines. |
| Miner | 1×1 | ore | 8 iron, 4 copper, 1 core | 12 ore a minute into its hopper (30) while it has power. |

**Power:** a machine takes power from the nearest source with power to spare, within 4 squares (edge to edge). The links are drawn as thin lines with a pulse running along them. Machines run while you play, also with the map open. Nothing runs offline.

### Crafting

At your camp (within reach of the pod or the dock): the **hand drill** (8 scrap) and the **battery module** (12 scrap, 8 copper, 2 cores: +50% battery). They are tools and upgrades for the hero, made once, and paid in scrap: the crash site's ~40 scrap covers the dock, the drill and the module. After that, scrap only buys the hero's upgrades, never the factory (see [SCRAP.md](SCRAP.md)).

## Dev mode

The scenarios grow with the game (`src/scenarios.js`):

- *After 20 minutes:* the wreckage picked up, a charging dock by the pod, the drill, a powered miner with a solar panel on the starter iron vein, a few cores.
- *After 1 hour:* also a miner on copper with its own panel, the battery module, out to the first vent.

New in the panel: **Fill battery and hull**, and **Give 30 of everything** (scrap, iron, copper, and 5 cores), for testing building on the phone without gathering first. The teleport list now includes the solar cell.

## Open points to try on the phone

1. **Pacing.** Does it take about 20 minutes? The levers are scrap per pile, the costs, the battery drain, and how far out the veins and the nest are.
2. **Is the pack enough,** or does the camp need storage already (the Storage module from DESIGN.md)?
3. **Auto-fire:** fun, or too passive? A tap-to-dodge or a charged shot could come later.
4. **Solar panels on a dark planet.** They follow the design ("salvaged solar"), but on a planet this dark something else (a thermocouple on a vent, a chemical battery) might fit better.
5. **Frozen lakes take nothing.** Does that give sites character, or does it just get in the way?
6. **Grid size.** 64 wu is about a thumb at normal zoom. Factories may want 2×2 or 3×3.
7. **What a shutdown costs.** Nothing yet. Losing part of the pack is an option.
8. **A storage, a fabricator and a light mast** as camp modules (DESIGN.md, Stage 1) are the obvious next buildings for the middle of stage 1, together with the vent.

## Code

| File | What |
|---|---|
| `src/config.js` | Every number: rings, battery, hull, pack, gathering, zapper, crawlers, the grid, costs |
| `src/base.js` | The build grid (`Squares`), placing (`canPlace`), power (`powerNet`), the pack, the goals (`GOALS`). No browser. |
| `src/mobs.js` | Crawlers: chase on a leash, bite, die, come back. No browser. |
| `src/drawBase.js` | Drawing the buildings, the power links and the grid while placing |
| `src/world.js` | Taking things (`take`), building over scenery (`buildOn`), the solar cell, the crash scrap, the starter nest |
| `game.js` | Battery, hull, gathering, the zapper, the HUD and goal card, the build panel and build mode, shutdown |
| `tests/tbd/base.test.mjs` | The grid, placing, power, the pack, the goals in order, crawlers |
| `tests/tbd/e2e.mjs` | The first 20 minutes in a phone-sized browser, start to finish |

Save format 3 (`tbd.v1`): older saves start over on a new planet.
