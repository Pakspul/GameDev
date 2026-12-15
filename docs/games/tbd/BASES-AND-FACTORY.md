# TBD: bases, portals and the first factory (milestone M2)

*Worked out and built on 2026-12-15, after playing M1 on the phone.* This is what comes after [the first 20 minutes](FIRST-20-MINUTES.md): more than one base, portals between them, a power grid, the first production chain with smelters, presses and an assembler, a research center, and drone hubs that move items around. All numbers are in `games/tbd/src/config.js`. Everything here is a first version to play and tune.

## What the playtest said

Playing M1 on the phone (about 4 minutes to the Deep Dark, which felt right for a starter area):

1. **Too many veins.** After a few minutes of driving the map showed 13 iron veins, 7 copper veins and 10 crystal patches. Veins never run out, so you only need a few, and they take up room you want for building.
2. **Only one charging dock.** It should be possible to build more, and each one starts a small base (a forward observation point) with its own buildings: a dock, a personal manufacturer for mid-tier items, storage, portals.
3. **Portals** go both ways, between any two, so you can go forward and back quickly. You can name them.
4. **A research center** for new things and for *endless* research: battery capacity (from kWh towards GJ, so you can head out further and further, and it powers your weapons), and stronger and new weapons (missiles). It needs a lot of parts, so drone hubs have to bring them: it is a factory building, not a base building.
5. **The map** was vague zoomed out, and icons overlapped. It should zoom like Google Maps, and filter on what it shows.

## Fewer veins

| | M1 | M2 |
|---|---|---|
| Resource cells in the vein ring | 9% | 3.5% |
| Resource cells further out | 15% | 7% |
| Crystals | a big share of every resource cell | a smaller share (still most on ice, more towards the Deep Dark) |

A planet now has 4 to 9 veins in the vein ring (besides the two starters) and about 35 veins and 12 to 25 crystal patches within 8000 wu of the pod (was about 60 and 33 to 59). The tests in `tests/tbd/world.test.mjs` keep it in that range.

**The vent has veins of its own.** The first cold vent (always at 3700, -1500) now has a short iron vein and a short copper vein about 430 wu from it, so the second base and the first factory can be at the vent, on its power, without long supply lines.

## Bases

**A charging dock starts a base.** The base is the circle of 8 squares around the dock. Base buildings (storage, portal, quantum fabricator) can only go inside a base's circle; the build hint says so when you try elsewhere. A new dock has to be at least 12 squares from any other dock, so bases don't overlap.

| | First dock | Every next dock |
|---|---|---|
| Cost | the pod's solar cell + 10 scrap | 25 iron, 15 copper, 1 core |

**Home.** Every dock charges you fully and repairs your hull. The one you charged at last is your home: you reboot there after a shutdown. A dock's panel can also make it home by hand.

**Paying from storage.** Building, making and the fabricator pay from your pack first and then from the storage units of the base you stand in (or are close to). So you can leave things in a base and build from them later. The build panel shows what the pack and storage hold together.

## Buildings

Everything is on the square grid (1 square = 64 wu). Power and factory buildings are paid in ore and what the factory makes, never in scrap: scrap goes to the hero's upgrades (see [SCRAP.md](SCRAP.md)). Tap a building, or drive up to it and tap the button, to open its panel.

| Category | Building | Size | Power | Cost | What it does |
|---|---|---|---|---|---|
| Base | Charging dock | 2×2 | +2 | see above | Starts a base. Charges, repairs, your home. |
| Base | Storage unit | 1×1 | 0 | 16 iron, 4 copper | Holds 240 items. Put your pack in, take things out. Drones bring surplus here. |
| Base | Portal | 2×2 | −2 | 20 iron, 16 copper, 3 cores | Travel to any other powered portal (costs 2% battery). Nameable. |
| Base | Quantum fabricator | 2×2 | −2 | 10 iron bars, 10 copper bars, 2 cores | Makes mid-tier things from parts (see below). |
| Power | Solar panel | 1×1 | +2 | 6 iron, 4 copper | |
| Power | Thermal tap | 1×1 | +30 | 26 iron, 16 copper | Only on a cold vent's squares. The big power source. |
| Power | Pylon | 1×1 | 0 | 4 iron, 4 copper | Carries power up to 10 squares to the next building. |
| Factory | Miner | 1×1 | −1 | 8 iron, 4 copper, 1 core | On a vein's squares. 12 ore a minute, hopper of 30. |
| Factory | Arc smelter | 2×2 | −2 | 22 iron, 8 copper | Ore → bars. |
| Factory | Forming press | 2×2 | −2 | 10 iron bars, 4 copper bars | Bars → plates and wire. |
| Factory | Assembler | 2×2 | −3 | 12 plates, 16 wire, 6 iron bars | Circuits and frames. Needs the Automation research. |
| Factory | Research center | 2×2 | −4 | 12 iron bars, 12 copper bars, 4 cores | Uses up parts to research. |
| Logistics | Drone hub | 2×2 | −2 | 12 iron bars, 8 copper bars, 2 cores | 3 drones that carry items between the buildings in its reach. |

