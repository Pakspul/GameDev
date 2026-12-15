# TBD: scrap

*Worked out on 2026-12-15, after finding that scrap was very hard to find past the crash site.*

## The problem

Playing on the phone, scrap was hard to find. Counted over three planets:

| Distance from the pod | Piles | Scrap |
|---|---|---|
| Crash site (0 to 800 wu) | 10 | about 40 |
| Vein ring (800 to 3200 wu) | 0 | 0 |
| 3200 to 8000 wu | 6 to 9 | 20 to 35 |
| 8000 to 12000 wu | 11 to 18 | 50 to 90 |

Past the crash site there is about one pile every 4 to 5 km of ground (about 35 s of driving), and scrap didn't show on the map and wasn't picked up by the scan. Worse, no machine makes scrap, but the solar panel, storage, thermal tap, smelter and every dock after the first cost it. So the factory could only grow as fast as you found scrap.

## The rule

**Scrap is a side branch: it pays for the hero's upgrades, never for the factory.** Power and factory buildings are paid in what miners dig up and what the factory makes, so the factory grows through automation. You go out hunting scrap to make yourself stronger, not to build another smelter.

The one exception is the start: at the crash site the wreckage of the landing is all you have, so the first dock (with the pod's solar cell) and the hand drill cost scrap. The crash site's ~40 scrap covers the dock (10), the drill (8) and the battery module (12).

## What scrap pays for

| What | Where | Cost |
|---|---|---|
| Charging dock, the first | build | the solar cell, 10 scrap |
| Hand drill | camp | 8 scrap |
| Battery module | camp | 12 scrap, 8 copper, 2 cores |
| Hull plating | fabricator | 25 scrap, 20 plates, 2 frames |
| Wide scanner (new) | fabricator | 20 scrap, 10 wire, 2 circuits: the scan reaches 1600 wu instead of 1000 |
| Missile rack | fabricator | 20 scrap, 12 circuits, 4 frames, 4 cores (after the Missiles research) |
| Battery capacity (endless research) | research center | each unit: 1 circuit, 2 scrap |
| Weapon power (endless research) | research center | each unit: 1 circuit, 2 scrap |

The factory's own research (Automation, Logistics, Missiles, Drone speed) uses no scrap. Drones bring scrap from a base's storage to the research center like any other part, so you drop what you found into storage and the hero's research runs on it.

## What changed to stop it costing scrap

| Building | Was | Now |
|---|---|---|
| Charging dock, every one after the first | 20 scrap, 15 iron, 10 copper, 1 core | 25 iron, 15 copper, 1 core |
| Storage unit | 12 scrap, 10 iron | 16 iron, 4 copper |
| Solar panel | 6 scrap, 4 copper | 6 iron, 4 copper |
| Thermal tap | 10 scrap, 20 iron, 12 copper | 26 iron, 16 copper |
| Arc smelter | 10 scrap, 16 iron, 6 copper | 22 iron, 8 copper |

A test (`tests/tbd/base.test.mjs`, "scrap is a side branch") fails if a power, factory or logistics building, a later dock, or the factory's research ever costs scrap again.

## Finding scrap

- **Scrap is on the map.** A pile you drive past (within 150 wu) or scan goes on the map with its own icon and legend filter, and comes off when you pick it up.
- **The wide scanner** (fabricator) reaches 60% further, so every scan finds more.

## Next: falling wreckage

Discussed, not built yet. Wreckage falls from orbit now and then (debris from the same disaster as the pod): a streak with a smoke plume, a growing shadow, an impact and a smoking crater with scrap and, later on, rarer things (cores, blueprint fragments, Forerunner clues), so the event stays worth chasing after the hero is well upgraded. It would come in steps:

1. **Early:** you see the smoke trail with your own eyes, and an arrow at the edge of the screen points to the smoke.
2. **Mid:** a radar building detects falls, marks the impact on the map and notifies you.
3. **Late:** salvage drones collect impact sites by themselves.

To decide: where it lands (within battery range, never in the Deep Dark early on), how often (every 3 to 5 minutes, with a cap on uncollected sites), and no countdown to collect it. It needs a saved list of dynamic things in the world (the world is seeded chunks plus what you took), so a new save format.