A building's panel shows its grid's power, what is in it, what it makes, and a **Dismantle** button (two taps): you get its cost back, and what was in it, into your pack or the base's storage.

### Recipes

| Recipe | Machine | In | Out | Time |
|---|---|---|---|---|
| Iron bar | Arc smelter | 1 iron ore | 1 | 3 s |
| Copper bar | Arc smelter | 1 copper ore | 1 | 3 s |
| Plate | Forming press | 1 iron bar | 1 | 2 s |
| Wire | Forming press | 1 copper bar | 2 | 2 s |
| Circuit | Assembler | 1 plate + 3 wire | 1 | 5 s |
| Frame | Assembler | 4 plates + 2 iron bars | 1 | 8 s |

A machine has one recipe at a time (tap a recipe chip in its panel to switch). It holds up to 4 runs of input and 20 of output; when the output is full it stops. You can load it from your pack and take what it made, by hand, which is how the factory starts before there is a hub.

### The quantum fabricator

| Makes | From | |
|---|---|---|
| Drone | 1 frame, 2 circuits, 1 core | Into your pack; put it in a hub (hub panel, *Add drone*). |
| Hull plating | 25 scrap, 20 plates, 2 frames | +50 hull, once. |
| Wide scanner | 20 scrap, 10 wire, 2 circuits | Your scan reaches 60% further (1600 wu instead of 1000), once. |
| Missile rack | 20 scrap, 12 circuits, 4 frames, 4 cores | Needs the Missiles research. Fires a missile at crawlers up to 300 wu away every 2.6 s, with splash; each missile costs a little battery. |

The hand drill and the battery module are still made at a dock or the pod (the Build panel). The fabricator is where mid-tier things go; it will grow later.

## Power: grids

Buildings close together (a gap of 4 squares or less) are on one **grid**; a pylon reaches 10 squares. Every grid adds up what its solar panels, docks and thermal taps give (supply) and what its machines use (demand). With too little power **every machine on that grid slows down** to supply ÷ demand (a lamp on each building: green, amber, red). This replaces M1's rule of "a solar panel powers 2 machines". Storage needs no power and doesn't join grids.

The thermal tap on the vent (+30) is what makes the vent the place for the first factory: a small factory there uses about 27.

## Drone hubs: the first logistics

This is the first, simple version of [LOGISTICS.md](LOGISTICS.md):

- A hub **reaches 6 squares** (9 after Logistics research). Every building in reach belongs to its nearest hub. **Hubs whose reach overlaps form one network**, so a line of hubs covers a long factory.
- A hub starts with **3 drones** (at most 6, or 10 after Logistics). Drones carry 5 items at 150 wu/s, and take half a second to load and unload. They are simulated one by one and you see them fly, carrying a coloured box.
- **What goes where:** inputs first. A drone takes what a machine or miner made to a machine in the network that needs it (the emptiest first, the nearest if equal). What nobody needs right now goes to a storage unit in the network. Producers are served before storage, and storage never feeds storage. Storage does feed machines: put ore in a base's storage and the drones take it to the smelters.
- Deliveries are **reserved** when a drone sets off, so two drones don't bring the same thing to one machine.
- The hub of the building that has the items sends the drone; in a network it can fly to a building of another hub.

## Research

The research center has one research at a time. It takes **units** (a set of parts each), and every unit takes a few seconds while it has power. Drones bring the parts; you can load them by hand too.

| Research | Each unit | Units | After | Unlocks |
|---|---|---|---|---|
| Automation | 1 plate, 1 wire | 20 | | The assembler |
| Logistics | 1 circuit, 1 plate | 25 | Automation | Hubs reach 9 squares and hold 10 drones |
| Missiles | 1 circuit, 1 frame | 20 | Automation | The missile rack |
| Battery capacity | 1 circuit, 2 scrap | 10 × 1.35 per level | Automation | **Endless:** +25% battery per level |
| Weapon power | 1 circuit, 2 scrap | 10 × 1.35 per level | Automation | **Endless:** +20% damage (zapper and missiles) per level |
| Drone speed | 1 circuit, 2 wire | 10 × 1.35 per level | Automation | **Endless:** +15% drone speed per level |

Endless research gets more expensive each level (×1.35 units), and the bonus multiplies (×1.25 per level for the battery), so it keeps going: that is what keeps the factory busy and what lets you go further out.

**The battery in energy.** The battery is now shown in energy in the pack panel: 100% of the starting battery is 2 kWh; with the module it is 3 kWh. Every battery level is +25%, so (with the module) 10 levels is about 28 kWh, 20 levels about 260 kWh, and 21 levels passes 1 GJ (shown in kWh, then MWh, GWh, TWh). Weapons running on the battery is the link the playtest asked for; it is only a cost per missile for now.

## Portals

A portal goes in a base. Every portal lists every other portal with its name and how far it is; *Go* takes you there in a flash (a purple screen flash) for 2% battery. Both need power. A new portal gets the name *Portal A*, *Portal B*, …; type a new name in its panel (up to 18 characters). The map shows portal names.

## The map

The map is rebuilt (`src/map.js`):

- **Drag to move, pinch (or the mouse wheel, or + and −) to zoom**, from the whole explored planet to single squares. The target button goes back to you. The map remembers where you left it.
- **Semantic zoom:** zoomed out, nearby icons merge into one with a count, and the pod, bases and portals keep their names. Zoomed in, veins are drawn as lines, your buildings as their real squares in category colours, with each base's circle and each hub's reach.
- **The legend is a set of filters.** Every kind is a chip with its count (bases, factory, power, portals, drone hubs, then everything you found); tap to hide or show it, *Show all* to reset.
- **Tap an icon** to see its name, how far it is and which way.
- A scale bar (1 m = 16 wu). The land is painted into a small image, one pixel per map cell, so drawing stays cheap however much you explored.

## The goals after the first 20 minutes

The goal card carries on after *Find a cold vent*:

| # | Goal | Done when |
|---|---|---|
| 10 | Build a base at the vent | a dock within 900 wu of the vent |
| 11 | Build a thermal tap | one on the vent |
| 12 | Link your bases with portals | two portals |
| 13 | Smelt 10 iron bars | 10 made (or a hub built) |
| 14 | Let drones move items | a drone delivered something |
| 15 | Build a storage unit | |
| 16 | Press plates and wire | 10 of each made |
| 17 | Research automation | |
| 18 | Assemble 5 circuits | |
| 19 | Start an endless research | any level of battery, weapons or drones |

The hints for goals 10 and 11 point to the vent with a direction and a distance.

## Dev mode

A new scenario, **After 2 hours**: the base by the pod with a portal (*Crash site*) and storage; a second base by the vent with a thermal tap, a portal (*Vent*), storage and the fabricator; miners on the vent's veins, two smelters, two presses (plates and wire), an assembler on circuits, a research center on battery capacity, and two or three drone hubs that cover it all; pylons where needed; Automation researched. The tests check that on several seeds everything has full power, every machine is in a hub's reach, and a minute later the factory has made more.

Also new in dev mode: **Next base** (teleport to each base in turn) and **Finish research**. *Give 30 of everything* now gives bars, plates, wire, circuits, frames and drones too.

## Save format

Save format 4: older saves start over. Buildings now save their recipe, what is in them, their name, their drones and what was paid for them; drones in flight are saved as delivered. The save also holds your home dock, the research, what the factory made, and the map's zoom.

## Open points to try on the phone

1. Is 8 squares a good size for a base? Is 12 squares between bases too strict?
2. Is the vent's +30 too generous, or should power stay tight so pylons and more taps matter?
3. Do drones feel too slow or too fast? Is 3 drones per hub enough at the start?
4. Is it clear what to do when a machine sits idle (no input, no hub)? The panel says *No drone hub in reach*.
5. Endless research numbers: ×1.35 cost and +25% battery per level. Too fast? Too slow?
6. Should a portal also carry the base's storage to the other base (as in [DESIGN.md](DESIGN.md#carrying-is-a-choice-the-portal-is-the-shortcut), it carries only the hero and the pack)?
7. Missiles cost battery per shot. Do they need a better feel (sound, a trail) before they are worth it?

## Code

- `src/config.js`: every number above.
- `src/base.js`: the grid, placing (bases, vents), power grids, the pack and paying from storage, the goals. No browser.
- `src/factory.js`: machines, research, hubs and drones. No browser. Tests in `tests/tbd/factory.test.mjs`.
- `src/map.js`: the map (zoom, pan, clusters, filters).
- `src/drawBase.js`: drawing every building, drones and base circles.
- `src/scenarios.js`: the dev scenarios, with *After 2 hours*.
- `game.js`: building panels, portals, the fabricator, missiles, the pack panel, saving.
